"""Indicatori aggiuntivi del confronto semantico: W, R², silhouette coseno, similarità dei centroidi."""

import numpy as np
import pytest

from analisi.macro.clustering.confronto_kmeans_vs_gerarchico.calcolo import PartizioniNonConfrontabiliError
from analisi.semantica.confronto_kmeans_vs_gerarchico.calcolo import (
    avvisi_qualita,
    qualita_per_k,
    silhouette_coseno,
    similarita_centroidi,
    varianze_partizione,
)


pytestmark = pytest.mark.unit


def _silhouette_a_mano(vettori, etichette):
    unitari = vettori / np.linalg.norm(vettori, axis=1, keepdims=True)
    distanze = 1 - unitari @ unitari.T
    valori = []
    for i, propria in enumerate(etichette):
        stessi = [j for j in range(len(etichette)) if etichette[j] == propria and j != i]
        if not stessi:
            valori.append(0.0)
            continue
        a = distanze[i, stessi].mean()
        b = min(
            distanze[i, [j for j in range(len(etichette)) if etichette[j] == altra]].mean()
            for altra in set(etichette) - {propria}
        )
        valori.append((b - a) / max(a, b))
    return float(np.mean(valori))


def test_silhouette_coseno_come_da_definizione():
    generatore = np.random.default_rng(1)
    vettori = generatore.standard_normal((10, 5))
    etichette = np.array([0, 0, 0, 1, 1, 1, 1, 2, 2, 3])  # il cluster 3 ha una sola chiave
    assert silhouette_coseno(vettori, etichette) == pytest.approx(_silhouette_a_mano(vettori, etichette))


def test_silhouette_alta_per_gruppi_separati(dati_chiavi):
    nomi = dati_chiavi.chiavi["nome"].tolist()
    gruppi = {"Arancia": 0, "Bergamotto": 0, "Limone": 0, "Pompelmo": 0,
              "Cernia": 1, "Orata": 1, "Spigola": 1, "Trota": 1}
    etichette = np.array([gruppi.get(n, 2) for n in nomi])
    assert silhouette_coseno(dati_chiavi.vettori, etichette) > 0.9


@pytest.mark.parametrize("etichette", [[0] * 6, list(range(6))])
def test_silhouette_non_definita_per_k_estremi(etichette):
    vettori = np.eye(6)
    with pytest.raises(ValueError, match="2 <= K <= n − 1"):
        silhouette_coseno(vettori, np.array(etichette))


def test_varianze_partizione_scompongono_la_varianza():
    generatore = np.random.default_rng(2)
    vettori = generatore.standard_normal((9, 4)) * 5  # rinormalizzati internamente
    risultato = varianze_partizione(vettori, np.array([0, 1, 2] * 3))
    assert risultato["w"] + risultato["b"] == pytest.approx(risultato["t"])
    assert risultato["r2"] == pytest.approx(risultato["b"] / risultato["t"])
    unitari = vettori / np.linalg.norm(vettori, axis=1, keepdims=True)
    assert risultato["t"] == pytest.approx(np.square(unitari - unitari.mean(axis=0)).sum() / 9)


def test_etichette_di_lunghezza_diversa_rifiutate():
    with pytest.raises(PartizioniNonConfrontabiliError):
        varianze_partizione(np.eye(4), np.array([0, 1, 1]))


def test_qualita_per_k_segnala_w_kmeans_maggiore(dati_chiavi):
    nomi = dati_chiavi.chiavi["nome"].tolist()
    buona = np.array([0 if n in {"Arancia", "Bergamotto", "Limone", "Pompelmo"} else
                      1 if n in {"Cernia", "Orata", "Spigola", "Trota"} else 2 for n in nomi])
    cattiva = np.arange(len(nomi)) % 3  # gruppi mescolati

    voci = qualita_per_k(dati_chiavi.vettori, {3: cattiva}, {3: buona})
    assert voci[0]["k"] == 3
    assert voci[0]["w_kmeans"] > voci[0]["w_gerarchico"]
    assert voci[0]["w_kmeans_maggiore"] is True
    assert voci[0]["silhouette_kmeans"] < voci[0]["silhouette_gerarchico"]
    assert voci[0]["r2_kmeans"] < voci[0]["r2_gerarchico"]
    avvisi = avvisi_qualita(voci)
    assert len(avvisi) == 1 and avvisi[0].startswith("K = 3")

    uguali = qualita_per_k(dati_chiavi.vettori, {3: buona}, {3: buona.copy()})
    assert uguali[0]["w_kmeans_maggiore"] is False
    assert avvisi_qualita(uguali) == []


def test_qualita_per_k_richiede_gli_stessi_k(dati_chiavi):
    etichette = np.arange(12) % 3
    with pytest.raises(PartizioniNonConfrontabiliError, match="stessi K"):
        qualita_per_k(dati_chiavi.vettori, {3: etichette}, {4: etichette})


def test_similarita_centroidi():
    assert similarita_centroidi([0.5, 0.0], [0.9, 0.0]) == pytest.approx(1.0)
    assert similarita_centroidi([1.0, 0.0], [0.0, 0.3]) == pytest.approx(0.0)
    assert similarita_centroidi([0.6, 0.6], [0.0, 0.8]) == pytest.approx(np.sqrt(0.5))
    with pytest.raises(ValueError, match="nullo"):
        similarita_centroidi([0.0, 0.0], [1.0, 0.0])
