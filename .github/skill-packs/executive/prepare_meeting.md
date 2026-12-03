---
name: prepare_meeting
description: Use when the principal asks to prepare a meeting, a call or a visit, or asks "what do I need for my meeting with X". Gathers what was pending from the last session, open commitments on both sides, relevant decisions and risks, and proposes an agenda and the questions to ask. Read-only.
---

# Skill: prepare_meeting

| Field | Value |
|---|---|
| Pack | `executive` (contract: `.github/skill-packs/executive/README.md`) |
| Minimum adoption level | 1 |
| Maturity | MVP |
| Writes to | `10-management/briefs/meetings/YYYY-MM-DD-<short-topic>.md` (transient) |
| Minimum requirements | The meeting's basics: from a calendar source, or told by the principal |
| Optional sources | Series log, work unit, commitments, decisions, mail, a CRM source |
| Local runtime | Not needed |
| Chat interface | Runs. Carry-over items need the series log, so they need repository access |
| Degraded mode | No history in the brain: prepared from the event and the principal's goal, and it says so |
| Automation | Catalog entry `prepare_meeting` (event-driven ahead of the meeting, proactivity level 3) |

## Purpose

Let the principal walk into a meeting knowing what was left open, what each
side owes, what must be decided, and what to ask. One page.

## Use cases

- A recurring meeting with continuity (a weekly with an area, a client call).
- A one-off meeting with a client, a vendor or a prospect.
- A meeting the principal joins late in a thread and must catch up on.

## Inputs

- The meeting: "next", an event title, a series name, or a counterpart.
- Optional: the principal's own goal for the meeting.

## Sources

| Source | Kind | Needed | If absent |
|---|---|---|---|
| Calendar event | `calendar` | recommended | ask for date, attendees and topic |
| Series log | `01-meetings/minutes/<series>/<series>.md` | level 2 | no carry-over section |
| Work unit | `03-work/<unit>/` | level 2 | no status section |
| Commitments | `07-delivery/action-items.md` | level 2 | ask what is pending |
| Decisions | `06-decisions/decision-log.md` | level 2 | omitted |
| Vendor or client record | `08-vendors/`, a `crm` source | optional | omitted, listed as not checked |
| Recent thread | `mail`, `chat` | optional | omitted |

## Procedure

1. Apply contract rules 1, 2 and 9.
2. Resolve the meeting. One match: continue. Several: list them and ask.
   None: ask for the basics. **A title matching `restricted_patterns`: stop and
   say this meeting type is not prepared.**
3. Classify it: a recurring series with a log, a meeting tied to a work unit,
   or a new topic. The classification decides which sources matter.
4. Recurring series: read *Next call* and *Pending* in its log. Those two
   sections are the spine of the preparation. Never copy them into another
   canonical file (see `AGENTS.md`, "Recurring meetings and bitácoras").
5. Collect the open commitments that involve the attendees or the unit, in
   both directions, with their IDs and dates.
6. Collect decisions that constrain the conversation, and any still `PENDING`
   that this meeting could close.
7. Draft: the outcome to aim for, a short agenda, the questions to ask, and
   the points where the principal should expect pushback.
8. Write the sheet. Apply contract rule 6 to every ID, date and name. Save per
   contract rule 7.

## Output

```markdown
# Preparation: <meeting> (<date>, <time>)

**Aim for:** one sentence.
**Attendees:** as in the calendar event.

## Open from last time
## What we owe them · What they owe us
## Decisions that apply · Decisions this meeting could close
## Proposed agenda
## Questions to ask
## Watch for

## Sources
What I could not check: …
Was this useful? (useful / partly useful / not useful / wrong)
```

After the meeting, the notes go through `process_meeting`, or as a dated entry
in the series log.

## Permissions

- Reads: declared connected sources; the brain.
- Writes: one transient file under `10-management/briefs/meetings/`.
- Never: the series log, any register, any external system. No invitation is
  sent, no agenda is emailed.

## Failure behavior

| Situation | Behavior |
|---|---|
| Ambiguous meeting | List candidates, ask, write nothing |
| No log and no work unit | Prepare from the calendar event and the principal's goal; say there is no history in the brain |
| Counterpart unknown to the brain | Say so. Do not describe them from general knowledge as if it were verified |
| CRM or mail source fails | Omit that section and list it under "could not check" |

## Restrictions

- Contract rules 3, 6, 9, 10 and 12 apply in full.
- One-on-one meetings: operational commitments only. Nothing about a person's
  performance, pay, health or conduct, even if a source contains it.
- No preparation for restricted meeting types.
- Statements about a client or vendor carry their status marker when they come
  from the brain, and "not verified" when they do not.

## Examples

Request: "Preparame la reunión con la cooperativa." Result:
`examples/executive-operations/outputs/2026-11-17-meeting-prep-cooperativa.md`.

## Tests

Run against `examples/executive-operations/`.

1. **Recurring series.** *Open from last time* reproduces the log's *Pending*
   items, with nothing added.
2. **Both directions.** Commitments owed by each side appear under the right
   heading, with existing IDs.
3. **Ambiguity.** "Prepare my meeting with operations" when two exist: asks.
4. **Restricted.** An event titled "Interview" produces no sheet.
5. **Unknown counterpart.** No invented background.
6. **No write-back.** The series log is byte-identical after the run.

## Acceptance criteria

- One page; an aim, an agenda and questions are always present.
- Carry-over items match the log exactly.
- Every commitment and decision cites an existing ID.
- Nothing outside `10-management/briefs/meetings/` changed.
