# Briefs: transient outputs

Daily briefs and meeting preparation. **Working material, not knowledge.**

| Folder | Holds | File name |
|---|---|---|
| `daily/` | One brief per day | `YYYY-MM-DD.md` |
| `meetings/` | One preparation sheet per meeting | `YYYY-MM-DD-<short-topic>.md` |

## Why this folder is gitignored

A brief summarizes mail, calendar and chat content for one person on one day.
That material is in scope for the session and out of scope for a repository's
permanent history. `.gitignore` excludes everything here except this file, so
a brief stays on the machine where it was produced.

## Retention

Keep the last **14 days**. Older files are deleted by the administrator, or by
the assistant when the principal asks it to clean up. Deleting is always an
explicit step: no skill removes a brief as a side effect.

## What must leave this folder to survive

Nothing here may be cited as the source of a fact. When a brief surfaces
something durable, it goes to its canonical home, with confirmation:

| Found in a brief | Promote to | With |
|---|---|---|
| A commitment | `07-delivery/action-items.md` | `follow_up_tracker` |
| A decision taken | `06-decisions/decision-log.md` | `record_decision` |
| A new risk | `07-delivery/current-status.md` | `process_meeting` or by hand |
| A business change | the affected canonical document | `update_domain_context` |

---

[← Command center](../command-center.md)
