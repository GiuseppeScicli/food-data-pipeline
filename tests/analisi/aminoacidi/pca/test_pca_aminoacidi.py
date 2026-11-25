"""Esecuzione completa della PCA degli aminoacidi su dati sintetici, con output in tmp_path."""

import json

import pandas as pd
import pytest
from openpyxl import load_workbook

from analisi.comune.excel_loadings import PRIMA_RIGA_VALORI
from analisi.aminoacidi.caricamento import VALORE_TRACCE, VARIABILI
from analisi.aminoacidi.pca import pca as modulo


pytestmark = pytest.mark.smoke

NUMERO_VARIABILI = len(VARIABILI)


def test_produce_tutti_gli_output(tmp_path, dati_sintetici):
    riepilogo = modulo.esegui_analisi_pca(dati_sintetici(), tmp_path)
    percorsi = modulo.percorsi_output(tmp_path)

    assert riepilogo["stato"] == "completato"
    assert riepilogo["standardizzato"] is True
    assert riepilogo["variabili"] == list(VARIABILI)
    assert riepilogo["numero_alimenti_utilizzati"] == 14
    assert riepilogo["categorie_escluse"] == ["Bevande alcoliche"]
    assert riepilogo["numero_alimenti_esclusi_per_categoria"] == {"Bevande alcoliche": 12}
    assert riepilogo["numero_alimenti_esclusi_per_dati"] == 2
    assert riepilogo["alimenti_esclusi_per_motivo"] == {
        "corpoaminoacidi_assente": 1, "riga_nutriente_assente": 1}
    assert riepilogo["valori_mancanti_per_aminoacido"] == {"Lisina": 1}
    assert riepilogo["alimenti_solo_tracce"]["numero"] == 2
    assert [a["codice_alimento"] for a in riepilogo["alimenti_solo_tracce"]["alimenti"]] == [
        "000012", "000013"]
    risultati = riepilogo["risultati"]
    assert risultati["scomposizione_varianza_verificata"] is True
    assert risultati["varianza_totale"] == pytest.approx(NUMERO_VARIABILI)
    componenti = risultati["componenti"]
    assert sum(c["varianza_spiegata"] for c in componenti.values()) == pytest.approx(NUMERO_VARIABILI)
    assert componenti[f"PC{NUMERO_VARIABILI}"]["percentuale_varianza_cumulata"] == pytest.approx(100.0)
    assert set(riepilogo["standardizzazione"]) == set(VARIABILI)
    assert riepilogo["matrice_correlazione"]["Lisina"]["Lisina"] == pytest.approx(1.0)
    statistiche = riepilogo["statistiche_descrittive"]
    assert sum(s["quota_varianza_non_standardizzata"] for s in statistiche.values()) == pytest.approx(1.0)
    assert statistiche["Istidina"]["minimo"] == pytest.approx(VALORE_TRACCE)
    # Stesse statistiche dei minerali: mediana e alimenti con tracce per variabile.
    assert statistiche["Istidina"]["alimenti_con_tracce"] == 2
    assert statistiche["Metionina + Cistina"]["alimenti_con_tracce"] == 2
    valori = dati_sintetici().valori
    assert statistiche["Lisina"]["mediana"] == pytest.approx(valori["Lisina"].median())
    assert any(g["etichettato"] for g in riepilogo["biplot"]["gruppi_etichettati"])

    punteggi = pd.read_csv(percorsi["csv_punteggi"], dtype={"codice_alimento": str})
    assert len(punteggi) == 14
    assert {"PC1", f"PC{NUMERO_VARIABILI}", "categoria", "Metionina + Cistina",
            "z Metionina + Cistina"} <= set(punteggi.columns)
    for variabile in VARIABILI:
        assert punteggi[f"z {variabile}"].mean() == pytest.approx(0.0, abs=1e-9)
        assert punteggi[f"z {variabile}"].std(ddof=1) == pytest.approx(1.0)
    # I due alimenti con sole tracce hanno lo stesso profilo, quindi gli stessi punteggi.
    tracce = punteggi[punteggi["codice_alimento"].isin(["000012", "000013"])]
    assert tracce["PC1"].nunique() == 1
    tabella = pd.read_csv(percorsi["csv_componenti"])
    libro = load_workbook(percorsi["xlsx_loadings"])
    assert libro.sheetnames == ["Loadings", "Correlazioni", "Varianza"]
    colonna_pc1 = [c.value for c in libro["Loadings"]["B"]][PRIMA_RIGA_VALORI - 1:]
    attesi = [tabella.loc[0, c] for c in tabella.columns if c.startswith("loading ")]
    assert colonna_pc1 == pytest.approx(attesi)
    assert len(tabella) == NUMERO_VARIABILI
    assert tabella["percentuale_varianza_spiegata"].sum() == pytest.approx(100.0)
    assert (tabella["correlazione Triptofano"] ** 2).sum() == pytest.approx(1.0)
    for percorso in percorsi["grafici"].values():
        assert percorso.stat().st_size > 0
    assert riepilogo["biplot_3d"]["creato"] is True

    salvato = json.loads(percorsi["json_riepilogo"].read_text(encoding="utf-8"))
    assert salvato["stato"] == "completato"
    errori = json.loads(percorsi["json_errori"].read_text(encoding="utf-8"))
    assert errori["numero_alimenti_esclusi"] == 2
    assert errori["conteggio_per_aminoacido"] == {"Lisina": 1}


def test_meno_di_due_alimenti_non_esegue_e_lo_registra(tmp_path, dati_sintetici):
    with pytest.raises(ValueError, match="meno di due"):
        modulo.esegui_analisi_pca(dati_sintetici(1, solo_tracce=0), tmp_path)
    salvato = json.loads(modulo.percorsi_output(tmp_path)["json_riepilogo"].read_text(encoding="utf-8"))
    assert salvato["stato"] == "non_eseguito"


def test_variabile_costante_registra_stato_fallito(tmp_path, dati_sintetici):
    dati = dati_sintetici()
    dati.valori["Valina"] = 4.0
    with pytest.raises(ValueError, match="Varianza nulla"):
        modulo.esegui_analisi_pca(dati, tmp_path)
    percorsi = modulo.percorsi_output(tmp_path)
    salvato = json.loads(percorsi["json_riepilogo"].read_text(encoding="utf-8"))
    assert salvato["stato"] == "fallito"
    assert "VarianzaNullaError" in salvato["motivo"]
    assert not percorsi["csv_punteggi"].exists()


def test_riga_di_comando_usa_la_cartella_indicata(tmp_path, monkeypatch, capsys, dati_sintetici):
    monkeypatch.setattr(modulo, "carica_aminoacidi", lambda: dati_sintetici())
    assert modulo.main(["--cartella-output", str(tmp_path / "out")]) == 0
    assert (tmp_path / "out" / "riepilogo.json").is_file()
    assert "PCA completata: 14 alimenti (2 con sole tracce)" in capsys.readouterr().out
