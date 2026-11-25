"""Excel delle partizioni k-means delle chiavi."""

import ast

import pandas as pd
import pytest
from openpyxl import load_workbook

from analisi.semantica.clustering_kmeans.clustering_kmeans import esegui_clustering, percorsi_output
from analisi.semantica.clustering_kmeans.excel_cluster import (
    CSV_ASSENTE,
    CSV_COINCIDE,
    PartizioniNonCoerentiError,
    costruisci_partizioni,
    genera_excel,
    testo_origine,
)


@pytest.mark.unit
def test_excel_senza_csv_segnala_assenza(dati_chiavi, tmp_path):
    esito = genera_excel(dati_chiavi, tmp_path, k_min=2, k_max=4)

    assert esito.verifica_csv == CSV_ASSENTE
    assert esito.percorso.name == "composizione_cluster_K2_K4_kmeans.xlsx"
    libro = load_workbook(esito.percorso)
    assert libro.sheetnames == ["Riepilogo", "K=2", "K=3", "K=4"]
    assert esito.numero_fogli == 4

    foglio = libro["K=3"]
    assert foglio["A1"].value == "Partizione k-means delle chiavi in 3 cluster"
    assert [foglio.cell(5, c).value for c in range(1, 5)] == ["Cluster", "Id chiave", "Chiave", "Alimenti"]
    chiavi = [foglio.cell(r, 3).value for r in range(6, 18)]
    assert sorted(chiavi) == sorted(dati_chiavi.chiavi["nome"])
    assert foglio.cell(5, 6).value == "Cluster"
    assert sum(foglio.cell(r, 7).value for r in range(6, 9)) == 12
    assert sum(foglio.cell(r, 8).value for r in range(6, 9)) == 14
    assert all(foglio.cell(r, 11).value > 0.9 for r in range(6, 9))
    assert any("nuovo" in foglio.cell(r, 14).value for r in range(6, 9))


@pytest.mark.integration
def test_excel_coerente_con_il_csv(dati_chiavi, tmp_path):
    esegui_clustering(dati_chiavi, tmp_path, k_max=5)
    esito = genera_excel(dati_chiavi, tmp_path, k_min=2, k_max=5)
    assert esito.verifica_csv == CSV_COINCIDE
    assert esito.percorso.parent == tmp_path / "partizioni"


@pytest.mark.unit
def test_csv_diverso_blocca_la_scrittura(dati_chiavi, tmp_path):
    esegui_clustering(dati_chiavi, tmp_path, k_max=4)
    percorso_csv = percorsi_output(tmp_path)["csv_partizioni"]
    tabella = pd.read_csv(percorso_csv)
    composizione = ast.literal_eval(tabella.loc[2, "composizione_cluster"])
    composizione[0], composizione[1] = composizione[0] + composizione[1][:1], composizione[1][1:]
    tabella.loc[2, "composizione_cluster"] = repr(composizione)
    tabella.to_csv(percorso_csv, index=False)

    with pytest.raises(PartizioniNonCoerentiError, match="K = 3"):
        genera_excel(dati_chiavi, tmp_path, k_min=2, k_max=4)
    assert not (tmp_path / "partizioni").exists()


@pytest.mark.unit
@pytest.mark.parametrize("k_max", [1, 12])
def test_k_max_fuori_intervallo(dati_chiavi, k_max):
    with pytest.raises(ValueError, match="k_max"):
        costruisci_partizioni(dati_chiavi, k_max)


@pytest.mark.unit
@pytest.mark.parametrize(
    "numero, invariato, atteso",
    [
        (2, True, "invariato (cluster 2 di K = 3)"),
        (1, False, "in prevalenza dal cluster 2 di K = 3 (4 su 5 chiavi)"),
        (4, False, "nuovo, in prevalenza dal cluster 2 di K = 3 (4 su 5 chiavi)"),
    ],
)
def test_testo_origine(numero, invariato, atteso):
    assert testo_origine(numero, 4, [2, 4, 5], invariato) == atteso
