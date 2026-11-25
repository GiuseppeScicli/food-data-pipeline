"""Esecuzione completa del confronto su dati sintetici, con output in tmp_path."""

import ast
import json

import pandas as pd
import pytest
from openpyxl import load_workbook

from analisi.macro.clustering.confronto_kmeans_vs_gerarchico import confronto as modulo
from analisi.macro.clustering.confronto_kmeans_vs_gerarchico.excel_confronto import colore_calore
from analisi.macro.clustering.gerarchico import excel_cluster as excel_gerarchico
from analisi.macro.clustering.gerarchico.palette import PALETTE
from analisi.macro.clustering.kmeans import excel_cluster as excel_kmeans


K_MAX = 5
N_INIT_TEST = 3


def scrivi_csv_riferimento(dati, cartella, k_max):
    """CSV k-means e gerarchico con le composizioni ricalcolate (formato dei moduli originali)."""
    voci = excel_kmeans.costruisci_partizioni(dati, k_max, n_init=N_INIT_TEST)
    storia = excel_gerarchico.costruisci_storia(dati, k_max)
    csv_kmeans = cartella / "partizioni_kmeans.csv"
    csv_gerarchico = cartella / "fusioni_clustering.csv"
    pd.DataFrame({
        "numero_cluster": [v["numero_cluster"] for v in voci],
        "composizione_cluster": [str(v["composizione_cluster"]) for v in voci],
    }).to_csv(csv_kmeans, index=False)
    pd.DataFrame({
        "numero_cluster": [v["k"] for v in storia],
        "composizione_cluster": [str(v["composizione"]) for v in storia],
    }).to_csv(csv_gerarchico, index=False)
    return csv_kmeans, csv_gerarchico


def _esegui(dati, cartella, **parametri):
    return modulo.esegui_confronto(dati, cartella, k_max=K_MAX, n_init=N_INIT_TEST, **parametri)


@pytest.mark.smoke
@pytest.mark.integration
def test_produce_excel_grafico_e_riepilogo(dati, tmp_path):
    csv_kmeans, csv_gerarchico = scrivi_csv_riferimento(dati, tmp_path, K_MAX)
    riepilogo = _esegui(dati, tmp_path / "out", csv_kmeans=csv_kmeans, csv_gerarchico=csv_gerarchico)
    percorsi = modulo.percorsi_output(tmp_path / "out", 2, K_MAX)

    assert riepilogo["stato"] == "completato"
    assert riepilogo["verifiche"] == {"csv_kmeans": "coincide", "csv_gerarchico": "coincide"}
    assert riepilogo["metodo_gerarchico"] == "complete"
    assert riepilogo["parametri_kmeans"]["n_init"] == N_INIT_TEST
    assert [v["k"] for v in riepilogo["indici_per_k"]] == [2, 3, 4, 5]
    # Tre gruppi ben separati: a K = 3 i due metodi trovano gli stessi gruppi.
    k3 = riepilogo["indici_per_k"][1]
    assert k3["ari"] == pytest.approx(1.0) and k3["ami"] == pytest.approx(1.0)
    assert k3["quota_concordante"] == pytest.approx(1.0)
    assert percorsi["excel"].name == "confronto_kmeans_gerarchico_K2_K5.xlsx"
    assert percorsi["grafico"].is_file()
    salvato = json.loads(percorsi["json_riepilogo"].read_text(encoding="utf-8"))
    assert salvato["stato"] == "completato" and salvato["numero_fogli_excel"] == 5

    # Abbinamenti: un foglio di riepilogo più uno per K, e la pagina 3D.
    assert percorsi["excel_abbinamenti"].name == "abbinamenti_cluster_K2_K5.xlsx"
    assert salvato["numero_fogli_excel_abbinamenti"] == 1 + 4
    assert load_workbook(percorsi["excel_abbinamenti"]).sheetnames == [
        "Riepilogo abbinamenti", "K=2", "K=3", "K=4", "K=5",
    ]
    assert percorsi["html_3d"].name == "confronto_3d_K2_K5.html" and percorsi["html_3d"].is_file()
    per_k = {v["k"]: v for v in salvato["abbinamenti_per_k"]}
    assert [len(per_k[k]["coppie"]) for k in (2, 3, 4, 5)] == [2, 3, 4, 5]
    # A K = 3 i tre gruppi coincidono: ogni coppia ha Jaccard 1.
    assert all(c["jaccard"] == pytest.approx(1.0) for c in per_k[3]["coppie"])
    assert per_k[3]["numero_coppie_deboli"] == 0


@pytest.mark.integration
def test_struttura_e_valori_dell_excel(dati, tmp_path):
    riepilogo = _esegui(dati, tmp_path)
    libro = load_workbook(modulo.percorsi_output(tmp_path, 2, K_MAX)["excel"])
    assert libro.sheetnames == ["ARI e AMI per K", "Matrice ARI", "Matrice AMI", "Contingenze", "Metadati"]

    foglio = libro["ARI e AMI per K"]
    assert [c.value for c in foglio[5]][:6] == ["K", "ARI", "Lettura ARI", "AMI", "Lettura AMI", "Quota concordante"]
    for riga, voce in enumerate(riepilogo["indici_per_k"], start=6):
        assert foglio.cell(riga, 1).value == voce["k"]
        assert foglio.cell(riga, 2).value == pytest.approx(voce["ari"])
        assert foglio.cell(riga, 4).value == pytest.approx(voce["ami"])
        assert foglio.cell(riga, 3).value == voce["interpretazione_ari"]
        assert foglio.cell(riga, 6).value == pytest.approx(voce["quota_concordante"])
        assert foglio.cell(riga, 7).value == ", ".join(map(str, voce["numerosita_kmeans"]))

    for nome, chiave in (("Matrice ARI", "ari"), ("Matrice AMI", "ami")):
        matrice = libro[nome]
        assert [matrice.cell(4, c).value for c in range(2, 6)] == [2, 3, 4, 5]
        assert [matrice.cell(r, 1).value for r in range(5, 9)] == [2, 3, 4, 5]
        for i, voce in enumerate(riepilogo["indici_per_k"]):
            cella = matrice.cell(5 + i, 2 + i)
            assert cella.value == pytest.approx(voce[chiave])
            assert cella.font.bold and cella.border.left.style == "medium"
            assert cella.fill.fgColor.rgb.endswith(colore_calore(voce[chiave]))

    contingenze = libro["Contingenze"]
    assert contingenze.cell(4, 1).value.startswith("K = 2: ARI = ")
    intestazione = contingenze.cell(5, 2)
    assert intestazione.value == 1
    assert intestazione.fill.fgColor.rgb.upper().endswith(PALETTE[0].lstrip("#").upper())
    assert contingenze.cell(8, 4).value == len(dati.valori)  # totale generale della tabella K = 2

    metadati = {r[0].value: r[1].value for r in libro["Metadati"].iter_rows(min_row=4)}
    assert metadati["Alimenti confrontati"] == str(len(dati.valori))
    assert "complete" in metadati["Gerarchico"]
    assert metadati["Verifica con partizioni_kmeans.csv"] == "non_richiesto"


@pytest.mark.integration
def test_csv_assenti_sono_segnalati(dati, tmp_path):
    riepilogo = _esegui(
        dati, tmp_path / "out", csv_kmeans=tmp_path / "manca_k.csv", csv_gerarchico=tmp_path / "manca_g.csv",
    )
    assert riepilogo["verifiche"] == {"csv_kmeans": "assente", "csv_gerarchico": "assente"}


@pytest.mark.integration
@pytest.mark.parametrize("quale", ["kmeans", "gerarchico"])
def test_csv_diverso_blocca_senza_scrivere_excel(dati, tmp_path, quale):
    csv_kmeans, csv_gerarchico = scrivi_csv_riferimento(dati, tmp_path, K_MAX)
    bersaglio = csv_kmeans if quale == "kmeans" else csv_gerarchico
    tabella = pd.read_csv(bersaglio)
    riga = tabella.index[tabella["numero_cluster"] == 3][0]
    composizione = ast.literal_eval(tabella.at[riga, "composizione_cluster"])
    composizione[0].append(composizione[1].pop())
    tabella.at[riga, "composizione_cluster"] = str(composizione)
    tabella.to_csv(bersaglio, index=False)

    with pytest.raises(RuntimeError, match="composizioni diverse"):
        _esegui(dati, tmp_path / "out", csv_kmeans=csv_kmeans, csv_gerarchico=csv_gerarchico)
    percorsi = modulo.percorsi_output(tmp_path / "out", 2, K_MAX)
    for nome in ("excel", "grafico", "excel_abbinamenti", "html_3d"):
        assert not percorsi[nome].exists()
    salvato = json.loads(percorsi["json_riepilogo"].read_text(encoding="utf-8"))
    assert salvato["stato"] == "fallito" and "composizioni diverse" in salvato["motivo"]


@pytest.mark.unit
@pytest.mark.parametrize("k_min, k_max", [(1, 5), (4, 3), (2, 30), (2, 66)])
def test_k_non_validi_non_eseguono(dati, tmp_path, k_min, k_max):
    with pytest.raises(ValueError, match="k_min"):
        modulo.esegui_confronto(dati, tmp_path, k_min=k_min, k_max=k_max)
    salvato = json.loads((tmp_path / "riepilogo.json").read_text(encoding="utf-8"))
    assert salvato["stato"] == "non_eseguito"


@pytest.mark.unit
def test_costanti_allineate_agli_excel_dei_due_metodi():
    assert (modulo.K_MIN_PREDEFINITO, modulo.K_MAX_PREDEFINITO) == (2, 65)
    assert modulo.K_MAX_3D == 16
    assert modulo.CSV_KMEANS_PREDEFINITO.name == "partizioni_kmeans.csv"
    assert modulo.CSV_GERARCHICO_PREDEFINITO.parent.name == "complete"
    assert modulo.CARTELLA_BASE_OUTPUT.parts[-3:] == ("analysis", "macronutrienti", "clustering_confronto")


@pytest.mark.regression
@pytest.mark.integration
def test_pagina_3d_limitata_a_k_max_3d(dati, tmp_path, monkeypatch):
    # ARI/AMI ed Excel arrivano a K max, la pagina 3D solo fino a K_MAX_3D.
    monkeypatch.setattr(modulo, "K_MAX_3D", 3)
    k_mostrati = []
    originale = modulo.pagina_confronto_3d

    def spia(abbinamenti, *argomenti, **opzioni):
        k_mostrati.extend(sorted(abbinamenti))
        return originale(abbinamenti, *argomenti, **opzioni)

    monkeypatch.setattr(modulo, "pagina_confronto_3d", spia)
    riepilogo = _esegui(dati, tmp_path)
    assert [voce["k"] for voce in riepilogo["indici_per_k"]] == [2, 3, 4, 5]
    assert k_mostrati == [2, 3]
    assert (tmp_path / "grafici" / "confronto_3d_K2_K3.html").is_file()
    assert not (tmp_path / "grafici" / "confronto_3d_K2_K5.html").exists()

    # Con K min oltre K_MAX_3D la pagina 3D non viene scritta.
    k_mostrati.clear()
    altra = tmp_path / "oltre"
    riepilogo = _esegui(dati, altra, k_min=4)
    assert riepilogo["stato"] == "completato" and riepilogo["percorsi"]["html_3d"] is None
    assert k_mostrati == []
    assert list((altra / "grafici").glob("confronto_3d_*.html")) == []


@pytest.mark.smoke
def test_riga_di_comando(dati, tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(modulo, "carica_macronutrienti", lambda: dati)
    originale = modulo.excel_kmeans.costruisci_partizioni
    monkeypatch.setattr(
        modulo.excel_kmeans, "costruisci_partizioni",
        lambda d, k, **p: originale(d, k, **{**p, "n_init": N_INIT_TEST}),
    )
    argomenti = [
        "--cartella-output", str(tmp_path), "--k-max", "4",
        "--csv-kmeans", str(tmp_path / "no.csv"), "--csv-gerarchico", str(tmp_path / "no2.csv"),
    ]
    assert modulo.main(argomenti) == 0
    uscita = capsys.readouterr().out
    assert (tmp_path / "confronto_kmeans_gerarchico_K2_K4.xlsx").is_file()
    assert "Confronto completato (K = 2..4" in uscita
    assert "csv_kmeans assente" in uscita and "csv_gerarchico assente" in uscita
