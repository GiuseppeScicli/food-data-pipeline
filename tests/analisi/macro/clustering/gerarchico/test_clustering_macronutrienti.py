"""Esecuzione completa del clustering su dati sintetici, con output in tmp_path."""

import json

import pandas as pd
import pytest

from analisi.macro.clustering.gerarchico import clustering_gerarchico as modulo
from analisi.macro.clustering.gerarchico.caricamento import MACRONUTRIENTI, DatiMacronutrienti


pytestmark = pytest.mark.smoke


def _dati(numero_alimenti=8):
    righe = []
    for i in range(numero_alimenti):
        righe.append({
            "codice_alimento": f"{i:06d}",
            "nome_alimento": f"Alimento {i}",
            "Proteine (g)": float(i % 3) * 10,
            "Lipidi (g)": float(i % 2) * 20,
            "Carboidrati disponibili (g)": float(i) * 5,
        })
    valori = pd.DataFrame(righe, columns=["codice_alimento", "nome_alimento", *MACRONUTRIENTI])
    esclusi = [{
        "codice_alimento": "999999", "nome_alimento": "Escluso", "nutriente": "Lipidi (g)",
        "motivo": "valore_mancante", "descrizione_motivo": "x", "valore_originale": "-",
    }]
    return DatiMacronutrienti(
        valori=valori, esclusi=esclusi, numero_alimenti_anagrafica=12,
        numero_alimenti_cotti=3, numero_tracce=dict.fromkeys(MACRONUTRIENTI, 0),
        esclusi_per_categoria={"Bevande alcoliche": 2},
    )


def test_produce_tutti_gli_output(tmp_path):
    riepilogo = modulo.esegui_clustering(_dati(), tmp_path)
    percorsi = modulo.percorsi_output(tmp_path)

    assert riepilogo["stato"] == "completato"
    assert riepilogo["standardizzato"] is False
    assert riepilogo["numero_alimenti_utilizzati"] == 8
    assert riepilogo["numero_alimenti_esclusi_per_dati"] == 1
    assert riepilogo["categorie_escluse"] == ["Bevande alcoliche"]
    assert riepilogo["numero_alimenti_esclusi_per_categoria"] == {"Bevande alcoliche": 2}
    assert riepilogo["nutrienti"] == list(MACRONUTRIENTI)
    assert riepilogo["scomposizione_varianza_verificata"] is True
    assert riepilogo["numero_dendrogrammi"] == 7  # K = 2..8
    quote = [s["quota_varianza_totale"] for s in riepilogo["statistiche_descrittive"].values()]
    assert sum(quote) == pytest.approx(1.0)

    fusioni = pd.read_csv(percorsi["csv_fusioni"])
    assert len(fusioni) == 7
    assert {"cluster_sinistro", "nomi_cluster_sinistro", "composizione_cluster",
            "nomi_composizione_cluster", "varianza_totale"} <= set(fusioni.columns)
    for percorso in percorsi["grafici"].values():
        assert percorso.stat().st_size > 0
    assert len(list(percorsi["dendrogrammi"].glob("dendrogramma_*_cluster.png"))) == 7

    salvato = json.loads(percorsi["json_riepilogo"].read_text(encoding="utf-8"))
    assert salvato["stato"] == "completato"
    errori = json.loads(percorsi["json_errori"].read_text(encoding="utf-8"))
    assert errori["numero_alimenti_esclusi"] == 1
    assert errori["esclusi"][0]["motivo"] == "valore_mancante"


def test_meno_di_due_alimenti_non_esegue_e_lo_registra(tmp_path):
    with pytest.raises(ValueError, match="meno di due"):
        modulo.esegui_clustering(_dati(1), tmp_path)
    salvato = json.loads(modulo.percorsi_output(tmp_path)["json_riepilogo"].read_text(encoding="utf-8"))
    assert salvato["stato"] == "non_eseguito"


def test_errore_durante_il_calcolo_registra_stato_fallito(tmp_path, monkeypatch):
    def guasto(*_args, **_kwargs):
        raise RuntimeError("guasto simulato")

    monkeypatch.setattr(modulo, "grafici_indicatori", guasto)
    with pytest.raises(RuntimeError, match="guasto simulato"):
        modulo.esegui_clustering(_dati(), tmp_path)
    salvato = json.loads(modulo.percorsi_output(tmp_path)["json_riepilogo"].read_text(encoding="utf-8"))
    assert salvato["stato"] == "fallito"
    assert "guasto simulato" in salvato["motivo"]


def test_riga_di_comando_usa_la_cartella_indicata(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(modulo, "carica_macronutrienti", lambda: _dati())
    assert modulo.main(["--cartella-output", str(tmp_path / "out")]) == 0
    assert (tmp_path / "out" / "riepilogo.json").is_file()
    assert "Clustering completato: 8 alimenti" in capsys.readouterr().out
