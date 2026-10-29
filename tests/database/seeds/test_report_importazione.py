"""Verifica della pubblicazione atomica e della tracciabilità dei report."""

import json
import uuid
from datetime import datetime

import pytest

from database.seeds import report_importazione as modulo


pytestmark = pytest.mark.unit


def report(dry_run=False, commit=False, rollback=False, stato="errore"):
    return {
        **modulo.metadati_report("verifica", 10, dry_run),
        "dry_run": dry_run, "commit_eseguito": commit,
        "rollback_eseguito": rollback, "stato": stato,
        "avvisi": [{"tipo": "porzione_assente"}, {"tipo": "porzione_assente"}],
        "errori": [] if stato != "errore" else [{"messaggio": "Errore di prova"}],
    }


@pytest.mark.parametrize("dry_run,commit,rollback,stato,esito", [
    (True, False, True, "validato", "sola_lettura"),
    (False, True, False, "importato", "commit"),
    (False, False, True, "errore", "rollback"),
    (False, False, False, "errore", "non_avviata"),
])
def test_report_traccia_esito_tempi_e_avvisi(tmp_path, dry_run, commit, rollback, stato, esito):
    dati = report(dry_run, commit, rollback, stato)
    percorso = tmp_path / "summary" / "report.json"
    modulo.salva_report(dati, percorso)
    salvato = json.loads(percorso.read_text(encoding="utf-8"))
    assert salvato == dati
    assert salvato["esito_transazione"] == esito
    assert salvato["numero_avvisi"] == 2
    assert salvato["avvisi_per_tipo"] == {"porzione_assente": 2}
    assert salvato["numero_errori"] == len(dati["errori"])
    assert salvato["esecuzione_limitata"]
    assert datetime.fromisoformat(salvato["fine_utc"]).tzinfo is not None
    assert salvato["durata_secondi"] >= 0
    assert str(uuid.UUID(salvato["id_esecuzione"])) == salvato["id_esecuzione"]


def test_pubblicazione_fallita_preserva_report_precedente_e_rimuove_temporaneo(tmp_path, monkeypatch):
    percorso = tmp_path / "report.json"
    precedente = b'{"precedente": true}'
    percorso.write_bytes(precedente)

    def fallisci(*args):
        raise PermissionError("File occupato")

    monkeypatch.setattr(modulo.os, "replace", fallisci)
    dati = report(commit=True, stato="importato")
    with pytest.raises(modulo.ErroreScritturaReport, match="Esito transazione: commit") as catturato:
        modulo.salva_report(dati, percorso)
    assert catturato.value.riepilogo["commit_eseguito"]
    assert percorso.read_bytes() == precedente
    assert list(tmp_path.iterdir()) == [percorso]


def test_json_non_valido_non_sostituisce_il_report_precedente(tmp_path):
    percorso = tmp_path / "report.json"
    percorso.write_text('{"precedente": true}', encoding="utf-8")
    dati = report()
    dati["dato_non_finito"] = float("nan")
    with pytest.raises(modulo.ErroreScritturaReport):
        modulo.salva_report(dati, percorso)
    assert json.loads(percorso.read_text(encoding="utf-8")) == {"precedente": True}
    assert list(tmp_path.iterdir()) == [percorso]


def test_errore_originale_non_viene_mascherato_da_errore_del_report(tmp_path, monkeypatch):
    errore = ValueError("Sorgente non valida")

    def fallisci(*args):
        raise OSError("Scrittura fallita")

    monkeypatch.setattr(modulo.os, "replace", fallisci)
    modulo.salva_report(report(rollback=True), tmp_path / "report.json", errore_originale=errore)
    assert "Sorgente non valida" in str(errore)
    assert any("Esito transazione: rollback" in nota for nota in errore.__notes__)
    assert not list(tmp_path.iterdir())
