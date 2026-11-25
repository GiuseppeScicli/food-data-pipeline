"""Grafici della varianza spiegata per la PCA degli embedding.

Con centinaia di componenti il grafico dei macronutrienti (una barra etichettata
per componente) diventerebbe illeggibile, quindi i grafici sono due:

- ``grafico_varianza_spiegata_prime``: stesso stile, limitato alle prime N componenti;
- ``grafico_varianza_cumulata``: curva cumulata su tutte le componenti, con le soglie.
"""

from __future__ import annotations

import matplotlib

matplotlib.use("Agg")  # nessuna finestra: i grafici sono solo salvati su file

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from analisi.macro.pca.grafici import COLORE_LINEA, COLORE_TESTO, _percentuale, _salva  # noqa: E402


COLORE_SOGLIE = "#8a4b2a"
PASSO_ETICHETTE_CUMULATA = 5


def _verifica_rapporto(rapporto_varianza) -> np.ndarray:
    rapporto = np.asarray(rapporto_varianza, dtype=float)
    if rapporto.ndim != 1 or rapporto.size == 0 or not np.isfinite(rapporto).all():
        raise ValueError("rapporto_varianza deve essere un vettore numerico non vuoto.")
    return rapporto


def grafico_varianza_spiegata_prime(rapporto_varianza, percorso, *, numero_componenti=30, titolo=None):
    """Barre della varianza delle prime N componenti e varianza cumulata fino a N.

    La cumulata è calcolata su tutte le componenti e poi troncata, quindi il suo
    ultimo punto è la quota spiegata dalle prime N componenti, non il 100 %.
    """
    rapporto = _verifica_rapporto(rapporto_varianza)
    if numero_componenti < 1:
        raise ValueError("numero_componenti deve essere almeno 1.")
    n = min(int(numero_componenti), rapporto.size)
    singole = rapporto[:n]
    cumulata = np.cumsum(rapporto)[:n]
    componenti = np.arange(1, n + 1)

    figura, asse = plt.subplots(figsize=(max(10, 0.45 * n + 2), 6.5), layout="constrained")
    try:
        asse.bar(componenti, singole * 100, width=0.6, color=COLORE_LINEA, alpha=0.35,
                 label="Varianza spiegata dalla componente")
        asse.plot(
            componenti, cumulata * 100, color=COLORE_LINEA, linewidth=2.2, marker="o",
            markersize=5, markerfacecolor="white", markeredgewidth=1.5, label="Varianza cumulata",
        )
        for k, singola in zip(componenti, singole):
            if k == 1:
                continue  # per PC1 barra e cumulata coincidono: basta l'etichetta della cumulata
            asse.annotate(_percentuale(singola), (k, singola * 100), xytext=(0, 3),
                          textcoords="offset points", ha="center", va="bottom",
                          fontsize=7, color=COLORE_TESTO, rotation=90)
        for k, totale in zip(componenti, cumulata):
            # Con molte componenti si etichetta la cumulata solo a intervalli regolari e all'ultima.
            if k == 1 or k == n or k % PASSO_ETICHETTE_CUMULATA == 0:
                asse.annotate(_percentuale(totale), (k, totale * 100), xytext=(0, 8),
                              textcoords="offset points", ha="center", va="bottom",
                              fontsize=8, color=COLORE_TESTO, fontweight="bold")
        asse.set_xticks(componenti, [f"PC{k}" for k in componenti], rotation=90, fontsize=8)
        asse.set_xlim(0.3, n + 0.7)
        # Scala adattata alla cumulata delle prime N (non sempre vicina al 100 %).
        asse.set_ylim(0, min(110, float(cumulata[-1] * 100) * 1.2 + 5))
        asse.set_xlabel("Numero di componenti principali", fontsize=11)
        asse.set_ylabel("Varianza spiegata (%)", fontsize=11)
        asse.set_title(
            titolo or f"Varianza spiegata dalle prime {n} componenti (su {rapporto.size})",
            fontsize=14, fontweight="bold", pad=12,
        )
        asse.grid(True, axis="y", linestyle="--", linewidth=0.7, alpha=0.4)
        asse.spines[["top", "right"]].set_visible(False)
        asse.legend(loc="upper left", frameon=False)
        return _salva(figura, percorso)
    finally:
        plt.close(figura)


def grafico_varianza_cumulata(rapporto_varianza, percorso, *, soglie_raggiunte, titolo=None):
    """Varianza cumulata su tutte le componenti, con le soglie e le componenti che le raggiungono.

    ``soglie_raggiunte`` è il risultato di ``componenti_per_soglia``: quota → numero
    di componenti (o ``None`` se la soglia non è raggiunta, e allora non è disegnata).
    """
    rapporto = _verifica_rapporto(rapporto_varianza)
    cumulata = np.cumsum(rapporto)
    componenti = np.arange(1, rapporto.size + 1)

    figura, asse = plt.subplots(figsize=(10, 6), layout="constrained")
    try:
        asse.plot(componenti, cumulata * 100, color=COLORE_LINEA, linewidth=2.2,
                  label="Varianza cumulata")
        for soglia, k in sorted(soglie_raggiunte.items()):
            if k is None:
                continue
            asse.axhline(soglia * 100, color=COLORE_SOGLIE, linestyle="--", linewidth=0.9, alpha=0.6)
            asse.vlines(k, 0, cumulata[k - 1] * 100, color=COLORE_SOGLIE, linestyle=":",
                        linewidth=1.1)
            asse.plot([k], [cumulata[k - 1] * 100], marker="o", markersize=6,
                      markerfacecolor="white", markeredgecolor=COLORE_SOGLIE, markeredgewidth=1.6)
            asse.annotate(
                f"{_percentuale(soglia)}: {k} componenti", (k, soglia * 100), xytext=(8, -14),
                textcoords="offset points", ha="left", va="center", fontsize=9,
                color=COLORE_SOGLIE, fontweight="bold",
            )
        asse.set_xlim(0, rapporto.size + 1)
        asse.set_ylim(0, 105)
        asse.set_xlabel("Numero di componenti principali", fontsize=11)
        asse.set_ylabel("Varianza cumulata (%)", fontsize=11)
        asse.set_title(
            titolo or f"Varianza cumulata al variare del numero di componenti (totale {rapporto.size})",
            fontsize=14, fontweight="bold", pad=12,
        )
        asse.grid(True, linestyle="--", linewidth=0.7, alpha=0.4)
        asse.spines[["top", "right"]].set_visible(False)
        asse.legend(loc="lower right", frameon=False)
        return _salva(figura, percorso)
    finally:
        plt.close(figura)
