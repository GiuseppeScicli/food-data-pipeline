"""Linkage coseno, similarità e indicatori dei cluster su vettori sintetici."""

import numpy as np
import pytest
from scipy.cluster.hierarchy import fcluster
from scipy.spatial.distance import pdist

from analisi.semantica.clustering_gerarchico.calcolo import (
    calcola_linkage_coseno,
    indicatori_cluster,
    normalizza,
    similarita_coppie,
    statistiche_similarita,
)


pytestmark = [pytest.mark.unit]


@pytest.mark.parametrize("metodo", ["single", "complete", "average", "weighted"])
def test_linkage_coseno_ritrova_i_gruppi(gruppi_sintetici, metodo):
    nomi, gruppi, vettori = gruppi_sintetici
    etichette = fcluster(calcola_linkage_coseno(vettori, metodo), 3, criterion="maxclust")
    per_gruppo = {}
    for gruppo, etichetta in zip(gruppi, etichette):
        per_gruppo.setdefault(gruppo, set()).add(etichetta)
    assert all(len(v) == 1 for v in per_gruppo.values())
    assert len({next(iter(v)) for v in per_gruppo.values()}) == 3


def test_altezze_sono_distanze_coseno(gruppi_sintetici):
    _, _, vettori = gruppi_sintetici
    matrice = calcola_linkage_coseno(vettori, "complete")
    distanze = pdist(vettori, metric="cosine")
    assert matrice[-1, 2] == pytest.approx(distanze.max())
    assert matrice[0, 2] == pytest.approx(distanze.min())
    assert (matrice[:, 2] >= 0).all() and (matrice[:, 2] <= 2).all()


def test_linkage_non_dipende_dalla_norma(gruppi_sintetici):
    _, _, vettori = gruppi_sintetici
    scalati = vettori * np.arange(1, len(vettori) + 1)[:, None]
    np.testing.assert_allclose(
        calcola_linkage_coseno(vettori), calcola_linkage_coseno(scalati), atol=1e-12
    )


@pytest.mark.parametrize("metodo", ["ward", "centroid", "median", "cosine", None])
def test_metodi_non_ammessi_con_il_coseno(gruppi_sintetici, metodo):
    with pytest.raises(ValueError, match="non ammesso"):
        calcola_linkage_coseno(gruppi_sintetici[2], metodo)


@pytest.mark.parametrize(
    "vettori",
    [np.zeros((2, 3)), np.array([[1.0, np.nan], [0.0, 1.0]]), np.ones(3)],
    ids=["nulli", "non_finiti", "monodimensionale"],
)
def test_vettori_non_validi(vettori):
    with pytest.raises(ValueError):
        calcola_linkage_coseno(vettori)


def test_serve_piu_di_una_chiave():
    with pytest.raises(ValueError, match="almeno due"):
        calcola_linkage_coseno(np.array([[1.0, 0.0]]))


def test_similarita_e_statistiche():
    vettori = np.array([[1.0, 0.0], [0.0, 2.0], [1.0, 1.0]])
    valori = similarita_coppie(vettori)
    np.testing.assert_allclose(sorted(valori), [0.0, 2 ** -0.5, 2 ** -0.5])
    statistiche = statistiche_similarita(vettori)
    assert statistiche["numero_coppie"] == 3
    assert statistiche["minimo"] == pytest.approx(0.0)
    assert statistiche["massimo"] == pytest.approx(2 ** -0.5)
    assert statistiche["media"] == pytest.approx(2 * 2 ** -0.5 / 3)


def test_indicatori_cluster():
    vettori = normalizza([[1.0, 0.0], [1.0, 0.2], [1.0, -0.2]])
    indicatori = indicatori_cluster(vettori, ["Centro", "Su", "Giu"])
    assert indicatori["numerosita"] == 3
    assert indicatori["rappresentante"] == "Centro"
    assert indicatori["similarita_rappresentante"] == pytest.approx(1.0)
    attesa = np.mean([vettori[i] @ vettori[j] for i, j in [(0, 1), (0, 2), (1, 2)]])
    assert indicatori["similarita_media"] == pytest.approx(attesa)
    centroide = vettori.mean(axis=0)
    assert indicatori["varianza_totale"] == pytest.approx(np.square(vettori - centroide).sum(axis=1).mean())


def test_cluster_di_una_sola_chiave():
    indicatori = indicatori_cluster([[0.0, 3.0]], ["Solo"])
    assert indicatori["similarita_media"] is None
    assert indicatori["varianza_totale"] == 0.0
    assert indicatori["rappresentante"] == "Solo"


def test_indicatori_richiedono_un_nome_per_vettore():
    with pytest.raises(ValueError, match="un nome"):
        indicatori_cluster([[1.0, 0.0], [0.0, 1.0]], ["Uno"])
