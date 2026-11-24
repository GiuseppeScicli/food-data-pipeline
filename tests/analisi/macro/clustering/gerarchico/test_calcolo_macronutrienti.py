"""Calcoli del clustering gerarchico verificati su casi piccoli calcolati a mano."""

import numpy as np
import pandas as pd
import pytest

from analisi.macro.clustering.gerarchico.calcolo import (
    ScomposizioneVarianzaError,
    aggiungi_nomi_alle_fusioni,
    calcola_dispersione_cluster,
    calcola_linkage,
    calcola_numerosita_cluster,
    calcola_varianza_totale,
    calcola_varianze_partizione,
    radici_per_partizione,
    ricostruisci_fusioni_cluster,
    verifica_scomposizione_varianza,
)


pytestmark = pytest.mark.unit


def test_varianze_partizione_calcolate_a_mano():
    # Centroidi 1 e 10, centroide globale 4.
    valori = [[0.0], [2.0], [10.0]]
    intra, tra = calcola_varianze_partizione(valori, [[0, 1], [2]])
    assert intra == pytest.approx(2 / 3)
    assert tra == pytest.approx(18.0)
    assert calcola_varianza_totale(valori) == pytest.approx(56 / 3)
    assert intra + tra == pytest.approx(calcola_varianza_totale(valori))


def test_varianze_su_piu_variabili_sommano_le_componenti():
    valori = np.array([[0.0, 1.0], [2.0, 1.0], [10.0, 4.0]])
    intra, tra = calcola_varianze_partizione(valori, [[0, 1], [2]])
    intra_x, tra_x = calcola_varianze_partizione(valori[:, [0]], [[0, 1], [2]])
    intra_y, tra_y = calcola_varianze_partizione(valori[:, [1]], [[0, 1], [2]])
    assert intra == pytest.approx(intra_x + intra_y)
    assert tra == pytest.approx(tra_x + tra_y)


@pytest.mark.parametrize(
    "partizione, errore",
    [
        ([[0, 1]], ValueError),          # manca l'osservazione 2
        ([[0, 1], [1, 2]], ValueError),  # osservazione ripetuta
        ([[0, 1], []], ValueError),      # cluster vuoto
        ([[0, 1], [2.0]], TypeError),    # indice non intero
        ("012", TypeError),
    ],
)
def test_partizione_non_valida(partizione, errore):
    with pytest.raises(errore):
        calcola_varianze_partizione([[0.0], [1.0], [2.0]], partizione)


def test_valori_non_finiti_rifiutati():
    with pytest.raises(ValueError, match="non finiti"):
        calcola_varianze_partizione([[0.0], [np.nan]], [[0, 1]])


def test_scomposizione_varianza_incoerente_blocca():
    assert verifica_scomposizione_varianza(2.0, 3.0, 5.0) == 0.0
    with pytest.raises(ScomposizioneVarianzaError, match="iterazione 7"):
        verifica_scomposizione_varianza(2.0, 3.0, 5.1, iterazione=7)


def test_numerosita_cluster():
    risultato = calcola_numerosita_cluster([["a", "b", "c"], ["d"]])
    assert risultato["numero_osservazioni_per_cluster"] == [3, 1]
    assert risultato["numero_medio_osservazioni_cluster"] == 2.0
    assert risultato["deviazione_standard_osservazioni_cluster"] == 1.0
    assert risultato["coefficiente_variazione_osservazioni_cluster"] == 0.5
    assert risultato["rapporto_massimo_minimo_osservazioni_cluster"] == 3.0
    with pytest.raises(ValueError):
        calcola_numerosita_cluster([["a"], []])


def test_metodo_linkage_non_valido():
    with pytest.raises(ValueError, match="metodo di linkage"):
        calcola_linkage([[0.0], [1.0]], metodo="inesistente")


def test_fusioni_complete_su_quattro_punti():
    valori = [[0.0], [1.0], [10.0], [12.0]]
    etichette = ["a", "b", "c", "d"]
    fusioni = ricostruisci_fusioni_cluster(calcola_linkage(valori), etichette, valori)

    assert fusioni["numero_cluster"].tolist() == [3, 2, 1]
    assert fusioni["distanza"].tolist() == pytest.approx([1.0, 2.0, 12.0])
    assert fusioni["varianza_intracluster"].tolist() == pytest.approx([0.125, 0.625, 28.1875])
    assert (fusioni["varianza_intracluster"] + fusioni["varianza_tra_cluster"]).tolist() == (
        pytest.approx([28.1875] * 3)
    )
    # Alla prima fusione le variazioni percentuali sono zero per convenzione.
    assert fusioni.loc[0, "variazione_percentuale_distanza"] == 0.0
    assert fusioni.loc[0, "variazione_percentuale_varianza_intracluster"] == 0.0
    assert fusioni.loc[1, "variazione_percentuale_distanza"] == pytest.approx(100.0)
    assert fusioni.loc[1, "composizione_cluster"] == [["a", "b"], ["c", "d"]]
    assert fusioni.loc[2, "nuovo_cluster"] == ["a", "b", "c", "d"]


def test_numerazione_cluster_il_figlio_piu_numeroso_eredita_la_posizione():
    # "a" è isolato: a K=2 il cluster 1 è quello più numeroso, non quello con "a".
    valori = [[10.0], [0.0], [1.0], [2.0]]
    etichette = ["a", "b", "c", "d"]
    matrice = calcola_linkage(valori)
    fusioni = ricostruisci_fusioni_cluster(matrice, etichette, valori)
    riga_k2 = fusioni.loc[fusioni["numero_cluster"] == 2].iloc[0]
    assert sorted(riga_k2["composizione_cluster"][0]) == ["b", "c", "d"]
    assert riga_k2["composizione_cluster"][1] == ["a"]
    assert riga_k2["numero_osservazioni_per_cluster"] == [3, 1]
    radici = dict(radici_per_partizione(matrice, 4))
    assert [len(r) for r in radici.values()] == [1, 2, 3, 4]


def test_etichette_duplicate_rifiutate():
    valori = [[0.0], [1.0]]
    with pytest.raises(ValueError, match="duplicati"):
        ricostruisci_fusioni_cluster(calcola_linkage(valori), ["a", "a"], valori)


def test_aggiunta_nomi_alle_fusioni():
    valori = [[0.0], [1.0], [10.0]]
    fusioni = ricostruisci_fusioni_cluster(calcola_linkage(valori), ["a", "b", "c"], valori)
    con_nomi = aggiungi_nomi_alle_fusioni(fusioni, {"a": "Mela", "b": "Pera", "c": "Olio"})
    assert con_nomi.loc[0, "nomi_nuovo_cluster"] == ["Mela", "Pera"]
    assert con_nomi.loc[0, "nomi_composizione_cluster"] == [["Mela", "Pera"], ["Olio"]]
    posizione = list(con_nomi.columns).index("composizione_cluster")
    assert con_nomi.columns[posizione + 1] == "nomi_composizione_cluster"
    with pytest.raises(KeyError, match="senza nome"):
        aggiungi_nomi_alle_fusioni(fusioni, {"a": "Mela", "b": "Pera"})
    assert isinstance(con_nomi, pd.DataFrame)


def test_dispersione_cluster_calcolata_a_mano():
    # Punti (0,0), (2,0), (4,6): centroide (2,2).
    # Varianze (divisore 3): x = (4+0+4)/3 = 8/3, y = (4+4+16)/3 = 8.
    dispersione = calcola_dispersione_cluster([[0.0, 0.0], [2.0, 0.0], [4.0, 6.0]])
    assert dispersione["varianze"] == pytest.approx([8 / 3, 8.0])
    assert dispersione["varianza_totale"] == pytest.approx(8 / 3 + 8.0)
    assert dispersione["deviazione_standard_totale"] == pytest.approx(np.sqrt(8 / 3 + 8.0))


def test_dispersione_cluster_di_un_solo_elemento_e_nulla():
    dispersione = calcola_dispersione_cluster([[3.0, 5.0, 7.0]])
    assert dispersione == {"varianze": [0.0, 0.0, 0.0], "varianza_totale": 0.0,
                           "deviazione_standard_totale": 0.0}


def test_dispersione_coerente_con_la_varianza_intracluster():
    # W = Σ (n_k / n) · varianza totale del cluster k.
    valori = np.array([[0.0, 1.0], [1.0, 3.0], [10.0, 0.0], [12.0, 2.0], [11.0, 7.0]])
    partizione = [[0, 1], [2, 3, 4]]
    intra, _ = calcola_varianze_partizione(valori, partizione)
    pesata = sum(
        len(c) / len(valori) * calcola_dispersione_cluster(valori[c])["varianza_totale"]
        for c in partizione
    )
    assert pesata == pytest.approx(intra)


def test_dispersione_rifiuta_cluster_vuoto():
    with pytest.raises(ValueError):
        calcola_dispersione_cluster(np.empty((0, 3)))
