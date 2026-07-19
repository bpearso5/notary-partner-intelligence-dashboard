"""Smoke tests for The Notary PM CRM.

Runs every Streamlit page headless via AppTest and checks a few core analytics
invariants. Fast, dependency-light, and enough to catch import/render breakage.

    python -m pytest -q          # or:  python tests/test_app.py
"""
from __future__ import annotations
import pathlib
import sys

import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
sys.path.insert(0, str(SRC))

import core  # noqa: E402
import visits as visitlib  # noqa: E402
import referrals  # noqa: E402
import emails  # noqa: E402


def _pages():
    return [SRC / "app.py"] + sorted((SRC / "pages").glob("*.py"))


def test_pages_render_without_exceptions():
    from streamlit.testing.v1 import AppTest
    for page in _pages():
        at = AppTest.from_file(str(page), default_timeout=90).run()
        assert not at.exception, f"{page.name} raised: {at.exception}"


def test_revenue_only_counts_completed_visits():
    v = core.enrich_visits(core.load_visits(), core.load_partners())
    kpis = visitlib.revenue_kpis(v)
    completed = core.completed_visits(v)
    assert kpis["total_revenue"] == completed["fee"].sum()
    assert kpis["jobs"] == len(completed)


def test_partnership_score_blends_only_with_referrals():
    parts = core.load_partners()
    v = core.enrich_visits(core.load_visits(), parts)
    perf = referrals.blended_partnership_score(referrals.partner_performance(parts, v))
    # Partners with no referrals keep their predicted fit score unchanged.
    no_ref = perf[perf["referrals"] == 0]
    assert (no_ref["partnership_score"] == no_ref["fit_score"]).all()
    assert perf["partnership_score"].between(0, 100).all()


def test_email_generator_produces_subject_and_body():
    parts = core.load_partners()
    v = core.enrich_visits(core.load_visits(), parts)
    perf = referrals.blended_partnership_score(referrals.partner_performance(parts, v))
    row = perf.sort_values("referrals", ascending=False).iloc[0]
    draft = emails.generate_for_partner(row)
    assert draft["subject"] and draft["body"]
    assert "nan" not in draft["body"].lower()  # missing contact name must not leak


if __name__ == "__main__":
    test_pages_render_without_exceptions()
    test_revenue_only_counts_completed_visits()
    test_partnership_score_blends_only_with_referrals()
    test_email_generator_produces_subject_and_body()
    print("All smoke tests passed.")
