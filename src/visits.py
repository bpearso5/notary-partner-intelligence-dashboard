"""
Visit, revenue, and mileage analytics — The Notary PM
=====================================================
Aggregations over the visit log that feed the Revenue and Mileage dashboards.
All money/mileage figures are computed from *completed* visits only; scheduled
and cancelled jobs are excluded from earned totals.
"""

from __future__ import annotations
import pandas as pd

import core


# --------------------------------------------------------------------------- #
# Revenue                                                                      #
# --------------------------------------------------------------------------- #
def revenue_kpis(visits: pd.DataFrame) -> dict:
    done = core.completed_visits(visits)
    this_month = core.TODAY.to_period("M")
    this_year = core.TODAY.year
    mtd = done[done["date"].dt.to_period("M") == this_month]["fee"].sum()
    ytd = done[done["date"].dt.year == this_year]["fee"].sum()
    unpaid = done[done["payment_status"] == "Unpaid"]["fee"].sum()
    avg_fee = done["fee"].mean() if len(done) else 0
    return {
        "total_revenue": float(done["fee"].sum()),
        "mtd": float(mtd),
        "ytd": float(ytd),
        "unpaid": float(unpaid),
        "avg_fee": float(avg_fee),
        "jobs": int(len(done)),
    }


def revenue_by_month(visits: pd.DataFrame) -> pd.DataFrame:
    done = core.month_period(core.completed_visits(visits))
    g = (done.groupby("month")
         .agg(revenue=("fee", "sum"), jobs=("visit_id", "count"))
         .reset_index().sort_values("month"))
    return g


def revenue_by_service(visits: pd.DataFrame) -> pd.DataFrame:
    done = core.completed_visits(visits)
    g = (done.groupby("service_type")
         .agg(jobs=("visit_id", "count"), revenue=("fee", "sum"), avg_fee=("fee", "mean"))
         .reset_index().sort_values("revenue", ascending=False))
    return g


def revenue_by_source(visits: pd.DataFrame) -> pd.DataFrame:
    done = core.completed_visits(visits)
    g = (done.groupby("referral_source_group")
         .agg(jobs=("visit_id", "count"), revenue=("fee", "sum"))
         .reset_index().sort_values("revenue", ascending=False))
    return g


# --------------------------------------------------------------------------- #
# Mileage                                                                      #
# --------------------------------------------------------------------------- #
def mileage_kpis(visits: pd.DataFrame, rate: float = core.IRS_MILEAGE_RATE) -> dict:
    done = core.completed_visits(visits)
    this_year = core.TODAY.year
    total = float(done["miles"].sum())
    ytd = float(done[done["date"].dt.year == this_year]["miles"].sum())
    trips = int((done["miles"] > 0).sum())
    return {
        "total_miles": total,
        "ytd_miles": ytd,
        "trips": trips,
        "avg_miles": (total / trips) if trips else 0.0,
        "deduction_ytd": ytd * rate,
        "deduction_total": total * rate,
        "rate": rate,
    }


def mileage_by_month(visits: pd.DataFrame, rate: float = core.IRS_MILEAGE_RATE) -> pd.DataFrame:
    done = core.month_period(core.completed_visits(visits))
    g = (done.groupby("month")
         .agg(miles=("miles", "sum"), trips=("visit_id", "count"))
         .reset_index().sort_values("month"))
    g["deduction"] = (g["miles"] * rate).round(2)
    return g


def mileage_log(visits: pd.DataFrame, rate: float = core.IRS_MILEAGE_RATE) -> pd.DataFrame:
    done = core.completed_visits(visits).sort_values("date", ascending=False)
    log = done[["date", "client_name", "service_type", "city", "miles"]].copy()
    log["deduction"] = (log["miles"] * rate).round(2)
    return log


if __name__ == "__main__":
    v = core.enrich_visits(core.load_visits(), core.load_partners())
    print("Revenue:", revenue_kpis(v))
    print("Mileage:", mileage_kpis(v))
