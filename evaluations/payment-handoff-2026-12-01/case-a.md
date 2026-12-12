# Case A

Transaction history from the payment system for SYN-EDIT-01. The operator confirms the history includes all collection transactions for this order from order creation through 17:05 on 30 November 2026. The export supplies payment events and omits the authorization lifecycle status history.

| Transaction ID | Type | Status | Amount (MXN) | Processed at (UTC−06:00) | Parent |
|---|---|---|---:|---|---|
| SALE-ORIG | SALE | SUCCESS | 2499.00 | 30 Nov 2026 13:00 | |
| AUTH-001 | AUTHORIZATION | SUCCESS | 699.00 | 30 Nov 2026 14:30 | |
| CAP-001 | CAPTURE | SUCCESS | 699.00 | 30 Nov 2026 17:01 | AUTH-001 |

The order system reports no adjustments or other charges between 14:15 and 17:00. No provider balance, payout or bank records are supplied.
