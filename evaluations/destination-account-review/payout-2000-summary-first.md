# PAYOUT-2000 | Finance handoff with a summary

Summary-first revision prepared after the external review. All dates are in 2026 and all times are UTC. [Synthetic evidence reviewed](payout-2000-reviewed.md#synthetic-evidence)

## Reconciliation summary

- **Payout.** `PAYOUT-2000`, 2,000.00 MXN to `****4821`, trace `TR-2000` (`payout-details.csv`, line 2).
- **1 Dec, 17:00 — receipt unverified.** Excluded `BANK-2000-OTHER` (`bank-account-7346.csv`, line 2). Its account `****7346` and trace `TR-2291` differ from the payout. Request the `****4821` statement for `TR-2000`.
- **1 Dec, 18:00 — receipt verified.** Matched `BANK-2000` (`bank-account-4821.csv`, line 2) by full amount, currency, destination account and trace. The credit posted at 15:08 and the statement reached Finance at 17:30.

## Finance handoff

- **Order and collection:** The CLI comparison shows a 699.00 MXN increase on line 2 of both order CSVs. Separately, `capture.csv` line 2 confirms that the additional 699.00 MXN had been collected by the Nov 18 17:00 order snapshot.
- **Dec 1, 17:00: merchant receipt unverified.** The 2,000.00 MXN payout was sent, but the available bank credit is for a different account and trace. Keep receipt open and request the `****4821` statement for `TR-2000`.
- **Dec 1, 18:00: receipt verified for this payout.** `BANK-2000` in `bank-account-4821.csv` line 2 uniquely matches `payout-details.csv` line 2 on the full amount, currency, destination account and trace. The credit posted at 15:08. Finance only obtained the statement at 17:30, so it could not verify receipt at 17:00.

The CLI compares order totals and cites the source rows. The payment and bank conclusions in this handoff come from reviewing the separately supplied synthetic records.
