"""
Shared Streamlit helpers — The Notary PM CRM
============================================
Cached data loading + small UI utilities used by every page. Centralizing the
load here means all pages share one cache and one consistent, enriched dataset.
"""

from __future__ import annotations
import streamlit as st

import core
import referrals
import clients as clientlib


PAGE_ICON = "🖋️"


def configure(title: str) -> None:
    st.set_page_config(page_title=f"{title} · The Notary PM",
                       page_icon=PAGE_ICON, layout="wide")


@st.cache_data(show_spinner="Loading CRM data…")
def load_data() -> dict:
    """Load + join all three tables once, cached across pages."""
    partners = core.load_partners()
    visits = core.enrich_visits(core.load_visits(), partners)
    clients_raw = core.load_clients()
    # Partner performance (referrals + revenue) and blended partnership score.
    perf = referrals.blended_partnership_score(
        referrals.partner_performance(partners, visits))
    client_roll = clientlib.client_rollup(clients_raw, visits, partners)
    return {
        "partners": partners,
        "perf": perf,
        "clients": client_roll,
        "clients_raw": clients_raw,
        "visits": visits,
    }


def refresh() -> None:
    """Clear caches after a write so new records appear."""
    st.cache_data.clear()


def sidebar_note() -> None:
    st.sidebar.markdown("---")
    st.sidebar.caption(
        "**The Notary PM** — a CRM for mobile notaries.\n\n"
        "Sample data is **100% synthetic**. Replace it with your own records "
        "(`python data/generate_data.py` regenerates the demo set)."
    )
