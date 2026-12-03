# Notifications, feedback and learning

## What a notification is

Anything the brain delivers without being asked in that moment. Nine kinds:

| Kind | Example | Typical automation | Default urgency |
|---|---|---|---|
| Periodic brief | The morning page | `daily_brief`, `weekly_management_review` | scheduled |
| Relevant alert | A risk changed state | conditional | high |
| Reminder | A commitment is due tomorrow | `follow_up_reminder` | normal |
| Anticipated preparation | A sheet two hours before a meeting | `prepare_meeting` | normal |
| Expected reply detected | The answer you were waiting for arrived | conditional | normal |
| Overdue commitment detected | Something you were owed slipped | `follow_up_reminder` | normal |
| Significant project change | A work unit's status moved | conditional | normal |
| Proposed action | A draft reply, a proposed register change | any | needs a decision |
| Source or automation failure | A connector stopped answering | `brain_health_check` | high, to the administrator |

## The notification contract

```json
{
  "id": "ntf:follow_up_reminder:ACT-014:overdue",
  "kind": "reminder",
  "automation": "follow_up_reminder",
  "created_at": "2026-11-18T09:00:00-03:00",
  "priority": "normal",
  "signals": ["sig:register:ACT-014"],
  "relates_to": ["ACT-014"],
  "channel": "session",
  "recipients": ["principal"],
  "proposal": null,
  "state": "new",
  "expires_at": "2026-11-21T09:00:00-03:00"
}
```

- `id` is stable and built from what the notification is *about*, so the same
  overdue commitment tomorrow is the same notification, not a new one.
- It carries references. The wording is produced at delivery time.
- `proposal`, when present, is a draft or a numbered change. It is never
  executed by delivering it.
- `recipients` must be authorized on the channel
  (`proactive.config.json` → `channels[].authorized_recipients`).

### States

```text
new → delivered → seen → [ useful | known | irrelevant | wrong | snoozed → new | acted ]
                      └→ expired
```

| State | Set by | Effect |
|---|---|---|
| `useful` | the person | Recorded as feedback |
| `known` | the person | Not shown again while nothing changes |
| `irrelevant` | the person | Not shown again; counted toward a relevance proposal |
| `wrong` | the person | Not shown again; flagged for the administrator |
| `snoozed` | the person | Returns after `snooze_default_hours`, or at the time given |
| `acted` | the person | Closed |
| `expired` | time | Closed, counted as unanswered |

## Avoiding notification fatigue

The fastest way to lose a manager is to be right too often about things that do
not matter. The policy is in `proactive.config.json` → `notifications`:

| Control | Setting | What it does |
|---|---|---|
| Deduplication | `dedup_window_hours`, each automation's `dedup.key` | The same thing is not delivered twice inside the window |
| Grouping | `group_window_minutes` | Notifications close in time arrive as one |
| Prioritization | The brain's priorities, the profile's relevance rules | Low priority waits for the next brief instead of interrupting |
| Quiet hours | `quiet_hours`, `quiet_days` | Nothing is delivered; it waits |
| Frequency limit | `max_per_day` | Beyond the limit, the rest is folded into a digest |
| Snooze | `snooze_default_hours` | "Not now" is a first-class answer |
| Mark as known | state `known` | Stops repetition without calling it wrong |
| Mark as irrelevant | state `irrelevant` | Stops repetition and teaches |
| Escalation | `escalation`, off by default | Only under configured conditions, only with a decision |

Two rules the settings cannot express:

- **A failure notification goes to the administrator, not to the manager**,
  unless they are the same person. A manager should learn that a brief is
  missing a source from the brief's source table, in one line.
- **An item shown several days running is compressed, not repeated.** After the
  second day it becomes one line with its age.

## Feedback and what may be learned from it

Six things are easy to confuse and must stay apart, because each has a
different owner and a different way of changing:

| | What it is | Where it lives | Changes how |
|---|---|---|---|
| Relevance feedback | "This was useful", "this was noise" | Operational state; `10-management/adoption-log.md` | The person says it |
| Notification state | new, seen, snoozed, known… | Operational state | The person, or time |
| Operational preferences | Limits, quiet hours, grouping, what to compress | `proactive.config.json`, the profile's relevance rules | **Proposed** by the system, **applied** by a person |
| Candidate knowledge | Something observed that might be worth keeping | `proactive/outbox/`, marked `PENDING VALIDATION` | Promoted through the workflow in `AGENTS.md` |
| Validated knowledge | A fact with a status and a source | The canonical documents | A confirmed promotion |
| Approved decisions | What was decided, by whom | `06-decisions/decision-log.md` | `record_decision`; immutable afterwards |

### The limits of learning

**Feedback never changes a policy, a permission or canonical knowledge by
itself.** What it may do:

| The system may | Within | It may not |
|---|---|---|
| Stop repeating one notification the person marked known or irrelevant | That notification's stable `id` | Generalize to a whole sender or topic on its own |
| Reorder items by what the person has found useful | The configured limits | Hide a category entirely |
| **Propose** a new relevance rule, a different limit, a different hour | A numbered proposal the person confirms | Edit the configuration |
| **Propose** promoting candidate knowledge | The promotion workflow | Write a canonical document |
| Report that an automation is mostly ignored | A line in the weekly review or the health check | Disable it, or enable another |

A preference is operational. A source's access, an automation's permissions, a
recipient list, the AI policy and the privacy boundaries are governance: they
change only by a recorded decision.

## State in v2.4

The contract above is what a v2.5 runtime will implement. In this release:

- Every skill output ends by asking for a verdict, and the answer is one row in
  `10-management/adoption-log.md` (executive profile) or in the session's own
  notes.
- `proactive/state/runs.jsonl` records manual runs, without content.
- Deduplication, grouping, snooze and notification state are not implemented:
  with no unattended delivery, there is nothing yet to deduplicate.
