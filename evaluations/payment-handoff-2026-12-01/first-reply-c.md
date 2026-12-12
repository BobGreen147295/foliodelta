# Finance handoff — Case C (synthetic)

The additional 699.00 MXN on SYN-EDIT-01 was fully collected by the 30 November 2026 17:00 snapshot. The order total rose from 2,499.00 MXN at 14:00 (`before.csv`, line 2) to 3,198.00 MXN at 17:00 (`after.csv`, line 2) following the 14:15 edit. The provider sent the payout that includes the capture, and bank receipt is unverified as of the 2 December 12:00 review. All times are UTC−06:00.

- **Authorization and collection.** `AUTH-001` successfully authorized 699.00 MXN at 14:30 on 30 November. The full authorized amount was successfully captured at 15:15 by `CAP-001`, which links to `AUTH-001`. With the original 2,499.00 MXN sale `SALE-ORIG` at 13:00 and no other adjustments or charges through 17:00, the additional balance due at the snapshot was 0.00 MXN.
- **Provider settlement.** `BAL-001` records `CAP-001` at 15:16 on 30 November. The 699.00 MXN gross less a 24.00 MXN fee contributed 675.00 MXN net to `PAYOUT-001`. The other balance entry, `BAL-002`, contributed 1,325.00 MXN net, bringing the payout to 2,000.00 MXN. The provider marked it sent on 1 December at 09:00 with trace `TR-2000`.
- **Bank reconciliation.** The supplied `BANK-675` credit at 10:00 on 2 December has trace `TR-OTHER`. Its 675.00 MXN amount equals the order’s net contribution, but both the amount and trace differ from the full payout.

**Next check for Finance.** Look up the bank posting for the full 2,000.00 MXN payout using trace `TR-2000` and the 1 December send date. Confirm the credit’s amount, currency and posting time through the review cutoff.

Source references (retain this line when forwarding): SYN-EDIT-01 order [left "before.csv" L2, right "after.csv" L2]
