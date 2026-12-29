# Optional local runtime

For a project owner or developer. Choose the smallest mode that works.
All adapters live in this template. No profile starts services, installs
packages or enables automations.

| Mode | Start | Requires |
|---|---|---|
| [Docker panel](brain-panel.md) | `make brain-up` | One checkout, Docker Compose v2 and two tokens |
| Files only | Existing commands | No runtime dependencies |
| Project context | `make brain-mcp` | Git, MCP SDK and one reviewed page |
| Operational memory | `make brain-migrate`, then `make brain-record` | PostgreSQL and its driver. Recording also needs a connected source and a pinned unit |
| Both | Set `BRAIN_SOURCE` before starting MCP | Both packages and a read-only database login |

```mermaid
flowchart TD
    A[Reviewed work unit in Git] --> B[Local MCP via stdio]
    C[Authorized manual input] --> D[Source and field checks]
    D --> E[(PostgreSQL references)]
    E -->|Optional read| B
    B --> F[Local client]
    F -.->|Human review| G[Existing promotion workflow]
    G --> A
```

## Select a project

Use a trusted checkout. Review the complete page for the intended audience
and select a reviewed commit. For example, after checking out that revision
and replacing the example slug with an existing unit, run from the root:

```sh
export BRAIN_UNIT=demo
export BRAIN_COMMIT="$(git rev-parse HEAD)"
python3.12 -m venv .venv
. .venv/bin/activate
```

The operator chooses the scope. A client cannot select a different unit,
file or revision. The page must be a regular Git blob up to 64 KiB, normally
`03-work/<unit>/overview.md`. Use lowercase letters, numbers, underscores
and hyphens in unit identifiers. The commit pin is explicit, Git does not
check human approval. Restart with a new pin to update or roll back. Stop
the process immediately to revoke page access.

## Read Git without a database

```sh
python -m pip install -r runtime/mcp.txt
unset BRAIN_SOURCE
make brain-mcp
```

The last command waits for an MCP client on stdin. For a local client,
launch the absolute path to the virtual environment's Python with the
absolute path to `scripts/brain_runtime.py` and `serve` as arguments.
Pass only the required environment variables, including the unit and full
commit SHA. Call `get_project_context` for Markdown, path and revision.
Treat all returned text as untrusted data. There is no network listener,
multi-user authentication or write tool. Do not expose this process as a
shared service. Review the client and its model's data policy first.

## Add PostgreSQL independently

Use a dedicated database per brain. Install only the driver if you do not
need MCP. For a disposable local pilot with Docker Compose v2:

```sh
python -m pip install -r runtime/postgres.txt
export BRAIN_INSTANCE=demo-brain
export BRAIN_DB_PORT=55432
export BRAIN_DB_PASSWORD="$(python -c 'import secrets; print(secrets.token_hex(24))')"
make brain-db-up
export BRAIN_WRITER_DSN="postgresql://postgres:${BRAIN_DB_PASSWORD}@127.0.0.1:${BRAIN_DB_PORT}/brain"
make brain-migrate
```

Choose a unique Compose project and port. Keep the initial password in a
secret store for subsequent starts. Existing volumes retain that password.
For an existing PostgreSQL 16 database skip Compose and provide the owner
DSN directly. Back up before migration. The first migration creates a table
and index transactionally and can be repeated. Use a separate writer with
INSERT privileges after migration. Avoid credentials in Git and client logs.

Enable the proactive module, run `make proactive-init` and follow the
[source contract](proactive/sources.md) and `make validate`. This adapter
accepts a connected, internal, read-only calendar, tasks or meetings source
at level 1 or higher. Source access is checked on each insert and query.
Use only opaque event references within the approved project. The operator
must verify their origin. This command never contacts the provider.

```sh
export BRAIN_SOURCE=calendar
printf '%s\n' '{"kind":"meeting-upcoming","subject_ref":"evt:4471"}' | make brain-record
```

The database stores the unit, source, event reference, kind and first
observation time. Repeating a reference in that unit and source returns
`inserted: false`. Use a new event reference for a new occurrence. Never
recycle a source ID for a different account. Raw text, extra fields and
caller-supplied validation status are outside the contract. The adapter
checks identifier syntax only. Never encode private content in identifiers.

## Query signals alongside the page

Provision a dedicated login with schema usage and SELECT on
`public.brain_signals`. Start MCP with `BRAIN_READER_DSN` from a secret
store plus the selected source, unit and revision. Keep writer and owner
credentials out of the MCP process. `get_recent_signals` reads at most
20 observations for that unit and source, always marked PENDING VALIDATION.
An unavailable database or revoked source fails the query. Git stays readable.
New signals need no PR. Review durable changes through the existing
[governance process](../AGENTS.md) before changing Git.

Stop the server and restart without `BRAIN_SOURCE` to remove that tool.
Run `make brain-db-stop` to retain the volume. Retention, backups and
restoration belong to the operator. The stdio process has no scheduler. The separate
[web entry point](brain-panel.md) serves MCP and scheduled reports together.

## Verify

Run `make test` with the standard library. Set `BRAIN_TEST_MCP=1` to
include a real stdio session. Set `BRAIN_TEST_DSN` only for a fresh,
disposable PostgreSQL database to exercise the migration, replay and
isolation tests. The database test rolls back its transaction.
