# Docker panel and scheduled reports

For the operator of one trusted brain. A single Starlette process hosts the
Spanish management panel, MCP Streamable HTTP and the scheduler. It also runs
the three built-in reports. It never executes shell commands from a user,
repository or model. The original [stdio setup](optional-runtime.md) still works.

## Start locally

Use Docker Compose v2 and a regular, self-contained Git checkout readable
by container UID 10001. Replace `demo` with an existing work unit, review
its whole page and choose the exact commit to serve. From the repository root:

```sh
export BRAIN_INSTANCE=demo-brain
export BRAIN_UNIT=demo
export BRAIN_COMMIT="$(git rev-parse HEAD)"
export BRAIN_ADMIN_TOKEN="$(openssl rand -hex 32)"
export BRAIN_MCP_TOKEN="$(openssl rand -hex 32)"
make brain-up
```

Save both random tokens in a secret manager outside the checkout. Keep them
available in the shell for subsequent Compose calls. The application rejects
matching tokens and values shorter than 32 characters. The image includes the
adapters and static assets. The checkout is mounted read-only at `/brain`.
Use a dedicated clone without personal files or credentials. Do not use a
linked worktree referencing another directory. The runtime reads the pinned
page from Git and checks live policy files from the mounted checkout.

| Address | Use |
|---|---|
| http://127.0.0.1:8322/ | Enter the admin token. The UI retains it in page memory until logout or reload. |
| http://127.0.0.1:8322/mcp | MCP client with `Authorization: Bearer <BRAIN_MCP_TOKEN>`. Only read tools are exposed. |
| http://127.0.0.1:8322/healthz | Unauthenticated liveness endpoint without project details. |

Set `BRAIN_WEB_PORT` for another local port. Choose a unique instance name
and volume per brain. Keep this local, single-operator deployment off the
public internet. It does not implement OAuth or multi-user access control.
The SDK accepts local hostnames. Do not configure a public proxy as-is.

## Try a report

Select **Ejecutar ahora**. **Actividad reciente** shows the result. Use
**Actualizar** to see background runs. The equivalent manual command is
`make brain-job JOB=project_review`. CLI results go to the terminal only.

| Job | Inputs and output |
|---|---|
| `project_review` | Counts occurrences of PENDING VALIDATION and BLOCKED in the pinned overview. These are text markers, not distinct tasks. |
| `source_review` | Reports counts of connected sources and those verified at least 90 days ago, using the live proactive configuration. |
| `signal_digest` | Counts observations and distinct kinds over the last 24 hours in the selected unit and source. It never fetches the original messages. |

The project check works on demand without enabling the proactive module.
Source review requires an active, valid module at level 1 or higher.
For the signal report, follow the [PostgreSQL setup](optional-runtime.md),
then export `BRAIN_SOURCE` and `BRAIN_READER_DSN` before starting the web
container. When using the separate Compose database with the same project
name, use host `postgres` and port `5432` from inside the container.
Grant the reader only schema usage and SELECT. No writer DSN is needed.
The two other reports and Git-only MCP work without a database.

## Authorize and schedule

1. Follow the [automation approval process](proactive/automations.md).
   Activate the proactive module, initialize its configuration and complete
   three useful manual trials for each report. Record accepted decisions
   covering the runtime and each job, including the allowed scheduling scope.
2. Merge the following example fields into `proactive/proactive.config.json`.
   Preserve other array entries, including the manual runtime and the
   `brain` file channel. Replace the sample owner and decision IDs. The
   panel cannot grant approval, change the source or raise the level.

```json
{
  "proactivity_level": 2,
  "timezone": "America/Argentina/Salta",
  "runtimes": [
    {"id": "brain-web", "kind": "persistent-agent", "owner": "Operator", "approval": "DEC-001"}
  ],
  "automations": {
    "project_review": {
      "enabled": true,
      "runtime": "brain-web",
      "channel": "brain",
      "decision": "DEC-002",
      "manual_trial_runs_done": 3
    }
  }
}
```

3. Run `make validate`. Repeat the job entry with its own authorization for
   each additional report. Open **Programación**, select days and local time,
   then **Programar**. Use **Guardar** to reschedule and **Pausar** to stop.
   This is the only scheduler for these entries. Do not also install cron jobs.

The scheduler checks every ten seconds and revalidates policy before running.
Each job runs automatically at most once per local date. The worker claims
its slot before starting. A crash, a missed minute or a failed run does not
cause a replay. Run manually if needed. A revoked decision pauses the affected job and records the reason.
An unreadable policy or validation failure blocks dispatch without deleting
the schedule. The panel shows En espera and records the first failure in
each incident per process. After repair, the next eligible slot runs normally.
The signal digest defaults to every day. A custom schedule can leave gaps
because the window always covers the previous 24 hours.
Review policy changes and reactivate explicitly. Never scale this service
above one replica per volume.

## Stop and recover

`make brain-stop` stops MCP, the panel and the scheduler together. Restart
with the same instance and unit to reuse the schedule. The named volume
stores settings, claims and the last 100 run summaries for up to 30 days
while running. The UI shows the newest 20. It stores no tokens or raw pages.
Change the pin and run `make brain-up` to deploy a new reviewed page or
return to a previous revision. Stop immediately to revoke that page.
No workflow merges knowledge, invokes a model or messages anyone.
