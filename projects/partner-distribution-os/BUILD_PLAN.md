# Partner Distribution OS: build plan

July 2026. This is a plan. The product has not been built.

## Build order

Everything downstream needs a Partner record that exists and can be trusted, so that comes first.

| Order | Module | Depends on | Why here |
|---|---|---|---|
| 1 | **Trust Engine** (registration, verification, duplicate check) | Nothing | Every other module reads the Partner record it creates |
| 2 | **Payout Engine** | Trust Engine | You can't pay a partner who doesn't exist yet |
| 3 | **Dashboard** | Trust and Payout | Needs real data from 1 and 2 to show anything |
| 4 | **Fraud Detection** | Trust and Payout | A spike means nothing without a history to compare with |
| 5 | **Compliance Workflow** | Trust Engine | A feedback loop: it changes a partner's status when certification lapses |

## Two-week MVP

Depth on the Trust Engine, thin slices of everything else.

| Day | Deliverable |
|---|---|
| 1 | Data model agreed; FastAPI, SQLite and Pydantic skeleton |
| 2 | Registration endpoint and form for individual and non-individual partners |
| 3 | Simulated verification (PAN and Aadhaar format checks) and duplicate check |
| 4 | Status flow `pending → verified → active → suspended`, with approval rules |
| 5 | Payout engine v1: first-year and renewal rates on seeded transactions |
| 6-7 | Dashboard: partner list, status, active or dormant, total paid, filters |
| 8 | Two fraud rules: duplicate identity, and a payout above 3x the trailing average |
| 9 | Compliance slice: an expired partner is flagged and blocked |
| 10 | Demo data for 30-50 partners, with planted duplicates, spikes and expiries |

## Deliberately cut

- **Real KYC/KYB APIs:** simulated, with a clean place to plug in a vendor
- **Real IRDAI or RBI training content:** only the expiry date is modelled
- **ML fraud scoring:** rules are easier to explain at this stage

## Stack

Python and FastAPI, Pydantic for validation, SQLite (Postgres later), Streamlit for the dashboard.

## Which module owns what

- **Trust Engine** owns `Partner` and `VerificationRecord`
- **Payout Engine** owns `Transaction` and `Payout`, and reads `Partner.status`
- **Dashboard** reads every table
- **Fraud Detection** reads `Partner` and `Payout`, and writes `FraudFlag`
- **Compliance Workflow** owns `ComplianceRecord`, and sets `Partner.status` to `suspended` on expiry

The data model is in [models.py](models.py).
