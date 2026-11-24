"""Excel delle partizioni delle chiavi: verifiche, coerenza con il CSV e contenuto."""

import pandas as pd
import pytest
from openpyxl import load_workbook

from analisi.semantica.clustering_gerarchico.clustering_gerarchico import (
    esegui_clustering,
    percorsi_output,
)
from analisi.semantica.clustering_gerarchico.excel_cluster import (
    CSV_ASSENTE,
    CSV_COINCIDE,
    StoriaNonCoerenteError,
    costruisci_storia,
    genera_excel,
    percorso_excel,
)


pytestmark = [pytest.mark.unit]


def test_excel_coerente_con_il_csv(dati_sintetici, tmp_path):
    esegui_clustering(dati_sintetici, tmp_path, k_massimo=4)
    esito = genera_excel(dati_sintetici, tmp_path, k_max=4)

    assert esito.verifica_csv == CSV_COINCIDE
    assert esito.percorso == percorso_excel(tmp_path, 2, 4)
    assert esito.numero_fogli == 4
    libro = load_workbook(esito.percorso)
    assert libro.sheetnames == ["Storia", "K=2", "K=3", "K=4"]

    foglio = libro["K=3"]
    assert "chiavi" in foglio["A2"].value and "distanza coseno" in foglio["A2"].value
    elenco = [
        (foglio.cell(r, 1).value, foglio.cell(r, 3).value, foglio.cell(r, 4).value)
        for r in range(6, 15)
    ]
    assert sorted(nome for _, nome, _ in elenco) == sorted(dati_sintetici.chiavi["nome"])
    assert dict((nome, alimenti) for _, nome, alimenti in elenco)["Orata"] == 2

    titoli = [foglio.cell(5, c).value for c in range(6, 15)]
    assert titoli[:3] == ["Cluster", "Chiavi", "Alimenti"]
    assert "Chiave rappresentativa" in titoli
    riepilogo = {
        foglio.cell(r, 7).value: (foglio.cell(r, 8).value, foglio.cell(r, 11).value, foglio.cell(r, 12).value)
        for r in range(6, 9)
    }
    assert sorted(riepilogo) == [2, 3, 4]
    assert riepilogo[4][0] == 5
    assert riepilogo[4][2] in {"Cernia", "Orata", "Spigola", "Trota"}


def test_excel_senza_csv_segnala_la_mancanza(dati_sintetici, tmp_path):
    assert genera_excel(dati_sintetici, tmp_path, k_max=3).verifica_csv == CSV_ASSENTE


def test_csv_di_un_altro_clustering_blocca_l_excel(dati_sintetici, tmp_path):
    esegui_clustering(dati_sintetici, tmp_path, k_massimo=3)
    csv = percorsi_output(tmp_path)["csv_fusioni"]
    fusioni = pd.read_csv(csv)
    riga = fusioni.index[fusioni["numero_cluster"] == 2][0]
    fusioni.loc[riga, "composizione_cluster"] = str([dati_sintetici.etichette])
    fusioni.to_csv(csv, index=False)

    with pytest.raises(StoriaNonCoerenteError, match="composizioni diverse"):
        genera_excel(dati_sintetici, tmp_path, k_max=3)
    assert not percorso_excel(tmp_path, 2, 3).exists()


def test_storia_ogni_chiave_in_un_solo_cluster(dati_sintetici):
    storia = costruisci_storia(dati_sintetici, 5)
    for voce in storia:
        membri = [e for cluster in voce["composizione"] for e in cluster]
        assert sorted(membri) == sorted(dati_sintetici.etichette)
        assert len(voce["composizione"]) == voce["k"]


@pytest.mark.parametrize("k_max", [1, 10])
def test_k_max_fuori_intervallo(dati_sintetici, k_max):
    with pytest.raises(ValueError, match="k_max"):
        costruisci_storia(dati_sintetici, k_max)
