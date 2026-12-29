"""Synthetic fixtures only. Opt in to the SDK and disposable database tests."""
import asyncio
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import brain_runtime as runtime


class RuntimeTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.git("init", "-q")
        self.page = self.root / "03-work/demo/overview.md"
        self.page.parent.mkdir(parents=True)
        self.page.write_text("Reviewed version")
        self.brain = {"modules": {"03-work": True, "proactive": True}}
        (self.root / "brain.config.json").write_text(json.dumps(self.brain))
        self.git("add", "03-work", "brain.config.json")
        self.git("-c", "user.name=Test", "-c", "user.email=test@example.com",
                 "-c", "commit.gpgsign=false", "commit", "-qm", "Snapshot")
        self.sha = self.git("rev-parse", "HEAD")
        self.cfg = json.loads((ROOT / runtime.proactive.EXAMPLE_REL).read_text())
        self.cfg["sources"] = [
            dict(id="demo", kind="tasks", interface="manual", status="connected",
                 access="read", owner="Test", verified="2026-01-01", classification="internal")
        ]
        self.cfg["policies"] = {}
        self.policy = self.root / runtime.proactive.CONFIG_REL
        self.policy.parent.mkdir()
        self.policy.write_text(json.dumps(self.cfg))
        shutil.copy(ROOT / runtime.proactive.CATALOG_REL, self.policy.parent)

    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.root, text=True).strip()

    def test_pinned_page(self):
        self.page.write_text("Unreviewed")
        page = runtime.snapshot(self.root, "demo", self.sha)
        self.assertEqual(page, {"markdown": "Reviewed version", "commit": self.sha,
                                "path": "03-work/demo/overview.md"})

    def test_scope(self):
        for unit, revision in [("../docs", self.sha), ("demo", "HEAD"), ("other", self.sha)]:
            with self.assertRaises(ValueError):
                runtime.snapshot(self.root, unit, revision)

    def test_source_gates(self):
        runtime.authorize(self.root, "demo", "demo")
        for change in [dict(status="revoked"), dict(classification="confidential"),
                       dict(kind="hris"), dict(status="planned")]:
            config = dict(self.cfg, sources=[dict(self.cfg["sources"][0], **change)])
            self.policy.write_text(json.dumps(config))
            with self.assertRaises(ValueError):
                runtime.authorize(self.root, "demo", "demo")
        self.policy.write_text(json.dumps(self.cfg))
        self.brain["modules"]["proactive"] = False
        (self.root / "brain.config.json").write_text(json.dumps(self.brain))
        with self.assertRaises(ValueError):
            runtime.authorize(self.root, "demo", "demo")

    def test_no_content_or_status_input(self):
        db = Mock()
        for event in [{"kind": "task", "subject_ref": "A-1", "status": "CONFIRMED"},
                      {"kind": "task", "subject_ref": "some content"}]:
            with self.assertRaises(ValueError):
                runtime.record(db, "demo", "demo", event)
        db.execute.assert_not_called()

    @unittest.skipUnless(os.getenv("BRAIN_TEST_MCP") == "1", "optional MCP SDK")
    def test_stdio(self):
        from mcp import ClientSession, StdioServerParameters
        from mcp.client.stdio import stdio_client

        scripts = self.root / "scripts"
        scripts.mkdir()
        for name in ("brain_runtime.py", "proactive.py"):
            shutil.copy(ROOT / "scripts" / name, scripts)
        params = StdioServerParameters(
            command=sys.executable, args=[str(scripts / "brain_runtime.py"), "serve"],
            env={"BRAIN_UNIT": "demo", "BRAIN_COMMIT": self.sha, "PATH": os.environ["PATH"]},
        )

        async def check():
            async with stdio_client(params) as (read, write):
                async with ClientSession(read, write) as client:
                    await client.initialize()
                    self.assertEqual([t.name for t in (await client.list_tools()).tools],
                                     ["get_project_context"])
                    result = await client.call_tool("get_project_context", {})
                    self.assertFalse(result.isError)
                    self.assertIn(self.sha, result.content[0].text)

        asyncio.run(asyncio.wait_for(check(), 30))

    @unittest.skipUnless(os.getenv("BRAIN_TEST_MCP") == "1", "optional MCP SDK")
    def test_suspended_source_does_not_block_startup(self):
        self.cfg["sources"][0]["status"] = "suspended"
        self.policy.write_text(json.dumps(self.cfg))
        app = runtime.server(self.root, "demo", self.sha, "demo")
        self.assertIn(self.sha, str(asyncio.run(app.call_tool("get_project_context", {}))))
        with patch.object(runtime, "connect") as connect:
            with self.assertRaisesRegex(Exception, "Signals unavailable"):
                asyncio.run(app.call_tool("get_recent_signals", {}))
            connect.assert_not_called()

    @unittest.skipUnless(os.getenv("BRAIN_TEST_MCP") == "1", "optional MCP SDK")
    def test_slow_signal_read_yields_to_event_loop(self):
        import threading
        release = threading.Event()
        started = threading.Event()
        app = runtime.server(self.root, "demo", self.sha, "demo")

        def slow(**kwargs):
            started.set()
            release.wait(3)
            raise OSError("database offline")

        async def exercise():
            request = asyncio.create_task(app.call_tool("get_recent_signals", {}))
            try:
                self.assertTrue(await asyncio.to_thread(started.wait, 2))
                await app.call_tool("get_project_context", {})
                self.assertFalse(request.done())
            finally:
                release.set()
                with self.assertRaisesRegex(Exception, "Signals unavailable"):
                    await request

        with patch.object(runtime, "connect", side_effect=slow):
            asyncio.run(exercise())

    @unittest.skipUnless(os.getenv("BRAIN_TEST_MCP") == "1", "optional MCP SDK")
    def test_revoke_live(self):
        app = runtime.server(self.root, "demo", self.sha, "demo")
        self.cfg["sources"][0]["status"] = "revoked"
        self.policy.write_text(json.dumps(self.cfg))
        with patch.object(runtime, "connect") as connect:
            with self.assertRaisesRegex(Exception, "Signals unavailable"):
                asyncio.run(app.call_tool("get_recent_signals", {}))
            connect.assert_not_called()

    @unittest.skipUnless(os.getenv("BRAIN_TEST_DSN"), "optional disposable PostgreSQL")
    def test_database(self):
        import psycopg

        with psycopg.connect(os.environ["BRAIN_TEST_DSN"]) as db:
            with db.transaction(force_rollback=True):
                runtime.migrate(db)
                runtime.migrate(db)
                event = {"kind": "task", "subject_ref": "evt:100"}
                self.assertTrue(runtime.record(db, "demo", "demo", event)["inserted"])
                self.assertFalse(runtime.record(db, "demo", "demo", event)["inserted"])
                self.assertFalse(runtime.recent(db, "other", "demo")["signals"])
                self.assertFalse(runtime.recent(db, "demo", "other")["signals"])
                signal, = runtime.recent(db, "demo", "demo")["signals"]
                self.assertEqual(signal["status"], "PENDING VALIDATION")
                self.assertEqual(signal["subject_ref"], "evt:100")

                # Run the actual time-window query with the same rollback-only connection.
                from contextlib import nullcontext
                from datetime import datetime, timezone, timedelta
                from brain_workers import Workers

                worker = Workers(self.root, "demo", self.sha, "demo", self.root / "state")
                with patch.dict(os.environ, BRAIN_READER_DSN="test"), patch.object(
                    runtime, "connect", return_value=nullcontext(db)
                ):
                    now = datetime.now(timezone.utc)
                    self.assertIn("Señales en 24 h: 1", worker.perform("signal_digest", now))
                    self.assertIn("Señales en 24 h: 0", worker.perform("signal_digest", now + timedelta(days=2)))
