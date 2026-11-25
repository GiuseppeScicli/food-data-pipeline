"""Biplot 3D interattivo di PC1, PC2 e PC3 (file HTML autonomo, Plotly)."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import plotly.graph_objects as go

from analisi.macro.pca.grafici import COLORE_FRECCE, COLORE_TESTO, colori_categorie


SIMBOLO_OSSERVATO = "circle"
SIMBOLO_IMPUTATO = "diamond"
GRUPPO_LOADINGS = "loadings"
QUOTA_PUNTA = 0.05  # lunghezza del cono rispetto alla distanza massima dall'origine
QUOTA_PUNTA_MASSIMA = 0.4  # il cono non supera questa quota della freccia
QUOTA_ETICHETTA = 1.08  # posizione del nome del nutriente rispetto alla punta
QUOTA_FRECCIA_CON_NOME = 0.2  # frecce più corte (rispetto alla più lunga) senza nome sul grafico
NOTA_VALORI_BIPLOT_3D = "Valori in g per 100 g, centrati e non standardizzati; stessa scala sui tre assi."


def _percentuale(valore) -> str:
    return f"{valore * 100:.1f}".replace(".", ",") + " %"


def _numero(valore) -> str:
    return f"{valore:.2f}".replace(".", ",")


def _testo_hover(nome, categoria, valori, nutrienti, punteggi, imputato) -> str:
    righe = [f"<b>{nome}</b>", categoria, ""]
    for nutriente, valore in zip(nutrienti, valori):
        nota = " (imputata)" if imputato and nutriente.startswith("Fibra") else ""
        righe.append(f"{nutriente}: {_numero(valore)}{nota}")
    righe.append("")
    righe.extend(f"PC{k + 1}: {_numero(p)}" for k, p in enumerate(punteggi))
    return "<br>".join(righe)


def biplot_3d(
    punteggi, componenti, rapporto_varianza, nutrienti, categorie, nomi, valori, imputati,
    percorso, *, fattore_frecce, titolo="Biplot 3D PC1–PC2–PC3",
    nota_valori=NOTA_VALORI_BIPLOT_3D,
) -> tuple[go.Figure, Path]:
    """Punteggi su PC1, PC2 e PC3 per categoria e frecce dei loadings × ``fattore_frecce``.

    ``valori`` sono i valori dei nutrienti usati nella PCA (una riga per
    alimento), mostrati al passaggio del mouse. Gli alimenti con valori
    imputati hanno il simbolo a rombo. I tre assi hanno la stessa scala.
    Il file HTML contiene plotly.js e funziona senza connessione.
    """
    punteggi = np.asarray(punteggi, dtype=float)[:, :3]
    componenti = np.asarray(componenti, dtype=float)[:3]
    valori = np.asarray(valori, dtype=float)
    categorie = list(categorie)
    nomi = list(nomi)
    imputati = np.asarray(imputati, dtype=bool)
    if punteggi.shape[1] < 3 or componenti.shape[0] < 3:
        raise ValueError("Il biplot 3D richiede almeno tre componenti.")
    if not (len(punteggi) == len(categorie) == len(nomi) == len(valori) == len(imputati)):
        raise ValueError("Punteggi, categorie, nomi, valori e flag di imputazione hanno lunghezze diverse.")

    figura = go.Figure()
    colori = colori_categorie(categorie)
    categorie_array = np.asarray(categorie, dtype=object)
    for categoria, colore in colori.items():
        indici = np.flatnonzero(categorie_array == categoria)
        figura.add_trace(go.Scatter3d(
            x=punteggi[indici, 0], y=punteggi[indici, 1], z=punteggi[indici, 2],
            mode="markers",
            name=f"{categoria} (n={len(indici)})",
            legendgroup=categoria,
            marker={
                "size": 4,
                "color": colore,
                "opacity": 0.85,
                "symbol": [SIMBOLO_IMPUTATO if imputati[i] else SIMBOLO_OSSERVATO for i in indici],
            },
            text=[
                _testo_hover(nomi[i], categoria, valori[i], nutrienti, punteggi[i], imputati[i])
                for i in indici
            ],
            hovertemplate="%{text}<extra></extra>",
        ))

    if imputati.any():
        # Voce di legenda per il simbolo: nessun punto visibile.
        figura.add_trace(go.Scatter3d(
            x=[None], y=[None], z=[None], mode="markers",
            name=f"Fibra imputata (rombo, n={int(imputati.sum())})",
            marker={"size": 5, "color": "#7f7f7f", "symbol": SIMBOLO_IMPUTATO},
            hoverinfo="skip",
        ))

    punte = componenti[:3].T * fattore_frecce  # una riga per nutriente: (PC1, PC2, PC3)
    raggio = float(np.sqrt((punteggi ** 2).sum(axis=1)).max())
    linee = {"x": [], "y": [], "z": []}
    for punta in punte:
        for asse, coordinata in zip("xyz", punta):
            linee[asse].extend([0.0, float(coordinata), None])
    figura.add_trace(go.Scatter3d(
        **linee, mode="lines",
        name=f"Loadings × {_numero(fattore_frecce)}",
        legendgroup=GRUPPO_LOADINGS,
        line={"color": COLORE_FRECCE, "width": 5},
        hoverinfo="skip",
    ))
    lunghezze = np.sqrt((punte ** 2).sum(axis=1))
    direzioni = punte / np.where(lunghezze > 0, lunghezze, 1)[:, None]
    lunghezze_coni = np.minimum(QUOTA_PUNTA * raggio, QUOTA_PUNTA_MASSIMA * lunghezze)
    vettori = direzioni * lunghezze_coni[:, None]
    figura.add_trace(go.Cone(
        x=punte[:, 0], y=punte[:, 1], z=punte[:, 2],
        u=vettori[:, 0], v=vettori[:, 1], w=vettori[:, 2],
        anchor="tip", sizemode="raw", sizeref=1,
        colorscale=[[0, COLORE_FRECCE], [1, COLORE_FRECCE]], showscale=False,
        legendgroup=GRUPPO_LOADINGS, showlegend=False, hoverinfo="skip",
    ))
    # Le frecce quasi nulle finiscono vicino all'origine: i loro nomi si
    # sovrapporrebbero, quindi sono indicati solo nella nota sotto il grafico.
    con_nome = lunghezze >= QUOTA_FRECCIA_CON_NOME * lunghezze.max()
    nutrienti_brevi = [n for n, c in zip(nutrienti, con_nome) if not c]
    figura.add_trace(go.Scatter3d(
        x=punte[con_nome, 0] * QUOTA_ETICHETTA, y=punte[con_nome, 1] * QUOTA_ETICHETTA,
        z=punte[con_nome, 2] * QUOTA_ETICHETTA,
        mode="text", text=[f"<b>{n}</b>" for n, c in zip(nutrienti, con_nome) if c],
        textfont={"color": COLORE_TESTO, "size": 13},
        legendgroup=GRUPPO_LOADINGS, showlegend=False,
        customdata=componenti[:3].T[con_nome],
        hovertemplate=(
            "<b>%{text}</b><br>loading PC1: %{customdata[0]:.3f}<br>"
            "loading PC2: %{customdata[1]:.3f}<br>loading PC3: %{customdata[2]:.3f}<extra></extra>"
        ),
    ))

    assi = {
        f"{chiave}axis": {
            "title": {"text": f"PC{k + 1} ({_percentuale(rapporto_varianza[k])})"},
            "backgroundcolor": "#f7f9fa", "gridcolor": "#dde3e7",
            "zerolinecolor": "#9aa7b0",
        }
        for k, chiave in enumerate("xyz")
    }
    figura.update_layout(
        template="plotly_white",
        title={"text": titolo, "x": 0.02},
        scene={**assi, "aspectmode": "data"},
        legend={"title": {"text": "Categoria (clic: nascondi, doppio clic: isola)"},
                "itemsizing": "constant"},
        margin={"l": 0, "r": 0, "t": 60, "b": 80},
        annotations=[{
            "text": "<br>".join(filter(None, [
                f"{nota_valori} Frecce: loadings × {_numero(fattore_frecce)} (fattore unico).",
                (
                    f"Frecce quasi nulle, senza nome: {', '.join(nutrienti_brevi)}."
                    if nutrienti_brevi else ""
                ),
                "Trascina per ruotare, rotella per lo zoom, passa sui punti per i dettagli.",
            ])),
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
