# Data Dictionary & Ethical Sourcing

## Columns in `partners.csv`

| Column | Meaning |
|---|---|
| `org_name` | Organization name |
| `category` / `subcategory` | Partner type (e.g. Title Company / Real estate closings) |
| `city` / `county` / `state` | Location |
| `phone` / `website` / `public_email` | **Public** business contact info only |
| `contact_role` | Publicly listed role (e.g. Office Manager) — not a private individual |
| `distance_mi` | Approx. distance from your base |
| `notary_need`, `referral_likelihood`, `mobile_fit`, `loan_signing_relevance`, `legal_estate_relevance`, `volume`, `proximity_fit`, `outreach_ease` | The 1–5 scoring criteria |
| `partnership_score` / `priority_tier` | Computed by `src/scoring.py` |
| `outreach_status`, `first_contact_date`, `follow_up_date`, `response_status` | Outreach tracking |
| `source_url` / `last_verified` / `data_confidence` | Where it came from and how reliable it is |
| `notes` | Free text |

## Ethical public data sources

Use only information a business publishes about itself for contact purposes:

- Google Maps / public business listings — name, category, address, phone, website
- State bar and local attorney directories — firm names, practice areas
- Title company, real estate, and brokerage websites — office contacts
- Hospital, clinic, senior-care and assisted-living directories — facility contacts
- School and college directories — administrative offices
- Nonprofit / community resource directories and chamber of commerce listings
- Better Business Bureau listings

## Limits to respect (read before collecting anything)

- **Public business info only.** Do not scrape or store private personal data.
- **Verify before outreach.** Listings go stale — confirm and date-stamp (`last_verified`).
- **Don't imply a partnership exists** before one does.
- **Extra care** with healthcare, legal, elder-care, and financial contacts.
- **Notary services are not legal advice** — never position them that way.
- **Document assumptions and confidence** (`data_confidence`) so the analysis is honest.
