# FolioDelta product validation | Synthetic evidence

**One case, one written review.** For order `SYN-EDIT-01`, can Finance identify the correct bank credit and decide whether the payout can be closed? Please check whether the handoff makes clear what was known at the order cutoff and what was obtained later.

All names, records, references and masked account endings in this packet are fictional. All dates and times below use UTC−06:00. The order cutoff is **30 November 2026 at 17:00**. The later review is **2 December 2026 at 12:00**.

## Order and payment records available at the cutoff

The two order snapshots are from the same store, `SYN-STORE-MX-01`, for merchant `SYN-MERCHANT-01`, with the same filters and order identifiers. The amount field is the order total. The order timeline records a 699.00 MXN add-on at 14:15. The payment history is complete through 17:00, and the order timeline shows no other adjustments through that cutoff.

`before.csv` — snapshot at 14:00 on 30 November 2026

```csv
order_id,created_at,total,currency
SYN-EDIT-01,2026-11-30T12:50:00-06:00,2499.00,MXN
```

`after.csv` — snapshot at 17:00 on 30 November 2026

```csv
order_id,created_at,total,currency
SYN-EDIT-01,2026-11-30T12:50:00-06:00,3198.00,MXN
```

| Payment record | Event | Status | Amount | Processed on 30 Nov | Parent |
|---|---|---|---:|---|---|
| `SALE-ORIG` | Sale | Success | 2,499.00 MXN | 13:00 | |
| `AUTH-001` | Authorization | Success | 699.00 MXN | 14:30 | |
| `CAP-001` | Capture | Success | 699.00 MXN | 15:15 | `AUTH-001` |

## Provider records obtained later

This provider export was obtained on **1 December at 09:10**.

| Balance entry | Source transaction | Gross | Fee | Net | Payout |
|---|---|---:|---:|---:|---|
| `BAL-001` | `CAP-001` | 699.00 MXN | 24.00 MXN | 675.00 MXN | `PAYOUT-001` |
| `BAL-002` | `CAP-OTHER` | 1,350.00 MXN | 25.00 MXN | 1,325.00 MXN | `PAYOUT-001` |

| Payout | Merchant | Destination account | Amount | Status | Sent at | Provider trace |
|---|---|---|---:|---|---|---|
| `PAYOUT-001` | `SYN-MERCHANT-01` | `****4821` | 2,000.00 MXN | Sent | 1 Dec 09:00 | `TR-2000` |

## Bank records obtained later

The statement extract was obtained on **2 December at 10:45**. These are distinct accounts belonging to the same synthetic merchant. The extract gives a shared statement description and omits the full trace.

| Statement row | Account | Amount | Type and status | Posted at | Statement description |
|---|---|---:|---|---|---|
| `BANK-1` | `****6914` | 2,000.00 MXN | Posted credit | 2 Dec 10:30 | PROCESSOR PAYOUT |
| `BANK-2` | `****4821` | 2,000.00 MXN | Posted credit | 2 Dec 10:30 | PROCESSOR PAYOUT |

The bank's transaction detail `TRACE-DETAIL-02`, obtained on **2 December at 11:05**, identifies statement row `BANK-2`, receiving account `****4821`, and full trace `TR-2000`.
