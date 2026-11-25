"""Esecuzione completa della PCA dei minerali su dati sintetici, con output in tmp_path."""

import json

import numpy as np
import pandas as pd
import pytest
from openpyxl import load_workbook

from analisi.comune.excel_loadings import PRIMA_RIGA_VALORI
from analisi.minerali.pca import pca as modulo
from analisi.minerali.pca.caricamento import MINERALI_PCA, DatiPCAMinerali


pytestmark = pytest.mark.smoke


def _dati(numero_alimenti=12):
    rng = np.random.default_rng(3)
    categorie = ["Verdure", "Formaggi", "Frutta"]
    righe = []
    for i in range(numero_alimenti):
        righe.append({
            "codice_alimento": f"{i:06d}",
            "nome_alimento": f"Alimento {i}",
            "categoria": categorie[i % 3],
            "Calcio (mg)": float(20 + 300 * (i % 3 == 1) + rng.uniform(0, 20)),
            "Ferro (mg)": float(0.5 + rng.uniform(0, 3)),
            "Fosforo (mg)": float(50 + 10 * i + rng.uniform(0, 5)),
            "Potassio (mg)": float(150 + 40 * (i % 4) + rng.uniform(0, 30)),
            "Sodio (mg)": 0.0001 if i == 4 else float(5 + 600 * (i % 3 == 1) + rng.uniform(0, 10)),
        })
    valori = pd.DataFrame(
        righe, columns=["codice_alimento", "nome_alimento", "categoria", *MINERALI_PCA],
    )
    esclusi = [
        {"codice_alimento": "999998", "nome_alimento": "Senza corpo", "categoria": "Verdure",
         "minerale": None, "motivo": "corpominerale_assente", "descrizione_motivo": "x",
         "valore_originale": None},
        {"codice_alimento": "999999", "nome_alimento": "Senza sodio", "categoria": "Frutta",
         "minerale": "Sodio (mg)", "motivo": "riga_nutriente_assente", "descrizione_motivo": "x",
         "valore_originale": None},
    ]
    return DatiPCAMinerali(
        valori=valori, esclusi=esclusi, numero_alimenti_anagrafica=20, numero_alimenti_cotti=6,
        numero_tracce={**dict.fromkeys(MINERALI_PCA, 0), "Sodio (mg)": 1},
    )


def test_produce_tutti_gli_output(tmp_path):
    riepilogo = modulo.esegui_analisi_pca(_dati(), tmp_path)
    percorsi = modulo.percorsi_output(tmp_path)

    assert riepilogo["stato"] == "completato"
    assert riepilogo["standardizzato"] is True
    assert riepilogo["minerali"] == list(MINERALI_PCA)
    assert riepilogo["numero_alimenti_utilizzati"] == 12
    assert riepilogo["numero_alimenti_esclusi_per_dati"] == 2
    assert riepilogo["alimenti_esclusi_per_motivo"] == {
        "corpominerale_assente": 1, "riga_nutriente_assente": 1}
    assert riepilogo["valori_mancanti_per_minerale"] == {"Sodio (mg)": 1}
    risultati = riepilogo["risultati"]
    assert risultati["scomposizione_varianza_verificata"] is True
    assert risultati["varianza_totale"] == pytest.approx(5.0)
    componenti = risultati["componenti"]
    assert sum(c["varianza_spiegata"] for c in componenti.values()) == pytest.approx(5.0)
    assert componenti["PC5"]["percentuale_varianza_cumulata"] == pytest.approx(100.0)
    standard = riepilogo["standardizzazione"]
    assert set(standard) == set(MINERALI_PCA)
    assert all(v["deviazione_standard"] > 0 for v in standard.values())
    correlazione = riepilogo["matrice_correlazione"]
    assert correlazione["Calcio (mg)"]["Calcio (mg)"] == pytest.approx(1.0)
    statistiche = riepilogo["statistiche_descrittive"]
    assert sum(s["quota_varianza_non_standardizzata"] for s in statistiche.values()) == pytest.approx(1.0)
    assert statistiche["Sodio (mg)"]["alimenti_con_tracce"] == 1
    gruppi = riepilogo["biplot"]["gruppi_etichettati"]
    assert 1 <= len(gruppi) <= modulo.NUMERO_ETICHETTE_BIPLOT
    assert any(g["etichettato"] for g in gruppi)

    punteggi = pd.read_csv(percorsi["csv_punteggi"], dtype={"codice_alimento": str})
    assert len(punteggi) == 12
    assert {"PC1", "PC5", "categoria", "Sodio (mg)", "z Sodio (mg)"} <= set(punteggi.columns)
    assert punteggi["z Calcio (mg)"].mean() == pytest.approx(0.0, abs=1e-9)
    assert punteggi["z Calcio (mg)"].std(ddof=1) == pytest.approx(1.0)
    assert punteggi.loc[4, "Sodio (mg)"] == pytest.approx(0.0001)
    tabella = pd.read_csv(percorsi["csv_componenti"])
    libro = load_workbook(percorsi["xlsx_loadings"])
    assert libro.sheetnames == ["Loadings", "Correlazioni", "Varianza"]
    colonna_pc1 = [c.value for c in libro["Loadings"]["B"]][PRIMA_RIGA_VALORI - 1:]
    attesi = [tabella.loc[0, c] for c in tabella.columns if c.startswith("loading ")]
    assert colonna_pc1 == pytest.approx(attesi)
    assert tabella["componente"].tolist() == ["PC1", "PC2", "PC3", "PC4", "PC5"]
    assert tabella["percentuale_varianza_spiegata"].sum() == pytest.approx(100.0)
    assert "correlazione Ferro (mg)" in tabella.columns
    assert (tabella["correlazione Ferro (mg)"] ** 2).sum() == pytest.approx(1.0)
    for percorso in percorsi["grafici"].values():
        assert percorso.stat().st_size > 0
    assert riepilogo["biplot_3d"]["creato"] is True

    salvato = json.loads(percorsi["json_riepilogo"].read_text(encoding="utf-8"))
    assert salvato["stato"] == "completato"
    errori = json.loads(percorsi["json_errori"].read_text(encoding="utf-8"))
    assert errori["numero_alimenti_esclusi"] == 2
    assert errori["conteggio_per_minerale"] == {"Sodio (mg)": 1}


def test_meno_di_due_alimenti_non_esegue_e_lo_registra(tmp_path):
    with pytest.raises(ValueError, match="meno di due"):
        modulo.esegui_analisi_pca(_dati(1), tmp_path)
    salvato = json.loads(modulo.percorsi_output(tmp_path)["json_riepilogo"].read_text(encoding="utf-8"))
    assert salvato["stato"] == "non_eseguito"


def test_minerale_costante_registra_stato_fallito(tmp_path):
    dati = _dati()
    dati.valori["Ferro (mg)"] = 1.0
    with pytest.raises(ValueError, match="Varianza nulla"):
        modulo.esegui_analisi_pca(dati, tmp_path)
    percorsi = modulo.percorsi_output(tmp_path)
    salvato = json.loads(percorsi["json_riepilogo"].read_text(encoding="utf-8"))
    assert salvato["stato"] == "fallito"
    assert "VarianzaNullaError" in salvato["motivo"]
    assert not percorsi["csv_punteggi"].exists()


def test_con_due_minerali_il_biplot_3d_e_saltato(tmp_path):
    dati = _dati()
    dati.valori = dati.valori[["codice_alimento", "nome_alimento", "categoria", "Calcio (mg)", "Sodio (mg)"]]
    riepilogo = modulo.esegui_analisi_pca(dati, tmp_path)
    percorsi = modulo.percorsi_output(tmp_path)
    assert riepilogo["biplot_3d"] == {"creato": False, "motivo": "meno di tre componenti principali"}
    assert not percorsi["grafici"]["biplot_3d"].exists()
    assert riepilogo["risultati"]["varianza_totale"] == pytest.approx(2.0)


def test_riga_di_comando_usa_la_cartella_indicata(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(modulo, "carica_dati_pca_minerali", lambda: _dati())
    assert modulo.main(["--cartella-output", str(tmp_path / "out")]) == 0
    assert (tmp_path / "out" / "riepilogo.json").is_file()
    assert "PCA completata: 12 alimenti" in capsys.readouterr().out
