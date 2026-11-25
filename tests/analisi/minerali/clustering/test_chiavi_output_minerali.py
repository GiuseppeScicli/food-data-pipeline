"""Regressione: dopo il passaggio al modulo comune gli output dei minerali hanno le stesse chiavi e testi.

Le liste attese sono state prese dagli output della PCA, del clustering e del
confronto dei minerali prodotti prima del refactoring (``analisi.comune``).
"""

import json

import pytest
from openpyxl import load_workbook

from analisi.minerali.clustering.confronto_complete_vs_ward import confronto
from analisi.minerali.clustering.gerarchico.clustering_gerarchico import esegui_clustering
from analisi.minerali.pca.pca import esegui_analisi_pca


pytestmark = pytest.mark.regression

CHIAVI_ERRORI = [
    "numero_alimenti_esclusi", "numero_valori_problematici", "conteggio_per_motivo",
    "alimenti_per_motivo", "conteggio_per_minerale", "descrizione_motivi", "esclusi",
]
CHIAVI_STATISTICHE = [
    "media", "mediana", "deviazione_standard", "minimo", "massimo",
    "quota_varianza_non_standardizzata", "alimenti_con_valore_zero", "alimenti_con_tracce",
]
CHIAVI_PCA = [
    "stato", "motivo", "tipo_analisi", "eseguito_il", "implementazione", "standardizzato", "centrato",
    "metodo_standardizzazione", "unita", "minerali", "valore_tracce", "imputazione",
    "numero_alimenti_anagrafica", "numero_alimenti_cotti_esclusi", "numero_alimenti_non_cotti",
    "numero_alimenti_esclusi_per_dati", "numero_alimenti_utilizzati", "esclusi_per_motivo",
    "alimenti_esclusi_per_motivo", "valori_mancanti_per_minerale", "alimenti_utilizzati_per_categoria",
    "percorsi", "statistiche_descrittive", "standardizzazione", "matrice_correlazione", "risultati",
    "biplot", "biplot_3d",
]
CHIAVI_CLUSTERING = [
    "stato", "motivo", "tipo_clustering", "eseguito_il", "metodo_linkage", "metrica", "standardizzato",
    "metodo_standardizzazione", "unita", "minerali", "valore_tracce", "imputazione",
    "numero_alimenti_anagrafica", "numero_alimenti_cotti_esclusi", "numero_alimenti_non_cotti",
    "categorie_escluse", "numero_alimenti_esclusi_per_dati", "numero_alimenti_utilizzati",
    "esclusi_per_motivo", "alimenti_esclusi_per_motivo", "valori_mancanti_per_minerale",
    "alimenti_utilizzati_per_categoria", "statistiche_descrittive", "percorsi", "standardizzazione",
    "varianza_totale", "nota_varianza", "scomposizione_varianza_verificata",
    "scarto_massimo_scomposizione_varianza", "numero_fusioni", "numero_dendrogrammi",
]
CHIAVI_CONFRONTO = [
    "stato", "motivo", "tipo_analisi", "eseguito_il", "commit_git", "k_minimo", "k_massimo", "metodi",
    "dati", "indici", "lettura_convenzionale", "soglia_jaccard_abbinamento_debole",
    "versione_scikit_learn", "numero_alimenti_utilizzati", "csv_fusioni", "percorsi", "verifiche",
    "indici_per_k", "k_ari_massimo", "k_ami_massimo", "numero_fogli_excel", "abbinamenti_per_k",
    "numero_fogli_excel_abbinamenti", "grafico_3d",
]


def _leggi(percorso):
    return json.loads(percorso.read_text(encoding="utf-8"))


def test_pca_e_clustering_mantengono_le_chiavi(tmp_path, dati_sintetici):
    dati = dati_sintetici()
    esegui_analisi_pca(dati, tmp_path / "pca")
    esegui_clustering(dati, tmp_path / "gerarchico")
    for cartella, chiavi in (("pca", CHIAVI_PCA), ("gerarchico", CHIAVI_CLUSTERING)):
        riepilogo = _leggi(tmp_path / cartella / "riepilogo.json")
        errori = _leggi(tmp_path / cartella / "errori.json")
        assert list(riepilogo) == chiavi
        assert list(errori) == CHIAVI_ERRORI
        assert errori["conteggio_per_minerale"] == {"Sodio (mg)": 1}
        assert riepilogo["valori_mancanti_per_minerale"] == {"Sodio (mg)": 1}
        assert errori["esclusi"][1]["minerale"] == "Sodio (mg)"
        assert list(riepilogo["statistiche_descrittive"]["Ferro (mg)"]) == CHIAVI_STATISTICHE
        assert riepilogo["statistiche_descrittive"]["Ferro (mg)"]["alimenti_con_tracce"] == 1


def test_confronto_mantiene_chiavi_e_testi(tmp_path, dati_sintetici):
    riepilogo = confronto.esegui_confronto(dati_sintetici(), tmp_path, k_min=2, k_max=4)
    salvato = _leggi(tmp_path / "riepilogo.json")
    assert list(salvato) == CHIAVI_CONFRONTO
    assert riepilogo["dati"] == (
        "cinque minerali standardizzati, distanza euclidea, stessi alimenti della PCA dei minerali"
    )
    assert riepilogo["grafico_3d"]["nota"] == (
        "punteggi PC1–PC3 della PCA dei minerali standardizzati, ricalcolati sugli stessi alimenti"
    )
    percorsi = confronto.percorsi_output(tmp_path, 2, 4)
    metadati = {r[0].value: r[1].value for r in load_workbook(percorsi["excel"])["Metadati"].iter_rows()}
    assert metadati["Righe"] == "gerarchico, linkage complete, distanza euclidea, minerali standardizzati"
    assert metadati["Minerali"] == "Calcio (mg), Ferro (mg), Fosforo (mg), Potassio (mg), Sodio (mg)"
    abbinamenti = load_workbook(percorsi["excel_abbinamenti"])
    assert "Medie in mg per 100 g." in abbinamenti["Riepilogo abbinamenti"]["A2"].value
    assert "Valori in mg per 100 g." in abbinamenti["K=2"]["A2"].value
    html = percorsi["html_3d"].read_text(encoding="utf-8")
    assert "<title>Confronto 3D dei cluster dei minerali</title>" in html
    assert "Confronto 3D dei cluster abbinati: complete vs ward (minerali)" in html
    assert "prime tre componenti principali dei cinque minerali standardizzati, stessa scala" in html
