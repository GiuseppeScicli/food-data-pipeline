"""PCA standardizzata dei macronutrienti su dati sintetici, con output in tmp_path."""

import json

import numpy as np
import pandas as pd
import pytest
from openpyxl import load_workbook

from analisi.macro.standardizzato import pca as modulo


pytestmark = pytest.mark.smoke


def test_produce_tutti_gli_output(tmp_path, dati):
    riepilogo = modulo.esegui_analisi_pca(dati, tmp_path)
    percorsi = modulo.percorsi_output(tmp_path)

    assert riepilogo["stato"] == "completato"
    assert riepilogo["standardizzato"] is True
    assert riepilogo["nutrienti"] == dati.variabili
    assert riepilogo["numero_alimenti_utilizzati"] == 30
    assert riepilogo["numero_alimenti_esclusi_per_categoria"] == {"Bevande alcoliche": 1}
    assert riepilogo["alimenti_utilizzati_per_categoria"] == {"Cereali e derivati": 15, "Legumi": 15}
    # Dati standardizzati: la varianza totale (n − 1) è il numero di variabili.
    assert riepilogo["risultati"]["varianza_totale"] == pytest.approx(3.0)
    assert set(riepilogo["risultati"]["componenti"]) == {"PC1", "PC2", "PC3"}
    assert riepilogo["biplot_3d"]["creato"] is True

    salvato = json.loads(percorsi["json_riepilogo"].read_text(encoding="utf-8"))
    assert salvato["stato"] == "completato"
    punteggi = pd.read_csv(percorsi["csv_punteggi"], dtype={"codice_alimento": str})
    assert {"categoria", "z Proteine (g)", "PC1", "PC3"} <= set(punteggi.columns)
    assert punteggi["z Proteine (g)"].std(ddof=1) == pytest.approx(1.0)
    componenti = pd.read_csv(percorsi["csv_componenti"])
    # Correlazioni variabili-componenti: somma dei quadrati per variabile = 1.
    correlazioni = componenti[[f"correlazione {v}" for v in dati.variabili]].to_numpy()
    assert np.allclose((correlazioni ** 2).sum(axis=0), 1.0)
    assert "Correlazioni" in load_workbook(percorsi["xlsx_loadings"]).sheetnames
    for percorso in percorsi["grafici"].values():
        assert percorso.stat().st_size > 0
    assert "standardizzati" in percorsi["grafici"]["biplot_3d"].read_text(encoding="utf-8")


@pytest.mark.regression
def test_pca_sui_valori_standardizzati_non_sui_grammi(tmp_path, dati):
    # In grammi i carboidrati (0–80 g) dominerebbero PC1; standardizzati, PC1 segue le proteine,
    # che separano i due gruppi.
    riepilogo = modulo.esegui_analisi_pca(dati, tmp_path)
    loadings = riepilogo["risultati"]["componenti"]["PC1"]["loadings"]
    assert abs(loadings["Proteine (g)"]) > abs(loadings["Carboidrati disponibili (g)"])
    grezza = np.linalg.eigh(np.cov(dati.valori_originali, rowvar=False))[1][:, -1]
    assert abs(grezza[2]) > abs(grezza[0])


def test_meno_di_due_alimenti_non_esegue(tmp_path, fabbrica_dati):
    dati = fabbrica_dati(4)
    dati.valori = dati.valori.iloc[:1]
    with pytest.raises(ValueError, match="meno di due"):
        modulo.esegui_analisi_pca(dati, tmp_path)
    salvato = json.loads(modulo.percorsi_output(tmp_path)["json_riepilogo"].read_text(encoding="utf-8"))
    assert salvato["stato"] == "non_eseguito"
