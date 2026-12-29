"""Tests for the template's contracts: profiles, the proactive layer, the
executive configuration, the skill pack, the export, the release check, and an
end-to-end bootstrap. Standard library only: `make test`.

What a script can assert is asserted here. What depends on a model's behavior
is listed under "Tests" in each skill and run by a person against
`examples/executive-operations/`.
"""
from __future__ import annotations

import json
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import executive_config  # noqa: E402
import export_skill_pack  # noqa: E402
import init_brain  # noqa: E402
import proactive  # noqa: E402
import release_check  # noqa: E402
import sync_skills  # noqa: E402

PACK = ROOT / ".github" / "skill-packs" / "executive"
EXAMPLE = ROOT / "examples" / "executive-operations"
SECTIONS = ["Purpose", "Use cases", "Inputs", "Sources", "Procedure", "Output",
            "Permissions", "Failure behavior", "Restrictions", "Examples",
            "Tests", "Acceptance criteria"]
PROFILE_ROWS = ["Minimum adoption level", "Maturity", "Writes to",
                "Minimum requirements", "Optional sources", "Local runtime",
                "Chat interface", "Degraded mode", "Automation"]
PILOT = {"daily_brief", "prepare_meeting", "follow_up_tracker",
         "company_knowledge", "decision_brief"}
REQUESTED = PILOT | {"weekly_management_review", "strategic_radar",
                     "end_of_day_review", "triage_inbox", "digest_channels"}
REUSED = {"process_meeting", "record_decision", "update_domain_context"}
CATALOG = {"daily_brief", "email_digest", "communications_digest",
           "prepare_meeting", "follow_up_reminder", "meeting_knowledge_ingestion",
           "weekly_management_review", "strategic_radar",
           "knowledge_consolidation", "brain_health_check", "end_of_day_review",
           "monthly_business_review", "project_review", "source_review", "signal_digest"}
# Names that belong to one vendor. A generic skill names a kind of source.
VENDORS = re.compile(r"\b(slack|teams|gmail|outlook|google|microsoft|claude|"
                     r"chatgpt|openai|anthropic|notion|jira|salesforce)\b", re.I)
EXISTING_PROFILES = ["consulting", "delivery-oversight", "development", "team",
                     "engineering-management", "consulting-company",
                     "client-engagement", "org-layer"]


def read(path) -> dict:
    return json.loads(pathlib.Path(path).read_text(encoding="utf-8"))


def example_exec() -> dict:
    return read(EXAMPLE / executive_config.CONFIG_REL)


def example_pro() -> dict:
    return read(EXAMPLE / proactive.CONFIG_REL)


EXAMPLE_BRAIN = {"skill_packs": ["executive"]}


class Profiles(unittest.TestCase):
    def test_executive_profile_turns_its_modules_on(self):
        mods = init_brain.PROFILES["executive-management"]
        self.assertTrue(mods["10-management"])
        self.assertTrue(mods["proactive"])
        self.assertFalse(mods["14-people"], "people-as-entities is opt-in")
        self.assertEqual(init_brain.PROFILE_SKILL_PACKS["executive-management"],
                         ["executive"])

    def test_existing_profiles_are_unchanged(self):
        """Compatibility: no earlier profile gains a module or a skill pack."""
        self.assertTrue(set(EXISTING_PROFILES) <= set(init_brain.PROFILES))
        for name in EXISTING_PROFILES:
            mods = init_brain.PROFILES[name]
            self.assertFalse(mods["10-management"], name)
            self.assertFalse(mods["proactive"], name)
            self.assertNotIn(name, init_brain.PROFILE_SKILL_PACKS)
        self.assertEqual(init_brain.PROFILES["full"], {})

    def test_shipped_config_keeps_new_modules_off_and_lists_no_pack(self):
        cfg = read(ROOT / "brain.config.json")
        self.assertIs(cfg["modules"]["10-management"], False)
        self.assertIs(cfg["modules"]["proactive"], False)
        self.assertEqual(cfg["org"], "__ORG_NAME__")
        self.assertNotIn("skill_packs", cfg,
                         "a shipped knob is a merge conflict in every fork")

    def test_the_template_ships_no_instance_configuration(self):
        self.assertFalse((ROOT / proactive.CONFIG_REL).exists())
        self.assertFalse((ROOT / executive_config.CONFIG_REL).exists())


class ProactiveContract(unittest.TestCase):
    def errors(self, cfg, brain=EXAMPLE_BRAIN):
        return proactive.validate(cfg, EXAMPLE, brain)[0]

    def enable(self, cfg, ident="daily_brief", **over):
        """An automation enabled the right way; tests then break one thing."""
        cfg["proactivity_level"] = 2
        cfg["runtimes"].append({"id": "scheduler", "kind": "ai-interface",
                                "owner": "Administración", "approval": "DEC-003"})
        cfg["automations"][ident] = {"enabled": True, "runtime": "scheduler",
                                     "decision": "DEC-003",
                                     "manual_trial_runs_done": 3, **over}
        return cfg

    # --- the catalog -------------------------------------------------------
    def test_catalog_has_the_expected_automations_and_is_consistent(self):
        catalog = proactive.load_catalog()
        self.assertEqual(set(catalog), CATALOG)
        self.assertEqual(proactive.validate_catalog(catalog), [])

    def test_every_catalog_entry_declares_the_whole_contract(self):
        fields = {"description", "skill", "profiles", "default_trigger",
                  "sources_required", "sources_optional", "permissions",
                  "output", "retention_days", "dedup", "retry", "on_failure",
                  "budget", "approval", "min_level", "availability"}
        for ident, entry in proactive.load_catalog().items():
            self.assertTrue(fields <= set(entry), f"{ident}: {fields - set(entry)}")
        merged = proactive.effective(proactive.load_catalog(), example_pro())
        for ident, a in merged.items():
            for key in ("id", "enabled", "trigger", "runtime", "channel",
                        "recipients", "timezone"):
                self.assertIn(key, a, ident)

    def test_catalog_reuses_skills_and_ships_no_external_action(self):
        catalog = proactive.load_catalog()
        self.assertEqual(catalog["meeting_knowledge_ingestion"]["skill"], "process_meeting")
        self.assertEqual(catalog["email_digest"]["skill"], "triage_inbox")
        for ident, a in catalog.items():
            self.assertEqual(a["permissions"]["external_actions"], "none", ident)
        self.assertEqual(catalog["monthly_business_review"]["availability"], "planned")

    def test_all_four_trigger_modes_are_expressible(self):
        modes = {a["default_trigger"]["mode"] for a in proactive.load_catalog().values()}
        self.assertEqual(modes, set(proactive.TRIGGER_MODES))

    # --- defaults ----------------------------------------------------------
    def test_everything_is_disabled_and_read_only_by_default(self):
        for cfg in (read(ROOT / proactive.EXAMPLE_REL), example_pro()):
            merged = proactive.effective(proactive.load_catalog(), cfg)
            self.assertFalse(any(a["enabled"] for a in merged.values()))
            self.assertTrue(all(s["access"] == "read" for s in cfg["sources"]))
            self.assertEqual(cfg["external_actions"]["mode"], "draft-only")
            self.assertEqual([r["kind"] for r in cfg["runtimes"]], ["manual"])
            self.assertFalse(cfg["notifications"]["escalation"]["enabled"])

    def test_shipped_example_and_synthetic_instance_are_valid(self):
        errors, debt = proactive.validate(read(ROOT / proactive.EXAMPLE_REL), ROOT, {})
        self.assertEqual(errors, [])
        self.assertTrue(debt, "the example ships _PENDING_ on purpose")
        self.assertEqual(self.errors(example_pro()), [])

    # --- sources -----------------------------------------------------------
    def test_write_access_needs_an_accepted_decision(self):
        cfg = example_pro()
        cfg["sources"][0].update(access="write-approved", approval="")
        self.assertTrue(any("write access" in e for e in self.errors(cfg)))
        cfg["sources"][0]["approval"] = "DEC-999"      # cited, does not exist
        self.assertTrue(any("DEC-999" in e for e in self.errors(cfg)))
        cfg["sources"][0]["approval"] = "DEC-005"      # exists, still PENDING
        self.assertTrue(any("not ACCEPTED" in e for e in self.errors(cfg)))
        cfg["sources"][0]["approval"] = "DEC-003"
        self.assertEqual(self.errors(cfg), [])

    def test_ui_automation_needs_a_decision(self):
        cfg = example_pro()
        cfg["sources"][0].update(interface="ui-automation", approval="")
        self.assertTrue(any("UI automation" in e for e in self.errors(cfg)))

    def test_a_live_source_needs_an_owner_and_a_verification_date(self):
        cfg = example_pro()
        cfg["sources"][0].update(owner="_PENDING_", verified="")
        errs = self.errors(cfg)
        self.assertTrue(any("owner" in e for e in errs))
        self.assertTrue(any("verified" in e for e in errs))

    def test_credentials_are_rejected_and_references_allowed(self):
        cfg = example_pro()
        cfg["sources"][0]["api_key"] = "anything"
        self.assertTrue(any("secret-shaped key" in e for e in self.errors(cfg)))
        cfg = example_pro()
        cfg["sources"][0]["notes"] = "sk-" + "a" * 24
        self.assertTrue(any("credential" in e for e in self.errors(cfg)))
        cfg = example_pro()
        cfg["sources"][0]["credential_ref"] = "vault: connectors/calendar"
        self.assertEqual(self.errors(cfg), [])

    # --- automations -------------------------------------------------------
    def test_a_correctly_enabled_automation_passes(self):
        self.assertEqual(self.errors(self.enable(example_pro())), [])

    def test_an_unattended_run_needs_level_decision_runtime_and_trials(self):
        base = lambda: self.enable(example_pro())   # noqa: E731
        cfg = base(); cfg["proactivity_level"] = 1
        self.assertTrue(any("proactivity_level >= 2" in e for e in self.errors(cfg)))
        cfg = base(); cfg["automations"]["daily_brief"]["decision"] = ""
        self.assertTrue(any("needs `approval`" in e for e in self.errors(cfg)))
        cfg = base(); cfg["automations"]["daily_brief"]["manual_trial_runs_done"] = 2
        self.assertTrue(any("useful manual runs" in e for e in self.errors(cfg)))
        cfg = base(); cfg["automations"]["daily_brief"]["runtime"] = "manual"
        self.assertTrue(any("runtime other than `manual`" in e for e in self.errors(cfg)))
        cfg = base(); cfg["automations"]["daily_brief"]["runtime"] = "nope"
        self.assertTrue(any("not declared" in e for e in self.errors(cfg)))
        cfg = base(); cfg["timezone"] = "_PENDING_"
        self.assertTrue(any("timezone" in e for e in self.errors(cfg)))

    def test_a_runtime_that_runs_unattended_needs_a_decision_and_an_owner(self):
        cfg = example_pro()
        cfg["runtimes"].append({"id": "cron", "kind": "os-scheduler"})
        errs = self.errors(cfg)
        self.assertTrue(any("runtime `cron`" in e and "approval" in e for e in errs))
        self.assertTrue(any("runtime `cron`" in e and "owner" in e for e in errs))

    def test_event_and_conditional_triggers_need_level_four(self):
        cfg = self.enable(example_pro(), "prepare_meeting")
        self.assertTrue(any("proactivity_level >= 4" in e for e in self.errors(cfg)))
        cfg["proactivity_level"] = 4
        self.assertEqual(self.errors(cfg), [])
        cfg = self.enable(example_pro(), "follow_up_reminder")
        self.assertTrue(any("conditional" in e for e in self.errors(cfg)))

    def test_a_required_source_must_be_connected(self):
        cfg = self.enable(example_pro(), "communications_digest")
        self.assertTrue(any("kind chat" in e for e in self.errors(cfg)))

    def test_planned_and_manual_only_automations_cannot_run_unattended(self):
        cfg = self.enable(example_pro(), "monthly_business_review")
        self.assertTrue(any("cannot be enabled yet" in e for e in self.errors(cfg)))
        cfg = self.enable(example_pro(), "end_of_day_review",
                          trigger={"mode": "scheduled", "schedule": {"time": "18:00"}})
        cfg["proactivity_level"] = 3
        self.assertTrue(any("cannot run unattended" in e for e in self.errors(cfg)))

    def test_an_automation_needs_its_skill_pack(self):
        cfg = self.enable(example_pro())
        self.assertTrue(any("skill pack" in e for e in self.errors(cfg, brain={})))

    def test_unknown_automation_is_rejected(self):
        cfg = example_pro()
        cfg["automations"]["do_everything"] = {"enabled": True}
        self.assertTrue(any("not in the catalog" in e for e in self.errors(cfg)))

    def test_an_override_cannot_skip_a_gate_the_catalog_sets(self):
        cases = (
            ("daily_brief", {"approval": {"manual_trial_runs": 0},
                             "manual_trial_runs_done": 0},
             ("`approval` is set by the catalog", "useful manual runs")),
            ("email_digest", {"sources_required": []},
             ("`sources_required` is set by the catalog",)),
            ("end_of_day_review", {"automatable": True,
                                   "trigger": {"mode": "scheduled",
                                               "schedule": {"time": "18:00"}}},
             ("`automatable` is set by the catalog", "cannot run unattended")),
            ("daily_brief", {"permissions": {"canonical_changes": "any"}},
             ("`permissions.canonical_changes`",)),
        )
        for ident, over, expected in cases:
            with self.subTest(automation=ident, override=sorted(over)):
                cfg = self.enable(example_pro(), ident, **over)
                cfg["proactivity_level"] = 3
                errs = self.errors(cfg)
                for text in expected:
                    self.assertTrue(any(text in e for e in errs), (text, errs))
        # And the ignored value never reaches the merged contract.
        merged = proactive.effective(proactive.load_catalog(), self.enable(
            example_pro(), "email_digest", sources_required=[],
            permissions={"writes": ["/"]}))
        self.assertEqual(merged["email_digest"]["sources_required"], ["mail"])
        self.assertNotIn("/", merged["email_digest"]["permissions"]["writes"])

    def test_acting_externally_needs_level_five_and_the_approved_mode(self):
        cfg = self.enable(example_pro(), permissions={"external_actions": "approved-per-action"})
        errs = self.errors(cfg)
        self.assertTrue(any("proactivity_level 5" in e for e in errs))
        self.assertTrue(any("approved-per-action" in e for e in errs))

    # --- delivery and notifications ---------------------------------------
    def test_delivery_outside_the_session_needs_a_decision_and_recipients(self):
        cfg = example_pro()
        cfg["channels"].append({"id": "email", "kind": "email"})
        errs = self.errors(cfg)
        self.assertTrue(any("sends outside the session" in e for e in errs))
        self.assertTrue(any("authorized_recipients" in e for e in errs))
        cfg["channels"][-1].update(approval="DEC-003",
                                   authorized_recipients=["gerencia"])
        self.assertEqual(self.errors(cfg), [])
        cfg = self.enable(cfg, channel="email", recipients=["someone-else"])
        self.assertTrue(any("not authorized" in e for e in self.errors(cfg)))

    def test_escalation_needs_a_decision(self):
        cfg = example_pro()
        cfg["notifications"]["escalation"]["enabled"] = True
        self.assertTrue(any("escalation" in e for e in self.errors(cfg)))

    def test_external_actions_mode_needs_level_four_and_a_decision(self):
        cfg = example_pro()
        cfg["external_actions"] = {"mode": "approved-per-action", "approval": ""}
        self.assertGreaterEqual(len(self.errors(cfg)), 2)

    def test_vocabularies_are_enforced(self):
        cfg = example_pro()
        cfg["sources"][0]["kind"] = "telepathy"
        cfg["proactivity_level"] = 6
        cfg["policies"]["ai"] = "nope.md"
        errs = self.errors(cfg)
        self.assertTrue(any("`kind`" in e for e in errs))
        self.assertTrue(any("proactivity_level" in e for e in errs))
        self.assertTrue(any("nope.md" in e for e in errs))

    # --- plan and manual run ----------------------------------------------
    def test_plan_is_a_dry_run_and_reports_degraded_sources(self):
        lines, facts = proactive.plan("daily_brief", example_pro(), EXAMPLE, EXAMPLE_BRAIN)
        self.assertTrue(facts["ready"])
        self.assertEqual(facts["degraded"], ["chat"])
        self.assertIn("Hand this to the assistant", "\n".join(lines))
        self.assertFalse((EXAMPLE / proactive.STATE_REL).exists(), "plan writes nothing")

    def test_plan_blocks_on_a_missing_required_source_or_a_planned_entry(self):
        _, facts = proactive.plan("communications_digest", example_pro(), EXAMPLE, EXAMPLE_BRAIN)
        self.assertFalse(facts["ready"])
        _, facts = proactive.plan("monthly_business_review", example_pro(), EXAMPLE, EXAMPLE_BRAIN)
        self.assertFalse(facts["ready"])
        with self.assertRaises(KeyError):
            proactive.plan("nope", example_pro(), EXAMPLE, EXAMPLE_BRAIN)

    def test_a_run_record_holds_no_content(self):
        with tempfile.TemporaryDirectory() as tmp:
            _, facts = proactive.plan("daily_brief", example_pro(), EXAMPLE, EXAMPLE_BRAIN)
            path = proactive.record_run(pathlib.Path(tmp), facts)
            line = json.loads(path.read_text().splitlines()[0])
            self.assertEqual(set(line), {"at", "automation", "trigger", "runtime",
                                         "outcome", "degraded", "sources"})
            self.assertEqual(line["trigger"], "on-demand")


class ExecutiveConfig(unittest.TestCase):
    def errors(self, cfg, pro=None):
        return executive_config.validate(cfg, EXAMPLE, pro or example_pro())[0]

    def test_shipped_example_and_synthetic_instance_are_valid(self):
        errors, debt = executive_config.validate(
            read(ROOT / executive_config.EXAMPLE_REL), ROOT,
            read(ROOT / proactive.EXAMPLE_REL))
        self.assertEqual(errors, [])
        self.assertTrue(debt)
        self.assertEqual(self.errors(example_exec()), [])

    def test_the_access_contract_lives_in_one_file_only(self):
        for key in executive_config.MOVED:
            self.assertNotIn(key, example_exec())
            cfg = example_exec()
            cfg[key] = {}
            self.assertTrue(any("belongs in" in e for e in self.errors(cfg)), key)

    def test_native_mode_cannot_use_components_of_its_own(self):
        pro = example_pro()
        erp = next(s for s in pro["sources"] if s["id"] == "erp")
        erp.update(status="connected", owner="Administración", verified="2026-11-10")
        cfg = example_exec()
        self.assertTrue(any("must be `managed`" in e for e in self.errors(cfg, pro)))
        cfg["execution_mode"] = "managed"
        self.assertEqual(self.errors(cfg, pro), [])

    def test_enterprise_system_below_level_three_is_debt_not_error(self):
        pro = example_pro()
        crm = next(s for s in pro["sources"] if s["id"] == "crm")
        crm.update(status="connected", owner="Comercial", verified="2026-11-10")
        errors, debt = executive_config.validate(example_exec(), EXAMPLE, pro)
        self.assertEqual(errors, [])
        self.assertTrue(any("level 3" in d for d in debt))

    def test_vocabularies_and_references_are_enforced(self):
        cfg = example_exec()
        cfg.update(adoption_level=6, execution_mode="hybrid")
        cfg["knowledge"]["priorities"] = "10-management/nope.md"
        errs = self.errors(cfg)
        self.assertTrue(any("adoption_level" in e for e in errs))
        self.assertTrue(any("execution_mode" in e for e in errs))
        self.assertTrue(any("nope.md" in e for e in errs))


class SkillPack(unittest.TestCase):
    def skills(self):
        return {p.stem: p.read_text(encoding="utf-8")
                for p in PACK.glob("*.md") if p.name != "README.md"}

    def test_the_requested_skills_exist_without_duplicating_lifecycle_ones(self):
        self.assertEqual(set(self.skills()), REQUESTED)
        lifecycle = {p.stem for p in (ROOT / ".github" / "skills").glob("*.md")}
        self.assertTrue(REUSED <= lifecycle)
        self.assertFalse(REQUESTED & lifecycle, "a pack skill shadows a lifecycle one")

    def test_every_skill_carries_the_mandatory_sections_in_order(self):
        for name, text in self.skills().items():
            prose = re.sub(r"^```.*?^```", "", text, flags=re.S | re.M)
            self.assertEqual(re.findall(r"^## (.+)$", prose, re.M), SECTIONS, name)

    def test_every_skill_declares_its_operating_profile(self):
        """Requirements, optional sources, runtime, chat use, degraded mode,
        automation: stated before any procedure."""
        for name, text in self.skills().items():
            header = text.split("## Purpose")[0]
            for row in PROFILE_ROWS:
                self.assertRegex(header, rf"(?m)^\| {row} \| \S", f"{name}: {row}")
            self.assertRegex(header, r"\| Local runtime \| Not needed", name)
            self.assertIn(".github/skill-packs/executive/README.md", text, name)

    def test_automation_rows_name_real_catalog_entries(self):
        catalog = proactive.load_catalog()
        for name, text in self.skills().items():
            row = re.search(r"^\| Automation \| (.+) \|$", text, re.M).group(1)
            for ident in re.findall(r"Catalog entry `([a-z_]+)`", row):
                self.assertIn(ident, catalog, name)
                self.assertEqual(catalog[ident]["skill"], name)

    def test_frontmatter_is_portable(self):
        """Only `name` and `description`: other keys are rejected on upload."""
        for name, text in self.skills().items():
            fm = re.match(r"^---\n(.*?)\n---\n", text, re.S).group(1)
            keys = re.findall(r"^([A-Za-z_][\w-]*):", fm, re.M)
            self.assertEqual(keys, ["name", "description"], name)
            self.assertIn(f"name: {name}\n", fm + "\n")
            description = re.search(r"^description:\s*(.+)$", fm, re.M).group(1)
            self.assertLessEqual(len(description), 1024, name)
            self.assertNotIn(": ", description, f"{name}: breaks strict YAML")

    def test_the_mvp_is_the_five_pilot_skills(self):
        mvp = {n for n, t in self.skills().items() if "| Maturity | MVP" in t}
        self.assertEqual(mvp, PILOT)
        self.assertEqual(set(export_skill_pack.PILOT["executive"]), PILOT)

    def test_skills_are_vendor_neutral_and_organization_neutral(self):
        for name, text in self.skills().items():
            self.assertIsNone(VENDORS.search(text), f"{name}: {VENDORS.search(text)}")
            self.assertNotRegex(name, VENDORS)
        self.assertIsNone(VENDORS.search((PACK / "README.md").read_text()))

    def test_skills_use_no_relative_links(self):
        """A skill is copied into four projections and exported: a relative
        link resolves in none of them."""
        for name, text in self.skills().items():
            self.assertNotRegex(text, r"\]\((?!https?://)[^)]+\)", name)

    def test_pack_is_projected_only_when_requested(self):
        found, unknown = sync_skills.pack_skills(["executive"])
        self.assertEqual({p.stem for _, p in found}, REQUESTED)
        self.assertEqual(unknown, [])
        self.assertEqual(sync_skills.pack_skills([]), ([], []))
        self.assertEqual(sync_skills.pack_skills(["nope"]), ([], ["nope"]))


class Export(unittest.TestCase):
    def export(self, **kw):
        tmp = pathlib.Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        return tmp, export_skill_pack.export("executive", tmp, **kw)

    def test_full_export_is_spec_conformant(self):
        out, written = self.export()
        zips = [w for w in written if w.endswith(".zip")]
        self.assertEqual(len(zips), len(REQUESTED | REUSED))
        for name in zips:
            skill = name[:-4]
            self.assertRegex(skill, r"^[a-z0-9]+(-[a-z0-9]+)*$")
            self.assertLessEqual(len(skill), 64)
            with zipfile.ZipFile(out / name) as z:
                self.assertEqual(sorted(z.namelist()),
                                 [f"{skill}/CONTRACT.md", f"{skill}/SKILL.md"])
                head = z.read(f"{skill}/SKILL.md").decode()
                fm = re.match(r"^---\n(.*?)\n---\n", head, re.S).group(1)
                self.assertEqual(re.findall(r"^([\w-]+):", fm, re.M),
                                 ["name", "description"])
                self.assertIn(f"name: {skill}\n", fm + "\n")

    def test_pilot_set_is_exactly_the_five_and_single_skill_is_one(self):
        out, written = self.export(which="pilot")
        self.assertEqual({w[:-4].replace("-", "_") for w in written if w.endswith(".zip")},
                         PILOT)
        manifest = read(out / "MANIFEST.json")
        self.assertEqual(manifest["set"], "pilot")
        decision = next(s for s in manifest["skills"] if s["skill"] == "decision-brief")
        self.assertIn("record-decision", decision["refers_to_skills_not_in_this_export"])
        out, written = self.export(skill="daily-brief")
        self.assertEqual([w for w in written if w.endswith(".zip")], ["daily-brief.zip"])
        with self.assertRaises(export_skill_pack.ExportError):
            export_skill_pack.export("executive", out, skill="nope")

    def test_root_layout_puts_skill_md_at_the_zip_root(self):
        out, _ = self.export(layout="root", skill="daily_brief")
        with zipfile.ZipFile(out / "daily-brief.zip") as z:
            self.assertIn("SKILL.md", z.namelist())

    def test_export_is_reproducible(self):
        a, _ = self.export(which="pilot")
        b, _ = self.export(which="pilot")
        for f in sorted(p.name for p in a.iterdir()):
            self.assertEqual((a / f).read_bytes(), (b / f).read_bytes(), f)

    def test_export_carries_no_client_configuration_by_default(self):
        out, written = self.export()
        self.assertFalse((out / "client-profile").exists())
        self.assertFalse(read(out / "MANIFEST.json")["contains_client_configuration"])
        self.assertFalse(any(p.suffix not in (".zip", ".json") for p in out.iterdir()))

    def test_exported_content_has_no_paths_links_secrets_or_private_names(self):
        out, written = self.export()
        relative_link = re.compile(r"\]\((?!https?://|#)[^)]+\)")
        for name in (w for w in written if w.endswith(".zip")):
            with zipfile.ZipFile(out / name) as z:
                for member in z.namelist():
                    text = z.read(member).decode()
                    self.assertNotRegex(text, r"/Users/|/home/\w", member)
                    self.assertIsNone(relative_link.search(text), f"{name}:{member}")
                    self.assertNotRegex(text, r"sk-[A-Za-z0-9]{20,}", member)
                    self.assertNotIn("TeleCampo", text, member)

    def test_export_refuses_to_leak(self):
        with self.assertRaises(export_skill_pack.ExportError):
            export_skill_pack.check_leaks("x", "see [the log](../notes/x.md)", [])
        with self.assertRaises(export_skill_pack.ExportError):
            export_skill_pack.check_leaks("x", "open /Us" + "ers/someone/brain", [])
        with self.assertRaises(export_skill_pack.ExportError):
            export_skill_pack.check_leaks("x", "as agreed with Acme Rural", ["Acme Rural"])

    def test_profile_rendering_lists_only_connected_sources(self):
        text = export_skill_pack.render_profile(example_exec(), example_pro(), "Demo")
        self.assertIn("- calendar (calendar, read)", text)
        self.assertNotIn("- crm (", text, "a planned source is not readable")
        self.assertIn("Mode: draft-only", text)


class Example(unittest.TestCase):
    def test_example_outputs_cite_only_ids_that_exist(self):
        """The rule the skills carry, applied to the demo itself."""
        defined = set()
        for md in EXAMPLE.rglob("*.md"):
            if "outputs" not in md.parts:
                defined |= set(re.findall(r"\b(?:DEC|ACT|OBJ|KPI)-\d+\b",
                                          md.read_text(encoding="utf-8")))
        defined.add("ACT-010")  # proposed, then recorded, during the example week
        for md in (EXAMPLE / "outputs").glob("*.md"):
            cited = set(re.findall(r"\b(?:DEC|ACT|OBJ|KPI)-\d+\b",
                                   md.read_text(encoding="utf-8")))
            self.assertEqual(cited - defined, set(), md.name)

    def test_the_example_demonstrates_every_promised_capability(self):
        outputs = " ".join(p.name for p in (EXAMPLE / "outputs").glob("*.md"))
        for needle in ("daily-brief", "meeting-prep", "follow-up",
                       "company-knowledge", "decision-brief", "weekly-review"):
            self.assertIn(needle, outputs)
        self.assertTrue((EXAMPLE / "DEMO.md").is_file())
        self.assertTrue((EXAMPLE / "source-onboarding.md").is_file())

    def test_every_skill_example_file_exists(self):
        for p in PACK.glob("*.md"):
            for ref in re.findall(r"`(examples/executive-operations/[^`]+\.md)`",
                                  p.read_text(encoding="utf-8")):
                self.assertTrue((ROOT / ref).is_file(), f"{p.name}: {ref}")

    def test_the_example_is_marked_synthetic_everywhere(self):
        self.assertIn("entirely fictional", (EXAMPLE / "README.md").read_text())
        for src in example_pro()["sources"]:
            self.assertIn("(demo)", src["system"], src["id"])


class ReleaseCheck(unittest.TestCase):
    def repo(self, files: dict[str, str]) -> pathlib.Path:
        tmp = pathlib.Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        subprocess.run(["git", "init", "-q"], cwd=tmp, check=True)
        (tmp / "brain.config.json").write_text('{"org": "__ORG_NAME__"}')
        (tmp / ".gitignore").write_text(".release-denylist\nignored/\n")
        for rel, text in files.items():
            (tmp / rel).parent.mkdir(parents=True, exist_ok=True)
            (tmp / rel).write_text(text)
        return tmp

    def test_a_clean_tree_passes(self):
        findings, _ = release_check.scan(self.repo({"README.md": "# Brain\n"}))
        self.assertEqual(findings, [])

    def test_stray_documents_paths_addresses_and_tokens_are_found(self):
        root = self.repo({
            "report.docx": "binary",
            "notes.md": "clone into /Us" + "ers/someone/work/\n"
                        "host at 192." + "168.1.20 and nas.lo" + "cal\n"
                        "write to someone@gma" + "il.com, not jane@acme.com\n",
            "10-management/briefs/daily/2026-01-01.md": "a brief",
            "proactive/proactive.config.json": "{}",
        })
        text = "\n".join(release_check.scan(root)[0])
        for needle in ("report.docx", "absolute path", "private IP", "internal hostname",
                       "email address", "transient folder", "instance-owned"):
            self.assertIn(needle, text)
        self.assertEqual(text.count("email address"), 1, "the documentation address is allowed")

    def test_the_private_denylist_reports_where_never_what(self):
        root = self.repo({"doc.md": "as we did for Proyecto Secreto\n",
                          ".release-denylist": "proyecto secreto\n"})
        findings, _ = release_check.scan(root)
        self.assertEqual(findings, ["doc.md:1: a term from .release-denylist"])

    def test_ignored_files_are_never_read(self):
        root = self.repo({"ignored/private.md": "192." + "168.0.1\n"})
        self.assertEqual(release_check.scan(root)[0], [])

    def test_a_canvas_file_name_is_not_a_hostname(self):
        root = self.repo({"maps/README.md": "use `maps/view-alex.local.canvas`\n"})
        self.assertEqual(release_check.scan(root)[0], [])


class EndToEnd(unittest.TestCase):
    """Bootstrap a clean copy for a fictitious organization and run the gate.

    The copy sits alone in a temporary directory: no sibling harness, none of
    the owner's other repositories. Whatever passes here does not depend on
    them.
    """

    IGNORE = staticmethod(shutil.ignore_patterns(
        ".git", ".claude", ".codex", ".agents", ".opencode", "_to_delete",
        "node_modules", "__pycache__", "dist", "*.docx", ".DS_Store",
        ".release-denylist"))
    ORG = "Ferretería Los Álamos Demo"

    def instantiate(self, profile: str) -> pathlib.Path:
        tmp = pathlib.Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        copy_root = tmp / "brain"
        shutil.copytree(ROOT, copy_root, ignore=self.IGNORE)
        run = self.script(copy_root, "init_brain.py", "--org", self.ORG,
                          "--profile", profile)
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        return copy_root

    def script(self, root, name, *args):
        return subprocess.run([sys.executable, f"scripts/{name}", *args],
                              cwd=root, capture_output=True, text=True)

    def test_executive_instance_bootstraps_and_passes_the_gate(self):
        root = self.instantiate("executive-management")
        cfg = read(root / "brain.config.json")
        self.assertEqual(cfg["org"], self.ORG)
        self.assertTrue(cfg["modules"]["10-management"] and cfg["modules"]["proactive"])
        self.assertEqual(cfg["skill_packs"], ["executive"])
        self.assertEqual(read(root / executive_config.CONFIG_REL)["principal"]["language"], "en")
        self.assertTrue((root / proactive.CONFIG_REL).is_file())
        result = self.script(root, "validate_structure.py")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("Configuration debt", result.stdout)

        # No sibling harness here: the sync must still work, and say so.
        sync = self.script(root, "sync_skills.py")
        self.assertEqual(sync.returncode, 0, sync.stdout + sync.stderr)
        self.assertIn("harness source not found", sync.stdout)
        self.assertTrue((root / ".claude/skills/daily_brief/SKILL.md").is_file())
        self.assertTrue((root / ".claude/skills/process_meeting/SKILL.md").is_file())
        self.assertIn("Skill pack `executive`", (root / "OPENCODE.md").read_text())
        self.assertEqual(self.script(root, "validate_structure.py").returncode, 0)

        # Navigation: the reader's door points at the command center.
        home = (root / "Home.md").read_text()
        self.assertIn(self.ORG, home)
        self.assertIn("10-management/command-center.md", home)
        self.assertNotIn("05-requirements/", home, "pruned: off for this profile")

        # The pack is usable: an on-demand run is ready, degraded, unattended off.
        listing = self.script(root, "proactive.py", "list")
        self.assertIn("Skills on demand", listing.stdout)
        self.assertNotRegex(listing.stdout, r"(?m)^\w+\s+\S+\s+yes\b")
        plan = self.script(root, "proactive.py", "plan", "daily_brief")
        self.assertEqual(plan.returncode, 0, plan.stdout)
        self.assertIn("READY for a manual run, degraded", plan.stdout)
        self.assertFalse((root / proactive.STATE_REL / "runs.jsonl").exists())
        self.assertEqual(self.script(root, "proactive.py", "run", "daily_brief").returncode, 0)
        self.assertTrue((root / proactive.STATE_REL / "runs.jsonl").is_file())

        # Export works from the instance and stays generic.
        out = root / "dist" / "pilot"
        export = self.script(root, "export_skill_pack.py", "--set", "pilot", "--out", str(out))
        self.assertEqual(export.returncode, 0, export.stdout + export.stderr)
        self.assertEqual(len(list(out.glob("*.zip"))), 5)
        self.assertFalse((out / "client-profile").exists())

    def test_a_new_instance_carries_nothing_of_another_organization(self):
        root = self.instantiate("executive-management")
        machine = re.compile(r"(/Us" + r"ers/|/ho" + r"me/)\w+/")
        for path in root.rglob("*"):
            if not path.is_file() or path.suffix not in (".md", ".json", ".canvas"):
                continue
            if "examples" in path.parts or "superpowers" in path.parts:
                continue
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("__ORG_NAME__", text.replace("`__ORG_NAME__`", "")
                             if path.name == "CHANGELOG.md" or "docs" in path.parts
                             or path.name == "release_check.py" else text, path)
            self.assertIsNone(machine.search(text), path)
            self.assertNotIn("TeleCampo", text, path)
        pro = read(root / proactive.CONFIG_REL)
        self.assertTrue(all(s["status"] == "planned" for s in pro["sources"]))
        self.assertTrue(all(s["system"] == "_PENDING_" for s in pro["sources"]))
        self.assertEqual(pro["automations"], {})

    def test_init_never_overwrites_instance_configuration(self):
        root = self.instantiate("executive-management")
        for rel, key in ((executive_config.CONFIG_REL, "adoption_level"),
                         (proactive.CONFIG_REL, "proactivity_level")):
            cfg = read(root / rel)
            cfg[key] = 3
            (root / rel).write_text(json.dumps(cfg))
        self.script(root, "init_brain.py", "--org", self.ORG,
                    "--profile", "executive-management")
        self.assertEqual(read(root / executive_config.CONFIG_REL)["adoption_level"], 3)
        self.assertEqual(read(root / proactive.CONFIG_REL)["proactivity_level"], 3)

    def test_an_unauthorized_write_or_schedule_fails_the_gate(self):
        root = self.instantiate("executive-management")
        path = root / proactive.CONFIG_REL
        cfg = read(path)
        cfg["sources"][0]["access"] = "write-approved"
        path.write_text(json.dumps(cfg))
        result = self.script(root, "validate_structure.py")
        self.assertEqual(result.returncode, 1)
        self.assertIn("write access", result.stdout)

        cfg["sources"][0]["access"] = "read"
        cfg["automations"] = {"daily_brief": {"enabled": True}}
        path.write_text(json.dumps(cfg))
        result = self.script(root, "validate_structure.py")
        self.assertEqual(result.returncode, 1)
        self.assertIn("automation `daily_brief`", result.stdout)

    def test_a_stray_document_at_the_root_fails_the_gate(self):
        root = self.instantiate("team")
        (root / "report.docx").write_bytes(b"x")
        result = self.script(root, "validate_structure.py")
        self.assertEqual(result.returncode, 1)
        self.assertIn("report.docx", result.stdout)

    def test_every_earlier_profile_still_bootstraps_clean(self):
        for profile in EXISTING_PROFILES + ["full"]:
            with self.subTest(profile=profile):
                root = self.instantiate(profile)
                cfg = read(root / "brain.config.json")
                self.assertFalse(cfg["modules"]["10-management"])
                self.assertFalse(cfg["modules"]["proactive"])
                self.assertNotIn("skill_packs", cfg)
                self.assertFalse((root / executive_config.CONFIG_REL).exists())
                self.assertFalse((root / proactive.CONFIG_REL).exists())
                result = self.script(root, "validate_structure.py")
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.script(root, "sync_skills.py")
                self.assertFalse((root / ".claude/skills/daily_brief").exists())

    def test_any_profile_can_opt_into_the_proactive_layer(self):
        root = self.instantiate("team")
        cfg = read(root / "brain.config.json")
        cfg["modules"]["proactive"] = True
        (root / "brain.config.json").write_text(json.dumps(cfg))
        result = self.script(root, "validate_structure.py")
        self.assertEqual(result.returncode, 1)
        self.assertIn("make proactive-init", result.stdout)
        shutil.copy(root / proactive.EXAMPLE_REL, root / proactive.CONFIG_REL)
        result = self.script(root, "validate_structure.py")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        plan = self.script(root, "proactive.py", "plan", "brain_health_check")
        self.assertIn("READY for a manual run", plan.stdout)
        self.assertIn("make validate", plan.stdout)


if __name__ == "__main__":
    unittest.main()
