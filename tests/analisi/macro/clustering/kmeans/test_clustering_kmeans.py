"""Esecuzione completa del k-means su dati sintetici, con output in tmp_path."""

import json

import pandas as pd
import pytest

from analisi.macro.clustering.kmeans import clustering_kmeans as modulo


pytestmark = pytest.mark.smoke


def _csv_gerarchico(percorso, codici):
    pd.DataFrame({
        "numero_cluster": [2, 1],
        "nuovo_cluster": [str(list(codici[:2])), str(list(codici))],
    }).to_csv(percorso, index=False)
    return percorso


def test_produce_tutti_gli_output(dati, tmp_path):
    codici = dati.valori["codice_alimento"].tolist()
    csv_gerarchico = _csv_gerarchico(tmp_path / "fusioni.csv", codici)
    riepilogo = modulo.esegui_clustering(
        dati, tmp_path / "out", k_max=5, n_init=3, csv_gerarchico=csv_gerarchico
    )
    percorsi = modulo.percorsi_output(tmp_path / "out")

    assert riepilogo["stato"] == "completato"
    assert riepilogo["verifica_alimenti_gerarchico"] == modulo.ALIMENTI_COINCIDONO
    assert riepilogo["standardizzato"] is False
    assert riepilogo["parametri_kmeans"]["n_init"] == 3
    assert riepilogo["k_supporto_variazioni"] == 6
    assert riepilogo["numero_alimenti_utilizzati"] == 30
    assert riepilogo["scomposizione_varianza_verificata"] is True
    assert [v["k"] for v in riepilogo["indicatori_per_k"]] == [1, 2, 3, 4, 5]

    tabella = pd.read_csv(percorsi["csv_partizioni"])
    assert tabella["numero_cluster"].tolist() == [1, 2, 3, 4, 5]
    assert list(tabella.columns) == modulo.COLONNE_CSV
    for percorso in percorsi["grafici"].values():
        assert percorso.stat().st_size > 0
    assert not (tmp_path / "out" / "grafici" / "indicatori_distanze.png").exists()
    assert percorsi["html_3d"].name == "kmeans_3d_K2_K16.html"
    assert percorsi["html_3d"].stat().st_size > 0

    salvato = json.loads(percorsi["json_riepilogo"].read_text(encoding="utf-8"))
    assert salvato["stato"] == "completato"
    errori = json.loads(percorsi["json_errori"].read_text(encoding="utf-8"))
    assert errori["numero_alimenti_esclusi"] == 1


def test_alimenti_diversi_dal_gerarchico_bloccano(dati, tmp_path):
    codici = dati.valori["codice_alimento"].tolist()
    csv_gerarchico = _csv_gerarchico(tmp_path / "fusioni.csv", codici[:-1])
    with pytest.raises(modulo.AlimentiDiversiDalGerarchicoError, match="1 solo nel k-means"):
        modulo.esegui_clustering(dati, tmp_path / "out", k_max=3, n_init=2, csv_gerarchico=csv_gerarchico)
    salvato = json.loads(modulo.percorsi_output(tmp_path / "out")["json_riepilogo"].read_text(encoding="utf-8"))
    assert salvato["stato"] == "fallito"
    assert not modulo.percorsi_output(tmp_path / "out")["csv_partizioni"].exists()


def test_csv_e_grafici_fino_a_k_max_ma_3d_fino_a_16(dati, tmp_path, monkeypatch):
    mostrati = []
    monkeypatch.setattr(
        modulo, "grafico_3d_partizioni",
        lambda voci, *_a, **_k: mostrati.extend(v["numero_cluster"] for v in voci),
    )
    riepilogo = modulo.esegui_clustering(dati, tmp_path, k_max=20, n_init=2)
    tabella = pd.read_csv(modulo.percorsi_output(tmp_path)["csv_partizioni"])
    assert tabella["numero_cluster"].tolist() == list(range(1, 21))
    assert riepilogo["k_massimo"] == 20 and riepilogo["k_supporto_variazioni"] == 21
    assert mostrati == list(range(2, 17))


def test_k_di_calcolo_uguale_a_quello_del_gerarchico():
    from analisi.macro.clustering.gerarchico.grafici import K_MASSIMO
    from analisi.macro.clustering.kmeans.calcolo import K_MAX_3D, K_MAX_CALCOLO, K_MAX_EXCEL, K_MIN_EXCEL
    from analisi.macro.clustering.gerarchico.excel_cluster import K_MAX_PREDEFINITO, K_MIN_PREDEFINITO

    assert K_MAX_CALCOLO == K_MASSIMO == 65
    assert (K_MIN_EXCEL, K_MAX_EXCEL) == (K_MIN_PREDEFINITO, K_MAX_PREDEFINITO) == (2, 65)
    # Il grafico 3D resta a K = 2..16 anche con gli Excel fino a 65.
    assert K_MAX_3D == 16


def test_csv_gerarchico_assente_e_segnalato(dati, tmp_path):
    riepilogo = modulo.esegui_clustering(
        dati, tmp_path, k_max=3, n_init=2, csv_gerarchico=tmp_path / "manca.csv"
    )
    assert riepilogo["verifica_alimenti_gerarchico"] == modulo.CSV_GERARCHICO_ASSENTE


def test_pochi_alimenti_non_esegue_e_lo_registra(fabbrica_dati, tmp_path):
    with pytest.raises(ValueError, match="Servono più di 65"):
        modulo.esegui_clustering(fabbrica_dati(10), tmp_path)
    salvato = json.loads(modulo.percorsi_output(tmp_path)["json_riepilogo"].read_text(encoding="utf-8"))
    assert salvato["stato"] == "non_eseguito"


def test_errore_durante_il_calcolo_registra_stato_fallito(dati, tmp_path, monkeypatch):
    def guasto(*_args, **_kwargs):
        raise RuntimeError("guasto simulato")

    monkeypatch.setattr(modulo, "grafico_3d_partizioni", guasto)
    with pytest.raises(RuntimeError, match="guasto simulato"):
        modulo.esegui_clustering(dati, tmp_path, k_max=3, n_init=2)
    salvato = json.loads(modulo.percorsi_output(tmp_path)["json_riepilogo"].read_text(encoding="utf-8"))
    assert salvato["stato"] == "fallito"
    assert "guasto simulato" in salvato["motivo"]


def test_riga_di_comando_usa_la_cartella_indicata(dati, tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(modulo, "carica_macronutrienti", lambda: dati)
    originale = modulo.esegui_clustering
    monkeypatch.setattr(
        modulo, "esegui_clustering",
        lambda d, c, **k: originale(d, c, n_init=2, **k),
    )
    assert modulo.main([
        "--cartella-output", str(tmp_path / "out"), "--csv-gerarchico", str(tmp_path / "manca.csv"),
        "--k-max", "4",
    ]) == 0
    assert (tmp_path / "out" / "riepilogo.json").is_file()
    assert "K-means completato (K = 1..4): 30 alimenti" in capsys.readouterr().out
