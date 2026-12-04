# Operational state

Everything in this folder except this file is **gitignored**. It is the
proactive layer's working memory, kept apart from the brain's knowledge on
purpose: state is rewritten constantly, it is specific to one machine or one
runtime, and nothing in it is a fact about the organization.

| File | Holds | Written by |
|---|---|---|
| `runs.jsonl` | One line per run: automation, time, trigger, runtime, outcome, source statuses | `scripts/proactive.py run` |
| `notifications.jsonl` | Planned for v2.5: one line per notification and its state | the runtime |
| `feedback.jsonl` | Planned for v2.5: one line per verdict | the runtime |

**Never content.** A line names an automation, a time and an outcome. It never
holds a subject line, a name, a figure or a sentence taken from a source.

Deleting this folder loses history of runs and nothing else. The knowledge is
in the canonical documents; what was learned about the organization only
becomes knowledge through the confirmed steps in
[`docs/proactive/notifications.md`](../../docs/proactive/notifications.md).
