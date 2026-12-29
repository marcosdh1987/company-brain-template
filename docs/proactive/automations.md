# Automations

## A skill and an automation

| | A skill | An automation |
|---|---|---|
| Says | **How** to do a task | **When** it runs, under which conditions, with which permissions, on which runtime, delivered to whom |
| Is | Instructions for an assistant | A declaration, checked by a validator |
| Lives in | `.github/skills/`, `.github/skill-packs/` | `proactive/automation-catalog.json`, enabled in `proactive/proactive.config.json` |
| Without the other | Usable on demand, with no automation | Nothing: it has no procedure of its own |

One skill can back several automations (`follow_up_tracker` backs
`follow_up_reminder`), and an automation can run a command instead of a skill
(`brain_health_check` runs the gate).

## What an automation declares

The catalog holds the definition; the instance's configuration holds the
activation and any override. Together they answer every row below.

| Field | Where | Meaning |
|---|---|---|
| Identifier | catalog key | Stable name |
| `description` | catalog | One sentence |
| `skill`, `skill_source`, or `command` | catalog | What actually runs |
| `profiles`, `requires` | catalog | Which profiles it suits; the skill pack or module it needs |
| `enabled` | instance, default `false` | Whether it may run unattended |
| `trigger.mode` | catalog default, instance override | `on-demand`, `scheduled`, `event-driven`, `conditional` |
| `trigger.schedule` | same | Days and time, or a frequency |
| `timezone` | instance, top level | The timezone every schedule is read in |
| `sources_required` | catalog | Source kinds that must be `connected` |
| `sources_optional` | catalog | Source kinds that improve the output; absent ones degrade it |
| `runtime` | instance | Which declared runtime executes it |
| `permissions` | catalog | What it reads, where it writes, whether it changes canonical files, external actions |
| `channel` | instance | Which declared channel delivers the output |
| `recipients` | instance | Who receives it; must be authorized on the channel |
| `retry` | catalog | Attempts and backoff |
| `on_failure` | catalog | `degrade-and-report`: never fill in a missing source |
| `retention_days`, `output` | catalog | Where the output goes and how long it is kept |
| `dedup` | catalog | The key and window that make two runs "the same" |
| `budget` | catalog | Maximum runtime and runs per day |
| `approval` | catalog | A decision to enable; the manual trial runs required; whether each run needs approval |
| `decision` | instance | The decision that approved enabling it |
| `manual_trial_runs_done` | instance | How many useful manual runs preceded enabling |

## Trigger modes

| Mode | Runs when | Lowest level | State in v2.4 |
|---|---|---|---|
| `on-demand` | A person asks | 1 | Works: the assistant runs the skill; `make automation-run` records it |
| `scheduled` | A day and time arrive | 2 | Contract and validation. The instance's runtime does the scheduling |
| `event-driven` | An authorized source reports an event: a meeting approaches, a file lands in the inbox | 4, or 3 for anticipatory preparation | Contract only |
| `conditional` | A condition evaluated periodically becomes true: a commitment is overdue | 4, or 3 for reminders | Contract only |

A trigger is declared as data, so a later runtime can implement all four
without a change to the catalog:

```json
{"mode": "scheduled",    "schedule": {"days": ["mon", "tue", "wed", "thu", "fri"], "time": "07:30"}}
{"mode": "event-driven", "event": {"source_kind": "calendar", "type": "meeting-starts-in", "lead_minutes": 120}}
{"mode": "conditional",  "condition": {"type": "commitment-due", "within_days": 1, "evaluate": {"days": ["mon"], "time": "09:00"}}}
{"mode": "on-demand"}
```

## The catalog

| Automation | Runs | Default trigger | Level | Requires a source | Changes canonical files |
|---|---|---|---|---|---|
| `daily_brief` | skill `daily_brief` | scheduled, working days | 2 | none (calendar, mail, chat optional) | no |
| `email_digest` | skill `triage_inbox` | scheduled, working days | 2 | mail | no |
| `communications_digest` | skill `digest_channels` | scheduled, working days | 2 | chat | no |
| `prepare_meeting` | skill `prepare_meeting` | event-driven, before a meeting | 3 | calendar | no |
| `follow_up_reminder` | skill `follow_up_tracker` | conditional, a commitment is due | 3 | none | no: it reminds; changes need confirmation |
| `meeting_knowledge_ingestion` | skill `process_meeting` | event-driven, a file lands in the inbox | 4 | none | proposes only, approval per run |
| `weekly_management_review` | skill `weekly_management_review` | scheduled, weekly | 2 | none | no |
| `strategic_radar` | skill `strategic_radar` | scheduled, monthly | 2 | web | no |
| `knowledge_consolidation` | skill `update_domain_context` | scheduled, monthly | 4 | none | proposes only, approval per run |
| `brain_health_check` | command `make validate` | scheduled, weekly | 2 | none | no |
| `end_of_day_review` | skill `end_of_day_review` | on-demand | 3 | none | manual only: it needs the person's answers |
| `monthly_business_review` | planned: no skill ships yet | scheduled, monthly | 2 | none | no |
| `project_review` | local review markers | scheduled, weekly | 2 | pinned work unit | no |
| `source_review` | local source freshness check | scheduled, weekly | 2 | proactive configuration | no |
| `signal_digest` | local 24-hour counts | scheduled, weekly | 2 | connected internal source and PostgreSQL | no |

The [Docker panel](../brain-panel.md) runs only these last three built-in
reports. Other entries remain under their own manual or approved runtime.

`make automations` prints this table as your instance sees it.

## Enabling one, step by step

Everything is disabled until every line here is true. `make validate` checks
each of them.

1. The module is on and `proactive/proactive.config.json` exists
   (`make proactive-init`).
2. The sources it requires are `connected`, each with an owner and a
   verification date.
3. It was run by hand, at least three times, and judged useful.
4. The declared `proactivity_level` covers its trigger mode.
5. A runtime other than `manual` is declared, with an owner and a decision.
6. A decision approving this automation is recorded and **accepted**.
7. If the output leaves the session: the channel is declared with a decision
   and authorized recipients.

Then, in the instance's configuration:

```json
"automations": {
  "daily_brief": {
    "enabled": true,
    "runtime": "interface-scheduler",
    "channel": "session",
    "decision": "DEC-012",
    "manual_trial_runs_done": 3
  }
}
```

An override may change when and where an automation runs, and nothing else.
Only `enabled`, `trigger`, `runtime`, `channel`, `recipients`, `timezone`,
`decision` and `manual_trial_runs_done` are instance keys; any other key
(`sources_required`, `approval`, `automatable`, `permissions.writes`, ...) is
the catalog's, and `make validate` rejects it. The one exception is
`permissions.external_actions`, which requires level 5 and the approved
external-actions mode.

## Pausing and disabling

Set `enabled` to `false`. That is the whole procedure, and it takes effect on
the next run. To stop everything at once, set `proactivity_level` to `1`: the
validator then rejects every unattended automation, and a runtime that honors
the contract refuses to start them. Suspending a source is described in
[`governance.md`](governance.md).

## Manual run and dry run

```bash
make automation-plan ID=daily_brief          # dry run
make automation-run  ID=daily_brief          # manual run
make automation-run  ID=daily_brief DRY_RUN=1
```

A dry run resolves the automation, checks its gates, shows which sources are
connected and which are absent, and writes nothing. A manual run does the same,
appends one content-free line to `proactive/state/runs.jsonl`, and prints the
instruction to hand to the assistant. Neither executes a model or reads a
source: in v2.4 the assistant in the session does the work, and the script
makes sure it is allowed to.
