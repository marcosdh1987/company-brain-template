# Releasing the template

A release of this template is published to people who will fork it for their
own organization. Two things must be true: it works for every profile, and it
carries nothing that belongs to somebody's instance.

## What belongs in the template, and what does not

| Belongs | Does not belong |
|---|---|
| The generic knowledge structure, profiles, modules | Knowledge about any real organization |
| Reusable skills and skill packs | A skill that only makes sense for one person's work |
| Governance, validators, contracts | A real configuration: sources, recipients, schedules |
| Example configurations and fully synthetic examples | Client information, real names, real figures |
| Bootstrap, sync and export mechanisms | Commercial strategy, pricing, proposals, service methodology |
| Generic automation and observability contracts | A job definition naming a machine, a user or a path |
| Technical documentation | Reports, logs, briefs or any generated output |

Instances evolve on their own. What flows back into the template is a
**pattern with every identifying detail removed**, never content.

## The private denylist

`make release-check` looks for shapes it can recognize by itself: documents,
absolute paths, private addresses, internal hostnames, email addresses,
credentials. It cannot know which *names* are private. You tell it, in a file
that never leaves your machine:

```text
# .release-denylist  (gitignored)
a client's name
an employer's name
an internal project
a private tool
```

One term per line, matched case-insensitively against everything that would be
published. A finding reports the file and the line, never the term, so the
check's own output is safe to paste into an issue.

## Checklist

### 1. Nothing private would ship

- [ ] `make release-check` passes, with a `.release-denylist` in place.
- [ ] Its `note:` lines were read: each untracked file listed there would be
      staged by `git add -A`. Stage files **by path**.
- [ ] No tracked file is excluded by `.gitignore`. If one is, remove it from
      the index with `git rm --cached <path>` (the file stays on disk).
- [ ] The synthetic examples are still synthetic: no real organization,
      person, system or figure.
- [ ] `docs/executive/interfaces.md` states what was read in documentation and
      what was tested, with dates, and claims nothing else.

### 2. It works

- [ ] `make validate` passes in the template.
- [ ] `make test` passes. It bootstraps every profile into a clean directory
      with no sibling repository and runs the gate on each.
- [ ] `make sync-skills` was run after any change to a lifecycle skill, and
      the projections are part of the change.
- [ ] `make export-executive SET=pilot` produces five ZIPs and a manifest.

### 3. It upgrades

- [ ] `README.md` header and the newest `CHANGELOG.md` entry agree
      (`make validate` checks it).
- [ ] No knob was added to the shipped `brain.config.json` beyond a module
      flag: a shipped key is a merge conflict in every fork.
- [ ] Every instance-owned file is created from an `.example` and never
      overwritten: `brain.config.json`, `10-management/executive.config.json`,
      `proactive/proactive.config.json`.
- [ ] The changelog says what an existing instance must do, if anything.

### 4. It may be distributed

- [ ] A `LICENSE` file exists and matches how the template is meant to be used.
- [ ] The terms of every externally synced skill under
      `.github/skills-external/` allow redistribution, and any notice they
      require is present.

### 5. Publish

- [ ] Review the full diff.
- [ ] Commit by path, tag `vX.Y.Z`, push. By a person.

## If something private was already published

Removing a file in a new commit does not remove it from history: every earlier
commit still holds it, and so does every clone and fork.

1. **Stop and assess.** What exactly was published, since which commit, and who
   may have cloned or forked since.
2. **Treat a credential as compromised.** Rotate it first. Rewriting history
   does not un-leak a secret.
3. **Decide whether history must be rewritten.** For a name in a document, a
   corrective commit may be enough. For personal data or a client's
   confidential information, it usually is not.
4. **If rewriting:** agree it with everyone who has a clone, rewrite with a
   purpose-built tool, force-push, and ask the host to purge cached views and
   dangling commits. Every fork keeps the old history until its owner acts.
5. **Record it** as a decision in the affected instance, and add the term to
   `.release-denylist` so it cannot recur.

History is never rewritten automatically, by a script or by an agent.
