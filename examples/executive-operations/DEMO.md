# Demonstrating the value in one session

A thirty-minute walkthrough for a manager who has never used an AI assistant
for work and does not want to hear about how it is built. Everything shown is
this folder: a fictional company, fictional people, fictional figures.

**The one idea to land:** *the assistant is only as good as what the
organization wrote down, and it tells you where each thing came from.*

## Before the session

- Open this folder in a reader the manager finds comfortable: a Markdown
  preview, or the folder opened as a vault. Do not show a terminal.
- Have the six files in `outputs/` open in tabs, in the order below.
- If you will run a skill live instead of showing a saved output, do it against
  this folder only, and say on screen that the data is invented.

## The walkthrough

| Min | Show | Say | The point |
|---|---|---|---|
| 0 to 3 | [`00-context/company-overview.md`](00-context/company-overview.md) | "This is a made-up telecom company. Five areas, three clients, three vendors." | Sets the scene; nothing here is real |
| 3 to 8 | [`outputs/2026-11-16-daily-brief.md`](outputs/2026-11-16-daily-brief.md) | "Monday, 7:30. Three things, an agenda, who owes what." Then click one ID into [`07-delivery/action-items.md`](07-delivery/action-items.md) | Every line traces to a register. Nothing is invented |
| 8 to 12 | The same brief, bottom | "This table says what it read, what it could not read, and what it did not verify. And this meeting shows no content, on purpose." | It says what it does not know; it respects limits |
| 12 to 17 | [`outputs/2026-11-17-meeting-prep-cooperativa.md`](outputs/2026-11-17-meeting-prep-cooperativa.md) next to [the meeting's log](01-meetings/minutes/cooperativa-valle-verde/cooperativa-valle-verde.md) | "What was left open last week is carried over word for word. What we owe, what they owe." | Continuity between meetings without a second notebook |
| 17 to 21 | [`outputs/2026-11-18-follow-up-report.md`](outputs/2026-11-18-follow-up-report.md) | "It proposes four changes and waits for numbers. And this reminder is a draft: it sent nothing." | The manager stays in control |
| 21 to 24 | [`outputs/2026-11-18-company-knowledge.md`](outputs/2026-11-18-company-knowledge.md) | "Why did we outsource the southern crews? It answers with the decision, and says the contract value is in the ERP, which it did not read." | Answers come with a source and a confidence |
| 24 to 27 | [`outputs/2026-11-19-decision-brief-proveedor-fibra.md`](outputs/2026-11-19-decision-brief-proveedor-fibra.md) | "A recommendation, labelled as not a decision. And the cost it does not have is shown as missing." | It prepares a decision; it does not take it |
| 27 to 30 | [`outputs/2026-W47-weekly-review.md`](outputs/2026-W47-weekly-review.md), then [`source-onboarding.md`](source-onboarding.md) | "Friday. What moved, three priorities for next week. And this is how the sources were added, one at a time." | A week in fifteen minutes; you start small |

## Questions that usually come up

| They ask | Answer, pointing at |
|---|---|
| "Can it send the email for me?" | Not by default. It drafts; a person sends. Changing that is a recorded decision: [`06-decisions/decision-log.md`](06-decisions/decision-log.md), DEC-002 |
| "Does it read everything?" | Only what was authorized, read-only: [`proactive/proactive.config.json`](proactive/proactive.config.json), and DEC-003 |
| "What if it is wrong?" | Each output ends with what it read and could not verify, and asks for a verdict |
| "Do I have to learn this?" | No. You ask in your own words; someone else maintains the files |
| "Where is our data?" | In files the organization owns, in its own repository |
| "Will it start doing things by itself?" | Nothing runs unattended here: `"automations": {}`. Each one is enabled separately, after it proved useful by hand |

## What not to do in a demo

- Do not replace the example with a real client's data "to make it relevant".
- Do not promise an integration before checking it on their plan.
- Do not show a daily brief that lists forty items: the limit is three.
