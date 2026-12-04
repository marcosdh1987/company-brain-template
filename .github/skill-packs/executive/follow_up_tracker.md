---
name: follow_up_tracker
description: Use when the principal asks what they are waiting on, what is overdue, what they promised, who owes them an answer, or wants to capture or clean up commitments. Classifies open commitments from the action register, proposes new ones found in notes, and updates the register only for the items the principal confirms.
---

# Skill: follow_up_tracker

| Field | Value |
|---|---|
| Pack | `executive` (contract: `.github/skill-packs/executive/README.md`) |
| Minimum adoption level | 1 (session only), 2 for a persistent register |
| Maturity | MVP |
| Writes to | `07-delivery/action-items.md`, only confirmed items |
| Minimum requirements | A list of commitments: the action register, or notes given in the session |
| Optional sources | Meeting logs, mail, chat, a task system |
| Local runtime | Not needed |
| Chat interface | Runs. Persistence needs repository access; otherwise the list lives in the session only |
| Degraded mode | No register: a session-only list, and it says nothing was saved |
| Automation | Catalog entry `follow_up_reminder` (conditional, proactivity level 3). An unattended run can only remind: register changes always need confirmation |

## Purpose

Make sure a commitment made in a meeting, a message or a corridor is not lost:
show what is open, what is stuck, and recover what was never written down.

## Use cases

- "What am I waiting on?" and "What did I promise this week?"
- Capturing commitments from notes the principal pastes or dictates.
- Cleaning a register that has grown stale.
- Preparing the reminder to send to someone who owes an answer (as a draft).

## Inputs

- A question, or raw material: notes, a pasted message, a transcript path.
- Optional filter: a person, a work unit, a period.

## Sources

| Source | Kind | Needed | If absent |
|---|---|---|---|
| Action register | `07-delivery/action-items.md` | level 2 | work from the session only, say nothing is saved |
| Meeting logs and minutes | `01-meetings/minutes/` | optional | candidates only from what the principal provides |
| Mail, chat | `mail`, `chat` | optional | not searched |
| Task system | `tasks` | optional | not consulted; never becomes a second register |

## Procedure

1. Apply contract rules 1, 2 and 9.
2. Read the register. Classify every open row:

   | Class | Rule | Certainty |
   |---|---|---|
   | Mine, overdue | owner is the principal, date passed | from the register |
   | Mine, due soon | within `due_soon_days` | from the register |
   | Mine, undated | no date | from the register |
   | Owed to me, overdue | owner is someone else, date passed | from the register |
   | Unowned | no owner, or "the team" | from the register |
   | Stuck | no change for `stale_days` | `INFERRED`, say why |
   | Possibly done | a source suggests it happened | `PENDING VALIDATION` |

3. If raw material was given, extract **candidate** commitments: one action,
   one named owner, one date. A candidate with no owner or no date is listed
   with the gap visible, never completed by guessing.
4. Present changes as a numbered list: new rows, closures, new dates,
   reassignments.
5. Apply contract rule 8. Write only the confirmed numbers, each with the date
   and "confirmed in session". New rows take the next `ACT-XXX`, link their
   work unit, and cite their source.
6. A backlog larger than ten open items is cleaned in batches of ten: for each
   item, close, set a new date, delegate, or keep. Never in one sweep.
7. Where a reminder would help, write it as a draft (contract rule 3).

## Output

```markdown
# Follow-ups: <date>

## Yours
Overdue · Due soon · Undated

## Owed to you
## Unowned or stuck
## Possibly done (needs your confirmation)

## Proposed changes to the register
1. Add ACT-0NN: … (owner, date, source)
2. Close ACT-012: …
Reply with the numbers to apply.

## Drafts
## Sources
```

## Permissions

- Reads: the register, meeting material, declared connected sources.
- Writes: `07-delivery/action-items.md`, confirmed rows only.
- Never: sends a reminder, creates a task in an external system, or edits a
  minute or a transcript.

## Failure behavior

| Situation | Behavior |
|---|---|
| No register (level 1) | Keep the list in the session; say it will not persist; suggest level 2 |
| Register is the unfilled template | Start from candidates; propose the first rows |
| A row has no owner | Class "Unowned"; never assign one |
| The principal confirms nothing | Write nothing. Report the list as proposed only |
| Task system and register disagree | Report the disagreement; do not reconcile silently |

## Restrictions

- Contract rules 3, 6, 8, 9 and 12 apply in full.
- One owner and one date per row. "The team" is not an owner.
- Never silently close an item. A closure is a confirmed change with a date.
- A commitment is an operational fact. Nothing about why someone is late.
- This skill does not replace a task system the organization uses officially:
  it records the reference and keeps the manager's own view.

## Examples

Request: "¿Qué tengo pendiente con proveedores?" Result:
`examples/executive-operations/outputs/2026-11-18-follow-up-report.md`.

## Tests

Run against `examples/executive-operations/`.

1. **Classification.** Each open row lands in exactly one class.
2. **Candidates.** From notes containing "Laura sends the quote by Friday":
   one candidate with owner and date. From "we should look at pricing": listed
   with owner and date missing.
3. **Confirmation.** Reply "1, 3": only rows 1 and 3 are written, each dated.
4. **No confirmation.** The register is byte-identical.
5. **Batching.** With thirty open items, the clean-up proposes ten.
6. **Draft only.** The reminder exists as text; nothing is sent.

## Acceptance criteria

- Every row cites an existing `ACT-XXX` or is marked as a candidate.
- The register changes only by confirmed numbers, each traceable to a date.
- New rows have one owner, one date, a work unit and a source.
- `make validate` passes after any write.
