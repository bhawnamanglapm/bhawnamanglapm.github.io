# Design review: gaps to fix before building

26 December 2026. The PRD was checked against the data model and the diagram, with Claude's help. The July design is unchanged; these are the fixes it needs.

| # | Gap | Why it matters | Proposed fix |
|---|---|---|---|
| 1 | The duplicate check hashes name, phone and PAN together | Change one letter of the name and the hash no longer matches, so the P0 acceptance test (same PAN and phone) can fail | Match PAN and phone separately. Use name similarity only to rank cases for review |
| 2 | The PRD says pending payouts are "held", but `Payout` has only pending, paid and clawed_back | A held payout looks the same as one waiting to be paid | Add `held` and `rejected` statuses |
| 3 | The PRD asks for a reason code on a rejected payout; the model has no field for it | Operations can't tell a partner why they weren't paid | Add `reason_code` to `Payout` |
| 4 | The dashboard filters by region; `Partner` has no region | The filter can't be built | Add `region`, or drop the filter from v1 |
| 5 | Nothing says what moves a partner from `verified` to `active`, or out of `suspended` | A partner who re-certifies has no way back | Define both steps, who approves them, and log each change |
| 6 | Expiry is checked once a day, but the goal is zero transactions after expiry | A partner can sell between expiry and the next check | Check the expiry date at transaction time as well |
