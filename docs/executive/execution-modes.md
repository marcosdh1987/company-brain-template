# Execution modes: native and managed

Two complementary ways to run the same assistant. They differ in **whose
components do the work**, not in what the assistant is for. An organization
starts in one and may stay there.

| | Native AI mode | Managed brain mode |
|---|---|---|
| For | Non-technical users, adoption pilots | Organizations that need control, automation and persistence |
| Runs on | An enterprise AI interface the organization already licenses | The same interface, plus components the organization operates |
| Skills | Exported and uploaded (`make export-executive`) | Read from the repository; also exported where useful |
| Sources | The interface's native connectors; an approved MCP server; a manual export | Also APIs, adapters, bridges, services |
| Knowledge | Minimum business context: a few documents, or a small brain in a connected folder | The full company brain, validated |
| State | Whatever the interface keeps | Operational state under `proactive/state/` |
| Scheduling | The interface's own scheduled tasks, if it has them | Any runtime: see [`../proactive/runtimes.md`](../proactive/runtimes.md) |
| Needs a server or a Python runtime | No | For the parts that use them |
| Needs an administrator | For setup and occasional changes | Continuously |
| Declared as | `"execution_mode": "native"` | `"execution_mode": "managed"` |

`execution_mode` lives in `10-management/executive.config.json`. In native
mode `make validate` rejects a connected source whose interface needs a
component of the organization's own (`api`, `adapter`, `ui-automation`,
`service`): that is exactly what native mode promises not to require.

## Native AI mode

**Start here.** Nothing is built and nothing is hosted.

What is used:

- An enterprise AI interface, with its data terms checked against the AI
  policy.
- The pilot skills, exported: `make export-executive SET=pilot`.
- The interface's connectors, authorized by the source owners, read-only.
- An assistant profile in the interface's project instructions:
  `make export-executive SET=pilot WITH_PROFILE=1` renders it.
- Minimum business context: a company overview and the current priorities,
  attached to the interface's project, or kept as a small brain in a folder the
  interface can open.

What it does not need: a dedicated server, a Python runtime on the manager's
machine, a deterministic engine, or the whole brain.

What each pilot skill can do in a chat interface **as its procedure requires**
(what was actually tested on which interface is in
[`interfaces.md`](interfaces.md)):

| Skill | Without any repository | With a small brain in a connected folder |
|---|---|---|
| `daily_brief` | Agenda and what the principal says; delivered in the session | Adds commitments, risks and pending decisions; saved as a file |
| `prepare_meeting` | From the calendar event and the principal's goal | Adds what was left open, from the meeting's log |
| `follow_up_tracker` | A list kept for the session only; **nothing persists** | A register that persists between sessions |
| `company_knowledge` | Only against documents attached to the project; otherwise it declines | The brain, with status and source per statement |
| `decision_brief` | From what the principal provides; no precedent check | Adds past decisions and objectives |

The honest limit of native mode without a repository is **persistence**:
commitments, decisions and context live only as long as the interface keeps
them. That is the signal to add a brain, and it does not require leaving
native mode.

## Managed brain mode

When the organization needs more control than an interface gives.

What can be added, each one independently:

- The full company brain, with its validator as a gate.
- Deterministic scripts: the engine that selects and ranks while the model
  only writes. Planned for v2.5:
  `docs/superpowers/specs/2026-12-03-proactive-runtime-design.md`.
- Source adapters and read-only bridges for systems with no connector.
- MCP servers the organization runs.
- Scheduling on a runtime the organization controls.
- Persistent operational state, feedback and deduplication.
- Observability: run records, source freshness, health checks.
- Integrations of its own.

Managed mode costs an administrator, a machine or a service that stays up,
credentials to keep in a vault, and something to maintain. Enter it for a
reason that native mode cannot answer.

## Moving from one to the other

Incremental, and reversible at each step. No step requires the next.

| Step | Trigger for taking it | What changes | Mode |
|---|---|---|---|
| 1. Skills and connectors | A manager wants help today | Exported skills, connectors, a profile | native |
| 2. Minimum context | The assistant keeps asking for the same background | A company overview and priorities, attached or in a folder | native |
| 3. A small brain | Commitments and decisions need to survive the session | The repository, with someone to commit; the interface opens the folder | native |
| 4. The validated brain | Several people rely on it; drift would hurt | `make validate` as a gate, the lifecycle skills, a quarterly review | native or managed |
| 5. A source with no connector | A needed system has no native connector or approved MCP | An adapter or a bridge: `execution_mode` becomes `managed` | managed |
| 6. Unattended runs with the brain | The same brief is requested every morning, and it needs the registers | A runtime that can see the repository; the deterministic engine when it ships | managed |
| 7. State, feedback, observability | Repetition and noise become the main complaint | Operational state and the notification policy, enforced by the runtime | managed |

Steps 1 to 3 are a pilot. Many organizations never need more than step 4.

Going back is the same table read upward: disable the automations, suspend the
sources that needed components of your own, set `execution_mode` to `native`.
The brain and the skills do not change.

## What stays the same in both modes

- The skills: one file, three ways to run it.
- The access contract in `proactive/proactive.config.json`: sources are an
  allowlist, read-only by default.
- Drafts instead of actions, confirmation before a register changes.
- The privacy boundaries and the AI policy.
- The organization owns its knowledge, in Markdown, in its own repository.
