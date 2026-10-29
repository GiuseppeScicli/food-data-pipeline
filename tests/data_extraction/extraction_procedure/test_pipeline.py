"""Test dell'orchestrazione della pipeline CREA."""

import json

import pytest

from data_extraction.Crea_data.extraction_procedure import pipeline as modulo
from data_extraction.Crea_data.extraction_procedure.pipeline import (
    _carica_codici_link,
    _copia_file_snapshot,
    _crea_riepilogo_download_interrotto,
    _crea_snapshot,
    _pubblica_directory_snapshot,
    crea_snapshot_iniziale,
    esegui_pipeline,
)


pytestmark = pytest.mark.unit


def test_carica_codici_link_restituisce_i_codici_nell_ordine_del_catalogo(
    monkeypatch,
    cataloghi_pipeline,
):
    monkeypatch.setattr(modulo, "PERCORSO_LINK", cataloghi_pipeline["valido"])

    assert _carica_codici_link() == cataloghi_pipeline["codici"]


def test_carica_codici_link_rifiuta_catalogo_vuoto(
    monkeypatch,
    cataloghi_pipeline,
):
    monkeypatch.setattr(modulo, "PERCORSO_LINK", cataloghi_pipeline["vuoto"])

    with pytest.raises(ValueError, match="vuota o non valida"):
        _carica_codici_link()


def test_copia_file_snapshot_preserva_il_percorso_relativo(
    monkeypatch,
    dati_copia_snapshot,
):
    monkeypatch.setattr(modulo, "RAW_DATA_DIR", dati_copia_snapshot["raw"])

    _copia_file_snapshot(
        dati_copia_snapshot["sorgente"],
        dati_copia_snapshot["snapshot"],
    )

    assert dati_copia_snapshot["destinazione"].read_text(encoding="utf-8") == (
        dati_copia_snapshot["sorgente"].read_text(encoding="utf-8")
    )


def test_copia_file_snapshot_rifiuta_sorgente_assente(
    monkeypatch,
    dati_copia_snapshot,
):
    monkeypatch.setattr(modulo, "RAW_DATA_DIR", dati_copia_snapshot["raw"])

    with pytest.raises(FileNotFoundError, match="File obbligatorio assente"):
        _copia_file_snapshot(
            dati_copia_snapshot["raw"] / "assente.json",
            dati_copia_snapshot["snapshot"],
        )


def test_pubblica_directory_snapshot_rinomina_la_directory(
    directory_pubblicazione_snapshot,
):
    _pubblica_directory_snapshot(
        directory_pubblicazione_snapshot["temporanea"],
        directory_pubblicazione_snapshot["finale"],
    )

    assert directory_pubblicazione_snapshot["finale"].is_dir()
    assert not directory_pubblicazione_snapshot["temporanea"].exists()
    assert (
        directory_pubblicazione_snapshot["finale"] / "manifest_snapshot.json"
    ).is_file()


def test_crea_snapshot_archivia_dataset_e_manifest(
    monkeypatch,
    scenario_snapshot_pipeline,
):
    for nome, percorso in scenario_snapshot_pipeline["percorsi"].items():
        monkeypatch.setattr(modulo, nome, percorso)

    risultato = _crea_snapshot(
        scenario_snapshot_pipeline["riepilogo"],
        scenario_snapshot_pipeline["codici"],
    )

    snapshot = scenario_snapshot_pipeline["percorsi"]["SNAPSHOTS_DIR"] / (
        risultato["id_snapshot"]
    )
    manifest = json.loads(
        (snapshot / "manifest_snapshot.json").read_text(encoding="utf-8")
    )
    assert risultato["snapshot_creato"] is True
    assert snapshot.is_dir()
    assert manifest["codici_alimento"] == scenario_snapshot_pipeline["codici"]
    assert manifest["hash_lista_link"] == "sha256:prova"
    assert (snapshot / "html_foods" / "000001.html").is_file()
    assert (snapshot / "composition" / "alimento_000002.csv").is_file()
    assert not list(snapshot.parent.glob(".*.tmp-*"))


def test_crea_snapshot_iniziale_pubblica_baseline_valida(
    monkeypatch,
    scenario_snapshot_pipeline,
):
    for nome, percorso in scenario_snapshot_pipeline["percorsi"].items():
        monkeypatch.setattr(modulo, nome, percorso)

    risultato = crea_snapshot_iniziale()

    riepilogo = json.loads(
        scenario_snapshot_pipeline["percorsi"]["IMPORT_SUMMARY_FILE"].read_text(
            encoding="utf-8"
        )
    )
    assert risultato["snapshot_creato"] is True
    assert riepilogo["baseline_iniziale"] is True
    assert riepilogo["snapshot_creato"] is True
    assert riepilogo["id_snapshot"] == risultato["id_snapshot"]


def test_crea_riepilogo_download_interrotto_separa_fasi_non_eseguite(
    risultato_download_interrotto,
):
    risultato = _crea_riepilogo_download_interrotto(
        risultato_download_interrotto
    )

    assert risultato["stato_pipeline"] == "interrotta_download_incompleto"
    assert risultato["esecuzione_limitata"] is True
    assert risultato["limite_alimenti"] == 2
    assert risultato["download_html_completo"] is False
    assert risultato["anagrafiche_valide"] is None
    assert risultato["composizioni_importate"] is None
    assert risultato["codici_download_falliti"] == ["000002"]
    assert risultato["report_errori"]["codici_link_non_validi"] is None


def test_esegui_pipeline_limitata_coordina_lo_stesso_sottoinsieme(
    monkeypatch,
    scenario_pipeline_limitata,
):
    chiamate = []
    riepiloghi_salvati = []
    monkeypatch.setattr(
        modulo,
        "pagine_html_foods",
        lambda **opzioni: chiamate.append(("download", opzioni))
        or scenario_pipeline_limitata["download"],
    )
    monkeypatch.setattr(
        modulo,
        "_carica_codici_link",
        lambda: scenario_pipeline_limitata["codici_catalogo"],
    )
    monkeypatch.setattr(
        modulo,
        "importazione_alimenti",
        lambda codici, restituisci_dettagli: chiamate.append(
            ("anagrafica", codici, restituisci_dettagli)
        )
        or scenario_pipeline_limitata["anagrafica"],
    )
    monkeypatch.setattr(
        modulo,
        "importa_dati_alimenti",
        lambda codici: chiamate.append(("composizione", codici))
        or scenario_pipeline_limitata["composizione"],
    )
    monkeypatch.setattr(
        modulo,
        "genera_confronto_versione_precedente",
        lambda: pytest.fail("il confronto non deve essere eseguito"),
    )
    monkeypatch.setattr(
        modulo,
        "_crea_snapshot",
        lambda *args: pytest.fail("lo snapshot non deve essere creato"),
    )
    monkeypatch.setattr(
        modulo,
        "salva_json",
        lambda dati, percorso: riepiloghi_salvati.append((dati.copy(), percorso)),
    )

    risultato = esegui_pipeline(modalita_link="aggiorna", limite=2)

    assert chiamate == [
        (
            "download",
            {
                "restituisci_dettagli": True,
                "modalita_link": "aggiorna",
                "limite": 2,
            },
        ),
        ("anagrafica", ["000001", "000002"], True),
        ("composizione", ["000001", "000002"]),
    ]
    assert risultato["esecuzione_limitata"] is True
    assert risultato["limite_alimenti"] == 2
    assert risultato["link_totali"] == 2
    assert risultato["motivo_confronto_non_eseguito"] == "esecuzione_limitata"
    assert risultato["motivo_snapshot_non_creato"] == "esecuzione_limitata"
    assert risultato["codici_validi"] == ["000001", "000002"]
    assert riepiloghi_salvati[-1][0] == risultato


def test_esegui_pipeline_rifiuta_limite_non_positivo():
    with pytest.raises(ValueError, match="maggiore di zero"):
        esegui_pipeline(limite=0)
