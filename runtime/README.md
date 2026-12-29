# Which services should I start?

For operators and project leads. Start with Git. Add a service only when
you can name a workflow it enables. All modes use the same
[knowledge model](../docs/knowledge-model.md). The desktop reader and
external agents are independent options.

```mermaid
flowchart TD
    A["Git and Markdown"] --> B{"What do you need?"}
    B -->|Read or edit with a coding agent| C["No service"]
    B -->|Give a client one reviewed page| D["MCP over stdio"]
    B -->|Browser controls or HTTP MCP| E["Docker web container"]
    B -->|Keep operational references| F["PostgreSQL"]
    F -.->|Optional reader| D
    F -.->|Optional reader| E
```

## Activation checklist

| Need | Start | Check | Stop |
|---|---|---|---|
| Work directly with Claude Code or Codex | Open the trusted checkout and follow [START_HERE](../START_HERE.md) | Ask for a decision and check the cited source. Run `make validate` | Close the session |
| Give an MCP client a reviewed project page | [Configure stdio](../docs/optional-runtime.md), then `make brain-mcp` | Call `get_project_context` and compare the path and commit | End the client subprocess |
| Inspect reports or connect a local HTTP client | [Configure Docker](../docs/brain-panel.md), then `make brain-up` | Open the panel, run project review and inspect the result | `make brain-stop` |
| Record repeated observations without Git commits | [Configure PostgreSQL](../docs/optional-runtime.md), then `make brain-db-up` and `make brain-migrate` | Use `make brain-record` twice with the same authorized test reference. The second insert returns false | `make brain-db-stop` for the local database |
| Run recurring reports | Enable the proactive contract and approve each job, then schedule it in the panel | Verify the timezone, run history and pause control | Pause the schedule or stop the web container |

These choices are independent. The Docker web process includes the panel,
HTTP MCP and scheduler. Starting it does not start PostgreSQL. Running
stdio and HTTP together is unnecessary for a single client.

## Local Docker example

Use a separate trusted checkout readable by UID 10001. Replace the slug
and inspect the complete page at the chosen revision before exposing it.
Use a unique instance name per brain and keep both tokens in a secret
manager outside the checkout. Retain the environment for the stop command.

```sh
export BRAIN_INSTANCE=example-engineering
export BRAIN_UNIT=order-sync
export BRAIN_COMMIT="$(git rev-parse HEAD)"
export BRAIN_ADMIN_TOKEN="$(openssl rand -hex 32)"
export BRAIN_MCP_TOKEN="$(openssl rand -hex 32)"
unset BRAIN_SOURCE BRAIN_READER_DSN
make brain-up
curl -fsS http://127.0.0.1:8322/healthz
```

Open http://127.0.0.1:8322/ with the admin token. Give a compatible client
the separate MCP bearer token and http://127.0.0.1:8322/mcp. This mode
is for one trusted local operator. There is no multi-user authorization.
Do not publish the endpoint to the internet. Use one replica per volume.

## What changes when a service is active?

| Layer | What it sees | When it changes |
|---|---|---|
| Direct agent | Files and tools allowed by its environment | The checkout may include uncommitted edits |
| Project MCP | One configured Git page up to 64 KiB | Pin the new SHA and restart the process |
| Operational MCP | At most 20 recent references from the selected unit and source | Rechecks live source policy on each read |
| Panel | Three built-in reports, settings, claims and run summaries | Local volume persists across restarts |
| PostgreSQL | Unit, source, event reference, kind and first observation time | Manual intake with an authorized source |

A Git-only review counts text markers. Source freshness needs a valid
proactive configuration. The 24-hour digest additionally needs a connected
source, PostgreSQL and a reader login. Set `BRAIN_SOURCE` and
`BRAIN_READER_DSN` only after those are ready. Keep the writer credential
out of the server. For the Compose database in the same project, connect
from the web container to `postgres:5432`.

For unattended runs, activate `modules.proactive`, run `make proactive-init`,
complete the required trials and decisions, validate the configuration and
use the [panel instructions](../docs/brain-panel.md). Starting the panel alone
never approves an automation. Only the three built-in jobs run there.

To return to files only, pause schedules, stop MCP clients and stop any
containers you started. Retain or back up volumes according to local policy.
No service supplies full-repository semantic search, automatic cross-brain
retrieval or a graph database. No model provider is required for the reports.
