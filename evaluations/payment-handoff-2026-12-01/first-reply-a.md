# Finance handoff — Case A (synthetic)

At the 30 November 2026 17:00 snapshot (UTC−06:00), order SYN-EDIT-01 had an additional 699.00 MXN due. The order total rose from 2,499.00 MXN at 14:00 (`before.csv`, line 2) to 3,198.00 MXN at 17:00 (`after.csv`, line 2) following the 14:15 edit. The original successful sale `SALE-ORIG` collected 2,499.00 MXN at 13:00, and the order system reports no other adjustments or charges through 17:00.

- **Authorization.** `AUTH-001` successfully authorized 699.00 MXN at 14:30 on 30 November. Its exact state at 17:00 is unverified because the export omits authorization lifecycle history.
- **Collection.** The payment history is complete through 17:05. It shows zero additional collection at 17:00 and a successful 699.00 MXN capture at 17:01. `CAP-001` links to `AUTH-001` and covers the full increase. As of the 2 December 12:00 review (UTC−06:00), the evidence confirms that capture occurred after the snapshot.
- **Provider settlement and bank receipt.** Both remain unverified as of the review. The supplied records end at the capture and contain no provider balance, payout or bank entry.

**Next check for Payments.** Retrieve the provider balance entry linked to `CAP-001` as of the review cutoff, including the gross amount, fees, net amount and any payout ID.

Source references (retain this line when forwarding): SYN-EDIT-01 order [left "before.csv" L2, right "after.csv" L2]
