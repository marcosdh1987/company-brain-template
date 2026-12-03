# Decision log

> Decisions are **immutable**: to change one, add a new DEC that supersedes
> it. `ACCEPTED` only when evidence records agreement; contractual decisions
> stay `PENDING` until execution is confirmed. Single-repo technical
> decisions belong in that repo's `docs/adr/`, not here.

## DEC-001 — Adopt the company brain

| Field | Value |
|---|---|
| **Date** | _set at bootstrap_ |
| **Status** | ACCEPTED |
| **Context** | The engagement needs a persistent, agent-readable source of truth for context, decisions, and evidence. |
| **Decision** | Use this repository, under the rules in `AGENTS.md`, as the canonical knowledge base for the engagement. |
| **Impact** | All promoted knowledge carries status and source; raw material is evidence only. |
| **Source** | Engagement kickoff |
| **Pending** | — |

## DEC-002 — Rigor follows a work unit's type; tier sets its document set

| Field | Value |
|---|---|
| **Date** | 2026-09-15 |
| **Status** | ACCEPTED |
| **Context** | Tier was carrying two independent questions at once: how many documents a unit holds, and how much traceability each claim owes. In practice they diverge, and both failure modes were observed in a live instance. A one-page client opportunity owes citations on day one, but rigor-by-tier gave it only one way to earn the right to cite — promote to T1/T2 and create mostly-empty files, taxing ceremony to buy traceability. A large internal initiative at T2 owes nothing beyond `owner` and `updated`, yet sat permanently in status-marker debt for claims nobody would audit; a debt counter full of noise is a counter that gets ignored, which costs the whole status vocabulary its force. |
| **Decision** | `tier` sets how many documents a work unit carries. `type` sets the rigor each claim inside it owes, per the matrix in `AGENTS.md` → "Graduated rigor", and only inside `03-work/`. Two floors no type lowers: any claim that feeds `06-decisions/`, `05-requirements/` or a commercial document, or that leaves the organization, carries full rigor regardless of `type` or `tier`; and a unit owner may raise the bar in the unit page's header table, never lower it. |
| **Impact** | A T2 `initiative` no longer owes status markers on every claim — accepted deliberately. The template's original intent survives through the floors: v2.2 defined T2 as client engagements, commercial proposals, and work feeding `06-decisions/`, which are now exactly the floor cases. `notes/` gains light rigor in exchange for never being citable as canonical: a finding must be promoted into a canonical document, with its source, before anything depends on it. No frontmatter or tooling change was required — `type` and `tier` were already mandatory fields. |
| **Source** | Backported from a live instance of this template after ~34 commits of operation; see `docs/superpowers/specs/2026-09-15-instance-backport-design.md` |
| **Pending** | Whether `make validate` should score status-marker debt per `type`, as the source instance does. Not decided here: the check currently reports it for `client` and `opportunity` only. |

## DEC-003 — What a brain may touch and when is one transversal contract; every automation ships disabled

| Field | Value |
|---|---|
| **Date** | 2026-12-03 |
| **Status** | ACCEPTED |
| **Context** | The template was extended so a brain can serve a manager through an AI assistant and, beyond that, take the initiative to inform and to propose. The first design kept sources, schedules, delivery channels and external actions inside the executive profile's own configuration. That made the capability unusable by any other profile, and it left two files able to answer the same question. It also had no way to say when a skill runs unattended, with which permissions, or on which runtime. |
| **Decision** | The access and automation contract is transversal and lives in `proactive/`: sources, runtimes, channels, a notification policy, external actions, and a catalog of automations. A skill says how to do a task; an automation says when it runs and under which conditions. Every automation ships disabled, and enabling one requires an accepted decision, a declared runtime with an owner, three useful manual runs, a proactivity level that covers its trigger, and its required sources connected. Proactivity (how much initiative, 0 to 5) is a separate scale from the executive profile's adoption level (how much the assistant knows and reaches, 1 to 5). Management skills ship as an optional skill pack, projected only for instances that list it. |
| **Impact** | Any profile can turn the proactive layer on, and turning it on enables nothing. The executive profile now carries two configuration files instead of one, and there are two scales to explain instead of one; both costs were accepted to keep initiative and reach independent. An approval must cite a decision whose status is ACCEPTED, so a pending decision no longer authorizes anything. Nothing runs unattended in v2.4: the release ships contracts, validation, a manual run and a dry run. |
| **Source** | `docs/superpowers/specs/2026-12-03-executive-management-profile-design.md` (section 9, revisions) and `docs/proactive/README.md`; reviewed and approved for commit by the template's owner on 2026-12-03 |
| **Pending** | The deterministic runtime that will execute this contract, designed in `docs/superpowers/specs/2026-12-03-proactive-runtime-design.md` and planned for v2.5. Compatibility with each AI interface was read in vendor documentation and is not yet tested on a tenant. |

## DEC-004 — The template carries mechanism, never an instance's content or a service's method

| Field | Value |
|---|---|
| **Date** | 2026-12-03 |
| **Status** | ACCEPTED |
| **Context** | The template is published and forked once per organization, so whatever it contains reaches every instance. A pre-release audit found illustrative names taken from one instance in a document and a canvas, a tracked leftover in an ignored folder, an export that wrote an organization's settings next to generic skills, a skill named after a vendor, and service methodology that would have travelled to every client fork. A personal document had also been left, untracked, at the repository root. |
| **Decision** | The template contains generic structure, profiles, skills, governance, validators, contracts, example configurations and fully synthetic examples. It does not contain knowledge of a real organization, a real configuration, client information, or a service provider's commercial method. Instance-owned files are created from shipped examples and never overwritten. Exports are generic and reproducible, and an organization's settings are exported only on request, into a separate folder. Skills name a kind of source, never a product. Before publishing, `make release-check` must pass, including against a private, untracked list of terms. What flows back from an instance into the template is a pattern with every identifying detail removed. |
| **Impact** | `make validate` now fails when a document, an archive or a log that git would publish sits at the repository root: this is the one check an existing instance meets without opting in. Implementation guidance for whoever implements a brain stays in the template; service methodology, discovery material and opportunity management left it. History is never rewritten automatically, so what was published before this decision stays in history until its owner decides otherwise. |
| **Source** | `docs/releasing.md`; the pre-release audit of 2026-12-03, kept outside this repository because it names its findings; approved by the template's owner on 2026-12-03 |
| **Pending** | No `LICENSE` file ships, and three externally synced skills travel without a third-party notice. One file under `_to_delete/` is still tracked. Whether `docs/superpowers/` is distributed with every fork. |

---

---

## Entry template (copy below the last entry)

## DEC-00N — <title>

| Field | Value |
|---|---|
| **Date** | YYYY-MM-DD |
| **Status** | PENDING / ACCEPTED / SUPERSEDED by DEC-XXX |
| **Context** | _why this came up_ |
| **Decision** | _what was decided, one affirmative sentence_ |
| **Impact** | _what changes because of it, including at least one cost_ |
| **Source** | _meeting/minute/contract/register link — mandatory_ |
| **Pending** | _what still needs confirmation, if anything_ |
