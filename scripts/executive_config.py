#!/usr/bin/env python3
"""Validate the executive assistant's configuration.

The file is `10-management/executive.config.json`, created by
`make init PROFILE=executive-management` from the shipped
`executive.config.example.json`. It holds only what is specific to the
principal and has no other home: role, hours, relevance rules, restrictions,
and where the registers the skills read are.

What the assistant may touch (sources, channels, runtimes, automations) is not
here. That contract is the same for every profile and lives in
`proactive/proactive.config.json`, validated by `scripts/proactive.py`. This
script only adds the two checks that need both files: the execution mode and
the adoption level must match what is actually connected.

Usage:
    python3 scripts/executive_config.py [path]     # exit 1 on errors

Importable: validate(cfg, root) -> (errors, debt). Standard library only.
"""
from __future__ import annotations

import json
import pathlib
import sys

import proactive

ROOT = pathlib.Path(__file__).resolve().parent.parent
MODULE = "10-management"
CONFIG_REL = f"{MODULE}/executive.config.json"
EXAMPLE_REL = f"{MODULE}/executive.config.example.json"

SCHEMA = 1
# How the assistant runs. See docs/executive/execution-modes.md.
EXECUTION_MODES = {"native", "managed"}
# What native mode can reach without any component of the organization's own:
# the interface's connectors, an approved MCP server, or a person's export.
NATIVE_INTERFACES = {"native-connector", "mcp", "manual"}
# Settings that moved to the proactive contract. Finding one here means two
# files would answer the same question.
MOVED = ("sources", "cadence", "delivery", "external_actions", "policies")


def validate(cfg: dict, root: pathlib.Path = ROOT,
             pro: dict | None = None) -> tuple[list[str], list[str]]:
    """Return (errors, debt). `pro` is the proactive configuration, if any."""
    errors, debt = proactive.scan_secrets_and_pending(cfg)

    if cfg.get("schema") != SCHEMA:
        errors.append(f"schema: expected {SCHEMA}, got {cfg.get('schema')!r}")
    for key in MOVED:
        if key in cfg:
            errors.append(f"{key}: belongs in {proactive.CONFIG_REL}, not here")

    level = cfg.get("adoption_level")
    if not isinstance(level, int) or isinstance(level, bool) or not 1 <= level <= 5:
        errors.append("adoption_level: must be an integer from 1 to 5")
        level = 1
    mode = cfg.get("execution_mode", "native")
    if mode not in EXECUTION_MODES:
        errors.append(f"execution_mode: must be one of "
                      f"{', '.join(sorted(EXECUTION_MODES))}")

    principal = cfg.get("principal")
    if not isinstance(principal, dict):
        errors.append("principal: missing")
        principal = {}
    for key in ("role", "language"):
        if not principal.get(key):
            errors.append(f"principal.{key}: missing")
    bad_days = set(principal.get("workdays", [])) - proactive.DAYS
    if bad_days:
        errors.append(f"principal.workdays: unknown {sorted(bad_days)}")
    for key, value in (principal.get("working_hours") or {}).items():
        if not proactive.TIME_RE.match(str(value)):
            errors.append(f"principal.working_hours.{key}: expected HH:MM")

    for key, rel in (cfg.get("knowledge") or {}).items():
        if not isinstance(rel, str) or not (root / rel).is_file():
            errors.append(f"knowledge.{key}: `{rel}` does not exist")

    # --- the two checks that need both files --------------------------------
    for src in (pro or {}).get("sources", []):
        if src.get("status") != "connected":
            continue
        sid = src.get("id", "?")
        if mode == "native" and src.get("interface") not in NATIVE_INTERFACES:
            errors.append(
                f"source `{sid}`: interface `{src.get('interface')}` needs "
                "components of your own, so execution_mode must be `managed`")
        # A manual export is a person handing over a file, not a connection:
        # it is how a pilot proves a source before level 3.
        if (src.get("kind") in proactive.ENTERPRISE_KINDS and level < 3
                and src.get("interface") != "manual"):
            debt.append(f"source `{sid}`: enterprise system connected while "
                        f"adoption_level is {level} (level 3 starts here)")
    return errors, debt


def check(root: pathlib.Path = ROOT) -> tuple[list[str], list[str]]:
    """Validate the instance's own configuration file, if it should exist."""
    path = root / CONFIG_REL
    if not path.is_file():
        return ([f"missing {CONFIG_REL}: copy {EXAMPLE_REL}, or run "
                 "`make init ORG=... PROFILE=executive-management`"], [])
    try:
        cfg = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        return ([f"{CONFIG_REL}: invalid JSON ({e})"], [])
    pro_path = root / proactive.CONFIG_REL
    try:
        pro = json.loads(pro_path.read_text(encoding="utf-8")) if pro_path.is_file() else None
    except json.JSONDecodeError:
        pro = None  # reported by proactive.check
    errors, debt = validate(cfg, root, pro)
    if pro is None:
        errors.append(f"needs {proactive.CONFIG_REL}: the assistant's sources "
                      "are declared there (set `proactive` on in brain.config.json)")
    return ([f"{CONFIG_REL}: {e}" for e in errors],
            [f"{CONFIG_REL}: {d}" for d in debt])


def main() -> int:
    if len(sys.argv) > 1:
        path = pathlib.Path(sys.argv[1]).resolve()
        # A config validates against the brain it sits in: <root>/10-management/.
        root = path.parent.parent
        try:
            cfg = json.loads(path.read_text(encoding="utf-8"))
            pro_path = root / proactive.CONFIG_REL
            pro = json.loads(pro_path.read_text(encoding="utf-8")) if pro_path.is_file() else None
        except (OSError, json.JSONDecodeError) as e:
            print(f"ERROR: {path}: {e}")
            return 1
        errors, debt = validate(cfg, root, pro)
    else:
        errors, debt = check()
    for d in debt:
        print(f"debt:  {d}")
    for e in errors:
        print(f"ERROR: {e}")
    if not errors:
        print("Executive configuration OK.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
