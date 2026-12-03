# Implementation checklist

From an empty repository to a pilot ready to start. Written for whoever
implements it: an internal administrator or an outside partner. The principal
is needed only where marked.

## A. Before the first session (implementer)

- [ ] It is written down who owns the brain and the credentials (the
      organization), that the instance is isolated, and how offboarding works.
- [ ] [Readiness assessment](templates/readiness-assessment.md) filled in,
      with baseline numbers.
- [ ] Interface chosen, and verified on the client's plan with the checklist in
      [`../interfaces.md`](../interfaces.md).
- [ ] Repository created **in the organization's own account**, as a fork of the
      template with shared history ([`../../upgrading.md`](../../upgrading.md)).

## B. Instantiate

```bash
make init ORG="Client Name" PROFILE=executive-management
make sync-skills
make validate
```

- [ ] `brain.config.json` shows `10-management` and `proactive` on, and
      `skill_packs` with `executive`.
- [ ] `10-management/executive.config.json` and
      `proactive/proactive.config.json` exist.
- [ ] `make validate` ends with "Structure OK".

## C. Configure

In `10-management/executive.config.json`:

- [ ] `principal`: role, areas, language, working days and hours.
- [ ] `execution_mode`: `native` for a pilot.
- [ ] `relevance`: who and what always reaches the principal; what never does;
      the restricted meeting types for this organization.

In `proactive/proactive.config.json`:

- [ ] `timezone`.
- [ ] `sources`: one entry per source the pilot will use, all `access: read`,
      `status: planned`.
- [ ] `proactivity_level` is `1`, `automations` is empty, and
      `external_actions.mode` is `draft-only`. `make automations` shows nothing
      enabled.
- [ ] `02-organization/ai-policy.md` drafted: approved tools, what may be sent
      to a cloud model, what may never leave.
- [ ] `docs/privacy-boundaries.md`: owner named, corporate-system redirects
      reviewed with the client.

## D. Approvals (the organization)

- [ ] The sponsor approves the AI policy. Recorded as a decision.
- [ ] Each source's owner authorizes read access, in writing. `status` moves to
      `authorized`, with `owner` filled.
- [ ] The principal agrees to the pilot's use cases and to giving a verdict
      after each run.

## E. Connect and verify

- [ ] Connectors authorized in the organization's own accounts, read-only,
      narrowest scope.
- [ ] Each source tested for readiness: an actual read, not a green light.
- [ ] `status: connected`, `verified` dated. Registered in
      `04-architecture/integrations.md`.
- [ ] Write tools in the interface off, or set to "always ask".

## F. Install the skills

- [ ] Repository-aware interface: connect the repository folder; the skills
      are already projected.
- [ ] Chat interface: `make export-executive SET=pilot WITH_PROFILE=1`, upload
      the five pilot skills, and paste `client-profile/assistant-profile.md`
      into the project instructions.
- [ ] `make automation-plan ID=daily_brief` says READY.
- [ ] One skill triggers from a plain request.

## G. Minimum knowledge (level 2, can follow the first session)

- [ ] `00-context/company-overview.md` and `stakeholders.md`: mined from real
      documents, statuses marked, nothing invented.
- [ ] `10-management/priorities.md`: three priorities, in the principal's
      words, confirmed by them.
- [ ] `07-delivery/action-items.md`: the commitments open today.
- [ ] `03-work/`: one T0 unit per active project or key account.
- [ ] `02-organization/ownership.md`: an owner per active module.

## H. First session with the principal

- [ ] A real daily brief, produced live.
- [ ] A real meeting preparation for a meeting this week.
- [ ] Fifteen minutes on how to ask and how to give a verdict.
- [ ] The principal knows what the assistant will not do: send, post, decide.
- [ ] First rows in `10-management/adoption-log.md`.

## I. Close

- [ ] `make validate` and `make test` pass.
- [ ] The administrator reviewed and committed.
- [ ] Weekly check-ins scheduled; week-1 review date set.
- [ ] `quarterly_context_review` scheduled 90 days out.

Then: [`pilot-checklist.md`](pilot-checklist.md).
