"""Linkage con distanza coseno e indicatori dei cluster di embedding.

La distanza tra due chiavi è d = 1 − cos(x_i, x_j), tra 0 e 2. Fusioni,
varianze W/B/T (verificate con T = W + B), bilanciamento e storia delle
divisioni sono quelli del clustering dei macronutrienti
(``analisi.macro.clustering.gerarchico.calcolo``), applicati ai vettori a
norma 1. Per vettori di norma 1 vale ||x_i − c_k||² = 1 − 2·cos(x_i, c_k) + ||c_k||²,
quindi una varianza intracluster piccola indica chiavi molto simili al centroide.
Le scelte sono descritte in docs/analisi_semantica/clustering_gerarchico/02_metodo.md.
"""

from __future__ import annotations

import numpy as np
from scipy.cluster.hierarchy import linkage
from scipy.spatial.distance import pdist

from analisi.macro.clustering.gerarchico.calcolo import calcola_dispersione_cluster


METODI_COSENO = frozenset({"single", "complete", "average", "weighted"})


def _vettori(valori, nome="vettori") -> np.ndarray:
    matrice = np.asarray(valori, dtype=float)
    if matrice.ndim != 2 or min(matrice.shape) < 1:
        raise ValueError(f"{nome} deve essere una matrice bidimensionale.")
    if not np.isfinite(matrice).all():
        raise ValueError(f"{nome} contiene valori non finiti.")
    return matrice


def normalizza(valori) -> np.ndarray:
    """Porta ogni riga a norma 1; rifiuta righe nulle."""
    matrice = _vettori(valori)
    norme = np.linalg.norm(matrice, axis=1)
    if (norme == 0).any():
        raise ValueError("vettori contiene righe nulle.")
    return matrice / norme[:, None]


def calcola_linkage_coseno(vettori, metodo="complete"):
    """Matrice di linkage di SciPy con distanza coseno (1 − similarità).

    Sono ammessi solo i metodi definiti per una distanza qualsiasi; ward,
    centroid e median richiedono la distanza euclidea e sono rifiutati. Gli
    scarti di arrotondamento negativi della distanza sono portati a zero.
    """
    if not isinstance(metodo, str) or metodo not in METODI_COSENO:
        raise ValueError(
            f"metodo {metodo!r} non ammesso con la distanza coseno. Valori ammessi: "
            + ", ".join(sorted(METODI_COSENO))
        )
    matrice = normalizza(vettori)
    if len(matrice) < 2:
        raise ValueError("Servono almeno due chiavi per il clustering.")
    distanze = np.clip(pdist(matrice, metric="cosine"), 0.0, 2.0)
    return linkage(distanze, method=metodo)


def similarita_coppie(vettori) -> np.ndarray:
    """Similarità coseno di tutte le coppie distinte (triangolo superiore)."""
    matrice = normalizza(vettori)
    similarita = matrice @ matrice.T
    return similarita[np.triu_indices(len(matrice), k=1)]


def statistiche_similarita(vettori) -> dict:
    """Distribuzione delle similarità coseno tra tutte le coppie di chiavi."""
    valori = similarita_coppie(vettori)
    if valori.size == 0:
        return {"numero_coppie": 0}
    quartili = np.percentile(valori, [25, 50, 75])
    return {
        "numero_coppie": int(valori.size),
        "minimo": float(valori.min()),
        "primo_quartile": float(quartili[0]),
        "mediana": float(quartili[1]),
        "media": float(valori.mean()),
        "terzo_quartile": float(quartili[2]),
        "massimo": float(valori.max()),
        "deviazione_standard": float(valori.std()),
    }


def indicatori_cluster(vettori_cluster, nomi) -> dict:
    """Indicatori di un cluster di vettori a norma 1.

    - ``numerosita``;
    - ``varianza_totale`` e ``deviazione_standard_totale``: dispersione intorno al
      centroide, come nei macronutrienti (divisore n_k);
    - ``similarita_media``: media delle similarità coseno tra le coppie del
      cluster (``None`` per un cluster di una sola chiave);
    - ``rappresentante`` e ``similarita_rappresentante``: la chiave più simile
      al centroide (a parità, la prima in ordine).
    """
    matrice = normalizza(vettori_cluster)
    nomi = list(nomi)
    if len(nomi) != len(matrice):
        raise ValueError("Serve un nome per ogni vettore del cluster.")
    dispersione = calcola_dispersione_cluster(matrice)
    centroide = matrice.mean(axis=0)
    norma = float(np.linalg.norm(centroide))
    vicinanza = matrice @ (centroide / norma) if norma > 0 else np.zeros(len(matrice))
    migliore = int(np.argmax(vicinanza))
    coppie = similarita_coppie(matrice)
    return {
        "numerosita": len(matrice),
        "varianza_totale": dispersione["varianza_totale"],
        "deviazione_standard_totale": dispersione["deviazione_standard_totale"],
        "similarita_media": float(coppie.mean()) if coppie.size else None,
        "rappresentante": nomi[migliore],
        "similarita_rappresentante": float(vicinanza[migliore]),
    }
