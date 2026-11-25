"""Esecuzione completa della PCA su dati sintetici, con output in tmp_path."""

import json

import numpy as np
import pandas as pd
import pytest
from openpyxl import load_workbook

from analisi.comune.excel_loadings import PRIMA_RIGA_VALORI
from analisi.macro.pca import pca as modulo
from analisi.macro.pca.caricamento import NUTRIENTI_PCA, DatiPCA


pytestmark = pytest.mark.smoke

FIBRA = "Fibra totale (g)"


def _dati(numero_alimenti=12, *, fibra_mancante=(2, 7)):
    categorie = ["Cereali", "Dolci", "Bevande alcoliche"]
    righe = []
    for i in range(numero_alimenti):
        righe.append({
            "codice_alimento": f"{i:06d}",
            "nome_alimento": f"Alimento {i}",
            "categoria": categorie[i % 3],
            "Proteine (g)": float(i % 4) * 5,
            "Lipidi (g)": float(i % 3) * 12,
            "Carboidrati disponibili (g)": float(i) * 6,
            "Alcool (g)": 10.0 if i % 3 == 2 else 0.0,
            FIBRA: np.nan if i in fibra_mancante else float(i % 5),
        })
    valori = pd.DataFrame(
        righe, columns=["codice_alimento", "nome_alimento", "categoria", *NUTRIENTI_PCA],
    )
    da_imputare = [
        {"codice_alimento": f"{i:06d}", "nome_alimento": f"Alimento {i}",
         "categoria": categorie[i % 3], "nutriente": FIBRA, "motivo": "riga_nutriente_assente"}
        for i in fibra_mancante if i < numero_alimenti
    ]
    esclusi = [{
        "codice_alimento": "999999", "nome_alimento": "Escluso", "nutriente": "Lipidi (g)",
        "motivo": "valore_mancante", "descrizione_motivo": "x", "valore_originale": "-",
    }]
    return DatiPCA(
        valori=valori, da_imputare=da_imputare, esclusi=esclusi,
        numero_alimenti_anagrafica=16, numero_alimenti_cotti=3,
        numero_tracce=dict.fromkeys(NUTRIENTI_PCA, 0),
    )


def test_produce_tutti_gli_output(tmp_path):
    riepilogo = modulo.esegui_analisi_pca(_dati(), tmp_path)
    percorsi = modulo.percorsi_output(tmp_path)

    assert riepilogo["stato"] == "completato"
    assert riepilogo["standardizzato"] is False
    assert riepilogo["nutrienti"] == list(NUTRIENTI_PCA)
    assert riepilogo["numero_alimenti_utilizzati"] == 12
    assert riepilogo["numero_alimenti_esclusi_per_dati"] == 1
    imputazione = riepilogo["imputazione"]
    assert imputazione["numero_valori_imputati"] == 2
    assert set(imputazione["mediane_per_categoria"][FIBRA]) == {"Bevande alcoliche", "Dolci"}
    assert riepilogo["risultati"]["scomposizione_varianza_verificata"] is True
    cumulate = [c["percentuale_varianza_cumulata"] for c in riepilogo["risultati"]["componenti"].values()]
    assert len(cumulate) == 5 and cumulate[-1] == pytest.approx(100.0)
    gruppi = riepilogo["biplot"]["gruppi_etichettati"]
    assert 1 <= len(gruppi) <= modulo.NUMERO_ETICHETTE_BIPLOT
    assert all(isinstance(g["etichettato"], bool) for g in gruppi)
    assert any(g["etichettato"] for g in gruppi)
    assert all({"codice_alimento", "PC1", "PC2"} <= set(g["alimenti"][0]) for g in gruppi)
    quote = [s["quota_varianza_totale"] for s in riepilogo["statistiche_descrittive"].values()]
    assert sum(quote) == pytest.approx(1.0)

    punteggi = pd.read_csv(percorsi["csv_punteggi"], dtype={"codice_alimento": str})
    assert len(punteggi) == 12
    assert punteggi["fibra_imputata"].sum() == 2
    assert punteggi[FIBRA].notna().all()
    assert {"PC1", "PC5", "categoria"} <= set(punteggi.columns)
    componenti = pd.read_csv(percorsi["csv_componenti"])
    libro = load_workbook(percorsi["xlsx_loadings"])
    assert libro.sheetnames == ["Loadings", "Varianza"]
    colonna_pc1 = [c.value for c in libro["Loadings"]["B"]][PRIMA_RIGA_VALORI - 1:]
    attesi = [componenti.loc[0, c] for c in componenti.columns if c.startswith("loading ")]
    assert colonna_pc1 == pytest.approx(attesi)
    assert componenti["componente"].tolist() == ["PC1", "PC2", "PC3", "PC4", "PC5"]
    assert componenti["percentuale_varianza_spiegata"].sum() == pytest.approx(100.0)
    for percorso in percorsi["grafici"].values():
        assert percorso.stat().st_size > 0
    assert riepilogo["biplot_3d"]["creato"] is True
    assert riepilogo["biplot_3d"]["fattore_scala_frecce"] > 0
    html = percorsi["grafici"]["biplot_3d"].read_text(encoding="utf-8")
    assert "scatter3d" in html and "Alimento 0" in html

    salvato = json.loads(percorsi["json_riepilogo"].read_text(encoding="utf-8"))
    assert salvato["stato"] == "completato"
    errori = json.loads(percorsi["json_errori"].read_text(encoding="utf-8"))
    assert errori["numero_alimenti_esclusi"] == 1


def test_meno_di_due_alimenti_non_esegue_e_lo_registra(tmp_path):
    with pytest.raises(ValueError, match="meno di due"):
        modulo.esegui_analisi_pca(_dati(1), tmp_path)
    salvato = json.loads(modulo.percorsi_output(tmp_path)["json_riepilogo"].read_text(encoding="utf-8"))
    assert salvato["stato"] == "non_eseguito"


def test_categoria_senza_fibra_osservata_registra_stato_fallito(tmp_path):
    # Tutti i "Dolci" (i = 1, 4, 7, 10) senza fibra: la mediana non si può calcolare.
    with pytest.raises(ValueError, match="Dolci"):
        modulo.esegui_analisi_pca(_dati(fibra_mancante=(1, 4, 7, 10)), tmp_path)
    percorsi = modulo.percorsi_output(tmp_path)
    salvato = json.loads(percorsi["json_riepilogo"].read_text(encoding="utf-8"))
    assert salvato["stato"] == "fallito"
    assert "MedianaNonCalcolabileError" in salvato["motivo"]
    assert not percorsi["csv_punteggi"].exists()


def test_con_due_variabili_il_biplot_3d_e_saltato(tmp_path):
    dati = _dati()
    dati.valori = dati.valori[
        ["codice_alimento", "nome_alimento", "categoria", "Lipidi (g)", "Carboidrati disponibili (g)"]
    ]
    dati.da_imputare = []
    riepilogo = modulo.esegui_analisi_pca(dati, tmp_path)
    percorsi = modulo.percorsi_output(tmp_path)
    assert riepilogo["stato"] == "completato"
    assert riepilogo["biplot_3d"] == {"creato": False, "motivo": "meno di tre componenti principali"}
    assert not percorsi["grafici"]["biplot_3d"].exists()
    assert percorsi["grafici"]["biplot"].is_file()


def test_riga_di_comando_usa_la_cartella_indicata(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(modulo, "carica_dati_pca", lambda: _dati())
    assert modulo.main(["--cartella-output", str(tmp_path / "out")]) == 0
    assert (tmp_path / "out" / "riepilogo.json").is_file()
    assert "PCA completata: 12 alimenti" in capsys.readouterr().out
