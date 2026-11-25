"""Esecuzione completa del confronto semantico su dati sintetici, output in ``tmp_path``."""

import json

import pandas as pd
import pytest
from openpyxl import load_workbook

from analisi.macro.clustering.kmeans.excel_cluster import PartizioniNonCoerentiError
from analisi.semantica.clustering_gerarchico.clustering_gerarchico import (
    esegui_clustering as esegui_gerarchico,
    percorsi_output as percorsi_gerarchico,
)
from analisi.semantica.clustering_kmeans.clustering_kmeans import (
    esegui_clustering as esegui_kmeans,
    percorsi_output as percorsi_kmeans,
)
from analisi.semantica.confronto_kmeans_vs_gerarchico import confronto as modulo
from analisi.semantica.confronto_kmeans_vs_gerarchico.confronto import (
    CONTROLLO_NON_RICHIESTO,
    CSV_COINCIDE,
    esegui_confronto,
    percorsi_output,
)


def _leggi_json(percorso):
    return json.loads(percorso.read_text(encoding="utf-8"))


@pytest.fixture
def csv_salvati(dati_chiavi, tmp_path):
    """CSV dei due metodi calcolati sugli stessi dati, come nelle esecuzioni reali."""
    esegui_kmeans(dati_chiavi, tmp_path / "kmeans", k_max=6)
    esegui_gerarchico(dati_chiavi, tmp_path / "gerarchico", k_massimo=6)
    return percorsi_kmeans(tmp_path / "kmeans")["csv_partizioni"], percorsi_gerarchico(tmp_path / "gerarchico")["csv_fusioni"]


@pytest.mark.smoke
@pytest.mark.integration
def test_produce_tutti_gli_output(dati_chiavi, csv_salvati, tmp_path):
    csv_kmeans, csv_gerarchico = csv_salvati
    cartella = tmp_path / "confronto"
    riepilogo = esegui_confronto(
        dati_chiavi, cartella, k_min=2, k_max=5, csv_kmeans=csv_kmeans, csv_gerarchico=csv_gerarchico,
    )
    percorsi = percorsi_output(cartella, 2, 5)

    assert riepilogo["stato"] == "completato"
    assert riepilogo["verifiche"] == {"csv_kmeans": CSV_COINCIDE, "csv_gerarchico": CSV_COINCIDE}
    assert all(percorsi[nome].is_file() for nome in ("excel", "excel_abbinamenti", "grafico_ari_ami", "grafico_qualita"))

    salvato = _leggi_json(percorsi["json_riepilogo"])
    assert salvato["stato"] == "completato"
    assert salvato["metodo_gerarchico"] == "complete"
    assert salvato["metrica_kmeans"] == "euclidea su vettori a norma 1"
    assert [v["k"] for v in salvato["indici_per_k"]] == [2, 3, 4, 5]
    k3 = salvato["indici_per_k"][1]
    # Gruppi ben separati: con K = 3 i due metodi coincidono.
    assert k3["ari"] == pytest.approx(1.0) and k3["quota_concordante"] == pytest.approx(1.0)
    assert k3["w_kmeans"] == pytest.approx(k3["w_gerarchico"])
    assert k3["silhouette_kmeans"] > 0.9
    assert salvato["k_silhouette_kmeans_massimo"]["k"] == 3
    assert {"w_kmeans", "r2_gerarchico", "silhouette_gerarchico", "w_kmeans_maggiore"} <= set(k3)
    assert isinstance(salvato["avvisi"], list)

    libro = load_workbook(percorsi["excel"])
    assert libro.sheetnames == ["Indici per K", "Matrice ARI", "Matrice AMI", "Contingenze", "Metadati"]
    foglio = libro["Indici per K"]
    assert foglio.cell(5, 7).value == "W k-means" and foglio.cell(5, 12).value == "Silhouette gerarchico"
    assert [foglio.cell(r, 1).value for r in range(6, 10)] == [2, 3, 4, 5]
    assert "chiavi" in libro["Contingenze"]["A1"].value

    abbinamenti = load_workbook(percorsi["excel_abbinamenti"])
    assert abbinamenti.sheetnames == ["Riepilogo abbinamenti", "K=2", "K=3", "K=4", "K=5"]
    riepilogo_abb = abbinamenti["Riepilogo abbinamenti"]
    assert riepilogo_abb.cell(4, 11).value == "Similarità coseno tra i centroidi"
    righe_k3 = [r for r in range(5, riepilogo_abb.max_row + 1) if riepilogo_abb.cell(r, 1).value == 3]
    assert len(righe_k3) == 3
    assert all(riepilogo_abb.cell(r, 9).value == pytest.approx(1.0) for r in righe_k3)
    assert all(riepilogo_abb.cell(r, 11).value == pytest.approx(1.0) for r in righe_k3)
    assert all(riepilogo_abb.cell(r, 12).value == riepilogo_abb.cell(r, 13).value for r in righe_k3)


@pytest.mark.unit
def test_senza_csv_le_verifiche_non_sono_richieste(dati_chiavi, tmp_path):
    riepilogo = esegui_confronto(dati_chiavi, tmp_path, k_min=3, k_max=4)
    assert riepilogo["verifiche"] == {"csv_kmeans": CONTROLLO_NON_RICHIESTO, "csv_gerarchico": CONTROLLO_NON_RICHIESTO}
    assert load_workbook(percorsi_output(tmp_path, 3, 4)["excel"])["Indici per K"].cell(6, 1).value == 3


@pytest.mark.unit
def test_metodo_average_nei_titoli(dati_chiavi, tmp_path):
    riepilogo = esegui_confronto(dati_chiavi, tmp_path, metodo="average", k_min=2, k_max=3)
    assert riepilogo["metodo_gerarchico"] == "average"
    foglio = load_workbook(percorsi_output(tmp_path, 2, 3)["excel"])["Indici per K"]
    assert "(average)" in foglio["A1"].value


@pytest.mark.unit
@pytest.mark.parametrize(
    "argomenti, messaggio",
    [
        ({"metodo": "ward"}, "non ammesso"),
        ({"k_min": 1, "k_max": 3}, "k_min"),
        ({"k_min": 2, "k_max": 12}, "k_max <= 11"),
        ({"k_min": 4, "k_max": 3}, "k_min <= k_max"),
        ({"k_min": 2.0, "k_max": 3}, "intero"),
    ],
)
def test_parametri_non_validi_non_eseguono(dati_chiavi, tmp_path, argomenti, messaggio):
    with pytest.raises(ValueError, match=messaggio):
        esegui_confronto(dati_chiavi, tmp_path, **argomenti)
    salvato = _leggi_json(tmp_path / "riepilogo.json")
    assert salvato["stato"] == "non_eseguito"
    assert not list(tmp_path.glob("*.xlsx"))


@pytest.mark.unit
def test_csv_kmeans_diverso_blocca_e_registra_fallito(dati_chiavi, csv_salvati, tmp_path):
    csv_kmeans, csv_gerarchico = csv_salvati
    tabella = pd.read_csv(csv_kmeans)
    tabella.loc[1, "composizione_cluster"] = tabella.loc[0, "composizione_cluster"]
    tabella.to_csv(csv_kmeans, index=False)
    cartella = tmp_path / "confronto"

    with pytest.raises(PartizioniNonCoerentiError, match="K = 2"):
        esegui_confronto(dati_chiavi, cartella, k_min=2, k_max=4, csv_kmeans=csv_kmeans, csv_gerarchico=csv_gerarchico)
    salvato = _leggi_json(percorsi_output(cartella, 2, 4)["json_riepilogo"])
    assert salvato["stato"] == "fallito"
    assert not percorsi_output(cartella, 2, 4)["excel"].exists()


@pytest.mark.smoke
def test_riga_di_comando_usa_metodo_e_cartella(dati_chiavi, tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(modulo, "carica_embedding_chiavi", lambda modello: dati_chiavi)
    monkeypatch.setattr(modulo, "CARTELLA_BASE_OUTPUT", tmp_path)
    codice = modulo.main([
        "--metodo", "average", "--k-min", "2", "--k-max", "3",
        "--csv-kmeans", str(tmp_path / "no_kmeans.csv"), "--csv-gerarchico", str(tmp_path / "no_ger.csv"),
    ])
    assert codice == 0
    assert percorsi_output(tmp_path / "average", 2, 3)["excel"].is_file()
    uscita = capsys.readouterr().out
    assert "gerarchico average" in uscita
    assert "csv_kmeans assente" in uscita and "csv_gerarchico assente" in uscita
