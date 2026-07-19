"""
Client database helpers — The Notary PM
=======================================
Joins clients to their visit history and referral source, and computes the
lifetime-value / recency fields the Clients page shows.
"""

from __future__ import annotations
import pandas as pd

import core


def client_rollup(clients: pd.DataFrame, visits: pd.DataFrame,
                  partners: pd.DataFrame) -> pd.DataFrame:
    """One row per client enriched with visit count, lifetime value, last visit,
    and the name of the partner who referred them."""
    done = core.completed_visits(visits)
    agg = (done.groupby("client_id")
           .agg(visits=("visit_id", "count"),
                lifetime_value=("fee", "sum"),
                last_visit=("date", "max"),
                first_visit=("date", "min"))
           .reset_index())

    out = clients.merge(agg, on="client_id", how="left")
    out["visits"] = out["visits"].fillna(0).astype(int)
    out["lifetime_value"] = out["lifetime_value"].fillna(0.0)
    out["days_since_visit"] = (core.TODAY - out["last_visit"]).dt.days

    pmap = partners.set_index("partner_id")["org_name"]
    out["referred_by"] = out["referred_by_partner_id"].map(
        lambda pid: pmap.get(pid, "") if isinstance(pid, str) else "")
    out["referral_label"] = out.apply(
        lambda r: r["referred_by"] if r["referred_by"] else r["acquisition_source"], axis=1)
    return out


def visit_history(client_id: str, visits: pd.DataFrame) -> pd.DataFrame:
    v = visits[visits["client_id"] == client_id].sort_values("date", ascending=False)
    return v[["date", "service_type", "location_type", "fee", "miles",
              "visit_status", "payment_status"]]


def lapsed_clients(rollup: pd.DataFrame, days: int = 120) -> pd.DataFrame:
    """Active clients not seen in `days` days — prime re-engagement targets."""
    r = rollup[(rollup["visits"] > 0) & (rollup["days_since_visit"] >= days)]
    return r.sort_values("lifetime_value", ascending=False)


if __name__ == "__main__":
    parts = core.load_partners()
    vis = core.enrich_visits(core.load_visits(), parts)
    roll = client_rollup(core.load_clients(), vis, parts)
    print(roll.sort_values("lifetime_value", ascending=False)
          [["client_name", "referral_label", "visits", "lifetime_value"]].head(8).to_string(index=False))
