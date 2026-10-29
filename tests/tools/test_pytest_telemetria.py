"""Test del plugin che registra durate ed esiti delle sessioni pytest."""

import json

import pytest

from tools import pytest_telemetria as modulo


pytestmark = pytest.mark.integration

TEST_MISTI = """
import pytest

@pytest.fixture
def setup_rotto():
    raise RuntimeError("setup")

@pytest.fixture
def teardown_rotto():
    yield
    raise RuntimeError("teardown")

@pytest.mark.unit
def test_passa():
    pass

@pytest.mark.unit
@pytest.mark.slow
def test_fallisce():
    assert False

@pytest.mark.skip(reason="saltato")
def test_saltato():
    pass

@pytest.mark.xfail
def test_xfail():
    assert False

@pytest.mark.xfail
def test_xpass():
    pass

def test_errore_setup(setup_rotto):
    pass

@pytest.mark.integration
def test_errore_teardown(teardown_rotto):
    pass
"""


@pytest.fixture
def metriche(pytester, monkeypatch):
    directory = pytester.path / "metriche"
    monkeypatch.setenv("TEST_METRICS_DIR", str(directory))
    monkeypatch.delenv("TEST_METRICS_DISABLE", raising=False)
    monkeypatch.delenv("TEST_DATABASE_URL", raising=False)
    monkeypatch.delenv("CI", raising=False)
    return directory


def leggi_storico(directory):
    righe = (directory / "history.jsonl").read_text(encoding="utf-8").splitlines()
    return [json.loads(riga) for riga in righe]


def test_registra_esiti_durate_e_marker_di_ogni_test(pytester, metriche):
    pytester.makepyfile(test_misti=TEST_MISTI)

    risultato = pytester.runpytest("-p", "tools.pytest_telemetria")

    [record] = leggi_storico(metriche)
    esiti = {t["nodeid"].split("::")[1]: t for t in record["tests"]}
    assert {nome: t["outcome"] for nome, t in esiti.items()} == {
        "test_passa": "passed",
        "test_fallisce": "failed",
        "test_saltato": "skipped",
        "test_xfail": "xfailed",
        "test_xpass": "xpassed",
        "test_errore_setup": "error",
        "test_errore_teardown": "error",
    }
    assert esiti["test_fallisce"]["markers"] == ["slow", "unit"]
    assert all(t[fase] >= 0 for t in record["tests"] for fase in ("setup", "call", "teardown"))
    assert record["counts"] == {"error": 2, "failed": 1, "passed": 1, "skipped": 1, "xfailed": 1, "xpassed": 1}
    assert record["session_status"] == "failed"
    assert record["exit_code"] == 1
    assert record["categories"] == ["integration", "unit"]
    assert record["unclassified"] == 4
    assert record["schema_version"] == modulo.VERSIONE_SCHEMA
    assert record["wall_clock_seconds"] > 0
    assert record["environment"]["context"] == "local"
    assert record["environment"]["db_profile"] == "none"
    assert record["started_at"] <= record["finished_at"]
    risultato.stdout.fnmatch_lines(["*test-metrics: run * registrato, wall-clock *"])
    risultato.stdout.fnmatch_lines(["*test-metrics: 4 test senza categoria funzionale*"])
    assert (metriche / "estimates.json").exists()


def test_sessioni_successive_vengono_aggiunte_senza_sovrascrivere(pytester, metriche):
    pytester.makepyfile(test_semplice="def test_ok():\n    pass\n")

    pytester.runpytest("-p", "tools.pytest_telemetria")
    pytester.runpytest("-p", "tools.pytest_telemetria", "-k", "ok")

    primo, secondo = leggi_storico(metriche)
    assert primo["run_id"] != secondo["run_id"]
    assert primo["session_status"] == secondo["session_status"] == "passed"
    assert secondo["invocation"]["selection"]["keyword"] == "ok"
    assert primo["invocation"]["selection"]["args"] == ["."]
    stime = json.loads((metriche / "estimates.json").read_text(encoding="utf-8"))
    assert stime["records_read"] == 2


def test_sessione_interrotta_non_viene_registrata_come_successo(pytester, metriche):
    pytester.makepyfile(test_interrotto="""
def test_prima():
    pass

def test_interruzione():
    raise KeyboardInterrupt

def test_dopo():
    pass
""")

    pytester.inline_run("-p", "tools.pytest_telemetria", no_reraise_ctrlc=True)

    [record] = leggi_storico(metriche)
    assert record["session_status"] == "interrupted"
    esiti = {t["nodeid"].split("::")[1]: t["outcome"] for t in record["tests"]}
    assert esiti["test_prima"] == "passed"
    assert "test_dopo" not in esiti


def test_sessione_con_copertura_viene_distinta(pytester, metriche, monkeypatch):
    pytest.importorskip("pytest_cov")
    monkeypatch.setenv("PYTHONPATH", str(modulo.RADICE))
    pytester.makepyfile(test_semplice="def test_ok():\n    pass\n")

    # In un sottoprocesso, per non interferire con un'eventuale misura di copertura esterna.
    pytester.runpytest_subprocess("-p", "tools.pytest_telemetria", "--cov=.", "--cov-report=")
    pytester.runpytest_subprocess("-p", "tools.pytest_telemetria", "-p", "no:cov")

    con_copertura, senza_copertura = leggi_storico(metriche)
    assert con_copertura["invocation"]["selection"]["coverage"] is True
    assert senza_copertura["invocation"]["selection"]["coverage"] is False


def test_errore_di_raccolta_viene_registrato(pytester, metriche):
    pytester.makepyfile(test_rotto="import modulo_inesistente_xyz\n")

    pytester.runpytest("-p", "tools.pytest_telemetria")

    [record] = leggi_storico(metriche)
    assert record["session_status"] == "collection_error"
    assert record["collection_errors"] == ["test_rotto.py"]
    assert "modulo_inesistente" not in json.dumps(record["collection_errors"])


def test_credenziali_del_database_non_vengono_registrate(pytester, metriche, monkeypatch):
    monkeypatch.setenv("TEST_DATABASE_URL", "postgresql+psycopg://utente:segreto@localhost:5432/food_test")
    pytester.makepyfile(test_semplice="def test_ok():\n    pass\n")

    pytester.runpytest("-p", "tools.pytest_telemetria")

    contenuto = (metriche / "history.jsonl").read_text(encoding="utf-8")
    assert "segreto" not in contenuto and "utente" not in contenuto
    assert json.loads(contenuto)["environment"]["db_profile"] == "postgresql:food_test"


@pytest.mark.parametrize("testo,atteso", [
    ("postgresql://utente:segreto@host/db", "postgresql://***@host/db"),
    ("--url=postgresql+psycopg://utente@host/db", "--url=postgresql+psycopg://***@host/db"),
    ("tests/app -m unit", "tests/app -m unit"),
])
def test_redigi_rimuove_le_credenziali_dagli_url(testo, atteso):
    assert modulo.redigi(testo) == atteso


def test_fallimento_della_registrazione_viene_segnalato_senza_alterare_l_esito(pytester, monkeypatch):
    bloccante = pytester.path / "non_una_directory"
    bloccante.write_text("", encoding="utf-8")
    monkeypatch.setenv("TEST_METRICS_DIR", str(bloccante))
    pytester.makepyfile(test_semplice="def test_ok():\n    pass\n")

    risultato = pytester.runpytest("-p", "tools.pytest_telemetria")

    assert risultato.ret == 0
    risultato.stdout.fnmatch_lines(["*test-metrics: ERRORE, record della sessione NON salvato*"])


def test_disattivazione_esplicita_non_scrive_nulla(pytester, metriche, monkeypatch):
    monkeypatch.setenv("TEST_METRICS_DISABLE", "1")
    pytester.makepyfile(test_semplice="def test_ok():\n    pass\n")

    pytester.runpytest("-p", "tools.pytest_telemetria")

    assert not metriche.exists()


def test_il_plugin_non_viene_registrato_due_volte(pytester, metriche):
    pytester.makeconftest('pytest_plugins = ["tools.pytest_telemetria"]\n')
    pytester.makepyfile(test_semplice="def test_ok():\n    pass\n")

    pytester.runpytest("-p", "tools.pytest_telemetria")

    assert len(leggi_storico(metriche)) == 1
