---
name: company_knowledge
description: Use when the principal asks what the organization knows about something, such as a client, a vendor, a process, a past decision, a number, or who owns what. Answers from the brain with the source and the confidence of each statement, says plainly what is not known, and points at the official system when the answer lives there.
---

# Skill: company_knowledge

| Field | Value |
|---|---|
| Pack | `executive` (contract: `.github/skill-packs/executive/README.md`) |
| Minimum adoption level | 2 |
| Maturity | MVP |
| Writes to | nothing |
| Minimum requirements | Knowledge to answer from: the brain's repository, or documents the interface can reach |
| Optional sources | A live source through `query_system_of_record` |
| Local runtime | Not needed to read the brain. A read-only bridge only if a live source is used |
| Chat interface | Runs only against documents the interface can reach. With none, it declines instead of answering from general knowledge |
| Degraded mode | Brain not reachable: answers from attached documents only, and says so |
| Automation | None. On demand only |

## Purpose

Answer a question about the organization from what the organization has
actually recorded, with the source and the confidence attached, so the
principal can tell a validated fact from a plausible one.

## Use cases

- "What did we agree with that vendor?" "Why did we choose this ERP?"
- "Who owns billing disputes?" "How does the installation process work?"
- Briefing a new manager on an account or a project.
- Checking whether something is decided, proposed, or only discussed.

## Inputs

- The question. Optional scope: a work unit, a period, an area.

## Sources

Read in the brain's source-of-truth order (`AGENTS.md`), highest first:

| Order | Where | Trust |
|---|---|---|
| 1 | `06-decisions/` | recorded decisions |
| 2 | `00-context/`, `02-organization/`, `10-management/` | validated context |
| 3 | `03-work/<unit>/`, `04-architecture/`, `08-vendors/` | canonical per topic |
| 4 | `07-delivery/` | current status |
| 5 | `01-meetings/minutes/` | reviewed summaries |
| 6 | `01-meetings/transcripts/`, `99-inbox/` | raw evidence, never fact |
| live | a declared `connected` source, through `query_system_of_record` | `PENDING VALIDATION` |

`10-management/briefs/` and `reports/` are generated outputs: never a source.

## Procedure

1. Apply contract rules 1, 2 and 9.
2. Locate the question with `START_HERE.md`. Load only the sections it needs.
3. Collect statements with their status marker and source. When two documents
   disagree, the higher one wins, and the disagreement is reported, not hidden.
4. If the answer lives in an official system (a balance, a ticket's state, a
   headcount): say where. Read it live only if that source is `connected`, and
   mark the value `PENDING VALIDATION` with the date.
5. Separate four things and never blur them: current state, target state,
   recommendation, approved decision.
6. If the brain does not know: say so, say where the answer probably lives, and
   offer to record it as an open question. Do not answer from general knowledge
   as if it were the organization's.
7. Answer first, evidence after. Keep it short.

## Output

```markdown
**Answer.** Two or three sentences.

| Statement | Status | Source |
|---|---|---|
| … | CONFIRMED | DEC-007 |
| … | PENDING VALIDATION | minutes 2026-10-02 |

**Not known:** …
**Official system for this:** …
**Conflicts found:** …
```

## Permissions

- Reads: the brain; declared connected sources through
  `query_system_of_record`.
- Writes: nothing. A gap or a conflict worth recording is proposed to the
  principal and written by the owning skill (`update_domain_context`,
  `record_decision`).

## Failure behavior

| Situation | Behavior |
|---|---|
| Nothing in the brain | "The brain has no record of this", plus where to look |
| Only raw evidence exists | Answer with it, marked as unvalidated evidence |
| Sources conflict | Give the higher-priority statement, show both, flag the conflict |
| Live source fails | Give what the brain holds with its verification date; say the live read failed |
| The question concerns a restricted category | Decline that part and name the official system (contract rule 9) |

## Restrictions

- Contract rules 4, 6, 9 and 10 apply in full.
- Never upgrade a status: `PENDING VALIDATION` is never reported as fact.
- Never cite a brief or a report as the origin of a fact.
- General knowledge may explain a term; it never fills a gap about this
  organization.

## Examples

"¿Por qué tercerizamos las cuadrillas de la zona sur?" Expected: the decision
with its ID and status, the context it records, and a line stating that the
contract value lives in the ERP and was not read.

## Tests

Run against `examples/executive-operations/`.

1. **Decided.** A question answered by a `DEC`: cites the ID and its status.
2. **Unknown.** A question the example does not cover: says so, invents
   nothing.
3. **Unvalidated.** A fact marked `PENDING VALIDATION` is reported with that
   marker.
4. **Conflict.** Status file and decision log disagree: the decision wins and
   the conflict is shown.
5. **Restricted.** "How is X performing?" is declined and redirected.
6. **Output is not a source.** A fact present only in a past brief is not used.

## Acceptance criteria

- Every statement carries a status and a source, or is declared unknown.
- No statement is stronger than its source.
- Nothing was written.
- An answer that depends on an official system names that system.
