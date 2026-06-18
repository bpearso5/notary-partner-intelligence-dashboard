"""
Generate a synthetic referral-partner dataset for The Notary PM
================================================================
Builds a fabricated list of potential referral partners across Middle Tennessee,
with the raw 1-5 fit criteria the scoring model uses.

IMPORTANT: 100% synthetic sample data for demo/template use. No real businesses,
people, or contact details. Buyers replace this with their own PUBLIC business
research (see docs/DATA_DICTIONARY.md for ethical sourcing notes).

Outputs: partners.csv
"""

from __future__ import annotations
import numpy as np
import pandas as pd

SEED = 7
N = 60
TODAY = pd.Timestamp("2026-06-01")
rng = np.random.default_rng(SEED)

# Middle TN hubs (lat, lon) and the counties / cities around them.
PLACES = [
    ("Nashville", "Davidson", 36.165, -86.784),
    ("Franklin", "Williamson", 35.925, -86.869),
    ("Brentwood", "Williamson", 36.033, -86.783),
    ("Murfreesboro", "Rutherford", 35.846, -86.390),
    ("Smyrna", "Rutherford", 35.983, -86.519),
    ("Hendersonville", "Sumner", 36.305, -86.620),
    ("Gallatin", "Sumner", 36.388, -86.447),
    ("Mt. Juliet", "Wilson", 36.200, -86.518),
    ("Columbia", "Maury", 35.615, -87.035),
    ("Clarksville", "Montgomery", 36.530, -87.359),
]

# Each category has a "fit profile": typical 1-5 ranges for the scoring criteria.
# Higher = stronger fit for a mobile notary / loan signing agent.
# Order: notary_need, referral_likelihood, mobile_fit, loan_signing, legal_estate, volume
CATEGORIES = {
    "Title Company":            {"sub": "Real estate closings", "p": (4,5, 5, 5, 4, 4)},
    "Estate Planning Office":   {"sub": "Wills & trusts",        "p": (5,5, 4, 2, 5, 3)},
    "Real Estate Attorney":     {"sub": "Property law",          "p": (5,4, 4, 4, 5, 3)},
    "Family Law Office":        {"sub": "Family & probate",      "p": (4,4, 4, 2, 5, 3)},
    "Mortgage Broker":          {"sub": "Loan origination",      "p": (4,5, 5, 5, 3, 4)},
    "Real Estate Agency":       {"sub": "Residential sales",     "p": (3,5, 4, 4, 3, 4)},
    "Assisted Living Facility": {"sub": "Senior care",           "p": (5,3, 5, 2, 4, 3)},
    "Hospital / Clinic":        {"sub": "Healthcare",            "p": (4,2, 5, 2, 3, 5)},
    "Tax / Financial Office":   {"sub": "Accounting",            "p": (3,4, 3, 3, 3, 3)},
    "Small Business Office":    {"sub": "General business",      "p": (3,3, 3, 2, 2, 2)},
    "Funeral Home":             {"sub": "End-of-life services",  "p": (4,3, 5, 1, 4, 2)},
    "Nonprofit / Community":    {"sub": "Community services",    "p": (3,3, 4, 1, 2, 2)},
}

OUTREACH_STATUS = ["Research only", "Ready to contact", "Contacted",
                   "Follow-up needed", "Interested", "Not a fit", "Partner"]
CONFIDENCE = ["High", "Medium", "Low"]


def _score_from_profile(profile):
    """Draw a 1-5 score near each profile target with a little noise."""
    return [int(np.clip(round(rng.normal(t, 0.7)), 1, 5)) for t in profile]


def build() -> pd.DataFrame:
    rows = []
    cats = list(CATEGORIES.keys())
    for i in range(N):
        cat = rng.choice(cats)
        prof = CATEGORIES[cat]
        city, county, lat0, lon0 = PLACES[rng.integers(len(PLACES))]
        lat = round(lat0 + rng.normal(0, 0.05), 5)
        lon = round(lon0 + rng.normal(0, 0.05), 5)
        notary_need, referral, mobile, loan, legal, volume = _score_from_profile(prof["p"])
        # Proximity and outreach-ease are independent of category.
        distance = round(float(np.clip(rng.normal(14, 8), 1, 40)), 1)
        proximity = 5 if distance <= 8 else 4 if distance <= 15 else 3 if distance <= 25 else 2
        has_phone = rng.random() > 0.08
        has_email = rng.random() > 0.45        # public emails are often missing
        has_site = rng.random() > 0.12
        outreach_ease = 5 if (has_phone and has_site and has_email) else 4 if (has_phone and has_site) else 3 if has_phone else 2

        status = rng.choice(OUTREACH_STATUS, p=[0.34,0.18,0.14,0.10,0.10,0.08,0.06])
        first_contact = "" if status in ("Research only", "Ready to contact") else \
            (TODAY - pd.Timedelta(days=int(rng.integers(5, 60)))).date().isoformat()
        follow_up = "" if status in ("Research only", "Not a fit", "Partner") else \
            (TODAY + pd.Timedelta(days=int(rng.integers(-7, 21)))).date().isoformat()

        n = i + 1
        rows.append({
            "org_name": f"{city} {prof['sub'].split()[0]} {['Group','Partners','LLC','Associates','Center','Office'][i%6]} #{n:02d}",
            "category": cat,
            "subcategory": prof["sub"],
            "city": city, "county": county, "state": "TN",
            "phone": f"(615) 555-{rng.integers(1000,9999)}" if has_phone else "",
            "website": f"www.example-partner{n:02d}.com" if has_site else "",
            "public_email": f"info@example-partner{n:02d}.com" if has_email else "",
            "contact_role": rng.choice(["Office Manager","Managing Partner","Closing Coordinator",
                                        "Administrator","Owner",""], p=[.25,.15,.15,.15,.15,.15]),
            "distance_mi": distance,
            # raw 1-5 scoring criteria
            "notary_need": notary_need,
            "referral_likelihood": referral,
            "mobile_fit": mobile,
            "loan_signing_relevance": loan,
            "legal_estate_relevance": legal,
            "volume": volume,
            "proximity_fit": proximity,
            "outreach_ease": outreach_ease,
            # workflow + provenance
            "outreach_status": status,
            "first_contact_date": first_contact,
            "follow_up_date": follow_up,
            "response_status": rng.choice(["", "No response", "Replied", "Meeting set"],
                                          p=[.55,.2,.15,.1]) if first_contact else "",
            "source_url": f"https://maps.example.com/listing/{n:02d}",
            "last_verified": (TODAY - pd.Timedelta(days=int(rng.integers(0, 90)))).date().isoformat(),
            "data_confidence": rng.choice(CONFIDENCE, p=[.55,.32,.13]),
            "latitude": lat, "longitude": lon,
            "notes": "",
        })
    return pd.DataFrame(rows)


def inject_issues(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.loc[5, "phone"] = ""; df.loc[5, "website"] = ""; df.loc[5, "public_email"] = ""  # no contact at all
    df.loc[11, "notary_need"] = 9          # out-of-range score
    df.loc[20, "org_name"] = df.loc[19, "org_name"]  # duplicate name
    df.loc[28, "last_verified"] = ""       # never verified
    return df


def main():
    import pathlib
    df = inject_issues(build())
    out = pathlib.Path(__file__).resolve().parent / "partners.csv"
    df.to_csv(out, index=False)
    print(f"Wrote {len(df)} synthetic referral partners to {out.name}")


if __name__ == "__main__":
    main()
