# Indicators

| Field | Value |
|---|---|
| Last reviewed | _PENDING_ |
| Owner | _PENDING_ |

> A register of **definitions and pointers**, not a dashboard. The official
> value of an indicator lives in its system of record. This file says what the
> indicator means, where to read it, and what it read the last time someone
> checked, with the date. A reading without a date is undated debt.

## Register

| ID | Indicator | Definition | System of record | Owner | Cadence | Target |
|---|---|---|---|---|---|---|
| KPI-001 | _PENDING_ | | | | | |

## Last verified readings

One row per indicator, replaced on each verification. History belongs to the
system of record.

| ID | Reading | As of | Read by | Via | Status |
|---|---|---|---|---|---|
| KPI-001 | _PENDING_ | | | | |

- `Via` names how the value was obtained: a source declared in
  `executive.config.json`, or "reported by" a named person.
- `Status` is `PENDING VALIDATION` for a value read through a connector or a
  bridge, and `CONFIRMED` only when its owner confirmed it. See the skill
  `query_system_of_record`.
- An indicator about people is recorded **in aggregate** only. See
  [privacy boundaries](../docs/privacy-boundaries.md).

---

[← Command center](command-center.md)
