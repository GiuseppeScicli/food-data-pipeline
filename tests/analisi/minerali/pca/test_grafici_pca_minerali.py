"""Grafici della PCA dei minerali: file creati e testi di mg e standardizzazione."""

import numpy as np
import plotly.graph_objects as go
import pytest

from analisi.minerali.pca.grafici import (
    NOTA_BIPLOT,
    TITOLO_BIPLOT_3D,
    biplot_3d_minerali,
    biplot_minerali,
    grafico_varianza_minerali,
)


pytestmark = pytest.mark.unit

MINERALI = ["Calcio (mg)", "Ferro (mg)", "Sodio (mg)"]


def _input(numero=8):
    rng = np.random.default_rng(1)
    punteggi = rng.normal(size=(numero, 3)) * [2, 1, 0.5]
    componenti = np.eye(3)
    rapporto = np.array([0.6, 0.3, 0.1])
    categorie = ["Zeta", "Alfa"] * (numero // 2)
    nomi = [f"Alimento {i}" for i in range(numero)]
    return punteggi, componenti, rapporto, MINERALI, categorie, nomi


def test_biplot_e_varianza_creano_i_file(tmp_path):
    percorso, etichettati = biplot_minerali(
        *_input(), tmp_path / "g" / "biplot.png", fattore_frecce=2.0, gruppi_etichette=[[0], [1]],
    )
    assert percorso.stat().st_size > 0
    assert len(etichettati) == 2 and all(isinstance(e, bool) for e in etichettati)
    assert "standardizzati" in NOTA_BIPLOT and "mg" in NOTA_BIPLOT
    assert grafico_varianza_minerali([0.6, 0.3, 0.1], tmp_path / "v.png").stat().st_size > 0


def test_biplot_3d_testi_e_nessun_simbolo_di_imputazione(tmp_path):
    valori = np.abs(np.random.default_rng(2).normal(size=(8, 3))) * 100
    figura, percorso = biplot_3d_minerali(
        *_input(), valori, tmp_path / "b.html", fattore_frecce=2.0,
    )
    assert percorso.is_file()
    assert figura.layout.title.text == TITOLO_BIPLOT_3D
    nota = figura.layout.annotations[0].text
    assert "standardizzati" in nota and "non standardizzati" not in nota
    punti = [t for t in figura.data if isinstance(t, go.Scatter3d) and t.mode == "markers"]
    assert [t.name for t in punti] == ["Alfa (n=4)", "Zeta (n=4)"]
    assert "Calcio (mg)" in punti[0].text[0]
