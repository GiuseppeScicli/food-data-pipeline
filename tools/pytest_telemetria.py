"""Plugin pytest che registra durata ed esito di ogni sessione di test.

Ogni sessione aggiunge una riga a ``test-metrics/history.jsonl`` e rigenera
``test-metrics/estimates.json``. Formato e uso: ``test-metrics/README.md``.
"""

import json
import os
import platform
import re
import subprocess
import sys
import time
import uuid
from collections import Counter
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import unquote, urlsplit

import pytest

from .stime_test import aggiorna_stime

VERSIONE_SCHEMA = 1
RADICE = Path(__file__).resolve().parent.parent
NOME_PLUGIN = "food-data-pipeline-telemetria"
MARKER_FUNZIONALI = ("unit", "integration", "smoke", "regression", "e2e", "performance")
MARKER_IGNORATI = {"parametrize", "usefixtures", "filterwarnings"}
STATI_SESSIONE = {
    0: "passed",
    1: "failed",
    2: "interrupted",
    3: "internal_error",
    4: "usage_error",
    5: "no_tests_collected",
}
CREDENZIALI_URL = re.compile(r"(\w[\w+.-]*://)[^/\s:@]+(:[^/\s@]*)?@")


def directory_metriche():
    return Path(os.environ.get("TEST_METRICS_DIR") or RADICE / "test-metrics")


def redigi(testo):
    """Rimuove utente e password dagli URL presenti nel testo."""
    return CREDENZIALI_URL.sub(r"\1***@", testo)


def profilo_database():
    """Identità non sensibile del DB di test: solo backend e nome del database."""
    url = os.environ.get("TEST_DATABASE_URL")
    if not url:
        return "none"
    try:
        parti = urlsplit(url)
        backend = parti.scheme.split("+")[0]
        database = Path(unquote(parti.path.lstrip("/"))).name
    except ValueError:
        return "non_interpretabile"
    return f"{backend}:{database}" if backend else "non_interpretabile"


def stato_git():
    def git(*argomenti):
        return subprocess.run(
            ["git", *argomenti],
            cwd=RADICE,
            capture_output=True,
            text=True,
            timeout=5,
            check=True,
        ).stdout.strip()

    try:
        return {
            "commit": git("rev-parse", "HEAD"),
            "dirty": bool(git("status", "--porcelain", "--untracked-files=no")),
        }
    except Exception:
        return {"commit": None, "dirty": None}


def ora_utc():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


@contextmanager
def blocco_file(percorso, attesa_massima=10.0, scadenza_blocco=60.0):
    """Lock esclusivo tra processi basato sulla creazione atomica di un file."""
    limite = time.monotonic() + attesa_massima
    while True:
        try:
            descrittore = os.open(percorso, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            break
        except FileExistsError:
            try:
                if time.time() - percorso.stat().st_mtime > scadenza_blocco:
                    percorso.unlink()
                    continue
            except FileNotFoundError:
                continue
            if time.monotonic() > limite:
                raise TimeoutError(f"lock {percorso.name} occupato da oltre {attesa_massima} s")
            time.sleep(0.05)
    try:
        os.close(descrittore)
        yield
    finally:
        percorso.unlink(missing_ok=True)


class Telemetria:
    def __init__(self, config):
        self.config = config
        self.directory = directory_metriche()
        self.inizio_utc = ora_utc()
        self.inizio = time.perf_counter()
        self.run_id = uuid.uuid4().hex
        self.marker = {}
        self.test = {}
        self.errori_raccolta = []
        self.non_classificati = []
        self.durata = None
        self.errore_storico = None
        self.errore_stime = None

    def selezione(self):
        opzioni = self.config.option
        radice = self.config.rootpath
        origine = self.config.invocation_params.dir
        argomenti = []
        for argomento in self.config.args:
            percorso, separatore, resto = str(argomento).partition("::")
            percorso = Path(percorso)
            if not percorso.is_absolute():
                percorso = origine / percorso
            try:
                percorso = percorso.resolve().relative_to(radice).as_posix()
            except ValueError:
                percorso = percorso.as_posix()
            argomenti.append(percorso + separatore + resto)
        return {
            "args": sorted(argomenti),
            "markexpr": getattr(opzioni, "markexpr", "") or "",
            "keyword": getattr(opzioni, "keyword", "") or "",
            "last_failed": bool(getattr(opzioni, "lf", False)),
            "failed_first": bool(getattr(opzioni, "failedfirst", False)),
            "maxfail": getattr(opzioni, "maxfail", 0) or 0,
            # La misura della copertura rallenta i test: va stimata separatamente.
            "coverage": bool(getattr(opzioni, "cov_source", None)) and not getattr(opzioni, "no_cov", False),
        }

    @pytest.hookimpl
    def pytest_collectreport(self, report):
        if report.failed:
            self.errori_raccolta.append(report.nodeid or "<sessione>")

    @pytest.hookimpl
    def pytest_collection_finish(self, session):
        for item in session.items:
            nomi = sorted({m.name for m in item.iter_markers()} - MARKER_IGNORATI)
            self.marker[item.nodeid] = nomi
            if not set(nomi) & set(MARKER_FUNZIONALI):
                self.non_classificati.append(item.nodeid)

    @pytest.hookimpl
    def pytest_runtest_logreport(self, report):
        test = self.test.setdefault(report.nodeid, {
            "nodeid": report.nodeid,
            "markers": self.marker.get(report.nodeid, []),
            "outcome": "incomplete",
            "setup": 0.0,
            "call": 0.0,
            "teardown": 0.0,
        })
        test[report.when] = round(report.duration, 6)
        if report.when == "call" or (report.when == "setup" and not report.passed):
            if hasattr(report, "wasxfail"):
                test["outcome"] = "xfailed" if report.skipped else "xpassed"
            elif report.when == "setup" and report.failed:
                test["outcome"] = "error"
            else:
                test["outcome"] = report.outcome
        elif report.when == "teardown" and report.failed:
            test["outcome"] = "error"

    @pytest.hookimpl
    def pytest_sessionfinish(self, session, exitstatus):
        self.durata = time.perf_counter() - self.inizio
        codice = int(exitstatus)
        stato = STATI_SESSIONE.get(codice, "unknown")
        if self.errori_raccolta and stato in {"interrupted", "failed"}:
            stato = "collection_error"
        test = list(self.test.values())
        categorie = sorted({m for t in test for m in t["markers"] if m in MARKER_FUNZIONALI})
        record = {
            "schema_version": VERSIONE_SCHEMA,
            "run_id": self.run_id,
            "started_at": self.inizio_utc,
            "finished_at": ora_utc(),
            "git": stato_git(),
            "environment": {
                "python": platform.python_version(),
                "pytest": pytest.__version__,
                "platform": sys.platform,
                "context": "ci" if os.environ.get("CI") else "local",
                "db_profile": profilo_database(),
            },
            "invocation": {
                "args": [redigi(a) for a in self.config.invocation_params.args],
                "selection": self.selezione(),
            },
            "categories": categorie,
            "wall_clock_seconds": round(self.durata, 6),
            "session_status": stato,
            "exit_code": codice,
            "counts": dict(sorted(Counter(t["outcome"] for t in test).items())),
            "collected": len(self.marker),
            "unclassified": len(self.non_classificati),
            "collection_errors": self.errori_raccolta,
            "tests": test,
        }
        try:
            self.directory.mkdir(parents=True, exist_ok=True)
            with blocco_file(self.directory / ".history.lock"):
                riga = json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n"
                with open(self.directory / "history.jsonl", "a", encoding="utf-8", newline="\n") as file:
                    file.write(riga)
                    file.flush()
                    os.fsync(file.fileno())
                try:
                    aggiorna_stime(self.directory)
                except Exception as errore:
                    self.errore_stime = f"{type(errore).__name__}: {errore}"
        except Exception as errore:
            self.errore_storico = f"{type(errore).__name__}: {errore}"

    @pytest.hookimpl
    def pytest_terminal_summary(self, terminalreporter):
        scrivi = terminalreporter.write_line
        if self.non_classificati:
            esempi = ", ".join(self.non_classificati[:3])
            scrivi(
                f"test-metrics: {len(self.non_classificati)} test senza categoria funzionale "
                f"({', '.join(MARKER_FUNZIONALI)}), ad esempio: {esempi}",
                yellow=True,
            )
        if self.durata is None:
            return
        if self.errore_storico:
            scrivi(f"test-metrics: ERRORE, record della sessione NON salvato ({self.errore_storico})", red=True)
            return
        scrivi(f"test-metrics: run {self.run_id[:8]} registrato, wall-clock {self.durata:.2f} s")
        if self.errore_stime:
            scrivi(f"test-metrics: storico salvato ma estimates.json non aggiornato ({self.errore_stime})", red=True)


def pytest_configure(config):
    if os.environ.get("TEST_METRICS_DISABLE") == "1":
        return
    # I worker di pytest-xdist non scrivono: la registrazione spetta al coordinatore.
    if hasattr(config, "workerinput"):
        return
    if config.pluginmanager.has_plugin(NOME_PLUGIN):
        return
    config.pluginmanager.register(Telemetria(config), NOME_PLUGIN)
