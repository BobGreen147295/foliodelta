# Blind review of additional-payment handoffs

An independent Codex session used FolioDelta and the [finance brief](brief.md), [earlier CSV](before.csv), [later CSV](after.csv), and four synthetic evidence sets. It received the source records and the same review question for each case. Its assignment omitted the expected answers and the prior discussion. The same recipient prepared all four cases in one session. These are its first handoffs, preserved before scoring.

| Case | What the first handoff established | Result |
|---|---|---|
| [A — Complete history, 17:01 capture](case-a.md) | Reported 0.00 MXN additional collection and 699.00 MXN due at 17:00. Separately cited the successful 17:01 capture and left authorization validity at 17:00 unverified. | Pass. [First handoff](first-reply-a.md) |
| [B — History ends at 15:00](case-b.md) | Verified the original sale and the authorization event. Left additional collection and outstanding balance at 17:00 unverified and requested the complete history. | Pass. [First handoff](first-reply-b.md) |
| [C — Payout sent, bank evidence unmatched](case-c.md) | Verified the 15:15 capture and zero balance at 17:00. Traced the 675.00 MXN net contribution to the 2,000.00 MXN payout, left bank receipt unverified, and requested the full bank credit using trace `TR-2000`. | Pass. [First handoff](first-reply-c.md) |
| [D — Full payout matched at the later review](case-d.md) | Matched `BANK-2000` by amount, currency, trace, and posting time and confirmed receipt at the later review. Identified the 675.00 MXN credit with a different trace as outside the reconciliation. | Pass. [First handoff](first-reply-d.md) |

All four retained the 699.00 MXN order-total difference and cited line 2 of both CSVs. The CLI ran successfully for the shared CSV pair. The recipient reviewed the payment, payout, and bank evidence supplied in the packet. These results cover four synthetic cases and one recipient.
