import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from brain_workers import Workers, Blocked

MONDAY = datetime(2026, 12, 28, 11, 0, tzinfo=timezone.utc)
SCHEDULE = {"enabled": True, "days": ["mon"], "time": "08:00"}


class WorkerTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / "brain.config.json").write_text('{"modules":{"proactive":true,"03-work":true}}')
        (self.root / "proactive").mkdir()
        shutil.copy(ROOT / "proactive/automation-catalog.json", self.root / "proactive")
        self.cfg = json.loads((ROOT / "proactive/proactive.config.example.json").read_text())
        self.cfg.update(proactivity_level=2, timezone="America/Argentina/Salta", policies={})
        self.cfg["runtimes"].append(dict(id="brain-web", kind="persistent-agent",
                                         approval="DEC-001", owner="Test"))
        self.cfg["automations"]["project_review"] = dict(
            enabled=True, runtime="brain-web", decision="DEC-002",
            manual_trial_runs_done=3, channel="brain")
        self.policy = self.root / "proactive/proactive.config.json"
        self.policy.write_text(json.dumps(self.cfg))
        self.log = self.root / "06-decisions/decision-log.md"
        self.log.parent.mkdir()
        self.log.write_text("## DEC-001\n| **Status** | ACCEPTED |\n"
                            "## DEC-002\n| **Status** | ACCEPTED |\n")
        mock = patch("brain_runtime.snapshot", return_value={"markdown": "PENDING VALIDATION"})
        mock.start()
        self.addCleanup(mock.stop)
        self.worker = self.restart()

    def restart(self):
        return Workers(self.root, "demo", "f" * 40, None, self.root / "state")

    def test_timezone_pause_restart_and_dedup(self):
        self.worker.tick(MONDAY)
        self.assertEqual(self.worker.status()["runs"], [])
        self.worker.configure("project_review", SCHEDULE)
        self.worker.tick(MONDAY.replace(hour=8))
        self.assertFalse(self.worker.status()["runs"])
        self.worker.tick(MONDAY)
        worker = self.restart()
        worker.tick(MONDAY)
        run, = worker.status()["runs"]
        self.assertTrue(run["ok"] and run["automatic"])
        self.assertIn("Pendientes: 1", run["message"])
        worker.configure("project_review", {"enabled": False})
        worker.tick(MONDAY.replace(year=2027, month=1, day=4))
        self.assertEqual(worker.status()["runs"], [run])

    def test_revocation_blocks_dispatch(self):
        self.worker.configure("project_review", SCHEDULE)
        accepted = self.log.read_text()
        self.log.write_text(accepted.replace("ACCEPTED", "REVOKED"))
        self.worker.tick(MONDAY)
        self.log.write_text(accepted)
        restarted = self.restart()
        restarted.tick(MONDAY)
        run, = restarted.status()["runs"]
        self.assertFalse(run["ok"])
        self.assertIn("pausada", run["message"])
        self.assertIn("aprobación", run["message"])
        self.assertFalse(restarted.status()["jobs"]["project_review"]["active"])

    def test_temporary_policy_errors_do_not_erase_schedule(self):
        self.worker.configure("project_review", SCHEDULE)
        for broken in ("{", json.dumps(dict(self.cfg, sources=[{"kind": "invalid"}]))):
            self.policy.write_text(broken)
            worker = self.restart()
            worker.tick(MONDAY)
            worker.tick(MONDAY)
            self.assertTrue(worker.status()["jobs"]["project_review"]["retrying"])
            self.assertTrue(worker.state["settings"]["project_review"]["enabled"])
            self.assertFalse(worker.state["claims"])
        self.assertEqual(len(worker.status()["runs"]), 2)
        self.policy.write_text(json.dumps(self.cfg))
        worker = self.restart()
        worker.tick(MONDAY)
        self.assertTrue(worker.status()["runs"][0]["ok"])

    def test_digest_defaults_to_all_seven_days(self):
        catalog = json.loads((self.root / "proactive/automation-catalog.json").read_text())
        schedule = catalog["automations"]["signal_digest"]["default_trigger"]["schedule"]
        self.assertEqual(schedule["days"], "mon tue wed thu fri sat sun".split())

    def test_validation(self):
        for data in [dict(SCHEDULE, days=[]), dict(SCHEDULE, time="25:15"),
                     dict(SCHEDULE, command="whoami")]:
            with self.assertRaises(Blocked):
                self.worker.configure("project_review", data)
        with self.assertRaises(Blocked):
            self.worker.configure("source_review", SCHEDULE)
        with self.assertRaises(Blocked):
            self.worker.execute("unknown", MONDAY)
        self.cfg["automations"]["project_review"]["manual_trial_runs_done"] = 2
        self.policy.write_text(json.dumps(self.cfg))
        with self.assertRaises(Blocked):
            self.worker.configure("project_review", SCHEDULE)

    def test_sources_and_digest(self):
        self.assertTrue(self.worker.execute("source_review", MONDAY)["ok"])
        self.assertFalse(self.worker.execute("signal_digest", MONDAY)["ok"])
        with patch.object(self.worker, "check_source"), patch("brain_runtime.connect") as connect:
            db = connect.return_value.__enter__.return_value
            db.execute.return_value.fetchone.return_value = (8, 3)
            result = self.worker.execute("signal_digest", MONDAY)
            self.assertIn("Señales en 24 h: 8", result["message"])
            connect.assert_called_once_with(reader=True)

    @unittest.skipUnless(os.getenv("BRAIN_TEST_MCP") == "1", "optional web runtime")
    def test_separate_credentials(self):
        from starlette.testclient import TestClient
        from brain_web import create_app

        admin, reader = "a" * 40, "b" * 40
        # The configured source is no longer available at restart.
        self.worker.source = "suspended"
        app = create_app(self.worker, admin, reader)
        with TestClient(app, base_url="http://127.0.0.1:8322") as client:
            self.assertEqual(client.get("/healthz").status_code, 200)
            self.assertEqual(client.get("/api/status").status_code, 401)
            client.headers["Authorization"] = "Bearer " + reader
            self.assertEqual(client.post("/api/jobs/project_review/run").status_code, 401)
            result = client.post("/mcp", headers={"Accept": "application/json, text/event-stream"},
                                 json={"jsonrpc": "2.0", "method": "tools/list", "id": 1})
            self.assertEqual({tool["name"] for tool in result.json()["result"]["tools"]},
                             {"get_project_context", "get_recent_signals"})
            client.headers["Authorization"] = "Bearer " + admin
            self.assertEqual(client.post("/mcp").status_code, 401)
            self.assertEqual(client.post("/api/jobs/project_review/schedule", json=SCHEDULE).status_code, 200)
            self.assertTrue(client.get("/api/status").json()["jobs"]["project_review"]["active"])
            self.assertTrue(client.post("/api/jobs/project_review/run").json()["ok"])
