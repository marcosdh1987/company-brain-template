# Offboarding checklist

For the end of an implementation, a pilot that stops, or a principal leaving
the role. The outcome: the organization holds everything, no third party holds
anything, and both can show it.

## 1. Access held by a third party

- [ ] List every access an implementation partner holds: repository, interface
      workspace, connectors, bridges, vaults, shared drives.
- [ ] Each one removed **at its system**, not only in the configuration.
- [ ] The partner's users removed from the repository and the interface
      workspace.
- [ ] Any credential a third party ever saw is rotated by the organization.

## 2. Sources

For each source in `proactive/proactive.config.json`:

- [ ] If the organization continues alone: `owner` is one of its own people,
      and `verified` is re-dated by them.
- [ ] If the assistant is being retired: follow "Revoking access" in
      [`governance.md`](../../proactive/governance.md); `status: revoked`.

## 3. Automations

- [ ] Every enabled automation and every runtime listed, with its owner
      (`make automations`).
- [ ] Each one transferred to an owner inside the organization, or disabled.
- [ ] `02-organization/automation-map.md` reflects the result.

## 4. Knowledge and data

- [ ] The repository is in the organization's own account, with full history.
- [ ] Transient outputs and operational state deleted, or kept by explicit
      choice of the organization.
- [ ] A partner's local clones, exports and `dist/` bundles deleted.
- [ ] Nothing about this organization remains in a partner's own brain beyond
      a reference to the work and generalized, de-identified lessons.
- [ ] Session history in a partner's AI accounts that contains the
      organization's content deleted, per those tools' retention controls.

## 5. Administration handover

- [ ] A named administrator inside the organization can run `make validate`,
      `make sync-skills` and `make export-executive`, and take a template
      release ([`../../upgrading.md`](../../upgrading.md)).
- [ ] They know where connectors and skills are controlled in the interface.
- [ ] `02-organization/ownership.md` names an owner for every active module.
- [ ] The next `quarterly_context_review` is scheduled, with an owner.

## 6. A principal leaving the role

- [ ] The principal's connectors disconnected (they are personal grants).
- [ ] Transient outputs deleted.
- [ ] `principal` in the configuration updated, or the instance archived.
- [ ] Open commitments reassigned in `07-delivery/action-items.md`, each
      confirmed by its new owner.
- [ ] One-on-one logs handled per the organization's policy: they belong to
      the role, and they hold operational commitments only.

## 7. Closure

- [ ] A closing decision recorded in `06-decisions/decision-log.md`: what was
      delivered, what was revoked, who holds what.
- [ ] The organization acknowledges the closure in writing.
- [ ] Lessons that generalize are proposed upstream to the template, with
      every identifying detail removed.
