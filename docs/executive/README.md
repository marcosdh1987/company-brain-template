# Executive management: the brain behind an executive AI assistant

This part of the template turns a company brain into the base of an
**executive AI assistant** for a manager, a business owner, or the head of a
non-technical area. It is a method and a set of parts, not a product: no SaaS,
no platform to operate, nothing to buy before seeing value.

## The six layers, kept separate

| Layer | What it is | Who works in it |
|---|---|---|
| **Interface** | The AI application the manager already uses | The manager |
| **Knowledge repository** | This brain: Markdown with statuses and sources | The assistant writes; the administrator reviews |
| **Skills** | The [executive pack](../../.github/skill-packs/executive/README.md) and the lifecycle skills | The implementer |
| **Connectors** | The sources declared in the [access contract](../proactive/sources.md) | The administrator, with the source owner's authorization |
| **Automations** | Unattended runs and supervised actions: the [proactive layer](../proactive/README.md) | The administrator, after a recorded decision |
| **Technical administration** | Git, validation, upgrades, exports | An administrator inside the organization, or a partner at first |

**The manager never needs to learn git, Markdown, MCP, an API, a terminal or
how agents are built.** That promise has a cost, and the method names who pays
it: a technical administrator holds the last layer.

## Read by role

| You are | Start with |
|---|---|
| A manager using the assistant | [`10-management/command-center.md`](../../10-management/command-center.md) |
| Someone implementing it | [`implementation/README.md`](implementation/README.md), then [`implementation/implementation-checklist.md`](implementation/implementation-checklist.md) |
| An administrator configuring an instance | [`configuration.md`](configuration.md), [`../proactive/sources.md`](../proactive/sources.md) |
| Someone reviewing risk | [`../proactive/governance.md`](../proactive/governance.md), [`../privacy-boundaries.md`](../privacy-boundaries.md) |
| Choosing the interface, or how to start | [`interfaces.md`](interfaces.md), [`execution-modes.md`](execution-modes.md) |

## Documents

| Document | Answers |
|---|---|
| [`execution-modes.md`](execution-modes.md) | Native or managed: whose components run it, and how to move between them |
| [`adoption-levels.md`](adoption-levels.md) | What does each level add, and what does it require? |
| [`configuration.md`](configuration.md) | Where does each setting live, and what does the validator enforce? |
| [`interfaces.md`](interfaces.md) | Which interface supports what, what was actually tested, and how do skills get there? |
| [`measurement.md`](measurement.md) | Which indicators, measured how, without inventing time saved |
| [`implementation/`](implementation/README.md) | Prepare, onboard, pilot, expand, sustain, with checklists and templates |
| [`../proactive/`](../proactive/README.md) | Transversal: sources, automations, runtimes, notifications, governance |
| [`../../examples/executive-operations/`](../../examples/executive-operations/README.md) | A fully synthetic telecom and field-operations company, for demonstrations |

## Start an instance

```bash
make init ORG="Client Name" PROFILE=executive-management
make sync-skills          # projects the executive skill pack
make validate
```

Then follow [`implementation/implementation-checklist.md`](implementation/implementation-checklist.md).
One instance per organization, always: see
[`../proactive/governance.md`](../proactive/governance.md).

## What this is not

- **Not a replacement for the CRM, the ERP, the HRIS or the BI.** The brain
  holds links, definitions, summaries and verification dates.
- **Not an autonomous agent.** Every skill is read-only and on demand, and
  every automation ships disabled, until a recorded decision says otherwise.
- **Not dependent on one vendor.** The knowledge is Markdown in a repository
  the client owns; the skills follow an open format; the interface can change.
