"""Esecuzione completa del clustering gerarchico dei minerali su dati sintetici, con output in tmp_path."""

import json

import numpy as np
import pandas as pd
import pytest

from analisi.macro.clustering.gerarchico.calcolo import calcola_linkage
from analisi.minerali.clustering.gerarchico import clustering_gerarchico as modulo
from analisi.minerali.pca.caricamento import MINERALI_PCA


pytestmark = pytest.mark.smoke


@pytest.mark.parametrize("metodo", ["complete", "ward"])
def test_produce_tutti_gli_output(tmp_path, dati_sintetici, metodo):
    riepilogo = modulo.esegui_clustering(dati_sintetici(), tmp_path, metodo=metodo)
    percorsi = modulo.percorsi_output(tmp_path)

    assert riepilogo["stato"] == "completato"
    assert riepilogo["metodo_linkage"] == metodo
    assert riepilogo["standardizzato"] is True
    assert riepilogo["minerali"] == list(MINERALI_PCA)
    assert riepilogo["numero_alimenti_utilizzati"] == 24
    assert riepilogo["numero_alimenti_esclusi_per_dati"] == 2
    assert riepilogo["alimenti_esclusi_per_motivo"] == {"corpominerale_assente": 1, "riga_nutriente_assente": 1}
    assert riepilogo["scomposizione_varianza_verificata"] is True
    assert riepilogo["scarto_massimo_scomposizione_varianza"] < 1e-9
    # Varianze con divisore n sui dati standardizzati con n − 1: (n − 1) / n × 5.
    assert riepilogo["varianza_totale"] == pytest.approx(23 / 24 * 5)
    assert riepilogo["numero_fusioni"] == 23
    assert riepilogo["numero_dendrogrammi"] == 23  # K = 2..24
    quote = [s["quota_varianza_non_standardizzata"] for s in riepilogo["statistiche_descrittive"].values()]
    assert sum(quote) == pytest.approx(1.0)
    assert riepilogo["statistiche_descrittive"]["Ferro (mg)"]["alimenti_con_tracce"] == 1

    valori = pd.read_csv(percorsi["csv_valori"], dtype={"codice_alimento": str})
    assert valori["z Sodio (mg)"].mean() == pytest.approx(0.0, abs=1e-9)
    assert valori["z Sodio (mg)"].std(ddof=1) == pytest.approx(1.0)
    fusioni = pd.read_csv(percorsi["csv_fusioni"])
    assert len(fusioni) == 23
    for percorso in percorsi["grafici"].values():
        assert percorso.stat().st_size > 0
    assert len(list(percorsi["dendrogrammi"].glob("*.png"))) == 23
    errori = json.loads(percorsi["json_errori"].read_text(encoding="utf-8"))
    assert errori["conteggio_per_minerale"] == {"Sodio (mg)": 1}


def test_clustering_sui_valori_standardizzati(tmp_path, dati_sintetici):
    # Con i valori in mg il sodio dominerebbe; con gli z le distanze dei tre gruppi sono bilanciate.
    dati = dati_sintetici()
    modulo.esegui_clustering(dati, tmp_path, metodo="ward")
    standardizzati, _, _ = modulo.standardizza_minerali(dati)
    attesa = calcola_linkage(standardizzati, "ward")
    fusioni = pd.read_csv(modulo.percorsi_output(tmp_path)["csv_fusioni"])
    assert len(fusioni) == len(attesa)
    assert np.allclose(np.sort(fusioni["distanza"].to_numpy(dtype=float)), np.sort(attesa[:, 2]))


def test_ward_separa_i_tre_gruppi_a_k3(tmp_path, dati_sintetici):
    from analisi.minerali.clustering.gerarchico.excel_cluster import costruisci_storia

    dati = dati_sintetici()
    storia, _ = costruisci_storia(dati, 4, metodo="ward")
    categorie = dict(zip(dati.valori["codice_alimento"], dati.valori["categoria"]))
    k3 = next(v for v in storia if v["k"] == 3)["composizione"]
    assert sorted(len({categorie[c] for c in cluster}) for cluster in k3) == [1, 1, 1]


def test_metodo_non_previsto_non_esegue(tmp_path, dati_sintetici):
    with pytest.raises(ValueError, match="non previsto"):
        modulo.esegui_clustering(dati_sintetici(), tmp_path, metodo="average")
    salvato = json.loads(modulo.percorsi_output(tmp_path)["json_riepilogo"].read_text(encoding="utf-8"))
    assert salvato["stato"] == "non_eseguito"


def test_meno_di_due_alimenti_non_esegue(tmp_path, dati_sintetici):
    with pytest.raises(ValueError, match="meno di due"):
        modulo.esegui_clustering(dati_sintetici(1), tmp_path)


def test_minerale_costante_registra_stato_fallito(tmp_path, dati_sintetici):
    dati = dati_sintetici()
    dati.valori["Calcio (mg)"] = 5.0
    with pytest.raises(ValueError, match="Varianza nulla"):
        modulo.esegui_clustering(dati, tmp_path)
    salvato = json.loads(modulo.percorsi_output(tmp_path)["json_riepilogo"].read_text(encoding="utf-8"))
    assert salvato["stato"] == "fallito"
    assert "VarianzaNullaError" in salvato["motivo"]


def test_riga_di_comando_esegue_entrambi_i_metodi(tmp_path, dati_sintetici, monkeypatch, capsys):
    monkeypatch.setattr(modulo, "carica_dati_pca_minerali", lambda: dati_sintetici())
    assert modulo.main(["--tutti", "--cartella-base", str(tmp_path)]) == 0
    for metodo in ("complete", "ward"):
        riepilogo = json.loads((tmp_path / metodo / "riepilogo.json").read_text(encoding="utf-8"))
        assert riepilogo["metodo_linkage"] == metodo
    uscita = capsys.readouterr().out
    assert "Clustering complete completato" in uscita and "Clustering ward completato" in uscita
