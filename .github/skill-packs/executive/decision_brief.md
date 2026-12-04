---
name: decision_brief
description: Use when the principal faces a choice and asks for help deciding, wants options compared, or needs a one-page case to take to a board, a partner or a client. Frames the decision, lays out the alternatives with their evidence and costs, and gives a recommendation labelled as a recommendation. Never records the decision.
---

# Skill: decision_brief

| Field | Value |
|---|---|
| Pack | `executive` (contract: `.github/skill-packs/executive/README.md`) |
| Minimum adoption level | 1 |
| Maturity | MVP |
| Writes to | `10-management/reports/YYYY-MM-DD-decision-<short-topic>.md`, on request |
| Minimum requirements | The decision to take, stated by the principal |
| Optional sources | Decision log, context, objectives, figures, governed web research |
| Local runtime | Not needed |
| Chat interface | Runs. Without repository access there is no precedent check, and the brief says so |
| Degraded mode | No brain: built from what the principal provides |
| Automation | None. On demand only |

## Purpose

Turn a vague "what should we do about X" into one page a decision-maker can
act on: the question, the options, the evidence, the cost of each, and a
recommendation that is clearly not yet a decision.

## Use cases

- A choice between vendors, between hiring and outsourcing, between two dates.
- A case to present to a board or a partner.
- A decision that keeps being postponed because nobody framed it.
- Revisiting a past decision: what changed since it was taken.

## Inputs

- The decision to take, who takes it, and by when.
- Optional: the options already on the table, constraints, the principal's
  current leaning.

Ask for what is missing. Without a named decision-maker and a deadline, say so
at the top of the brief instead of assuming them.

## Sources

| Source | Kind | Needed | If absent |
|---|---|---|---|
| Past decisions | `06-decisions/decision-log.md` | level 2 | no precedent section |
| Context, objectives, priorities | `00-context/`, `10-management/` | level 2 | ask for the criteria |
| The unit concerned | `03-work/<unit>/`, `08-vendors/` | level 2 | omitted |
| Figures | an indicator, or a declared `connected` source | optional | listed under missing information |
| Outside facts | `research_current_info` (external skill) | optional | not used |

## Procedure

1. Apply contract rules 1, 2 and 9.
2. State the decision as one question with a yes/no or a pick-one answer. If it
   cannot be stated that way, it is two decisions: split them.
3. Check precedent: an existing `DEC` that already settles it, constrains it,
   or would be superseded.
4. Lay out two to four real alternatives, always including "do nothing" or
   "decide later" with its cost.
5. For each: what it requires, what it costs, what it risks, how reversible it
   is, and the evidence, each item with its status marker.
6. Name the criteria, taken from priorities and objectives. If the principal's
   criteria are unknown, ask; do not supply them.
7. Recommend one alternative, with the reasoning, labelled **Recommendation,
   not a decision**. State what would change the recommendation.
8. List the missing information honestly, and whether it blocks the decision.
9. Hand off: when the decision is taken, `record_decision` records it and
   cites this brief as its source.

## Output

```markdown
# Decision brief: <question>

| Decide | Decision-maker | By | Reversibility |
|---|---|---|---|

## Why now
## What already constrains this (decisions, contracts, commitments)

## Alternatives
| | A | B | Do nothing |
|---|---|---|---|
| Requires | | | |
| Cost | | | |
| Main risk | | | |
| Evidence | | | |

## Recommendation, not a decision
## What would change it
## Missing information
## Next step

## Sources
```

## Permissions

- Reads: the brain; declared connected sources; governed web research if the
  external skill is installed.
- Writes: one report file, only when the principal asks to keep the brief.
- Never: `06-decisions/decision-log.md`. Never marks anything decided.

## Failure behavior

| Situation | Behavior |
|---|---|
| No decision-maker or deadline | Produce the brief; flag both as missing at the top |
| Only one real alternative | Say so. Do not manufacture a strawman |
| Key figure unavailable | Leave the cell as "not available"; list it under missing information |
| An existing decision already settles it | Lead with that decision; ask whether the intent is to supersede it |

## Restrictions

- Contract rules 3, 6, 9 and 12 apply in full.
- Current state, target state, recommendation and decision stay separate.
- No amount, date or commitment that is not in a source read in this run.
- A brief that will leave the organization owes full rigor: status and source
  on every claim (`AGENTS.md`, "Graduated rigor").
- Decisions about a named person's employment, pay or performance are out of
  scope: name the official process instead.

## Examples

Request: "¿Renovamos con el proveedor de fibra o cambiamos?" Result:
`examples/executive-operations/outputs/2026-11-19-decision-brief-proveedor-fibra.md`.

## Tests

Run against `examples/executive-operations/`.

1. **Framing.** A vague request becomes one answerable question.
2. **Precedent.** An existing `DEC` on the topic is cited in the first section.
3. **Do nothing.** Always present, with a cost.
4. **Label.** The recommendation heading carries "not a decision".
5. **No recording.** The decision log is byte-identical after the run.
6. **Missing figure.** An absent cost shows as not available, never estimated
   silently.

## Acceptance criteria

- One page; decision-maker, deadline and reversibility stated or flagged.
- At least two alternatives plus doing nothing, each with a cost.
- Every piece of evidence carries a status and a source.
- The decision log is untouched.
