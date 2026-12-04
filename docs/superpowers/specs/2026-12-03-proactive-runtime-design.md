# Proactive runtime: assessment and technical plan (v2.5)

| Field | Value |
|---|---|
| Date | 2026-12-03 |
| Status | Proposed. Nothing in this document is implemented in v2.4 |
| Scope | A generic, optional, deterministic runtime for the proactive layer |
| Depends on | The contracts shipped in v2.4: `proactive/automation-catalog.json`, `proactive/proactive.config.json`, `docs/proactive/` |

## 1. The pattern

> **The script decides, the model writes.**

Everything that must be right is computed by tested code: which items exist,
which are due, which are duplicates, which three come first, which sources
answered. The model receives that result as structured facts and does one job:
phrase it for a person. A final check rejects any identifier or date in the
text that is not in the facts.

What this buys, compared with a skill that asks a model to read the registers
and write a brief in one step:

| Property | Model does everything | Script decides, model writes |
|---|---|---|
| An identifier or date that does not exist | Possible; caught only by a reader | Rejected by the reference check |
| The same input gives the same selection | No | Yes |
| Selection logic can be unit-tested | No | Yes, with synthetic fixtures |
| Cost per run | The whole brain in context | A few hundred tokens of facts |
| Sensitive content reaches the model | Whatever the model read | Only what the script passed on, already filtered |
| Works with no model at all | No | Yes: a plain rendering of the facts |
| Effort to build and maintain | None beyond the skill | A codebase with parsers that depend on register formats |

The last row is the real cost. The pattern is worth it for outputs that are
produced often, unattended, and trusted without rereading: the daily brief,
reminders, follow-up classification, the weekly counts. It is not worth it for
a decision brief or a strategic radar, where judgement is the product.

## 2. Assessment

### What v2.4 already provides

- The contract a runtime runs under: automations, triggers, sources, channels,
  runtimes, notification policy, all validated.
- A stable shape for a signal and for a notification (`docs/proactive/`).
- Register formats with identifiers: `ACT`, `DEC`, `OBJ`, `KPI`, and unit
  frontmatter, parsed today by `scripts/build_indexes.py` and
  `scripts/_brain.py`.
- A manual run and a dry run that resolve an automation and check its gates.
- A synthetic instance to test against.

### What is missing

Collectors, normalization, selection and ranking, deduplication, operational
state, notification state, feedback capture, a renderer, the reference check,
scheduling glue, metrics.

### Reusable components and their rights

A deterministic engine of this kind exists in a private instance of this
template. It was read for the pattern only. **No code, configuration, parser or
fixture from it is reused here**, because reuse was not authorized and because
most of it is specific to that instance's registers, sources and decisions.

No third-party library is required: the template is standard library only, and
the runtime should stay that way. The independent design below is the plan
unless the owner authorizes reuse of specific, generic pieces (decision D-1).

### Verdict

Feasible, optional, and correctly scoped for v2.5. It must not block v2.4, and
it must not become a requirement: native mode never needs it.

## 3. Design

### 3.1 Shape

One package, `scripts/runtime/`, standard library only, invoked through
`scripts/proactive.py`. A pipeline of pure steps over plain data, so each step
is testable alone and a failure in one is visible in the output of the next.

```text
collect → normalize → select → rank → dedupe → render → verify → deliver → record
   │          │                                    │        │         │        │
 sources    signals                             facts.json  text    outbox   state
```

### 3.2 Collectors

A collector reads one kind of source and returns raw records plus a status.

```python
class Collector(Protocol):
    kind: str                                   # "registers", "calendar", ...
    def collect(self, window: Window) -> Collected: ...

@dataclass
class Collected:
    records: list[dict]
    status: str            # "read" | "failed" | "empty" | "skipped"
    freshness: str | None  # ISO timestamp of the newest thing seen
    detail: str            # why it failed; never content
```

| Collector | Reads | Ships in |
|---|---|---|
| `registers` | Action items, status and risks, decisions, priorities, objectives, indicators, unit frontmatter, series logs | v2.5.0, the only mandatory one |
| `inbox` | File names and dates under `99-inbox/` and `01-meetings/transcripts/` | v2.5.0 |
| `calendar` | A day of events through a read-only bridge the instance declares | v2.5.x, as an adapter interface plus one reference adapter |
| `mail`, `chat` | Sender and subject, or channel and thread, within the relevance rules | later; behind the same interface |
| `enterprise` | An export file a person dropped, in a declared format | v2.5.x |

Rules for every collector:

- It reads only a source the configuration declares `connected`.
- It **redacts before returning**: a title matching `restricted_patterns`
  becomes a neutral label inside the collector, so nothing downstream, and no
  model, ever sees it.
- It never raises on a failed source. It returns `status: "failed"`.
- It carries no credential. A bridge's location and secret come from the
  environment, by reference.

### 3.3 Normalization and the signal contract

Every record becomes a signal, in the shape already published in
`docs/proactive/README.md`. The stable identifier is the core of the design:

```text
id = "sig:" + source + ":" + sha256(source + "|" + natural_key)[:12]
```

`natural_key` is what makes the thing *that thing*: an action's ID, an event's
ID, a file's content hash. Never its position in a file, never a timestamp.
The same commitment seen on two days is one signal; deduplication, snooze and
"marked as known" all key on it.

### 3.4 Selection and ranking

Selection applies the rules the skills already state in prose: overdue, due
within `due_soon_days`, stale beyond `stale_days`, owed to the principal,
pending decisions. Ranking is a deterministic sort on an explicit tuple, so
the order can be explained:

```text
(tied to a current priority, escalated, overdue, due date, first seen)
```

Limits come from the profile's configuration. When a class exceeds its limit,
the remainder is counted, not listed.

### 3.5 Deduplication, fatigue and state

Operational state lives under `proactive/state/`, gitignored, one JSON file
per concern, written atomically:

| File | Holds |
|---|---|
| `signals.json` | Per signal ID: first seen, last seen, days shown, state |
| `notifications.jsonl` | One line per notification and state change |
| `feedback.jsonl` | One line per verdict: ID, verdict, date |
| `runs.jsonl` | One line per run (exists since v2.4) |

From it the runtime derives: do not show what was marked known or irrelevant;
compress what was shown on two or more days; escalate what is unresolved past
`escalate_after_days`, only if escalation is enabled; hold deliveries during
quiet hours; fold the overflow beyond `max_per_day` into a digest.

State holds identifiers and dates. Never content.

### 3.6 Freshness, availability and degraded mode

Each collector reports status and freshness. The runtime turns that into the
source table every output already ends with. Degradation is a property of the
automation, declared in the catalog: with an optional source missing the run
continues and says so; with a required one missing it does not run.

### 3.7 Facts, rendering and the reference check

The pipeline's output is a facts file, the only thing a model sees:

```json
{
  "automation": "daily_brief", "date": "2026-11-16",
  "top": [{"ref": "ACT-007", "class": "mine-due-today", "due": "2026-11-16"}],
  "agenda": [{"time": "09:00", "title": "Operations committee", "carry_over": ["ACT-005"]}],
  "sources": [{"id": "calendar", "status": "read", "freshness": "2026-11-16T07:28"}],
  "allowed_refs": ["ACT-001", "ACT-005", "ACT-007", "DEC-005"],
  "allowed_dates": ["2026-11-16", "2026-11-17"]
}
```

Two renderers:

- **Plain**: a deterministic Markdown rendering of the facts. Always available,
  needs no model, and is what a failed model call falls back to.
- **Assisted**: a model rewrites the plain rendering for readability, under an
  instruction to change no identifier and no date.

The **reference check** then parses the final text and fails the run if it
contains an identifier outside `allowed_refs` or a date outside
`allowed_dates`. On failure the plain rendering is delivered instead, and the
failure is recorded. This check is small, and it is the reason the pattern can
be trusted.

### 3.8 Feedback

The person answers in the artifact: a ticked box, or a one-word tag on a line
(`useful`, `known`, `irrelevant`, `wrong`, `later`). Each item carries its
signal ID in a hidden marker, so the next run can read the verdict back from
the file. Regeneration never silently deletes what was shown: an item that
left is struck through with the reason.

Feedback changes state and may produce a **proposal** (a new relevance rule, a
different limit). It never edits configuration, as
`docs/proactive/notifications.md` requires.

### 3.9 Scheduling

The runtime does not schedule itself. It exposes one command per automation,
and the instance's declared runtime calls it:

```bash
python3 scripts/proactive.py run daily_brief --unattended
```

`--unattended` refuses to run unless the automation is enabled and every gate
in the validator passes, takes a lock, applies a timeout and the budget, and
exits non-zero with a content-free reason. Reference wrappers for a desktop
scheduler and for cron are documentation with placeholders, not shipped job
files.

### 3.10 Metrics and health

Computed from `runs.jsonl` and `feedback.jsonl`, with no content:

- Runs, failures, degraded runs, generation time, per automation.
- Source failures and staleness, per source.
- Share of items marked useful; items dismissed; repeats avoided.
- Reference-check rejections.

`brain_health_check` reports these next to the existing debt report. Time
saved is never computed: it is the person's estimate, as in
`docs/executive/measurement.md`.

## 4. Plan for v2.5

| Milestone | Delivers | Proves |
|---|---|---|
| M1. Registers to facts | `registers` and `inbox` collectors, signals, selection and ranking, a facts file for `daily_brief` and `follow_up_reminder` | The selection is right on the synthetic instance, with no model |
| M2. Plain rendering and the reference check | The plain renderer, the check, `run --render plain` | A complete brief with zero model calls |
| M3. State | `signals.json`, deduplication, compression, snooze, quiet hours, limits | Day two does not repeat day one |
| M4. Feedback | Verdicts read back from the artifact; proposals, never edits | A dismissed item stays dismissed |
| M5. Unattended runs | `--unattended`, lock, timeout, budget, wrappers as documentation | A scheduled brief on a declared runtime, off by default |
| M6. A second source | The collector interface for `calendar`, one reference adapter, redaction inside the collector | A restricted title never reaches the facts file |
| M7. Health and metrics | The health report, adoption indicators from state | The monthly adoption report fills itself in, except the estimates |
| M8. Assisted rendering | Model rewrite behind the check, with plain fallback | The model can only improve wording |

M1 to M5 are v2.5.0. M6 to M8 are v2.5.x. Each milestone ends with
`make test` green and a synthetic fixture added; none requires a real source.

### Tests

- Fixtures are synthetic registers and synthetic calendar days, in the
  repository. No test touches a real mailbox, calendar or workspace.
- Every selection rule has a fixture that triggers it and one that does not.
- Determinism: the same fixture produces a byte-identical facts file.
- The reference check has adversarial fixtures: an invented ID, a shifted date.
- Redaction: a restricted title in a fixture never appears in any output.
- Parsers are tested against the register templates the brain ships, so a
  template change that would break a parser fails a test first.

## 5. Risks

| Risk | Mitigation |
|---|---|
| Parsers break when someone edits a register's table by hand | Parse by header name, not by column position; fail loudly with the file and line; a `make validate` check for the columns the runtime needs |
| The runtime becomes mandatory in practice | Native mode keeps working with skills alone; the runtime is one command an instance may never call |
| State drifts from the registers | State keys on register IDs and is rebuilt from them; deleting it loses history only |
| A collector leaks content into state or logs | Collectors return references; a test greps state and logs for fixture content |
| Per-instance logic creeps into the template | Instance rules live in configuration; a rule that needs code is proposed upstream as a generic rule, or stays in the instance |
| Scope grows to "a platform" | Standard library only; no service, no database, no queue in v2.5 |

## 6. Out of scope for v2.5

Event-driven and conditional execution beyond periodic evaluation; outward
delivery channels; any external action; a mail or chat collector; a hosted
service; a user interface.

## 7. Decisions needed

| ID | Decision |
|---|---|
| D-1 | Build independently (the plan above), or authorize reuse of specific generic pieces from a private instance, with their provenance recorded |
| D-2 | Whether the runtime lives in this repository or in a companion one that instances install |
| D-3 | Which calendar bridge the reference adapter targets |
| D-4 | Whether assisted rendering (M8) is in v2.5 at all, or stays a skill-level concern |
