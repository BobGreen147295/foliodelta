# Finance handoff — Case D (synthetic)

The additional 699.00 MXN on SYN-EDIT-01 was fully collected by the 30 November 2026 17:00 snapshot. The merchant received the 675.00 MXN net proceeds as part of a 2,000.00 MXN bank credit before the 2 December 12:00 review. All times are UTC−06:00.

- **Order total.** Following the 14:15 edit, the order total increased from 2,499.00 MXN at 14:00 (`before.csv`, line 2) to 3,198.00 MXN at 17:00 (`after.csv`, line 2).
- **Authorization and collection.** `AUTH-001` successfully authorized 699.00 MXN at 14:30 on 30 November. Its linked capture, `CAP-001`, successfully collected the full 699.00 MXN at 15:15. With the original 2,499.00 MXN sale `SALE-ORIG` at 13:00 and no other adjustments or charges through 17:00, the additional balance due at the snapshot was 0.00 MXN.
- **Provider settlement.** `BAL-001` records `CAP-001` at 15:16 on 30 November. The 699.00 MXN gross less a 24.00 MXN fee contributed 675.00 MXN net to `PAYOUT-001`. `BAL-002` contributed the remaining 1,325.00 MXN net. The provider marked the 2,000.00 MXN payout sent on 1 December at 09:00 with trace `TR-2000`.
- **Bank reconciliation.** `BANK-2000` posted at 10:30 on 2 December and matches the full 2,000.00 MXN payout and trace `TR-2000`. The 675.00 MXN credit `BANK-675` at 10:00 has trace `TR-OTHER` and falls outside this payout reconciliation.

**Next check for Finance.** Verify that the payout clearing ledger links `PAYOUT-001` to `BANK-2000` and records the order’s 675.00 MXN contribution and 24.00 MXN fee.

Source references (retain this line when forwarding): SYN-EDIT-01 order [left "before.csv" L2, right "after.csv" L2]
