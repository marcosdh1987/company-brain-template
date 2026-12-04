---
name: end_of_day_review
description: Use when the principal asks to close the day, wants to make sure nothing from today gets lost, or asks what to carry into tomorrow. Compares the day against the morning brief, lists candidate commitments and notes to capture, and applies only what the principal confirms.
---

# Skill: end_of_day_review

| Field | Value |
|---|---|
| Pack | `executive` (contract: `.github/skill-packs/executive/README.md`) |
| Minimum adoption level | 1 |
| Maturity | Draft: manual runs only |
| Writes to | `10-management/briefs/daily/YYYY-MM-DD.md` (appends a closing section); canonical files only by confirmation |
| Minimum requirements | The principal's account of the day |
| Optional sources | Today's brief, calendar, registers, meeting logs |
| Local runtime | Not needed |
| Chat interface | Runs. Applying changes needs repository access |
| Degraded mode | No brief and no registers: session-only candidates |
| Automation | Catalog entry `end_of_day_review`: manual only by design, because it needs the principal's answers |

## Purpose

Five minutes at the end of the day so that what was agreed, promised or
learned today is written down before it is forgotten.

## Use cases

- Closing a day of meetings.
- Before leave or travel.
- Handing the next day to oneself: what tomorrow starts with.

## Inputs

- The date (default: today).
- Whatever the principal says or pastes about the day.

## Sources

| Source | Kind | Needed | If absent |
|---|---|---|---|
| Today's brief | `10-management/briefs/daily/` | recommended | work from calendar and the principal's account |
| Calendar | `calendar` | recommended | ask which meetings happened |
| Commitments | `07-delivery/action-items.md` | level 2 | session-only list |
| Meeting logs | `01-meetings/minutes/` | level 2 | no "log missing" check |
| New raw material | `01-meetings/transcripts/`, `99-inbox/` | optional | omitted |

## Procedure

1. Apply contract rules 1, 2 and 9.
2. Build the list of numbered candidates:
   - items in today's brief that the principal reports done but that are still
     open in the register;
   - commitments due today and still open;
   - meetings held today whose series log has no entry for today;
   - new transcripts or inbox files not yet processed;
   - commitments mentioned by the principal in this session.
3. For each candidate, propose one action: close, re-date, add a row, add a
   three-bullet log entry, or run `process_meeting`.
4. Ask the principal to answer with numbers, "all" or "nothing".
5. Apply contract rule 8 to what was confirmed. A log entry for a recurring
   meeting goes in its series log as a dated heading, never as a new file,
   unless the session earned one (`AGENTS.md`, "Recurring meetings").
6. Close with tomorrow's first three items.

## Output

```markdown
# End of day: <date>

## To capture (reply with numbers, "all" or "nothing")
1. Close ACT-014 (you said it is done)
2. Add a commitment: … (owner, date missing)
3. Log entry for <series>: three bullets

## Tomorrow starts with
## Sources
```

## Permissions

- Reads: the brief, the calendar, the registers and logs.
- Writes: a closing section in today's brief; confirmed changes to the action
  register and to series logs.
- Never: anything unconfirmed; anything external.

## Failure behavior

| Situation | Behavior |
|---|---|
| No brief today | Work from the calendar and the principal's account |
| Nothing to capture | Say so in one line. Do not manufacture candidates |
| The principal answers "nothing" | Write nothing canonical |
| A candidate lacks owner or date | Show the gap; ask or leave it out |

## Restrictions

- Contract rules 3, 6, 8, 9 and 12 apply in full.
- One-on-one sessions: operational commitments only, in the person's log, under
  the privacy notice of that template.
- Never edits a transcript, and never marks raw material as processed without
  running the processing workflow.
- Manual only. A review nobody answers accumulates unconfirmed proposals, so
  this skill is not a candidate for scheduling.

## Examples

"Cerremos el día: la reunión con el proveedor quedó en que mandan la propuesta
el jueves." Expected: one candidate commitment with owner (the vendor contact),
date (Thursday), source (the principal, this session), awaiting confirmation.

## Tests

Run against `examples/executive-operations/`.

1. **Reported done.** An item called done and open in the register becomes a
   candidate closure, not an automatic one.
2. **Missing log entry.** A recurring meeting held today without an entry is
   listed.
3. **"Nothing".** No canonical file changes.
4. **Partial.** Reply "2": only candidate 2 is written, dated.
5. **Quiet day.** No candidates: a one-line output.

## Acceptance criteria

- Every canonical change maps to a confirmed number.
- Each written item carries the date and "confirmed in session".
- A day with nothing to capture produces no proposals.
