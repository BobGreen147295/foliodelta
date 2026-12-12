# FolioDelta | Finance handoff for SYN-EDIT-01

**Synthetic case.** All times are UTC−06:00.

**Recommendation for Finance:** The 2,000.00 MXN payout can be closed against bank row `BANK-2` as of **2 December 2026 at 12:00**, subject to your review. Bank receipt was unverified at the 30 November 17:00 order cutoff.

## What was known at the 30 November 17:00 cutoff

- **Order change.** FolioDelta found a **+699.00 MXN** increase in the declared order total. `before.csv`, line 2, shows 2,499.00 MXN at 14:00. `after.csv`, line 2, shows 3,198.00 MXN at 17:00.
- **Collection.** `SALE-ORIG` confirmed the original 2,499.00 MXN at 13:00. `AUTH-001` authorized 699.00 MXN at 14:30. Its linked successful capture `CAP-001` collected the 699.00 MXN at 15:15. The complete payment and order records through 17:00 support a **0.00 MXN balance**.

## Evidence obtained after the cutoff

| Obtained at | Records | What they establish |
|---|---|---|
| 1 Dec 09:10 | `CAP-001 → BAL-001 → PAYOUT-001`, plus `BAL-002` | `BAL-001` contributes 675.00 MXN after a 24.00 MXN fee. With the 1,325.00 MXN from `BAL-002`, the provider sent a 2,000.00 MXN payout to `****4821` under trace `TR-2000`. Bank receipt still required bank evidence. |
| 2 Dec 10:45 | Bank statement rows `BANK-1` and `BANK-2` | Both are posted 2,000.00 MXN credits at 10:30 on 2 December. `BANK-1` is on `****6914`. `BANK-2` is on the payout's destination account `****4821` and is the candidate for trace verification. |
| 2 Dec 11:05 | `TRACE-DETAIL-02` | The bank confirms that `BANK-2` on `****4821` carries `TR-2000`. The destination account, full 2,000.00 MXN amount, currency, and trace establish a unique match to `PAYOUT-001`. |

**Closure record to retain.** At the 2 December 12:00 review, cite `PAYOUT-001`, `BANK-2`, and `TRACE-DETAIL-02` for the full bank match. Retain `BAL-001` as evidence of the order's 675.00 MXN contribution within that batch. If the recipient cannot establish a unique account and payout match from the records, keep bank receipt open and request the missing bank detail.

Source references (retain this line when forwarding): SYN-EDIT-01 order [left "before.csv" L2, right "after.csv" L2]
