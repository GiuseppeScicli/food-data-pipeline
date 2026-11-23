"""Calcoli del k-means: esecuzione, numerazione dei cluster e indicatori."""

import numpy as np
import pytest

from analisi.macro.clustering.kmeans import calcolo
from analisi.macro.clustering.gerarchico.calcolo import calcola_varianza_totale


pytestmark = pytest.mark.unit

NUTRIENTI = ["Proteine (g)", "Lipidi (g)", "Carboidrati disponibili (g)"]


@pytest.fixture
def matrice_e_codici(dati):
    return dati.valori[NUTRIENTI].to_numpy(dtype=float), dati.valori["codice_alimento"].tolist()


def test_allineamento_conserva_numeri_e_assegna_k_al_nuovo():
    precedenti = np.array([0, 0, 0, 0, 1, 1, 1])
    # KMeans ha numerato a caso: il gruppo {4,5,6} è "0", il resto si divide in "2" e "1".
    correnti = np.array([2, 2, 2, 1, 0, 0, 0])
    allineate = calcolo.allinea_etichette(precedenti, correnti)
    assert allineate.tolist() == [0, 0, 0, 2, 1, 1, 1]


def test_allineamento_da_un_cluster_il_piu_numeroso_resta_uno():
    allineate = calcolo.allinea_etichette(np.zeros(5, dtype=int), np.array([1, 0, 1, 1, 0]))
    assert allineate.tolist() == [0, 1, 0, 0, 1]


def test_allineamento_massimizza_la_sovrapposizione_totale():
    # Il cluster corrente "a" condivide 3 con P0 e 3 con P1; "b" condivide 4 solo con P0.
    precedenti = np.array([0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1])
    correnti = np.array([0, 0, 0, 1, 1, 1, 1, 0, 0, 0, 2])
    allineate = calcolo.allinea_etichette(precedenti, correnti)
    # Ottimo: b ↔ P0 (4) + a ↔ P1 (3) = 7, meglio di a ↔ P0 (3) + c ↔ P1 (1) = 4.
    assert allineate.tolist() == [1, 1, 1, 0, 0, 0, 0, 1, 1, 1, 2]


@pytest.mark.parametrize(
    "precedenti, correnti, messaggio",
    [
        ([0, 0, 1], [0, 1], "stessa lunghezza"),
        ([0, 0, 1], [0, 1, 1], "un cluster in più"),
        ([0, 0, 2, 2], [0, 1, 2, 3], "consecutive"),
    ],
)
def test_allineamento_rifiuta_partizioni_non_valide(precedenti, correnti, messaggio):
    with pytest.raises(ValueError, match=messaggio):
        calcolo.allinea_etichette(np.array(precedenti), np.array(correnti))


def test_origine_indica_cluster_prevalente():
    origine = calcolo.origine_cluster(np.array([0, 0, 0, 1, 1]), np.array([0, 0, 2, 1, 1]))
    assert origine == [[1, 2, 2], [2, 2, 2], [1, 1, 1]]


def test_partizioni_indicatori_coerenti(matrice_e_codici):
    valori, codici = matrice_e_codici
    voci, supporto = calcolo.partizioni_kmeans(valori, codici, 5, n_init=5)
    totale = calcola_varianza_totale(valori)

    assert [v["numero_cluster"] for v in voci] == [1, 2, 3, 4, 5]
    assert supporto["numero_cluster"] == 6
    assert voci[0]["varianza_intracluster"] == pytest.approx(totale)
    assert voci[0]["r2"] == pytest.approx(0.0)
    for voce in voci:
        k = voce["numero_cluster"]
        assert voce["varianza_intracluster"] + voce["varianza_tra_cluster"] == pytest.approx(totale)
        assert len(voce["composizione_cluster"]) == k
        assert sorted(c for cl in voce["composizione_cluster"] for c in cl) == sorted(codici)
        assert sorted(set(voce["etichette"].tolist())) == list(range(k))
        assert voce["varianza_intracluster"] <= voce["inerzia_kmeans"] / len(valori) * (1 + 1e-9)
        assert len(voce["centroidi"]) == k and len(voce["origine_cluster"]) == k
    # Tre gruppi ben separati: a K = 3 quasi tutta la varianza è tra cluster.
    assert voci[2]["r2"] > 0.95
    assert sorted(voci[2]["numero_osservazioni_per_cluster"]) == [10, 10, 10]


def test_variazione_di_w_definita_come_nel_gerarchico(matrice_e_codici):
    valori, codici = matrice_e_codici
    voci, supporto = calcolo.partizioni_kmeans(valori, codici, 4, n_init=5)
    sequenza = [*voci, supporto]
    for voce, successiva in zip(voci, sequenza[1:]):
        attesa = voce["varianza_intracluster"] - successiva["varianza_intracluster"]
        assert voce["variazione_assoluta_varianza_intracluster"] == pytest.approx(attesa)
        assert voce["variazione_percentuale_varianza_intracluster"] == pytest.approx(
            attesa / successiva["varianza_intracluster"] * 100
        )


def test_numerazione_segue_k_precedente(matrice_e_codici):
    valori, codici = matrice_e_codici
    voci, _ = calcolo.partizioni_kmeans(valori, codici, 6, n_init=5)
    for prima, dopo in zip(voci, voci[1:]):
        riallineate = calcolo.allinea_etichette(prima["etichette"], dopo["etichette"])
        tabella = calcolo.tabella_sovrapposizione(
            prima["etichette"], dopo["etichette"], prima["numero_cluster"], dopo["numero_cluster"]
        )
        tabella_riallineata = calcolo.tabella_sovrapposizione(
            prima["etichette"], riallineate, prima["numero_cluster"], dopo["numero_cluster"]
        )
        k = prima["numero_cluster"]
        assert np.trace(tabella[:k]) == np.trace(tabella_riallineata[:k])
        conta = (prima["etichette"] != dopo["etichette"]).sum()
        assert dopo["alimenti_che_cambiano_cluster"] == conta


def test_stesso_seme_stesso_risultato(matrice_e_codici):
    valori, codici = matrice_e_codici
    prima, _ = calcolo.partizioni_kmeans(valori, codici, 5, n_init=5, random_state=7)
    seconda, _ = calcolo.partizioni_kmeans(valori, codici, 5, n_init=5, random_state=7)
    for a, b in zip(prima, seconda):
        assert a["composizione_cluster"] == b["composizione_cluster"]
        assert a["varianza_intracluster"] == b["varianza_intracluster"]


@pytest.mark.parametrize("k_max", [1, 30, 2.0, True])
def test_k_max_non_valido(k_max, matrice_e_codici):
    valori, codici = matrice_e_codici
    with pytest.raises(ValueError, match="k_max"):
        calcolo.partizioni_kmeans(valori, codici, k_max)


def test_meno_punti_distinti_dei_cluster_e_un_errore():
    valori = np.array([[1.0, 1.0, 1.0]] * 4 + [[5.0, 5.0, 5.0]] * 4)
    with pytest.raises(calcolo.KMeansNonCoerenteError):
        calcolo.esegui_kmeans(valori, 3, n_init=2)


def test_avvisi_se_w_non_diminuisce():
    voci = [{"numero_cluster": k, "varianza_intracluster": w} for k, w in [(1, 10), (2, 6), (3, 7)]]
    assert calcolo.avvisi_varianza_non_decrescente(voci) == [
        "W non diminuisce passando da K = 2 a K = 3."
    ]
    assert calcolo.avvisi_varianza_non_decrescente(voci[:2]) == []
