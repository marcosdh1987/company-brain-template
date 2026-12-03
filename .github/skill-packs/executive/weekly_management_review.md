---
name: weekly_management_review
description: Use when the principal asks to close the week, wants a weekly review, or asks how the week went and what next week should focus on. Compares the registers against last week, reports movement in commitments, risks, decisions and indicators, and proposes three priorities for the next week, each tied to an ID.
---

# Skill: weekly_management_review

| Field | Value |
|---|---|
| Pack | `executive` (contract: `.github/skill-packs/executive/README.md`) |
| Minimum adoption level | 2 |
| Maturity | Draft: manual runs only |
| Writes to | `10-management/reports/YYYY-Www-weekly-review.md` (durable) |
| Minimum requirements | The brain's registers: commitments, status, decisions, priorities |
| Optional sources | Indicators, last week's review, meeting logs, adoption log, calendar |
| Local runtime | Not needed |
| Chat interface | Needs repository access. Without it there is nothing to review |
| Degraded mode | No previous review: absolute counts, with no comparison |
| Automation | Catalog entry `weekly_management_review` (scheduled, proactivity level 2) |

## Purpose

Give the principal fifteen minutes of structured reflection: what moved, what
did not, what is at risk, and the three things next week is for.

## Use cases

- Friday close or Monday start.
- Input for a management committee or a report to a board.
- The weekly checkpoint of a pilot: it also feeds the adoption report.

## Inputs

- The week (default: the current ISO week).
- Up to five bullets of context the principal wants on record.

## Sources

| Source | Kind | Needed | If absent |
|---|---|---|---|
| Commitments | `07-delivery/action-items.md` | yes | no review; say why |
| Status and risks | `07-delivery/current-status.md` | yes | section omitted |
| Decisions | `06-decisions/decision-log.md` | yes | section omitted |
| Priorities, objectives | `10-management/priorities.md`, `objectives.md` | yes | ask for them |
| Indicators | `10-management/indicators.md` | recommended | "no indicators registered" |
| Last week's review | `10-management/reports/` | recommended | no comparison, stated |
| Meeting logs | `01-meetings/minutes/` | optional | omitted |
| Adoption log | `10-management/adoption-log.md` | optional | omitted |

## Procedure

1. Apply contract rules 1, 2 and 9.
2. Count, and compare with last week's review: commitments opened, closed,
   overdue; risks opened, closed, changed; decisions taken and pending.
3. Indicators: quote the last verified reading and its date from
   `indicators.md`. **Never recalculate a figure**, and say when a reading is
   older than its cadence.
4. For each current priority, say what moved this week, citing IDs. A priority
   with no movement for two weeks is named as such.
5. Add the principal's bullets as given; mark `PENDING VALIDATION` any that no
   source supports.
6. Propose three priorities for next week, each tied to an existing ID
   (`OBJ`, `ACT`, `DEC`, a work unit). If one would change
   `10-management/priorities.md`, propose the change under contract rule 8.
7. Write the report. It is durable: apply contract rule 6 strictly.

## Output

```markdown
# Weekly review: <year>-W<week>

## In one paragraph
## Priorities: what moved
## Commitments
| | This week | Last week |
## Risks · Decisions
## Indicators
| ID | Reading | As of | Status |
## Context from the principal
## Proposed priorities for next week
1. … (OBJ-002)
## Proposed changes to canonical files (reply with the numbers to apply)
## Sources
```

## Permissions

- Reads: the brain's registers and logs.
- Writes: one report file. Canonical changes only by confirmed numbers.
- Never: sends the review to anyone. Distribution is a draft plus a human.

## Failure behavior

| Situation | Behavior |
|---|---|
| No previous review | Report absolute counts; say there is no baseline |
| Registers not updated all week | Say so first: a review of stale registers misleads |
| Indicator reading out of date | Show it with its date and flag it; do not refresh it by guessing |
| Fewer than three defensible priorities | Propose fewer |

## Restrictions

- Contract rules 3, 6, 8, 9, 12 and 15 apply in full.
- Figures about people are aggregates. No per-person ranking or comparison.
- Never rewrites last week's review.
- Not scheduled until the gate in contract rule 15 is met.

## Examples

Request: "Cerremos la semana." Result:
`examples/executive-operations/outputs/2026-W47-weekly-review.md`.

## Tests

Run against `examples/executive-operations/`.

1. **Counts.** Opened, closed and overdue match the register.
2. **No recalculation.** Indicator values equal those in `indicators.md`.
3. **Tied priorities.** Each proposed priority cites an existing ID.
4. **Stale registers.** With no register change in the week, the first line
   says so.
5. **Unbacked context.** A bullet with no source is `PENDING VALIDATION`.
6. **Confirmation.** `priorities.md` changes only by confirmed numbers.

## Acceptance criteria

- Every count is reproducible from the registers.
- At most three priorities, each tied to an ID.
- Stale inputs are flagged before conclusions are drawn.
- `make validate` passes after the run.
