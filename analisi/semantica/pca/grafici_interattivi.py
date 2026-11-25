"""Proiezione 3D interattiva delle chiavi su PC1, PC2 e PC3 (file HTML autonomo, Plotly).

A differenza delle PCA nutrizionali non è un biplot: le variabili sono le
dimensioni dell'embedding, prive di significato e in numero di migliaia, quindi
le frecce dei loadings non sono disegnate. Restano i punti delle chiavi.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import plotly.graph_objects as go

from analisi.macro.pca.grafici import COLORE_LINEA


TITOLO_PROIEZIONE_3D = "PCA degli embedding delle chiavi: proiezione 3D PC1–PC2–PC3"


def _percentuale(valore) -> str:
    return f"{valore * 100:.1f}".replace(".", ",") + " %"


def _numero(valore) -> str:
    return f"{valore:.3f}".replace(".", ",")


def proiezione_3d(punteggi, rapporto_varianza, nomi, numero_alimenti, percorso, *,
                  titolo=TITOLO_PROIEZIONE_3D) -> tuple[go.Figure, Path]:
    """Punti delle chiavi su PC1–PC3, con nome, alimenti e punteggi al passaggio del mouse.

    I tre assi hanno la stessa scala. Il file HTML contiene plotly.js e
    funziona senza connessione.
    """
    punteggi = np.asarray(punteggi, dtype=float)
    rapporto = np.asarray(rapporto_varianza, dtype=float)
    nomi = list(nomi)
    numero_alimenti = list(numero_alimenti)
    if punteggi.ndim != 2 or punteggi.shape[1] < 3 or rapporto.size < 3:
        raise ValueError("La proiezione 3D richiede almeno tre componenti.")
    if not (len(punteggi) == len(nomi) == len(numero_alimenti)):
        raise ValueError("Punteggi, nomi e numero di alimenti hanno lunghezze diverse.")
    punteggi = punteggi[:, :3]

    testi = [
        "<br>".join([
            f"<b>{nome}</b>", f"Alimenti: {n}", "",
            *(f"PC{k + 1}: {_numero(p)}" for k, p in enumerate(riga)),
        ])
        for nome, n, riga in zip(nomi, numero_alimenti, punteggi)
    ]
    figura = go.Figure(go.Scatter3d(
        x=punteggi[:, 0], y=punteggi[:, 1], z=punteggi[:, 2],
        mode="markers", name=f"Chiavi (n={len(nomi)})",
        marker={"size": 4, "color": COLORE_LINEA, "opacity": 0.8},
        text=testi, hovertemplate="%{text}<extra></extra>",
    ))
    assi = {
        f"{chiave}axis": {
            "title": {"text": f"PC{k + 1} ({_percentuale(rapporto[k])})"},
            "backgroundcolor": "#f7f9fa", "gridcolor": "#dde3e7", "zerolinecolor": "#9aa7b0",
        }
        for k, chiave in enumerate("xyz")
    }
    figura.update_layout(
        template="plotly_white",
        title={"text": titolo, "x": 0.02},
        scene={**assi, "aspectmode": "data"},
        showlegend=False,
        margin={"l": 0, "r": 0, "t": 60, "b": 80},
        annotations=[{
            "text": "<br>".join([
                "Embedding a norma 1, centrati e non standardizzati; stessa scala sui tre assi. "
                f"Le tre componenti spiegano il {_percentuale(rapporto[:3].sum())} della varianza: "
                "chiavi vicine qui possono essere lontane nelle altre componenti.",
                "Nessuna freccia dei loadings: le dimensioni dell'embedding non hanno un significato proprio.",
                "Trascina per ruotare, rotella per lo zoom, passa sui punti per i dettagli.",
            ]),
            "xref": "paper", "yref": "paper", "x": 0, "y": 0,
            "xanchor": "left", "yanchor": "top", "yshift": -8, "showarrow": False, "align": "left",
            "font": {"size": 11, "color": "#555555"},
        }],
    )

    percorso = Path(percorso)
    percorso.parent.mkdir(parents=True, exist_ok=True)
    figura.write_html(
        percorso, include_plotlyjs=True, full_html=True, default_height="100vh",
        config={"displaylogo": False, "responsive": True},
    )
    return figura, percorso
