# Pilot checklist

Four weeks, one principal, three skills. The pilot answers one question: is
this worth continuing, and in which direction.

## Scope, agreed before day 1

| Field | Value |
|---|---|
| Principal | _PENDING_ |
| Sponsor | _PENDING_ |
| Start, end | _PENDING_ |
| Use cases | Daily brief, meeting preparation, follow-up |
| Sources | _PENDING_ (calendar at minimum) |
| Out of scope | Anything that writes, anything unattended, any enterprise system |
| Success looks like | _PENDING_ (agree two or three numbers from the measurement framework) |

## Week 0: ready

- [ ] Implementation checklist complete.
- [ ] Baseline recorded: minutes to prepare a meeting, minutes a day on mail,
      commitments currently tracked, satisfaction with the current way of
      working.

## Week 1: daily brief

- [ ] Brief run on at least four working days.
- [ ] A verdict recorded for each run.
- [ ] One adjustment made: limits, relevance rules or wording.
- [ ] [`templates/first-week-review.md`](templates/first-week-review.md)
      filled in with the principal.

## Week 2: meeting preparation

- [ ] Two real meetings prepared, at least one recurring.
- [ ] The recurring meeting has its log in `01-meetings/minutes/`, and its
      *Pending* section carried into the next preparation.
- [ ] Notes from one meeting processed with `process_meeting`.

## Week 3: follow-up and minimum context

- [ ] Commitments captured from this week's meetings, confirmed by the
      principal, in `07-delivery/action-items.md`.
- [ ] A first clean-up of the register.
- [ ] The principal asked `company_knowledge` at least one real question.
- [ ] One decision recorded with `record_decision`.

## Week 4: measure and decide

- [ ] Adoption log complete for the four weeks.
- [ ] [`templates/first-month-review.md`](templates/first-month-review.md)
      filled in, numbers against the baseline.
- [ ] The sponsor decides: **continue**, **adjust**, or **stop**.
- [ ] If continue: the first version of
      [`templates/adoption-roadmap.md`](templates/adoption-roadmap.md).
- [ ] If stop: [`offboarding-checklist.md`](offboarding-checklist.md).

## Gates that hold throughout

- [ ] No automation enabled: `make automations` shows none. Three useful manual
      runs come first, then a decision.
- [ ] No external action. Drafts only.
- [ ] No restricted category stored.
- [ ] Every change to a register confirmed by the principal in the session.
- [ ] `make validate` green at each check-in.

## Common failures, and the first thing to try

| Symptom | First thing to try |
|---|---|
| The brief is long | Lower the limits; three top items is a ceiling |
| The brief misses what matters | The priorities are stale: review them with the principal |
| The brief lists dozens of overdue items | The register is stale: run the clean-up before anything else |
| Preparation lacks history | The meeting has no log: start one this week |
| The principal stops giving verdicts | Ask for one word, at the end of the output, nothing more |
| A source keeps failing | Suspend it; a brief without it beats a brief that is wrong |
