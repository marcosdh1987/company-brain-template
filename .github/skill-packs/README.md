# Skill packs

A **skill pack** is an optional set of skills for one kind of user. It lives in
`.github/skill-packs/<pack>/` and reaches the native tool projections only when
the instance lists it in `brain.config.json`:

```json
"skill_packs": ["executive"]
```

Nothing is listed by default, so a brain that never asked for a pack never sees
its skills. `make init` adds the key for the profiles that need one.

| Layer | Folder | Projected |
|---|---|---|
| Lifecycle skills | `.github/skills/` | always |
| Skill packs | `.github/skill-packs/<pack>/` | when listed in `skill_packs` |
| External working skills | `.github/skills-external/` | when listed in `harness.external_skills` |

A pack skill takes the same two shapes as a lifecycle skill: a flat `<name>.md`,
or a `<name>/SKILL.md` folder with its helper files. On a name conflict the
lifecycle skill wins and the sync says so. A pack's own `README.md` is its
contract, not a skill.

## Available packs

| Pack | For | Contract |
|---|---|---|
| `executive` | A manager working through an executive AI assistant | [`executive/README.md`](executive/README.md) |
