# Configuration per organization

One instance per organization, configured through files, never through a fork
that diverges in function. Three files hold settings, and each setting lives in
exactly one of them.

| File | Holds | Applies to |
|---|---|---|
| `brain.config.json` | Organization name, languages, active modules, skill packs | Every brain |
| `proactive/proactive.config.json` | What the brain may touch and when: sources, runtimes, channels, notification policy, external actions, enabled automations | Every profile that turns `proactive` on |
| `10-management/executive.config.json` | Who the assistant works for: the principal, relevance rules, restrictions | The executive profile |

A setting copied into two files drifts, and no rule says which copy wins. So a
configuration file **references** policies and registers and does not restate
them, and `make validate` rejects an executive configuration that still carries
a source, a schedule or a channel.

## Where each setting lives

| Setting | Lives in |
|---|---|
| Organization name | `brain.config.json` → `org` |
| Canonical and working languages | `brain.config.json` → `language`, `languages` |
| Principal's role, areas, language, working days and hours | `executive.config.json` → `principal` |
| Adoption level, execution mode | `executive.config.json` → `adoption_level`, `execution_mode` |
| Relevance rules, limits, horizons | `executive.config.json` → `relevance` |
| Organization-specific restrictions | `executive.config.json` → `restrictions` |
| Timezone | `proactive.config.json` → `timezone` |
| Authorized sources | `proactive.config.json` → `sources` |
| Report cadence | `proactive.config.json` → `automations`, over the catalog's defaults |
| Delivery channels and recipients | `proactive.config.json` → `channels` |
| Quiet hours, frequency limits | `proactive.config.json` → `notifications` |
| External actions | `proactive.config.json` → `external_actions` |
| Privacy policy, authorized AI providers | `docs/privacy-boundaries.md`, `02-organization/ai-policy.md`, referenced from `proactive.config.json` → `policies` |
| Enterprise systems | `04-architecture/systems-map.md`, `integrations.md` |
| Priorities, objectives, indicators, processes | `10-management/*.md` |

## `10-management/executive.config.json`

Created by `make init PROFILE=executive-management` from
`executive.config.example.json`. The example belongs to the template; the
configuration belongs to the instance and is never overwritten by an upgrade.

| Key | Meaning |
|---|---|
| `schema` | Contract version. Currently `1` |
| `adoption_level` | 1 to 5: see [`adoption-levels.md`](adoption-levels.md) |
| `execution_mode` | `native` or `managed`: see [`execution-modes.md`](execution-modes.md) |
| `principal.role` | A short role label: `general-manager`, `commercial-manager`, `operations-manager`, `administration-manager`, `technology-director`, `business-unit-lead`, or the organization's own |
| `principal.areas` | The areas the principal answers for |
| `principal.language`, `workdays`, `working_hours` | When and how the assistant addresses the principal |
| `relevance.always_surface` | Senders, clients or topics that always reach the principal |
| `relevance.never_surface` | What is counted and never opened |
| `relevance.restricted_patterns` | Meeting or message types shown as a neutral label, with no content |
| `relevance.limits`, `horizons` | How many items an output shows; what "due soon" and "stale" mean |
| `restrictions[]` | Organization-specific rules, in plain sentences |
| `knowledge` | Paths to the registers the skills read |

## `proactive/proactive.config.json`

Created by the same `make init`, or by `make proactive-init` for any other
profile. Field by field:

| Key | Documented in |
|---|---|
| `proactivity_level` | [`../proactive/README.md`](../proactive/README.md#proactivity-levels) |
| `sources[]` | [`../proactive/sources.md`](../proactive/sources.md) |
| `runtimes[]` | [`../proactive/runtimes.md`](../proactive/runtimes.md) |
| `channels[]`, `notifications` | [`../proactive/notifications.md`](../proactive/notifications.md) |
| `automations` | [`../proactive/automations.md`](../proactive/automations.md) |
| `external_actions`, `policies` | [`../proactive/governance.md`](../proactive/governance.md) |

## What `make validate` enforces

Errors, which fail the gate:

- A secret-shaped key or value in either file.
- A write access, a UI automation, a runtime that can run unattended, a channel
  that sends outside the session, an escalation, an enabled automation or
  approved external actions, without citing a decision that exists in
  `06-decisions/decision-log.md` **and is accepted**.
- An enabled automation whose trigger the declared proactivity level does not
  cover, whose required source is not connected, whose runtime is `manual` or
  undeclared, or whose manual trial runs were not done.
- An `authorized` or `connected` source without a named owner and a
  verification date.
- In native mode: a connected source that needs a component of your own.
- A policy or knowledge path that does not exist.
- A setting in the executive file that belongs in the proactive one.
- An unknown value in any vocabulary.

Debt, which is reported:

- A setting still `_PENDING_`.
- An enterprise system connected while the adoption level is below 3.
- A source connected while the proactivity level is 0.
- An HR system connected (aggregates only).

Check either file on its own:

```bash
python3 scripts/proactive.py check
python3 scripts/executive_config.py
```

## Credentials

**Never in these files, never in the repository.** A source's credential lives
in the interface's own connector store, in the organization's vault, or in an
environment file outside the repository. Where a pointer is useful, name the
key ending in `_ref` and store the location, not the value.

## Native mode without a repository

When the interface cannot read the repository, the configuration reaches it as
an **assistant profile**: a short text rendered from both files and pasted into
the interface's project instructions.

```bash
make export-executive SET=pilot WITH_PROFILE=1
```

The profile is written to its own `client-profile/` folder, apart from the
skills, because it is the one exported artifact that holds an organization's
settings. See [`interfaces.md`](interfaces.md).
