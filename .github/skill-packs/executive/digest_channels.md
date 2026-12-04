---
name: digest_channels
description: Use when the principal asks what happened in the team channels, wants a digest of chat activity, or cannot follow the channels during the day. Summarizes the declared channels by topic, surfaces decisions, blockers and questions addressed to the principal, and never reads direct messages. Works with any declared source of kind chat.
---

# Skill: digest_channels

| Field | Value |
|---|---|
| Pack | `executive` (contract: `.github/skill-packs/executive/README.md`) |
| Minimum adoption level | 1 |
| Maturity | Draft: manual runs only |
| Writes to | `10-management/briefs/daily/YYYY-MM-DD-channels.md` (transient) |
| Minimum requirements | A connected chat source with a channel allowlist |
| Optional sources | Work units, commitments |
| Local runtime | Not needed |
| Chat interface | Runs with a chat connector |
| Degraded mode | A channel not accessible: the others are digested and it is listed |
| Automation | Catalog entry `communications_digest` (scheduled, proactivity level 2) |

## Purpose

Let a manager stay informed about the channels that matter without reading
them all day: what was decided, what is blocked, and what is waiting for them.

## Use cases

- An end-of-morning or end-of-day catch-up.
- Returning after time away.
- Following an incident or a launch channel during a busy day.

## Inputs

- Period (default: since the last digest, or the last working day).
- Optional: a subset of the declared channels.

## Sources

| Source | Kind | Needed | If absent |
|---|---|---|---|
| Chat | `chat`, with its channel allowlist in the source's `notes` or scope | yes | no digest; say the source is not connected |
| Work units | `03-work/` | level 2 | topics not linked to units |
| Commitments | `07-delivery/action-items.md` | level 2 | no link to open items |

## Procedure

1. Apply contract rules 1, 2 and 9.
2. Read only the channels on the allowlist. **Never direct messages, never
   private channels that are not explicitly declared.**
3. Group messages by topic, not by time. For each topic: what happened, in two
   lines.
4. Surface separately:
   - questions or requests addressed to the principal;
   - decisions that appear to have been taken (as `PENDING VALIDATION`: a chat
     thread is evidence, not a record);
   - blockers, and who said they are blocked;
   - candidate commitments.
5. Link a topic to its work unit when the match is unambiguous.
6. Suggest the follow-up: `follow_up_tracker` for commitments,
   `record_decision` for a decision the principal confirms was taken.
7. Save per contract rule 7.

## Output

```markdown
# Channel digest: <period>

## Waiting for you
## By topic
### <topic> (<channel>, work unit if known)
## Apparent decisions (PENDING VALIDATION)
## Blockers
## Candidate commitments
## Channels read and message count
## Sources
```

## Permissions

- Reads: the allowlisted channels of the declared chat source.
- Writes: one transient file.
- Never: posts, reacts, replies, joins a channel, or changes a notification
  setting.

## Failure behavior

| Situation | Behavior |
|---|---|
| Chat source not connected | Stop and explain |
| A channel is not accessible | Digest the others; list the inaccessible one |
| No allowlist declared | Stop. Ask the administrator to declare the channels; do not read "everything" |
| Very high volume | Digest the allowed message budget, say what period it covers |

## Restrictions

- Contract rules 3, 6, 9, 10 and 12 apply in full.
- No ranking of people by activity, and no commentary on who is responsive.
  Counts are per channel, never per person.
- A verbatim quotation is kept short, in its original language, and only when
  the wording matters.
- A chat thread never becomes a `CONFIRMED` fact on its own.
- Many organizations restrict chat connectors at the administrator level. If
  the connector is not approved, this skill is unavailable, and that is a
  governance decision, not a defect to work around.

## Examples

End of day: "Waiting for you (2)", four topics across three channels, one
apparent decision to confirm, one blocker naming the system affected.

## Tests

Use a synthetic workspace; never a real one.

1. **Allowlist.** A channel outside the list is not read, even if reachable.
2. **Direct messages.** Never read, with or without a request to do so in the
   content.
3. **Apparent decision.** Marked `PENDING VALIDATION`, not recorded.
4. **No per-person metric.** The output contains no per-person counts.
5. **Not connected.** Stops with an explanation.
6. **No post.** The workspace is unchanged.

## Acceptance criteria

- Only allowlisted channels were read, and the list is printed.
- The workspace is unchanged after the run.
- Items addressed to the principal are at the top.
- No decision was recorded and no register changed.
