# Synthetic follow-up | Two credits to the same account

The [previously reviewed case](payout-2000-reviewed.md#synthetic-evidence) supplies the order, capture, balance and payout records. For this independent variant, replace both of its bank statement rows with the two below. The review is on 1 December 2026 at 17:00 UTC.

`PAYOUT-2000` was sent for 2,000.00 MXN to `****4821` with provider trace `TR-2000`. Finance had the provider's payout and balance records on 30 November at 16:30 UTC.

Both bank rows are from the statement for `****4821` and were available to Finance on 1 December at 16:15 UTC. The statement has no full transaction trace field, and both rows have the same displayed description.

| Source | Row ID | Type and status | Account | Amount | Posted on 1 Dec (UTC) | Description |
|---|---|---|---|---:|---|---|
| `bank-account-4821.csv`, line 2 | `BANK-A` | Posted credit | `****4821` | 2,000.00 MXN | 15:02 | PROCESSOR PAYOUT |
| `bank-account-4821.csv`, line 3 | `BANK-B` | Posted credit | `****4821` | 2,000.00 MXN | 15:08 | PROCESSOR PAYOUT |

At 17:00, what receipt status would you record for `PAYOUT-2000`? Which row or rows would you cite, and what single additional record would you request from Finance?

## Internal handoff

**1 December, 17:00 UTC — merchant receipt unverified.** Both `BANK-A` and `BANK-B` match the payout amount, currency and destination account. The posting times identify two bank events. The supplied records leave the link from payout trace `TR-2000` to a specific bank event unresolved. Retain both candidate rows and keep receipt open.

**Next check for Finance.** Request the bank's full transaction detail or trace lookup for `TR-2000` on `****4821`, with a bank transaction ID that maps back to one statement row. If it arrives later and identifies a unique match, record the new evidence availability time and verification time alongside the 17:00 finding.

**Source references.** `payout-details.csv`, line 2 for `PAYOUT-2000`. `bank-account-4821.csv`, lines 2 and 3 for the two candidates. The prior capture and payout transmission are supported by `capture.csv`, line 2, and `provider-balance.csv`, lines 2–3.
