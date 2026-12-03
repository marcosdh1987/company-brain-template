# Adoption levels

How much of the organization the assistant knows and reaches. This scale is
specific to the executive profile. How much *initiative* the brain takes is a
separate, transversal scale, the
[proactivity levels](../proactive/README.md#proactivity-levels), and whose
components run it is the [execution mode](execution-modes.md). The three are
independent.

Five levels, each useful on its own. **A lower level never requires a higher
one to deliver value**, and most clients should stay at level 1 or 2 for the
whole pilot. The current level is declared in
`10-management/executive.config.json` (`adoption_level`), and `make validate`
reports a configuration that claims less than it does.

| Level | Name | Adds | Requires | Typical duration before the next |
|---|---|---|---|---|
| 1 | Executive AI assistant | Mail, calendar, meeting preparation, summaries, documents, basic follow-up | An AI interface the organization already licenses, its native connectors, the skills | 2 to 4 weeks |
| 2 | Executive company brain | Organizational context, processes, projects, decisions, logs, objectives, risks: persistent knowledge | This repository, an administrator, the interface able to read it | 1 to 3 months |
| 3 | Connected enterprise | Read access to ERP, CRM, help desk, monitoring, documentation, BI, internal systems | An access contract per system, its owner's authorization, read-only bridges | per system |
| 4 | Proactive and agentic enterprise | Scheduled reports, alerts, reminders, specialized agents, supervised actions | The proactive layer above level 1: a decision per automation, three useful manual runs each, a runtime with an owner | ongoing |
| 5 | Governed AI operations | AI gateway, observability, consumption management, agent evaluation, permission control, audit, automation lifecycle | An organization mature enough to operate it, or a managed service | ongoing |

## Level 1: Executive AI assistant

**No software is built.** The implementer configures an interface the
organization already has, has its native connectors authorized, installs the
skills and writes the assistant profile.

- Skills available: `daily_brief`, `prepare_meeting`, `follow_up_tracker`
  (session only), `decision_brief`, `end_of_day_review`, `triage_inbox`,
  `digest_channels`.
- This is [native mode](execution-modes.md). No repository is required. The skills run in their degraded mode: they use
  the profile in the interface's project instructions and deliver in the
  session (pack contract, rule 1).
- Getting the skills into the interface: [`interfaces.md`](interfaces.md).
- Exit signal: the manager uses it without being reminded, and starts asking
  questions only the organization's own history could answer.

## Level 2: Executive company brain

The repository appears. Commitments, decisions, priorities and meeting logs
persist between sessions and between people.

- Adds: `company_knowledge`, `weekly_management_review`, `strategic_radar`,
  and the lifecycle skills (`process_meeting`, `record_decision`,
  `update_domain_context`).
- `follow_up_tracker` gains a persistent register.
- Needs an administrator: someone commits what the assistant wrote. The
  manager still never touches git.
- Exit signal: the brief is trusted because the registers are current, and the
  questions asked need data that lives in a business system.

## Level 3: Connected enterprise

Business systems are connected, **read-only first, one at a time**, following
the hierarchy in [`../proactive/sources.md`](../proactive/sources.md).

- Each system is a source in the access contract, with an owner, a
  classification and a verification date.
- A value read live is `PENDING VALIDATION`. The official number stays in its
  system.
- Exit signal: the same report is being assembled by hand every week from
  connected sources.

## Level 4: Proactive and agentic enterprise

The assistant starts working without being asked, under supervision. This
level is the [proactive layer](../proactive/README.md) used above its level 1,
and it has its own ladder: periodic reports first (proactivity 2), then
reminders and anticipatory preparation (3), then conditional detection and
proposed actions (4), then bounded autonomy (5).

- Enabling an automation: three manual runs recorded as useful, a runtime with
  an owner, an accepted decision. See
  [`../proactive/automations.md`](../proactive/automations.md).
- External actions move from `draft-only` to `approved-per-action`: a decision
  opens the mode, and each action still needs approval in the session.
- Specialized agents or services are justified only when an interface, a
  connector and a skill together cannot do the job.
- Every automation has an owner, and writes only inside its zone in
  `02-organization/automation-map.md`.

## Level 5: Governed AI operations

When several people and several automations are in play:

- An AI gateway: one entry point, one credential per person, budgets, a usage
  log without content.
- Observability and consumption management.
- Evaluation of agents before and after a change.
- Permission control and audit across sources.
- A lifecycle for automations: proposed, trial, active, suspended, retired.

Level 5 is a response to scale, not a goal. Offer it when the absence of these
controls has become a visible problem.

## What each level asks of the organization

| | Level 1 | Level 2 | Level 3 | Level 4 | Level 5 |
|---|---|---|---|---|---|
| Decision required | AI policy, which connectors | Where the repository lives | One per system connected | One per automation | Operating model |
| People's time | The manager's, 2 to 3 sessions | Plus an owner for the brain | Plus each system's owner | Plus an owner per automation | A platform owner |
| Custom development | None | None | Only if no connector or MCP exists | Sometimes | Likely |
| Reversible by | Disconnecting connectors | Archiving the repository | Revoking each credential | Disabling each schedule | Per component |
