"""Pagina HTML 3D per confrontare, una coppia alla volta, i cluster abbinati di complete e ward.

Stessa pagina del confronto dei macronutrienti (barra laterale per scegliere K
e una coppia abbinata, alimenti colorati per stato, centroidi, altri alimenti
in grigio; stessi stili), per un'analisi standardizzata con più di tre
variabili (minerali, aminoacidi):

- gli assi sono PC1, PC2 e PC3 della PCA delle variabili standardizzate (le
  variabili non si possono mostrare su tre assi); i centroidi sono le medie dei
  punteggi degli alimenti del cluster;
- al passaggio del mouse si vedono i valori originali e, per i centroidi, le
  loro medie.

I testi che nominano i dati (titolo, descrizione degli assi, unità) sono in
``EtichetteGrafico3D`` e li sceglie il chiamante.

Un solo file autonomo (plotly.js incluso, funziona offline).
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from plotly.offline import get_plotlyjs

from analisi.macro.clustering.confronto_kmeans_vs_gerarchico.calcolo import SOGLIA_JACCARD_DEBOLE
from analisi.macro.clustering.confronto_kmeans_vs_gerarchico.grafici_interattivi import STILE
from analisi.macro.clustering.gerarchico.palette import GRIGIO, PALETTE
from analisi.macro.clustering.kmeans.grafici_interattivi import (
    COLORE_ASSI,
    COLORE_BORDO_CENTROIDI,
    DIMENSIONE_TACCHE,
    DIMENSIONE_TITOLI_ASSI,
    MARGINE_ASSI,
)
from analisi.comune.confronto_linkage.stati import (
    CHIAVI_INDICI,
    COLORI_STATO,
    IN_COMUNE,
    NOME_COLONNE,
    NOME_RIGHE,
    SOLO_COLONNE,
    SOLO_RIGHE,
)


ID_DATI = "dati-confronto"


@dataclass(frozen=True)
class EtichetteGrafico3D:
    """Testi della pagina che nominano i dati confrontati."""

    nome_dati: str
    """Per il titolo, tra parentesi: per esempio ``"minerali"``."""
    titolo_scheda: str
    """Titolo della scheda del browser."""
    descrizione_assi: str
    """Frase sugli assi, per esempio ``"prime tre componenti principali dei cinque minerali standardizzati"``."""
    unita: str
    """Unità dei valori mostrati al passaggio del mouse, per esempio ``"mg per 100 g"``."""

    @property
    def titolo(self) -> str:
        return (
            f"Confronto 3D dei cluster abbinati: {NOME_RIGHE.lower()} vs {NOME_COLONNE.lower()} "
            f"({self.nome_dati})"
        )


TESTI_GENERICI = EtichetteGrafico3D(
    nome_dati="variabili standardizzate",
    titolo_scheda="Confronto 3D dei cluster",
    descrizione_assi="prime tre componenti principali delle variabili standardizzate",
    unita="unità originali",
)


def _layout(coordinate, titoli_assi) -> dict:
    """Assi simmetrici attorno a zero con la stessa scala, perché i punteggi PC sono centrati."""
    estremi = np.maximum(np.abs(coordinate).max(axis=0), 1e-6) * MARGINE_ASSI
    lato = float(estremi.max())
    assi = {
        f"{chiave}axis": {
            "title": {
                "text": f"<b>{titoli_assi[i]}</b>",
                "font": {"color": COLORE_ASSI, "size": DIMENSIONE_TITOLI_ASSI},
            },
            "tickfont": {"color": COLORE_ASSI, "size": DIMENSIONE_TACCHE},
            "showline": True, "linecolor": COLORE_ASSI, "linewidth": 4,
            "range": [-float(estremi[i]), float(estremi[i])],
            "backgroundcolor": "#f7f9fa", "gridcolor": "#b9c2c8", "zerolinecolor": COLORE_ASSI,
        }
        for i, chiave in enumerate("xyz")
    }
    return {
        "template": "plotly_white",
        "scene": {
            **assi,
            "aspectmode": "manual",
            "aspectratio": {chiave: float(estremi[i]) / lato for i, chiave in enumerate("xyz")},
        },
        "uirevision": "confronto",
        "legend": {"itemsizing": "constant", "x": 0.01, "y": 0.99, "bgcolor": "rgba(255,255,255,0.8)"},
        "margin": {"l": 0, "r": 0, "t": 50, "b": 0},
    }


def dati_pagina(abbinamenti: dict, coordinate, titoli_assi, valori, variabili, codici, nomi, *,
                titolo=TESTI_GENERICI.titolo) -> dict:
    """Dati incorporati nella pagina (serializzabili in JSON).

    ``coordinate``: punteggi su tre componenti (una riga per alimento);
    ``valori``: valori originali delle variabili, mostrati al passaggio del mouse.
    """
    coordinate = np.asarray(coordinate, dtype=float)
    valori = np.asarray(valori, dtype=float)
    variabili = list(variabili)
    codici = [str(c) for c in codici]
    nomi = list(nomi)
    if coordinate.ndim != 2 or coordinate.shape[1] != 3 or len(titoli_assi) != 3:
        raise ValueError("Il grafico 3D richiede esattamente tre coordinate per alimento.")
    if valori.ndim != 2 or valori.shape[1] != len(variabili):
        raise ValueError("valori deve avere una colonna per variabile.")
    if not (len(coordinate) == len(valori) == len(codici) == len(nomi)):
        raise ValueError("Coordinate, valori, codici e nomi hanno lunghezze diverse.")
    if not abbinamenti:
        raise ValueError("Serve almeno un K con le coppie abbinate.")
    if max(abbinamenti) > len(PALETTE):
        raise ValueError(f"Al massimo {len(PALETTE)} cluster (numero di colori).")
    n = len(coordinate)
    coppie_per_k = {}
    for k in sorted(abbinamenti):
        coppie = abbinamenti[k]
        if len(coppie) != k:
            raise ValueError(f"K = {k}: attese {k} coppie abbinate, trovate {len(coppie)}.")
        voci = []
        for coppia in coppie:
            indici = {stato: list(map(int, coppia[chiave])) for stato, chiave in CHIAVI_INDICI.items()}
            if any(not 0 <= i < n for lista in indici.values() for i in lista):
                raise ValueError(f"K = {k}: indici di alimenti fuori intervallo.")
            membri_a = indici[IN_COMUNE] + indici[SOLO_RIGHE]
            membri_b = indici[IN_COMUNE] + indici[SOLO_COLONNE]
            voci.append({
                "a": coppia["cluster_kmeans"], "b": coppia["cluster_gerarchico"],
                "n_a": coppia["numerosita_kmeans"], "n_b": coppia["numerosita_gerarchico"],
                "comuni": coppia["in_comune"], "jaccard": coppia["jaccard"], "debole": bool(coppia["debole"]),
                "posizione_a": coordinate[membri_a].mean(axis=0).round(4).tolist(),
                "posizione_b": coordinate[membri_b].mean(axis=0).round(4).tolist(),
                "medie_a": valori[membri_a].mean(axis=0).round(4).tolist(),
                "medie_b": valori[membri_b].mean(axis=0).round(4).tolist(),
                "indici": indici,
            })
        coppie_per_k[str(k)] = voci
    return {
        "titolo": titolo,
        "nome_a": NOME_RIGHE,
        "nome_b": NOME_COLONNE,
        "stati": {"comune": IN_COMUNE, "solo_a": SOLO_RIGHE, "solo_b": SOLO_COLONNE},
        "variabili": variabili,
        "assi": list(titoli_assi),
        "codici": codici,
        "nomi": nomi,
        "coordinate": np.round(coordinate, 4).tolist(),
        "valori": np.round(valori, 4).tolist(),
        "k": sorted(int(k) for k in abbinamenti),
        "coppie": coppie_per_k,
        "palette": PALETTE,
        "grigio": GRIGIO,
        "colori_stato": COLORI_STATO,
        "colore_bordo_centroidi": COLORE_BORDO_CENTROIDI,
        "soglia_debole": SOGLIA_JACCARD_DEBOLE,
        "layout": _layout(coordinate, titoli_assi),
    }


def _json_sicuro(contenuto) -> str:
    """JSON da incorporare in un tag <script>: nessuna sequenza "</" che chiuda il tag."""
    return json.dumps(contenuto, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


SCRIPT = """
(function () {
  const D = JSON.parse(document.getElementById("%(id_dati)s").textContent);
  const scelta = document.getElementById("scelta-k");
  const elenco = document.getElementById("elenco");
  const sfondo = document.getElementById("mostra-sfondo");
  const stato = { k: D.k[0], coppia: 0 };
  const STATI = [D.stati.comune, D.stati.solo_a, D.stati.solo_b];
  const numero = v => v.toFixed(2).replace(".", ",");
  const a = D.nome_a.toLowerCase(), b = D.nome_b.toLowerCase();

  D.k.forEach(k => {
    const opzione = document.createElement("option");
    opzione.value = k; opzione.textContent = "K = " + k;
    scelta.appendChild(opzione);
  });

  function badge(n) {
    const s = document.createElement("span");
    s.className = "numero"; s.style.background = D.palette[n - 1]; s.textContent = n;
    return s;
  }

  function disegnaElenco() {
    elenco.innerHTML = "";
    D.coppie[stato.k].forEach((c, i) => {
      const bottone = document.createElement("button");
      bottone.className = "coppia" + (i === stato.coppia ? " attiva" : "");
      bottone.setAttribute("aria-pressed", i === stato.coppia);
      const t = document.createElement("div"); t.className = "titolo";
      t.append(D.nome_a + " ", badge(c.a), " ↔ " + b + " ", badge(c.b));
      if (c.debole) { const d = document.createElement("span"); d.className = "debole"; d.textContent = "debole"; t.append(d); }
      const det = document.createElement("div"); det.className = "dettagli";
      det.textContent = c.n_a + " / " + c.n_b + " alimenti · " + c.comuni + " in comune · Jaccard " +
        c.jaccard.toFixed(2).replace(".", ",");
      bottone.append(t, det);
      bottone.addEventListener("click", () => { stato.coppia = i; aggiorna(); });
      elenco.appendChild(bottone);
    });
  }

  const esc = s => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  const valoriMg = v => D.variabili.map((m, j) => m + ": " + numero(v[j])).join("<br>");
  const punteggi = p => D.assi.map((n, j) => n + ": " + numero(p[j])).join("<br>");

  function testo(i, etichetta) {
    return "<b>" + esc(D.nomi[i]) + "</b><br>Codice " + esc(D.codici[i]) + "<br>" + etichetta + "<br><br>" +
      valoriMg(D.valori[i]) + "<br><br>" + punteggi(D.coordinate[i]);
  }

  function puntiTraccia(indici, nome, colore, etichetta, extra) {
    return Object.assign({
      type: "scatter3d", mode: "markers", name: nome,
      x: indici.map(i => D.coordinate[i][0]), y: indici.map(i => D.coordinate[i][1]),
      z: indici.map(i => D.coordinate[i][2]),
      text: indici.map(i => testo(i, etichetta)), hovertemplate: "%%{text}<extra></extra>",
      marker: { size: 4, color: colore, opacity: 0.9 }
    }, extra || {});
  }

  function centroide(posizione, medie, nome, colore) {
    return {
      type: "scatter3d", mode: "markers", name: nome,
      x: [posizione[0]], y: [posizione[1]], z: [posizione[2]],
      text: ["<b>" + nome + "</b><br>Medie del cluster<br><br>" + valoriMg(medie) + "<br><br>" + punteggi(posizione)],
      hovertemplate: "%%{text}<extra></extra>",
      marker: { size: 10, symbol: "diamond", color: colore, line: { color: D.colore_bordo_centroidi, width: 2 } }
    };
  }

  function tracce() {
    const c = D.coppie[stato.k][stato.coppia];
    const dati = [];
    if (sfondo.checked) {
      const nellaCoppia = new Set(STATI.flatMap(s => c.indici[s]));
      const altri = D.coordinate.map((_, i) => i).filter(i => !nellaCoppia.has(i));
      dati.push(puntiTraccia(altri, "Altri alimenti (" + altri.length + ")", D.grigio, "Fuori dalla coppia",
        { marker: { size: 2.5, color: D.grigio, opacity: 0.35 }, hoverinfo: "skip", hovertemplate: null }));
    }
    const etichette = {};
    etichette[D.stati.comune] = "In comune: " + a + " " + c.a + " e " + b + " " + c.b;
    etichette[D.stati.solo_a] = "Solo nel cluster " + a + " " + c.a;
    etichette[D.stati.solo_b] = "Solo nel cluster " + b + " " + c.b;
    STATI.forEach(s => {
      const nome = s.charAt(0).toUpperCase() + s.slice(1) + " (" + c.indici[s].length + ")";
      dati.push(puntiTraccia(c.indici[s], nome, D.colori_stato[s], etichette[s]));
    });
    dati.push(centroide(c.posizione_a, c.medie_a, "Centroide " + a + " " + c.a, D.colori_stato[D.stati.solo_a]));
    dati.push(centroide(c.posizione_b, c.medie_b, "Centroide " + b + " " + c.b, D.colori_stato[D.stati.solo_b]));
    return dati;
  }

  function aggiorna() {
    const c = D.coppie[stato.k][stato.coppia];
    scelta.value = stato.k;
    disegnaElenco();
    const layout = JSON.parse(JSON.stringify(D.layout));
    layout.title = { text: "K = " + stato.k + ": cluster " + a + " " + c.a + " ↔ cluster " + b + " " + c.b +
      "<br><sup>Jaccard " + c.jaccard.toFixed(2).replace(".", ",") + " · " + c.comuni + " alimenti in comune" +
      (c.debole ? " · abbinamento debole" : "") + "</sup>", x: 0.02 };
    Plotly.react("grafico-plotly", tracce(), layout, { displaylogo: false, responsive: true });
  }

  function cambiaK(k) { stato.k = String(k); stato.coppia = 0; aggiorna(); }
  scelta.addEventListener("change", () => cambiaK(scelta.value));
  document.getElementById("k-meno").addEventListener("click", () => {
    const i = D.k.indexOf(Number(stato.k)); if (i > 0) cambiaK(D.k[i - 1]);
  });
  document.getElementById("k-piu").addEventListener("click", () => {
    const i = D.k.indexOf(Number(stato.k)); if (i < D.k.length - 1) cambiaK(D.k[i + 1]);
  });
  sfondo.addEventListener("change", aggiorna);

  const legenda = document.getElementById("legenda-stati");
  STATI.forEach(s => {
    const v = document.createElement("span"); v.className = "voce-stato";
    const p = document.createElement("span"); p.className = "punto"; p.style.background = D.colori_stato[s];
    v.append(p, s); legenda.appendChild(v);
  });

  stato.k = String(D.k[0]);
  aggiorna();
})();
"""


def pagina_confronto_3d(abbinamenti: dict, coordinate, titoli_assi, valori, variabili, codici, nomi,
                        percorso, *, testi: EtichetteGrafico3D = TESTI_GENERICI) -> Path:
    """Scrive la pagina HTML autonoma e restituisce il percorso."""
    dati = dati_pagina(abbinamenti, coordinate, titoli_assi, valori, variabili, codici, nomi,
                       titolo=testi.titolo)
    soglia = str(SOGLIA_JACCARD_DEBOLE).replace(".", ",")
    html = f"""<!doctype html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{testi.titolo_scheda}</title>
<style>{STILE}</style>
<script>{get_plotlyjs()}</script>
</head>
<body>
<div id="pagina">
  <aside id="barra">
    <header>
      <h1>{testi.titolo}</h1>
      <p>Scegli K e una coppia di cluster abbinati (assegnazione ungherese: massimo di alimenti in comune).
      Numeri e colori dei cluster sono quelli degli Excel dei due metodi. Coppia debole: Jaccard &lt; {soglia}.</p>
      <p>Assi: {testi.descrizione_assi}, stessa scala.
      Al passaggio del mouse i valori in {testi.unita}. Trascina per ruotare, rotella per lo zoom.</p>
    </header>
    <div class="controllo">
      <label for="scelta-k">Numero di cluster</label>
      <div class="riga-k">
        <button id="k-meno" type="button" aria-label="K precedente">−</button>
        <select id="scelta-k"></select>
        <button id="k-piu" type="button" aria-label="K successivo">+</button>
      </div>
    </div>
    <div class="controllo">
      <label><input type="checkbox" id="mostra-sfondo" checked> Mostra gli altri alimenti in grigio</label>
    </div>
    <div id="legenda-stati"></div>
    <div id="elenco" role="list"></div>
  </aside>
  <main id="grafico"><div id="grafico-plotly"></div></main>
</div>
<script type="application/json" id="{ID_DATI}">{_json_sicuro(dati)}</script>
<script>{SCRIPT % {"id_dati": ID_DATI}}</script>
</body>
</html>
"""
    percorso = Path(percorso)
    percorso.parent.mkdir(parents=True, exist_ok=True)
    percorso.write_text(html, encoding="utf-8")
    return percorso
