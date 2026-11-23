"""Pagina HTML 3D dei cluster abbinati."""

import json
import re

import numpy as np
import pytest

from analisi.macro.clustering.confronto_kmeans_vs_gerarchico import grafici_interattivi as modulo
from analisi.macro.clustering.confronto_kmeans_vs_gerarchico.calcolo import abbinamenti_per_k
from analisi.macro.clustering.confronto_kmeans_vs_gerarchico.stati import COLORI_STATO


pytestmark = pytest.mark.unit

NUTRIENTI = ["Proteine (g)", "Lipidi (g)", "Carboidrati disponibili (g)"]


def _caso():
    valori = np.array([[1, 2, 3], [2, 3, 4], [10, 1, 1], [11, 2, 1], [1, 20, 2], [2, 21, 1]], dtype=float)
    kmeans = {2: np.array([0, 0, 0, 0, 1, 1]), 3: np.array([0, 0, 1, 1, 2, 2])}
    gerarchico = {2: np.array([0, 0, 1, 1, 1, 1]), 3: np.array([0, 0, 1, 1, 2, 2])}
    codici = [f"{i:06d}" for i in range(6)]
    nomi = ["Mela", "Pera", "Pollo", "Tacchino", "Burro", "Olio </script> di prova"]
    return abbinamenti_per_k(kmeans, gerarchico, valori), valori, codici, nomi


def _dati_dalla_pagina(html):
    blocco = re.search(rf'<script type="application/json" id="{modulo.ID_DATI}">(.*?)</script>', html, re.S)
    return json.loads(blocco.group(1))


def test_pagina_autonoma_con_dati_incorporati(tmp_path):
    abbinamenti, valori, codici, nomi = _caso()
    percorso = modulo.pagina_confronto_3d(abbinamenti, valori, codici, nomi, NUTRIENTI, tmp_path / "g" / "p.html")
    html = percorso.read_text(encoding="utf-8")

    # plotly.js incluso nella pagina: nessuno script o foglio di stile caricato da fuori.
    assert "Plotly" in html and not re.search(r"<script[^>]*\ssrc=|<link[^>]*\shref=", html)
    assert 'id="barra"' in html and 'id="scelta-k"' in html and 'id="mostra-sfondo" checked' in html
    dati = _dati_dalla_pagina(html)
    assert dati["k"] == [2, 3]
    assert [len(dati["coppie"][k]) for k in ("2", "3")] == [2, 3]
    assert dati["nomi"][5] == nomi[5]  # "</" sfuggito nel sorgente ma ricostruito dal JSON
    assert dati["colori_stato"] == COLORI_STATO
    coppia = dati["coppie"]["2"][0]
    assert (coppia["km"], coppia["ge"], coppia["comuni"]) == (1, 1, 2)
    assert coppia["indici"] == {"in comune": [0, 1], "solo k-means": [2, 3], "solo gerarchico": []}
    assert coppia["jaccard"] == pytest.approx(0.5) and coppia["debole"] is False


def test_assi_come_nel_grafico_3d_del_kmeans():
    abbinamenti, valori, codici, nomi = _caso()
    scena = modulo.dati_pagina(abbinamenti, valori, codici, nomi, NUTRIENTI)["layout"]["scene"]
    assert scena["xaxis"]["title"]["text"] == "<b>Proteine (g/100 g)</b>"
    assert scena["yaxis"]["range"] == pytest.approx([0, 21 * modulo.MARGINE_ASSI])
    assert scena["yaxis"]["linecolor"] == modulo.COLORE_ASSI
    assert max(scena["aspectratio"].values()) == pytest.approx(1.0)


@pytest.mark.parametrize(
    "modifica, messaggio",
    [
        (lambda a, v, c, n: (a, v[:, :2], c, n), "tre nutrienti"),
        (lambda a, v, c, n: (a, v, c[:-1], n), "lunghezze diverse"),
        (lambda a, v, c, n: ({}, v, c, n), "almeno un K"),
        (lambda a, v, c, n: ({2: a[2][:1]}, v, c, n), "attese 2 coppie"),
    ],
)
def test_input_non_validi(modifica, messaggio):
    argomenti = modifica(*_caso())
    with pytest.raises(ValueError, match=messaggio):
        modulo.dati_pagina(*argomenti, NUTRIENTI)
