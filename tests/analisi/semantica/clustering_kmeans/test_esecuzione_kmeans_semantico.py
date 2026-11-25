"""Esecuzione completa del k-means semantico su dati sintetici, output in ``tmp_path``."""

import ast
import json

import pandas as pd
import pytest

from analisi.semantica.clustering_kmeans import clustering_kmeans as modulo
from analisi.semantica.clustering_kmeans.clustering_kmeans import (
    CHIAVI_COINCIDONO,
    CONTROLLO_NON_RICHIESTO,
    CSV_GERARCHICO_ASSENTE,
    ChiaviDiverseDalGerarchicoError,
    esegui_clustering,
    percorsi_output,
    verifica_chiavi_gerarchico,
)
from analisi.semantica.clustering_gerarchico.clustering_gerarchico import (
    esegui_clustering as esegui_gerarchico,
    percorsi_output as percorsi_gerarchico,
)


def _leggi_json(percorso):
    return json.loads(percorso.read_text(encoding="utf-8"))


@pytest.mark.smoke
def test_produce_tutti_gli_output(dati_chiavi, gruppi_chiavi, tmp_path):
    riepilogo = esegui_clustering(dati_chiavi, tmp_path, k_max=5)
    percorsi = percorsi_output(tmp_path)

    assert riepilogo["stato"] == "completato"
    tabella = pd.read_csv(percorsi["csv_partizioni"])
    assert tabella["numero_cluster"].tolist() == [1, 2, 3, 4, 5]
    assert "chiavi_che_cambiano_cluster" in tabella.columns
    assert "alimenti_che_cambiano_cluster" not in tabella.columns
    assert "centroidi" not in tabella.columns
    tre = ast.literal_eval(tabella.loc[2, "nomi_composizione_cluster"])
    assert sorted(sorted(c) for c in tre) == gruppi_chiavi
    alimenti = ast.literal_eval(tabella.loc[2, "numero_alimenti_per_cluster"])
    assert sorted(alimenti) == [4, 4, 6]

    salvato = _leggi_json(percorsi["json_riepilogo"])
    assert salvato["stato"] == "completato"
    assert salvato["metrica"] == "euclidea su vettori a norma 1"
    assert "spherical" in salvato["nota_metrica"]
    assert salvato["numero_chiavi_utilizzate"] == 12
    assert salvato["numero_alimenti_coperti"] == 14
    assert salvato["k_massimo"] == 5 and salvato["k_supporto_variazioni"] == 6
    assert salvato["verifica_chiavi_gerarchico"] == CONTROLLO_NON_RICHIESTO
    assert salvato["avvisi"] == []
    assert [p["k"] for p in salvato["partizioni"]] == [1, 2, 3, 4, 5]
    k3 = salvato["partizioni"][2]["cluster"]
    assert sum(c["numerosita"] for c in k3) == 12
    assert all(c["similarita_media"] > 0.9 for c in k3)

    errori = _leggi_json(percorsi["json_errori"])
    assert errori["conteggio_per_motivo"] == {"senza_descrizione": 1}
    assert all(p.is_file() for p in percorsi["grafici"].values())


@pytest.mark.unit
def test_k_max_limitato_al_numero_di_chiavi_meno_uno(dati_chiavi, tmp_path):
    riepilogo = esegui_clustering(dati_chiavi, tmp_path, n_init=5)
    assert riepilogo["k_massimo_richiesto"] == 65
    assert riepilogo["k_massimo"] == 11
    assert len(pd.read_csv(percorsi_output(tmp_path)["csv_partizioni"])) == 11


@pytest.mark.unit
def test_meno_di_tre_chiavi_non_esegue(dati_chiavi, tmp_path):
    dati_chiavi.chiavi = dati_chiavi.chiavi.iloc[:2]
    dati_chiavi.vettori = dati_chiavi.vettori[:2]
    with pytest.raises(ValueError, match="almeno tre chiavi"):
        esegui_clustering(dati_chiavi, tmp_path)
    assert _leggi_json(percorsi_output(tmp_path)["json_riepilogo"])["stato"] == "non_eseguito"
    assert not percorsi_output(tmp_path)["csv_partizioni"].exists()


@pytest.mark.unit
@pytest.mark.parametrize("k_max", [1, 2.0, True])
def test_k_max_non_valido_non_esegue(dati_chiavi, tmp_path, k_max):
    with pytest.raises(ValueError, match="k_max"):
        esegui_clustering(dati_chiavi, tmp_path, k_max=k_max)
    assert _leggi_json(percorsi_output(tmp_path)["json_riepilogo"])["stato"] == "non_eseguito"


@pytest.mark.unit
def test_verifica_chiavi_con_il_gerarchico(dati_chiavi, tmp_path):
    cartella_gerarchico = tmp_path / "gerarchico"
    esegui_gerarchico(dati_chiavi, cartella_gerarchico, k_massimo=3)
    csv = percorsi_gerarchico(cartella_gerarchico)["csv_fusioni"]

    assert verifica_chiavi_gerarchico(dati_chiavi.etichette, None) == CONTROLLO_NON_RICHIESTO
    assert verifica_chiavi_gerarchico(dati_chiavi.etichette, tmp_path / "assente.csv") == CSV_GERARCHICO_ASSENTE
    assert verifica_chiavi_gerarchico(dati_chiavi.etichette, csv) == CHIAVI_COINCIDONO
    with pytest.raises(ChiaviDiverseDalGerarchicoError, match="1 solo nel gerarchico"):
        verifica_chiavi_gerarchico(dati_chiavi.etichette[1:], csv)


@pytest.mark.unit
def test_chiavi_diverse_dal_gerarchico_bloccano_e_registrano_fallito(dati_chiavi, fabbrica_chiavi, tmp_path):
    altre = fabbrica_chiavi()
    altre.chiavi = altre.chiavi.iloc[1:].reset_index(drop=True)
    altre.vettori = altre.vettori[1:]
    esegui_gerarchico(altre, tmp_path / "gerarchico", k_massimo=3)
    csv = percorsi_gerarchico(tmp_path / "gerarchico")["csv_fusioni"]

    with pytest.raises(ChiaviDiverseDalGerarchicoError):
        esegui_clustering(dati_chiavi, tmp_path / "kmeans", k_max=3, csv_gerarchico=csv)
    salvato = _leggi_json(percorsi_output(tmp_path / "kmeans")["json_riepilogo"])
    assert salvato["stato"] == "fallito"
    assert "ChiaviDiverseDalGerarchicoError" in salvato["motivo"]
    assert not percorsi_output(tmp_path / "kmeans")["csv_partizioni"].exists()


@pytest.mark.smoke
def test_riga_di_comando_usa_la_cartella_indicata(dati_chiavi, tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(modulo, "carica_embedding_chiavi", lambda modello: dati_chiavi)
    codice = modulo.main([
        "--cartella-output", str(tmp_path), "--k-max", "4", "--csv-gerarchico", str(tmp_path / "no.csv"),
    ])
    assert codice == 0
    assert percorsi_output(tmp_path)["csv_partizioni"].is_file()
    uscita = capsys.readouterr().out
    assert "K = 1..4" in uscita and CSV_GERARCHICO_ASSENTE in uscita
