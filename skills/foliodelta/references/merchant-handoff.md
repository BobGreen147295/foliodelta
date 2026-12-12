# Which colleague can answer this?

Use the operator's actual question to pick the next source. The CLI provides evidence from two files. The roles below are suggestions for a small merchant team; the operator decides who takes the case.

| Colleague's question | What to check next | What would settle this question? |
|---|---|---|
| Operations: “Did we lose an order?” | Use the reported order name and line, confirm the same store and check each export's date window, timezone and status filters. Look up that order in the original order system. | A source record plus the export settings can explain an exclusion. Presence on one side alone leaves the explanation open. |
| Support: “The customer returned it. Was money sent back?” | Look for the return event in the order timeline and a separate successful refund transaction. Match order/payment reference, currency, amount and date. Allow for partial or multiple refunds. | A return authorization establishes a return request. Report a refund only to the extent supported by the matched payment evidence. To explain the file delta also verify the export's amount definition and timing. |
| Finance: “Why was our bank deposit smaller?” | Ask for the processor's payout ID and included balance transactions, fees, adjustments and posting dates. Match that payout to the bank deposit. | Two order exports can identify candidate orders. The deposit comparison needs settlement evidence in the same currency. |
| Trading team: “Our Black Friday orders and payment dashboard disagree. Which is right?” | Ask which store and payment account the dashboard covers, live or test mode, timezone, comparison window and metric. An order created before midnight may be paid after midnight. Request the relevant payment reference and timestamp for the disputed order. | Match the account, mode, currency and event window first. Order creation time alone leaves payment success and its date unknown. |
| Reporting: “Totals match. Can we close this?” | Read every populated review group. Offsetting increases and decreases or time-only differences may survive a zero net change. Inspect the indicated source rows and check creation times against the report cutoff. | Describe the file comparison as reconciled only for the fields actually checked. Record a colleague's acceptance only after they confirm it. |

For an English handoff, give the observed amount and direction, affected orders and source lines, one specific evidence request, and the suggested role. If the cause is unknown, state what is missing. Keep a draft's recipient decision open.

## Additional payment after an order edit

Establish the order and amount from the two CSVs. For a financial conclusion, use the records the operator provides, with the cutoff date and time zone confirmed. Report each of these statuses with its own source IDs, timestamps, and any missing evidence:

| Status | Evidence and decision |
|---|---|
| Authorization | Match the order, amount, currency, and timestamp to the successful authorization. Check the latest authorization state through the cutoff, including voids or expiry. If current validity is unknown, say so even when the original authorization succeeded. |
| Collection | Match successful capture or sale records to the order and additional charge by the cutoff. Use the parent authorization ID for captures when available. Confirm zero additional collection only when the relevant transaction history is complete through the cutoff and shows no matching successful capture or sale. Confirm the outstanding balance from its source record, or calculate it only when the original collection and all adjustments are supported. |
| Settlement and bank reconciliation | Follow the captured payment to the provider's balance entry and associated payout. Reconcile gross, fees, and adjustments to the contribution to that payout. Identify what the provider evidence confirms. If bank reconciliation is required, match the full payout to the corresponding bank deposit using the payout reference, amount, currency, and dates. A missing link leaves that part unverified. |

Lead a bank receipt handoff with a short reconciliation summary. Name the payout, full amount and currency, and masked destination account and trace when supplied. Cite the matched bank row and why it matches. If Finance checked another plausible credit, cite that row and the fields that exclude it. When no unique match is supported, state which evidence is missing. If later evidence changes the status, give both review times and preserve the earlier conclusion. Keep the detailed evidence and availability timestamps below the summary.

If the operator supplies only the order exports, report the order delta and ask for the transaction history through the cutoff. If collection is verified but payout or bank evidence is missing, report those gaps individually. For a payment question, request the first missing record the responsible colleague can retrieve.
