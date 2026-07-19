"""
Shared CRM core — The Notary PM
===============================
One place for paths, constants, data loading/saving, and the cross-table
joins every page needs. Keeping this here means the Streamlit pages stay thin
and the three CSV tables (partners, clients, visits) always line up.
"""

from __future__ import annotations
import pathlib
import datetime as dt
import pandas as pd

import scoring

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
PARTNERS_CSV = DATA / "partners.csv"
CLIENTS_CSV = DATA / "clients.csv"
VISITS_CSV = DATA / "visits.csv"

TODAY = pd.Timestamp(dt.date.today())

# 2025 IRS standard mileage rate for business use ($/mile). Editable — update
# each tax year. Used for the mileage-deduction estimate only.
IRS_MILEAGE_RATE = 0.70

# Priority-tier colors reused across map + charts.
TIER_COLORS = {
    "A — High priority": "#1B5E20",
    "B — Medium priority": "#F9A825",
    "C — Low priority": "#9E9E9E",
}

SOURCE_GROUP_ORDER = [
    "Hospitals", "Attorneys", "Nursing Homes & Senior Care",
    "Realtors", "Loan Officers & Title", "Other Professional",
]

OUTREACH_FUNNEL = ["Research only", "Ready to contact", "Contacted",
                   "Follow-up needed", "Interested", "Partner", "Not a fit"]

SERVICE_TYPES = [
    "Loan Signing — Refinance", "Loan Signing — Purchase", "Real Estate Closing",
    "Estate / Will Signing", "Power of Attorney", "Hospital / Bedside",
    "Senior Care Facility", "General Notary Work", "Apostille", "I-9 / Employment",
]


# --------------------------------------------------------------------------- #
# Loading                                                                      #
# --------------------------------------------------------------------------- #
def load_partners() -> pd.DataFrame:
    """Partners with partnership_score + priority_tier applied."""
    df = pd.read_csv(PARTNERS_CSV, dtype={"partner_id": str})
    return scoring.apply_scoring(df)


def load_clients() -> pd.DataFrame:
    return pd.read_csv(CLIENTS_CSV, dtype={"client_id": str, "referred_by_partner_id": str}) \
        .fillna({"referred_by_partner_id": ""})


def load_visits() -> pd.DataFrame:
    df = pd.read_csv(VISITS_CSV, dtype={"visit_id": str, "client_id": str,
                                        "referral_partner_id": str})
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["referral_partner_id"] = df["referral_partner_id"].fillna("")
    df["referral_source_group"] = df["referral_source_group"].fillna("Direct")
    return df


def load_all() -> dict[str, pd.DataFrame]:
    return {"partners": load_partners(), "clients": load_clients(), "visits": load_visits()}


# --------------------------------------------------------------------------- #
# Saving (write-back so the CRM is editable, not just a viewer)                #
# --------------------------------------------------------------------------- #
def append_client(row: dict) -> None:
    df = pd.read_csv(CLIENTS_CSV, dtype=str)
    df = pd.concat([df, pd.DataFrame([row])], ignore_index=True)
    df.to_csv(CLIENTS_CSV, index=False)


def append_visit(row: dict) -> None:
    df = pd.read_csv(VISITS_CSV, dtype=str)
    df = pd.concat([df, pd.DataFrame([row])], ignore_index=True)
    df.to_csv(VISITS_CSV, index=False)


def next_id(df: pd.DataFrame, col: str, prefix: str, width: int) -> str:
    """Compute the next sequential id like C091 / V0321."""
    nums = (df[col].dropna().astype(str)
            .str.extract(r"(\d+)$")[0].dropna().astype(int))
    nxt = (nums.max() + 1) if len(nums) else 1
    return f"{prefix}{nxt:0{width}d}"


# --------------------------------------------------------------------------- #
# Cross-table helpers                                                          #
# --------------------------------------------------------------------------- #
def completed_visits(visits: pd.DataFrame) -> pd.DataFrame:
    return visits[visits["visit_status"] == "Completed"].copy()


def enrich_visits(visits: pd.DataFrame, partners: pd.DataFrame) -> pd.DataFrame:
    """Attach the referring partner's name/group to each visit."""
    v = visits.copy()
    pmap = partners.set_index("partner_id")
    v["referral_partner_name"] = v["referral_partner_id"].map(
        lambda pid: pmap.loc[pid, "org_name"] if pid in pmap.index else "")
    # Fill any blank source group from the partner record.
    def grp(rowid):
        return pmap.loc[rowid, "source_group"] if rowid in pmap.index else ""
    missing = (v["referral_source_group"].isin(["", "nan"])) & (v["referral_partner_id"] != "")
    v.loc[missing, "referral_source_group"] = v.loc[missing, "referral_partner_id"].map(grp)
    v["referral_source_group"] = v["referral_source_group"].replace("", "Direct")
    return v


def month_period(visits: pd.DataFrame) -> pd.DataFrame:
    v = visits.copy()
    v["month"] = v["date"].dt.to_period("M").dt.to_timestamp()
    return v


def money(x) -> str:
    return f"${x:,.0f}"
