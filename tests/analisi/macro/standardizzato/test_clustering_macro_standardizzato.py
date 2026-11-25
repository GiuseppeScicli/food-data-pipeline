"""Gerarchico, k-means, Excel e confronto standardizzati dei macronutrienti su dati sintetici."""

import ast
import json

import numpy as np
import pandas as pd
import pytest
from openpyxl import load_workbook
from sklearn.metrics import adjusted_rand_score

from analisi.macro.clustering.gerarchico.calcolo import calcola_linkage
from analisi.macro.clustering.kmeans.calcolo import partizioni_kmeans
from analisi.macro.standardizzato import clustering_gerarchico, clustering_kmeans, confronto
from analisi.macro.standardizzato import excel_gerarchico, excel_kmeans


K_MAX = 5
N_INIT = 3


def _esegui_tutto(dati, cartella):
    """Gerarchico, k-means ed Excel come in ``esegui_tutto``, con K e n_init ridotti."""
    cartella_gerarchico = cartella / "clustering_gerarchico" / "complete"
    cartella_kmeans = cartella / "clustering_kmeans"
    gerarchico = clustering_gerarchico.esegui_clustering(dati, cartella_gerarchico)
    csv_gerarchico = clustering_gerarchico.percorsi_output(cartella_gerarchico)["csv_fusioni"]
    kmeans = clustering_kmeans.esegui_clustering(
        dati, cartella_kmeans, k_max=K_MAX, csv_gerarchico=csv_gerarchico, n_init=N_INIT,
    )
    csv_kmeans = clustering_kmeans.percorsi_output(cartella_kmeans)["csv_partizioni"]
    return gerarchico, kmeans, cartella_gerarchico, cartella_kmeans, csv_gerarchico, csv_kmeans


def _etichette(composizione_testo, codici):
    """Etichetta di cluster per codice, dalla composizione salvata come testo in un CSV."""
    per_codice = {c: j for j, cluster in enumerate(ast.literal_eval(composizione_testo)) for c in cluster}
    return [per_codice[c] for c in codici]


@pytest.mark.smoke
def test_gerarchico_produce_tutti_gli_output(tmp_path, dati):
    riepilogo = clustering_gerarchico.esegui_clustering(dati, tmp_path)
    percorsi = clustering_gerarchico.percorsi_output(tmp_path)
    assert riepilogo["stato"] == "completato"
    assert riepilogo["standardizzato"] is True
    assert riepilogo["metodo_linkage"] == "complete"
    assert riepilogo["varianza_totale"] == pytest.approx(29 / 30 * 3)
    assert riepilogo["scarto_massimo_scomposizione_varianza"] < 1e-9
    assert riepilogo["numero_dendrogrammi"] == 29
    valori = pd.read_csv(percorsi["csv_valori"], dtype={"codice_alimento": str})
    assert valori["z Lipidi (g)"].mean() == pytest.approx(0.0, abs=1e-9)
    for percorso in percorsi["grafici"].values():
        assert percorso.stat().st_size > 0
    errori = json.loads(percorsi["json_errori"].read_text(encoding="utf-8"))
    assert errori["conteggio_per_nutriente"] == {"Lipidi (g)": 1}


@pytest.mark.integration
def test_gerarchico_sui_valori_standardizzati(tmp_path, dati):
    clustering_gerarchico.esegui_clustering(dati, tmp_path)
    attesa = calcola_linkage(dati.standardizzati, "complete")
    fusioni = pd.read_csv(clustering_gerarchico.percorsi_output(tmp_path)["csv_fusioni"])
    assert np.allclose(np.sort(fusioni["distanza"].to_numpy(dtype=float)), np.sort(attesa[:, 2]))


@pytest.mark.unit
def test_metodo_non_previsto_non_esegue(tmp_path, dati):
    with pytest.raises(ValueError, match="non previsto"):
        clustering_gerarchico.esegui_clustering(dati, tmp_path, metodo="average")


@pytest.mark.regression
def test_kmeans_k2_separa_i_gruppi_proteici_solo_se_standardizzato(tmp_path, dati):
    categorie = dict(zip(dati.codici, dati.categorie))
    kmeans = clustering_kmeans.esegui_clustering(dati, tmp_path, k_max=K_MAX, n_init=N_INIT)
    assert kmeans["stato"] == "completato"
    partizioni = pd.read_csv(clustering_kmeans.percorsi_output(tmp_path)["csv_partizioni"])
    k2 = ast.literal_eval(partizioni.loc[partizioni["numero_cluster"] == 2, "composizione_cluster"].iloc[0])
    assert sorted(len({categorie[c] for c in cluster}) for cluster in k2) == [1, 1]
    # In grammi, a K = 2 i carboidrati dominano e i gruppi si mescolano.
    voci_grammi, _ = partizioni_kmeans(dati.valori_originali, dati.codici, 3, n_init=N_INIT)
    k2_grammi = voci_grammi[1]["composizione_cluster"]
    assert sorted(len({categorie[c] for c in cluster}) for cluster in k2_grammi) == [2, 2]


@pytest.mark.smoke
def test_kmeans_ed_excel_coerenti_con_i_csv(tmp_path, dati):
    _, kmeans, cartella_gerarchico, cartella_kmeans, _, _ = _esegui_tutto(dati, tmp_path)
    assert kmeans["verifica_alimenti_gerarchico"] == "coincidono"
    assert kmeans["standardizzato"] is True
    assert "standardizzati" in clustering_kmeans.percorsi_output(cartella_kmeans)["html_3d"].read_text(
        encoding="utf-8"
    )

    esito = excel_kmeans.genera_excel(dati, cartella_kmeans, k_max=K_MAX, n_init=N_INIT)
    assert esito.verifica_csv == "coincide"
    assert esito.numero_fogli == K_MAX  # Riepilogo + K = 2..5
    foglio = load_workbook(esito.percorso)["K=2"]
    intestazioni = [c.value for c in foglio[5] if c.value]
    assert intestazioni[:6] == ["Cluster", "Codice", "Nome alimento", "Categoria", "z Proteine", "z Lipidi"]
    assert "Media Proteine (g/100 g)" in intestazioni

    esito = excel_gerarchico.genera_excel(dati, cartella_gerarchico, k_max=K_MAX)
    assert esito.verifica_csv == "coincide"
    assert esito.numero_fogli == K_MAX  # Storia + K = 2..5
    assert load_workbook(esito.percorso)["K=3"]["A1"].value == "Partizione in 3 cluster (valori standardizzati)"


@pytest.mark.smoke
def test_confronto_sui_valori_standardizzati(tmp_path, dati):
    _, _, _, _, csv_gerarchico, csv_kmeans = _esegui_tutto(dati, tmp_path)
    cartella = tmp_path / "clustering_confronto"
    riepilogo = confronto.esegui_confronto(
        dati, cartella, k_max=K_MAX, csv_kmeans=csv_kmeans, csv_gerarchico=csv_gerarchico, n_init=N_INIT,
    )
    assert riepilogo["stato"] == "completato"
    assert riepilogo["verifiche"] == {"csv_kmeans": "coincide", "csv_gerarchico": "coincide"}
    assert riepilogo["standardizzato"] is True
    assert set(riepilogo["standardizzazione"]) == set(dati.variabili)
    assert [v["k"] for v in riepilogo["indici_per_k"]] == [2, 3, 4, 5]
    # L'ARI a K = 2 è quello delle partizioni standardizzate salvate nei due CSV.
    kmeans_k2 = _etichette(
        pd.read_csv(csv_kmeans).set_index("numero_cluster").at[2, "composizione_cluster"], dati.codici
    )
    fusioni = pd.read_csv(csv_gerarchico)
    gerarchico_k2 = _etichette(
        fusioni.loc[fusioni["numero_cluster"] == 2, "composizione_cluster"].iloc[0], dati.codici
    )
    assert riepilogo["indici_per_k"][0]["ari"] == pytest.approx(adjusted_rand_score(kmeans_k2, gerarchico_k2))

    percorsi = riepilogo["percorsi"]
    metadati = load_workbook(percorsi["excel"])["Metadati"]
    testi = [c.value for riga in metadati.iter_rows() for c in riga if isinstance(c.value, str)]
    assert any("valori standardizzati" in t for t in testi)
    assert not any("non standardizzati" in t for t in testi)
    pagina = open(percorsi["html_3d"], encoding="utf-8").read()
    assert "Valori standardizzati" in pagina
    assert "Proteine (z)" in pagina
