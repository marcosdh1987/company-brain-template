# Reference implementation: operations executive (synthetic)

A small, **entirely fictional** instance of the `executive-management` profile:
a regional telecommunications and field-operations company, seen from its
general manager's desk. It exists to demonstrate the executive skill pack and
to give its tests something to run against.

> **Nothing here is real.** TeleCampo Demo S.A., its people, clients, vendors,
> systems, figures and dates were invented for this example. Any resemblance to
> a real organization is coincidental. Do not replace this content with a real
> client's: a client gets its own repository.

The content is in Spanish, the language its fictional principal works in, to
show how an instance reads when the working language is not English. File and
folder names, IDs and status markers stay in the canonical language, as
`AGENTS.md` requires.

## The company in one paragraph

TeleCampo Demo S.A. provides fibre and wireless connectivity and field
services in a rural region. About 140 people. A general manager (the
principal), and commercial, operations, technical support and administration
areas. Three fictional clients, three fictional vendors, an ERP, a CRM, a help
desk and a network monitoring system.

## What is in here

| Path | What it shows |
|---|---|
| [`10-management/executive.config.json`](10-management/executive.config.json) | The principal: role, hours, relevance rules, restrictions. Adoption level 2, native mode |
| [`proactive/proactive.config.json`](proactive/proactive.config.json) | The access contract: three sources connected read-only, one manual export, three business systems still planned. Proactivity level 1, no automation enabled |
| [`source-onboarding.md`](source-onboarding.md) | How the sources were added one at a time, and what each one bought |
| [`00-context/company-overview.md`](00-context/company-overview.md) | Minimum business context |
| [`04-architecture/systems-map.md`](04-architecture/systems-map.md) | ERP, CRM, tickets, monitoring, calendar |
| [`06-decisions/decision-log.md`](06-decisions/decision-log.md) | Five decisions, one of them pending |
| [`07-delivery/action-items.md`](07-delivery/action-items.md), [`current-status.md`](07-delivery/current-status.md) | Commitments and risks |
| [`10-management/`](10-management/priorities.md) | Priorities, objectives, indicators |
| [`01-meetings/minutes/cooperativa-valle-verde/`](01-meetings/minutes/cooperativa-valle-verde/cooperativa-valle-verde.md) | The log of a recurring client meeting |
| [`02-organization/ai-policy.md`](02-organization/ai-policy.md) | A filled-in AI policy |

## Example outputs

One working week, 16 to 20 November 2026 (ISO week 47).

| Output | Skill | File |
|---|---|---|
| Daily brief | `daily_brief` | [`outputs/2026-11-16-daily-brief.md`](outputs/2026-11-16-daily-brief.md) |
| Meeting preparation | `prepare_meeting` | [`outputs/2026-11-17-meeting-prep-cooperativa.md`](outputs/2026-11-17-meeting-prep-cooperativa.md) |
| Commitment follow-up | `follow_up_tracker` | [`outputs/2026-11-18-follow-up-report.md`](outputs/2026-11-18-follow-up-report.md) |
| Business context question | `company_knowledge` | [`outputs/2026-11-18-company-knowledge.md`](outputs/2026-11-18-company-knowledge.md) |
| Decision brief | `decision_brief` | [`outputs/2026-11-19-decision-brief-proveedor-fibra.md`](outputs/2026-11-19-decision-brief-proveedor-fibra.md) |
| Operating report | by hand, from a weekly export | [`outputs/2026-11-20-operations-report.md`](outputs/2026-11-20-operations-report.md) |
| Weekly review | `weekly_management_review` | [`outputs/2026-W47-weekly-review.md`](outputs/2026-W47-weekly-review.md) |

In a real instance the brief, the preparation and the follow-up would live in
`10-management/briefs/` (transient, gitignored), the decision brief, the
operating report and the weekly review in `10-management/reports/`, and the
context answer nowhere: it is delivered in the session. They sit together in
`outputs/` here only so a reader finds them.

## Using it for a demonstration

A thirty-minute script for a session with a non-technical manager:
[`DEMO.md`](DEMO.md).

In short: walk through the registers first, trace the brief's three top items
back to their IDs, show the source table at the end of each output including
what was **not** read, and show what the assistant did not do. Nothing was
sent, no register changed without a confirmation, a restricted meeting shows no
content, and no automation is enabled.

To check the example's contracts from the template's root:

```bash
python3 scripts/executive_config.py examples/executive-operations/10-management/executive.config.json
```

## Using it to test a skill

Each skill in `.github/skill-packs/executive/` lists scenarios under **Tests**.
Run them here: point the assistant at this folder as if it were the brain's
root, make the change the scenario describes, and record pass or fail.

The identifiers in this folder (`DEC-001`, `ACT-001`, …) belong to the example
and are excluded from the template's duplicate-ID check.
