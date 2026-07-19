"""
Generate a synthetic mobile-notary CRM dataset for The Notary PM
================================================================
Builds three linked tables for a mobile-notary business in Middle Tennessee:

  partners.csv  — referral sources (hospitals, attorneys, nursing homes,
                  realtors, loan officers, title companies ...) with the raw
                  1-5 fit criteria the partnership-score model uses.
  clients.csv   — the people/companies the notary actually serves, each
                  optionally attributed to the partner that referred them.
  visits.csv    — every appointment/signing: date, service, fee (revenue),
                  miles driven, referral source, payment + visit status.

IMPORTANT: 100% synthetic sample data for demo/template use. No real
businesses, people, or contact details. Buyers replace this with their own
records (see docs/DATA_DICTIONARY.md for ethical sourcing notes).

Outputs: partners.csv, clients.csv, visits.csv
"""

from __future__ import annotations
import pathlib
import numpy as np
import pandas as pd

SEED = 7
N_PARTNERS = 60
N_CLIENTS = 90
N_VISITS = 320
TODAY = pd.Timestamp("2026-07-19")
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
    "Title Company":            {"sub": "Real estate closings", "p": (4, 5, 5, 5, 4, 4)},
    "Estate Planning Office":   {"sub": "Wills & trusts",        "p": (5, 5, 4, 2, 5, 3)},
    "Real Estate Attorney":     {"sub": "Property law",          "p": (5, 4, 4, 4, 5, 3)},
    "Family Law Office":        {"sub": "Family & probate",      "p": (4, 4, 4, 2, 5, 3)},
    "Mortgage Broker":          {"sub": "Loan origination",      "p": (4, 5, 5, 5, 3, 4)},
    "Real Estate Agency":       {"sub": "Residential sales",     "p": (3, 5, 4, 4, 3, 4)},
    "Assisted Living Facility": {"sub": "Senior care",           "p": (5, 3, 5, 2, 4, 3)},
    "Hospital / Clinic":        {"sub": "Healthcare",            "p": (4, 2, 5, 2, 3, 5)},
    "Tax / Financial Office":   {"sub": "Accounting",            "p": (3, 4, 3, 3, 3, 3)},
    "Small Business Office":    {"sub": "General business",      "p": (3, 3, 3, 2, 2, 2)},
    "Funeral Home":             {"sub": "End-of-life services",  "p": (4, 3, 5, 1, 4, 2)},
    "Nonprofit / Community":    {"sub": "Community services",    "p": (3, 3, 4, 1, 2, 2)},
}

# Maps each partner category to a referral-source group the CRM tracks.
SOURCE_GROUP = {
    "Title Company": "Loan Officers & Title",
    "Mortgage Broker": "Loan Officers & Title",
    "Estate Planning Office": "Attorneys",
    "Real Estate Attorney": "Attorneys",
    "Family Law Office": "Attorneys",
    "Real Estate Agency": "Realtors",
    "Assisted Living Facility": "Nursing Homes & Senior Care",
    "Funeral Home": "Nursing Homes & Senior Care",
    "Hospital / Clinic": "Hospitals",
    "Tax / Financial Office": "Other Professional",
    "Small Business Office": "Other Professional",
    "Nonprofit / Community": "Other Professional",
}

# Service types a mobile notary performs, with typical fee range and the
# category of partner most likely to refer that work.
SERVICES = {
    "Loan Signing — Refinance":  {"fee": (100, 175), "sources": ["Mortgage Broker", "Title Company"]},
    "Loan Signing — Purchase":   {"fee": (125, 200), "sources": ["Title Company", "Real Estate Agency", "Mortgage Broker"]},
    "Real Estate Closing":       {"fee": (100, 200), "sources": ["Title Company", "Real Estate Attorney", "Real Estate Agency"]},
    "Estate / Will Signing":     {"fee": (60, 150),  "sources": ["Estate Planning Office", "Real Estate Attorney", "Family Law Office"]},
    "Power of Attorney":         {"fee": (45, 110),  "sources": ["Estate Planning Office", "Assisted Living Facility", "Family Law Office"]},
    "Hospital / Bedside":        {"fee": (75, 150),  "sources": ["Hospital / Clinic", "Assisted Living Facility"]},
    "Senior Care Facility":      {"fee": (60, 125),  "sources": ["Assisted Living Facility", "Funeral Home"]},
    "General Notary Work":       {"fee": (25, 75),   "sources": ["Small Business Office", "Tax / Financial Office", "Nonprofit / Community"]},
    "Apostille":                 {"fee": (50, 120),  "sources": ["Real Estate Attorney", "Small Business Office"]},
    "I-9 / Employment":          {"fee": (25, 60),   "sources": ["Small Business Office", "Tax / Financial Office"]},
}

OUTREACH_STATUS = ["Research only", "Ready to contact", "Contacted",
                   "Follow-up needed", "Interested", "Not a fit", "Partner"]
CONFIDENCE = ["High", "Medium", "Low"]
FIRST_NAMES = ["James", "Mary", "Robert", "Patricia", "John", "Linda", "Michael", "Barbara",
               "William", "Elizabeth", "David", "Jennifer", "Richard", "Susan", "Joseph",
               "Karen", "Thomas", "Nancy", "Charles", "Sandra", "Daniel", "Betty", "Grace",
               "Marcus", "Diane", "Hector", "Yolanda", "Priya", "Chen", "Amara"]
LAST_NAMES = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis",
              "Rodriguez", "Martinez", "Hernandez", "Lopez", "Wilson", "Anderson", "Thomas",
              "Taylor", "Moore", "Jackson", "Martin", "Lee", "Perez", "Thompson", "Nguyen",
              "Patel", "Okafor", "Kim", "Rossi", "Cohen", "Freeman", "Bautista"]


def _score_from_profile(profile):
    """Draw a 1-5 score near each profile target with a little noise."""
    return [int(np.clip(round(rng.normal(t, 0.7)), 1, 5)) for t in profile]


def build_partners() -> pd.DataFrame:
    rows = []
    cats = list(CATEGORIES.keys())
    for i in range(N_PARTNERS):
        cat = rng.choice(cats)
        prof = CATEGORIES[cat]
        city, county, lat0, lon0 = PLACES[rng.integers(len(PLACES))]
        lat = round(lat0 + rng.normal(0, 0.05), 5)
        lon = round(lon0 + rng.normal(0, 0.05), 5)
        notary_need, referral, mobile, loan, legal, volume = _score_from_profile(prof["p"])
        distance = round(float(np.clip(rng.normal(14, 8), 1, 40)), 1)
        proximity = 5 if distance <= 8 else 4 if distance <= 15 else 3 if distance <= 25 else 2
        has_phone = rng.random() > 0.08
        has_email = rng.random() > 0.45          # public emails are often missing
        has_site = rng.random() > 0.12
        outreach_ease = 5 if (has_phone and has_site and has_email) else 4 if (has_phone and has_site) else 3 if has_phone else 2

        status = rng.choice(OUTREACH_STATUS, p=[0.30, 0.16, 0.13, 0.10, 0.11, 0.08, 0.12])
        first_contact = "" if status in ("Research only", "Ready to contact") else \
            (TODAY - pd.Timedelta(days=int(rng.integers(20, 300)))).date().isoformat()
        follow_up = "" if status in ("Research only", "Not a fit") else \
            (TODAY + pd.Timedelta(days=int(rng.integers(-10, 25)))).date().isoformat()

        n = i + 1
        rows.append({
            "partner_id": f"P{n:03d}",
            "org_name": f"{city} {prof['sub'].split()[0]} {['Group', 'Partners', 'LLC', 'Associates', 'Center', 'Office'][i % 6]} #{n:02d}",
            "category": cat,
            "subcategory": prof["sub"],
            "source_group": SOURCE_GROUP[cat],
            "city": city, "county": county, "state": "TN",
            "phone": f"(615) 555-{rng.integers(1000, 9999)}" if has_phone else "",
            "website": f"www.example-partner{n:02d}.com" if has_site else "",
            "public_email": f"info@example-partner{n:02d}.com" if has_email else "",
            "contact_name": f"{rng.choice(FIRST_NAMES)} {rng.choice(LAST_NAMES)}" if rng.random() > 0.25 else "",
            "contact_role": rng.choice(["Office Manager", "Managing Partner", "Closing Coordinator",
                                        "Administrator", "Owner", ""], p=[.25, .15, .15, .15, .15, .15]),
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
                                          p=[.45, .2, .2, .15]) if first_contact else "",
            "source_url": f"https://maps.example.com/listing/{n:02d}",
            "last_verified": (TODAY - pd.Timedelta(days=int(rng.integers(0, 120)))).date().isoformat(),
            "data_confidence": rng.choice(CONFIDENCE, p=[.55, .32, .13]),
            "latitude": lat, "longitude": lon,
            "notes": "",
        })
    return pd.DataFrame(rows)


def build_clients(partners: pd.DataFrame) -> pd.DataFrame:
    """People/companies served. ~65% attributed to a referral partner, the rest
    direct (online booking, repeat, word of mouth)."""
    # Partners likely to actually send referrals (interested / partner / contacted).
    referring_pool = partners[partners["outreach_status"].isin(
        ["Partner", "Interested", "Follow-up needed", "Contacted"])]
    if referring_pool.empty:
        referring_pool = partners
    direct_channels = ["Online booking", "Google search", "Repeat client",
                       "Word of mouth", "Notary directory"]

    rows = []
    for i in range(N_CLIENTS):
        n = i + 1
        city, county, lat0, lon0 = PLACES[rng.integers(len(PLACES))]
        lat = round(lat0 + rng.normal(0, 0.06), 5)
        lon = round(lon0 + rng.normal(0, 0.06), 5)
        is_business = rng.random() < 0.28
        if is_business:
            name = f"{city} {rng.choice(['Holdings', 'Realty', 'Ventures', 'Care', 'Legal', 'Financial'])} " \
                   f"{rng.choice(['Group', 'LLC', 'Inc', 'Co'])} #{n:02d}"
        else:
            name = f"{rng.choice(FIRST_NAMES)} {rng.choice(LAST_NAMES)}"

        if rng.random() < 0.65 and len(referring_pool):
            src = referring_pool.iloc[int(rng.integers(len(referring_pool)))]
            referred_by = src["partner_id"]
            source_type = "Partner referral"
        else:
            referred_by = ""
            source_type = rng.choice(direct_channels)

        acquired = (TODAY - pd.Timedelta(days=int(rng.integers(10, 400)))).date().isoformat()
        rows.append({
            "client_id": f"C{n:03d}",
            "client_name": name,
            "client_type": "Business" if is_business else "Individual",
            "phone": f"(615) 555-{rng.integers(1000, 9999)}",
            "email": f"client{n:02d}@example.com" if rng.random() > 0.2 else "",
            "street": f"{rng.integers(100, 9999)} {rng.choice(['Oak', 'Maple', 'Main', 'Church', 'Franklin', 'Elm'])} " \
                      f"{rng.choice(['St', 'Ave', 'Rd', 'Ln', 'Ct'])}",
            "city": city, "county": county, "state": "TN",
            "latitude": lat, "longitude": lon,
            "referred_by_partner_id": referred_by,
            "acquisition_source": source_type,
            "acquisition_date": acquired,
            "status": rng.choice(["Active", "Active", "Active", "Lead", "Inactive"]),
            "notes": "",
        })
    return pd.DataFrame(rows)


def build_visits(partners: pd.DataFrame, clients: pd.DataFrame) -> pd.DataFrame:
    """Appointments/signings over the trailing ~14 months. Each visit carries a
    fee (revenue), miles driven, service type and referral attribution."""
    by_cat = {}
    for _, p in partners.iterrows():
        by_cat.setdefault(p["category"], []).append(p["partner_id"])

    services = list(SERVICES.keys())
    # Weight service mix toward the bread-and-butter loan signings.
    service_w = np.array([0.16, 0.11, 0.12, 0.10, 0.07, 0.08, 0.07, 0.15, 0.07, 0.07])
    service_w = service_w / service_w.sum()

    rows = []
    for i in range(N_VISITS):
        n = i + 1
        client = clients.iloc[int(rng.integers(len(clients)))]
        service = str(rng.choice(services, p=service_w))
        spec = SERVICES[service]

        # Referral attribution: prefer the client's referring partner, else a
        # partner whose category typically refers this service, else direct.
        referral_partner = client["referred_by_partner_id"]
        referral_group = ""
        if not referral_partner and rng.random() < 0.4:
            cand_cats = [c for c in spec["sources"] if c in by_cat]
            if cand_cats:
                cat = rng.choice(cand_cats)
                referral_partner = rng.choice(by_cat[cat])
        if referral_partner:
            match = partners[partners["partner_id"] == referral_partner]
            if len(match):
                referral_group = match.iloc[0]["source_group"]

        # Date within the trailing 14 months, biased toward recent months.
        days_ago = int(np.clip(rng.exponential(150), 0, 430))
        visit_date = (TODAY - pd.Timedelta(days=days_ago))

        # Fee, mileage, signatures.
        lo, hi = spec["fee"]
        fee = int(round(rng.uniform(lo, hi) / 5) * 5)
        after_hours = rng.random() < 0.18
        if after_hours:
            fee += 25
        miles = round(float(np.clip(rng.gamma(2.2, 6.0), 2, 60)), 1)
        signatures = int(np.clip(rng.poisson(3) + 1, 1, 12))

        # Status: future-dated => Scheduled; else mostly Completed.
        if visit_date > TODAY:
            status = "Scheduled"
            payment = "Unpaid"
        else:
            status = rng.choice(["Completed", "Completed", "Completed", "Cancelled"],
                                p=[0.90, 0.04, 0.03, 0.03])
            if status == "Cancelled":
                fee = 0
                payment = "N/A"
            else:
                payment = rng.choice(["Paid", "Paid", "Paid", "Unpaid"])

        rows.append({
            "visit_id": f"V{n:04d}",
            "date": visit_date.date().isoformat(),
            "client_id": client["client_id"],
            "client_name": client["client_name"],
            "service_type": service,
            "location_type": rng.choice(["Client home", "Office", "Hospital", "Care facility",
                                         "Coffee shop", "Title office", "Remote online"]),
            "city": client["city"], "county": client["county"],
            "signatures": signatures,
            "after_hours": bool(after_hours),
            "fee": fee,
            "miles": miles,
            "duration_min": int(np.clip(rng.normal(45, 18), 15, 150)),
            "referral_partner_id": referral_partner or "",
            "referral_source_group": referral_group or ("Direct" if not referral_partner else ""),
            "visit_status": status,
            "payment_status": payment,
            "latitude": client["latitude"], "longitude": client["longitude"],
            "notes": "",
        })
    df = pd.DataFrame(rows).sort_values("date").reset_index(drop=True)
    return df


def inject_issues(df: pd.DataFrame) -> pd.DataFrame:
    """Seed a few deliberate data-quality problems for the validation demo."""
    df = df.copy()
    df.loc[5, "phone"] = ""; df.loc[5, "website"] = ""; df.loc[5, "public_email"] = ""  # no contact at all
    df.loc[11, "notary_need"] = 9          # out-of-range score
    df.loc[20, "org_name"] = df.loc[19, "org_name"]  # duplicate name
    df.loc[28, "last_verified"] = ""       # never verified
    return df


def main():
    out_dir = pathlib.Path(__file__).resolve().parent
    partners = inject_issues(build_partners())
    clients = build_clients(partners)
    visits = build_visits(partners, clients)

    partners.to_csv(out_dir / "partners.csv", index=False)
    clients.to_csv(out_dir / "clients.csv", index=False)
    visits.to_csv(out_dir / "visits.csv", index=False)

    completed = visits[visits["visit_status"] == "Completed"]
    print(f"Wrote {len(partners)} partners  -> partners.csv")
    print(f"Wrote {len(clients)} clients    -> clients.csv")
    print(f"Wrote {len(visits)} visits     -> visits.csv "
          f"({len(completed)} completed, ${completed['fee'].sum():,.0f} revenue, "
          f"{completed['miles'].sum():,.0f} miles)")


if __name__ == "__main__":
    main()
