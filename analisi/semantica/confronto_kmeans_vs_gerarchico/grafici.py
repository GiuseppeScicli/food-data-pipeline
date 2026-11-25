"""Grafici del confronto semantico.

- ``ari_ami_per_k.png``: il grafico di ARI e AMI dei macronutrienti, con il metodo
  gerarchico nel titolo;
- ``qualita_per_k.png``: W e silhouette coseno dei due metodi al variare di K, in
  due pannelli, con i colori della palette dei cluster.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # nessuna finestra: i grafici sono solo salvati su file

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from analisi.macro.clustering.confronto_kmeans_vs_gerarchico.grafici import grafico_ari_ami  # noqa: E402
from analisi.macro.clustering.gerarchico.palette import GRIGIO, PALETTE  # noqa: E402


COLORE_KMEANS = PALETTE[0]
COLORE_GERARCHICO = PALETTE[9]


def grafico_ari_ami_semantico(voci, percorso, *, metodo) -> Path:
    return grafico_ari_ami(
        voci, percorso,
        titolo=f"Accordo tra k-means e gerarchico ({metodo}) sulle chiavi al variare di K",
    )


def grafico_qualita(qualita: list[dict], percorso, *, metodo) -> Path:
    """Salva W (in alto) e silhouette coseno (in basso) dei due metodi per i K di ``qualita``."""
    if not qualita:
        raise ValueError("Nessun K da rappresentare.")
    valori_k = [q["k"] for q in qualita]
    if valori_k != sorted(set(valori_k)):
        raise ValueError("I K devono essere distinti e in ordine crescente.")
    serie = [
        ("w", "Varianza intracluster W (vettori a norma 1)"),
        ("silhouette", "Silhouette media (distanza coseno)"),
    ]
    for chiave, _ in serie:
        for metodo_serie in ("kmeans", "gerarchico"):
            valori = np.array([q[f"{chiave}_{metodo_serie}"] for q in qualita], dtype=float)
            if not np.isfinite(valori).all():
                raise ValueError(f"I valori di {chiave} devono essere finiti.")

    figura, assi = plt.subplots(2, 1, figsize=(14, 10), sharex=True, layout="constrained")
    try:
        figura.suptitle(
            f"Qualità delle partizioni delle chiavi: k-means e gerarchico ({metodo})",
            fontsize=16, fontweight="bold",
        )
        for asse, (chiave, etichetta) in zip(assi, serie):
            for metodo_serie, nome, colore in (
                ("kmeans", "k-means", COLORE_KMEANS), ("gerarchico", f"gerarchico ({metodo})", COLORE_GERARCHICO),
            ):
                asse.plot(
                    valori_k, [q[f"{chiave}_{metodo_serie}"] for q in qualita], color=colore,
                    linewidth=2.0, label=nome, marker="o", markersize=4,
                    markerfacecolor="white", markeredgewidth=1.3,
                )
            if chiave == "silhouette":
                asse.axhline(0, color=GRIGIO, linestyle="--", linewidth=1)
            asse.set_ylabel(etichetta, fontsize=11)
            asse.grid(True, linestyle="--", linewidth=0.7, alpha=0.4)
            asse.spines[["top", "right"]].set_visible(False)
            asse.legend(loc="best", fontsize=10, frameon=False)
        assi[-1].set_xlabel("Numero di cluster (K)", fontsize=11)
        passo = 1 if len(valori_k) <= 30 else 5
        assi[-1].set_xticks([k for k in valori_k if k == valori_k[0] or k % passo == 0])
        assi[-1].set_xlim(valori_k[0] - 0.5, valori_k[-1] + 0.5)
        percorso = Path(percorso)
        percorso.parent.mkdir(parents=True, exist_ok=True)
        figura.savefig(percorso, dpi=200, bbox_inches="tight")
    finally:
        plt.close(figura)
    return percorso
