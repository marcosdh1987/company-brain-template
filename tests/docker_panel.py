"""Smoke test the real image with a temporary synthetic checkout and Chrome."""
import json
import os
from pathlib import Path
import secrets
import shutil
import subprocess
import tempfile
import urllib.request

from playwright.sync_api import sync_playwright

URL = "http://127.0.0.1:8322"
COMPOSE = ["docker", "compose", "-f", "runtime/web.compose.yaml"]


def fixture(root):
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=root, text=True).strip()

    root.chmod(0o755)
    (root / "03-work/demo").mkdir(parents=True)
    (root / "03-work/demo/overview.md").write_text("# Demo\nPENDING VALIDATION")
    (root / "brain.config.json").write_text('{"modules":{"03-work":true,"proactive":true}}')
    (root / "proactive").mkdir()
    shutil.copy("proactive/automation-catalog.json", root / "proactive")
    cfg = json.loads(Path("proactive/proactive.config.example.json").read_text())
    cfg.update(proactivity_level=2, timezone="America/Argentina/Salta", policies={})
    cfg["runtimes"].append(dict(id="brain-web", kind="persistent-agent",
                                approval="DEC-001", owner="Test"))
    cfg["automations"]["project_review"] = dict(enabled=True, runtime="brain-web",
                                                 decision="DEC-002", manual_trial_runs_done=3,
                                                 channel="brain")
    (root / "proactive/proactive.config.json").write_text(json.dumps(cfg))
    (root / "06-decisions").mkdir()
    (root / "06-decisions/decision-log.md").write_text(
        "## DEC-001\n| **Status** | ACCEPTED |\n## DEC-002\n| **Status** | ACCEPTED |\n")
    git("init", "-q")
    git("add", ".")
    git("-c", "user.name=Test", "-c", "user.email=test@example.com", "commit", "-qm", "Fixture")
    return git("rev-parse", "HEAD")


def smoke(env):
    request = urllib.request.Request(
        URL + "/mcp", data=b'{"jsonrpc":"2.0","method":"tools/list","id":1}',
        headers={"Authorization": "Bearer " + env["BRAIN_MCP_TOKEN"],
                 "Content-Type": "application/json", "Accept": "application/json, text/event-stream"})
    with urllib.request.urlopen(request, timeout=10) as response:
        assert json.load(response)["result"]["tools"][0]["name"] == "get_project_context"
    with sync_playwright() as driver:
        browser = driver.chromium.launch(executable_path=shutil.which("google-chrome"))
        page = browser.new_page()
        page.set_default_timeout(8000)

        def login():
            page.goto(URL)
            page.fill("#key", env["BRAIN_ADMIN_TOKEN"])
            page.click("#login button")

        login()
        page.locator(".run").first.click()
        page.locator(".row .on").first.wait_for()
        page.locator("summary").first.click()
        page.locator(".save").first.click()
        page.locator("article span.on").first.wait_for()
        subprocess.run(COMPOSE + ["up", "-d", "--force-recreate", "--wait"], env=env, check=True)
        login()
        page.locator("article span.on").first.wait_for()
        page.locator("summary").first.click()
        page.locator(".pause").first.click()
        page.wait_for_selector("article span.on", state="detached")
        page.set_viewport_size({"width": 390, "height": 844})
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        page.click("#logout")
        page.locator("#login").wait_for()
        browser.close()


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        env = dict(os.environ, BRAIN_CHECKOUT=tmp, BRAIN_INSTANCE="test-" + secrets.token_hex(5),
                   BRAIN_UNIT="demo", BRAIN_COMMIT=fixture(Path(tmp)), BRAIN_SOURCE="",
                   BRAIN_WEB_PORT="8322", BRAIN_ADMIN_TOKEN=secrets.token_hex(32),
                   BRAIN_MCP_TOKEN=secrets.token_hex(32), BRAIN_READER_DSN="")
        try:
            subprocess.run(COMPOSE + ["up", "--build", "-d", "--wait"], env=env, check=True)
            smoke(env)
        finally:
            subprocess.run(COMPOSE + ["logs", "--tail=30"], env=env)
            subprocess.run(COMPOSE + ["down", "-v"], env=env, check=True)
