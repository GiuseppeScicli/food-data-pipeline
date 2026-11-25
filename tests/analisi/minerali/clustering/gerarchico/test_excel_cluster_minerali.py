"""Excel delle partizioni del clustering dei minerali: struttura, valori, coerenza con il CSV."""

import numpy as np
import pytest
from openpyxl import load_workbook

from analisi.minerali.clustering.gerarchico import excel_cluster as modulo
from analisi.minerali.clustering.gerarchico.clustering_gerarchico import esegui_clustering, standardizza_minerali
from analisi.minerali.pca.caricamento import MINERALI_PCA


P = len(MINERALI_PCA)
N = 24


@pytest.mark.smoke
@pytest.mark.parametrize("metodo", ["complete", "ward"])
def test_excel_generato_e_coerente_con_il_csv(tmp_path, dati_sintetici, metodo):
    dati = dati_sintetici()
    esegui_clustering(dati, tmp_path, metodo=metodo)
    esito = modulo.genera_excel(dati, tmp_path, k_min=2, k_max=5, metodo=metodo)

    assert esito.verifica_csv == modulo.CSV_COINCIDE
    assert esito.percorso == tmp_path / "fusioni_clustering" / "composizione_cluster_K2_K5_gerarchico.xlsx"
    libro = load_workbook(esito.percorso)
    assert libro.sheetnames == ["Storia", "K=2", "K=3", "K=4", "K=5"]
    foglio = libro["K=4"]
    codici = [foglio.cell(r, 2).value for r in range(6, 6 + N)]
    assert sorted(codici) == sorted(dati.valori["codice_alimento"])
    assert {foglio.cell(r, 1).value for r in range(6, 6 + N)} == {1, 2, 3, 4}


@pytest.mark.unit
def test_fogli_k_con_valori_z_mg_e_medie_in_mg(tmp_path, dati_sintetici):
    dati = dati_sintetici()
    storia, standardizzati = modulo.costruisci_storia(dati, 3, metodo="ward")
    percorso = tmp_path / "x.xlsx"
    modulo.scrivi_excel(storia, dati, standardizzati, percorso)
    foglio = load_workbook(percorso)["K=3"]

    titoli = [foglio.cell(5, c).value for c in range(1, 5 + 2 * P)]
    assert titoli[4] == "z Calcio" and titoli[4 + P] == "Calcio (mg/100 g)"
    posizione = {c: i for i, c in enumerate(dati.valori["codice_alimento"])}
    codice = foglio.cell(6, 2).value
    i = posizione[codice]
    assert foglio.cell(6, 5).value == pytest.approx(standardizzati[i, 0])
    assert foglio.cell(6, 5 + P).value == pytest.approx(dati.valori.iloc[i]["Calcio (mg)"])

    inizio = 5 + 2 * P + 1
    riepilogo = [foglio.cell(5, inizio + j).value for j in range(3 * P + 5)]
    assert riepilogo[0] == "Cluster" and riepilogo[-1] == "Origine"
    assert riepilogo[2 + 2 * P + 2] == "Media Calcio (mg/100 g)"
    voce = next(v for v in storia if v["k"] == 3)
    for numero, cluster in enumerate(voce["composizione"], start=1):
        indici = [posizione[c] for c in cluster]
        assert foglio.cell(5 + numero, inizio + 1).value == len(cluster)
        media_z = foglio.cell(5 + numero, inizio + 2).value
        assert media_z == pytest.approx(standardizzati[indici, 0].mean())
        media_mg = foglio.cell(5 + numero, inizio + 2 + 2 * P + 2).value
        assert media_mg == pytest.approx(dati.valori.iloc[indici]["Calcio (mg)"].mean())


@pytest.mark.unit
def test_storia_usa_la_stessa_standardizzazione_della_pca(dati_sintetici):
    dati = dati_sintetici()
    _, standardizzati = modulo.costruisci_storia(dati, 3)
    attesi, _, _ = standardizza_minerali(dati)
    assert np.allclose(standardizzati, attesi)
    assert np.allclose(standardizzati.std(axis=0, ddof=1), 1)


@pytest.mark.unit
def test_k_max_non_valido(dati_sintetici):
    with pytest.raises(ValueError, match="k_max"):
        modulo.costruisci_storia(dati_sintetici(), 1)
    with pytest.raises(ValueError, match="k_min"):
        modulo.genera_excel(dati_sintetici(), "x", k_min=5, k_max=3)
