# Partner Distribution OS: Product Requirements Document

**Status:** Draft v2, December 2026 (v1: July 2026). Design only, not built. The changes are listed in the [design review](DESIGN_REVIEW.md). | **Owner:** Bhawna Mangla | **Type:** Self-directed portfolio project, not client or employer work

The problem is shared by businesses that sell financial products through partners: fixed deposit and bond platforms, insurance point-of-sale (POSP) networks, and lenders (NBFCs) that use sales agents (DSAs).

---

## 1. Problem statement

NBFCs, insurers, and fixed deposit and bond platforms sell regulated products through networks of people: DSAs, brokers and POSP agents. Each business needs the same five capabilities. It must verify who a partner is, pay them correctly, track their performance, catch fraud in the network, and keep them compliant. When these run on separate, partly manual systems, three things go wrong:

- Duplicate partner identities go undetected, which is a fraud exposure.
- Commission is worked out by hand, which is slow and error-prone.
- Partners keep selling after their certification has lapsed, which is a regulatory exposure.

**Closest published benchmark.** Mastercard's [Digital Merchant Onboarding report (April 2024)](https://www.mastercard.com/content/dam/mccom/shared/business/mastercad-services/mastercard-services-com/other/Mastercard_Digital_Merchant_Onboarding_report_April_2024.pdf) puts onboarding at 3-7 days for a traditional acquirer and 5-15 minutes for a payment facilitator. It covers *merchants* in Asia-Pacific, not sales partners, so it sets a direction here and does not prove the size of this problem.

**Who is affected:** operations and compliance teams who review applications and payout runs, and the partners themselves, who wait for approval and receive wrong payouts.

---

## 2. Goals

These are targets. Nothing has been measured.

| # | Goal | How we'll know |
|---|---|---|
| 1 | Make onboarding near-instant for a standard applicant | Median time from application to decision under 15 minutes |
| 2 | Stop duplicate identities being onboarded | More than 95% caught on a seeded test set of deliberate duplicates |
| 3 | Remove manual commission calculation | 100% of standard-tier transactions produce a correct payout with no manual step |
| 4 | Make a compliance lapse a hard block, not a report | 0 transactions processed for a partner with an expired certification |
| 5 | Give operations one source of truth | One dashboard answers who is active, expiring or suspicious |

---

## 3. Non-goals (v1)

- **Real KYC/KYB vendor integration.** v1 simulates verification with realistic rules. A live vendor is the first follow-up.
- **ML-based fraud scoring.** v1 uses rules a compliance team can read and defend. There is no labelled data to train a model on responsibly.
- **Complex commission structures** (slab bonuses, campaign incentives, blended rates). v1 proves the mechanism with one first-year and renewal model.
- **A partner mobile app.** v1 is web only.
- **Training or certification content.** v1 models how an expiry date blocks selling, not the coursework.

---

## 4. User stories

**Partner (applicant)**
- As a prospective partner, I want to register once and get a fast decision, so that I'm not waiting days to start earning.
- As an existing partner, I want to see my payout history and certification expiry, so that I can re-certify before I lose access.

**Compliance and operations admin**
- As an operations admin, I want applications screened for duplicates before they reach my queue, so that I only review the ambiguous ones.
- As an operations admin, I want active, dormant and expiring partners in one place, so that I don't check three systems to answer one question.
- As a compliance admin, I want a partner blocked the moment their certification expires, so that an uncertified partner never transacts.

**Fraud analyst**
- As a fraud analyst, I want to see which rule fired and the data behind it, so that I don't re-investigate from scratch.
- As a fraud analyst, I want payout spikes compared with the partner's own average, so that flags mean something for both small and large partners.

---

## 5. Requirements

### P0: must have

**Trust Engine**
- [ ] A partner registers with a type (individual or non-individual), contact details, region and an identifying document number
- [ ] The system compares PAN and phone separately with existing partners. The same PAN is a duplicate and can't be approved as a new partner. The same phone alone goes to review. The name is shown to the reviewer but never decides the result. Rejected applications are ignored, so a person can apply again
- [ ] Partner status follows the steps below, and every change is logged with who made it and why

| From | To | What has to be true | Who |
|---|---|---|---|
| `pending` | `verified` | Documents pass and there is no duplicate | System, or an admin after a review |
| `pending` or `verified` | `rejected` | Documents fail, or it is a duplicate. Final: the person applies again | Admin |
| `verified` | `active` | A valid certification is on file | System for low risk, admin for the rest |
| `active` | `suspended` | Certification expired, or fraud confirmed | System for expiry, admin for fraud |
| `suspended` | `active` | A new valid certification, and any fraud flag resolved | Admin |

- **Acceptance:** *given* two registrations with the same PAN and phone number, *when* the second is submitted, *then* it is flagged as a duplicate and not auto-approved, even if the name is spelled differently

**Payout Engine**
- [ ] Commission is calculated at the first-year or renewal rate for a completed transaction
- [ ] A new payout is rejected if the partner is not `active`. A payout already pending when the partner is suspended is `held`, and released when they return
- [ ] Every held or rejected payout carries a reason code
- **Acceptance:** *given* a `suspended` partner, *when* a transaction is submitted for payout, *then* it is rejected with a clear reason code

**Compliance Workflow**
- [ ] Every partner has a certification expiry date, and expiry moves them to `suspended`
- [ ] The expiry date is also checked on every transaction, so a lapse blocks at once and not at the next daily check
- **Acceptance:** *given* an expiry date that has passed, *when* the daily check runs, *then* the partner is suspended and pending payouts are held
- **Acceptance:** *given* a certification that expired yesterday and a daily check that has not run, *when* the partner submits a transaction, *then* it is blocked with the reason `cert_expired`

### P1: strengthens the MVP

**Dashboard**
- [ ] Partner list that can be filtered by status, product type and region
- [ ] Totals: active partners, payouts this period, certifications expiring in 30 days

**Fraud Detection**
- [ ] Flag a payout above 3x the partner's trailing average
- [ ] A detail view shows which rule fired and why

### P2: later, but don't design against it

- A real KYC/KYB vendor behind a clean interface
- Anomaly scoring as a second layer beside the rules
- Campaign-based incentives across several products
- A partner mobile app

---

## 6. Success metrics

**Leading (visible in a demo)**
- Median onboarding decision time: under 15 minutes
- Duplicate catch rate on seeded data: above 95%
- Standard transactions needing no manual payout step: 100%

**Lagging (after a real launch)**
- Fraud losses from duplicate or fake partner identities
- Incidents of partners transacting after expiry
- Cost per partner onboarded. The Mastercard report quotes about $250-350 per application for traditional acquirers and about $8 for payment facilitators. It does not name a source for those cost figures, so treat them as indicative.

---

## 7. Open questions

- **[Product]** Should near matches, such as two swapped digits in a phone number, also go to review? v2 matches PAN and phone exactly.
- **[Compliance]** Does an expired partner get a grace period, or is it a hard cut-off? This is a policy decision, not an engineering one.
- **[Engineering]** At what partner count does SQLite slow down the dashboard queries?
- **[Data]** What is a "trailing average": the last 3 periods, or 6?

---

## 8. Phasing

- **Week 1:** Trust Engine and Payout Engine v1 (the P0 core)
- **Week 2:** dashboard, fraud rules, compliance workflow, demo data
- **After the MVP:** a KYC vendor sandbox, then a second fraud rule using a simple statistical model
