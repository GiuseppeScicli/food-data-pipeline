"""Test del confronto tra versioni dei dati CREA."""

import json

import pytest

from data_extraction.Crea_data.extraction_phases.version_comparison import (
    _calcola_hash_file,
    _carica_composizione,
    _carica_csv_per_chiave,
    _carica_json_dizionario,
    _carica_link_per_codice,
    _codice_da_link,
    _confronta_composizioni,
    _confronta_dizionari,
    _contiene_differenze,
    _percorso_archiviato,
    _ultimo_snapshot,
    approfondisci_confronto_dati_estratti,
    genera_confronto_versione_precedente,
)


pytestmark = pytest.mark.unit


def test_codice_da_link_gestisce_slash_finale(dati_link_versioni):
    assert _codice_da_link(dati_link_versioni["validi"][0]) == "000001"
    assert _codice_da_link(dati_link_versioni["validi"][1]) == "PC2"


def test_carica_link_per_codice_indicizza_catalogo(dati_link_versioni):
    assert _carica_link_per_codice(dati_link_versioni["percorso_valido"]) == (
        dati_link_versioni["attesi"]
    )


def test_carica_link_per_codice_rifiuta_cataloghi_non_validi(
    dati_link_versioni,
):
    for percorso in dati_link_versioni["percorsi_non_validi"].values():
        with pytest.raises(ValueError):
            _carica_link_per_codice(percorso)


def test_calcola_hash_file_restituisce_sha256_atteso(file_hash_versione):
    assert _calcola_hash_file(file_hash_versione["percorso"]) == (
        file_hash_versione["hash"]
    )


def test_carica_csv_per_chiave_preserva_stringhe_e_omette_campi_vuoti(
    dati_loader_versioni,
):
    risultato = _carica_csv_per_chiave(
        dati_loader_versioni["csv_valido"], "Codice Alimento"
    )

    assert risultato == {
        "000001": {"Codice Alimento": "000001", "Nome": "Mela"},
        "000002": {
            "Codice Alimento": "000002",
            "Nome": "Pera",
            "Nota": "Italia",
        },
    }


def test_carica_csv_per_chiave_rifiuta_chiave_assente_o_duplicata(
    dati_loader_versioni,
):
    with pytest.raises(ValueError, match="Campo .* assente"):
        _carica_csv_per_chiave(
            dati_loader_versioni["csv_senza_chiave"], "Codice Alimento"
        )

    with pytest.raises(ValueError, match="Chiave assente o duplicata"):
        _carica_csv_per_chiave(
            dati_loader_versioni["csv_duplicato"], "Codice Alimento"
        )


def test_carica_json_dizionario_valida_la_radice(dati_loader_versioni):
    assert _carica_json_dizionario(dati_loader_versioni["json_valido"]) == {
        "000001": {"FRUTTA": "A0001"}
    }

    with pytest.raises(ValueError, match="Dizionario JSON non valido"):
        _carica_json_dizionario(dati_loader_versioni["json_non_valido"])


def test_carica_composizione_indicizza_per_identita_semantica(
    dati_loader_composizione,
):
    risultato = _carica_composizione(
        dati_loader_composizione["valido"], "000001"
    )

    assert set(risultato) == {
        ("Proteine", "g", "corponutriente"),
        ("Calcio", "mg", "corpominerali"),
    }
    assert risultato[("Proteine", "g", "corponutriente")][
        "valore_100g"
    ] == "10"


def test_carica_composizione_rifiuta_schema_o_nutrienti_duplicati(
    dati_loader_composizione,
):
    with pytest.raises(ValueError, match="Campi identità mancanti"):
        _carica_composizione(
            dati_loader_composizione["senza_identita"], "000001"
        )

    with pytest.raises(ValueError, match="Nutriente duplicato"):
        _carica_composizione(dati_loader_composizione["duplicato"], "000001")


def test_confronta_dizionari_classifica_le_differenze(
    dati_confronti_versioni,
):
    risultato = _confronta_dizionari(
        dati_confronti_versioni["dizionario_precedente"],
        dati_confronti_versioni["dizionario_corrente"],
        campi_ignorati=("ignorato",),
    )

    assert risultato == {
        "aggiunti": {"c": "4"},
        "rimossi": {"a": "1"},
        "modificati": {"b": {"precedente": "2", "corrente": "3"}},
    }


def test_contiene_differenze_rileva_categorie_non_vuote():
    assert _contiene_differenze(
        {"aggiunti": {}, "rimossi": [], "modificati": {"nome": "nuovo"}}
    ) is True
    assert _contiene_differenze(
        {"aggiunti": {}, "rimossi": [], "modificati": {}}
    ) is False


def test_confronta_composizioni_classifica_nutrienti(
    dati_confronti_versioni,
):
    risultato = _confronta_composizioni(
        dati_confronti_versioni["composizione_precedente"],
        dati_confronti_versioni["composizione_corrente"],
    )

    assert [elemento["identita"]["descrizione"] for elemento in risultato["aggiunti"]] == [
        "Ferro"
    ]
    assert [elemento["identita"]["descrizione"] for elemento in risultato["rimossi"]] == [
        "Calcio"
    ]
    assert risultato["modificati"] == [{
        "identita": {
            "descrizione": "Proteine",
            "unita_misura": "g",
            "tipo_nutriente": "corponutriente",
        },
        "differenze": {
            "aggiunti": {},
            "rimossi": {},
            "modificati": {
                "valore_100g": {"precedente": "10", "corrente": "11"}
            },
        },
    }]


def test_ultimo_snapshot_ignora_directory_incomplete_e_temporanee(
    directory_snapshot_versioni,
    tmp_path,
):
    assert _ultimo_snapshot(directory_snapshot_versioni["directory"]) == (
        directory_snapshot_versioni["ultimo"]
    )
    assert _ultimo_snapshot(tmp_path / "inesistente") is None


def test_percorso_archiviato_ricostruisce_il_percorso_relativo(tmp_path):
    raw = tmp_path / "raw"
    corrente = raw / "food_data" / "foods.csv"
    snapshot = tmp_path / "snapshot"

    assert _percorso_archiviato(corrente, snapshot, raw) == (
        snapshot / "food_data" / "foods.csv"
    )

    with pytest.raises(ValueError, match="Percorso esterno"):
        _percorso_archiviato(tmp_path / "esterno.csv", snapshot, raw)


def test_genera_confronto_versione_precedente_classifica_link_e_html(
    scenario_confronto_versione,
):
    risultato = genera_confronto_versione_precedente(
        percorso_links=scenario_confronto_versione["percorso_links"],
        directory_html=scenario_confronto_versione["html_correnti"],
        directory_snapshots=scenario_confronto_versione["snapshots"],
        percorso_report=scenario_confronto_versione["report"],
        raw_data_dir=scenario_confronto_versione["raw"],
    )

    assert risultato["snapshot_precedente"] == "2026-01-01"
    assert risultato["link"] == {
        "aggiunti": [{
            "codice": "003",
            "link": "https://example.test/alimenti/003",
        }],
        "rimossi": [{
            "codice": "004",
            "link": "https://example.test/alimenti/004",
        }],
        "modificati": [{
            "codice": "002",
            "link_precedente": "https://old.test/alimenti/002",
            "link_corrente": "https://new.test/alimenti/002",
        }],
        "invariati": 2,
    }
    assert risultato["html"]["nuovi"] == ["003"]
    assert risultato["html"]["rimossi"] == ["004"]
    assert [elemento["codice"] for elemento in risultato["html"]["modificati"]] == [
        "002"
    ]
    assert risultato["html"]["invariati"] == 1
    assert risultato["html"]["assenti_in_entrambe"] == ["005"]
    assert json.loads(
        scenario_confronto_versione["report"].read_text(encoding="utf-8")
    ) == risultato


def test_approfondisci_confronto_dati_estratti_confronta_nuovi_e_modificati(
    scenario_approfondimento_versione,
):
    risultato = approfondisci_confronto_dati_estratti(
        scenario_approfondimento_versione["report"],
        percorso_anagrafica=scenario_approfondimento_versione["anagrafica"],
        percorso_langual=scenario_approfondimento_versione["langual"],
        directory_composizioni=scenario_approfondimento_versione[
            "composizioni"
        ],
        directory_snapshots=scenario_approfondimento_versione["snapshots"],
        percorso_report=scenario_approfondimento_versione["percorso_report"],
        raw_data_dir=scenario_approfondimento_versione["raw"],
    )

    confronto = risultato["confronto_dati_estratti"]
    assert confronto["codici_analizzati"] == ["002", "003"]
    assert confronto["codici_con_dati_modificati"] == ["002", "003"]
    assert confronto["codici_senza_dati_modificati"] == []
    assert confronto["codici_html_rimossi"] == ["004"]
    assert confronto["dettagli"]["002"]["tipo_html"] == "modificato"
    assert confronto["dettagli"]["003"]["tipo_html"] == "nuovo"
    assert confronto["dettagli"]["002"]["anagrafica"]["modificati"] == {
        "Nome": {"precedente": "Pera", "corrente": "Pera nuova"}
    }
    assert confronto["dettagli"]["002"]["composizione"]["modificati"]
    assert scenario_approfondimento_versione["percorso_report"].is_file()


def test_approfondisci_confronto_dati_estratti_evita_letture_se_invariato(
    tmp_path,
):
    report = {
        "confronto_completato": True,
        "html": {"nuovi": [], "modificati": [], "rimossi": ["004"]},
    }

    risultato = approfondisci_confronto_dati_estratti(
        report,
        percorso_anagrafica=tmp_path / "inesistente.csv",
        percorso_report=tmp_path / "report.json",
    )

    assert risultato["confronto_dati_estratti"]["codici_analizzati"] == []
    assert risultato["confronto_dati_estratti"]["codici_html_rimossi"] == [
        "004"
    ]
