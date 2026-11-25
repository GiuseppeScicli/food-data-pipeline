"""Biplot di PC1 e PC2 e grafico della varianza spiegata."""

from __future__ import annotations

import textwrap
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # nessuna finestra: i grafici sono solo salvati su file

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

from analisi.macro.clustering.gerarchico.palette import PALETTE  # noqa: E402


COLORE_LINEA = "#246a86"
COLORE_TESTO = "#164559"
COLORE_FRECCE = "#1f1f1f"
LUNGHEZZA_MASSIMA_ETICHETTA = 34
QUOTA_MARGINE_FRECCE = 1.15  # i limiti degli assi arrivano oltre la punta delle frecce
NOTA_VALORI_BIPLOT = "Valori in g per 100 g, non standardizzati."


def _percentuale(valore) -> str:
    return f"{valore * 100:.1f}".replace(".", ",") + " %"


def _salva(figura, percorso) -> Path:
    percorso = Path(percorso)
    percorso.parent.mkdir(parents=True, exist_ok=True)
    figura.savefig(percorso, dpi=240, bbox_inches="tight")
    return percorso


def colori_categorie(categorie) -> dict[str, str]:
    """Un colore fisso per categoria, in ordine alfabetico (stesso colore a ogni esecuzione)."""
    distinte = sorted(set(categorie))
    if len(distinte) > len(PALETTE):
        raise ValueError(f"Al massimo {len(PALETTE)} categorie, non {len(distinte)}.")
    return {categoria: PALETTE[i] for i, categoria in enumerate(distinte)}


def biplot(
    punteggi, componenti, rapporto_varianza, nutrienti, categorie, nomi, imputati,
    percorso, *, fattore_frecce, gruppi_etichette=(), titolo="Biplot PC1–PC2",
    nota_valori=NOTA_VALORI_BIPLOT,
) -> tuple[Path, list[bool]]:
    """Punteggi su PC1 e PC2 colorati per categoria e frecce dei loadings × ``fattore_frecce``.

    Gli alimenti con valori imputati hanno un bordo nero. Ogni gruppo di
    ``gruppi_etichette`` (indici di alimenti vicini, il primo è il capofila)
    riceve al più un'etichetta: il nome del capofila e quanti altri sono vicini.
    Un'etichetta che non trova spazio senza sovrapporsi alle altre è omessa.
    Gli assi hanno la stessa scala, così distanze e angoli non sono deformati.
    Restituisce il percorso e, per ogni gruppo, se è stato etichettato.
    """
    punteggi = np.asarray(punteggi, dtype=float)
    componenti = np.asarray(componenti, dtype=float)
    categorie = list(categorie)
    nomi = list(nomi)
    imputati = np.asarray(imputati, dtype=bool)
    n = len(punteggi)
    if punteggi.ndim != 2 or punteggi.shape[1] < 2 or componenti.shape[0] < 2:
        raise ValueError("Servono almeno due componenti per il biplot.")
    if not (len(categorie) == len(nomi) == len(imputati) == n):
        raise ValueError("categorie, nomi e imputati devono avere una voce per osservazione.")
    if componenti.shape[1] != len(nutrienti):
        raise ValueError("componenti deve avere una colonna per nutriente.")

    colori = colori_categorie(categorie)
    figura, asse = plt.subplots(figsize=(16, 12))
    try:
        for categoria, colore in colori.items():
            maschera = np.array([c == categoria for c in categorie])
            for bordo, sottoinsieme in ((False, maschera & ~imputati), (True, maschera & imputati)):
                if not sottoinsieme.any():
                    continue
                asse.scatter(
                    punteggi[sottoinsieme, 0], punteggi[sottoinsieme, 1], s=30,
                    color=colore, alpha=0.8, linewidths=1.1 if bordo else 0.5,
                    edgecolors="black" if bordo else "white", zorder=3,
                )

        for j, nutriente in enumerate(nutrienti):
            x, y = componenti[0, j] * fattore_frecce, componenti[1, j] * fattore_frecce
            asse.annotate(
                "", xy=(x, y), xytext=(0, 0), zorder=5,
                arrowprops={"arrowstyle": "-|>", "color": COLORE_FRECCE, "lw": 1.8,
                            "mutation_scale": 16, "shrinkA": 0, "shrinkB": 0},
            )
            lunghezza = np.hypot(x, y)
            if lunghezza > 0:
                dx, dy = x / lunghezza, y / lunghezza
                asse.annotate(
                    nutriente, (x, y), xytext=(dx * 14, dy * 14), textcoords="offset points",
                    ha="left" if dx >= 0 else "right", va="bottom" if dy >= 0 else "top",
                    fontsize=11, fontweight="bold", color=COLORE_FRECCE, zorder=6,
                    bbox={"boxstyle": "round,pad=0.2", "fc": "white", "ec": "none", "alpha": 0.85},
                )

        # Le frecce (annotate) non estendono i limiti degli assi e una freccia con la
        # punta fuori dagli assi non viene disegnata: si includono le punte, con
        # margine per il nome, nei limiti dei dati.
        punte = componenti[:2].T * fattore_frecce
        asse.update_datalim(np.vstack([punte * QUOTA_MARGINE_FRECCE, [[0.0, 0.0]]]))
        asse.autoscale_view()

        asse.axhline(0, color="#8a8a8a", linewidth=0.8, zorder=1)
        asse.axvline(0, color="#8a8a8a", linewidth=0.8, zorder=1)
        asse.set_aspect("equal", adjustable="datalim")
        asse.set_xlabel(f"PC1 ({_percentuale(rapporto_varianza[0])} della varianza)", fontsize=12)
        asse.set_ylabel(f"PC2 ({_percentuale(rapporto_varianza[1])} della varianza)", fontsize=12)
        asse.set_title(titolo, fontsize=16, fontweight="bold", pad=12)
        asse.grid(True, linestyle="--", linewidth=0.7, alpha=0.4)
        asse.spines[["top", "right"]].set_visible(False)

        legenda = [
            Line2D([], [], marker="o", linestyle="", markersize=7, color=colore,
                   markeredgecolor="white", label=f"{categoria} (n={categorie.count(categoria)})")
            for categoria, colore in colori.items()
        ]
        if imputati.any():
            legenda.append(Line2D(
                [], [], marker="o", linestyle="", markersize=7, color="white",
                markeredgecolor="black", label=f"Fibra imputata (bordo nero, n={int(imputati.sum())})",
            ))
        asse.legend(
            handles=legenda, title="Categoria", loc="upper left", bbox_to_anchor=(1.01, 1),
            fontsize=9, title_fontsize=10, frameon=False,
        )
        etichettati = _etichetta_gruppi(figura, asse, punteggi, nomi, gruppi_etichette)
        figura.text(
            0.01, 0.005,
            f"Frecce: loadings × {fattore_frecce:.1f}".replace(".", ",")
            + f" (stesso fattore per tutti i nutrienti). {nota_valori}",
            fontsize=9, color="#555555",
        )
        return _salva(figura, percorso), etichettati
    finally:
        plt.close(figura)


# Posizioni provate per un'etichetta, in punti tipografici rispetto al punto.
POSIZIONI_ETICHETTA = (
    (6, 6, "left", "bottom"), (6, -6, "left", "top"),
    (-6, 6, "right", "bottom"), (-6, -6, "right", "top"),
    (6, 18, "left", "bottom"), (6, -18, "left", "top"),
    (-6, 18, "right", "bottom"), (-6, -18, "right", "top"),
)


def _testo_etichetta(nomi, gruppo) -> str:
    testo = textwrap.shorten(nomi[gruppo[0]], LUNGHEZZA_MASSIMA_ETICHETTA, placeholder="…")
    altri = len(gruppo) - 1
    if altri:
        testo += f" (+{altri} {'vicino' if altri == 1 else 'vicini'})"
    return testo


def _etichetta_gruppi(figura, asse, punteggi, nomi, gruppi) -> list[bool]:
    """Etichetta ogni gruppo nella prima posizione libera; salta quelli senza spazio.

    Un'etichetta non può sovrapporsi a un'altra etichetta (nutrienti compresi) né
    uscire dall'area del grafico. Restituisce, per ogni gruppo, se è etichettato.
    """
    figura.canvas.draw()
    renderer = figura.canvas.get_renderer()
    area = asse.get_window_extent(renderer)
    # Le frecce sono annotazioni senza testo: il loro riquadro coprirebbe un
    # intero rettangolo vuoto, quindi contano solo le etichette con testo.
    occupate = [t.get_window_extent(renderer) for t in asse.texts if t.get_text()]
    esiti = []
    for gruppo in gruppi:
        punto = (punteggi[gruppo[0], 0], punteggi[gruppo[0], 1])
        testo_etichetta = _testo_etichetta(nomi, gruppo)
        posta = False
        for dx, dy, ha, va in POSIZIONI_ETICHETTA:
            testo = asse.annotate(
                testo_etichetta, punto, xytext=(dx, dy), textcoords="offset points",
                ha=ha, va=va, fontsize=8, color=COLORE_TESTO, zorder=4,
            )
            riquadro = testo.get_window_extent(renderer)
            dentro = (area.x0 <= riquadro.x0 and riquadro.x1 <= area.x1
                      and area.y0 <= riquadro.y0 and riquadro.y1 <= area.y1)
            if dentro and not any(riquadro.overlaps(altro) for altro in occupate):
                occupate.append(riquadro)
                posta = True
                break
            testo.remove()
        esiti.append(posta)
    return esiti


def grafico_varianza_spiegata(rapporto_varianza, percorso, *, titolo=None) -> Path:
    """Barre della varianza spiegata da ogni componente e linea della varianza cumulata."""
    rapporto = np.asarray(rapporto_varianza, dtype=float)
    if rapporto.ndim != 1 or rapporto.size == 0 or not np.isfinite(rapporto).all():
        raise ValueError("rapporto_varianza deve essere un vettore numerico non vuoto.")
    cumulata = np.cumsum(rapporto)
    componenti = np.arange(1, rapporto.size + 1)
    figura, asse = plt.subplots(figsize=(10, 6), layout="constrained")
    try:
        asse.bar(componenti, rapporto * 100, width=0.6, color=COLORE_LINEA, alpha=0.35,
                 label="Varianza spiegata dalla componente")
        asse.plot(
            componenti, cumulata * 100, color=COLORE_LINEA, linewidth=2.2, marker="o",
            markersize=7, markerfacecolor="white", markeredgewidth=1.8, label="Varianza cumulata",
        )
        for k, singola, totale in zip(componenti, rapporto, cumulata):
            # Dentro la barra se c'è spazio, così non si sovrappone alla cumulata
            # (che per la prima componente coincide con la barra).
            if singola * 100 >= 8:
                asse.annotate(_percentuale(singola), (k, singola * 50), ha="center", va="center",
                              fontsize=9, color=COLORE_TESTO)
            else:
                asse.annotate(_percentuale(singola), (k, singola * 100), xytext=(0, 4),
                              textcoords="offset points", ha="center", va="bottom",
                              fontsize=9, color=COLORE_TESTO)
            asse.annotate(_percentuale(totale), (k, totale * 100), xytext=(0, 9),
                          textcoords="offset points", ha="center", va="bottom",
                          fontsize=9, color=COLORE_TESTO, fontweight="bold")
        asse.set_xticks(componenti, [f"PC{k}" for k in componenti])
        asse.set_ylim(0, 110)
        asse.set_xlabel("Numero di componenti principali", fontsize=11)
        asse.set_ylabel("Varianza spiegata (%)", fontsize=11)
        asse.set_title(titolo or "Varianza spiegata al variare del numero di componenti",
                       fontsize=14, fontweight="bold", pad=12)
        asse.grid(True, axis="y", linestyle="--", linewidth=0.7, alpha=0.4)
        asse.spines[["top", "right"]].set_visible(False)
        asse.legend(loc="center right", frameon=False)
        return _salva(figura, percorso)
    finally:
        plt.close(figura)
