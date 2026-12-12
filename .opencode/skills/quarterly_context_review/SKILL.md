---
name: quarterly_context_review
description: Use every ~90 days (or after major changes) to fight drift — audits canonical content against reality, marks SUPERSEDED/PENDING VALIDATION where the world moved, checks whether decisions did what they were expected to, measures debt, and reports brain health to the owners.
---

# Skill: quarterly_context_review

## Purpose

Keep the brain trustworthy: stale context is worse than missing context.

## Required Input

- Read access to the organization's repos/systems and activity since the
  last review (merged PRs, incidents, new services, new contracts).

## Execution Rules

1. **Freshness pass.** Per canonical file: does anything contradict current
   reality? Mark moved facts `SUPERSEDED` (pointing to the replacement) or
   downgrade to `PENDING VALIDATION`; record source-level conflicts in the
   register.
2. **Outcome pass.** For each `ACCEPTED` decision whose Expected can be
   checked by now, fill **Observed**: the date, `held` / `did not hold` /
   `unclear`, and the source read, comparing today's value with the one
   Expected named. A decision that did not hold gets a follow-up — a new
   DEC on the same Problem, or the old one marked `SUPERSEDED by DEC-XXX` —
   never a deletion or a rewrite. List apart each `PENDING` decision whose
   Expected date has passed, with today's value next to the one Expected
   named: report it, but leave its Status and Observed to its owner. Count
   the decisions whose Expected is still `_PENDING_` and ask their owners to
   complete it (once, dated, while Observed is pending). Flag to the owners
   any recent decision that repeats a choice which did not hold without
   stating what differs. Decisions recorded without an Expected row are not
   back-filled by guess.
3. **Debt pass.** Run `make validate`; compare `_PENDING_` counts, unsourced
   decisions, and unprocessed inbox against the previous report.
4. **Ownership pass.** Every owner in `02-organization/ownership.md` still
   exists and still owns it? Orphaned modules are the top finding.
5. **Usage pass.** If gateway/lab logs exist: which sections do agents
   actually read? Never-read content is a candidate to merge or delete.
6. Fix the mechanical in the same PR; open issues (owner + date) for the
   rest. `make validate` green.
7. Write the dated report to `memory/learnings.md` and notify owners.

## Output Format

- Health report: status/debt counts vs last review; decision outcomes
  (held / did not hold / unclear / pending, and the follow-up for each that
  did not hold); `PENDING` decisions past their Expected date, listed
  separately; decisions whose Expected is still pending; contradictions
  found; orphaned modules; top 3 fixes with owner and date.
