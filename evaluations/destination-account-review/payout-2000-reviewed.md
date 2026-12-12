# PAYOUT-2000 | Synthetic case reviewed on 1 December 2026

The table and handoff below are the synthetic case content sent for the external review. The evidence uses UTC throughout.

## Synthetic evidence

| Source | Record |
|---|---|
| `before-edit.csv`, line 2 | Nov 18, 09:00 order snapshot: `SYN-EDIT-01`, 2,499.00 MXN. |
| `after-edit.csv`, line 2 | Nov 18, 17:00 order snapshot: same order, 3,198.00 MXN. |
| `capture.csv`, line 2 | `CAP-001`, linked to `AUTH-001`: successful capture of 699.00 MXN on Nov 18 at 15:15. Available to Finance at 15:20. |
| `provider-balance.csv`, lines 2–3 | `BAL-001` links `CAP-001` to `PAYOUT-2000`. The capture contributes 675.00 MXN net after a 24.00 MXN fee. Other activity contributes 1,325.00 MXN net to the same batch. |
| `payout-details.csv`, line 2 | `PAYOUT-2000`: 2,000.00 MXN sent Nov 30 at 16:00 to `****4821`, trace `TR-2000`. The payout and balance records were available to Finance on Nov 30 at 16:30 UTC. |
| `bank-account-7346.csv`, line 2 | `BANK-2000-OTHER`: 2,000.00 MXN posted to `****7346`, trace `TR-2291`, Dec 1 at 15:02. Statement available to Finance at 16:15. |
| `bank-account-4821.csv`, line 2 | `BANK-2000`: 2,000.00 MXN posted to `****4821`, trace `TR-2000`, Dec 1 at 15:08. Statement available to Finance at 17:30. |

Compare the evidence available at **17:00** and **18:00 on Dec 1**.

## Finance handoff

- **Order and collection:** The CLI comparison shows a 699.00 MXN increase on line 2 of both order CSVs. Separately, `capture.csv` line 2 confirms that the additional 699.00 MXN had been collected by the Nov 18 17:00 order snapshot.
- **Dec 1, 17:00: merchant receipt unverified.** The 2,000.00 MXN payout was sent, but the available bank credit is for a different account and trace. Keep receipt open and request the `****4821` statement for `TR-2000`.
- **Dec 1, 18:00: receipt verified for this payout.** `BANK-2000` in `bank-account-4821.csv` line 2 uniquely matches `payout-details.csv` line 2 on the full amount, currency, destination account and trace. The credit posted at 15:08. Finance only obtained the statement at 17:30, so it could not verify receipt at 17:00.

The CLI compares order totals and cites the source rows. The payment and bank conclusions in this handoff come from reviewing the separately supplied synthetic records.
