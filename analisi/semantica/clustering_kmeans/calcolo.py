"""Calcoli del k-means semantico: partizioni delle chiavi e indicatori per cluster.

Il k-means vero e proprio è quello dei macronutrienti
(``analisi.macro.clustering.kmeans.calcolo.partizioni_kmeans``: stessi parametri,
stessa numerazione dei cluster con l'assegnazione ungherese, stessa verifica
T = W + B), applicato ai vettori degli embedding portati a norma 1.

Metrica: distanza euclidea su vettori a norma 1. Per un cluster C di n chiavi
vale Σ ||x_i − c||² = (1/n) Σ_i Σ_j (1 − cos(x_i, x_j)), quindi l'obiettivo del
k-means (W) dipende solo dalle similarità coseno tra le chiavi ed è lo stesso W
del clustering gerarchico semantico. Non coincide però con lo spherical k-means,
che rinormalizza i centroidi. La derivazione è in
docs/analisi_semantica/clustering_kmeans/02_metodo.md.
"""

from __future__ import annotations

from analisi.macro.clustering.kmeans.calcolo import (
    N_INIT,
    RANDOM_STATE,
    partizioni_kmeans,
)
from analisi.semantica.clustering_gerarchico.calcolo import indicatori_cluster, normalizza


def partizioni_kmeans_chiavi(vettori, etichette, k_max, *, n_init=N_INIT, random_state=RANDOM_STATE):
    """K-means delle chiavi da K = 1 a ``k_max`` sui vettori rinormalizzati a norma 1.

    Restituisce (voci, voce di supporto in ``k_max`` + 1 cluster) come
    ``partizioni_kmeans`` dei macronutrienti; le composizioni contengono le
    etichette delle chiavi (identificativi testuali).
    """
    return partizioni_kmeans(
        normalizza(vettori), list(etichette), k_max, n_init=n_init, random_state=random_state,
    )


def indicatori_partizione(composizione, dati) -> list[dict]:
    """Per ogni cluster (numero da 1): chiavi, alimenti, varianza, similarità media e rappresentante.

    ``composizione`` contiene liste di etichette di ``dati`` (``DatiEmbeddingChiavi``).
    """
    indice = {etichetta: i for i, etichetta in enumerate(dati.etichette)}
    alimenti = dict(zip(dati.etichette, dati.chiavi["numero_alimenti"]))
    nomi = dati.nomi_per_etichetta
    risultato = []
    for numero, membri in enumerate(composizione, start=1):
        indicatori = indicatori_cluster(
            dati.vettori[[indice[e] for e in membri]], [nomi[e] for e in membri]
        )
        risultato.append({
            "cluster": numero,
            "numero_alimenti": int(sum(alimenti[e] for e in membri)),
            **indicatori,
        })
    return risultato
