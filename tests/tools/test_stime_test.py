"""Test del calcolo deterministico delle stime da history.jsonl."""

import json

import pytest

from tools import stime_test as modulo


pytestmark = pytest.mark.unit


def record(durata, stato="passed", contesto="local", args=("tests",), test=(), fine="2026-10-29T10:00:00Z"):
    return {
        "schema_version": 1,
        "finished_at": fine,
        "environment": {"python": "3.13.11", "platform": "win32", "context": contesto, "db_profile": "none"},
        "invocation": {"selection": {"args": list(args), "markexpr": "", "keyword": ""}},
        "categories": ["unit"],
        "wall_clock_seconds": durata,
        "session_status": stato,
        "git": {"commit": "abc"},
        "tests": list(test),
    }


def misura(nodeid, durata, esito="passed", markers=("unit",)):
    return {"nodeid": nodeid, "markers": list(markers), "outcome": esito, "setup": 0.0, "call": durata, "teardown": 0.0}


def scrivi_storico(percorso, righe):
    percorso.write_text("".join(json.dumps(r) + "\n" for r in righe), encoding="utf-8")


def test_mediana_e_p90_con_interpolazione_lineare():
    assert modulo.percentile([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], 0.5) == pytest.approx(5.5)
    assert modulo.percentile([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], 0.9) == pytest.approx(9.1)
    assert modulo.percentile([4.0], 0.9) == 4.0


def test_suite_usa_solo_sessioni_complete_e_le_ultime_venti():
    storico = [record(100.0, fine=f"2026-10-29T10:{i:02d}:00Z") for i in range(5)]
    storico += [record(float(i), fine=f"2026-10-29T11:{i:02d}:00Z") for i in range(1, 21)]
    storico.append(record(999.0, stato="interrupted"))
    storico.append(record(999.0, stato="collection_error"))

    [suite] = modulo.genera_stime(storico)["suites"]

    assert suite["wall_clock_seconds"]["n"] == 20
    assert suite["wall_clock_seconds"]["p50"] == 10.5
    assert suite["wall_clock_seconds"]["p90"] == 18.1
    assert suite["wall_clock_seconds"]["reliability"] == "measured"
    assert suite["last_measured"] == "2026-10-29T11:20:00Z"
    assert suite["wall_clock_seconds"]["summary"] == "tipico ~10.5 s; prudente ~18.1 s; n=20"


def test_meno_di_cinque_esecuzioni_producono_stima_preliminare():
    [suite] = modulo.genera_stime([record(3.0), record(5.0)])["suites"]

    assert suite["wall_clock_seconds"]["reliability"] == "preliminary"
    assert "stima preliminare" in suite["wall_clock_seconds"]["summary"]


def test_ambienti_e_selezioni_diverse_non_vengono_mescolati():
    stime = modulo.genera_stime([
        record(1.0),
        record(50.0, contesto="ci"),
        record(7.0, args=("tests/app",)),
    ])

    gruppi = {(s["environment"].split("|")[0], s["selection"]): s["wall_clock_seconds"]["p50"] for s in stime["suites"]}
    assert gruppi == {("ci", "tests"): 50.0, ("local", "tests"): 1.0, ("local", "tests/app"): 7.0}


def test_sessioni_con_copertura_sono_stimate_separatamente():
    con_copertura = record(9.0)
    con_copertura["invocation"]["selection"]["coverage"] = True

    stime = modulo.genera_stime([record(1.0), con_copertura])

    assert {s["selection"]: s["wall_clock_seconds"]["p50"] for s in stime["suites"]} == {
        "tests": 1.0,
        "tests --cov": 9.0,
    }


def test_test_saltati_o_in_errore_non_entrano_nelle_durate():
    stime = modulo.genera_stime([record(2.0, test=[
        misura("t.py::a", 0.5),
        misura("t.py::b", 0.0, esito="skipped"),
        misura("t.py::c", 0.1, esito="error"),
    ])])

    assert [t["nodeid"] for t in stime["tests"]] == ["t.py::a"]


def test_stima_di_categoria_e_derivata_da_mediane_e_overhead():
    stime = modulo.genera_stime([
        record(2.0, test=[misura("t.py::a", 0.5), misura("t.py::b", 1.0, markers=("integration",))]),
        record(2.0, test=[misura("t.py::a", 0.5), misura("t.py::b", 1.0, markers=("integration",))]),
    ])

    categorie = {c["category"]: c["estimated_seconds"] for c in stime["categories"]}
    assert categorie["unit"]["p50"] == 1.0
    assert categorie["integration"]["p50"] == 1.5
    assert categorie["unit"]["reliability"] == "derived"


def test_righe_non_valide_vengono_contate_senza_interrompere(tmp_path):
    percorso = tmp_path / "history.jsonl"
    percorso.write_text(json.dumps(record(1.0)) + "\n{troncata\n" + json.dumps({"schema_version": 99}) + "\n", encoding="utf-8")

    stime = modulo.aggiorna_stime(tmp_path)

    assert stime["records_read"] == 1
    assert stime["invalid_lines"] == 2


def test_storico_assente_produce_stime_vuote(tmp_path):
    stime = modulo.aggiorna_stime(tmp_path)

    assert stime["suites"] == [] and stime["records_read"] == 0
    assert json.loads((tmp_path / "estimates.json").read_text(encoding="utf-8")) == stime


def test_rigenerazione_e_deterministica(tmp_path):
    scrivi_storico(tmp_path / "history.jsonl", [record(float(i), test=[misura("t.py::a", 0.1 * i)]) for i in range(1, 8)])

    modulo.aggiorna_stime(tmp_path)
    primo = (tmp_path / "estimates.json").read_bytes()
    modulo.aggiorna_stime(tmp_path)

    assert (tmp_path / "estimates.json").read_bytes() == primo
    assert sorted(p.name for p in tmp_path.iterdir()) == ["estimates.json", "history.jsonl"]
