"""Calcoli del confronto semantico che si aggiungono a quelli dei macronutrienti.

ARI, AMI, quota concordante, contingenze e abbinamenti sono quelli di
``analisi.macro.clustering.confronto_kmeans_vs_gerarchico.calcolo``. Qui si
aggiungono, per ogni K e per ciascun metodo:

- **W** e **R²** sui vettori a norma 1 (stesse formule dei due clustering): il
  k-means minimizza W, quindi a parità di K ci si aspetta W(k-means) ≤ W(gerarchico).
  Il contrario è segnalato come possibile ottimo locale del k-means;
- **silhouette coseno** (``sklearn.metrics.silhouette_score`` con
  ``metric="cosine"``): per ogni chiave (b − a) / max(a, b), con a distanza coseno
  media dalle chiavi del suo cluster e b la minima distanza media da un altro
  cluster; media su tutte le chiavi, tra −1 e 1, definita per 2 ≤ K ≤ n − 1.
  Una chiave sola nel suo cluster vale 0 per convenzione;
- la **similarità coseno tra i centroidi** di due cluster abbinati.

Le formule e la loro lettura sono in
docs/analisi_semantica/confronto_kmeans_gerarchico/02_metodo.md.
"""

from __future__ import annotations

import numpy as np
from sklearn.metrics import silhouette_score

from analisi.macro.clustering.confronto_kmeans_vs_gerarchico.calcolo import (
    PartizioniNonConfrontabiliError,
)
from analisi.macro.clustering.gerarchico.calcolo import (
    calcola_varianza_totale,
    calcola_varianze_partizione,
)
from analisi.semantica.clustering_gerarchico.calcolo import normalizza


METRICA_SILHOUETTE = "cosine"
# W del k-means oltre W del gerarchico di più di questa quota relativa: avviso di ottimo locale.
TOLLERANZA_RELATIVA_W = 1e-9


def silhouette_coseno(vettori, etichette) -> float:
    """Silhouette media con distanza coseno; solleva ValueError se K non è tra 2 e n − 1."""
    matrice = normalizza(vettori)
    etichette = np.asarray(etichette, dtype=int)
    if len(etichette) != len(matrice):
        raise PartizioniNonConfrontabiliError("Serve un'etichetta per ogni vettore.")
    k = len(np.unique(etichette))
    if not 2 <= k <= len(matrice) - 1:
        raise ValueError("La silhouette è definita solo per 2 <= K <= n − 1.")
    return float(silhouette_score(matrice, etichette, metric=METRICA_SILHOUETTE))


def varianze_partizione(vettori, etichette) -> dict:
    """W, B, T e R² della partizione data dalle etichette (0..K−1) sui vettori a norma 1."""
    matrice = normalizza(vettori)
    etichette = np.asarray(etichette, dtype=int)
    if len(etichette) != len(matrice):
        raise PartizioniNonConfrontabiliError("Serve un'etichetta per ogni vettore.")
    indici = [np.flatnonzero(etichette == j).tolist() for j in range(int(etichette.max()) + 1)]
    intra, tra = calcola_varianze_partizione(matrice, indici)
    totale = calcola_varianza_totale(matrice)
    return {"w": intra, "b": tra, "t": totale, "r2": tra / totale if totale > 0 else 0.0}


def qualita_per_k(vettori, partizioni_kmeans: dict, partizioni_gerarchico: dict) -> list[dict]:
    """Per ogni K: W, R² e silhouette coseno dei due metodi e segnale di W k-means > W gerarchico."""
    if not partizioni_kmeans or set(partizioni_kmeans) != set(partizioni_gerarchico):
        raise PartizioniNonConfrontabiliError("Servono partizioni dei due metodi per gli stessi K.")
    voci = []
    for k in sorted(partizioni_kmeans):
        km = varianze_partizione(vettori, partizioni_kmeans[k])
        ge = varianze_partizione(vettori, partizioni_gerarchico[k])
        voci.append({
            "k": k,
            "w_kmeans": km["w"],
            "w_gerarchico": ge["w"],
            "r2_kmeans": km["r2"],
            "r2_gerarchico": ge["r2"],
            "silhouette_kmeans": silhouette_coseno(vettori, partizioni_kmeans[k]),
            "silhouette_gerarchico": silhouette_coseno(vettori, partizioni_gerarchico[k]),
            "w_kmeans_maggiore": km["w"] > ge["w"] * (1 + TOLLERANZA_RELATIVA_W),
        })
    return voci


def avvisi_qualita(voci) -> list[str]:
    """Un avviso per ogni K in cui il k-means ha W maggiore del gerarchico."""
    return [
        f"K = {v['k']}: W del k-means ({v['w_kmeans']:.6f}) maggiore di quello del gerarchico "
        f"({v['w_gerarchico']:.6f}); possibile ottimo locale del k-means."
        for v in voci if v["w_kmeans_maggiore"]
    ]


def similarita_centroidi(centroide_a, centroide_b) -> float:
    """Similarità coseno tra due centroidi (medie di vettori a norma 1, quindi di norma ≤ 1)."""
    a = np.asarray(centroide_a, dtype=float)
    b = np.asarray(centroide_b, dtype=float)
    norme = float(np.linalg.norm(a) * np.linalg.norm(b))
    if norme == 0:
        raise ValueError("Un centroide nullo non ha direzione.")
    return float(a @ b / norme)
