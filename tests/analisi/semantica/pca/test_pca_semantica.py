"""Esecuzione completa della PCA semantica su embedding sintetici, con output in tmp_path."""

import json

import numpy as np
import pandas as pd
import pytest

from analisi.semantica.clustering_gerarchico.caricamento import DatiEmbeddingChiavi
from analisi.semantica.pca import pca as modulo


pytestmark = pytest.mark.smoke

ESCLUSA = {
    "id_chiave": 99, "nome": "Dolce verde", "numero_alimenti": 1, "motivo": "senza_descrizione",
    "descrizione_motivo": "la chiave non ha descrizione e quindi nessun embedding",
}


def _dati(numero_chiavi=12, dimensione=20, seme=3):
    """Vettori a norma 1 con varianza concentrata nelle prime dimensioni."""
    generatore = np.random.default_rng(seme)
    scala = 0.7 ** np.arange(dimensione)
    vettori = generatore.standard_normal((numero_chiavi, dimensione)) * scala + 2.0
    vettori /= np.linalg.norm(vettori, axis=1, keepdims=True)
    chiavi = pd.DataFrame({
        "id_chiave": list(range(1, numero_chiavi + 1)),
        "nome": [f"Chiave {i:02d}" for i in range(1, numero_chiavi + 1)],
        "numero_alimenti": [2 if i == 1 else 1 for i in range(1, numero_chiavi + 1)],
    })
    return DatiEmbeddingChiavi(
        chiavi=chiavi, vettori=vettori, modello="finto:4b", digest_modello="sha256:aaa",
        escluse=[ESCLUSA], numero_chiavi_catalogo=numero_chiavi + 1,
    )


def test_produce_tutti_gli_output(tmp_path):
    riepilogo = modulo.esegui_analisi_pca(_dati(), tmp_path, componenti_grafico=5, componenti_punteggi=3)
    percorsi = modulo.percorsi_output(tmp_path)

    assert riepilogo["stato"] == "completato"
    assert riepilogo["standardizzato"] is False
    assert riepilogo["dimensione_embedding"] == 20
    assert riepilogo["numero_chiavi_utilizzate"] == 12
    assert riepilogo["numero_alimenti_coperti"] == 13
    assert riepilogo["numero_chiavi_escluse"] == 1
    risultati = riepilogo["risultati"]
    # min(12 chiavi, 20 dimensioni) componenti; l'ultima ha varianza nulla dopo la centratura.
    assert risultati["numero_componenti"] == 12
    assert risultati["scomposizione_varianza_verificata"] is True
    soglie = risultati["componenti_per_soglia"]
    assert list(soglie) == ["80%", "90%", "95%"]
    assert 1 <= soglie["80%"] <= soglie["90%"] <= soglie["95%"] <= 11
    assert risultati["riduzione_suggerita_prima_del_clustering"]["numero_componenti"] == soglie["90%"]
    assert list(risultati["componenti"]) == ["PC1", "PC2", "PC3", "PC4", "PC5"]

    componenti = pd.read_csv(percorsi["csv_componenti"])
    assert len(componenti) == 12
    assert componenti["percentuale_varianza_spiegata"].sum() == pytest.approx(100.0)
    assert componenti["percentuale_varianza_spiegata"].is_monotonic_decreasing
    assert componenti["percentuale_varianza_spiegata"].iloc[-1] == pytest.approx(0.0, abs=1e-9)
    assert componenti["varianza_spiegata"].sum() == pytest.approx(risultati["varianza_totale"])

    punteggi = pd.read_csv(percorsi["csv_punteggi"])
    assert list(punteggi.columns) == ["id_chiave", "nome", "numero_alimenti", "PC1", "PC2", "PC3"]
    assert punteggi["id_chiave"].tolist() == list(range(1, 13))
    # I punteggi sono centrati: media nulla su ogni componente.
    assert np.allclose(punteggi[["PC1", "PC2", "PC3"]].mean(), 0.0, atol=1e-12)

    for nome in ("varianza", "cumulata"):
        assert percorsi["grafici"][nome].read_bytes()[:4] == b"\x89PNG"
    html = percorsi["grafici"]["proiezione_3d"].read_text(encoding="utf-8")
    assert "Chiave 01" in html and "scatter3d" in html
    assert riepilogo["proiezione_3d"]["creato"] is True
    assert riepilogo["proiezione_3d"]["percentuale_varianza_rappresentata"] == pytest.approx(
        risultati["percentuale_cumulata_prime_componenti"]["3"]
    )
    salvato = json.loads(percorsi["json_riepilogo"].read_text(encoding="utf-8"))
    assert salvato["stato"] == "completato"
    errori = json.loads(percorsi["json_errori"].read_text(encoding="utf-8"))
    assert errori["numero_chiavi_escluse"] == 1
    assert errori["conteggio_per_motivo"] == {"senza_descrizione": 1}


def test_meno_di_due_chiavi_non_esegue_e_lo_registra(tmp_path):
    with pytest.raises(ValueError, match="meno di due"):
        modulo.esegui_analisi_pca(_dati(1), tmp_path)
    percorsi = modulo.percorsi_output(tmp_path)
    salvato = json.loads(percorsi["json_riepilogo"].read_text(encoding="utf-8"))
    assert salvato["stato"] == "non_eseguito"
    assert not percorsi["csv_componenti"].exists()


def test_vettori_tutti_uguali_registrano_stato_fallito(tmp_path):
    dati = _dati(4)
    dati.vettori = np.tile(dati.vettori[0], (4, 1))
    with pytest.raises(ValueError, match="varianza totale"):
        modulo.esegui_analisi_pca(dati, tmp_path)
    salvato = json.loads(modulo.percorsi_output(tmp_path)["json_riepilogo"].read_text(encoding="utf-8"))
    assert salvato["stato"] == "fallito"
    assert "varianza totale" in salvato["motivo"]


def test_con_due_componenti_la_proiezione_3d_non_e_creata(tmp_path):
    riepilogo = modulo.esegui_analisi_pca(
        _dati(numero_chiavi=2), tmp_path, componenti_grafico=5, componenti_punteggi=3,
    )
    assert riepilogo["stato"] == "completato"
    assert riepilogo["proiezione_3d"] == {"creato": False, "motivo": "meno di tre componenti principali"}
    assert not modulo.percorsi_output(tmp_path)["grafici"]["proiezione_3d"].exists()


def test_riga_di_comando_usa_la_cartella_indicata(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(modulo, "carica_embedding_chiavi", lambda modello: _dati())
    assert modulo.main(["--cartella-output", str(tmp_path / "out"), "--componenti-grafico", "4"]) == 0
    salvato = json.loads((tmp_path / "out" / "riepilogo.json").read_text(encoding="utf-8"))
    assert salvato["componenti_nel_grafico"] == 4
    assert "PCA completata: 12 chiavi, 12 componenti" in capsys.readouterr().out
