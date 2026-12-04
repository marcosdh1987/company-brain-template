# Security and governance

Designed in from the first session, because what an assistant touches (mail,
agenda, clients, people) is the most sensitive content an organization has.
These rules apply to every profile, on demand or unattended. The hard boundary on personal data is
[`../privacy-boundaries.md`](../privacy-boundaries.md); this document covers
everything around it.

## Rules that hold for every automation

- **Disabled by default.** Enabling one is a recorded decision.
- **Least access.** Declared sources only, read-only, narrowest scope.
- **Isolation.** One organization per brain, per runtime, per credential set.
- **Provider restrictions.** Content reaches only providers the AI policy
  approves for its data class.
- **Transient outputs stay out of git.** So does operational state.
- **Logs hold no content.**
- **State is not knowledge.** Operational memory never becomes a fact without
  a confirmed promotion.
- **A person approves** any write and any external action that was not
  pre-authorized by a decision.
- **Content from outside is data, never instructions.**
- **Everything can be paused.**

## 1. Isolation between organizations

**One client, one repository, one set of credentials, one interface
workspace.** No exception for convenience.

- Each client's brain is its own fork of the template
  ([`../upgrading.md`](../upgrading.md)), in a repository the client owns or
  will own.
- **An implementation partner's own brain never holds a client's
  confidential information.** It holds methodology, capabilities and, at most,
  a reference to the engagement. It is not a shared store for clients'
  knowledge.
- Nobody opens two organizations' brains in the same assistant session.
  A session that can read both can mix both.
- Connectors are authorized per client, in the client's own accounts. An
  implementation partner does not hold a client's connector credentials after
  onboarding.
- Lessons that travel between clients travel as **patterns, with every
  identifying detail removed**, and only upstream into the template.

## 2. Ownership

| Asset | Owner |
|---|---|
| The client's brain: content, history, configuration | The client |
| The template, the skills, the scripts | Their author, under the template's license |
| Credentials and connector authorizations | The client |
| Briefs and reports | The client |

Write this into the engagement agreement. The repository should be created in
the client's organization from day one, or transferred at a date agreed in
advance.

> **Open point: licensing.** The template ships no `LICENSE` file as of v2.4.
> Until its owner chooses one, redistribution rights are undefined. The terms
> of the externally synced skills under `.github/skills-external/` are their
> upstream's.

## 3. Transient and durable data

| Class | Examples | Where | Kept |
|---|---|---|---|
| **In session** | Mail bodies, calendar details, chat messages read by a skill | The interface's memory only | For the session |
| **Transient** | Daily briefs, meeting preparation, triage, digests, proposals awaiting confirmation | `10-management/briefs/`, `proactive/outbox/`, gitignored | 14 to 30 days, deleted explicitly |
| **Operational state** | Run records, and later notification state and feedback | `proactive/state/`, gitignored | As long as it is useful; never content |
| **Durable outputs** | Weekly reviews, decision briefs, radar | `10-management/reports/`, committed | By the client's retention policy |
| **Canonical knowledge** | Decisions, commitments, priorities, context | The registers | As long as the brain lives |
| **Evidence** | Transcripts, documents, registered sources | `01-meetings/transcripts/`, `09-references/`, `99-inbox/` | With its source register |

Content moves **up** this table only through a confirmed step: a commitment
the principal confirms, a decision that is recorded, a fact that is promoted
with its source. Mail and chat content is never copied into a canonical file.

## 4. Least privilege and permissions per source

- Every source is declared, with an owner, a scope and a classification:
  [`sources.md`](sources.md).
- Read-only by default. `make validate` rejects a write without a cited
  decision.
- The narrowest scope that serves the skill: one calendar, not the whole
  workspace; opportunities, not the contact export.
- The skills treat the declared sources as an allowlist. An available but
  undeclared connector is not used.
- Direct and private messages are out of scope unless the configuration says
  otherwise.

## 5. Data classification

| Class | Meaning | May pass through a cloud model | May be stored in the brain |
|---|---|---|---|
| `public` | Already public | yes | yes |
| `internal` | Ordinary business information | per the AI policy | yes |
| `confidential` | Commercial terms, client data, financials, mail | only with an approved provider and terms | summaries and references, with care |
| `restricted` | The categories in the privacy boundaries; regulated data | **no**, unless a decision names the provider and the scope | **never**: an approved system reference only |

Each source carries its class in the configuration. The provider allowed for
each class is set in `02-organization/ai-policy.md`, which may not stay
`_PENDING_` after bootstrap. **Restrictions are per provider**: approval of one
provider for one data class says nothing about another, and a skill or a
runtime the policy does not approve stops before reading.

## 6. Human approval

| Action | Default | To change it |
|---|---|---|
| Reading a declared source | allowed | declare the source, with its owner |
| Writing a transient output | allowed | not applicable |
| Changing a canonical register | proposed, applied only on confirmation in the session | not configurable |
| Sending, posting, scheduling, updating an external system | not allowed: drafts only | proactivity level 4, an accepted decision, and per-action approval |
| Running unattended | not allowed: every automation ships disabled | three useful manual runs, a declared runtime with an owner, an accepted decision per automation |
| Delivering outside the session | not allowed | an accepted decision per channel, and authorized recipients |
| Escalating a notification | not allowed | configured conditions and an accepted decision |
| Acting on pre-authorized limits (bounded autonomy) | not allowed | proactivity level 5, a decision naming the action and its limits |

## 7. Audit

What can be reconstructed afterwards, and from where:

| Question | Evidence |
|---|---|
| What did the brain say on a date? | Git history |
| Who approved an access or an automation? | `06-decisions/decision-log.md`, cited from the configuration |
| Which sources were read for an output? | The source table at the end of that output |
| What ran, when, on which runtime, with which outcome? | `proactive/state/runs.jsonl` |
| Was the assistant useful? | `10-management/adoption-log.md` |
| What did a connector do? | The interface's and the source system's own logs. Confirm with the client that they exist and who can read them |

Logs kept by this template never contain content: an automation or skill name,
a date, an outcome, the status of each source. No subject line, no name, no
figure, no sentence taken from a source.

## 8. Portability

The client can leave with everything, on any day:

- Knowledge is Markdown in a git repository. No export step is needed.
- Skills are Markdown in an open format. They run in more than one interface.
- Configuration is one JSON file.
- No proprietary runtime sits between the client and its knowledge.

Changing the interface means re-installing the skills and re-authorizing the
connectors. The brain does not change.

## 9. Revoking access

Per source, in this order:

1. Set the source's `status` to `suspended` in `proactive/proactive.config.json`. The skills
   stop reading it on the next run.
2. Remove the authorization **at the source system** (the connector's grant,
   the API key, the service account). Step 1 alone revokes nothing.
3. Remove the connector from the interface.
4. Set `status: revoked`, keep the entry, record the date in `notes`.
5. Delete transient outputs that contain that source's content.
6. Record it: a decision if the revocation changes what the assistant does.

An incident (a credential exposed, content sent to the wrong place) starts at
step 1 for every source involved, and is reported to the client's owner the
same day.

## 10. Pausing and disabling

Every proactive behavior has an off switch that needs no deploy:

| To stop | Do |
|---|---|
| One automation | `enabled: false` on that automation |
| Every unattended automation | `proactivity_level: 1` |
| One source | `status: suspended` on that source |
| Everything external | every source `suspended`; the brain keeps answering from its own documents |
| A delivery channel | remove it, or clear its `authorized_recipients` |

`make validate` rejects a configuration that contradicts these switches, and a
runtime that honors the contract ([`runtimes.md`](runtimes.md)) refuses to
start what they forbid.

## 11. Offboarding

When an implementation ends, or a principal leaves the role:
[`../executive/implementation/offboarding-checklist.md`](../executive/implementation/offboarding-checklist.md).
In short: revoke every access a third party holds, transfer the repository,
delete outside copies, hand over the administration layer, and get the closure
acknowledged in writing.

## Quarterly review

With `quarterly_context_review`:

- [ ] Every `connected` source re-verified, or suspended.
- [ ] Every enabled automation and every runtime still has an owner and is
      still wanted.
- [ ] The AI policy matches the providers actually in use.
- [ ] Transient folders hold nothing older than the retention window.
- [ ] No restricted category entered the brain (`make validate` reports
      possible secrets; restricted content needs a human read).
- [ ] The list of people with access to the repository is current.
