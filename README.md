# Notary Partnership Intelligence Dashboard — The Notary PM

A data tool that helps a notary business answer one question: **which local
organizations are the best potential referral partners, and who should I contact
first?**

It scores potential partners, maps them, tracks outreach, and checks its own data
quality — so business development runs on evidence instead of guesswork.

> **Data note:** The included data is **100% synthetic sample data**. It contains
> no real businesses or contacts. Replace it with your own research using only
> **public business contact information** (see `docs/DATA_DICTIONARY.md`).

---

## What it does

- **Scores every partner 0–100** using a transparent, adjustable model that
  weights referral likelihood and notary need most heavily (`src/scoring.py`).
- **Maps partners** across your service area, colored by priority tier.
- **Ranks your top targets** and generates a **"next best actions"** call list.
- **Breaks down opportunity by category** so you see where to focus.
- **Validates the data** — flags un-contactable, unverified, or out-of-range records.
- **Tracks outreach** through a simple status funnel.

## Run it locally

Same three commands as any project in this style:

```bash
pip install -r requirements.txt
python data/generate_data.py
streamlit run src/app.py
```

## Structure

```
notary-partner-intelligence-dashboard/
├── data/
│   ├── generate_data.py   # builds the synthetic partner list
│   └── partners.csv       # the data (one row per organization)
├── src/
│   ├── app.py             # the dashboard (5 tabs, filters, KPIs)
│   ├── scoring.py         # the partner scoring model + weights
│   ├── validation.py      # data-quality checks
│   └── reports.py         # outreach list + category summary
├── docs/
│   ├── SCORING_METHODOLOGY.md
│   ├── DATA_DICTIONARY.md
│   └── PORTFOLIO_AND_PRODUCT.md
├── requirements.txt
└── README.md
```

## Skills demonstrated

Business analysis · partner scoring model design · data validation/governance ·
geospatial visualization · KPI dashboards · outreach workflow design · Python ·
pandas · Streamlit · Plotly · clear documentation.
