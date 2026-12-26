# Design review: seven gaps, fixed in v2

26 December 2026. I checked the July PRD against the data model and the diagram, with Claude's help. The review found six gaps, and fixing them turned up a seventh. All seven are fixed in the design. The product itself is still not built.

| # | Gap in v1 | Why it mattered | Fix in v2 |
|---|---|---|---|
| 1 | The duplicate check hashed name, phone and PAN together | Change one letter of the name and the duplicate gets through | PAN and phone are compared separately. The name never decides |
| 2 | The PRD said payouts are "held", but `Payout` had no such status | A held payout looked the same as one waiting to be paid | Added `held` and `rejected` |
| 3 | No field for the reason a payout was refused | Operations couldn't tell a partner why they weren't paid | Added `reason_code` to `Payout` and `Transaction` |
| 4 | The dashboard filtered by region; `Partner` had none | The filter couldn't be built | Added `region` |
| 5 | Nothing said how a partner becomes `active`, or returns from `suspended` | A partner who re-certified had no way back | Every step now has a condition and an owner, and is logged in `StatusChange` |
| 6 | Expiry was checked once a day | A partner could sell between expiry and the next check | The date is also checked on every transaction |
| 7 | A failed application had no status | It would stay `pending` forever | Added `rejected`, which is final |

Gaps 1, 5, 6 and 7 are written as rules in [rules.py](rules.py) and tested in [test_rules.py](test_rules.py). The tests check the logic on made-up partners, not a working system.

**Trade-off in gap 1:** families and small offices often share a phone, so a phone match goes to a person and doesn't block. That means more manual review, but fewer genuine partners turned away.
