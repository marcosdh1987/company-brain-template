# 10-management

Optional domain module. The knowledge base behind an **executive AI
assistant**: what a manager is trying to achieve, what they are watching, and
the outputs the assistant produces for them.

Off by default; on for the `executive-management` profile
(`brain.config.json` → `modules.10-management`). Any other profile may turn it
on. Method, adoption levels and governance: [`docs/executive/`](../docs/executive/README.md).

## What this module adds, and what it deliberately does not

It adds only the four things a manager's brain needs that no other module
holds. Everything else already has a home, and a second register is a register
that drifts.

| A manager asks about | It lives in | In this module? |
|---|---|---|
| Executive priorities | [`priorities.md`](priorities.md) | yes |
| Objectives | [`objectives.md`](objectives.md) (`OBJ-XXX`) | yes |
| Indicators | [`indicators.md`](indicators.md) (`KPI-XXX`) | yes |
| Processes | [`processes.md`](processes.md) | yes |
| Commitments | `07-delivery/action-items.md` (`ACT-XXX`) | no |
| Risks | `07-delivery/current-status.md` | no |
| Decisions | `06-decisions/decision-log.md` (`DEC-XXX`) | no |
| Projects, clients, opportunities | `03-work/` | no |
| Vendors | `08-vendors/` | no |
| Enterprise systems | `04-architecture/` | no |
| Meetings | `01-meetings/` | no |

## Contents

| File | What it is | Kind |
|---|---|---|
| [`command-center.md`](command-center.md) | The manager's first screen | View: links only, never a fact |
| `priorities.md`, `objectives.md`, `indicators.md`, `processes.md` | The four registers | Canonical |
| `executive.config.json` | Who the assistant works for: the principal, relevance rules, restrictions | Configuration, owned by the instance |
| `executive.config.example.json` | The shipped starting point for the file above | Template |
| [`adoption-log.md`](adoption-log.md) | One line per use: was it useful, time saved. Never content | Canonical, for measurement |
| [`briefs/`](briefs/README.md) | Daily briefs and meeting preparation | **Transient**, gitignored |
| [`reports/`](reports/README.md) | Weekly reviews, decision briefs, radar, operating reports | **Durable** |

## Rules

1. **This brain is not the CRM, the ERP, the HRIS or the BI.** An indicator
   row holds a definition, the system where the official value lives, and the
   last reading with its verification date. It never holds a copy of the data.
2. **Generated outputs are not sources.** Nothing in `briefs/` or `reports/`
   may be cited as the origin of a fact. A finding worth keeping is promoted
   into a canonical document, with its source, through the normal workflow.
3. **Transient and durable are different folders on purpose.** A daily brief
   summarizes mail and calendar content; it does not belong in a repository's
   history. See [`briefs/README.md`](briefs/README.md) for the retention rule.
4. **Priorities are the manager's, stated by the manager.** The assistant may
   propose a change; it never rewrites `priorities.md` without confirmation in
   the session, and it dates the confirmation.
5. **People.** The restricted categories in
   [`docs/privacy-boundaries.md`](../docs/privacy-boundaries.md) apply here
   without exception. A commitment may name its owner; an assessment of a
   person never enters this module.

## Configuration

`executive.config.json` holds only what is specific to the principal: role and
hours, relevance rules, restrictions. What the assistant may touch and when
(sources, channels, runtimes, automations) is the same contract for every
profile and lives in [`proactive/`](../proactive/README.md). Neither file ever
holds a credential, and `make validate` enforces both. Field by field:
[`docs/executive/configuration.md`](../docs/executive/configuration.md).

---

[← Home](../Home.md)
