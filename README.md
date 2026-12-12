# FolioDelta

**Trace an order export discrepancy to the rows an operator should check first.** FolioDelta compares two same-store CSVs locally, ranks changes by their absolute contribution to the difference, and produces an English handoff or structured JSON. It works with a coding agent or directly in a terminal.

For an example, a finance colleague notices that two exports each contain three orders, yet the second total is $46.50 lower. Which records should someone open? Is there enough evidence to attribute the difference to refunds?

## Try the fictional case

Clone the repo and run from its root with Python 3.10 or later. On Windows, `py -3` can replace `python`. The comparison uses the Python standard library.

```sh
git clone https://github.com/BobGreen147295/foliodelta.git
cd foliodelta
python skills/foliodelta/scripts/compare.py skills/foliodelta/examples/before.csv skills/foliodelta/examples/after.csv
```

| First checks | File evidence | Contribution |
|---|---|---:|
| DEMO-721 | Before, line 4 only | −60.00 USD |
| DEMO-723 | After, line 5 only | +18.50 USD |
| DEMO-720 | Line 2 in both files, total falls from 84.75 to 79.75 | −5.00 USD |

The totals are 169.75 and 123.25 USD. Those three changes account for the −46.50 USD file difference. To investigate a refund claim, check the export filters and consult the order's refund transactions. The exports alone leave that explanation open.

For a team handoff, the report also groups **all** affected orders, including those beyond the first ten displayed. Each group shows its count, increases and decreases separately, a suggested colleague and the evidence to request. This makes offsetting changes visible even when the grand total matches. [Merchant handoff scenarios](skills/foliodelta/references/merchant-handoff.md)

The handoff starts with the number of order keys shared by both files and the counts unique to each side. When both have orders but no keys match, the first check is the store, identifier format and export windows. Otherwise the demo points the operator to DEMO-721 on line 4 of the left file.

### Find a payment change when the order total stays the same

Try the two synthetic furniture order snapshots from [November 30](skills/foliodelta/examples/deposit-nov30.csv) and [December 10](skills/foliodelta/examples/deposit-dec10.csv).

```sh
python skills/foliodelta/scripts/compare.py skills/foliodelta/examples/deposit-nov30.csv skills/foliodelta/examples/deposit-dec10.csv --finance-reply --amount-metric order-total
```

On line 2 of both files, `SYN-DEPOSIT-01` stays at 3,000.00 USD. `Financial Status` changes from `partially_paid` to `paid` and `Paid at` gains a timestamp. Check the successful payment transactions to determine what was collected by the cutoff. The order exports alone leave the final payment amount and bank receipt unverified.

For an intermediate installment the status may stay `partially_paid`. When both exports supply `Outstanding Balance`, a change from 1,500.00 to 500.00 USD flags the order even if its total and payment timestamp stay the same. A blank or missing balance is skipped. Verify the reason for the reduction against the source transactions.

### Review recorded refunds

To check the refund explanation in the same demo, rerun the command above with `--review-refunds`. DEMO-722 has the same 25.00 USD order total on both sides, while its recorded refund changes from 0.00 to 6.25 USD. Two shared orders have comparable refund values; two one-sided orders are excluded. The 6.25 USD observation is separate from the −46.50 USD order-total difference. Payment status and date still require the underlying transactions.

## Use with Codex

```sh
npx skills add BobGreen147295/foliodelta --skill foliodelta -a codex
```

Open the target project in a new agent session and ask:

> Use $foliodelta on the bundled example. Finance thinks refunds explain the lower total. Give me an English handoff with source lines and the next check.

For a manual project install, copy the complete `skills/foliodelta` directory into your project's `.agents/skills/`. The installed directory includes the executable script, input contract and demo. [Skill definition](skills/foliodelta/SKILL.md)

## Use on a business task

Start with two exports you are authorized to compare. The files can be outside this repository. Keep their order explicit. To produce a report for local review, run:

```sh
python skills/foliodelta/scripts/compare.py "first export.csv" "second export.csv" > handoff.txt
python skills/foliodelta/scripts/compare.py "first export.csv" "second export.csv" --json
python skills/foliodelta/scripts/compare.py "first export.csv" "second export.csv" --finance-reply --review-refunds
```

The Finance reply shows the reconciliation status, observed file evidence, possible causes and what
to check before closing. To label the exports, pass `--left-exported-at` and `--right-exported-at`
with the operator's snapshot times (include dates and time zones when known), and `--left-date-range`
and `--right-date-range` with the date filters actually applied. Omitted values appear as
“not provided”; these labels are not inferred from order creation times and do not confirm comparability.
Use `--amount-metric order-total` or `--amount-metric net-paid-after-refunds` only when both
inputs use that definition. The reply labels that choice as operator-declared and suggests
checks by direction. Without a declaration it asks what the amount represents. It does not
read transactions or verify collection or settlement from order exports.

The English finance draft cites file basenames and physical lines next to up to three order differences and two refund examples. Totals cover the full comparison. Omit `--review-refunds` when the exports lack the native refund column. Review the draft locally before forwarding.

1. The operator checks store identity, time window and zone, order status filters, order ID meaning, and amount definition. Leave scope unconfirmed until these agree. Add `--scope-confirmed` to record the operator's declaration.
2. Open the listed source lines, starting with the largest differences. Follow up on time-only changes even if the grand total matches. A comparison error exits with status 2 and emits no report to stdout.
3. Use the next check in the handoff to ask the responsible colleague for the missing evidence. Keep the actual acceptance and outcome in your team's own task system.

Shopify order exports and four-column normalized files are supported. Money is compared in currency minor units; no exchange rate is inferred. CSVs with an ambiguous repeated order summary stop with a source line. The CLI runs locally without accounts or network access. Output contains order identifiers; review it before sharing. A cloud agent reading the output has its own data handling. [Input contract and supported currencies](skills/foliodelta/references/input.md)

## Evidence and design

Run `python -m unittest discover -s tests -v`. Tests exercise the command a user runs, including a 10,000-order synthetic case, mixed currency, duplicate summaries, timezone-equivalent timestamps, an empty export, and offsetting changes. An independent agent also completed the fictional finance handoff from outside the repo. [Evaluation and product decisions](evaluation.md)

中文使用场景：同店两份 Shopify 订单导出的金额对不上，先用本地脚本定位哪几单、哪几行贡献了差额，再由运营核查导出口径和源订单。可要求代理用中文解释，并保留英文交接单给海外同事。

Distributed under the [MIT license](LICENSE).
