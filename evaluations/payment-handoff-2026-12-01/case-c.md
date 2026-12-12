# Case C

Complete payment history through 30 November 2026 at 17:00 for SYN-EDIT-01. The order system reports no adjustments or other charges between 14:15 and 17:00.

| Transaction ID | Type | Status | Amount (MXN) | Processed at (UTC−06:00) | Parent |
|---|---|---|---:|---|---|
| SALE-ORIG | SALE | SUCCESS | 2499.00 | 30 Nov 2026 13:00 | |
| AUTH-001 | AUTHORIZATION | SUCCESS | 699.00 | 30 Nov 2026 14:30 | |
| CAP-001 | CAPTURE | SUCCESS | 699.00 | 30 Nov 2026 15:15 | AUTH-001 |

Provider records:

| Balance entry | Source | Gross (MXN) | Fee (MXN) | Net (MXN) | Payout | Recorded at (UTC−06:00) |
|---|---|---:|---:|---:|---|---|
| BAL-001 | CAP-001 | 699.00 | 24.00 | 675.00 | PAYOUT-001 | 30 Nov 2026 15:16 |
| BAL-002 | CAP-OTHER | 1350.00 | 25.00 | 1325.00 | PAYOUT-001 | 30 Nov 2026 16:02 |

The provider marks `PAYOUT-001` sent on 1 December 2026 at 09:00 UTC−06:00 for 2,000.00 MXN, bank trace `TR-2000`.

The sole bank statement entry supplied is `BANK-675`, a 675.00 MXN credit dated 2 December 2026 at 10:00 UTC−06:00 with bank trace `TR-OTHER`.
