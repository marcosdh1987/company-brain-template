"""Bounded, local workers. Never execute a command supplied by a client."""
from __future__ import annotations

import hashlib
import json
import os
import re
import sys
import threading
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import brain_runtime as brain
import proactive

JOBS = ("project_review", "source_review", "signal_digest")
DAYS = ("mon", "tue", "wed", "thu", "fri", "sat", "sun")
UTC = timezone.utc


class Blocked(Exception):
    pass


class Revoked(Blocked):
    """Only confirmed policy changes can persistently pause a schedule."""


class Workers:
    """One process per instance. Persist claims before dispatch to avoid replay."""

    def __init__(self, root, unit, revision, source, directory):
        self.root, self.unit, self.revision, self.source = root, unit, revision, source
        self.page = brain.snapshot(root, unit, revision)
        self.lock = threading.RLock()
        self.skipping = set()
        directory.mkdir(parents=True, exist_ok=True)
        self.path = directory / f"{unit}.json"
        self.state = proactive.load_json(self.path) if self.path.exists() else {
            "settings": {}, "runs": [], "claims": {},
        }

    def save(self):
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.state), encoding="utf-8")
        tmp.replace(self.path)

    def config(self, job=None):
        try:
            modules = proactive.load_json(self.root / "brain.config.json")
            if modules["modules"].get("proactive") is not True:
                raise Blocked("Activá el módulo proactive para usar esta función.")
            cfg = proactive.load_json(self.root / proactive.CONFIG_REL)
            errors, _ = proactive.validate(cfg, self.root, modules)
            if errors and job:
                # An unrelated validation error is not a withdrawal of consent.
                entry = cfg.get("automations", {}).get(job, {})
                runtime = next((r for r in cfg.get("runtimes", [])
                                if r.get("id") == "brain-web"), {})
                decisions = proactive.decisions(self.root)
                for ref in (entry.get("decision"), runtime.get("approval")):
                    if ref in decisions and decisions[ref] and not decisions[ref].upper().startswith("ACCEPTED"):
                        raise Revoked("La aprobación de la tarea o del servicio dejó de estar vigente.")
            if errors or cfg["proactivity_level"] < 1:
                raise Blocked("Revisá la configuración con make validate.")
            return cfg
        except (KeyError, OSError, TypeError, ValueError) as exc:
            raise Blocked("Falta una configuración proactiva válida.") from exc

    def policy(self, job):
        """An approved non-manual runtime and a local channel are required."""
        cfg = self.config(job)
        entry = proactive.effective(proactive.load_catalog(self.root), cfg)[job]
        if (entry["enabled"] is not True or entry["runtime"] != "brain-web"
                or entry["trigger"]["mode"] != "scheduled"
                or entry["permissions"]["external_actions"] != "none"
                or not any(r["id"] == "brain-web" and r["kind"] == "persistent-agent"
                           for r in cfg["runtimes"])
                or not any(c["id"] == entry["channel"] and c["kind"] == "file"
                           for c in cfg["channels"])):
            raise Revoked("Requiere habilitación para brain-web en proactive.config.json.")
        ZoneInfo(entry["timezone"])
        if job == "signal_digest":
            if any(s.get("id") == self.source and s.get("status") == "revoked"
                   for s in cfg["sources"]):
                raise Revoked("Se revocó el acceso a la fuente de señales.")
            self.check_source()
        fingerprint = json.dumps([entry, self.source, cfg["runtimes"]], sort_keys=True)
        return hashlib.sha256(fingerprint.encode()).hexdigest(), entry["timezone"], entry["trigger"]["schedule"]

    def check_source(self):
        if not self.source or not os.getenv("BRAIN_READER_DSN"):
            raise Blocked("Configurá BRAIN_SOURCE y BRAIN_READER_DSN.")
        brain.authorize(self.root, self.unit, self.source)

    def perform(self, job, now):
        if job == "project_review":
            text = self.page["markdown"]
            pending = len(re.findall(r"\bPENDING VALIDATION\b", text, re.I))
            blocked = len(re.findall(r"\bBLOCKED\b", text, re.I))
            return f"Pendientes: {pending} · Bloqueos: {blocked}"
        if job == "source_review":
            connected = [s for s in self.config()["sources"] if s["status"] == "connected"]
            threshold = (now - timedelta(days=90)).date().isoformat()
            due = sum(s["verified"] <= threshold for s in connected)
            return f"{len(connected)} fuentes conectadas · {due} sin revisar hace 90 días o más"
        if job == "signal_digest":
            self.check_source()
            with brain.connect(reader=True) as db:
                count, items = db.execute(
                    """SELECT count(*), count(DISTINCT kind) FROM public.brain_signals
                       WHERE unit = %s AND source = %s AND observed_at > %s AND observed_at <= %s""",
                    (self.unit, self.source, now - timedelta(days=1), now),
                ).fetchone()
            return f"Señales en 24 h: {count} · Categorías: {items} · sin validar"
        raise Blocked("Tarea desconocida.")

    def execute(self, job, now, automatic=False):
        if job not in JOBS:
            raise Blocked("Tarea desconocida.")
        with self.lock:
            try:
                message = self.perform(job, now)
                ok = True
            except Blocked as exc:
                ok, message = False, str(exc)
            except Exception:
                ok, message = False, "Verificá los permisos, la fuente y la conexión."
            run = dict(job=job, time=now.isoformat(), automatic=automatic,
                       ok=ok, message=message, revision=self.revision[:8])
            self.remember(run)
            return run

    def remember(self, run):
        self.state["runs"] = [run, *self.state["runs"][:99]]
        self.save()

    def describe(self, job):
        setting = self.state["settings"].get(job, {})
        default = dict(days=list(DAYS[:5]), time="08:00", enabled=False)
        try:
            key, zone, schedule = self.policy(job)
            default.update(days=schedule["days"], time=schedule["time"])
            changed = bool(setting.get("enabled") and setting.get("key") != key)
            return dict(default, pause=changed, **{k: setting[k] for k in ("days", "time") if k in setting},
                        active=bool(setting.get("enabled") and setting.get("key") == key),
                        timezone=zone, reason="Cambió la política de la tarea." if changed else "")
        except Revoked as exc:
            return dict(default, active=False, timezone="UTC", reason=str(exc), pause=True)
        except Blocked as exc:
            reason = str(exc)
        except Exception:
            reason = "Revisá el catálogo, la autorización y la zona horaria."
        return dict(default, active=False, timezone="UTC", reason=reason, pause=False,
                    retrying=bool(setting.get("enabled")))

    def status(self):
        with self.lock:
            return dict(unit=self.unit, revision=self.revision, runs=self.state["runs"][:20],
                        jobs={job: self.describe(job) for job in JOBS})

    def configure(self, job, data):
        with self.lock:
            if job not in JOBS or not isinstance(data, dict):
                raise Blocked("Tarea desconocida.")
            if data == {"enabled": False}:
                self.state["settings"].setdefault(job, {})["enabled"] = False
            else:
                days, time = data.get("days"), data.get("time")
                if (set(data) != {"enabled", "days", "time"} or data["enabled"] is not True
                        or not isinstance(days, list) or not 1 <= len(days) <= 7
                        or any(day not in DAYS for day in days)
                        or not isinstance(time, str) or not proactive.TIME_RE.fullmatch(time)):
                    raise Blocked("Seleccioná días y un horario válido.")
                key, _, _ = self.policy(job)
                self.state["settings"][job] = dict(data, key=key)
            self.save()

    def tick(self, now):
        with self.lock:
            cutoff = (now - timedelta(days=30)).isoformat()
            kept = [r for r in self.state["runs"] if r["time"] >= cutoff]
            if len(kept) != len(self.state["runs"]):
                self.state["runs"] = kept
                self.save()
            for job in JOBS:
                setting = self.state["settings"].get(job, {})
                if not setting.get("enabled"):
                    continue
                current = self.describe(job)
                if not current["active"]:
                    if current["pause"]:
                        setting["enabled"] = False
                        self.skipping.discard(job)
                        label = "Programación pausada"
                    elif job in self.skipping:
                        continue
                    else:
                        self.skipping.add(job)
                        label = "Ejecución suspendida temporalmente"
                    self.remember(dict(job=job, time=now.isoformat(), automatic=True,
                                       ok=False, revision=self.revision[:8],
                                       message=f"{label}. {current['reason']}"))
                    continue
                self.skipping.discard(job)
                local = now.astimezone(ZoneInfo(current["timezone"]))
                day = local.date().isoformat()
                if (DAYS[local.weekday()] in current["days"]
                        and local.strftime("%H:%M") == current["time"]
                        and self.state["claims"].get(job) != day):
                    self.state["claims"][job] = day
                    self.save()
                    self.execute(job, now, automatic=True)


def instance():
    root = Path(os.getenv("BRAIN_ROOT", brain.ROOT))
    return Workers(root, os.environ["BRAIN_UNIT"], os.environ["BRAIN_COMMIT"],
                   os.getenv("BRAIN_SOURCE"), Path(os.getenv("BRAIN_STATE", root / "proactive/state/web")))


if __name__ == "__main__":
    worker = instance()
    job = sys.argv[1]
    if job not in JOBS:
        sys.exit("Choose one of: " + ", ".join(JOBS))
    print(worker.perform(job, datetime.now(UTC)))
