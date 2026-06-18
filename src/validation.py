"""
Data-quality gate for the referral-partner list.

Outreach is only as good as the data behind it. This flags records that aren't
ready to contact or that look unreliable, so you fix them before reaching out.
"""

from __future__ import annotations
import pandas as pd

CRITERIA = ["notary_need", "referral_likelihood", "mobile_fit", "loan_signing_relevance",
            "legal_estate_relevance", "volume", "proximity_fit", "outreach_ease"]


def _issue(name, field, severity, msg):
    return {"org_name": name, "field": field, "severity": severity, "issue": msg}


def validate(df: pd.DataFrame) -> pd.DataFrame:
    issues = []

    # No way to reach them at all
    no_contact = df[(df["phone"].fillna("").astype(str).str.strip() == "") &
                    (df["public_email"].fillna("").astype(str).str.strip() == "") &
                    (df["website"].fillna("").astype(str).str.strip() == "")]
    for _, r in no_contact.iterrows():
        issues.append(_issue(r["org_name"], "contact", "High", "No phone, email, or website — not contactable"))

    # Missing a phone (most useful single channel for notaries)
    for _, r in df[df["phone"].fillna("").astype(str).str.strip() == ""].iterrows():
        if r["org_name"] not in no_contact["org_name"].values:
            issues.append(_issue(r["org_name"], "phone", "Medium", "Missing phone number"))

    # Out-of-range criteria scores
    for c in CRITERIA:
        bad = df[(df[c] < 1) | (df[c] > 5)]
        for _, r in bad.iterrows():
            issues.append(_issue(r["org_name"], c, "High", f"{c} = {r[c]} is outside the 1-5 scale"))

    # Duplicate organization names
    for name in df[df["org_name"].duplicated(keep=False)]["org_name"].unique():
        issues.append(_issue(name, "org_name", "Medium", "Duplicate organization name"))

    # Never verified
    for _, r in df[df["last_verified"].fillna("").astype(str).str.strip() == ""].iterrows():
        issues.append(_issue(r["org_name"], "last_verified", "Medium", "No verification date recorded"))

    return pd.DataFrame(issues, columns=["org_name", "field", "severity", "issue"])


def summary(issues: pd.DataFrame) -> dict:
    return {"total": len(issues),
            "high": int((issues["severity"] == "High").sum()) if len(issues) else 0,
            "medium": int((issues["severity"] == "Medium").sum()) if len(issues) else 0}


if __name__ == "__main__":
    import pathlib
    data = pd.read_csv(pathlib.Path(__file__).resolve().parents[1] / "data" / "partners.csv")
    found = validate(data)
    print(found.to_string(index=False))
    print("\nSummary:", summary(found))
