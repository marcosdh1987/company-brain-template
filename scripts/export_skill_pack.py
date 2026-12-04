#!/usr/bin/env python3
"""Export skills for an AI interface that cannot read this repository.

Coding tools discover skills from the native projections `make sync-skills`
writes. A chat interface does not: its skills are uploaded, and the upload
paths that follow the Agent Skills specification are stricter than this
repository's own convention. This script bridges the two without changing the
repository:

  - `name` becomes lowercase letters, digits and hyphens (`daily_brief` ->
    `daily-brief`), at most 64 characters, equal to the folder name;
  - the frontmatter carries only `name` and `description` (at most 1,024
    characters), because unknown fields are rejected on upload;
  - the pack contract travels inside each skill as `CONTRACT.md`, so a skill is
    complete without the repository;
  - one ZIP per skill, byte-identical on every run from the same sources, and a
    `MANIFEST.json` with a checksum per file.

What it exports is **generic**: the skills hold no organization's data. The one
client-specific artifact, an assistant profile rendered from the instance's
configuration, is written only with `--with-profile`, into its own folder.

Nothing is uploaded. Installing a skill in an interface is a manual step.

Usage:
    python3 scripts/export_skill_pack.py [--pack executive] [--set full|pilot]
                                         [--skill NAME] [--layout folder|root]
                                         [--out DIR] [--with-profile]

    --set pilot       the five skills a pilot starts with
    --set full        every skill of the pack, plus the lifecycle skills it reuses
    --skill NAME      one skill only
    --layout folder   ZIP top level is `<name>/SKILL.md` (default; most vendors)
    --layout root     `SKILL.md` at the ZIP root (some vendors document this)

What each interface expects, and what was actually tested on it:
docs/executive/interfaces.md.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import pathlib
import re
import sys
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
PACKS = ROOT / ".github" / "skill-packs"
LIFECYCLE = ROOT / ".github" / "skills"
# Lifecycle skills a pack reuses. They write to the brain, so they are only
# useful where the interface can reach the repository: full set only.
REUSED = {"executive": ["process_meeting", "record_decision",
                        "update_domain_context"]}
# The skills a pilot starts with.
PILOT = {"executive": ["daily_brief", "prepare_meeting", "follow_up_tracker",
                       "company_knowledge", "decision_brief"]}
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
MAX_NAME, MAX_DESCRIPTION = 64, 1024
FRONTMATTER_RE = re.compile(r"^---\n(.*?)\n---\n", re.S)
# A fixed timestamp is what makes two exports of the same sources identical.
EPOCH = (1980, 1, 1, 0, 0, 0)
# Nothing of this shape may leave in an export, whatever the source said.
LEAKS = (
    (re.compile(r"(/Users/|/home/)[A-Za-z0-9._-]+/|[A-Z]:\\Users\\"), "absolute path"),
    (re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"), "private key"),
    (re.compile(r"\b(?:sk-[A-Za-z0-9]{20,}|xox[abp]-[A-Za-z0-9-]{20,}|ghp_[A-Za-z0-9]{20,})\b"),
     "provider token"),
    (re.compile(r"\]\((?!https?://|#|mailto:)[^)]+\)"),
     "relative link (does not resolve outside the repository)"),
)


class ExportError(ValueError):
    pass


def portable_name(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def read_skill(path: pathlib.Path) -> tuple[str, str, list[pathlib.Path]]:
    """(description, body, helper files) of a flat or folder skill."""
    md = path / "SKILL.md" if path.is_dir() else path
    text = md.read_text(encoding="utf-8")
    m = FRONTMATTER_RE.match(text)
    if not m:
        raise ExportError(f"{md.relative_to(ROOT)}: no YAML frontmatter")
    d = re.search(r"^description:\s*(.+)$", m.group(1), re.M)
    if not d:
        raise ExportError(f"{md.relative_to(ROOT)}: no description")
    helpers = ([p for p in sorted(path.rglob("*"))
                if p.is_file() and p.name != "SKILL.md"] if path.is_dir() else [])
    return d.group(1).strip().strip("\"'"), text[m.end():], helpers


def portable_skill(name: str, description: str, body: str, names: dict[str, str],
                   contract_ref: str) -> str:
    """The SKILL.md an upload path accepts."""
    # The contract is bundled, so point at the bundled copy.
    body = body.replace(contract_ref, "CONTRACT.md, bundled with this skill")
    # Other skills are installed under their portable names too.
    for old, new in names.items():
        body = re.sub(rf"`{re.escape(old)}`", f"`{new}`", body)
        body = re.sub(rf"^# Skill: {re.escape(old)}$", f"# Skill: {new}", body,
                      flags=re.M)
    return f"---\nname: {name}\ndescription: {description}\n---\n{body}"


def profile_row(body: str, label: str) -> str:
    m = re.search(rf"^\| {re.escape(label)} \| (.+?) \|$", body, re.M)
    return m.group(1) if m else ""


def check_leaks(label: str, text: str, forbidden: list[str]) -> None:
    for pattern, what in LEAKS:
        if pattern.search(text):
            raise ExportError(f"{label}: contains a {what}")
    for term in forbidden:
        if term and term.lower() in text.lower():
            raise ExportError(f"{label}: contains the organization's name. A "
                              "skill is generic; client content does not belong in it")


def deterministic_zip(files: dict[str, tuple[bytes, int]]) -> bytes:
    """A ZIP whose bytes depend only on its contents: sorted, fixed timestamps."""
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for name in sorted(files):
            data, mode = files[name]
            info = zipfile.ZipInfo(name, date_time=EPOCH)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = (mode & 0o777) << 16
            z.writestr(info, data)
    return buf.getvalue()


def template_version() -> str:
    m = re.search(r"^#\s+Company Brain Template\s+\S+\s+v(\d+\.\d+)",
                  (ROOT / "README.md").read_text(encoding="utf-8"), re.M)
    return m.group(1) if m else "unknown"


def pack_sources(pack: str) -> dict[str, pathlib.Path]:
    base = PACKS / pack
    if not base.is_dir():
        raise ExportError(f"unknown pack `{pack}` (no .github/skill-packs/{pack}/)")
    found = {p.stem: p for p in sorted(base.iterdir())
             if (p.suffix == ".md" and p.name != "README.md")
             or (p.is_dir() and (p / "SKILL.md").is_file())}
    for name in REUSED.get(pack, []):
        for cand in (LIFECYCLE / f"{name}.md", LIFECYCLE / name):
            if cand.exists():
                found[name] = cand
                break
    return found


def select(pack: str, which: str, skill: str | None) -> dict[str, pathlib.Path]:
    everything = pack_sources(pack)
    if skill:
        key = skill.replace("-", "_")
        if key not in everything:
            raise ExportError(f"unknown skill `{skill}`. Known: "
                              f"{', '.join(sorted(everything))}")
        return {key: everything[key]}
    if which == "pilot":
        return {n: everything[n] for n in PILOT.get(pack, [])}
    return everything


def render_profile(cfg: dict, pro: dict, org: str) -> str:
    """The instance's configuration as plain text for project instructions.

    Only what an assistant needs to behave: who it works for, what it may read,
    what matters, what it must not do. This is client-specific by nature, which
    is why it is opt-in and kept apart from the skills.
    """
    p = cfg.get("principal", {})
    rel = cfg.get("relevance", {})
    hours = p.get("working_hours", {})
    lines = [
        f"# Assistant profile: {org}", "",
        "You are the executive assistant of the person described below. Follow",
        "CONTRACT.md, bundled with each installed skill, in every answer.", "",
        "## Principal",
        f"- Role: {p.get('role', '_PENDING_')}",
        f"- Areas: {', '.join(p.get('areas', [])) or '_PENDING_'}",
        f"- Answer in: {p.get('language', '_PENDING_')}",
        f"- Timezone: {pro.get('timezone', '_PENDING_')}",
        f"- Working days: {', '.join(p.get('workdays', []))}",
        f"- Working hours: {hours.get('start', '?')} to {hours.get('end', '?')}", "",
        f"## Adoption level: {cfg.get('adoption_level', 1)}"
        f" ({cfg.get('execution_mode', 'native')} mode)", "",
        "## Sources you may read (an allowlist: use nothing else)",
    ]
    live = [s for s in pro.get("sources", []) if s.get("status") == "connected"]
    lines += [f"- {s['id']} ({s.get('kind')}, {s.get('access')}): "
              f"{s.get('notes') or 'no scope note'}" for s in live] or ["- none yet"]
    lines += ["", "## Relevance",
              f"- Always surface: {', '.join(rel.get('always_surface', [])) or 'not set'}",
              f"- Never open: {', '.join(rel.get('never_surface', [])) or 'not set'}",
              "- Restricted, show as a neutral label with no content: "
              f"{', '.join(rel.get('restricted_patterns', [])) or 'not set'}"]
    lines += [f"- Limit, {k}: {v}" for k, v in rel.get("limits", {}).items()]
    lines += ["", "## External actions",
              f"- Mode: {pro.get('external_actions', {}).get('mode', 'draft-only')}",
              "", "## Restrictions"]
    lines += [f"- {r}" for r in cfg.get("restrictions", [])] or ["- none recorded"]
    return "\n".join(lines) + "\n"


def export(pack: str, out: pathlib.Path, layout: str = "folder",
           which: str = "full", skill: str | None = None,
           with_profile: bool = False) -> list[str]:
    sources = select(pack, which, skill)
    contract = PACKS / pack / "README.md"
    contract_ref = f"`.github/skill-packs/{pack}/README.md`"
    # Rename against every skill of the pack, exported or not, so a reference
    # to a skill outside this set still reads consistently.
    names = {n: portable_name(n) for n in pack_sources(pack)}
    exported = set(sources)

    brain_path = ROOT / "brain.config.json"
    brain = json.loads(brain_path.read_text(encoding="utf-8")) if brain_path.is_file() else {}
    org = brain.get("org", "")
    forbidden = [org] if org and not org.startswith("__") else []

    out.mkdir(parents=True, exist_ok=True)
    written, manifest = [], []
    for key, src in sources.items():
        name = names[key]
        description, body, helpers = read_skill(src)
        if not NAME_RE.match(name) or len(name) > MAX_NAME:
            raise ExportError(f"{key}: `{name}` is not a portable skill name")
        if len(description) > MAX_DESCRIPTION:
            raise ExportError(f"{key}: description is {len(description)} "
                              f"characters (limit {MAX_DESCRIPTION})")
        prefix = f"{name}/" if layout == "folder" else ""
        skill_md = portable_skill(name, description, body, names, contract_ref)
        files = {prefix + "SKILL.md": (skill_md.encode("utf-8"), 0o644)}
        if contract.is_file():
            files[prefix + "CONTRACT.md"] = (contract.read_bytes(), 0o644)
        for h in helpers:
            files[prefix + h.relative_to(src).as_posix()] = (
                h.read_bytes(), h.stat().st_mode)
        for fname, (data, _) in files.items():
            try:
                check_leaks(f"{key} ({fname})", data.decode("utf-8"), forbidden)
            except UnicodeDecodeError:
                pass  # a binary helper: nothing to scan as text
        data = deterministic_zip(files)
        target = out / f"{name}.zip"
        target.write_bytes(data)
        written.append(target.name)
        mentioned = {n for n in names if re.search(rf"`{re.escape(n)}`", body)}
        manifest.append({
            "skill": name, "source": src.relative_to(ROOT).as_posix(),
            "file": target.name, "sha256": hashlib.sha256(data).hexdigest(),
            "contents": sorted(files),
            "chat_interface": profile_row(body, "Chat interface"),
            "local_runtime": profile_row(body, "Local runtime"),
            "refers_to_skills_not_in_this_export": sorted(
                names[n] for n in mentioned - exported - {key}),
        })

    (out / "MANIFEST.json").write_text(json.dumps({
        "pack": pack, "set": "single" if skill else which, "layout": layout,
        "template_version": template_version(),
        "contains_client_configuration": False,
        "format": "Agent Skills (SKILL.md): name and description only in the frontmatter",
        "skills": manifest,
    }, indent=2) + "\n", encoding="utf-8")
    written.append("MANIFEST.json")

    if with_profile:
        cfg_path = ROOT / "10-management" / "executive.config.json"
        pro_path = ROOT / "proactive" / "proactive.config.json"
        if not cfg_path.is_file():
            raise ExportError("--with-profile needs 10-management/executive.config.json")
        cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
        pro = json.loads(pro_path.read_text(encoding="utf-8")) if pro_path.is_file() else {}
        client = out / "client-profile"
        client.mkdir(exist_ok=True)
        (client / "assistant-profile.md").write_text(
            render_profile(cfg, pro, org), encoding="utf-8")
        (client / "README.txt").write_text(
            "This folder holds one organization's configuration.\n"
            "It is not part of the generic skill export: do not distribute it,\n"
            "and do not reuse it for another organization.\n", encoding="utf-8")
        written.append("client-profile/assistant-profile.md")
    return written


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pack", default="executive")
    ap.add_argument("--set", dest="which", default="full", choices=("full", "pilot"))
    ap.add_argument("--skill", default=None)
    ap.add_argument("--out", default=None)
    ap.add_argument("--layout", default="folder", choices=("folder", "root"))
    ap.add_argument("--with-profile", action="store_true")
    args = ap.parse_args()
    label = args.skill.replace("_", "-") if args.skill else args.which
    out = pathlib.Path(args.out) if args.out else ROOT / "dist" / args.pack / label
    try:
        written = export(args.pack, out, args.layout, args.which, args.skill,
                         args.with_profile)
    except ExportError as e:
        print(f"ERROR: {e}")
        return 1
    for w in written:
        print(f"[export] {out / w}")
    print(f"\n{len(written)} file(s). Nothing was uploaded: install the skills "
          "in the interface by hand.\nSee docs/executive/interfaces.md.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
