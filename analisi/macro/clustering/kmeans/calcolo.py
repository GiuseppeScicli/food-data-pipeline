"""Calcoli del k-means: partizioni da K = 1 a K massimo, numerazione e indicatori.

Le formule di W, B e T sono le stesse del clustering gerarchico
(``analisi.macro.clustering.gerarchico.calcolo``, documentate in
docs/analisi_macronutrienti/kmeans/03_indicatori.md) e la scomposizione
T = W + B è verificata a ogni K.

Numerazione dei cluster: le etichette restituite da KMeans sono arbitrarie.
Per K = 1 c'è un solo cluster; per ogni K ≥ 2 i cluster sono abbinati uno a uno
ai cluster di K − 1 massimizzando il numero di alimenti in comune (assegnazione
ungherese sulla tabella di sovrapposizione). Ogni cluster abbinato prende numero
e colore del cluster di K − 1; il cluster rimasto senza abbinamento prende il
numero K. Le partizioni k-means non sono annidate: tra K − 1 e K possono
spostarsi alimenti tra più cluster, e il loro numero è registrato.
"""

from __future__ import annotations

import warnings

import numpy as np
from scipy.optimize import linear_sum_assignment
from sklearn.cluster import KMeans
from sklearn.exceptions import ConvergenceWarning

from analisi.macro.clustering.gerarchico.calcolo import (
    _matrice_finita,
    _verifica_etichette,
    calcola_numerosita_cluster,
    calcola_varianza_totale,
    calcola_varianze_partizione,
    verifica_scomposizione_varianza,
)


INIT = "k-means++"
N_INIT = 50
RANDOM_STATE = 42
MAX_ITER = 300
# K del calcolo, del CSV e dei grafici degli indicatori: come K_MASSIMO del gerarchico.
K_MAX_CALCOLO = 65
# K dell'Excel e del confronto con il gerarchico: come l'Excel del gerarchico.
K_MIN_EXCEL = 2
K_MAX_EXCEL = 65
# K massimo dei grafici 3D (k-means e confronto): resta 16 per leggibilità.
K_MAX_3D = 16
TOLLERANZA_RELATIVA_INERZIA = 1e-6


class KMeansNonCoerenteError(RuntimeError):
    """Il risultato di KMeans non rispetta un controllo di coerenza."""


def esegui_kmeans(valori, k, *, n_init=N_INIT, random_state=RANDOM_STATE):
    """Esegue KMeans con K cluster; restituisce (etichette 0..K−1, numero di iterazioni, inerzia).

    Distanza euclidea sui valori passati (nessuna standardizzazione). Solleva
    KMeansNonCoerenteError se KMeans trova meno di K cluster distinti.
    """
    matrice = _matrice_finita(valori)
    if isinstance(k, bool) or not isinstance(k, (int, np.integer)) or not 1 <= k <= len(matrice):
        raise ValueError("k deve essere un intero tra 1 e il numero di osservazioni.")
    modello = KMeans(
        n_clusters=int(k), init=INIT, n_init=n_init, max_iter=MAX_ITER,
        random_state=random_state,
    )
    with warnings.catch_warnings():
        warnings.simplefilter("error", ConvergenceWarning)
        try:
            etichette = modello.fit_predict(matrice)
        except ConvergenceWarning as avviso:
            raise KMeansNonCoerenteError(f"K = {k}: {avviso}") from avviso
    if len(np.unique(etichette)) != k:
        raise KMeansNonCoerenteError(f"K = {k}: KMeans ha prodotto cluster vuoti.")
    return np.asarray(etichette, dtype=int), int(modello.n_iter_), float(modello.inertia_)


def tabella_sovrapposizione(precedenti, correnti, k_precedente, k_corrente):
    """Matrice k_corrente × k_precedente: alimenti del cluster corrente i nel cluster precedente j."""
    tabella = np.zeros((k_corrente, k_precedente), dtype=int)
    np.add.at(tabella, (np.asarray(correnti, dtype=int), np.asarray(precedenti, dtype=int)), 1)
    return tabella


def allinea_etichette(precedenti, correnti):
    """Rinumera ``correnti`` (K cluster) secondo i cluster di ``precedenti`` (K − 1 cluster).

    Le etichette sono interi da 0. Restituisce le nuove etichette: i K − 1 cluster
    abbinati con l'assegnazione che massimizza gli alimenti in comune prendono
    l'etichetta del cluster precedente abbinato, il restante prende K − 1.
    """
    precedenti = np.asarray(precedenti, dtype=int)
    correnti = np.asarray(correnti, dtype=int)
    if precedenti.shape != correnti.shape or precedenti.ndim != 1:
        raise ValueError("Le due partizioni devono avere la stessa lunghezza.")
    k_precedente = int(precedenti.max()) + 1
    k_corrente = int(correnti.max()) + 1
    if k_corrente != k_precedente + 1:
        raise ValueError("La partizione corrente deve avere un cluster in più della precedente.")
    if len(np.unique(precedenti)) != k_precedente or len(np.unique(correnti)) != k_corrente:
        raise ValueError("Le etichette devono essere consecutive da 0, senza cluster vuoti.")

    tabella = tabella_sovrapposizione(precedenti, correnti, k_precedente, k_corrente)
    righe, colonne = linear_sum_assignment(tabella, maximize=True)
    nuova = np.full(k_corrente, k_corrente - 1, dtype=int)
    nuova[righe] = colonne
    return nuova[correnti]


def origine_cluster(precedenti, correnti):
    """Per ogni cluster corrente: (cluster precedente prevalente, alimenti in comune, numerosità).

    Numeri dei cluster da 1. A parità prevale il cluster precedente con numero minore.
    """
    precedenti = np.asarray(precedenti, dtype=int)
    correnti = np.asarray(correnti, dtype=int)
    k_precedente = int(precedenti.max()) + 1
    k_corrente = int(correnti.max()) + 1
    tabella = tabella_sovrapposizione(precedenti, correnti, k_precedente, k_corrente)
    return [
        [int(tabella[i].argmax()) + 1, int(tabella[i].max()), int(tabella[i].sum())]
        for i in range(k_corrente)
    ]


def partizioni_kmeans(valori, codici, k_max=K_MAX_CALCOLO, *, n_init=N_INIT, random_state=RANDOM_STATE):
    """Una voce per K da 1 a ``k_max`` con partizione, numerazione e indicatori.

    Per confrontare i grafici con quelli del gerarchico, la variazione di W a K
    è definita come nel gerarchico: W(K) − W(K + 1), e la variazione percentuale
    è riferita a W(K + 1). Per questo si calcola anche la partizione in
    ``k_max + 1`` cluster, usata solo per la variazione a ``k_max`` e restituita
    a parte. Restituisce (voci, voce di supporto in k_max + 1 cluster).
    """
    codici = _verifica_etichette(codici)
    matrice = _matrice_finita(valori)
    n = len(matrice)
    if matrice.shape[0] != len(codici):
        raise ValueError("valori deve avere una riga per ogni codice.")
    if isinstance(k_max, bool) or not isinstance(k_max, int) or not 2 <= k_max < n:
        raise ValueError("k_max deve essere un intero tra 2 e il numero di alimenti − 1.")

    totale = calcola_varianza_totale(matrice)
    voci = []
    precedenti = np.zeros(n, dtype=int)
    for k in range(1, k_max + 2):
        if k == 1:
            etichette, iterazioni, inerzia = precedenti, 0, totale * n
        else:
            grezze, iterazioni, inerzia = esegui_kmeans(
                matrice, k, n_init=n_init, random_state=random_state
            )
            etichette = allinea_etichette(precedenti, grezze)
        indici = [np.flatnonzero(etichette == j).tolist() for j in range(k)]
        intra, tra = calcola_varianze_partizione(matrice, indici)
        verifica_scomposizione_varianza(intra, tra, totale)
        # Con i centroidi = medie dei membri, W non supera l'inerzia di KMeans / n.
        if intra > inerzia / n * (1 + TOLLERANZA_RELATIVA_INERZIA) + 1e-12:
            raise KMeansNonCoerenteError(
                f"K = {k}: W = {intra!r} supera l'inerzia di KMeans / n = {inerzia / n!r}."
            )
        composizione = [[codici[i] for i in elementi] for elementi in indici]
        voci.append({
            "numero_cluster": k,
            "etichette": etichette,
            "varianza_intracluster": intra,
            "varianza_tra_cluster": tra,
            "varianza_totale": totale,
            "r2": tra / totale if totale > 0 else 0.0,
            "inerzia_kmeans": inerzia,
            "scarto_relativo_inerzia": (inerzia / n - intra) / totale if totale > 0 else 0.0,
            "iterazioni_kmeans": iterazioni,
            "alimenti_che_cambiano_cluster": int((etichette != precedenti).sum()) if k > 1 else 0,
            "origine_cluster": origine_cluster(precedenti, etichette) if k > 1 else [[1, n, n]],
            "composizione_cluster": composizione,
            "centroidi": [matrice[elementi].mean(axis=0).tolist() for elementi in indici],
            **calcola_numerosita_cluster(composizione),
        })
        precedenti = etichette

    supporto = voci.pop()
    for posizione, voce in enumerate(voci):
        successiva = voci[posizione + 1] if posizione + 1 < len(voci) else supporto
        w_successiva = successiva["varianza_intracluster"]
        variazione = voce["varianza_intracluster"] - w_successiva
        voce["variazione_assoluta_varianza_intracluster"] = variazione
        voce["variazione_percentuale_varianza_intracluster"] = (
            variazione / w_successiva * 100 if w_successiva != 0 else 0.0
        )
    return voci, supporto


def avvisi_varianza_non_decrescente(voci, supporto=None) -> list[str]:
    """Segnala i K in cui W non diminuisce rispetto a K − 1 (possibile ottimo locale)."""
    sequenza = list(voci) + ([supporto] if supporto is not None else [])
    avvisi = []
    for prima, dopo in zip(sequenza, sequenza[1:]):
        if dopo["varianza_intracluster"] >= prima["varianza_intracluster"]:
            avvisi.append(
                f"W non diminuisce passando da K = {prima['numero_cluster']} "
                f"a K = {dopo['numero_cluster']}."
            )
    return avvisi
