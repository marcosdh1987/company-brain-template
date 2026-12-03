# Measurement framework

Ten indicators, cheap enough to collect that they actually get collected. The
principle: **count what happened, ask the principal about value, and never
compute time saved automatically.** An invented saving destroys the credibility
of every other number.

## Indicators

| # | Indicator | Definition | Collected from | Cadence |
|---|---|---|---|---|
| 1 | Active users | People who ran at least one skill in the period | Adoption log | monthly |
| 2 | Frequency of use | Skill runs per working day, per user | Adoption log | weekly |
| 3 | Meeting preparation time | Minutes to prepare a typical meeting, before and now | The principal's estimate, at baseline and at each review | monthly |
| 4 | Communications review time | Minutes per day reviewing mail and chat, before and now | The principal's estimate | monthly |
| 5 | Commitments recovered | Commitments recorded by `follow_up_tracker` that were not written anywhere before | Action register: rows whose source is a brief, a triage or a session | monthly |
| 6 | Useful recommendations | Share of runs marked `useful` or `partly useful` | Adoption log | weekly |
| 7 | Successful automations | Unattended runs that completed and were marked useful, over unattended runs | `proactive/state/runs.jsonl` and the adoption log, from proactivity level 2 | monthly |
| 8 | Sources integrated | Sources with `status: connected` | `proactive/proactive.config.json` | monthly |
| 9 | Estimated time saved | Sum of the principal's own per-run estimates | Adoption log | monthly |
| 10 | User satisfaction | One question, 1 to 5: "Would you want to keep working this way?" | Asked at each review | monthly |

## How the data is collected

One mechanism: **`10-management/adoption-log.md`**. Every skill ends by asking
for a verdict (pack contract, rule 14), and the answer becomes one row: date,
skill, outcome, minutes saved if the principal offered a number, one clause of
note. Never content.

In native mode without a repository, the implementer keeps the same table,
filled in at each session.

Indicators 3, 4 and 10 are asked, not measured. Ask them the same way each
time, and record the baseline before the first skill is installed: a number
with no baseline measures nothing.

## Reading the numbers honestly

- **Time saved is an estimate, and is labelled as one everywhere it appears.**
  Report it as a range when the principal gave a range.
- **Usage that falls is information.** Three "not useful" verdicts in a row on
  one skill mean the skill or the sources need work, not that the user needs
  training.
- **A failed source is not a failed skill.** `source failed` is its own
  outcome so the two are not confused.
- **Do not compare people.** These indicators describe an implementation, not
  an individual's diligence. Per-person figures stay with that person.
- **A commitment recovered is the strongest number in the set**: it is
  countable, attributable and worth something obvious.

## Thresholds worth agreeing at the start

| Signal | Reading | Action |
|---|---|---|
| Fewer than 3 runs a week after week 2 | Not adopted | Find out why before adding anything |
| Useful share under 60% on a skill | Skill or sources wrong | Fix before scheduling |
| Three useful manual runs of one skill | Ready to automate | Propose the decision |
| A source fails more than once a week | Integration fragile | Move up the integration hierarchy, or suspend it |
| Satisfaction 4 or 5 two months running | Ready to expand | Open the roadmap of new opportunities |

## Templates

| When | Template |
|---|---|
| Before the first session | [`implementation/templates/readiness-assessment.md`](implementation/templates/readiness-assessment.md) |
| End of week 1 | [`implementation/templates/first-week-review.md`](implementation/templates/first-week-review.md) |
| End of month 1 | [`implementation/templates/first-month-review.md`](implementation/templates/first-month-review.md) |
| Every month after | [`implementation/templates/monthly-adoption-report.md`](implementation/templates/monthly-adoption-report.md) |
| When expansion is on the table | [`implementation/templates/adoption-roadmap.md`](implementation/templates/adoption-roadmap.md) |
