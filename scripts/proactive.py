#!/usr/bin/env python3
"""The proactive layer's contract: sources, channels, runtimes and automations.

A skill says *how* to do a task. An automation says *when* it runs, under which
conditions, with which permissions, and on which runtime. This script owns the
second half, for every profile:

  proactive/automation-catalog.json   template-owned: which automations exist
                                      and the contract each one runs under
  proactive/proactive.config.json     instance-owned: this organization's
                                      sources, channels, runtimes, and which
                                      automations it enabled, with overrides

What it enforces is the part a reviewer tends to miss:

  - every automation is disabled until the instance enables it;
  - nothing runs unattended without a recorded, accepted decision, a declared
    runtime and a number of manual trial runs;
  - a source is read-only unless a decision says otherwise, and an automation
    cannot be enabled while a source it requires is not connected;
  - nothing is delivered outside the session without a decision, and only to
    recipients the channel authorizes;
  - the file never carries a credential.

It runs no model and reads no external source. `plan` and `run` resolve an
automation, check its gates, and print the instruction to hand to an assistant.

Usage:
    python3 scripts/proactive.py check              # validate the instance config
    python3 scripts/proactive.py list               # the catalog, as this instance sees it
    python3 scripts/proactive.py plan <id>          # dry run: writes nothing
    python3 scripts/proactive.py run <id> [--dry-run]

Standard library only.
"""
from __future__ import annotations

import datetime
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
MODULE = "proactive"
CONFIG_REL = f"{MODULE}/proactive.config.json"
EXAMPLE_REL = f"{MODULE}/proactive.config.example.json"
CATALOG_REL = f"{MODULE}/automation-catalog.json"
STATE_REL = f"{MODULE}/state"

SCHEMA = 1
PENDING = "_PENDING_"

# --- vocabularies: documented in docs/proactive/, enforced only here ---------
SOURCE_KINDS = {"calendar", "mail", "chat", "documents", "meetings", "tasks",
                "crm", "erp", "helpdesk", "monitoring", "bi", "hris",
                "internal", "web"}
# Kinds that are an enterprise system of record.
ENTERPRISE_KINDS = {"crm", "erp", "helpdesk", "monitoring", "bi", "hris",
                    "internal"}
# Ordered as the integration hierarchy: prefer the earliest that works.
INTERFACES = ("native-connector", "mcp", "api", "adapter", "ui-automation",
              "service", "manual")
ACCESS = {"read", "write-approved"}
SOURCE_STATUS = {"planned", "authorized", "connected", "suspended", "revoked"}
CLASSIFICATION = {"public", "internal", "confidential", "restricted"}
ACTION_MODES = {"none", "draft-only", "approved-per-action"}
# `interactive` and `file` stay inside the session or the repository. Anything
# else sends content somewhere, so it needs a decision and named recipients.
CHANNEL_KINDS = {"interactive", "file", "email", "chat-message", "push"}
OUTWARD_CHANNELS = {"email", "chat-message", "push"}
# Where an automation executes. The template defines the contract; the
# instance picks the runtime. See docs/proactive/runtimes.md.
RUNTIME_KINDS = {"manual", "ai-interface", "agent-cli", "os-scheduler",
                 "cloud-service", "persistent-agent", "enterprise-workflow"}
TRIGGER_MODES = ("on-demand", "scheduled", "event-driven", "conditional")
# The lowest proactivity level at which a trigger mode may run unattended.
MODE_MIN_LEVEL = {"on-demand": 1, "scheduled": 2, "event-driven": 4,
                  "conditional": 4}
AVAILABILITY = {"available", "planned"}
# What an instance may set on an automation: when and where it runs, and the
# evidence that it may. Everything else (sources, permissions, approval rules,
# whether it can run unattended) belongs to the catalog. The one exception,
# `permissions.external_actions`, is gated separately at level 5.
INSTANCE_KEYS = frozenset({"enabled", "trigger", "runtime", "channel",
                           "recipients", "timezone", "decision",
                           "manual_trial_runs_done"})
DAYS = {"mon", "tue", "wed", "thu", "fri", "sat", "sun"}
LEVELS = {
    0: "Passive brain",
    1: "Skills on demand",
    2: "Periodic reports and digests",
    3: "Reminders and anticipatory assistance",
    4: "Conditional detection and proposed actions",
    5: "Specialized agents with bounded, governed autonomy",
}

DEC_RE = re.compile(r"^DEC-\d+$")
TIME_RE = re.compile(r"^([01]\d|2[0-3]):[0-5]\d$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
SECRET_KEY_RE = re.compile(
    r"(?i)(password|passwd|secret|token|api[_-]?key|credential|private[_-]?key)")
SECRET_VALUE_RE = re.compile(
    r"(-----BEGIN [A-Z ]*PRIVATE KEY-----"
    r"|\b(?:sk-[A-Za-z0-9]{20,}|xox[abp]-[A-Za-z0-9-]{20,}|ghp_[A-Za-z0-9]{20,})\b)")


# --- helpers shared with executive_config.py ---------------------------------
def walk(node, path=""):
    """Yield (path, key, value) for every key in a nested JSON structure."""
    if isinstance(node, dict):
        for k, v in node.items():
            here = f"{path}.{k}" if path else k
            yield here, k, v
            yield from walk(v, here)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from walk(v, f"{path}[{i}]")


def scan_secrets_and_pending(cfg: dict) -> tuple[list[str], list[str]]:
    """Never a credential, only a reference to where one lives (`*_ref`)."""
    errors, debt = [], []
    for path, key, value in walk(cfg):
        if SECRET_KEY_RE.search(key) and not key.endswith("_ref"):
            errors.append(f"{path}: secret-shaped key. Reference where the "
                          "secret lives (`*_ref`), never store it")
        if isinstance(value, str):
            if SECRET_VALUE_RE.search(value):
                errors.append(f"{path}: value looks like a credential")
            if value == PENDING:
                debt.append(f"{path} is still {PENDING}")
    return errors, debt


def decisions(root: pathlib.Path) -> dict[str, str]:
    """Decision ID -> status, from the decision log."""
    log = root / "06-decisions" / "decision-log.md"
    if not log.is_file():
        return {}
    found: dict[str, str] = {}
    blocks = re.split(r"^## (?=DEC-\d+)", log.read_text(encoding="utf-8"),
                      flags=re.M)
    for block in blocks[1:]:
        ident = re.match(r"(DEC-\d+)", block).group(1)
        status = re.search(r"\|\s*\*\*Status\*\*\s*\|\s*([^|]+)\|", block)
        found[ident] = status.group(1).strip() if status else ""
    return found


def approved(value, known: dict[str, str], where: str, errors: list[str]) -> bool:
    """True when `value` cites a decision that exists and was accepted."""
    if not isinstance(value, str) or not DEC_RE.match(value):
        errors.append(f"{where}: needs `approval` citing a decision (DEC-NNN)")
        return False
    if value not in known:
        errors.append(f"{where}: approval {value} is not in "
                      "06-decisions/decision-log.md")
        return False
    if not known[value].upper().startswith("ACCEPTED"):
        errors.append(f"{where}: approval {value} is not ACCEPTED "
                      f"(its status is `{known[value] or 'missing'}`)")
        return False
    return True


def load_json(path: pathlib.Path):
    return json.loads(path.read_text(encoding="utf-8"))


def load_catalog(root: pathlib.Path = ROOT) -> dict:
    path = root / CATALOG_REL
    # An example or a partial tree validates against the template's catalog.
    return load_json(path if path.is_file() else ROOT / CATALOG_REL)["automations"]


def effective(catalog: dict, cfg: dict) -> dict[str, dict]:
    """Catalog defaults merged with the instance's overrides.

    Every automation is present and disabled unless the instance says
    otherwise. An override may change when and where something runs; it may not
    silently widen what the automation is allowed to do, which the validator
    checks field by field.
    """
    merged: dict[str, dict] = {}
    overrides = cfg.get("automations") or {}
    for ident, base in catalog.items():
        over = overrides.get(ident) or {}
        item = {**base, "id": ident, "enabled": False,
                "trigger": base.get("default_trigger", {"mode": "on-demand"}),
                "runtime": "manual", "channel": cfg.get("default_channel", "session"),
                "recipients": [], "timezone": cfg.get("timezone", ""),
                "decision": "", "manual_trial_runs_done": 0}
        # Only instance-owned keys apply. Anything else is catalog-owned and is
        # ignored here; `override_errors` reports it so it never passes silently.
        for key in INSTANCE_KEYS & over.keys():
            item[key] = over[key]
        perms = over.get("permissions")
        if isinstance(perms, dict) and "external_actions" in perms:
            item["permissions"] = {**item.get("permissions", {}),
                                   "external_actions": perms["external_actions"]}
        merged[ident] = item
    return merged


def override_errors(catalog: dict, cfg: dict) -> list[str]:
    """Catalog-owned keys an instance tried to override.

    Lowering `approval.manual_trial_runs`, emptying `sources_required`, setting
    `automatable` or widening `permissions` would otherwise skip the very gates
    this module exists to enforce.
    """
    errors = []
    for ident, over in (cfg.get("automations") or {}).items():
        if ident not in catalog or not isinstance(over, dict):
            continue
        where = f"automation `{ident}`"
        for key in sorted(over.keys() - INSTANCE_KEYS - {"permissions"}):
            errors.append(f"{where}: `{key}` is set by the catalog and cannot be "
                          f"overridden (instance keys: {', '.join(sorted(INSTANCE_KEYS))})")
        perms = over.get("permissions")
        if perms is not None:
            extra = sorted(perms.keys() - {"external_actions"}) \
                if isinstance(perms, dict) else ["(not an object)"]
            for key in extra:
                errors.append(f"{where}: `permissions.{key}` is set by the catalog "
                              "and cannot be overridden; only "
                              "`permissions.external_actions` can, under level 5")
    return errors


# --- validation --------------------------------------------------------------
def validate_catalog(catalog: dict, root: pathlib.Path = ROOT) -> list[str]:
    """The shipped catalog must be internally consistent."""
    errors = []
    for ident, a in catalog.items():
        where = f"catalog `{ident}`"
        if a.get("availability") not in AVAILABILITY:
            errors.append(f"{where}: availability must be one of "
                          f"{', '.join(sorted(AVAILABILITY))}")
        mode = (a.get("default_trigger") or {}).get("mode")
        if mode not in TRIGGER_MODES:
            errors.append(f"{where}: unknown trigger mode `{mode}`")
        if not 1 <= a.get("min_level", 0) <= 5:
            errors.append(f"{where}: min_level must be 1 to 5")
        for kind in a.get("sources_required", []) + a.get("sources_optional", []):
            if kind not in SOURCE_KINDS:
                errors.append(f"{where}: unknown source kind `{kind}`")
        if a.get("permissions", {}).get("external_actions") != "none":
            errors.append(f"{where}: a shipped automation never acts externally")
        if a.get("availability") == "available" and not (a.get("skill") or a.get("command")):
            errors.append(f"{where}: an available automation needs a skill or a command")
        if a.get("skill"):
            source = a.get("skill_source", "")
            base = (root / ".github" / "skills" if source == "lifecycle"
                    else root / ".github" / "skill-packs" / source.split(":", 1)[-1])
            if not ((base / f"{a['skill']}.md").is_file()
                    or (base / a["skill"] / "SKILL.md").is_file()):
                errors.append(f"{where}: skill `{a['skill']}` not found in {source}")
    return errors


def validate(cfg: dict, root: pathlib.Path = ROOT,
             brain: dict | None = None) -> tuple[list[str], list[str]]:
    """Return (errors, debt) for an instance configuration."""
    errors, debt = scan_secrets_and_pending(cfg)
    known = decisions(root)
    brain = brain if brain is not None else {}

    if cfg.get("schema") != SCHEMA:
        errors.append(f"schema: expected {SCHEMA}, got {cfg.get('schema')!r}")
    level = cfg.get("proactivity_level")
    if not isinstance(level, int) or isinstance(level, bool) or not 0 <= level <= 5:
        errors.append("proactivity_level: must be an integer from 0 to 5")
        level = 0

    # --- sources: the access contract ---------------------------------------
    seen: set[str] = set()
    connected_kinds: set[str] = set()
    for i, src in enumerate(cfg.get("sources", [])):
        sid = src.get("id") or f"sources[{i}]"
        where = f"source `{sid}`"
        if sid in seen:
            errors.append(f"{where}: duplicate id")
        seen.add(sid)
        for key, vocab in (("kind", SOURCE_KINDS), ("interface", set(INTERFACES)),
                           ("access", ACCESS), ("status", SOURCE_STATUS),
                           ("classification", CLASSIFICATION)):
            if src.get(key) not in vocab:
                errors.append(f"{where}: `{key}` must be one of "
                              f"{', '.join(sorted(vocab))}")
        # Read-only is the default; a write is an exception with a decision.
        if src.get("access") == "write-approved":
            approved(src.get("approval"), known, f"{where} (write access)", errors)
        if src.get("interface") == "ui-automation" and src.get("status") != "planned":
            approved(src.get("approval"), known, f"{where} (UI automation)", errors)
        if src.get("status") in ("authorized", "connected"):
            if not src.get("owner") or src.get("owner") == PENDING:
                errors.append(f"{where}: an {src.get('status')} source needs a "
                              "named `owner`")
            if not DATE_RE.match(str(src.get("verified", ""))):
                errors.append(f"{where}: an {src.get('status')} source needs "
                              "`verified` as YYYY-MM-DD")
        if src.get("status") == "connected":
            connected_kinds.add(src.get("kind"))
            if level == 0:
                debt.append(f"{where}: connected while proactivity_level is 0 "
                            "(a passive brain reads no external source)")
            if src.get("kind") == "hris":
                debt.append(f"{where}: HR system connected. Aggregates only, "
                            "see docs/privacy-boundaries.md")

    # --- runtimes ------------------------------------------------------------
    runtimes: dict[str, dict] = {}
    for rt in cfg.get("runtimes", []):
        rid = rt.get("id", "?")
        runtimes[rid] = rt
        if rt.get("kind") not in RUNTIME_KINDS:
            errors.append(f"runtime `{rid}`: `kind` must be one of "
                          f"{', '.join(sorted(RUNTIME_KINDS))}")
        elif rt["kind"] != "manual":
            # Anything that can run without a person present is a decision.
            approved(rt.get("approval"), known, f"runtime `{rid}`", errors)
            if not rt.get("owner") or rt.get("owner") == PENDING:
                errors.append(f"runtime `{rid}`: needs a named `owner`")

    # --- channels ------------------------------------------------------------
    channels: dict[str, dict] = {}
    for ch in cfg.get("channels", []):
        cid = ch.get("id", "?")
        channels[cid] = ch
        if ch.get("kind") not in CHANNEL_KINDS:
            errors.append(f"channel `{cid}`: `kind` must be one of "
                          f"{', '.join(sorted(CHANNEL_KINDS))}")
        elif ch["kind"] in OUTWARD_CHANNELS:
            approved(ch.get("approval"), known,
                     f"channel `{cid}` (sends outside the session)", errors)
            if not ch.get("authorized_recipients"):
                errors.append(f"channel `{cid}`: an outward channel needs "
                              "`authorized_recipients`")

    # --- notification policy -------------------------------------------------
    notif = cfg.get("notifications") or {}
    for key, value in (notif.get("quiet_hours") or {}).items():
        if not TIME_RE.match(str(value)):
            errors.append(f"notifications.quiet_hours.{key}: expected HH:MM")
    if set(notif.get("quiet_days", [])) - DAYS:
        errors.append("notifications.quiet_days: unknown day")
    for key in ("max_per_day", "group_window_minutes", "dedup_window_hours"):
        value = notif.get(key)
        if value is not None and (not isinstance(value, int) or value < 0):
            errors.append(f"notifications.{key}: must be a non-negative integer")
    escalation = notif.get("escalation") or {}
    if escalation.get("enabled"):
        # Escalation only under configured conditions, and only by decision.
        approved(escalation.get("approval"), known, "notifications.escalation", errors)

    # --- external actions ----------------------------------------------------
    actions = cfg.get("external_actions") or {}
    mode = actions.get("mode", "draft-only")
    if mode not in ACTION_MODES:
        errors.append(f"external_actions.mode: must be one of "
                      f"{', '.join(sorted(ACTION_MODES))}")
    elif mode == "approved-per-action":
        if level < 4:
            errors.append("external_actions: `approved-per-action` requires "
                          f"proactivity_level >= 4 (it is {level})")
        approved(actions.get("approval"), known, "external_actions", errors)

    # --- policies must resolve ----------------------------------------------
    for key, rel in (cfg.get("policies") or {}).items():
        if not isinstance(rel, str) or not (root / rel).is_file():
            errors.append(f"policies.{key}: `{rel}` does not exist")

    # --- automations ---------------------------------------------------------
    catalog = load_catalog(root)
    for ident in (cfg.get("automations") or {}):
        if ident not in catalog:
            errors.append(f"automation `{ident}`: not in the catalog "
                          f"({CATALOG_REL})")
    errors += override_errors(catalog, cfg)
    for ident, a in effective(catalog, cfg).items():
        if not a.get("enabled"):
            continue
        where = f"automation `{ident}`"
        if a.get("availability") != "available":
            errors.append(f"{where}: is `{a.get('availability')}` in the catalog "
                          "and cannot be enabled yet")
            continue
        trigger = a.get("trigger") or {}
        tmode = trigger.get("mode")
        if tmode not in TRIGGER_MODES:
            errors.append(f"{where}: trigger mode must be one of "
                          f"{', '.join(TRIGGER_MODES)}")
            continue
        if tmode == "on-demand":
            continue  # a person asking is level 1; nothing unattended to gate
        if not a.get("automatable", True):
            errors.append(f"{where}: needs a person's answers by design and "
                          "cannot run unattended")
        needed = max(a.get("min_level", 2), MODE_MIN_LEVEL[tmode])
        if level < needed:
            errors.append(f"{where}: a {tmode} run requires proactivity_level "
                          f">= {needed} (it is {level})")
        approved(a.get("decision"), known, f"{where} ({tmode})", errors)
        trials = (a.get("approval") or {}).get("manual_trial_runs", 3)
        if a.get("manual_trial_runs_done", 0) < trials:
            errors.append(f"{where}: {trials} useful manual runs come before "
                          "any unattended one (`manual_trial_runs_done`)")
        rt = runtimes.get(a.get("runtime"))
        if rt is None:
            errors.append(f"{where}: runtime `{a.get('runtime')}` is not declared")
        elif rt.get("kind") == "manual":
            errors.append(f"{where}: a {tmode} run needs a runtime other than "
                          "`manual`")
        ch = channels.get(a.get("channel"))
        if ch is None:
            errors.append(f"{where}: channel `{a.get('channel')}` is not declared")
        elif ch.get("kind") in OUTWARD_CHANNELS:
            extra = set(a.get("recipients", [])) - set(ch.get("authorized_recipients", []))
            if not a.get("recipients"):
                errors.append(f"{where}: an outward channel needs `recipients`")
            elif extra:
                errors.append(f"{where}: recipients not authorized on channel "
                              f"`{ch.get('id')}`: {', '.join(sorted(extra))}")
        if not a.get("timezone") or a.get("timezone") == PENDING:
            errors.append(f"{where}: needs a timezone (top-level `timezone`)")
        schedule = trigger.get("schedule") or (trigger.get("condition") or {}).get("evaluate") or {}
        if schedule.get("time") and not TIME_RE.match(str(schedule["time"])):
            errors.append(f"{where}: trigger time must be HH:MM")
        if set(schedule.get("days", [])) - DAYS:
            errors.append(f"{where}: unknown day in trigger")
        missing = [k for k in a.get("sources_required", []) if k not in connected_kinds]
        if missing:
            errors.append(f"{where}: requires a connected source of kind "
                          f"{', '.join(missing)}")
        pack = (a.get("requires") or {}).get("skill_pack")
        if pack and pack not in brain.get("skill_packs", []):
            errors.append(f"{where}: requires the `{pack}` skill pack "
                          "(`skill_packs` in brain.config.json)")
        if (a.get("permissions") or {}).get("external_actions", "none") != "none":
            if level < 5:
                errors.append(f"{where}: acting externally requires "
                              f"proactivity_level 5 (it is {level})")
            if mode != "approved-per-action":
                errors.append(f"{where}: acting externally requires "
                              "external_actions.mode `approved-per-action`")
    return errors, debt


def check(root: pathlib.Path = ROOT) -> tuple[list[str], list[str]]:
    """Validate the instance's own configuration, if it should exist."""
    path = root / CONFIG_REL
    if not path.is_file():
        return ([f"missing {CONFIG_REL}: copy {EXAMPLE_REL}, or run "
                 "`make proactive-init`"], [])
    try:
        cfg = load_json(path)
    except json.JSONDecodeError as e:
        return ([f"{CONFIG_REL}: invalid JSON ({e})"], [])
    brain_path = root / "brain.config.json"
    brain = load_json(brain_path) if brain_path.is_file() else {}
    errors, debt = validate(cfg, root, brain)
    errors = validate_catalog(load_catalog(root), root) + errors
    return ([f"{CONFIG_REL}: {e}" for e in errors],
            [f"{CONFIG_REL}: {d}" for d in debt])


# --- plan and manual run -----------------------------------------------------
def plan(ident: str, cfg: dict, root: pathlib.Path = ROOT,
         brain: dict | None = None) -> tuple[list[str], dict]:
    """Resolve one automation for a manual, on-demand run.

    Returns (lines to print, facts). Reads no external source: source status is
    what the configuration declares, which is exactly what an assistant may
    rely on before it reads anything.
    """
    catalog = load_catalog(root)
    if ident not in catalog:
        raise KeyError(f"unknown automation `{ident}`. Known: "
                       f"{', '.join(sorted(catalog))}")
    a = effective(catalog, cfg)[ident]
    brain = brain or {}
    connected = {s.get("kind"): s.get("id") for s in cfg.get("sources", [])
                 if s.get("status") == "connected"}
    required = a.get("sources_required", [])
    optional = a.get("sources_optional", [])
    blockers = []
    if a.get("availability") != "available":
        blockers.append(f"`{ident}` is planned: no skill ships for it yet")
    if cfg.get("proactivity_level", 0) < 1:
        blockers.append("proactivity_level is 0: a passive brain runs no skill "
                        "against a source")
    blockers += [f"required source of kind `{k}` is not connected"
                 for k in required if k not in connected]
    pack = (a.get("requires") or {}).get("skill_pack")
    if pack and pack not in brain.get("skill_packs", []):
        blockers.append(f"the `{pack}` skill pack is not enabled in brain.config.json")
    degraded = [k for k in optional if k not in connected]
    trigger = a.get("trigger") or {}

    lines = [f"Automation: {ident}", f"  {a['description']}", ""]
    what = f"skill `{a['skill']}` ({a['skill_source']})" if a.get("skill") \
        else f"command `{a.get('command')}`" if a.get("command") else "nothing yet"
    lines += [f"  Runs:        {what}",
              f"  Enabled:     {'yes' if a.get('enabled') else 'no (unattended runs are off)'}",
              f"  Trigger:     {trigger.get('mode')} {json.dumps({k: v for k, v in trigger.items() if k != 'mode'}) if len(trigger) > 1 else ''}".rstrip(),
              f"  Runtime:     {a.get('runtime')}",
              f"  Channel:     {a.get('channel')}",
              f"  Output:      {a['output']['path']} ({a['output']['class']}"
              + (f", kept {a['retention_days']} days)" if a.get("retention_days") else ")"),
              f"  Writes:      {', '.join(a['permissions']['writes'])}",
              f"  Canonical:   {a['permissions']['canonical_changes']}",
              f"  External:    {a['permissions']['external_actions']}",
              "", "  Sources"]
    for kind in required:
        lines.append(f"    {kind:<11} required   "
                     + (f"connected as `{connected[kind]}`" if kind in connected else "NOT CONNECTED"))
    for kind in optional:
        lines.append(f"    {kind:<11} optional   "
                     + (f"connected as `{connected[kind]}`" if kind in connected else "absent: output degrades"))
    if not required and not optional:
        lines.append("    none: works from the brain alone")
    lines.append("")
    if blockers:
        lines += ["  BLOCKED"] + [f"    - {b}" for b in blockers]
    else:
        lines.append("  READY for a manual run"
                     + (f", degraded (no {', '.join(degraded)})" if degraded else ""))
        if a.get("skill"):
            lines += ["", "  Hand this to the assistant:",
                      f"    Run the skill `{a['skill']}`. Use only the sources "
                      f"declared connected in {CONFIG_REL}.",
                      f"    Write the output under `{a['output']['path']}`. "
                      "Change no canonical file without confirmation, and act "
                      "on no external system."]
        else:
            lines += ["", f"  Run: {a.get('command')}"]
    facts = {"automation": ident, "ready": not blockers,
             "degraded": degraded, "blockers": blockers,
             "sources": {k: ("connected" if k in connected else "absent")
                         for k in required + optional}}
    return lines, facts


def record_run(root: pathlib.Path, facts: dict) -> pathlib.Path:
    """Append one content-free line to the operational state."""
    state = root / STATE_REL
    state.mkdir(parents=True, exist_ok=True)
    line = {"at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
            "automation": facts["automation"], "trigger": "on-demand",
            "runtime": "manual",
            "outcome": "requested" if facts["ready"] else "blocked",
            "degraded": facts["degraded"], "sources": facts["sources"]}
    path = state / "runs.jsonl"
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(line, ensure_ascii=False) + "\n")
    return path


def listing(cfg: dict, root: pathlib.Path = ROOT) -> list[str]:
    level = cfg.get("proactivity_level", 0)
    rows = [f"Proactivity level {level}: {LEVELS.get(level, '?')}", "",
            f"{'automation':<28} {'runs':<26} {'enabled':<8} {'trigger':<13} {'level':<5} status"]
    for ident, a in effective(load_catalog(root), cfg).items():
        runs = a.get("skill") or a.get("command") or "(planned)"
        status = "planned" if a.get("availability") != "available" else \
            "manual only" if not a.get("automatable", True) else "available"
        rows.append(f"{ident:<28} {runs:<26} {'yes' if a.get('enabled') else 'no':<8} "
                    f"{(a.get('trigger') or {}).get('mode', '?'):<13} "
                    f"{a.get('min_level'):<5} {status}")
    return rows


def main(argv: list[str] | None = None, root: pathlib.Path = ROOT) -> int:
    argv = sys.argv[1:] if argv is None else argv
    command = argv[0] if argv else "check"
    if command == "check":
        errors, debt = check(root)
        for d in debt:
            print(f"debt:  {d}")
        for e in errors:
            print(f"ERROR: {e}")
        if not errors:
            print("Proactive configuration OK.")
        return 1 if errors else 0

    path = root / CONFIG_REL
    cfg = load_json(path if path.is_file() else root / EXAMPLE_REL)
    brain_path = root / "brain.config.json"
    brain = load_json(brain_path) if brain_path.is_file() else {}
    if command == "list":
        print("\n".join(listing(cfg, root)))
        return 0
    if command in ("plan", "run"):
        args = [a for a in argv[1:] if not a.startswith("--")]
        if not args:
            print(f"Usage: proactive.py {command} <automation-id>")
            return 1
        try:
            lines, facts = plan(args[0], cfg, root, brain)
        except KeyError as e:
            print(f"ERROR: {e.args[0]}")
            return 1
        dry = command == "plan" or "--dry-run" in argv
        print("\n".join(lines))
        if dry:
            print("\n  Dry run: nothing was written, nothing was read from a source.")
        else:
            where = record_run(root, facts)
            print(f"\n  Recorded in {where.relative_to(root)} (no content).")
        return 0 if facts["ready"] else 2
    print(__doc__)
    return 1


if __name__ == "__main__":
    sys.exit(main())
