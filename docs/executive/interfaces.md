# Interfaces: what supports what, and how skills get there

| Field | Value |
|---|---|
| Last verified | 2026-12-03, against each vendor's public documentation |
| Status | PENDING VALIDATION: read from documentation, **not tested on a client tenant** |
| Owner | _PENDING_ |

> **No interface is assumed to support this brain's skills or repository
> automatically.** Every statement below was read in vendor documentation on
> the date above, and this market changes monthly. Before proposing an
> interface to a client, re-verify the rows that matter on the client's own
> plan, and record the result in the client's brain. The checklist is at the
> end.

## What an interface must do, per adoption level

| Need | Adoption level 1 | Adoption level 2 | Adoption level 3 and up |
|---|---|---|---|
| Run a skill written as `SKILL.md` | required | required | required |
| Read mail, calendar, documents through its own connectors | required | required | required |
| Read **and write** a local folder of Markdown, without a terminal | no | required | required |
| Add an approved MCP server | no | no | usually |
| Run a task on a schedule | no | no | from proactivity level 2 |
| Per-action approval for anything that writes | recommended | recommended | required |

## Compatibility as documented on 2026-12-03 (not tested)

| Interface | Custom `SKILL.md` skills | Local folder, no terminal | Custom MCP | Scheduling |
|---|---|---|---|---|
| Claude apps (chat) | Yes: ZIP upload, or organization-wide provisioning by an owner | Not natively in chat | Remote, by URL; local through a desktop extension | Yes, on paid plans |
| Claude Cowork | Yes: the skills enabled for the account, and plugins managed by admins | **Yes**: reads and writes the folders the user connects | Yes; local MCP on desktop only | Yes. A task that uses a local folder runs only while the computer is awake and the app is open |
| Claude Code | Yes: folders on disk, project or personal | Yes, and git-native | Yes | Yes |
| ChatGPT (Business, Enterprise) | Yes: created in chat, in an editor, or uploaded; also inside plugins | Desktop "Work" mode only | Remote only | Yes; a scheduled task in a project cannot read that project's files |
| Microsoft 365 Copilot | Yes, on three surfaces, each with its own packaging | **No**: OneDrive and SharePoint only | Remote | Yes |
| Google Gemini (Workspace) | Not yet for Workspace accounts in the Gemini app (announced for March 2027); available in the separate Gemini Enterprise product | Not found | Not found in the Gemini app | Yes |

Sources are listed per vendor below. "Not found" means the documentation read
did not say, not that the capability is absent.

## The one portability problem: skill names

The Agent Skills specification, and the upload paths of the chat interfaces
that cite it, require a skill's `name` to be **lowercase letters, digits and
hyphens**, at most 64 characters, equal to its folder name, with a
`description` of at most 1,024 characters. Frontmatter fields beyond the
specification's own are rejected on upload.

This repository names skills in `snake_case` (`daily_brief`), which coding
tools accept and chat interfaces reject. The repository keeps its convention,
and an export step adapts a copy:

```bash
make export-executive SET=pilot              # the five skills a pilot starts with
make export-executive                        # the whole pack, plus the lifecycle skills it reuses
make export-executive SKILL=daily_brief      # one skill
make export-executive LAYOUT=root            # SKILL.md at the ZIP root
make export-executive SET=pilot WITH_PROFILE=1   # also render the assistant profile
```

What an export contains, under `dist/executive/<set>/`:

| File | What it is |
|---|---|
| `<skill-name>.zip` | One skill: `SKILL.md` with the name converted to hyphens and only `name` and `description` in the frontmatter, plus `CONTRACT.md`, the pack's shared rules, so the skill is complete without the repository. Helper files of a folder skill travel with it |
| `MANIFEST.json` | Template version, set, layout, a checksum per ZIP, and for each skill what its procedure says about chat use and which skills it mentions that are not in this export |
| `client-profile/assistant-profile.md` | Only with `WITH_PROFILE=1`: the instance's configuration as text for the interface's project instructions |

Properties the export guarantees, each covered by a test:

- **Generic.** A skill ZIP holds no organization's data. The export fails if a
  skill contains the instance's organization name, an absolute path, a
  credential-shaped value or a relative link.
- **Client configuration is separate and opt-in.** The assistant profile is the
  only client-specific artifact; it is written to its own folder and never into
  a ZIP.
- **Reproducible.** The same sources produce byte-identical ZIPs, so a checksum
  in the manifest identifies exactly what was installed.
- **Nothing is uploaded.** Installing a skill is a manual step by the
  administrator, and for an organization-wide install, a decision of the
  organization's.

Two layouts exist because vendors disagree: most expect the ZIP's top level to
be the skill folder (`LAYOUT=folder`, the default); at least one documents
`SKILL.md` at the ZIP root (`LAYOUT=root`).

### What an exported skill can and cannot do

A skill is a procedure for an assistant. None of the ten needs a script or a
local runtime, so nothing in a ZIP depends on software a chat interface lacks.
What a skill does depend on is **what the interface can reach**:

| Depends on | Skills affected | Without it |
|---|---|---|
| A connector for the source | `daily_brief` (calendar), `triage_inbox` (mail), `digest_channels` (chat) | Degrades, or stops and says why |
| Read access to the brain's files | `company_knowledge`, `weekly_management_review`, carry-over in `prepare_meeting` | Declines, or works from what the person provides |
| Write access to the brain's files | `follow_up_tracker` persistence, the lifecycle skills (`process_meeting`, `record_decision`, `update_domain_context`) | Session only; the lifecycle skills are not useful without the repository, which is why the pilot set leaves them out |
| Web research permitted by the AI policy | `strategic_radar` | No radar |

`decision_brief` mentions `record_decision`, and the pilot set does not include
it: the manifest lists such references so the gap is visible instead of
surprising.

## What has been verified, and how

| Claim | Verified by | Status |
|---|---|---|
| Exported skills conform to the Agent Skills format: name pattern and length, description length, frontmatter fields, folder name equal to the name | Automated tests (`make test`) | CONFIRMED |
| Exports are reproducible and carry no client configuration, paths, links or credentials | Automated tests | CONFIRMED |
| An exported skill uploads and triggers in a given interface | A person, on that interface | **NOT TESTED** on any interface |
| A connector returns what a skill expects | A person, on the organization's plan | **NOT TESTED** |
| An interface with folder access reads and writes the brain | A person, on that interface | **NOT TESTED** |

Conformance to a format is not compatibility with a product. Until someone runs
the per-client checklist at the end of this page and records the result, every
row of the compatibility table above is documentation, not experience.

## Adaptation mechanism per interface

| Interface | Skills | Knowledge | Configuration |
|---|---|---|---|
| Claude apps (chat) | Upload each exported ZIP, or have an owner provision them for the organization | No repository. Reference documents in a project | `client-profile/assistant-profile.md` as project instructions |
| Claude Cowork | The same uploaded skills, or a plugin distributed by the admin | Connect the repository folder: the skills read and write it | Read from the repository |
| Claude Code | Native: `make sync-skills` already projects into `.claude/skills/` | Native | Native |
| ChatGPT | Upload exported skills, or package them in a plugin | Desktop Work mode with the folder attached; otherwise no repository | `client-profile/assistant-profile.md` as project instructions |
| Microsoft 365 Copilot | Upload with `LAYOUT=root`, or place the folder in the documented OneDrive location | The repository would have to live in OneDrive or SharePoint: not verified, treat as no repository | Custom instructions |
| Google Gemini (Workspace) | Until skills reach Workspace accounts: paste the skill body into a Gem's instructions | No repository | Gem instructions |

For the administrator, any tool that reads `AGENTS.md` and the native
projections (Claude Code, Codex, OpenCode, Antigravity) works on the
repository directly: that is the technical administration layer, and it is
independent of the interface the manager uses.

## Facts that shape a proposal

- **A scheduled daily brief that reads the repository needs a machine that is
  on**, in the interface documented as supporting local folders. A schedule
  that runs in the vendor's cloud does not see a local folder. Plan an
  unattended daily brief around that: see
  [`../proactive/runtimes.md`](../proactive/runtimes.md).
- **Connector write tools differ by vendor and by plan**, and are often off
  until an administrator enables them. This brain's default is `draft-only`
  regardless of what the connector can do.
- **Chat connectors are frequently restricted to higher plans or blocked by
  workspace administrators.** `digest_channels` depends on that decision.
- **Custom GPTs are documented as retiring on 2026-12-11**, replaced by
  plugins. Do not build on them.
- **Vendor documentation contradicts itself in places** (which plans may use
  custom skills; whether a calendar connector writes). Where two official pages
  disagree, test on the client's tenant.

## Sources read on 2026-12-03

| Topic | Source |
|---|---|
| Agent Skills specification (name and description rules) | https://agentskills.io/specification |
| Claude: using and uploading skills | https://claude.com/docs/skills/how-to |
| Claude: skill format and constraints | https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview |
| Claude: provisioning skills for an organization | https://support.claude.com/en/articles/13119606-provision-and-manage-skills-for-your-organization |
| Claude: connectors, custom MCP, per-tool permissions | https://claude.com/docs/connectors/getting-started.md |
| Claude Cowork: local folders | https://support.claude.com/en/articles/13345190-get-started-with-claude-cowork |
| Claude Cowork: scheduled tasks | https://support.claude.com/en/articles/13854387-schedule-recurring-tasks-in-claude-cowork |
| Claude Code: skills | https://code.claude.com/docs/en/skills |
| ChatGPT: skills | https://help.openai.com/en/articles/20001066-skills-in-chatgpt |
| ChatGPT: Work mode and local files | https://help.openai.com/en/articles/20001275-chatgpt-work-and-codex |
| ChatGPT: apps and approval options | https://help.openai.com/en/articles/11487775-connectors-in-chatgpt |
| ChatGPT: scheduled tasks | https://help.openai.com/en/articles/10291617-scheduled-tasks-in-chatgpt |
| ChatGPT: custom GPT retirement | https://help.openai.com/en/articles/8554397-creating-and-editing-gpts |
| Microsoft: Copilot Chat skills | https://learn.microsoft.com/en-us/plugins/build-copilot-chat-skills |
| Microsoft: Copilot Cowork customization | https://learn.microsoft.com/en-us/copilot/cowork/cowork-customize |
| Microsoft: Copilot Cowork and local files | https://learn.microsoft.com/en-us/copilot/cowork/cowork-faq |
| Google: skills in the Gemini app | https://support.google.com/gemini/answer/18560919 |
| Google: Gemini Enterprise skills | https://docs.cloud.google.com/gemini/enterprise/docs/skills |

## Not verified

- Name and description constraints for skill uploads in ChatGPT and in
  Microsoft's personal upload paths.
- Size limits for a skill ZIP and for project instructions in the Claude apps.
- Whether an interface with local folder access can run git operations on it.
  This brain does not need it to: the administrator commits.
- Local folder access and custom MCP in the Gemini app for Workspace accounts.
- Everything about pricing and plan entitlements: check the client's contract.

## Verification checklist, per organization

Run on the organization's own plan before the onboarding session. Record each
result, with its date and the interface's version, in that organization's
`04-architecture/integrations.md`. This is what turns a row above from
documentation into a tested fact.

- [ ] One exported skill uploads and triggers from a natural-language request.
- [ ] The calendar connector returns today's events.
- [ ] The mail connector returns a search, and its write tools are off or set
      to "always ask".
- [ ] (Level 2) The interface reads a file in the connected repository folder
      and writes a brief under `10-management/briefs/daily/`.
- [ ] (Level 2) A second session sees what the first one wrote.
- [ ] The interface's data-use and retention terms match
      `02-organization/ai-policy.md`.
- [ ] The organization's administrator knows where connectors and skills are
      controlled, and how to turn each off.
