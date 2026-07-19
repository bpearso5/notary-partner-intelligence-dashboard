# The Notary PM — a CRM for mobile notaries

**Salesforce, without Salesforce.** A complete, self-hosted CRM built specifically
for a mobile-notary / loan-signing business. It manages the clients you serve, the
partners who refer you work, and every visit in between — then turns that history
into revenue, mileage, referral, and outreach intelligence.

> **Data note:** The included data is **100% synthetic sample data**. It contains
> no real businesses, people, or contacts. Replace it with your own records, using
> only **public business contact information** for prospects
> (see `docs/DATA_DICTIONARY.md`).

---

## Features

| Feature | Where | What it does |
|---|---|---|
| **Client database** | `Clients` | Every client with lifetime value, visit history, and how they found you. Search, filter, add. |
| **Referral tracker** | `Referral Tracker` | Attribution from your visit log — which partners & segments drive real jobs and revenue, plus a partner leaderboard and cooling-off alerts. |
| **Referral segments** | throughout | Hospitals · Attorneys · Nursing homes & senior care · Realtors · Loan officers & title. |
| **Referral partners** | `Referral Partners` | Score, map, and vet prospects; outreach funnel; data-quality gate. |
| **Visit history** | `Visits` | Full appointment/signing log (service, fee, miles, referral source) + quick add. |
| **Revenue dashboard** | `Revenue` | Earnings by month, service type, and referral source; MTD/YTD; outstanding balances. |
| **Mileage tracker** | `Mileage` | Business miles by month + IRS standard-mileage deduction estimate; downloadable trip log. |
| **AI-generated follow-up emails** | `Follow-up Emails` | Context-aware drafts for partners and clients; optional live Claude generation. |
| **Heat map of referral sources** | `Heat Map` | Geographic density of partners and completed work by segment. |
| **Partnership score** | everywhere | 0–100 score blending *predicted fit* with *referrals actually delivered*. |

## Run it locally

One command (installs deps, builds sample data if missing, launches the app):

```bash
./run.sh                 # add FRESH=1 to regenerate the sample data first
```

Or step by step:

```bash
pip install -r requirements.txt
python data/generate_data.py      # builds the synthetic sample dataset
streamlit run src/app.py          # opens the multi-page CRM
```

Streamlit prints a local URL (default http://localhost:8501). Navigate between
pages using the sidebar.

### Tests

```bash
python tests/test_app.py          # renders every page + checks core analytics
```

### AI follow-up emails

The email generator works **fully offline** with a context-aware template engine.
To have **Claude write the drafts** instead, set an API key before launching:

```bash
export ANTHROPIC_API_KEY=sk-ant-...
streamlit run src/app.py
```

It falls back to the built-in engine automatically if the key or SDK is missing.

## How the data fits together

Three linked CSV tables model the business:

- **`partners.csv`** — referral sources (one row per organization), with the raw
  1–5 fit criteria the score uses.
- **`clients.csv`** — the people/companies you serve, each optionally attributed to
  the partner who referred them.
- **`visits.csv`** — every appointment: date, service, fee (revenue), miles,
  payment status, and referral attribution.

The **partnership score** starts from a transparent predicted-fit model
(`src/scoring.py`) and, once a partner has sent real work, blends in their actual
referral count and revenue (`src/referrals.py`) — so proven partners rise above
merely promising ones.

## Structure

```
notary-partner-intelligence-dashboard/
├── data/
│   ├── generate_data.py   # builds the synthetic partners + clients + visits
│   ├── partners.csv       # referral sources
│   ├── clients.csv        # the people/businesses you serve
│   └── visits.csv         # appointment / signing log
├── src/
│   ├── app.py             # home / overview dashboard
│   ├── pages/             # Clients · Referral Partners · Referral Tracker ·
│   │                      #   Visits · Revenue · Mileage · Heat Map · Emails
│   ├── core.py            # shared loaders, constants, write-back, joins
│   ├── ui.py              # cached data loading + shared UI helpers
│   ├── scoring.py         # predicted partner-fit model + weights
│   ├── referrals.py       # referral attribution + blended partnership score
│   ├── visits.py          # revenue + mileage analytics
│   ├── clients.py         # client rollups + visit history
│   ├── emails.py          # AI-assisted follow-up email generator
│   ├── validation.py      # data-quality checks
│   └── reports.py         # outreach list + category summary (Markdown)
├── docs/
│   ├── SCORING_METHODOLOGY.md
│   ├── DATA_DICTIONARY.md
│   └── PORTFOLIO_AND_PRODUCT.md
├── requirements.txt
└── README.md
```

## Editable, not just a viewer

The **Clients** and **Visits** pages include add forms that write back to the CSV
files, so the sample set grows as you use it. Everything is plain CSV + Python —
no database, no vendor lock-in, no per-seat license.

## Notes & disclaimers

- The mileage deduction is an **estimate**; the IRS requires a contemporaneous log.
  Confirm the current-year rate and rules with a tax professional.
- Follow CAN-SPAM and your local rules before sending any outreach email.
- Only research prospects using **public** business contact information.

## Skills demonstrated

CRM data modeling · partner scoring & attribution · revenue/mileage analytics ·
geospatial heat maps · KPI dashboards · AI-assisted copywriting with graceful
fallback · data validation/governance · Python · pandas · Streamlit · Plotly ·
clear documentation.
