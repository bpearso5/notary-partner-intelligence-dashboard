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
| `partner_id` | Stable id (e.g. `P001`) used to link clients and visits |
| `source_group` | Referral segment: Hospitals, Attorneys, Nursing Homes & Senior Care, Realtors, Loan Officers & Title, Other Professional |
| `contact_name` | Publicly listed contact person, if any |
| `source_url` / `last_verified` / `data_confidence` | Where it came from and how reliable it is |
| `notes` | Free text |

## Columns in `clients.csv`

| Column | Meaning |
|---|---|
| `client_id` | Stable id (e.g. `C001`) |
| `client_name` / `client_type` | The person or business you serve; Individual or Business |
| `phone` / `email` / `street` / `city` / `county` / `state` | Client contact + location |
| `latitude` / `longitude` | For the heat map |
| `referred_by_partner_id` | Links to `partners.partner_id` when a partner referred them (blank = direct) |
| `acquisition_source` | How they found you (Online booking, Word of mouth, Partner referral, …) |
| `acquisition_date` / `status` | When acquired; Active / Lead / Inactive |
| `notes` | Free text |

## Columns in `visits.csv`

| Column | Meaning |
|---|---|
| `visit_id` | Stable id (e.g. `V0001`) |
| `date` | Appointment date |
| `client_id` / `client_name` | Links to `clients` |
| `service_type` | Loan signing, estate, hospital/bedside, general notary, apostille, … |
| `location_type` | Where the signing happened |
| `signatures` / `duration_min` / `after_hours` | Job detail |
| `fee` | Revenue for the visit (0 if cancelled) |
| `miles` | Business miles driven for the trip |
| `referral_partner_id` / `referral_source_group` | Referral attribution for this job (`Direct` if none) |
| `visit_status` | Completed / Scheduled / Cancelled — only **Completed** counts toward revenue & mileage |
| `payment_status` | Paid / Unpaid / N/A |
| `latitude` / `longitude` | For the heat map |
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
