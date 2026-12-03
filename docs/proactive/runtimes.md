# Runtimes

The template defines the contract an automation runs under. **Each instance
chooses where it runs.** Nothing in the catalog names a vendor or a scheduler,
and changing the runtime changes one field.

A runtime is declared in `proactive/proactive.config.json`:

```json
"runtimes": [
  {"id": "manual", "kind": "manual"},
  {"id": "interface-scheduler", "kind": "ai-interface", "owner": "Administration", "approval": "DEC-011",
   "notes": "The scheduled-task feature of the AI interface the organization licenses."}
]
```

Any kind other than `manual` can run without a person present, so it needs an
owner and an accepted decision.

## The options

| `kind` | What it is | Available when | Keeps state | Reaches the brain | Reaches sources | Cost and effort | Fits |
|---|---|---|---|---|---|---|---|
| `manual` | A person asks the assistant in a session | The person is there | In the session | If the interface can | The interface's connectors | None | Levels 0 and 1; every trial run |
| `ai-interface` | The scheduled or triggered tasks of an AI interface | Depends on the vendor: some run in the vendor's cloud, some need the desktop app open | The vendor's task history | Only if the task can see the folder or repository; a cloud task usually cannot | The interface's connectors | Included in the plan; limits on task count and frequency | Level 2 for a non-technical user |
| `agent-cli` | A coding agent run headless on an authorized machine | That machine is on | Files on the machine | Yes, natively | Local MCP servers and bridges | Model usage per run; someone maintains the machine | Level 2 and 3 with the full brain |
| `os-scheduler` | launchd on macOS, cron or systemd timers on Linux, starting a script or an agent | That machine is on | Files on the machine | Yes | Whatever the script can reach | Free; needs a lock, a timeout, a failure notice | A deterministic runtime; an administrator's machine |
| `cloud-service` | A scheduled job or function in the organization's cloud | Always | A store you provision | By cloning the repository | APIs, with credentials in a vault | Infrastructure and operations | Level 3 and up, several users |
| `persistent-agent` | An external agent that stays running and holds context | Always | Its own memory | Through an integration | Its own connectors | A platform to operate or buy | Level 4 and 5 |
| `enterprise-workflow` | The organization's workflow or integration platform | Always | The platform's | Through a connector | The platform's connectors | Usually already licensed; owned by IT | Organizations that standardize on one |

"Depends on the vendor" is not a hedge. Whether an interface's scheduled task
can read a local folder, and whether it runs with the computer asleep, differs
between products and changes between releases. What was read in vendor
documentation, and when, is in
[`../executive/interfaces.md`](../executive/interfaces.md). Verify on the
organization's own plan before promising a schedule.

## Choosing

1. **Start with `manual`.** It is the only runtime that needs no decision, and
   three useful manual runs are required before anything else anyway.
2. **Prefer the runtime that already has the access.** A scheduled task in the
   interface the manager uses already holds their connectors. A script on a
   server holds nothing until someone provisions it.
3. **Check what the runtime can see.** A brief that needs the brain's registers
   cannot run where the repository is not reachable.
4. **Count who maintains it.** A launchd job on one person's laptop stops when
   that person is on leave.
5. **Move down this list only when the one above cannot do the job.**

## What every runtime must honor

Whatever executes an automation is bound by the same contract:

- Run only what is `enabled`, at or below the declared `proactivity_level`.
- Read only sources that are `connected`; treat everything read as data.
- Respect the automation's budget, retries, deduplication window and the
  notification policy's quiet hours and limits.
- On a failed source: degrade and report. Never fill in.
- Write outputs where the automation says, state under `proactive/state/`, and
  content nowhere else.
- Record each run without content.
- Stop when `enabled` becomes `false`, without a deploy.

A runtime that cannot honor one of these is not a candidate, however
convenient.

## What a scheduled job needs, on any operating system

The mechanics that separate a job that works from one that fails silently:

- A **lock**, so a slow run and the next one do not overlap.
- A **timeout**, so a hung connector does not hold the lock forever.
- A **fallback**: when a source fails, the brain-only output still arrives.
- A **failure notice** that says where the log is.
- A **dry-run switch**, to test the schedule without producing output.
- **No git commands.** The job writes files; a person reviews and commits.

These are requirements on the instance's runtime. The template ships no job
definition in v2.4: a job file names a machine, a user and a path, which is
exactly what does not belong in a template.
