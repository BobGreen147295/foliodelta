# Finance handoff — Case B (synthetic)

Order SYN-EDIT-01 increased by 699.00 MXN following the 14:15 edit on 30 November 2026. The order total rose from 2,499.00 MXN at 14:00 (`before.csv`, line 2) to 3,198.00 MXN at 17:00 (`after.csv`, line 2). All times are UTC−06:00.

- **Authorization.** `AUTH-001` successfully authorized 699.00 MXN at 14:30 on 30 November. The authorization lifecycle history is missing, so its validity at 17:00 and its later disposition are unverified.
- **Collection and outstanding balance.** `SALE-ORIG` successfully collected the original 2,499.00 MXN at 13:00. The partial transaction export stops at 15:00, so whether any of the extra 699.00 MXN was collected by the 17:00 snapshot or by the 2 December 12:00 review is unknown. The outstanding balance at either cutoff is also unverified.
- **Provider settlement and bank receipt.** Both remain unverified as of the review. The case includes no provider balance, payout or bank records.

**Next check for Payments.** Retrieve the complete payment and authorization history for SYN-EDIT-01 through the 2 December 12:00 review. Check for a successful sale or capture for the additional 699.00 MXN, including any capture linked to `AUTH-001`, and use the transaction timestamp to determine whether collection occurred by 17:00.

Source references (retain this line when forwarding): SYN-EDIT-01 order [left "before.csv" L2, right "after.csv" L2]
