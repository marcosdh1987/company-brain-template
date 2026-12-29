# Company Brain Template — v2.4

Template for instantiating a **company brain**: the persistent, agent-readable
knowledge base for an engagement with one organization — its context,
decisions, requirements, conventions, systems, vendors, and evidence. It is
the **context** layer that complements the **execution** layer (the
engineering harness, [`ml-python-base`](https://github.com/marcosdh1987/ml-python-base)).

This structure is not theoretical: it consolidates what two real client brains
converged on independently, plus the traceability patterns they developed
(status vocabulary, source registers, promotion pipeline).

Four files, four purposes — read them in this order:

- **[`Home.md`](Home.md)** — the reader's door: a link table into every part of
  the brain, for whoever is not here to change how it works.
- **[`START_HERE.md`](START_HERE.md)** — context router: where to look first
  for a given task.
- **[`AGENTS.md`](AGENTS.md)** — the operating rules.
- **`README.md`** (this file) — what the template is and how it fits together.

Company Brain provides one shared knowledge layer with multiple
interfaces: [Obsidian](docs/obsidian.md) (Canvas, Graph, backlinks) for
visual/human navigation, Git + Markdown for portability and diffing, and
Claude Code / Codex / OpenCode for agentic work. All three read and
write the same Markdown — nothing important ever lives only in one of
them.

## The core idea: an evidence → knowledge pipeline

```text
raw material           promotion               canonical knowledge
99-inbox/          →   analyze, extract,   →   06-decisions/  05-requirements/
01-meetings/           validate, cite          00-context/    03-work/ …
09-references/
```

Raw material is **evidence, not facts**. Everything promoted into canonical
documents carries a status (`CONFIRMED` / `PENDING VALIDATION` / `INFERRED` /
`SUPERSEDED` / `BLOCKED`) and a source. The full rules live in
[`AGENTS.md`](AGENTS.md) — the single source of operating instructions.

## Company Brain or Project Brain?

Read the [knowledge model](docs/knowledge-model.md) to choose a scope, trace
a decision to evidence and see how projects relate to shared policy. Direct
use with Claude Code or Codex requires no service. See the
[activation guide](runtime/README.md) when you need MCP, the panel or PostgreSQL.

## When to use it (and when not to)

**Not on day one of a single-repo project.** There, the project brain lives
inside the code repo (`memory/`, `docs/adr/`). This template earns its place
when the engagement spans **more than one repo, more than one work unit, or a
consulting relationship** where evidence and decisions must outlive any single
codebase. Full progression: the harness guide's "Adopting the Harness in an
Existing Project".

## Quick start

```bash
# 1. Instantiate (choose an engagement profile)
make init ORG="Acme Inc." PROFILE=consulting
#    profiles: consulting | delivery-oversight | development | full |
#              team | engineering-management | consulting-company |
#              client-engagement | org-layer | executive-management
#
#    org-layer is the shared organization brain: company context, conventions,
#    policy and org-wide decisions, with no work units. A team's own brain
#    references it as a source of record instead of copying it.
#
#    executive-management is a manager's brain behind an executive AI
#    assistant: see "Executive management" below.

# 2. Populate with the bootstrap skill (from your AI assistant)
#    → .github/skills/bootstrap_company_brain.md
#    Mine sources first, interview second, invent nothing.
#    Taking over an org with history? The skill has a migration mode:
#    everything into 99-inbox → source register → gradual promotion.

# 3. Validate
make validate

# 4. If the org has code repos: register them and clone the workspace
#    → 04-architecture/repos.yaml, then: make workspace
```

## Structure (modules)

Modules are activated per engagement in `brain.config.json`; the validator
only enforces active ones. Core modules are always on. Numbered folders
beyond the core set (`10-management/`, `11-ml-governance/`, `12-capabilities/`,
`13-security/`, …) are **domain modules**: optional, never assumed, declared
one place — `brain.config.json`.

| Module | Core | Contents |
|---|---|---|
| `00-context/` | ✔ | company overview, engagement scope, stakeholders, glossary |
| `01-meetings/` | ✔ | transcripts (evidence) + minutes (reviewed) + intake template |
| `02-organization/` | | ways of working, conventions (engineering, git, ticketing, communication), AI policy, ownership, org-level runbooks, role hubs |
| `03-work/` | | one folder per work unit, tiered T0/T1/T2 by rigor (`_templates/` shows each shape) |
| `04-architecture/` | | systems map, `repos.yaml` (code repo registry), integrations |
| `05-requirements/` | | functional, non-functional, business rules, open questions |
| `06-decisions/` | ✔ | `decision-log.md` — immutable `DEC-XXX` register |
| `07-delivery/` | | status, roadmap, action items, validation matrix, periodic check |
| `08-vendors/` | | vendor register + evaluations |
| `09-references/` | ✔ | primary sources (contracts, vendor docs) + **source registers** |
| `10-management/` | | optional: a manager's priorities, objectives, indicators and processes, the command center, and the assistant's outputs; off by default, on for `executive-management` |
| `proactive/` | | optional, transversal: the access contract for sources, the automation catalog, channels and runtimes; off by default, available to every profile, on for `executive-management`; every automation starts disabled |
| `12-capabilities/` | | optional — capability register (`researched → piloted → proven`), on by default for `consulting-company` |
| `maps/` | | optional — Obsidian Canvas views (`home.canvas` launcher + starter maps) over the same Markdown; on by default for every profile, never a source of truth |
| `14-people/` | | optional — minimal Person/Team entities for navigation, not an HRIS; off by default, on for `team`, `engineering-management`, `consulting-company`; strict privacy boundary in `14-people/README.md` |
| `99-inbox/` | ✔ | landing zone for unprocessed material |
| `memory/` | ✔ | org-level learnings and patterns (quarterly review reports land here) |

## Executive management: the brain behind an executive AI assistant

The `executive-management` profile turns a brain into the base of an assistant
for a manager, a business owner or the head of a non-technical area. It is a
method and a set of parts, not a product:

- **A profile and a module.** `10-management/` adds the four registers no other
  module holds (priorities, objectives, indicators, processes) and a command
  center. Commitments, risks, decisions, projects and vendors stay where they
  already live.
- **A skill pack.** Ten skills (daily brief, meeting preparation, follow-up,
  company knowledge, decision brief, weekly review and four more), projected
  only for brains that ask for them, vendor-neutral, and exportable to a chat
  interface with `make export-executive`.
- **Two execution modes.** Native: an AI interface the organization already
  licenses, exported skills and its own connectors, with no server and nothing
  built. Managed: the full brain plus components the organization operates.
  Start in the first; move only for a reason.
- **Five adoption levels**, each useful on its own, from an assistant on top of
  mail and calendar to governed AI operations.
- **An implementation guide**: prepare, onboard, pilot, expand, sustain, with
  checklists, templates and a measurement framework.
- **A synthetic reference implementation** for demonstrations:
  [`examples/executive-operations/`](examples/executive-operations/README.md).

The manager never needs git, Markdown, MCP or a terminal; an administrator
holds that layer. Start at
[`docs/executive/README.md`](docs/executive/README.md).

## Proactive intelligence: from memory to assistant

A brain starts as a memory that is consulted. The `proactive` module, available
to every profile and off by default, is the contract that lets it take the
initiative to **inform and to propose**: observe authorized sources, notice what
changed, prepare information before it is asked for.

- **A skill says how; an automation says when.** A catalog of fifteen
  automations (daily brief, digests, meeting preparation, reminders, weekly and
  monthly reviews, knowledge consolidation, a health check) declares for each
  its trigger, sources, runtime, permissions, delivery, retries, retention and
  approval. Three built-in reports can run in the local panel.
- **Everything ships disabled.** An automation runs unattended only with an
  accepted decision, a declared runtime and three useful manual runs, and
  `make validate` enforces it.
- **Four trigger modes** (on demand, scheduled, event-driven, conditional) and
  **seven kinds of runtime**, from a person in a session to an enterprise
  workflow. The template defines the contract; the instance picks the runtime.
- **Six proactivity levels**, from a passive brain to bounded, governed
  autonomy, each optional.
- In this release: contracts, validation, a manual run and a dry run
  (`make automation-plan ID=daily_brief`). Scheduling is opt-in.

Start at [`docs/proactive/README.md`](docs/proactive/README.md).

## Optional local runtime

Run `make brain-up` after [configuring the Docker panel](docs/brain-panel.md)
to serve MCP over HTTP, schedule three built-in reports and inspect recent
runs in a single container. Bindings default to localhost. No schedule starts
without prior authorization and explicit activation in the panel.

Start with files and Git. When a project needs conversational access, serve
one reviewed work-unit page over MCP stdio. Add PostgreSQL independently
for operational references, or enable both to query recent signals. All
adapters ship here and stay off until invoked. See the
[activation guide](docs/optional-runtime.md) for setup, tests and rollback.

## Working with code repos: the workspace model

The brain never contains client application code and code repos are **never submodules** of the
brain. The layout is hub-and-spoke with sibling clones:

```text
~/work/acme/
├── acme-brain/          ← this repo (the hub)
├── api-payments/        ← code repo, its CLAUDE.md imports ../acme-brain/…
└── web-portal/          ← code repo, same
```

Day 1 for a developer: clone the brain, run `make workspace` — it reads
`04-architecture/repos.yaml` and clones every registered repo alongside.
Full rationale, CI variant, and degradation behavior: [`docs/workspace.md`](docs/workspace.md).

Every instance is a **fork of this template with shared git history**, so a new
release arrives as `git merge upstream/main`, not as a manual port. How to start
one and how to take a release: [`docs/upgrading.md`](docs/upgrading.md).

## Commands

| Command | What it does |
|---|---|
| `make init ORG="…" [PROFILE=…]` | Instantiate for an organization with an engagement profile |
| `make validate` | Structure (per config), links, duplicate IDs, Canvas file-node and text-card links, work-unit frontmatter, index staleness, README/CHANGELOG version match; reports unsourced decisions, status, work-unit and possible-secret debt |
| `make test` | Run the template's own tests (standard library only): profiles, the executive configuration contract, the skill-pack contract, and an end-to-end instantiation |
| `make index` | Regenerate `03-work/INDEX.md` (and other module indexes) from frontmatter |
| `make workspace` | Clone all code repos from `repos.yaml` as siblings of this repo |
| `make stats` | Content stats per active module |
| `make sync-skills` | Sync working skills from the harness + regenerate `.claude/` `.codex/` `.agents/` `.opencode/` projections. Refuses an upstream skill that would drop frontmatter keys and keeps the local copy; `python3 scripts/sync_skills.py --force` overrides |
| `make export-executive [SET=pilot\|full] [SKILL=<name>] [LAYOUT=folder\|root] [WITH_PROFILE=1]` | Export executive skills as reproducible ZIPs for a chat interface that cannot read the repository. Generic by default; the client profile is opt-in. Writes to `dist/`; uploads nothing |
| `make automations` | List the automation catalog as this instance sees it |
| `make automation-plan ID=<id>` | Dry run of one automation: gates and sources, writes nothing |
| `make automation-run ID=<id> [DRY_RUN=1]` | Manual run: checks the gates, records the run without content, hands off to the assistant |
| `make proactive-init` | Create `proactive/proactive.config.json` from the example, once |
| `make release-check` | Before publishing: nothing instance-specific, personal or stray would ship |
| `make new-view NAME=<slug>` | Create a new empty Canvas view at `maps/<slug>.canvas` (refuses to overwrite an existing one) |
| `make opencode` | Launch the OpenCode TUI with `.env` loaded (falls back to the harness `.env`) |
| `make opencode-doctor` | Check the opencode install, which `.env` was loaded, and endpoint reachability |

## Skills and multi-tool discovery

The brain ships its lifecycle skills, optional **skill packs** (projected only
when `brain.config.json` lists them under `skill_packs`), and **syncs working skills**
(brainstorming, planning, research, writing, retrospectives) from the
engineering harness — declared in `brain.config.json`, locked in
`skills-lock.json`. `make sync-skills` also regenerates native projections so
**Claude Code/app, Codex, Antigravity, and OpenCode** all discover every skill.

An internal skill is either a flat `.github/skills/<name>.md` or a
`.github/skills/<name>/SKILL.md` folder that bundles the scripts, templates or
references it runs — executable bits survive the projection, so a skill can
ship the tool it calls. Details: [`docs/skills.md`](docs/skills.md).

## Running the brain with OpenCode

The brain is a working repository, so it gets a runtime of its own: OpenCode,
pointed at the AI Gateway (LiteLLM), at LAN servers (Ollama / LM Studio), or at
cloud models — the same `.env` variable contract as the engineering harness, so
one `.env` serves both repos.

```bash
cp .env.example .env     # models, gateway URL/token, LAN endpoints
make opencode-doctor     # install, which .env loaded, endpoint reachability
make opencode            # launch the TUI
```

`opencode.json` maps the providers; `OPENCODE.md` is the adapter that points
OpenCode at `AGENTS.md` and carries the generated skill list. On a small
self-hosted model, `LOCAL_AGENT.md` keeps it from losing the task.

## Principles

1. **Evidence ≠ knowledge.** Raw material lands in inbox/meetings/references;
   only cited, statused content becomes canonical.
2. **Stale context is worse than missing context** — the quarterly review
   (skill `quarterly_context_review`) exists to fight drift.
3. **Everything has a human owner** (`02-organization/ownership.md`).
4. **Decisions are immutable** — supersede, never edit. Only Status,
   Observed (filled at review) and a pending Expected (completed once,
   dated) change on an existing entry.
5. **Nothing sensitive** — agents read this; reference secrets, never store them.
