"""Grafici degli indicatori e dendrogrammi colorati del clustering semantico.

I grafici degli indicatori usano ``grafici_indicatori`` dei macronutrienti con
etichette che indicano la distanza coseno. I dendrogrammi hanno la stessa
colorazione e numerazione dei cluster di quelli dei macronutrienti, ma i nomi
delle chiavi come etichette, una figura più larga per renderli leggibili e
l'asse della distanza coseno.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # nessuna finestra: i grafici sono solo salvati su file

import matplotlib.pyplot as plt  # noqa: E402
import math  # noqa: E402

import numpy as np  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402
from scipy.cluster.hierarchy import dendrogram, is_valid_linkage  # noqa: E402

from analisi.macro.clustering.gerarchico.calcolo import (  # noqa: E402
    membri_nodi,
    radici_per_partizione,
)
from analisi.macro.clustering.gerarchico.grafici import GRUPPI_INDICATORI  # noqa: E402
from analisi.macro.clustering.gerarchico.palette import GRIGIO, PALETTE  # noqa: E402


K_MASSIMO = 65

# Impaginazione dei dendrogrammi: la legenda sta sotto i nomi delle chiavi
# (ruotati di 90°) e il margine inferiore cresce con le righe di legenda che
# servono al K più alto, così legenda e nomi non si sovrappongono.
ALTEZZA_FIGURA = 13.0  # pollici
COLONNE_LEGENDA = 17
SPAZIO_ETICHETTE = 2.55  # pollici sotto l'asse per i nomi e il titolo dell'asse x
ALTEZZA_RIGA_LEGENDA = 0.24  # pollici per riga di legenda (fontsize 10)

_SOSTITUZIONI_ETICHETTE = {
    "distanza": "Distanza coseno di fusione",
    "variazione_assoluta_distanza": "Variazione assoluta della distanza coseno di fusione",
    "variazione_percentuale_distanza": "Variazione percentuale della distanza coseno di fusione (%)",
}
GRUPPI_INDICATORI_COSENO = {
    nome: (
        titolo.replace("Distanze di fusione", "Distanze coseno di fusione"),
        [(colonna, _SOSTITUZIONI_ETICHETTE.get(colonna, etichetta)) for colonna, etichetta in variabili],
    )
    for nome, (titolo, variabili) in GRUPPI_INDICATORI.items()
}


def colori_nodi_per_partizione(matrice, k_massimo):
    """Per ogni K, colore (indice di palette) di foglie e fusioni; -1 se la fusione unisce cluster diversi."""
    n = len(matrice) + 1
    membri = membri_nodi(matrice, n)
    for k, radici in radici_per_partizione(matrice, k_massimo):
        if k == 1:
            continue
        colori = np.full(2 * n - 1, -1, dtype=int)
        for colore, radice in enumerate(radici):
            colori[membri[radice]] = colore
        for i, (sinistro, destro, _, _) in enumerate(matrice):
            if colori[int(sinistro)] == colori[int(destro)]:
                colori[n + i] = colori[int(sinistro)]
        yield k, colori


def margine_inferiore_dendrogrammi(k_massimo):
    """Frazione dell'altezza della figura riservata a nomi delle chiavi e legenda.

    Dipende dalle righe di legenda del K più alto (K cluster più la voce dei
    collegamenti), ed è la stessa per tutti i K di un'esecuzione.
    """
    righe = math.ceil((k_massimo + 1) / COLONNE_LEGENDA)
    return (SPAZIO_ETICHETTE + righe * ALTEZZA_RIGA_LEGENDA) / ALTEZZA_FIGURA


def crea_dendrogrammi_colorati(matrice_linkage, nomi, cartella, *, titolo, k_massimo=K_MASSIMO):
    """Salva un PNG per K = 2..min(k_massimo, n) con i nomi delle chiavi; restituisce {K: percorso}.

    Ordine delle foglie, assi e dimensioni sono fissi tra i K. I cluster
    invariati conservano il colore; a ogni divisione il figlio più numeroso
    eredita il colore del padre. I collegamenti tra cluster diversi sono grigi.
    """
    nomi = list(nomi)
    if len(nomi) < 2 or len(set(nomi)) != len(nomi):
        raise ValueError("Servono almeno due nomi univoci.")
    if not 2 <= k_massimo <= min(len(PALETTE), len(nomi)):
        raise ValueError(f"k_massimo deve essere tra 2 e {min(len(PALETTE), len(nomi))}.")
    matrice = np.asarray(matrice_linkage, dtype=float)
    if matrice.shape != (len(nomi) - 1, 4):
        raise ValueError("Matrice di linkage non coerente con i nomi.")
    is_valid_linkage(matrice, throw=True)
    cartella = Path(cartella)
    if cartella.exists() and not cartella.is_dir():
        raise ValueError("Il percorso dei dendrogrammi deve indicare una directory.")
    cartella.mkdir(parents=True, exist_ok=True)

    n = len(nomi)
    ordine = dendrogram(matrice, no_plot=True)["leaves"]
    limite_y = max(float(matrice[:, 2].max()) * 1.05, 1e-6)
    larghezza = max(20.0, 0.11 * n)
    margine_inferiore = margine_inferiore_dendrogrammi(min(k_massimo, n))
    percorsi = {}
    for k, colori in colori_nodi_per_partizione(matrice, k_massimo):
        figura, asse = plt.subplots(figsize=(larghezza, ALTEZZA_FIGURA))
        try:
            dendrogram(
                matrice, labels=nomi, leaf_rotation=90, leaf_font_size=6, ax=asse,
                link_color_func=lambda nodo: PALETTE[colori[nodo]] if colori[nodo] >= 0 else GRIGIO,
            )
            colori_foglie = [PALETTE[colori[i]] for i in ordine]
            for etichetta, colore in zip(asse.get_xticklabels(), colori_foglie):
                etichetta.set_color(colore)
            asse.scatter(
                np.arange(n) * 10 + 5, np.zeros(n), c=colori_foglie,
                marker="|", s=90, linewidths=2, clip_on=False, zorder=5,
            )
            asse.set_xlim(0, 10 * n)
            asse.set_ylim(0, limite_y)
            asse.set_title(f"{titolo} — K = {k}", fontsize=18)
            asse.set_xlabel("Chiave", labelpad=10)
            asse.set_ylabel("Distanza coseno di fusione (1 − similarità)")
            dimensioni = np.bincount(colori[:n], minlength=k)
            legenda = [
                Patch(color=PALETTE[i], label=f"Cluster {i + 1} (n={dimensioni[i]})")
                for i in range(k)
            ]
            legenda.append(Patch(color=GRIGIO, label="Collegamenti tra cluster"))
            figura.legend(
                handles=legenda, loc="lower center", bbox_to_anchor=(0.5, 0.005),
                ncol=COLONNE_LEGENDA, fontsize=10,
            )
            figura.subplots_adjust(left=0.03, right=0.995, bottom=margine_inferiore, top=0.94)
            percorso = cartella / f"dendrogramma_{k}_cluster.png"
            figura.savefig(percorso, dpi=150)
            percorsi[k] = percorso
        finally:
            plt.close(figura)
    return percorsi
