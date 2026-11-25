"""Confronto complete vs ward delle vitamine su dati sintetici, con output in tmp_path."""

import json

import numpy as np
import pytest
from openpyxl import load_workbook

from analisi.vitamine.caricamento import VITAMINE
from analisi.vitamine.clustering.confronto_complete_vs_ward import confronto as modulo
from analisi.vitamine.clustering.gerarchico.clustering_gerarchico import esegui_clustering
from analisi.vitamine.clustering.gerarchico.excel_cluster import costruisci_storia
from analisi.macro.clustering.confronto_kmeans_vs_gerarchico.calcolo import confronta_per_k


N = 14


@pytest.mark.smoke
def test_produce_tutti_gli_output_e_verifica_i_csv(tmp_path, dati_sintetici):
    dati = dati_sintetici()
    csv = {}
    for metodo in ("complete", "ward"):
        esegui_clustering(dati, tmp_path / "gerarchico" / metodo, metodo=metodo)
        csv[metodo] = tmp_path / "gerarchico" / metodo / "fusioni_clustering.csv"
    uscita = tmp_path / "confronto"
    riepilogo = modulo.esegui_confronto(dati, uscita, k_min=2, k_max=5, csv_per_metodo=csv)
    percorsi = modulo.percorsi_output(uscita, 2, 5)

    assert riepilogo["stato"] == "completato"
    assert riepilogo["verifiche"] == {"csv_complete": "coincide", "csv_ward": "coincide"}
    assert "vitamine" in riepilogo["dati"]
    assert [v["k"] for v in riepilogo["indici_per_k"]] == [2, 3, 4, 5]
    for voce in riepilogo["indici_per_k"]:
        assert -1 <= voce["ari"] <= 1 and -1 <= voce["ami"] <= 1
        assert sum(voce["numerosita_complete"]) == sum(voce["numerosita_ward"]) == N
    for percorso in percorsi.values():
        assert percorso.stat().st_size > 0

    libro = load_workbook(percorsi["excel"])
    assert libro.sheetnames == ["ARI e AMI per K", "Matrice ARI", "Matrice AMI", "Contingenze", "Metadati"]
    metadati = {r[0].value: r[1].value for r in libro["Metadati"].iter_rows() if r[0].value}
    assert metadati["Vitamine"] == ", ".join(VITAMINE)
    testi = " ".join(str(v) for v in metadati.values())
    assert "minerali" not in testi.lower() and "k-means" not in testi.lower()
    assert "aminoacidi" not in testi.lower()

    abbinamenti = load_workbook(percorsi["excel_abbinamenti"])
    assert abbinamenti.sheetnames == ["Riepilogo abbinamenti", "K=2", "K=3", "K=4", "K=5"]
    riepilogo_abb = abbinamenti["Riepilogo abbinamenti"]
    titoli = [c.value for c in riepilogo_abb[4] if c.value]
    assert "Media ward Vitamina A retinolo equivalente (µg/100 g)" in titoli
    assert len(titoli) == 10 + 2 * len(VITAMINE)
    assert "mg o µg per 100 g" in riepilogo_abb["A2"].value

    html = percorsi["html_3d"].read_text(encoding="utf-8")
    intestazione = html.split("<script>")[0]
    assert "vitamine" in intestazione and "minerali" not in intestazione
    assert "aminoacidi" not in intestazione
    assert '"variabili":["Tiamina (mg)"' in html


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
def test_alimenti_con_sole_tracce_restano_insieme_in_entrambi_i_linkage(dati_sintetici):
    # I due alimenti con profilo identico (sole tracce) sono a distanza zero: stesso cluster a ogni K.
    dati = dati_sintetici()
    complete, ward, _ = modulo.partizioni_per_k(dati, 2, 5)
    for partizioni in (complete, ward):
        for etichette in partizioni.values():
            assert etichette[N - 2] == etichette[N - 1]


@pytest.mark.unit
def test_metodi_identici_danno_ari_uno(dati_sintetici, monkeypatch):
    dati = dati_sintetici()
    originale = modulo.costruisci_storia
    monkeypatch.setattr(modulo, "costruisci_storia", lambda d, k, metodo: originale(d, k, metodo="ward"))
    complete, ward, _ = modulo.partizioni_per_k(dati, 2, 4)
    assert all(v["ari"] == pytest.approx(1.0) and v["ami"] == pytest.approx(1.0)
               for v in confronta_per_k(complete, ward))


@pytest.mark.smoke
def test_k_non_validi_non_eseguono(tmp_path, dati_sintetici):
    with pytest.raises(ValueError, match="k_min"):
        modulo.esegui_confronto(dati_sintetici(), tmp_path, k_min=2, k_max=N)  # al massimo alimenti − 1
    salvato = json.loads(modulo.percorsi_output(tmp_path, 2, N)["json_riepilogo"].read_text(encoding="utf-8"))
    assert salvato["stato"] == "non_eseguito"


@pytest.mark.smoke
def test_riga_di_comando(tmp_path, dati_sintetici, monkeypatch, capsys):
    monkeypatch.setattr(modulo, "carica_vitamine", lambda: dati_sintetici())
    argomenti = ["--k-min", "2", "--k-max", "3", "--cartella-output", str(tmp_path),
                 "--csv-complete", str(tmp_path / "a.csv"), "--csv-ward", str(tmp_path / "b.csv")]
    assert modulo.main(argomenti) == 0
    uscita = capsys.readouterr().out
    assert f"Confronto completato (K = 2..3, {N} alimenti)" in uscita
    assert "ATTENZIONE" in uscita
