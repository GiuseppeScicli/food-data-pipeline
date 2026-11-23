"""Indici di accordo, contingenze e matrici del confronto su casi costruiti a mano."""

import numpy as np
import pytest

from analisi.macro.clustering.confronto_kmeans_vs_gerarchico import calcolo


pytestmark = pytest.mark.unit


def test_etichette_da_composizione_seguono_ordine_dei_codici():
    etichette = calcolo.etichette_da_composizione([["c", "a"], ["b"]], ["a", "b", "c"])
    assert etichette.tolist() == [0, 1, 0]


@pytest.mark.parametrize(
    "composizione, messaggio",
    [
        ([["a", "b"], []], "vuoto"),
        ([["a", "b"], ["b", "c"]], "più cluster"),
        ([["a", "b"], ["x"]], "non appartiene"),
        ([["a"], ["b"]], "non sono assegnati"),
    ],
)
def test_etichette_da_composizione_rifiuta_partizioni_non_valide(composizione, messaggio):
    with pytest.raises(calcolo.PartizioniNonConfrontabiliError, match=messaggio):
        calcolo.etichette_da_composizione(composizione, ["a", "b", "c"])


def test_partizioni_uguali_a_meno_della_numerazione_danno_accordo_perfetto():
    a = np.array([0, 0, 1, 1, 2, 2, 2])
    b = np.array([2, 2, 0, 0, 1, 1, 1])
    assert calcolo.ari(a, b) == pytest.approx(1.0)
    assert calcolo.ami(a, b) == pytest.approx(1.0)
    assert calcolo.quota_concordante(a, b) == pytest.approx(1.0)


def test_valori_su_caso_costruito_a_mano():
    # Contingenza [[2, 1], [0, 3]]: coppie unite in entrambe = 1 + 3 = 4; righe 3 + 3 = 6,
    # colonne 1 + 6 = 7, coppie totali 15. Attese 6·7/15 = 2,8; massimo (6 + 7)/2 = 6,5.
    # ARI = (4 − 2,8) / (6,5 − 2,8) = 12/37.
    a = np.array([0, 0, 0, 1, 1, 1])
    b = np.array([0, 0, 1, 1, 1, 1])
    assert calcolo.ari(a, b) == pytest.approx(12 / 37)
    assert calcolo.quota_concordante(a, b) == pytest.approx(5 / 6)
    assert 0 < calcolo.ami(a, b) < 1


def test_contingenza_e_abbinamento_ottimo():
    a = np.array([0, 0, 0, 1, 1, 2])
    b = np.array([1, 1, 0, 0, 0, 0])
    tabella = calcolo.tabella_contingenza(a, b)
    assert tabella.tolist() == [[1, 2], [2, 0], [1, 0]]
    abbinamento = calcolo.abbinamento_cluster(tabella)
    assert abbinamento == [(1, 2, 2), (2, 1, 2)]
    assert calcolo.quota_concordante(a, b) == pytest.approx(4 / 6)


@pytest.mark.parametrize(
    "a, b",
    [
        ([0, 1, 1], [0, 1]),
        ([], []),
        ([0, 2, 2], [0, 1, 1]),
    ],
)
def test_coppie_non_valide_sono_rifiutate(a, b):
    with pytest.raises(calcolo.PartizioniNonConfrontabiliError):
        calcolo.ari(a, b)


@pytest.mark.parametrize(
    "valore, atteso",
    [(1.0, "forte"), (0.8, "forte"), (0.79, "buono"), (0.5, "buono"),
     (0.2, "moderato"), (0.19, "scarso"), (-0.1, "scarso")],
)
def test_lettura_convenzionale(valore, atteso):
    assert calcolo.interpreta(valore) == atteso


def _partizioni():
    kmeans = {2: np.array([0, 0, 0, 1, 1, 1]), 3: np.array([0, 0, 1, 2, 2, 2])}
    gerarchico = {2: np.array([1, 1, 1, 0, 0, 0]), 3: np.array([0, 0, 0, 1, 2, 2])}
    return kmeans, gerarchico


def test_confronta_per_k_riporta_indici_e_numerosita():
    kmeans, gerarchico = _partizioni()
    voci = calcolo.confronta_per_k(kmeans, gerarchico)
    assert [v["k"] for v in voci] == [2, 3]
    assert voci[0]["ari"] == pytest.approx(1.0)
    assert voci[0]["interpretazione_ari"] == "forte"
    assert voci[1]["numerosita_kmeans"] == [2, 1, 3]
    assert voci[1]["numerosita_gerarchico"] == [3, 1, 2]
    assert voci[1]["contingenza"].sum() == 6


def test_matrici_hanno_k_su_righe_e_colonne_e_diagonale_coerente():
    kmeans, gerarchico = _partizioni()
    matrice = calcolo.matrice_indice(kmeans, gerarchico, calcolo.ari)
    assert list(matrice.index) == [2, 3] and list(matrice.columns) == [2, 3]
    assert matrice.loc[2, 2] == pytest.approx(1.0)
    assert matrice.loc[3, 3] == pytest.approx(calcolo.ari(kmeans[3], gerarchico[3]))
    identiche = calcolo.matrice_indice(kmeans, kmeans, calcolo.ami)
    assert np.diag(identiche.to_numpy()) == pytest.approx([1.0, 1.0])


@pytest.mark.parametrize(
    "kmeans, gerarchico, messaggio",
    [
        ({2: np.array([0, 1])}, {3: np.array([0, 1, 2])}, "stessi K"),
        ({}, {}, "stessi K"),
        ({3: np.array([0, 0, 1])}, {3: np.array([0, 1, 2])}, "non ha 3 cluster"),
    ],
)
def test_partizioni_per_k_non_confrontabili(kmeans, gerarchico, messaggio):
    with pytest.raises(calcolo.PartizioniNonConfrontabiliError, match=messaggio):
        calcolo.confronta_per_k(kmeans, gerarchico)


def test_jaccard():
    assert calcolo.jaccard({1, 2, 3}, {2, 3, 4}) == pytest.approx(2 / 4)
    assert calcolo.jaccard(set(), set()) == 0.0


def test_abbinamenti_per_k_su_caso_costruito_a_mano():
    kmeans = {2: np.array([0, 0, 0, 1, 1, 1])}
    gerarchico = {2: np.array([0, 0, 1, 1, 1, 1])}
    valori = np.arange(18, dtype=float).reshape(6, 3)
    prima, seconda = calcolo.abbinamenti_per_k(kmeans, gerarchico, valori)[2]

    assert (prima["cluster_kmeans"], prima["cluster_gerarchico"]) == (1, 1)
    assert prima["indici_comuni"] == [0, 1]
    assert prima["indici_solo_kmeans"] == [2] and prima["indici_solo_gerarchico"] == []
    assert prima["jaccard"] == pytest.approx(2 / 3) and not prima["debole"]
    assert prima["centroide_kmeans"] == pytest.approx(valori[[0, 1, 2]].mean(axis=0))
    assert prima["centroide_gerarchico"] == pytest.approx(valori[[0, 1]].mean(axis=0))

    assert (seconda["cluster_kmeans"], seconda["cluster_gerarchico"]) == (2, 2)
    assert seconda["indici_comuni"] == [3, 4, 5] and seconda["indici_solo_gerarchico"] == [2]
    assert (seconda["numerosita_kmeans"], seconda["numerosita_gerarchico"], seconda["in_comune"]) == (3, 4, 3)
    assert seconda["jaccard"] == pytest.approx(3 / 4)


def test_abbinamento_senza_alimenti_in_comune_e_debole():
    # L'abbinamento ottimo incrocia i cluster (6 + 0 > 3 + 1): la coppia k-means 2 ↔ gerarchico 1
    # non ha alimenti in comune.
    kmeans = {2: np.array([0] * 9 + [1])}
    gerarchico = {2: np.array([0] * 3 + [1] * 7)}
    coppie = calcolo.abbinamenti_per_k(kmeans, gerarchico, np.zeros((10, 3)))[2]
    assert [(c["cluster_kmeans"], c["cluster_gerarchico"]) for c in coppie] == [(1, 2), (2, 1)]
    assert coppie[1]["in_comune"] == 0 and coppie[1]["jaccard"] == 0.0 and coppie[1]["debole"]
    assert not coppie[0]["debole"]


def test_abbinamenti_rifiutano_valori_di_lunghezza_diversa():
    with pytest.raises(calcolo.PartizioniNonConfrontabiliError, match="una riga per ogni alimento"):
        calcolo.abbinamenti_per_k({2: np.array([0, 1])}, {2: np.array([1, 0])}, np.zeros((3, 3)))
