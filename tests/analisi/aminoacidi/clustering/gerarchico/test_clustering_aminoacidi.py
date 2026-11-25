"""Esecuzione completa del clustering degli aminoacidi su dati sintetici, con output in tmp_path."""

import ast
import json

import numpy as np
import pandas as pd
import pytest

from analisi.aminoacidi.caricamento import VARIABILI
from analisi.aminoacidi.clustering.gerarchico import clustering_gerarchico as modulo
from analisi.macro.clustering.gerarchico.calcolo import calcola_linkage


pytestmark = pytest.mark.smoke


def test_produce_tutti_gli_output(tmp_path, dati_sintetici):
    riepilogo = modulo.esegui_clustering(dati_sintetici(), tmp_path)
    percorsi = modulo.percorsi_output(tmp_path)

    assert riepilogo["stato"] == "completato"
    assert riepilogo["standardizzato"] is True
    assert riepilogo["metodo_linkage"] == "complete"
    assert riepilogo["variabili"] == list(VARIABILI)
    assert riepilogo["categorie_escluse"] == ["Bevande alcoliche"]
    assert riepilogo["numero_alimenti_esclusi_per_categoria"] == {"Bevande alcoliche": 12}
    assert riepilogo["numero_alimenti_utilizzati"] == 14
    assert riepilogo["numero_alimenti_esclusi_per_dati"] == 2
    assert riepilogo["alimenti_solo_tracce"]["numero"] == 2
    assert riepilogo["scomposizione_varianza_verificata"] is True
    # Valori standardizzati (n − 1), varianze con divisore n: T = (n − 1) / n × p.
    assert riepilogo["varianza_totale"] == pytest.approx(13 / 14 * len(VARIABILI))
    assert riepilogo["numero_dendrogrammi"] == 13  # K = 2..14
    assert set(riepilogo["standardizzazione"]) == set(VARIABILI)

    valori = pd.read_csv(percorsi["csv_valori"], dtype={"codice_alimento": str})
    assert len(valori) == 14
    for variabile in VARIABILI:
        assert valori[f"z {variabile}"].std(ddof=1) == pytest.approx(1.0)

    fusioni = pd.read_csv(percorsi["csv_fusioni"])
    assert len(fusioni) == 13
    # Le due righe con sole tracce coincidono: sono la prima fusione, a distanza zero.
    prima = fusioni.iloc[0]
    assert prima["distanza"] == pytest.approx(0.0)
    composizione = ast.literal_eval(prima["composizione_cluster"])
    assert ["000012", "000013"] in [sorted(c) for c in composizione]
    for percorso in percorsi["grafici"].values():
        assert percorso.stat().st_size > 0
    assert len(list(percorsi["dendrogrammi"].glob("dendrogramma_*_cluster.png"))) == 13

    salvato = json.loads(percorsi["json_riepilogo"].read_text(encoding="utf-8"))
    assert salvato["stato"] == "completato"
    errori = json.loads(percorsi["json_errori"].read_text(encoding="utf-8"))
    assert errori["numero_alimenti_esclusi"] == 2
    assert errori["conteggio_per_aminoacido"] == {"Lisina": 1}

    statistiche = riepilogo["statistiche_descrittive"]
    assert set(statistiche) == set(VARIABILI)
    assert set(statistiche["Lisina"]) == {
        "media", "mediana", "deviazione_standard", "minimo", "massimo",
        "quota_varianza_non_standardizzata", "alimenti_con_valore_zero", "alimenti_con_tracce",
    }
    assert statistiche["Fenilalanina + Tirosina"]["alimenti_con_tracce"] == 2
    lisina = dati_sintetici().valori["Lisina"]
    assert statistiche["Lisina"]["mediana"] == pytest.approx(lisina.median())


def test_ward_produce_gli_output_con_il_proprio_linkage(tmp_path, dati_sintetici):
    dati = dati_sintetici()
    riepilogo = modulo.esegui_clustering(dati, tmp_path, metodo="ward")
    assert riepilogo["stato"] == "completato"
    assert riepilogo["metodo_linkage"] == "ward"
    standardizzati, _, _ = modulo.standardizza_variabili(dati)
    fusioni = pd.read_csv(modulo.percorsi_output(tmp_path)["csv_fusioni"])
    assert np.allclose(fusioni["distanza"], calcola_linkage(standardizzati, "ward")[:, 2])


@pytest.mark.regression
def test_metodo_non_previsto_non_esegue_e_lo_registra(tmp_path, dati_sintetici):
    with pytest.raises(ValueError, match="non previsto"):
        modulo.esegui_clustering(dati_sintetici(), tmp_path, metodo="average")
    salvato = json.loads(modulo.percorsi_output(tmp_path)["json_riepilogo"].read_text(encoding="utf-8"))
    assert salvato["stato"] == "non_eseguito"
    assert not modulo.percorsi_output(tmp_path)["csv_fusioni"].exists()


def test_clustering_sui_valori_standardizzati(tmp_path, dati_sintetici):
    """Moltiplicare una variabile per una costante non cambia la gerarchia."""
    dati = dati_sintetici()
    modulo.esegui_clustering(dati, tmp_path / "a")
    scalati = dati_sintetici()
    scalati.valori["Lisina"] = scalati.valori["Lisina"] * 1000
    modulo.esegui_clustering(scalati, tmp_path / "b")
    a = pd.read_csv(modulo.percorsi_output(tmp_path / "a")["csv_fusioni"])
    b = pd.read_csv(modulo.percorsi_output(tmp_path / "b")["csv_fusioni"])
    assert a["composizione_cluster"].tolist() == b["composizione_cluster"].tolist()
    assert np.allclose(a["distanza"], b["distanza"])
    # Sui valori grezzi, invece, la Lisina dominerebbe e la gerarchia cambierebbe.
    grezzi = calcola_linkage(scalati.valori[list(VARIABILI)].to_numpy(dtype=float))
    assert not np.allclose(grezzi[:, 2], a["distanza"])


def test_meno_di_due_alimenti_non_esegue_e_lo_registra(tmp_path, dati_sintetici):
    with pytest.raises(ValueError, match="meno di due"):
        modulo.esegui_clustering(dati_sintetici(1, solo_tracce=0), tmp_path)
    salvato = json.loads(modulo.percorsi_output(tmp_path)["json_riepilogo"].read_text(encoding="utf-8"))
    assert salvato["stato"] == "non_eseguito"


def test_errore_durante_il_calcolo_registra_stato_fallito(tmp_path, monkeypatch, dati_sintetici):
    def guasto(*_args, **_kwargs):
        raise RuntimeError("guasto simulato")

    monkeypatch.setattr(modulo, "grafici_indicatori", guasto)
    with pytest.raises(RuntimeError, match="guasto simulato"):
        modulo.esegui_clustering(dati_sintetici(), tmp_path)
    salvato = json.loads(modulo.percorsi_output(tmp_path)["json_riepilogo"].read_text(encoding="utf-8"))
    assert salvato["stato"] == "fallito"
    assert "guasto simulato" in salvato["motivo"]


def test_riga_di_comando_scrive_una_sottocartella_per_metodo(tmp_path, monkeypatch, capsys, dati_sintetici):
    monkeypatch.setattr(modulo, "carica_aminoacidi", lambda: dati_sintetici())
    assert modulo.main(["--cartella-base", str(tmp_path / "out")]) == 0
    assert (tmp_path / "out" / "complete" / "riepilogo.json").is_file()
    assert not (tmp_path / "out" / "ward").exists()
    assert "Clustering complete completato: 14 alimenti (2 con sole tracce)" in capsys.readouterr().out

    assert modulo.main(["--tutti", "--cartella-base", str(tmp_path / "tutti")]) == 0
    for metodo in ("complete", "ward"):
        salvato = json.loads((tmp_path / "tutti" / metodo / "riepilogo.json").read_text(encoding="utf-8"))
        assert salvato["metodo_linkage"] == metodo
    with pytest.raises(SystemExit):
        modulo.main(["--metodo", "average"])
