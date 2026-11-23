"""Calcoli del confronto tra partizioni k-means e gerarchiche.

Per ogni K le due partizioni sono convertite in etichette sullo stesso ordine
dei codici alimento e confrontate con:

- **ARI** (Adjusted Rand Index, ``sklearn.metrics.adjusted_rand_score``): accordo
  sulle coppie di alimenti (stesso cluster / cluster diversi) corretto per il
  caso; 1 = partizioni identiche, circa 0 = accordo casuale, può essere negativo;
- **AMI** (Adjusted Mutual Information, ``adjusted_mutual_info_score`` con media
  aritmetica): informazione condivisa corretta per il caso, stessa scala;
- **quota concordante**: alimenti nello stesso cluster dopo l'abbinamento uno a
  uno dei cluster dei due metodi che massimizza gli alimenti in comune
  (assegnazione ungherese sulla tabella di contingenza), diviso per n.

Le stesse coppie abbinate, con gli alimenti in comune e solo di un metodo e
l'indice di Jaccard, alimentano l'Excel degli abbinamenti e il grafico 3D
(``abbinamenti_per_k``).

Le formule e la loro interpretazione sono in
docs/analisi_macronutrienti/confronto_kmeans_gerarchico/02_metodo.md.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment
from sklearn.metrics import adjusted_mutual_info_score, adjusted_rand_score


METODO_AMI = "arithmetic"

# Soglie convenzionali di lettura (non regole statistiche): limite inferiore e testo.
SOGLIE_INTERPRETAZIONE = (
    (0.8, "forte"),
    (0.5, "buono"),
    (0.2, "moderato"),
)
INTERPRETAZIONE_MINIMA = "scarso"

# Una coppia abbinata con Jaccard (in comune / unione) sotto questa soglia è segnalata come debole.
SOGLIA_JACCARD_DEBOLE = 0.2


class PartizioniNonConfrontabiliError(ValueError):
    """Le due partizioni non si riferiscono agli stessi alimenti o non sono valide."""


def etichette_da_composizione(composizione, codici) -> np.ndarray:
    """Etichette 0..K−1 nell'ordine di ``codici``: il cluster i (da 1) diventa l'etichetta i − 1.

    Solleva PartizioniNonConfrontabiliError se un cluster è vuoto o se gli
    alimenti della composizione non coincidono, uno per uno, con ``codici``.
    """
    codici = [str(c) for c in codici]
    posizione = {c: i for i, c in enumerate(codici)}
    if len(posizione) != len(codici):
        raise PartizioniNonConfrontabiliError("I codici alimento devono essere univoci.")
    etichette = np.full(len(codici), -1, dtype=int)
    for numero, cluster in enumerate(composizione):
        if not cluster:
            raise PartizioniNonConfrontabiliError(f"Il cluster {numero + 1} è vuoto.")
        for codice in cluster:
            indice = posizione.get(str(codice))
            if indice is None:
                raise PartizioniNonConfrontabiliError(
                    f"L'alimento {codice} non appartiene all'insieme confrontato."
                )
            if etichette[indice] != -1:
                raise PartizioniNonConfrontabiliError(f"L'alimento {codice} compare in più cluster.")
            etichette[indice] = numero
    mancanti = int((etichette == -1).sum())
    if mancanti:
        raise PartizioniNonConfrontabiliError(f"{mancanti} alimenti non sono assegnati a nessun cluster.")
    return etichette


def _verifica_coppia(etichette_a, etichette_b):
    a = np.asarray(etichette_a, dtype=int)
    b = np.asarray(etichette_b, dtype=int)
    if a.ndim != 1 or a.shape != b.shape or len(a) == 0:
        raise PartizioniNonConfrontabiliError("Le due partizioni devono avere la stessa lunghezza, non nulla.")
    for etichette in (a, b):
        if etichette.min() < 0 or len(np.unique(etichette)) != etichette.max() + 1:
            raise PartizioniNonConfrontabiliError("Le etichette devono essere consecutive da 0, senza cluster vuoti.")
    return a, b


def tabella_contingenza(etichette_righe, etichette_colonne) -> np.ndarray:
    """Matrice K_righe × K_colonne: alimenti nel cluster i delle righe e j delle colonne."""
    righe, colonne = _verifica_coppia(etichette_righe, etichette_colonne)
    tabella = np.zeros((righe.max() + 1, colonne.max() + 1), dtype=int)
    np.add.at(tabella, (righe, colonne), 1)
    return tabella


def abbinamento_cluster(tabella) -> list[tuple[int, int, int]]:
    """Abbinamento uno a uno che massimizza gli alimenti in comune.

    Restituisce (cluster riga, cluster colonna, alimenti in comune), numeri da 1,
    ordinati per cluster riga. Con K diversi alcuni cluster restano senza abbinamento.
    """
    tabella = np.asarray(tabella)
    righe, colonne = linear_sum_assignment(tabella, maximize=True)
    return [(int(r) + 1, int(c) + 1, int(tabella[r, c])) for r, c in zip(righe, colonne)]


def quota_concordante(etichette_a, etichette_b) -> float:
    """Quota di alimenti nello stesso cluster dopo l'abbinamento ottimo dei cluster."""
    tabella = tabella_contingenza(etichette_a, etichette_b)
    return sum(comuni for _, _, comuni in abbinamento_cluster(tabella)) / int(tabella.sum())


def ari(etichette_a, etichette_b) -> float:
    a, b = _verifica_coppia(etichette_a, etichette_b)
    return float(adjusted_rand_score(a, b))


def ami(etichette_a, etichette_b) -> float:
    a, b = _verifica_coppia(etichette_a, etichette_b)
    return float(adjusted_mutual_info_score(a, b, average_method=METODO_AMI))


def interpreta(valore) -> str:
    """Etichetta convenzionale di lettura di ARI o AMI (vedi SOGLIE_INTERPRETAZIONE)."""
    for soglia, testo in SOGLIE_INTERPRETAZIONE:
        if valore >= soglia:
            return testo
    return INTERPRETAZIONE_MINIMA


def _verifica_partizioni_per_k(partizioni_kmeans, partizioni_gerarchico):
    if not partizioni_kmeans or set(partizioni_kmeans) != set(partizioni_gerarchico):
        raise PartizioniNonConfrontabiliError("Servono partizioni dei due metodi per gli stessi K.")
    for k in partizioni_kmeans:
        for nome, partizioni in (("k-means", partizioni_kmeans), ("gerarchico", partizioni_gerarchico)):
            etichette = np.asarray(partizioni[k], dtype=int)
            if len(np.unique(etichette)) != k:
                raise PartizioniNonConfrontabiliError(f"K = {k}: la partizione {nome} non ha {k} cluster.")
    return sorted(partizioni_kmeans)


def confronta_per_k(partizioni_kmeans: dict, partizioni_gerarchico: dict) -> list[dict]:
    """Una voce per K con ARI, AMI, quota concordante, contingenza e numerosità.

    ``partizioni_*`` associano a ogni K le etichette (0..K−1) nello stesso ordine
    di alimenti. Nella tabella di contingenza le righe sono i cluster k-means e
    le colonne i cluster gerarchici, con la numerazione dei rispettivi Excel.
    """
    voci = []
    for k in _verifica_partizioni_per_k(partizioni_kmeans, partizioni_gerarchico):
        km = partizioni_kmeans[k]
        ge = partizioni_gerarchico[k]
        tabella = tabella_contingenza(km, ge)
        valore_ari = ari(km, ge)
        valore_ami = ami(km, ge)
        voci.append({
            "k": k,
            "ari": valore_ari,
            "ami": valore_ami,
            "interpretazione_ari": interpreta(valore_ari),
            "interpretazione_ami": interpreta(valore_ami),
            "quota_concordante": quota_concordante(km, ge),
            "contingenza": tabella,
            "abbinamento": abbinamento_cluster(tabella),
            "numerosita_kmeans": tabella.sum(axis=1).tolist(),
            "numerosita_gerarchico": tabella.sum(axis=0).tolist(),
        })
    return voci


def jaccard(insieme_a, insieme_b) -> float:
    """Alimenti in comune diviso alimenti nell'unione (0 se entrambi vuoti)."""
    a, b = set(insieme_a), set(insieme_b)
    unione = len(a | b)
    return len(a & b) / unione if unione else 0.0


def abbinamenti_per_k(partizioni_kmeans: dict, partizioni_gerarchico: dict, valori) -> dict[int, list[dict]]:
    """Per ogni K, le coppie di cluster abbinate uno a uno con l'assegnazione ungherese.

    Ogni coppia contiene i numeri dei cluster (da 1, numerazione degli Excel dei
    due metodi), le numerosità, gli alimenti in comune, l'indice di Jaccard, il
    segnale ``debole`` (Jaccard < SOGLIA_JACCARD_DEBOLE), i centroidi dei due
    cluster e gli indici (posizioni nell'ordine dei codici) degli alimenti in
    comune, solo k-means e solo gerarchico. Le coppie sono ordinate per cluster k-means.
    """
    matrice = np.asarray(valori, dtype=float)
    risultato = {}
    for k in _verifica_partizioni_per_k(partizioni_kmeans, partizioni_gerarchico):
        km = np.asarray(partizioni_kmeans[k], dtype=int)
        ge = np.asarray(partizioni_gerarchico[k], dtype=int)
        if matrice.ndim != 2 or len(matrice) != len(km) or len(ge) != len(km):
            raise PartizioniNonConfrontabiliError("valori deve avere una riga per ogni alimento delle partizioni.")
        coppie = []
        for cluster_km, cluster_ge, comuni in abbinamento_cluster(tabella_contingenza(km, ge)):
            membri_km = set(np.flatnonzero(km == cluster_km - 1).tolist())
            membri_ge = set(np.flatnonzero(ge == cluster_ge - 1).tolist())
            indice_jaccard = jaccard(membri_km, membri_ge)
            coppie.append({
                "k": k,
                "cluster_kmeans": cluster_km,
                "cluster_gerarchico": cluster_ge,
                "numerosita_kmeans": len(membri_km),
                "numerosita_gerarchico": len(membri_ge),
                "in_comune": comuni,
                "jaccard": indice_jaccard,
                "debole": indice_jaccard < SOGLIA_JACCARD_DEBOLE,
                "centroide_kmeans": matrice[sorted(membri_km)].mean(axis=0).tolist(),
                "centroide_gerarchico": matrice[sorted(membri_ge)].mean(axis=0).tolist(),
                "indici_comuni": sorted(membri_km & membri_ge),
                "indici_solo_kmeans": sorted(membri_km - membri_ge),
                "indici_solo_gerarchico": sorted(membri_ge - membri_km),
            })
        risultato[k] = coppie
    return risultato


def matrice_indice(partizioni_kmeans: dict, partizioni_gerarchico: dict, funzione) -> pd.DataFrame:
    """Matrice K k-means (righe) × K gerarchico (colonne) dell'indice ``funzione`` (ari o ami)."""
    valori_k = _verifica_partizioni_per_k(partizioni_kmeans, partizioni_gerarchico)
    return pd.DataFrame(
        [[funzione(partizioni_kmeans[r], partizioni_gerarchico[c]) for c in valori_k] for r in valori_k],
        index=pd.Index(valori_k, name="K k-means"),
        columns=pd.Index(valori_k, name="K gerarchico"),
    )
