# Reports: durable outputs

Outputs worth keeping: they are reviewed, they are committed, and they can be
shared.

| Report | Produced by | File name |
|---|---|---|
| Weekly management review | `weekly_management_review` | `YYYY-Www-weekly-review.md` |
| Decision brief | `decision_brief` | `YYYY-MM-DD-decision-<short-topic>.md` |
| Strategic radar | `strategic_radar` | `YYYY-MM-DD-radar.md` |
| Operating report | by hand or a dedicated skill | `YYYY-MM-DD-<short-topic>-report.md` |

## Rules

1. **A report is a view of the registers on a date.** It may be cited as "what
   the review said on that date"; it is never the origin of a fact. A number in
   a report cites the indicator or system it came from.
2. **A recommendation is not a decision.** A decision brief ends with a
   recommendation labelled as such. The decision is recorded separately, by
   `record_decision`, and cites the brief as its source.
3. **Reports are not edited after the fact.** A correction is a new dated
   report or an addendum at the bottom, so what was believed on that date stays
   visible.
4. **Before a report leaves the organization**, every claim in it carries full
   rigor: status and source. See `AGENTS.md` → "Graduated rigor".

---

[← Command center](../command-center.md)
