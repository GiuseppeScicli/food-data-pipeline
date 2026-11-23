"""Grafici degli indicatori al variare di K e dendrogrammi colorati per K = 2..65."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # nessuna finestra: i grafici sono solo salvati su file

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402
from scipy.cluster.hierarchy import dendrogram, is_valid_linkage  # noqa: E402

from analisi.macro.clustering.gerarchico.calcolo import (  # noqa: E402
    membri_nodi,
    radici_per_partizione,
)


K_MASSIMO = 65

GRUPPI_INDICATORI = {
    "distanze": (
        "Distanze di fusione al variare del numero di cluster",
        [
            ("distanza", "Distanza di fusione"),
            ("variazione_assoluta_distanza", "Variazione assoluta della distanza di fusione"),
            ("variazione_percentuale_distanza", "Variazione percentuale della distanza di fusione (%)"),
        ],
    ),
    "varianza": (
        "Dispersione interna al variare del numero di cluster",
        [
            ("varianza_intracluster", "Varianza intracluster"),
            ("variazione_assoluta_varianza_intracluster", "Variazione assoluta della varianza intracluster"),
            ("variazione_percentuale_varianza_intracluster", "Variazione percentuale della varianza intracluster (%)"),
        ],
    ),
    "bilanciamento": (
        "Bilanciamento e numerosità dei cluster",
        [
            ("coefficiente_variazione_osservazioni_cluster", "Coefficiente di variazione delle numerosità"),
            ("numero_medio_osservazioni_cluster", "Numero medio di osservazioni per cluster"),
            ("numero_minimo_osservazioni_cluster", "Numero minimo di osservazioni per cluster"),
            ("numero_massimo_osservazioni_cluster", "Numero massimo di osservazioni per cluster"),
        ],
    ),
}

# 65 colori saturi ben distinguibili tra loro e con contrasto almeno 3:1 sul bianco.
# L'ordine è fisso: il colore resta associato al numero del cluster al variare di K.
PALETTE = [
    "#2078b7", "#ff0000", "#00a700", "#0000ff", "#ff00af",
    "#583800", "#00a78f", "#581897", "#cf788f", "#d78000",
    "#df18ff", "#005000", "#970018", "#8f9708", "#0078ff",
    "#583060", "#bf78d7", "#ff0068", "#878f60", "#9f0060",
    "#085040", "#bf7850", "#6850ff", "#ef6038", "#783038",
    "#104097", "#309f50", "#389fb7", "#b718b7", "#9f87b7",
    "#f7589f", "#8f6800", "#e75868", "#974000", "#184068",
    "#586008", "#873087", "#bf68ff", "#788fef", "#e70030",
    "#488000", "#2000c7", "#8f08cf", "#384018", "#ff10df",
    "#387848", "#d750b7", "#0040c7", "#8060d7", "#9700ff",
    "#974878", "#7860af", "#006878", "#ff6000", "#9f6860",
    "#bf0050", "#789f50", "#b71800", "#d770af", "#af8f50",
    "#702008", "#af4840", "#b78f00", "#870030", "#806840",
]
GRIGIO = "#b0b0b0"


def grafici_indicatori(fusioni: pd.DataFrame, percorsi: dict[str, Path]) -> dict[str, Path]:
    """Salva i tre grafici (distanze, varianza, bilanciamento) per K da 1 a 65.

    ``percorsi`` associa a ogni gruppo di GRUPPI_INDICATORI il file di destinazione.
    """
    if set(percorsi) != set(GRUPPI_INDICATORI):
        raise ValueError("Servono i percorsi di: " + ", ".join(GRUPPI_INDICATORI))
    if fusioni.empty:
        raise ValueError("Il DataFrame delle fusioni è vuoto.")
    colonne = ["numero_cluster"] + [
        nome for _, variabili in GRUPPI_INDICATORI.values() for nome, _ in variabili
    ]
    mancanti = [c for c in colonne if c not in fusioni.columns]
    if mancanti:
        raise KeyError("Colonne mancanti per i grafici: " + ", ".join(mancanti))
    dati = fusioni[colonne].apply(pd.to_numeric, errors="coerce")
    if not np.isfinite(dati.to_numpy(dtype=float)).all():
        raise ValueError("Gli indicatori dei grafici devono essere numerici e finiti.")
    dati = dati.sort_values("numero_cluster")
    dati = dati.loc[dati["numero_cluster"] <= K_MASSIMO]

    salvati = {}
    for nome, (titolo, variabili) in GRUPPI_INDICATORI.items():
        colonne_figura = 2 if len(variabili) == 4 else 1
        righe_figura = len(variabili) // colonne_figura
        figura, assi = plt.subplots(
            righe_figura, colonne_figura, figsize=(18, 5 * righe_figura),
            sharex=True, squeeze=False, layout="constrained",
        )
        try:
            figura.suptitle(titolo, fontsize=18, fontweight="bold")
            for asse, (colonna, etichetta) in zip(assi.flat, variabili):
                asse.plot(
                    dati["numero_cluster"], dati[colonna], color="#246a86", linewidth=2.2,
                    marker="o", markersize=5.5, markerfacecolor="white", markeredgewidth=1.5,
                )
                for i, (k, valore) in enumerate(zip(dati["numero_cluster"], dati[colonna])):
                    asse.annotate(
                        f"{valore:.3g}", (k, valore), xytext=(0, 8 if i % 2 == 0 else -12),
                        textcoords="offset points", ha="center", va="center",
                        fontsize=7, color="#164559",
                    )
                asse.set_title(etichetta, fontsize=13, pad=12, fontweight="bold")
                asse.set_xlabel("Numero di cluster (K)", fontsize=11)
                asse.set_ylabel(
                    "Percentuale (%)" if colonna.startswith("variazione_percentuale") else "Valore",
                    fontsize=11,
                )
                asse.set_xlim(1, K_MASSIMO)
                asse.set_xticks(range(1, K_MASSIMO + 1))
                asse.tick_params(axis="x", labelrotation=45, labelsize=8)
                asse.tick_params(axis="y", labelsize=9)
                asse.grid(True, linestyle="--", linewidth=0.7, alpha=0.4)
                asse.margins(y=0.12)
                asse.spines[["top", "right"]].set_visible(False)
            percorso = Path(percorsi[nome])
            percorso.parent.mkdir(parents=True, exist_ok=True)
            figura.savefig(percorso, dpi=240, bbox_inches="tight")
            salvati[nome] = percorso
        finally:
            plt.close(figura)
    return salvati


def _colori_nodi_per_partizione(matrice, k_massimo):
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


def crea_dendrogrammi_colorati(matrice_linkage, etichette, cartella, *, titolo, k_massimo=K_MASSIMO):
    """Salva un PNG per K = 2..min(k_massimo, n) e restituisce {K: percorso}.

    Ordine delle foglie, assi e dimensioni sono fissi tra i K, così le figure sono
    confrontabili. I cluster invariati conservano il colore; a ogni divisione il
    figlio più numeroso eredita il colore del padre. I collegamenti tra cluster
    diversi sono grigi.
    """
    etichette = list(etichette)
    if len(etichette) < 2 or len(set(etichette)) != len(etichette):
        raise ValueError("Servono almeno due etichette univoche.")
    if not 2 <= k_massimo <= len(PALETTE):
        raise ValueError(f"k_massimo deve essere compreso tra 2 e {len(PALETTE)}.")
    matrice = np.asarray(matrice_linkage, dtype=float)
    if matrice.shape != (len(etichette) - 1, 4):
        raise ValueError("Matrice di linkage non coerente con le etichette.")
    is_valid_linkage(matrice, throw=True)
    cartella = Path(cartella)
    if cartella.exists() and not cartella.is_dir():
        raise ValueError("Il percorso dei dendrogrammi deve indicare una directory.")
    cartella.mkdir(parents=True, exist_ok=True)

    n = len(etichette)
    ordine = dendrogram(matrice, no_plot=True)["leaves"]
    limite_y = max(float(matrice[:, 2].max()) * 1.05, 1e-6)
    percorsi = {}
    for k, colori in _colori_nodi_per_partizione(matrice, k_massimo):
        figura, asse = plt.subplots(figsize=(20, 10))
        try:
            dendrogram(
                matrice, labels=etichette, leaf_rotation=90, leaf_font_size=5, ax=asse,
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
            asse.set_title(f"{titolo} — K = {k}", fontsize=16)
            asse.set_xlabel("Codice alimento", labelpad=10)
            asse.set_ylabel("Distanza di fusione")
            dimensioni = np.bincount(colori[:n], minlength=k)
            legenda = [
                Patch(color=PALETTE[i], label=f"Cluster {i + 1} (n={dimensioni[i]})")
                for i in range(k)
            ]
            legenda.append(Patch(color=GRIGIO, label="Collegamenti tra cluster"))
            figura.legend(handles=legenda, loc="lower center", ncol=8, fontsize=9)
            figura.subplots_adjust(left=0.06, right=0.98, bottom=0.34, top=0.91)
            percorso = cartella / f"dendrogramma_{k}_cluster.png"
            figura.savefig(percorso, dpi=180)
            percorsi[k] = percorso
        finally:
            plt.close(figura)
    return percorsi
