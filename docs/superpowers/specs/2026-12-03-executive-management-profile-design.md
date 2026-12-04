# Executive Management profile: audit, design and plan

| Field | Value |
|---|---|
| Date | 2026-12-03 |
| Status | Implemented for v2.4.0. Sections 4.5, 4.6 and 8 were revised the same day: see "Revisions" at the end |
| Release | 2.4.0 (MINOR: new module, profile, skill pack; nothing existing changes shape) |

## 1. Goal

Extend the template so it can also be the base of an **executive AI assistant**
for managers and business owners in non-technical roles, delivered as a
consulting method and not as a SaaS. The base must stay modular, portable and
configurable per organization, and every existing profile must keep working
unchanged.

## 2. Audit of the template as of v2.3

| Area | What exists | Gap for an executive user |
|---|---|---|
| Profiles | Nine profiles in `scripts/init_brain.py`, expressed as diffs over a baseline | None is aimed at a manager outside engineering or consulting |
| Modules | Core set plus `12-capabilities`, `14-people`, `maps`. `AGENTS.md` already reserves `10-management/` as a domain module name; v2.3 deferred it "by decision" | No home for priorities, objectives, indicators or a process catalog |
| Commitments and risks | `07-delivery/action-items.md` (`ACT-XXX`) and the risk table in `current-status.md` | Usable as is. No reason to build a second register |
| Decisions | Immutable `DEC-XXX` log, `record_decision` skill | No skill prepares a decision before it is taken |
| Meetings | Transcripts, minutes, bitácoras with *Next call* and *Pending*, `process_meeting` | No skill prepares a meeting from that material |
| Skills | Seven lifecycle skills, six external working skills, four native projections | No daily or weekly management skills. Every internal skill is projected into every instance, so a pack of ten management skills would add noise to engineering brains |
| Bootstrap | `make init`, `bootstrap_company_brain` | No per-organization assistant configuration (role, hours, sources, cadence) |
| Sync | `make sync-skills` with a lockfile and manifest-based clearing | No notion of an optional skill pack; no export path toward an interface that has no access to the repository |
| Validation | `make validate`: structure per config, links, IDs, Canvas, work units, indexes, debt | No check of an access contract (read-only, approvals). No test suite at all |
| Integrations | `04-architecture/integrations.md`, `query_system_of_record` (read-only bridge, never promotes) | No integration hierarchy, no per-source status, no adoption levels |
| Governance | Status vocabulary, source priority, privacy boundaries, automation zones, "no write to a corporate system without documented human approval" | No statement on client isolation, transient versus durable outputs, revocation or offboarding. **No `LICENSE` file** |
| Navigation | `Home.md`, `START_HERE.md`, role hubs, six Canvas views | No command center for a manager |
| Documentation | README, adoption, maintenance, upgrading, skills, privacy, telemetry | No consulting methodology, no measurement framework |

Two constraints from the existing design shaped everything below:

1. `docs/upgrading.md` states that the template does not add knobs to
   `brain.config.json`, because that file belongs to the instance and every
   shipped key becomes a merge conflict in every fork. New knobs are code
   defaults an instance may add.
2. "Prefer updating the authoritative document over creating a duplicate note."
   A configuration file that repeats what a canonical document already holds
   will drift.

## 3. Lessons taken from a management brain in real use

Read for structure only. No content, names, configuration or code was copied;
every pattern below is reimplemented independently.

| Lesson | How this design applies it |
|---|---|
| Generated briefs committed to git made the tree dirty and inflated the debt counters | Daily outputs are transient and gitignored; durable reports are a separate folder |
| No retention rule existed, so daily files accumulated forever | `briefs/README.md` states a retention window; cleaning is an explicit, manual step |
| An allowlist of sources worked; a denylist did not | The pack reads only sources declared `connected` in the configuration |
| Connectors were launched with scopes wider than the assistant needed | The access contract is per source, read-only by default, and `make validate` rejects a write without a cited decision |
| Scheduling was gated behind three useful manual runs | Same gate, written into the cadence contract and the pilot checklist |
| A stale action register poisoned the daily output | `follow_up_tracker` owns a batch clean-up flow; `daily_brief` summarizes a stale backlog as one line |
| A blanket ban on one-on-one content blocked useful operational commitments and had to be revised | Operational commitments are in scope; the restricted categories stay out; restricted meeting types are configured per organization |
| A source that silently stopped was only noticed through a per-source freshness table | Every output ends with a source table: status and freshness per source |
| Feedback written in the artifact itself was the only feedback that kept being given | Outputs carry a feedback line; `10-management/adoption-log.md` records the signal, never the content |
| A deterministic engine selecting and ranking, with the model only phrasing, removed invented IDs and dates | Not built in this release (see section 8). The skills carry the rule "never output an ID or a date that is not in a file you read" |
| An agent ran git against a standing instruction | The pack contract forbids state-changing git; the technical administrator commits |

## 4. Design

### 4.1 Six separate layers

| Layer | What it is | Who touches it |
|---|---|---|
| Interface | The AI application the manager already uses | The manager |
| Knowledge repository | This brain: Markdown, statuses, sources | The assistant writes, the administrator reviews and commits |
| Skills | `.github/skill-packs/executive/` plus the lifecycle skills | The consultant |
| Connectors | Declared in the access contract; provided by the interface or by an approved bridge | The administrator, with the client's authorization |
| Automations | Scheduled runs and supervised actions | The administrator, after a recorded decision |
| Technical administration | Git, validation, upgrades, exports | The consultant or the client's administrator |

The manager never needs git, Markdown, MCP, an API or a terminal. The cost of
that promise is that someone else holds the administration layer; the
methodology says who.

### 4.2 Domain mapping: reuse first

| Executive domain | Home | New? |
|---|---|---|
| Company context | `00-context/` | no |
| Organizational structure | `00-context/stakeholders.md`, `02-organization/ownership.md`, `14-people/` if activated | no |
| Objectives | `10-management/objectives.md` (`OBJ-XXX`) | yes |
| Projects, clients, opportunities | `03-work/` (types `client`, `opportunity`, `internal-product`, `initiative`) | no |
| Processes | `10-management/processes.md`, pointing at runbooks | yes |
| Vendors | `08-vendors/` | no |
| Enterprise systems | `04-architecture/systems-map.md`, `integrations.md` | no |
| Meetings | `01-meetings/` | no |
| Decisions | `06-decisions/` | no |
| Risks | `07-delivery/current-status.md` | no |
| Commitments | `07-delivery/action-items.md` (`ACT-XXX`) | no |
| Indicators | `10-management/indicators.md` (`KPI-XXX`): definition, system of record, verification date. Never a copy of the BI | yes |
| Executive priorities | `10-management/priorities.md` | yes |

The brain does not replace the CRM, the ERP, the HRIS or any official system.
An indicator row holds a definition, where the official value lives, and the
last verified reading with its date.

### 4.3 Profile `executive-management`

Baseline plus `10-management` on and `05-requirements` off. `14-people` stays
off by default: a manager's brain is exactly where personnel data tends to
accumulate, so naming people as entities is an explicit choice, not a default.

`make init PROFILE=executive-management` also creates
`10-management/executive.config.json` from the shipped example and adds
`"skill_packs": ["executive"]` to the instance's own `brain.config.json`. No
other profile receives either, and the shipped `brain.config.json` gains only
the module flag (`"10-management": false`) and two ID namespaces.

### 4.4 Skill pack

Skill packs are a new, optional layer: `.github/skill-packs/<pack>/`, projected
only when the instance lists the pack in `skill_packs`. Engineering brains see
no change.

| Skill | Status in this release | Reuses |
|---|---|---|
| `daily_brief` | MVP | action items, status, priorities, bitácoras |
| `prepare_meeting` | MVP | bitácora *Next call* and *Pending*, work units, decisions |
| `follow_up_tracker` | MVP | `07-delivery/action-items.md`; no second register |
| `company_knowledge` | MVP | `query_system_of_record` for live data |
| `decision_brief` | MVP | hands off to `record_decision`; never records |
| `weekly_management_review` | Draft, manual only | registers, adoption log |
| `end_of_day_review` | Draft, manual only | `follow_up_tracker` confirmation flow |
| `strategic_radar` | Draft | `research_current_info` (external skill) |
| `triage_inbox` | Draft, needs a mail source | none. Not to be confused with `99-inbox/` |
| `digest_channels` | Draft, needs a chat source | none. Works with any `chat` source |
| `process_meeting`, `record_decision`, `update_domain_context` | Unchanged lifecycle skills | themselves |

Three of the thirteen requested skills already existed and are reused as they
are. Rules common to the ten new ones live once, in the pack contract
(`.github/skill-packs/executive/README.md`), and each skill cites them.

### 4.5 Configuration

`10-management/executive.config.json` holds only what has no canonical home:

| Setting | Lives in |
|---|---|
| Organization name, canonical language | `brain.config.json` |
| Role, areas, language, timezone, working hours | `executive.config.json` → `principal` |
| Authorized sources and their access contract | `executive.config.json` → `sources` |
| Relevance rules, limits, horizons | `executive.config.json` → `relevance` |
| Report cadence | `executive.config.json` → `cadence` |
| Delivery channels | `executive.config.json` → `delivery` |
| External actions, restrictions | `executive.config.json` → `external_actions`, `restrictions` |
| Enterprise systems | `04-architecture/systems-map.md`, `integrations.md` |
| Priorities, objectives, indicators | `10-management/*.md` |
| Privacy policy | `docs/privacy-boundaries.md` (referenced from `policies`) |
| Authorized AI providers | `02-organization/ai-policy.md` (referenced from `policies`) |

It never holds a credential. `make validate` rejects secret-shaped keys and
values, a write access or a UI automation without a cited `DEC`, an automated
cadence below level 4, and a policy or knowledge reference that does not
resolve.

### 4.6 Adoption levels, integration hierarchy, governance

Documented in `docs/executive/`: `adoption-levels.md`,
`integration-strategy.md`, `security-governance.md`, `interfaces.md`,
`measurement.md`. Level N never requires level N+1 to be useful.

### 4.7 Command center

`10-management/command-center.md` is a view: ten sections, each a link into a
canonical file. `maps/executive-command-center.canvas` is the Obsidian
equivalent. Neither holds a fact.

## 5. Implementation roadmap

| Phase | Scope | State |
|---|---|---|
| 1. Template profile | Profile, `10-management/`, configuration, bootstrap, validation, tests | Done |
| 2. Executive skills MVP | Five MVP skills and the pack contract | Done |
| 3. Connected sources | Access contract, integration hierarchy, source status, failure behavior | Contract and validation done. **Connecting any real source is blocked on client authorization** |
| 4. Proactive management | Weekly review, radar, end of day, triage, digest; feedback and adoption log | Skills written as drafts, manual only. **Scheduling, deliveries outside the session and a deterministic engine are blocked** |
| 5. Consulting kit | Methodology, discovery, onboarding, templates, synthetic demo, metrics, checklists | Done |

## 6. Compatibility

- Existing profiles resolve to the same module set as before, with
  `10-management` off. Covered by a test.
- An instance that takes this release keeps its own `brain.config.json`: with no
  `10-management` key the module is inactive, and with no `skill_packs` key no
  pack is projected.
- `make validate` gains checks only for instances that activate the module.
- IDs defined under `examples/` no longer count toward the duplicate-ID check:
  an example is a synthetic instance with its own ID space.

## 7. Tests

`make test` runs `tests/` with the standard library only: profile matrix,
configuration contract (accept and reject cases), skill-pack contract (every
skill carries the eleven mandatory sections), pack projection, and an
end-to-end instantiation of a temporary copy that must pass `make validate`.

## 8. Approval points

Nothing below was decided or executed. Each needs a human decision.

| ID | Decision needed | Why it is not mine to take |
|---|---|---|
| AP-1 | **License.** The repository has no `LICENSE`. Choose one before any commercial distribution, and review the terms of the externally synced skills | Commercial and legal |
| AP-2 | **Where the consulting kit ships.** `docs/executive/consulting/` currently travels with every fork, so a client instance receives the methodology. Nothing outside that folder links into it, so it can be deleted per client or moved to the consultancy's own brain | Commercial |
| AP-3 | **Connecting a source** at any client: who authorizes it, with which scope | Permission change, per client |
| AP-4 | **External actions** (send, create, post, update). Off (`draft-only`) by default | Permission change |
| AP-5 | **Scheduling** any skill, and any delivery outside the interactive session | Automation; gated on three useful manual runs and a `DEC` |
| AP-6 | **A deterministic engine** for scheduled runs. One exists in a private instance; it was not copied. Reusing it needs explicit authorization, otherwise it is built independently in phase 4 | Reuse of a component from another repository |
| AP-7 | **Commercial packaging**: retainer shape, pricing, what a monthly fee includes | Commercial. The methodology leaves these as placeholders |
| AP-8 | **Interface per client** and its verification on the client's plan. `docs/executive/interfaces.md` records what was verified and when | Depends on the client's contracts |
| AP-9 | **Release**: commit, tag `v2.4.0`, push | The owner commits |
| AP-10 | **Naming.** `digest_channels` carries a vendor name in a vendor-neutral pack. Kept as requested; `digest_channels` would be the neutral name | Owner's preference |

## 9. Revisions after the first implementation

The same day, a hardening pass and a new requirement (a proactive layer
transversal to every profile) changed four things in this design. The sections
above are left as written; this is what replaced them.

| Was | Became | Why |
|---|---|---|
| Sources, cadence, delivery channels and external actions in `executive.config.json` (4.5) | They live in `proactive/proactive.config.json`, the same contract for every profile. The executive file keeps only the principal, relevance rules and restrictions | A proactive capability that only the executive profile could configure was not transversal, and two files would have answered the same question |
| "Automated cadence requires adoption level 4" | A catalog of automations with its own contract and a proactivity scale, 0 to 5, independent of the adoption level | Initiative and reach are different axes |
| `docs/executive/consulting/` shipped with every fork (AP-2) | Generic implementation guidance stays in `docs/executive/implementation/`. Service methodology, discovery material and opportunity management left the template | A client should not receive a partner's commercial method inside its instance |
| `digest_slack_channels` (AP-10) | `digest_channels`, vendor-neutral | A pack that names kinds of sources should not name a product |
| The export wrote an assistant profile next to the skills | Exports are generic and reproducible; the profile is opt-in and separate | An export is distributed; a client's settings are not |

Two execution modes, native and managed, were added to section 4.1's layers:
see `docs/executive/execution-modes.md`. The deterministic engine of AP-6 has
its own design note: `2026-12-03-proactive-runtime-design.md`.
