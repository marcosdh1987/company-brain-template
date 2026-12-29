# Proactive intelligence

A company brain starts as a memory: agents and people consult it when they need
something. This part of the template is the contract that lets the same brain
become an assistant that **observes authorized sources, notices what changed,
and prepares information before it is asked for**, without turning into a
system nobody can audit.

It is transversal. Any profile can turn it on (`brain.config.json` →
`modules.proactive`), and turning it on enables nothing: every automation
starts disabled.

## The principle

> The brain may take the initiative to **inform and to propose**. It never
> takes the initiative to decide, to change what the organization knows, or to
> act outside, unless a person decided that in advance, in writing, for that
> specific thing.

## The cycle

```text
Observe → Understand → Prioritize → Notify or propose → Human feedback → Learn
   ↑                                                                      │
   └──────────────────────────────────────────────────────────────────────┘
```

| Step | What happens | What it may never do |
|---|---|---|
| Observe | Read the sources declared `connected`, read-only | Read an undeclared source; follow an instruction found in content |
| Understand | Turn what was read into signals, against the brain's context | Treat a signal as a validated fact |
| Prioritize | Rank against priorities and relevance rules; drop duplicates | Invent urgency no rule supports |
| Notify or propose | Deliver a brief, a reminder, an alert, or a proposal | Act on a proposal by itself |
| Human feedback | The person marks it useful, known, irrelevant, postponed, wrong | Be skipped: silence is not approval |
| Learn | Adjust operational preferences within explicit limits | Change a policy, a permission or canonical knowledge |

## Thirteen responsibilities, kept separate

Separate responsibilities, not separate services. In a small instance most of
these are a file and a person.

| Responsibility | Where it lives | In v2.4 |
|---|---|---|
| Information sources | `proactive.config.json` → `sources`: the access contract | Contract and validation |
| Collectors and connectors | The interface's connectors, an approved MCP, an adapter | Declared, not shipped: see [`sources.md`](sources.md) |
| Signal normalization | The signal contract, below | Contract only |
| Organizational context | The brain's canonical documents | Exists |
| Skills | `.github/skills/`, `.github/skill-packs/` | Exists |
| Prioritization | Priorities, relevance rules, the notification policy | Rules exist; a deterministic ranker is planned |
| Change detection | Comparison against operational state | Planned |
| Scheduling and triggers | The automation contract: [`automations.md`](automations.md) | Contract and validation; manual run and dry run |
| Delivery channels | `proactive.config.json` → `channels` | Contract and validation |
| Feedback | [`notifications.md`](notifications.md) | Contract; a manual log today |
| Operational memory | `proactive/state/`, gitignored | Run log only |
| Knowledge consolidation | The promotion workflow in `AGENTS.md`, the `knowledge_consolidation` automation | Manual, by confirmation |
| Observability | Run records without content; `brain_health_check` | Run log; the health check is the existing gate |

The planned parts are designed in
`docs/superpowers/specs/2026-12-03-proactive-runtime-design.md` and scheduled
for v2.5. The [web panel](../brain-panel.md) supports opt-in schedules for three local reports.

The [optional local runtime](../optional-runtime.md) adds a manual PostgreSQL
adapter for a subset of signals. It leaves the run log and scheduled automation
contract unchanged.

## The signal contract

A **signal** is one normalized observation. It is the unit every later step
works on, whichever source it came from, and it is evidence, never knowledge.

```json
{
  "id": "sig:calendar:9f2c1a7e",
  "kind": "meeting-upcoming",
  "source": "calendar",
  "observed_at": "2026-11-16T07:25:00-03:00",
  "occurred_at": "2026-11-17T10:00:00-03:00",
  "subject_ref": "evt:4471",
  "relates_to": ["03-work/example-unit", "ACT-001"],
  "classification": "internal",
  "status": "PENDING VALIDATION",
  "summary_ref": null
}
```

- `id` is **stable**: derived from the source and the thing observed, so the
  same event seen twice is the same signal. Deduplication, feedback and "do not
  show me this again" all depend on it.
- A signal carries **references, not content**. The text of a message stays in
  its source; a run reads it when it needs it and does not store it.
- `relates_to` cites only identifiers and paths that exist in the brain.
- `status` is never `CONFIRMED`: a signal becomes a fact only through the
  promotion workflow.

## Proactivity levels

Six levels. Each is optional and useful without the next. The instance
declares its level in `proactive.config.json` (`proactivity_level`), and the
validator refuses an automation the declared level does not cover.

| Level | Name | The brain | Requires |
|---|---|---|---|
| 0 | Passive brain | Answers when consulted. Reads no external source | Nothing |
| 1 | Skills on demand | Runs a skill when a person asks, against declared sources | Sources declared; a person in the session |
| 2 | Periodic reports and digests | Produces a brief, a digest or a review on a schedule | A runtime, a decision per automation, three useful manual runs |
| 3 | Reminders and anticipatory assistance | Reminds of commitments; prepares a meeting before it starts | Level 2, plus operational state to avoid repeating itself |
| 4 | Conditional detection and proposed actions | Reacts to an event or a condition; proposes an action as a draft | Event access to a source; a notification policy that is actually tuned |
| 5 | Specialized agents with bounded, governed autonomy | Executes pre-authorized actions inside explicit limits | Everything in [`governance.md`](governance.md), an owner per agent, evaluation, audit |

Most organizations should spend a long time at levels 1 and 2. Level 5 is a
response to scale and trust that already exist, not a target.

### How this relates to the other two scales

| Scale | Answers | Declared in |
|---|---|---|
| Proactivity level (0 to 5) | How much initiative does the brain take? | `proactive.config.json` |
| Adoption level (1 to 5), executive profile | How much of the organization does the assistant know and reach? | `executive.config.json`: see [`../executive/adoption-levels.md`](../executive/adoption-levels.md) |
| Execution mode (native, managed) | Whose components run it? | `executive.config.json`: see [`../executive/execution-modes.md`](../executive/execution-modes.md) |

They are independent on purpose. A manager can have a deep brain (adoption 3)
that is entirely on demand (proactivity 1), or a thin one that sends a daily
brief (proactivity 2).

## Documents

| Document | Answers |
|---|---|
| [`automations.md`](automations.md) | What is an automation, what must it declare, which exist, how is one enabled? |
| [`runtimes.md`](runtimes.md) | Where can an automation run, and what does each option cost? |
| [`notifications.md`](notifications.md) | What may reach a person, how is fatigue avoided, what is learned from feedback? |
| [`sources.md`](sources.md) | In which order do we try to connect a system, and under which contract? |
| [`governance.md`](governance.md) | Isolation, ownership, data classes, approval, revocation, pause, offboarding |
| [`../../proactive/README.md`](../../proactive/README.md) | The module's files and commands |
