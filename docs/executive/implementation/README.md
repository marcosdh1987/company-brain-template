# Implementing an executive brain

How to take one manager from "I should be using AI" to a working assistant,
and keep it useful. Written for whoever implements it: an internal
administrator, an IT team, or an outside partner. Five stages; the first three
fit in a handful of sessions.

## Principles

1. **Value before infrastructure.** The first useful output arrives in the
   first or second session, in native mode, with no repository and nothing
   built. See [`../execution-modes.md`](../execution-modes.md).
2. **One manager first.** A pilot has one principal. A second user joins after
   the first one uses the assistant unprompted.
3. **The manager learns nothing technical.** If a session requires explaining
   git, Markdown or MCP to the principal, the session was designed wrong.
4. **Read-only, manual, drafts.** Every step toward writing, running unattended
   or acting is a recorded decision of the organization's.
5. **Measure from the first day.** A baseline taken after the pilot starts is
   not a baseline.

## Stages

| Stage | Goal | Sessions | Leaves behind |
|---|---|---|---|
| 1. Prepare | Know the role, the sources and the constraints | 1 to 2 | [Readiness assessment](templates/readiness-assessment.md), an approved AI policy |
| 2. Onboard | A configured interface and a first useful output | 1 to 2 | Skills installed, the assistant profile, sources connected read-only |
| 3. Pilot | Four weeks of real use, measured | weekly check-ins | [Week-1](templates/first-week-review.md) and [month-1](templates/first-month-review.md) reviews, a decision |
| 4. Expand | More sources, better skills, first automations | monthly | [Adoption roadmap](templates/adoption-roadmap.md), a decision per step |
| 5. Sustain | Keep it useful as the business changes | monthly | [Monthly adoption report](templates/monthly-adoption-report.md), quarterly review |

### 1. Prepare

Understand the principal's role and rhythm, the repetitive work, where the
information lives, and what must never leave the organization. Record a
baseline. Agree two or three use cases, the interface, and who authorizes each
connector. Do not promise an integration before checking, on the organization's
own plan, that it is feasible.

### 2. Onboard

Configure the interface, connect the authorized sources (calendar first, then
documents, then mail), install the pilot skills, write three priorities in the
principal's own words, and spend fifteen minutes on how to ask and how to give
a verdict. Steps: [`implementation-checklist.md`](implementation-checklist.md).

Exit: a real daily brief and a real meeting preparation, produced in front of
the principal and judged useful by them.

### 3. Pilot

Daily brief, meeting preparation, basic follow-up, and the minimum business
context: the brain appears here if it did not already. One adjustment a week,
not five. Checklist: [`pilot-checklist.md`](pilot-checklist.md).

Exit: a continue, adjust or stop decision, with the numbers in front of whoever
decides. "Stop" is a legitimate result and is offboarded properly.

### 4. Expand

Widen only where the pilot showed demand: one source at a time by the
[integration hierarchy](../../proactive/sources.md), skills improved from the
verdicts in the adoption log, and automations enabled one by one under
[their contract](../../proactive/automations.md). Each step is a decision in
the organization's log.

### 5. Sustain

Review adoption monthly, adjust priorities and relevance rules, take template
releases, and run the quarterly review of access and automations in
[`governance.md`](../../proactive/governance.md).

## Roles

| Role | Who | Does |
|---|---|---|
| Principal | The manager | Uses the assistant, gives verdicts, confirms changes |
| Sponsor | Whoever decides | Approves the AI policy and each decision |
| Source owners | Heads of the systems connected | Authorize and re-verify access |
| Technical administrator | Someone inside the organization, or a partner at first | Git, validation, upgrades, exports, connectors |
| Implementer | Internal or external | Configuration, skills, measurement, the roadmap |

Plan from the start for the administrator role to sit inside the organization.
An organization that cannot run its own brain does not own it.

## Signs it is working

- The principal opens the brief without being reminded.
- "What did we decide about that?" gets a link, not a search through mail.
- Commitments stop being discovered when they are already late.
- The principal asks for the next source before anyone proposes it.

## Signs to stop and rethink

- Use needs reminding after week 3.
- The registers are only ever updated by the implementer.
- The principal asks the assistant to act while the brief is still often
  wrong: fix trust before adding autonomy.
- Sensitive content keeps arriving in the brain: the scope or the boundaries
  were not understood.

## Ending well

[`offboarding-checklist.md`](offboarding-checklist.md).
