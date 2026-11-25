"""Confronto complete vs ward dei minerali su dati sintetici, con output in tmp_path."""

import json

import numpy as np
import pytest
from openpyxl import load_workbook

from analisi.macro.clustering.confronto_kmeans_vs_gerarchico.calcolo import abbinamenti_per_k
from analisi.minerali.clustering.confronto_complete_vs_ward import confronto as modulo
from analisi.minerali.clustering.confronto_complete_vs_ward.grafici_interattivi import dati_pagina
from analisi.minerali.clustering.confronto_complete_vs_ward.stati import coppia_leggibile
from analisi.minerali.clustering.gerarchico.clustering_gerarchico import esegui_clustering
from analisi.minerali.clustering.gerarchico.excel_cluster import costruisci_storia
from analisi.minerali.pca.caricamento import MINERALI_PCA


@pytest.mark.smoke
def test_produce_tutti_gli_output_e_verifica_i_csv(tmp_path, dati_sintetici):
    dati = dati_sintetici()
    csv = {}
    for metodo in ("complete", "ward"):
        esegui_clustering(dati, tmp_path / "gerarchico" / metodo, metodo=metodo)
        csv[metodo] = tmp_path / "gerarchico" / metodo / "fusioni_clustering.csv"
    uscita = tmp_path / "confronto"
    riepilogo = modulo.esegui_confronto(dati, uscita, k_min=2, k_max=6, csv_per_metodo=csv)
    percorsi = modulo.percorsi_output(uscita, 2, 6)

    assert riepilogo["stato"] == "completato"
    assert riepilogo["verifiche"] == {"csv_complete": "coincide", "csv_ward": "coincide"}
    assert [v["k"] for v in riepilogo["indici_per_k"]] == [2, 3, 4, 5, 6]
    for voce in riepilogo["indici_per_k"]:
        assert -1 <= voce["ari"] <= 1 and -1 <= voce["ami"] <= 1
        assert sum(voce["numerosita_complete"]) == sum(voce["numerosita_ward"]) == 24
    assert set(riepilogo["abbinamenti_per_k"][0]["coppie"][0]) >= {"cluster_complete", "cluster_ward", "jaccard"}
    for percorso in percorsi.values():
        assert percorso.stat().st_size > 0

    libro = load_workbook(percorsi["excel"])
    assert libro.sheetnames == ["ARI e AMI per K", "Matrice ARI", "Matrice AMI", "Contingenze", "Metadati"]
    assert "complete" in libro["ARI e AMI per K"]["A1"].value and "ward" in libro["ARI e AMI per K"]["A1"].value
    assert libro["ARI e AMI per K"].cell(5, 7).value == "Numerosità complete"
    testi = " ".join(str(c.value) for riga in libro["Metadati"].iter_rows() for c in riga if c.value)
    assert "k-means" not in testi.lower()

    abbinamenti = load_workbook(percorsi["excel_abbinamenti"])
    assert abbinamenti.sheetnames == ["Riepilogo abbinamenti", "K=2", "K=3", "K=4", "K=5", "K=6"]
    titoli = [c.value for c in abbinamenti["Riepilogo abbinamenti"][4] if c.value]
    assert "Cluster complete" in titoli and "Media ward Sodio (mg/100 g)" in titoli

    html = percorsi["html_3d"].read_text(encoding="utf-8")
    assert '"nome_a":"Complete"' in html and "Salsa estrema" in html and "k-means" not in html.split("<script>")[0]


@pytest.mark.smoke
def test_csv_assenti_sono_segnalati_senza_bloccare(tmp_path, dati_sintetici):
    assenti = {"complete": tmp_path / "no1.csv", "ward": tmp_path / "no2.csv"}
    riepilogo = modulo.esegui_confronto(dati_sintetici(), tmp_path, k_min=2, k_max=3, csv_per_metodo=assenti)
    assert riepilogo["verifiche"] == {"csv_complete": "assente", "csv_ward": "assente"}


@pytest.mark.unit
def test_partizioni_coincidono_con_le_storie_dei_due_metodi(dati_sintetici):
    dati = dati_sintetici()
    complete, ward, verifiche = modulo.partizioni_per_k(dati, 2, 4)
    assert verifiche == {"csv_complete": "non_richiesto", "csv_ward": "non_richiesto"}
    codici = dati.valori["codice_alimento"].tolist()
    for metodo, partizioni in (("complete", complete), ("ward", ward)):
        storia, _ = costruisci_storia(dati, 4, metodo=metodo)
        for voce in storia:
            if voce["k"] < 2:
                continue
            for numero, cluster in enumerate(voce["composizione"]):
                assert {codici[i] for i in np.flatnonzero(partizioni[voce["k"]] == numero)} == set(cluster)


@pytest.mark.unit
def test_dati_pagina_posizioni_e_medie_dei_centroidi(dati_sintetici):
    dati = dati_sintetici()
    complete, ward, _ = modulo.partizioni_per_k(dati, 2, 3)
    valori_mg = dati.valori[list(MINERALI_PCA)].to_numpy(dtype=float)
    abbinamenti = abbinamenti_per_k(complete, ward, valori_mg)
    coordinate = np.random.default_rng(0).normal(size=(24, 3))
    pagina = dati_pagina(abbinamenti, coordinate, ["PC1", "PC2", "PC3"], valori_mg, list(MINERALI_PCA),
                         dati.valori["codice_alimento"], dati.valori["nome_alimento"])
    coppia = pagina["coppie"]["3"][0]
    membri_a = coppia["indici"]["in comune"] + coppia["indici"]["solo complete"]
    assert np.allclose(coppia["posizione_a"], coordinate[membri_a].mean(axis=0), atol=1e-4)
    assert np.allclose(coppia["medie_a"], valori_mg[membri_a].mean(axis=0), atol=1e-4)
    assert pagina["layout"]["scene"]["xaxis"]["range"][0] < 0  # assi simmetrici per punteggi centrati
    with pytest.raises(ValueError, match="tre coordinate"):
        dati_pagina(abbinamenti, coordinate[:, :2], ["PC1", "PC2"], valori_mg, list(MINERALI_PCA),
                    dati.valori["codice_alimento"], dati.valori["nome_alimento"])


@pytest.mark.unit
def test_coppia_leggibile_traduce_le_chiavi():
    coppia = {"cluster_kmeans": 2, "cluster_gerarchico": 5, "numerosita_kmeans": 10,
              "numerosita_gerarchico": 8, "in_comune": 7, "jaccard": 0.64, "debole": False}
    assert coppia_leggibile(coppia) == {
        "cluster_complete": 2, "cluster_ward": 5, "alimenti_complete": 10, "alimenti_ward": 8,
        "in_comune": 7, "jaccard": 0.64, "debole": False,
    }


@pytest.mark.unit
def test_metodi_identici_danno_ari_uno(dati_sintetici, monkeypatch):
    # Se i due linkage producessero le stesse partizioni, ARI e AMI dovrebbero valere 1.
    dati = dati_sintetici()
    originale = modulo.costruisci_storia
    monkeypatch.setattr(modulo, "costruisci_storia", lambda d, k, metodo: originale(d, k, metodo="ward"))
    complete, ward, _ = modulo.partizioni_per_k(dati, 2, 4)
    from analisi.macro.clustering.confronto_kmeans_vs_gerarchico.calcolo import confronta_per_k
    assert all(v["ari"] == pytest.approx(1.0) and v["ami"] == pytest.approx(1.0)
               for v in confronta_per_k(complete, ward))


@pytest.mark.smoke
def test_k_non_validi_non_eseguono(tmp_path, dati_sintetici):
    with pytest.raises(ValueError, match="k_min"):
        modulo.esegui_confronto(dati_sintetici(), tmp_path, k_min=5, k_max=3)
    salvato = json.loads(modulo.percorsi_output(tmp_path, 5, 3)["json_riepilogo"].read_text(encoding="utf-8"))
    assert salvato["stato"] == "non_eseguito"


@pytest.mark.smoke
def test_riga_di_comando(tmp_path, dati_sintetici, monkeypatch, capsys):
    monkeypatch.setattr(modulo, "carica_dati_pca_minerali", lambda: dati_sintetici())
    argomenti = ["--k-min", "2", "--k-max", "3", "--cartella-output", str(tmp_path),
                 "--csv-complete", str(tmp_path / "a.csv"), "--csv-ward", str(tmp_path / "b.csv")]
    assert modulo.main(argomenti) == 0
    uscita = capsys.readouterr().out
    assert "Confronto completato (K = 2..3, 24 alimenti)" in uscita
    assert "ATTENZIONE" in uscita
