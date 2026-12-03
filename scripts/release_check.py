#!/usr/bin/env python3
"""Check that nothing instance-specific, personal or stray would be published.

It looks at exactly what git would ship: tracked files, plus untracked files
that are not ignored (what `git add -A` would stage). It never reads ignored
files, never changes the index, and never deletes anything.

Checks:
  - no document, archive, log or environment file (a brain publishes Markdown;
    a stray .docx at the root is the classic accident);
  - no absolute path of someone's machine, no private IP address, no internal
    hostname, no personal email address;
  - no credential-shaped value;
  - no tracked file that .gitignore says should not be tracked;
  - no term from `.release-denylist`, the owner's private list of names that
    must never ship (clients, employers, people, internal projects). The list
    is itself private: it is gitignored and never published;
  - in the template (organization still `__ORG_NAME__`): no instance-owned
    configuration, and nothing in a transient folder.

Usage:
    python3 scripts/release_check.py            # exit 1 on findings

Standard library only.
"""
from __future__ import annotations

import json
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DENYLIST = ".release-denylist"
STRAY_SUFFIXES = {".docx", ".doc", ".pdf", ".xlsx", ".xls", ".pptx", ".ppt",
                  ".zip", ".tar", ".gz", ".7z", ".log", ".env", ".pem", ".key",
                  ".sqlite", ".db"}
TEXT_SUFFIXES = {".md", ".json", ".py", ".yaml", ".yml", ".toml", ".txt",
                 ".canvas", ".css", ".ts", ".js", ".cjs", ".sh", ".html", ".tsv",
                 ".example", ""}
# Owned by an instance, never by the template.
INSTANCE_OWNED = ("proactive/proactive.config.json",
                  "10-management/executive.config.json", ".engobs.toml", ".env")
TRANSIENT_DIRS = ("10-management/briefs/daily/", "10-management/briefs/meetings/",
                  "proactive/state/", "proactive/outbox/", "dist/")
TRANSIENT_ALLOWED = {".gitkeep", "README.md"}
# Addresses used in documentation on purpose.
EMAIL_ALLOWED = re.compile(r"@(acme\.com|example\.(com|org|net)|users\.noreply\.github\.com)$",
                           re.I)
PATTERNS = (
    (re.compile(r"(/Users/|/home/)[A-Za-z0-9._-]+/|[A-Z]:\\Users\\[A-Za-z0-9._-]+"),
     "absolute path of a machine"),
    (re.compile(r"\b(10\.\d{1,3}|192\.168|172\.(1[6-9]|2\d|3[01]))\.\d{1,3}\.\d{1,3}\b"),
     "private IP address"),
    # Not followed by another dotted label: `view.local.canvas` is a file name.
    (re.compile(r"\b[a-z0-9][a-z0-9-]*\.(local|lan|internal|corp|ts\.net)\b(?!\.[a-z])"),
     "internal hostname"),
    (re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"), "private key"),
    (re.compile(r"\b(?:sk-[A-Za-z0-9]{20,}|xox[abp]-[A-Za-z0-9-]{20,}|ghp_[A-Za-z0-9]{20,})\b"),
     "provider token"),
)
EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[a-z]{2,}\b")


def git(root: pathlib.Path, *args: str) -> list[str]:
    out = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True)
    return [line for line in out.stdout.splitlines() if line.strip()]


def publishable(root: pathlib.Path) -> tuple[list[str], list[str]]:
    """(tracked, untracked-and-not-ignored): what a publish could carry."""
    return git(root, "ls-files"), git(root, "ls-files", "--others", "--exclude-standard")


def load_denylist(root: pathlib.Path) -> list[str] | None:
    path = root / DENYLIST
    if not path.is_file():
        return None
    return [line.strip() for line in path.read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.startswith("#")]


def scan(root: pathlib.Path = ROOT) -> tuple[list[str], list[str]]:
    """Return (findings, notes). Findings fail the check."""
    findings: list[str] = []
    notes: list[str] = []
    tracked, untracked = publishable(root)
    files = tracked + untracked
    brain_path = root / "brain.config.json"
    org = (json.loads(brain_path.read_text(encoding="utf-8")).get("org", "")
           if brain_path.is_file() else "")
    is_template = org.startswith("__")

    for rel in untracked:
        notes.append(f"untracked, would be staged by `git add -A`: {rel}")

    for rel in git(root, "ls-files", "-ci", "--exclude-standard"):
        findings.append(f"{rel}: tracked, although .gitignore excludes it "
                        "(remove it from the index: `git rm --cached`)")

    denylist = load_denylist(root)
    if denylist is None:
        notes.append(f"no {DENYLIST}: private names were not checked. Create "
                     "it locally (it is gitignored) with one term per line")
    for rel in files:
        path = root / rel
        if not path.is_file():
            continue
        suffix = path.suffix.lower()
        if suffix in STRAY_SUFFIXES or path.name.startswith(".env.") \
                and not path.name.endswith(".example"):
            findings.append(f"{rel}: a {suffix or 'environment'} file would be published")
            continue
        if is_template:
            if rel in INSTANCE_OWNED:
                findings.append(f"{rel}: instance-owned configuration in the template")
            for d in TRANSIENT_DIRS:
                if rel.startswith(d) and path.name not in TRANSIENT_ALLOWED:
                    findings.append(f"{rel}: content in a transient folder")
        if suffix not in TEXT_SUFFIXES:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for number, line in enumerate(text.splitlines(), 1):
            for pattern, what in PATTERNS:
                if pattern.search(line):
                    findings.append(f"{rel}:{number}: {what}")
            for email in EMAIL_RE.findall(line):
                if not EMAIL_ALLOWED.search(email) and "git@" not in email:
                    findings.append(f"{rel}:{number}: email address")
            lowered = line.lower()
            for term in denylist or []:
                if term.lower() in lowered:
                    # The term itself is private: report where, never what.
                    findings.append(f"{rel}:{number}: a term from {DENYLIST}")
    if is_template and org != "__ORG_NAME__":
        findings.append("brain.config.json: unexpected organization placeholder")
    return sorted(set(findings)), notes


def main() -> int:
    findings, notes = scan()
    for n in notes:
        print(f"note:  {n}")
    for f in findings:
        print(f"FOUND: {f}")
    if findings:
        print(f"\n{len(findings)} finding(s). Nothing was changed.")
        return 1
    print("\nRelease check OK: nothing instance-specific, personal or stray "
          "would be published.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
