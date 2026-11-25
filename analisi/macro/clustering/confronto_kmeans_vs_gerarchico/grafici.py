"""Grafico di ARI e AMI al variare di K, nello stile dei grafici degli indicatori del gerarchico."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # nessuna finestra: il grafico è solo salvato su file

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from analisi.macro.clustering.confronto_kmeans_vs_gerarchico.calcolo import (  # noqa: E402
    SOGLIE_INTERPRETAZIONE,
)
from analisi.macro.clustering.gerarchico.palette import GRIGIO, PALETTE  # noqa: E402


# Due colori della palette dei cluster, ben distinti tra loro.
COLORE_ARI = PALETTE[0]
COLORE_AMI = PALETTE[9]
SERIE = (("ari", "ARI (Adjusted Rand Index)", COLORE_ARI), ("ami", "AMI (Adjusted Mutual Information)", COLORE_AMI))


TITOLO_PREDEFINITO = "Accordo tra k-means e gerarchico (complete) al variare di K"


def grafico_ari_ami(voci: list[dict], percorso, *, titolo=TITOLO_PREDEFINITO) -> Path:
    """Salva il grafico di ARI e AMI per i K di ``voci`` (asse Y fisso da 0 a 1)."""
    if not voci:
        raise ValueError("Nessun K da rappresentare.")
    valori_k = [voce["k"] for voce in voci]
    if valori_k != sorted(set(valori_k)):
        raise ValueError("I K devono essere distinti e in ordine crescente.")
    for chiave, _, _ in SERIE:
        valori = np.array([voce[chiave] for voce in voci], dtype=float)
        if not np.isfinite(valori).all() or (valori > 1 + 1e-12).any():
            raise ValueError(f"I valori di {chiave.upper()} devono essere finiti e non superiori a 1.")

    figura, asse = plt.subplots(figsize=(14, 7), layout="constrained")
    try:
        figura.suptitle(titolo, fontsize=16, fontweight="bold")
        for soglia, testo in SOGLIE_INTERPRETAZIONE:
            asse.axhline(soglia, color=GRIGIO, linestyle="--", linewidth=1, zorder=1)
            asse.annotate(
                f"{testo} ≥ {soglia:g}".replace(".", ","), (1, soglia), xycoords=("axes fraction", "data"),
                xytext=(-4, 3), textcoords="offset points", ha="right", va="bottom",
                fontsize=8, color="#666666",
            )
        for posizione, (chiave, etichetta, colore) in enumerate(SERIE):
            valori = [voce[chiave] for voce in voci]
            asse.plot(
                valori_k, valori, color=colore, linewidth=2.2, label=etichetta, zorder=3,
                marker="o", markersize=6, markerfacecolor="white", markeredgewidth=1.6,
            )
            for k, valore in zip(valori_k, valori):
                asse.annotate(
                    f"{valore:.2f}".replace(".", ","), (k, valore),
                    xytext=(0, 12 if posizione == 0 else -15), textcoords="offset points",
                    ha="center", va="center", fontsize=7.5, color=colore,
                )
        asse.set_xlabel("Numero di cluster (K)", fontsize=11)
        asse.set_ylabel("Valore dell'indice", fontsize=11)
        asse.set_xlim(valori_k[0] - 0.5, valori_k[-1] + 0.5)
        asse.set_xticks(valori_k)
        minimo = min(0.0, *(voce[chiave] for voce in voci for chiave, _, _ in SERIE))
        asse.set_ylim(minimo, 1.0)
        asse.set_yticks(np.round(np.arange(0, 1.01, 0.1), 1))
        asse.grid(True, linestyle="--", linewidth=0.7, alpha=0.4)
        asse.spines[["top", "right"]].set_visible(False)
        asse.legend(loc="upper right", bbox_to_anchor=(1, 0.95), fontsize=10, frameon=False)
        percorso = Path(percorso)
        percorso.parent.mkdir(parents=True, exist_ok=True)
        figura.savefig(percorso, dpi=240, bbox_inches="tight")
    finally:
        plt.close(figura)
    return percorso
