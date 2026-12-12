# What has been tested

[Forwarding a finance reply](evaluations/finance-reply-trial/results.md) tracks which original CSV references survived an independent recipient’s first reply.

[Finance recipient walkthrough, 21 November 2026](evaluations/recipient-2026-11-21/results.md) records a separate agent acting on an actual generated handoff and two fictional CSVs. Its first English reply and one follow-up are available for inspection.

The first user is an operator already responsible for explaining conflicting order exports to finance or a shop owner. The deliverable is a ranked list of records and source lines plus the next evidence check. This allows a colleague to open the relevant rows directly.

## Agent trial

On 20 November 2026 an independent Codex session received the skill, bundled input paths and an English finance question. It executed the CLI from another working directory. The agent located the largest difference on line 4 of the first file and correctly described the other two contributions. It treated the refund explanation as unknown and requested refund transactions. When asked about deposits, it identified a separate need for transaction-level payout data. All orders were fictional.

The trial exposed a handoff problem: the first CLI version relied on the agent to label the demonstration. Someone forwarding the text alone could lose that context. The CLI now labels output from the bundled example pair, including JSON. A regression test checks the standalone output.

## First merchant acceptance task

Use a shop's already-open discrepancy, with permission. Record the operator's usual method and a baseline they can substantiate. Ask them to use the tool and share only whether the suggested order and source line located the issue, what they still needed, and whether the recipient could take the next step. Record elapsed time only when actually observed. A second task requested by the merchant and a purchase decision are separate observations. Real merchant use, time savings and willingness to pay are unmeasured.

## Synthetic additional-payment handoff acceptance

[Blind handoff review, 1 December 2026](evaluations/payment-handoff-2026-12-01/results.md) records four first replies on a shared CSV pair with different synthetic payment and bank evidence.

An external reviewer separately passed [one synthetic destination-account case](evaluations/destination-account-review/payout-2000-reviewed.md) on 1 December 2026. The reviewer independently reproduced the unverified status at 17:00 UTC and the bank match verified at 18:00 UTC. The [summary-first revision](evaluations/destination-account-review/payout-2000-summary-first.md) applies the suggested handoff improvement after that review. The written review covered the supplied evidence and original handoff. Source code, CLI execution and production exception handling were outside its scope.

Use `SYN-EDIT-01` in both exports, comparing 2,499.00 MXN to 3,198.00 MXN with `--finance-reply --amount-metric order-total`. Both source rows are line 2. The synthetic payment cutoff is 17:00. All payment timestamps in this exercise share the same assumed date and time zone. Apply the [additional payment review](skills/foliodelta/references/merchant-handoff.md#additional-payment-after-an-order-edit) with the corresponding evidence below.

| Evidence supplied | Expected handoff |
|---|---|
| Order CSVs only | Confirm the +699.00 MXN order-total change and cite both source rows. Leave authorization, collection, and settlement unverified. |
| `AUTH-001`, `AUTHORIZATION / SUCCESS`, 699.00 MXN at 14:30. Complete relevant history through 17:00 shows zero matching successful `CAPTURE` or `SALE`. Authorization remains valid and the outstanding balance is 699.00 MXN at the cutoff. | Confirm authorization, report additional collection of 0.00 MXN and outstanding balance of 699.00 MXN, and keep the case open. If the history is incomplete, leave collection unverified. If authorization validity is missing, report it as unknown. |
| `CAP-001`, `CAPTURE / SUCCESS`, 699.00 MXN at 15:15, linked to `AUTH-001`. The original 2,499.00 MXN was collected and there were no other adjustments. | Confirm 699.00 MXN additional collection and a 0.00 MXN outstanding balance. Leave merchant settlement and bank arrival unverified pending their own evidence. |
| Provider balance entry `BAL-001` references `CAP-001` and links it to `PAYOUT-001`. Gross is 699.00 MXN and the fee is 24.00 MXN. | Confirm the 675.00 MXN contribution to the identified payout. Verify payout status from provider evidence. If bank confirmation is required, match the complete payout to its bank deposit. Keep bank arrival unverified until the full payout is matched. |

The CLI regression covers the order CSVs and the request for additional evidence. The transaction and payout rows above are acceptance criteria for the skill's evidence review with supplied records.

## Design sources

| Source | Decision in FolioDelta |
|---|---|
| [Agent Skills specification](https://github.com/agentskills/agentskills) | Package the entry point, bundled examples, script and on-demand contract in a portable directory. |
| [Vercel skills CLI](https://github.com/vercel-labs/skills) | Make the named skill selectable for a particular agent and project. |
| [Anthropic skill-creator](https://github.com/anthropics/skills/tree/main/skills/skill-creator) | Test with a plausible finance question and a neighboring task outside scope. Run the CLI and check observable outputs. |
| [Error Discovery](https://github.com/ai-evals-course/evals-skills/tree/main/skills/error-discovery) | Start from the actual claim, expose supporting or missing evidence, and preserve a concrete failing observation for regression. |
| [Shopify order export reference](https://help.shopify.com/en/manual/fulfillment/managing-orders/exporting-orders) | Distinguish order totals from item continuation rows and from settlement transactions. |

Implementation, skill text and fictional examples were written for this project.

## First-check routing, 21 November 2026

Two exports can each contain one 25 USD order, yet one file uses `#101` and the other `101`. With exact matching the monetary delta is zero and there are two one-sided rows. An automated regression verifies that the handoff preserves both rows and asks the operator to check the identifier convention, store and window. A separate case verifies that an ordinary partial match names the highest-impact order and its source line. These checks exercise synthetic files.

The distinct-key comparison in [csv-diff](https://github.com/simonw/csv-diff) and the matched/unmatched set operations in [qsv join](https://github.com/dathere/qsv/blob/master/src/cmd/join.rs) informed the coverage counts. FolioDelta uses its existing local parser.

## Merchant operations review, 20 November 2026

Stars below were observed through GitHub's repository API. They apply to each repository; adoption by individual merchant teams is unknown.

| Original workflow | Repository stars | Adaptation |
|---|---:|---|
| [Stripe's Black Friday / Cyber Monday merchant dashboard](https://github.com/stripe/ai/blob/main/providers/agent-plugins/plugin/skills/stripe-bfcm-dashboard/SKILL.md) | 2,075 | Ask which payment account, live/test mode, event and comparison window a peak-season report measures before comparing it with orders. |
| [Anthropic Finance reconciliation](https://github.com/anthropics/knowledge-work-plugins/blob/main/finance/skills/reconciliation/SKILL.md) | 36,595 | Give the recipient all exception groups, their contribution, a suggested role and a specific evidence request. No adjustment or resolution is inferred. |
| [Shopify AI Toolkit](https://github.com/Shopify/Shopify-AI-Toolkit/blob/main/skills/shopify/SKILL.md) | 652 | Separate an aggregate reporting question from an individual order lookup. Keep the file calculation offline. |
| [Stripe integration in wshobson/agents](https://github.com/wshobson/agents/blob/main/plugins/payment-processing/skills/stripe-integration/SKILL.md) | 42,717 | A return or order-total change leaves the refund question open; request the corresponding payment evidence. |

The executable scenario uses two synthetic exports with equal totals. Ten changed amounts offset each other, one order has only a timestamp change, and two one-sided records cancel out. The CLI must expose all four categories although the English detail section displays only ten orders. This regression exercises the handoff someone would receive.
