---
name: record_decision
description: Use when a decision was made (or proposed) that affects the engagement — reads earlier attempts at the same problem, then records it as an immutable DEC entry with mandatory source, the problem it attempts and what it is expected to change, handling supersession and status correctly.
---

# Skill: record_decision

## Purpose

Capture one decision as a durable, numbered entry in
`06-decisions/decision-log.md`, correctly linked to what it supersedes and
to the earlier attempts at the same problem.

## Required Input

- The decision (or proposal), who made it, when, its source, and the
  alternatives considered. Ask for what is missing; never invent.
- What it should change if it works, and the value of that today. Ask for
  it; if nobody can say, Expected stays `_PENDING_` with an owner (never a
  guess) and is completed later under rule 7.

## Execution Rules

1. Confirm scope: engagement/organization level. Single-repo technical
   decisions go to that repo's `docs/adr/` — say so and stop.
2. **Read earlier attempts first.** Before writing, search the log for
   decisions on the same Problem (its name, then its topic) and read their
   Expected and Observed. Do not record again a choice whose Observed says
   it did not hold unless the new entry's Context states what differs this
   time; if nothing differs, tell the person instead of recording it.
3. Next sequential `DEC-XXX`; copy the entry template at the bottom of the
   log. Status `PENDING` unless evidence records agreement (`ACCEPTED`);
   contractual decisions stay `PENDING` until execution is confirmed.
4. **Problem**: reuse the exact name earlier decisions on the same problem
   used, so they read as one history. Open a new name only for a problem
   that has recurred or a goal someone set: one occurrence is not yet a
   problem.
5. **Expected**: written before checking anything. Who or what changes, by
   when, against today's value and where that value was read ("X from 9 to
   under 4 by 2027-03-31", not "improve X"). **Observed** stays `_PENDING_`.
6. The **Source** field is mandatory — the validator reports unsourced
   decisions. Impact includes at least one cost.
7. On an existing entry only **Status** and **Observed** may change, with
   one exception: an Expected left `_PENDING_` may be completed once, ending
   in `(completed YYYY-MM-DD)`, while Observed is still `_PENDING_`. After
   Observed is filled, an Expected written then would be fitted to the
   result, so it stays pending and the review counts it.
8. If the new decision supersedes one: mark the old entry's Status
   `SUPERSEDED by DEC-XXX` and, if its outcome is known, fill its Observed
   (date, held / did not hold / unclear, source) — never edit its other
   content.
9. `make validate`.

## Output Format

- The new DEC id and one-line summary; its Problem and the earlier attempts
  read (or "none"); the superseded DEC if any.
