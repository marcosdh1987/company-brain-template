# Sources and integration strategy

How a system becomes a source the brain may read. The same contract serves
every profile and every skill. Two rules come
before everything else:

1. **Read-only first.** Every integration starts with read access. A write is
   a later, separate decision.
2. **Do not build what the interface's vendor already solved.** A connector
   maintained by someone else is a connector you do not maintain.

## The hierarchy: try in this order

| # | `interface` value | What it is | Choose it when | Who maintains it |
|---|---|---|---|---|
| 1 | `native-connector` | A connector shipped by the AI interface's vendor | It exists and covers the read needed | The vendor |
| 2 | `mcp` | An official or approved MCP server for the system | There is no native connector, and the system's vendor or a trusted party publishes one | Its publisher; the administrator approves the version |
| 3 | `api` | The system's documented API, called by a governed skill or bridge | No MCP exists, the API is stable and licensed for this use | The administrator |
| 4 | `adapter` | A small adapter written for this system: an export, a report, a read-only database view | The system has no usable API | Whoever wrote it, under an explicit maintenance agreement |
| 5 | `ui-automation` | Driving the system's screens | Nothing above is possible **and** the system's terms and its owner authorize it in writing | Whoever wrote it; fragile by nature |
| 6 | `service` | An independent agent or service | There is a technical reason: volume, latency, isolation, a workflow no interface can host | The team that operates it |

`manual` is the zeroth option and often the right one for a pilot: the manager
or an assistant exports a report and drops it in `99-inbox/`. It proves the
value of a source before anyone builds access to it.

Moving down the list raises cost and fragility. Record why each step above was
ruled out in the source's `notes`.

## The read-only access contract

A source may be used only when all of this is true and recorded in
`proactive/proactive.config.json`:

| Condition | Field |
|---|---|
| It is declared | an entry in `sources` |
| Someone in the organization answers for it | `owner` |
| Its data class is known | `classification` |
| It works and is still wanted | `status: connected`, `verified` |
| Its scope is stated | `notes`: which objects, which fields, what is excluded |
| It is read-only | `access: read` |

The skills treat this list as an allowlist (pack contract, rule 2): a
connector the interface offers and the configuration does not declare is not
used.

Before the first read, also register the system in
`04-architecture/integrations.md` with the data that leaves the organization
and the contract owner. The configuration says what the assistant may touch;
that register says what the organization depends on.

## A source entry

```json
{
  "id": "crm",
  "kind": "crm",
  "system": "the product's name",
  "interface": "mcp",
  "access": "read",
  "status": "connected",
  "classification": "confidential",
  "owner": "Commercial manager",
  "approval": "DEC-004",
  "verified": "2026-11-10",
  "notes": "Opportunities and accounts only. No contact export."
}
```

| Field | Values |
|---|---|
| `kind` | `calendar`, `mail`, `chat`, `documents`, `meetings`, `tasks`, `crm`, `erp`, `helpdesk`, `monitoring`, `bi`, `hris`, `internal`, `web` |
| `interface` | The hierarchy above |
| `access` | `read` (default) or `write-approved` |
| `status` | See below |
| `classification` | `public`, `internal`, `confidential`, `restricted`: see [`governance.md`](governance.md) |
| `owner` | The person in the organization who answers for this access |
| `approval` | The accepted decision that authorized it, when one is required |
| `verified` | The date someone last confirmed the access works and is still wanted |

**Never a credential.** A source's secret lives in the interface's connector
store, in a vault, or in an environment file outside the repository. Where a
pointer helps, name the key ending in `_ref` and store the location.

## Source status

| Status | Meaning | Skills may read it |
|---|---|---|
| `planned` | Identified, not authorized | no |
| `authorized` | The owner approved; not yet working | no |
| `connected` | Working and verified on `verified` | yes |
| `suspended` | Temporarily off: an incident, a doubt, a renewal | no |
| `revoked` | Access removed. The entry stays as the record | no |

Review `verified` at least quarterly, with `quarterly_context_review`. An
access nobody re-confirmed is an access nobody owns.

## Failure behavior

Three things that look alike and are not:

- **Liveness is not readiness.** A connector that answers may hold an expired
  session. Confirm it can read.
- **Reachability is not permission.** That a page can be opened says nothing
  about whether its content may pass through a model or be stored.
- **An empty answer is not "nothing happened".** Say what was asked and that
  nothing came back.

Every skill output ends with a source table: status and freshness per source
(pack contract, rule 5). A failed source degrades the output. It is never
filled in from memory.

## Approval for external actions

| `external_actions.mode` | The assistant may | Needs |
|---|---|---|
| `none` | Read and report | nothing |
| `draft-only` (default) | Also write drafts: a reply, an invitation, a ticket text. A person sends them | nothing |
| `approved-per-action` | Execute one specific action after a person approves it in the session | Proactivity level 4, an accepted decision cited in `approval`, and the source's own `access: write-approved` with its decision |

Approval for one action is never approval for the next. Where the interface
offers its own per-tool permission ("always ask"), set it too: two gates, not
one. No automation writes to a corporate system without documented human
approval (`AGENTS.md`).

## Checklist for adding a source

- [ ] The need is real: a skill output was missing this, more than once.
- [ ] The highest feasible step of the hierarchy was chosen, and the reason
      recorded.
- [ ] The source's owner authorized it, in writing.
- [ ] The AI policy allows this data class to pass through the provider in use.
- [ ] Scope is the minimum: objects, fields, period.
- [ ] Registered in `04-architecture/integrations.md` and in `sources`.
- [ ] Read tested for readiness, not only liveness.
- [ ] `verified` set; revocation procedure known (see
      [`governance.md`](governance.md)).
- [ ] `make validate` passes.
