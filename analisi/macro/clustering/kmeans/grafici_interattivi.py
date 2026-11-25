"""Grafico 3D interattivo delle partizioni k-means (un file HTML autonomo, Plotly).

Un solo file per tutti i K: un cursore sceglie K e mostra la partizione
corrispondente. Gli assi sono i tre macronutrienti in g per 100 g, con la
stessa scala e intervalli fissi tra i K; la vista (rotazione, zoom) resta la
stessa quando si cambia K. Colori e numeri dei cluster sono quelli dell'Excel.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import plotly.graph_objects as go

from analisi.macro.clustering.gerarchico.palette import PALETTE


COLORE_BORDO_CENTROIDI = "#111111"
MARGINE_ASSI = 1.05
COLORE_ASSI = "#000000"
DIMENSIONE_TITOLI_ASSI = 15
DIMENSIONE_TACCHE = 12
NOTA_VALORI_3D = "Valori in g per 100 g di parte edibile, non standardizzati; stessa scala sui tre assi."


def titolo_asse(nutriente: str) -> str:
    """Nome del nutriente con l'unità esplicita: "Proteine (g)" → "Proteine (g/100 g)"."""
    return nutriente.replace(" (g)", " (g/100 g)")


def intervalli_assi(valori) -> tuple[np.ndarray, np.ndarray]:
    """(minimi, massimi) degli assi 3D con un margine del 5 %.

    Con valori non negativi il minimo è 0, come per i grammi; con valori negativi
    (per esempio standardizzati) l'asse scende fino al minimo con lo stesso margine.
    """
    valori = np.asarray(valori, dtype=float)
    massimi = np.maximum(valori.max(axis=0), 1e-6) * MARGINE_ASSI
    minimi = np.minimum(valori.min(axis=0) * MARGINE_ASSI, 0.0)
    return minimi, massimi


def _numero(valore) -> str:
    return f"{valore:.2f}".replace(".", ",")


def _testo_hover(codice, nome, numero_cluster, valori, nutrienti) -> str:
    righe = [f"<b>{nome}</b>", f"Codice {codice}", f"Cluster {numero_cluster}", ""]
    righe.extend(f"{n}: {_numero(v)}" for n, v in zip(nutrienti, valori))
    return "<br>".join(righe)


def grafico_3d_partizioni(
    voci, valori, codici, nomi, nutrienti, percorso, *,
    titolo="Clustering k-means dei macronutrienti", nota_valori=NOTA_VALORI_3D,
) -> tuple[go.Figure, Path]:
    """Salva l'HTML con una partizione per voce (chiavi ``numero_cluster``, ``etichette``, ``centroidi``).

    ``valori`` ha una riga per alimento e una colonna per ciascuno dei tre
    ``nutrienti``. Il file HTML contiene plotly.js e funziona senza connessione.
    Gli assi partono da 0 se i valori sono tutti non negativi (grammi), altrimenti
    dal minimo (valori standardizzati); ``nota_valori`` descrive i valori nella nota.
    """
    valori = np.asarray(valori, dtype=float)
    codici = list(codici)
    nomi = list(nomi)
    voci = list(voci)
    if valori.ndim != 2 or valori.shape[1] != 3 or len(nutrienti) != 3:
        raise ValueError("Il grafico 3D richiede esattamente tre nutrienti.")
    if not (len(valori) == len(codici) == len(nomi)):
        raise ValueError("Valori, codici e nomi hanno lunghezze diverse.")
    if not voci:
        raise ValueError("Serve almeno una partizione.")
    if max(v["numero_cluster"] for v in voci) > len(PALETTE):
        raise ValueError(f"Al massimo {len(PALETTE)} cluster (numero di colori).")

    figura = go.Figure()
    tracce_per_voce = []
    for posizione, voce in enumerate(voci):
        k = voce["numero_cluster"]
        etichette = np.asarray(voce["etichette"], dtype=int)
        if len(etichette) != len(valori):
            raise ValueError(f"K = {k}: etichette e valori hanno lunghezze diverse.")
        visibile = posizione == 0
        inizio = len(figura.data)
        for j in range(k):
            indici = np.flatnonzero(etichette == j)
            figura.add_trace(go.Scatter3d(
                x=valori[indici, 0], y=valori[indici, 1], z=valori[indici, 2],
                mode="markers", visible=visibile,
                name=f"Cluster {j + 1} (n={len(indici)})",
                legendgroup=f"cluster{j + 1}",
                marker={"size": 4, "color": PALETTE[j], "opacity": 0.85},
                text=[_testo_hover(codici[i], nomi[i], j + 1, valori[i], nutrienti) for i in indici],
                hovertemplate="%{text}<extra></extra>",
            ))
        centroidi = np.asarray(voce["centroidi"], dtype=float)
        figura.add_trace(go.Scatter3d(
            x=centroidi[:, 0], y=centroidi[:, 1], z=centroidi[:, 2],
            mode="markers", visible=visibile, name="Centroidi",
            marker={
                "size": 9, "color": PALETTE[:k], "symbol": "diamond",
                "line": {"color": COLORE_BORDO_CENTROIDI, "width": 2},
            },
            text=[
                "<br>".join(
                    [f"<b>Centroide del cluster {j + 1}</b>", ""]
                    + [f"{n}: {_numero(v)}" for n, v in zip(nutrienti, centroidi[j])]
                )
                for j in range(k)
            ],
            hovertemplate="%{text}<extra></extra>",
        ))
        tracce_per_voce.append(range(inizio, len(figura.data)))

    numero_tracce = len(figura.data)
    passi = []
    for voce, tracce in zip(voci, tracce_per_voce):
        visibili = [False] * numero_tracce
        for indice in tracce:
            visibili[indice] = True
        passi.append({
            "method": "update",
            "label": str(voce["numero_cluster"]),
            "args": [{"visible": visibili}, {"title.text": f"{titolo} — K = {voce['numero_cluster']}"}],
        })

    minimi, massimi = intervalli_assi(valori)
    ampiezze = massimi - minimi
    lato = float(ampiezze.max())
    assi = {
        f"{chiave}axis": {
            "title": {
                "text": f"<b>{titolo_asse(nutrienti[i])}</b>",
                "font": {"color": COLORE_ASSI, "size": DIMENSIONE_TITOLI_ASSI},
            },
            "tickfont": {"color": COLORE_ASSI, "size": DIMENSIONE_TACCHE},
            "showline": True, "linecolor": COLORE_ASSI, "linewidth": 4,
            "range": [float(minimi[i]), float(massimi[i])],
            "backgroundcolor": "#f7f9fa", "gridcolor": "#b9c2c8", "zerolinecolor": COLORE_ASSI,
        }
        for i, chiave in enumerate("xyz")
    }
    figura.update_layout(
        template="plotly_white",
        title={"text": f"{titolo} — K = {voci[0]['numero_cluster']}", "x": 0.02},
        scene={
            **assi,
            "aspectmode": "manual",
            "aspectratio": {chiave: float(ampiezze[i]) / lato for i, chiave in enumerate("xyz")},
        },
        uirevision="kmeans",
        legend={"title": {"text": "Cluster (clic: nascondi, doppio clic: isola)"},
                "itemsizing": "constant"},
        sliders=[{
            "active": 0, "steps": passi, "pad": {"t": 10, "b": 10},
            "currentvalue": {"prefix": "Numero di cluster K = "},
        }],
        margin={"l": 0, "r": 0, "t": 60, "b": 190},
        annotations=[{
            "text": (
                f"{nota_valori} "
                "Rombi bordati: centroidi.<br>Numeri e colori dei cluster seguono K − 1 "
                "(massima sovrapposizione degli alimenti); il cluster nuovo prende il numero K.<br>"
                "Trascina per ruotare, rotella per lo zoom, passa sui punti per i dettagli."
            ),
            "xref": "paper", "yref": "paper", "x": 0, "y": 0,
            "xanchor": "left", "yanchor": "top", "yshift": -125, "showarrow": False, "align": "left",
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
