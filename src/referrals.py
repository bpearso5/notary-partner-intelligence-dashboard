"""
Referral tracking + partnership performance — The Notary PM
===========================================================
Turns the visit log into referral intelligence:

  * per-partner performance   — jobs referred, revenue, last referral
  * per-source-group rollup   — Hospitals vs Attorneys vs Realtors ...
  * a blended Partnership Score that combines the *predicted* fit score
    (from scoring.py) with *actual* referral results, so proven partners
    rise above merely promising ones.
"""

from __future__ import annotations
import pandas as pd

import core


def partner_performance(partners: pd.DataFrame, visits: pd.DataFrame) -> pd.DataFrame:
    """One row per partner with referral counts + revenue from completed visits."""
    done = core.completed_visits(visits)
    referred = done[done["referral_partner_id"] != ""]
    agg = (referred.groupby("referral_partner_id")
           .agg(referrals=("visit_id", "count"),
                referred_revenue=("fee", "sum"),
                last_referral=("date", "max"))
           .reset_index()
           .rename(columns={"referral_partner_id": "partner_id"}))

    out = partners.merge(agg, on="partner_id", how="left")
    out["referrals"] = out["referrals"].fillna(0).astype(int)
    out["referred_revenue"] = out["referred_revenue"].fillna(0.0)
    # Days since last referral (large = cold / never).
    out["days_since_referral"] = (core.TODAY - out["last_referral"]).dt.days
    return out


def blended_partnership_score(perf: pd.DataFrame) -> pd.DataFrame:
    """Blend predicted fit (0-100) with realized referral performance.

    performance_score = normalized(referrals) * 60 + normalized(revenue) * 40
    partnership_score  = 0.55 * fit + 0.45 * performance   (once there is data)

    Partners with zero referrals keep their predicted score — they are
    prospects, not proven — so the model never punishes a brand-new contact.
    """
    df = perf.copy()
    max_ref = max(int(df["referrals"].max()), 1)
    max_rev = max(float(df["referred_revenue"].max()), 1.0)
    df["performance_score"] = (df["referrals"] / max_ref * 60
                               + df["referred_revenue"] / max_rev * 40).round(1)

    fit = df["partnership_score"]  # predicted score from scoring.py
    blended = (0.55 * fit + 0.45 * df["performance_score"]).round(1)
    df["fit_score"] = fit
    df["partnership_score"] = blended.where(df["referrals"] > 0, fit)
    df["priority_tier"] = df["partnership_score"].apply(__import__("scoring").tier_for)
    return df


def source_group_rollup(perf: pd.DataFrame, visits: pd.DataFrame) -> pd.DataFrame:
    """Referral results grouped by source type (Hospitals, Attorneys, ...)."""
    done = core.completed_visits(visits)
    v = done[done["referral_source_group"].isin(core.SOURCE_GROUP_ORDER)]
    by_group = (v.groupby("referral_source_group")
                .agg(referrals=("visit_id", "count"),
                     revenue=("fee", "sum"),
                     avg_fee=("fee", "mean"))
                .reindex(core.SOURCE_GROUP_ORDER).fillna(0).reset_index()
                .rename(columns={"referral_source_group": "source_group"}))
    # Active partner count per group.
    active = (perf[perf["referrals"] > 0].groupby("source_group")["partner_id"]
              .count().reindex(core.SOURCE_GROUP_ORDER).fillna(0))
    by_group["active_partners"] = by_group["source_group"].map(active).fillna(0).astype(int)
    by_group["referrals"] = by_group["referrals"].astype(int)
    return by_group


def attribution_split(visits: pd.DataFrame) -> pd.DataFrame:
    """Revenue split: partner-referred vs direct."""
    done = core.completed_visits(visits)
    done = done.assign(channel=done["referral_partner_id"].apply(
        lambda x: "Partner referral" if x else "Direct"))
    return (done.groupby("channel")
            .agg(jobs=("visit_id", "count"), revenue=("fee", "sum"))
            .reset_index())


if __name__ == "__main__":
    parts = core.load_partners()
    vis = core.enrich_visits(core.load_visits(), parts)
    perf = blended_partnership_score(partner_performance(parts, vis))
    top = perf.sort_values("partnership_score", ascending=False).head(8)
    print(top[["org_name", "source_group", "referrals",
               "referred_revenue", "fit_score", "partnership_score"]].to_string(index=False))
