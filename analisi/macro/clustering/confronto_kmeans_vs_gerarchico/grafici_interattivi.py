"""Pagina HTML 3D per confrontare, una coppia alla volta, i cluster abbinati dei due metodi.

Un solo file autonomo (plotly.js incluso, funziona offline). Una barra laterale
sceglie K e una delle K coppie abbinate (assegnazione ungherese); il grafico
mostra gli alimenti della coppia colorati per stato (in comune, solo k-means,
solo gerarchico), i due centroidi e, se attivo, gli altri alimenti in grigio.
Assi, scala e titoli sono quelli del grafico 3D del k-means; la vista (rotazione,
zoom) resta la stessa quando si cambia coppia o K.

I dati sono incorporati una sola volta in un blocco JSON (coordinate e nomi
degli alimenti, coppie per K con gli indici degli alimenti) e le tracce sono
costruite nel browser.
"""

from __future__ import annotations

import json
from html import escape
from pathlib import Path

import numpy as np
from plotly.offline import get_plotlyjs

from analisi.macro.clustering.confronto_kmeans_vs_gerarchico.calcolo import SOGLIA_JACCARD_DEBOLE
from analisi.macro.clustering.confronto_kmeans_vs_gerarchico.stati import (
    CHIAVI_INDICI,
    COLORI_STATO,
)
from analisi.macro.clustering.gerarchico.palette import GRIGIO, PALETTE
from analisi.macro.clustering.kmeans.grafici_interattivi import (
    COLORE_ASSI,
    COLORE_BORDO_CENTROIDI,
    DIMENSIONE_TACCHE,
    DIMENSIONE_TITOLI_ASSI,
    MARGINE_ASSI,  # noqa: F401 (riesportato: i test lo usano)
    NOTA_VALORI_3D,
    intervalli_assi,
    titolo_asse,
)


TITOLO = "Confronto 3D dei cluster abbinati: k-means vs gerarchico (complete)"
ID_DATI = "dati-confronto"


def _layout(valori, nutrienti) -> dict:
    """Assi come nel grafico 3D del k-means: stessa scala, intervalli fissi, titoli con unità."""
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
    return {
        "template": "plotly_white",
        "scene": {
            **assi,
            "aspectmode": "manual",
            "aspectratio": {chiave: float(ampiezze[i]) / lato for i, chiave in enumerate("xyz")},
        },
        "uirevision": "confronto",
        "legend": {"itemsizing": "constant", "x": 0.01, "y": 0.99, "bgcolor": "rgba(255,255,255,0.8)"},
        "margin": {"l": 0, "r": 0, "t": 50, "b": 0},
    }


def dati_pagina(abbinamenti: dict, valori, codici, nomi, nutrienti) -> dict:
    """Dati incorporati nella pagina (serializzabili in JSON)."""
    valori = np.asarray(valori, dtype=float)
    codici = [str(c) for c in codici]
    nomi = list(nomi)
    if valori.ndim != 2 or valori.shape[1] != 3 or len(nutrienti) != 3:
        raise ValueError("Il grafico 3D richiede esattamente tre nutrienti.")
    if not (len(valori) == len(codici) == len(nomi)):
        raise ValueError("Valori, codici e nomi hanno lunghezze diverse.")
    if not abbinamenti:
        raise ValueError("Serve almeno un K con le coppie abbinate.")
    if max(abbinamenti) > len(PALETTE):
        raise ValueError(f"Al massimo {len(PALETTE)} cluster (numero di colori).")
    n = len(valori)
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
            voci.append({
                "km": coppia["cluster_kmeans"], "ge": coppia["cluster_gerarchico"],
                "n_km": coppia["numerosita_kmeans"], "n_ge": coppia["numerosita_gerarchico"],
                "comuni": coppia["in_comune"], "jaccard": coppia["jaccard"], "debole": bool(coppia["debole"]),
                "centroide_km": [float(v) for v in coppia["centroide_kmeans"]],
                "centroide_ge": [float(v) for v in coppia["centroide_gerarchico"]],
                "indici": indici,
            })
        coppie_per_k[str(k)] = voci
    return {
        "titolo": TITOLO,
        "nutrienti": list(nutrienti),
        "codici": codici,
        "nomi": nomi,
        "valori": np.round(valori, 4).tolist(),
        "k": sorted(int(k) for k in abbinamenti),
        "coppie": coppie_per_k,
        "palette": PALETTE,
        "grigio": GRIGIO,
        "colori_stato": COLORI_STATO,
        "colore_bordo_centroidi": COLORE_BORDO_CENTROIDI,
        "soglia_debole": SOGLIA_JACCARD_DEBOLE,
        "layout": _layout(valori, nutrienti),
    }


def _json_sicuro(contenuto) -> str:
    """JSON da incorporare in un tag <script>: nessuna sequenza "</" che chiuda il tag."""
    return json.dumps(contenuto, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


STILE = """
:root { --bordo: #d6dce1; --testo: #1f2a33; --tenue: #5b6770; --sfondo: #ffffff; --barra: #f4f6f8; }
* { box-sizing: border-box; }
html, body { margin: 0; height: 100%; font-family: "Segoe UI", Arial, sans-serif; color: var(--testo); background: var(--sfondo); }
#pagina { display: flex; height: 100vh; }
#barra { width: 340px; min-width: 340px; background: var(--barra); border-right: 1px solid var(--bordo);
         display: flex; flex-direction: column; overflow: hidden; }
#barra header { padding: 14px 16px 8px; }
#barra h1 { font-size: 16px; margin: 0 0 6px; }
#barra p { font-size: 12px; color: var(--tenue); margin: 4px 0; line-height: 1.35; }
.controllo { padding: 6px 16px; font-size: 13px; }
.controllo label { font-weight: 600; }
.riga-k { display: flex; align-items: center; gap: 8px; }
.riga-k button { width: 30px; height: 30px; font-size: 16px; cursor: pointer; border: 1px solid var(--bordo);
                 background: #fff; border-radius: 4px; }
#scelta-k { flex: 1; font-size: 14px; padding: 4px; }
#elenco { flex: 1; overflow-y: auto; padding: 4px 10px 12px; }
.coppia { display: block; width: 100%; text-align: left; border: 1px solid var(--bordo); background: #fff;
          border-radius: 6px; padding: 8px 10px; margin: 6px 0; cursor: pointer; font-size: 12.5px; color: var(--testo); }
.coppia:hover { border-color: #8a99a6; }
.coppia.attiva { border: 2px solid #1f2a33; padding: 7px 9px; box-shadow: 0 1px 4px rgba(0,0,0,.15); }
.coppia .titolo { display: flex; align-items: center; gap: 6px; font-weight: 600; margin-bottom: 4px; }
.numero { display: inline-block; min-width: 24px; padding: 1px 5px; border-radius: 4px; color: #fff;
          font-weight: 700; text-align: center; }
.coppia .dettagli { color: var(--tenue); }
.debole { color: #b00020; font-weight: 700; margin-left: auto; font-size: 11px; }
#legenda-stati { padding: 6px 16px 10px; font-size: 12px; display: flex; flex-wrap: wrap; gap: 10px; }
.voce-stato { display: flex; align-items: center; gap: 5px; }
.punto { width: 11px; height: 11px; border-radius: 50%; display: inline-block; }
#grafico { flex: 1; min-width: 0; position: relative; }
#grafico-plotly { width: 100%; height: 100%; }
@media (max-width: 800px) {
  #pagina { flex-direction: column; height: auto; }
  #barra { width: 100%; min-width: 0; max-height: 45vh; border-right: none; border-bottom: 1px solid var(--bordo); }
  #grafico { height: 70vh; }
}
"""

SCRIPT = """
(function () {
  const D = JSON.parse(document.getElementById("%(id_dati)s").textContent);
  const scelta = document.getElementById("scelta-k");
  const elenco = document.getElementById("elenco");
  const sfondo = document.getElementById("mostra-sfondo");
  const stato = { k: D.k[0], coppia: 0 };
  const STATI = Object.keys(D.colori_stato);
  const numero = v => v.toFixed(2).replace(".", ",");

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
      const b = document.createElement("button");
      b.className = "coppia" + (i === stato.coppia ? " attiva" : "");
      b.setAttribute("aria-pressed", i === stato.coppia);
      const t = document.createElement("div"); t.className = "titolo";
      t.append("K-means ", badge(c.km), " ↔ gerarchico ", badge(c.ge));
      if (c.debole) { const d = document.createElement("span"); d.className = "debole"; d.textContent = "debole"; t.append(d); }
      const det = document.createElement("div"); det.className = "dettagli";
      det.textContent = c.n_km + " / " + c.n_ge + " alimenti · " + c.comuni + " in comune · Jaccard " +
        c.jaccard.toFixed(2).replace(".", ",");
      b.append(t, det);
      b.addEventListener("click", () => { stato.coppia = i; aggiorna(); });
      elenco.appendChild(b);
    });
  }

  const esc = s => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");

  function testo(i, etichetta) {
    return "<b>" + esc(D.nomi[i]) + "</b><br>Codice " + esc(D.codici[i]) + "<br>" + etichetta + "<br><br>" +
      D.nutrienti.map((n, j) => n + ": " + numero(D.valori[i][j])).join("<br>");
  }

  function puntiTraccia(indici, nome, colore, etichetta, extra) {
    return Object.assign({
      type: "scatter3d", mode: "markers", name: nome,
      x: indici.map(i => D.valori[i][0]), y: indici.map(i => D.valori[i][1]), z: indici.map(i => D.valori[i][2]),
      text: indici.map(i => testo(i, etichetta)), hovertemplate: "%%{text}<extra></extra>",
      marker: { size: 4, color: colore, opacity: 0.9 }
    }, extra || {});
  }

  function centroide(c, nome, colore) {
    return {
      type: "scatter3d", mode: "markers", name: nome, x: [c[0]], y: [c[1]], z: [c[2]],
      text: ["<b>" + nome + "</b><br><br>" + D.nutrienti.map((n, j) => n + ": " + numero(c[j])).join("<br>")],
      hovertemplate: "%%{text}<extra></extra>",
      marker: { size: 10, symbol: "diamond", color: colore, line: { color: D.colore_bordo_centroidi, width: 2 } }
    };
  }

  function tracce() {
    const c = D.coppie[stato.k][stato.coppia];
    const dati = [];
    if (sfondo.checked) {
      const nellaCoppia = new Set(STATI.flatMap(s => c.indici[s]));
      const altri = D.valori.map((_, i) => i).filter(i => !nellaCoppia.has(i));
      dati.push(puntiTraccia(altri, "Altri alimenti (" + altri.length + ")", D.grigio, "Fuori dalla coppia",
        { marker: { size: 2.5, color: D.grigio, opacity: 0.35 }, hoverinfo: "skip", hovertemplate: null }));
    }
    const etichette = {
      "in comune": "In comune: k-means " + c.km + " e gerarchico " + c.ge,
      "solo k-means": "Solo nel cluster k-means " + c.km,
      "solo gerarchico": "Solo nel cluster gerarchico " + c.ge
    };
    STATI.forEach(s => {
      const nome = s.charAt(0).toUpperCase() + s.slice(1) + " (" + c.indici[s].length + ")";
      dati.push(puntiTraccia(c.indici[s], nome, D.colori_stato[s], etichette[s]));
    });
    dati.push(centroide(c.centroide_km, "Centroide k-means " + c.km, D.colori_stato["solo k-means"]));
    dati.push(centroide(c.centroide_ge, "Centroide gerarchico " + c.ge, D.colori_stato["solo gerarchico"]));
    return dati;
  }

  function aggiorna() {
    const c = D.coppie[stato.k][stato.coppia];
    scelta.value = stato.k;
    disegnaElenco();
    const layout = JSON.parse(JSON.stringify(D.layout));
    layout.title = { text: "K = " + stato.k + ": cluster k-means " + c.km + " ↔ cluster gerarchico " + c.ge +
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


def pagina_confronto_3d(
    abbinamenti: dict, valori, codici, nomi, nutrienti, percorso, *, nota_valori=NOTA_VALORI_3D,
) -> Path:
    """Scrive la pagina HTML autonoma e restituisce il percorso; ``nota_valori`` descrive i valori."""
    dati = dati_pagina(abbinamenti, valori, codici, nomi, nutrienti)
    soglia = str(SOGLIA_JACCARD_DEBOLE).replace(".", ",")
    html = f"""<!doctype html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Confronto 3D dei cluster</title>
<style>{STILE}</style>
<script>{get_plotlyjs()}</script>
</head>
<body>
<div id="pagina">
  <aside id="barra">
    <header>
      <h1>{TITOLO}</h1>
      <p>Scegli K e una coppia di cluster abbinati (assegnazione ungherese: massimo di alimenti in comune).
      Numeri e colori dei cluster sono quelli degli Excel dei due metodi. Coppia debole: Jaccard &lt; {soglia}.</p>
      <p>{escape(nota_valori)}
      Trascina per ruotare, rotella per lo zoom, passa sui punti per i dettagli.</p>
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
