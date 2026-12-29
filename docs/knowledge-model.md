# Company Brain and Project Brain

For maintainers, project leads and agents. Use this guide to choose a boundary,
model one decision and trace an answer to its evidence. The same repository
works directly with a human, Claude Code or Codex. No running service is required.

## Choose the smallest useful boundary

| Situation | Where to start | When to split |
|---|---|---|
| One codebase, one team | Keep project notes and architecture decisions beside the code | Move to a dedicated brain when evidence or ownership outlives the codebase |
| One project spanning repositories | Project Brain with the `development` profile and one work unit | Split only for distinct access or ownership |
| One client engagement | Project Brain with `client-engagement` and a client unit | Give each confidential engagement its own access boundary |
| A portfolio | Company Brain with `consulting-company` and multiple units | Separate work when readers should see different material |
| Shared policy for several teams | `org-layer` for shared vocabulary, policy and decisions | Reference the reviewed version from team brains |

Project Brain describes scope. There is no `project-brain` profile or work-unit
type. An organization can use one repository for a portfolio or maintain a
shared policy repository and several project repositories.

```mermaid
flowchart TB
    O["Organization policy and glossary"]
    A["Project Brain A"] -->|cites| O
    B["Project Brain B"] -->|cites| O
    A -->|references| R["API repository"]
    A -->|references| S["Web repository"]
    B -->|references| T["Service repository"]
```

The arrows represent references. They grant no access and cause no automatic
sync. Keep a source link, revision and verification date. If a reader cannot
open an upstream document, report the limitation. A folder, profile or
disabled module is never an access boundary for a user with a full Git clone.

## Start with Git

In a fresh instance for a project spanning two code repositories, run:

```sh
make init ORG="Example Engineering" PROFILE=development
```

1. Review `brain.config.json`, complete the AI policy and register the code
   repositories in `04-architecture/repos.yaml`. Keep code in its own repository.
2. Copy the appropriate folder under `03-work/_templates/` to a stable slug,
   for example `03-work/order-sync/`. Fill in its page and required files.
   Use the existing bootstrap skill for an established engagement.
3. Register evidence, review claims and link decisions and actions back to the
   unit. Run `make index` and `make validate` before reviewing the diff.
4. In a fresh session ask the agent to read [START_HERE](../START_HERE.md)
   and [AGENTS](../AGENTS.md), then explain the latest approved decision for
   this project, cite its source and identify anything still unverified.

For a portfolio, repeat the unit step in the same instance. For `org-layer`,
skip the unit step. The current project MCP and panel require an active
`03-work` module and an existing unit. They cannot serve a policy-only brain.

## Ontology in the files

The ontology is a set of conventions for Markdown, frontmatter, registers
and links. The graph below interprets those conventions. It is a reading aid,
not an executable schema or a guarantee that every edge exists.

```mermaid
flowchart TD
    S["Source"] -->|supports| D["Decision"]
    S -->|supports| R["Requirement or rule"]
    D -->|concerns| W["Work unit"]
    R -->|applies to| W
    A["Action"] -->|belongs to| W
    A -->|assigned to| P["Owner"]
    W -->|uses| Y["System"]
    Y -->|implemented in| C["Code repository"]
    N["Later decision"] -->|supersedes| D
```

| Entity | Identity and location | Meaning of the link |
|---|---|---|
| Work unit | Stable slug under `03-work/` | Scope, owner, lifecycle stage and documentation tier |
| Evidence | `SRC-…` in a source register under `09-references/` | What supports a claim, when it was checked and which conflicts remain |
| Decision | `DEC-…` in `06-decisions/decision-log.md` | Choice, rationale, status, source and any replacement |
| Requirement | `REQ-FUN-…`, `REQ-NFR-…` in `05-requirements/` | Expected behavior or quality constraint |
| Business rule | `BR-…` in the requirements register | Constraint, scope and enforcement reference |
| Open question | `Q-…` under `05-requirements/` | Missing answer that may block a conclusion |
| Action | `ACT-…` under `07-delivery/` | Work unit, accountable owner, due date, state and source |
| Risk | Delivery status or unit document | Exposure, impact and mitigation when recorded |
| System | Inventory and repository registry in `04-architecture/` | Dependencies and implementation locations |
| Capability | Optional `12-capabilities/` register | Evidence for researched, piloted or proven maturity |
| Operational signal | Optional database key of unit, source and event reference | An observation awaiting validation |

Within one unit, `type` determines rigor, `stage` tracks progress and `tier`
determines the document set. A client opportunity may require citations
even at tier 0. Tier 1 adds state, questions and a change log. Tier 2 uses the
full template. Keep the slug stable through stage changes. See the
work-unit contract in `03-work/README.md` for the exact document sets.

An ID belongs to one brain. A cross-brain reader should qualify it with the
source repository and link to the document, section and revision. An action
owner is a field, not necessarily a separate person record. A plain hyperlink
establishes a reference. A stronger assertion such as “supersedes” needs
explicit evidence. Do not infer a dependency just because two notes link.

## Trace a change

```mermaid
flowchart TD
    E["Meeting or email"] --> M["Register evidence"]
    M --> V{"Reviewed and supported?"}
    V -->|No| Q["Open question or pending claim"]
    V -->|Yes| D["Update the appropriate register"]
    D --> I["Rebuild indexes and validate"]
    I --> G["Review and publish through Git"]
    G --> L["Read directly or pin a reviewed commit"]
```

Example with fictional IDs. A meeting proposes removing retries. A reviewed
decision still requires three attempts. An agent answering “Can we remove
retries?” should cite the effective decision, identify the meeting as a
proposal and link the unresolved question. A later approved change gets a
new decision that supersedes the old one. Preserve the old reasoning.

| Record | Example | What a reader may conclude |
|---|---|---|
| Source | SRC-041, meeting minutes | Someone proposed a change |
| Decision | DEC-017, accepted | The existing choice still governs |
| Question | Q-009, open | Whether the new proposal is acceptable remains unresolved |
| Action | ACT-032, assigned | A named owner will test the proposal |

Keep claim status separate from decision status, task completion and project
stage. `CONFIRMED`, `INFERRED`, `PENDING VALIDATION`, `SUPERSEDED` and
`BLOCKED` describe claims. A commit can contain claims in several states.
Use the precedence rules in [AGENTS](../AGENTS.md) and the
validation matrix in `07-delivery/validation-matrix.md` where active.
An official ticket or ERP remains authoritative for its own live records.

The generated indexes cover work units, decisions and requirements. Validation
checks structure and references. It cannot decide whether a claim is true.
Search engines, graph views, personal planning and agent memory are optional
consumers. They should point back to evidence and preserve its access scope.

[Choose which services to start](../runtime/README.md)
