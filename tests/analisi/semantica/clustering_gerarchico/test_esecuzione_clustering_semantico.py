"""Esecuzione completa del clustering semantico su dati sintetici, output in ``tmp_path``."""

import ast
import json

import pandas as pd
import pytest

from analisi.semantica.clustering_gerarchico.clustering_gerarchico import (
    esegui_clustering,
    percorsi_output,
)


pytestmark = [pytest.mark.unit]


def _leggi_json(percorso):
    return json.loads(percorso.read_text(encoding="utf-8"))


def test_produce_tutti_gli_output(dati_sintetici, tmp_path):
    riepilogo = esegui_clustering(dati_sintetici, tmp_path, k_massimo=4)
    percorsi = percorsi_output(tmp_path)

    assert riepilogo["stato"] == "completato"
    fusioni = pd.read_csv(percorsi["csv_fusioni"])
    assert len(fusioni) == 8
    assert {"nomi_composizione_cluster", "distanza", "varianza_intracluster"} <= set(fusioni.columns)
    tre = fusioni.loc[fusioni["numero_cluster"] == 3, "nomi_composizione_cluster"].iloc[0]
    assert sorted(sorted(c) for c in ast.literal_eval(tre)) == [
        ["Arancia", "Limone", "Pompelmo"], ["Brie", "Fontina"], ["Cernia", "Orata", "Spigola", "Trota"],
    ]

    salvato = _leggi_json(percorsi["json_riepilogo"])
    assert salvato["stato"] == "completato"
    assert salvato["metodo_linkage"] == "complete"
    assert salvato["metrica"].startswith("coseno")
    assert salvato["numero_chiavi_utilizzate"] == 9
    assert salvato["numero_alimenti_coperti"] == 10
    assert salvato["scomposizione_varianza_verificata"] is True
    assert salvato["similarita_coppie"]["numero_coppie"] == 36
    assert [p["k"] for p in salvato["partizioni"]] == [2, 3, 4]

    k3 = salvato["partizioni"][1]
    assert sum(c["numerosita"] for c in k3["cluster"]) == 9
    pesci = next(c for c in k3["cluster"] if c["numerosita"] == 4)
    assert pesci["numero_alimenti"] == 5
    assert pesci["rappresentante"] in {"Cernia", "Orata", "Spigola", "Trota"}
    assert pesci["similarita_media"] > 0.9

    errori = _leggi_json(percorsi["json_errori"])
    assert errori["conteggio_per_motivo"] == {"senza_descrizione": 1}

    assert sorted(p.name for p in percorsi["dendrogrammi"].iterdir()) == [
        f"dendrogramma_{k}_cluster.png" for k in (2, 3, 4)
    ]
    assert all(p.is_file() for p in percorsi["grafici"].values())
    assert riepilogo["numero_dendrogrammi"] == 3


def test_k_massimo_limitato_al_numero_di_chiavi(dati_sintetici, tmp_path):
    # Il default (65) supera le 9 chiavi sintetiche: K si ferma al numero di chiavi.
    riepilogo = esegui_clustering(dati_sintetici, tmp_path)
    assert riepilogo["numero_dendrogrammi"] == 8
    assert riepilogo["partizioni"][-1]["k"] == 9


@pytest.mark.parametrize("metodo", ["ward", "centroid"])
def test_metodo_non_ammesso_non_esegue(dati_sintetici, tmp_path, metodo):
    with pytest.raises(ValueError, match="non ammesso"):
        esegui_clustering(dati_sintetici, tmp_path, metodo=metodo)
    salvato = _leggi_json(percorsi_output(tmp_path)["json_riepilogo"])
    assert salvato["stato"] == "non_eseguito"
    assert not percorsi_output(tmp_path)["csv_fusioni"].exists()


def test_meno_di_due_chiavi_non_esegue(dati_sintetici, tmp_path):
    dati_sintetici.chiavi = dati_sintetici.chiavi.iloc[:1]
    dati_sintetici.vettori = dati_sintetici.vettori[:1]
    with pytest.raises(ValueError, match="meno di due"):
        esegui_clustering(dati_sintetici, tmp_path)
    assert _leggi_json(percorsi_output(tmp_path)["json_riepilogo"])["stato"] == "non_eseguito"


def test_errore_durante_il_calcolo_registrato(dati_sintetici, tmp_path, monkeypatch):
    from analisi.semantica.clustering_gerarchico import clustering_gerarchico as modulo

    def guasto(*_args, **_kwargs):
        raise RuntimeError("guasto simulato")

    monkeypatch.setattr(modulo, "crea_dendrogrammi_colorati", guasto)
    with pytest.raises(RuntimeError, match="guasto simulato"):
        esegui_clustering(dati_sintetici, tmp_path, k_massimo=3)
    salvato = _leggi_json(percorsi_output(tmp_path)["json_riepilogo"])
    assert salvato["stato"] == "fallito"
    assert salvato["motivo"] == "RuntimeError: guasto simulato"
