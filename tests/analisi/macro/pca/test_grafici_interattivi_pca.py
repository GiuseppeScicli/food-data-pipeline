"""Test del biplot 3D interattivo (Plotly) su dati sintetici."""

import numpy as np
import plotly.graph_objects as go
import pytest

from analisi.macro.pca.grafici_interattivi import (
    SIMBOLO_IMPUTATO,
    SIMBOLO_OSSERVATO,
    biplot_3d,
)


pytestmark = pytest.mark.unit

NUTRIENTI = ["A (g)", "B (g)", "C (g)"]


def _input(numero=6):
    rng = np.random.default_rng(0)
    punteggi = rng.normal(size=(numero, 3)) * [10, 5, 2]
    componenti = np.eye(3)
    rapporto = np.array([0.6, 0.3, 0.1])
    categorie = ["Zeta", "Alfa"] * (numero // 2)
    nomi = [f"Alimento {i}" for i in range(numero)]
    valori = np.abs(rng.normal(size=(numero, 3)))
    imputati = [i == 1 for i in range(numero)]
    return punteggi, componenti, rapporto, NUTRIENTI, categorie, nomi, valori, imputati


def test_tracce_simboli_e_frecce(tmp_path):
    figura, percorso = biplot_3d(*_input(), tmp_path / "g" / "b.html", fattore_frecce=4.0)

    punti = [t for t in figura.data if isinstance(t, go.Scatter3d) and t.mode == "markers"]
    # Una traccia per categoria (in ordine alfabetico) più la voce di legenda dei rombi.
    assert [t.name for t in punti] == ["Alfa (n=3)", "Zeta (n=3)", "Fibra imputata (rombo, n=1)"]
    alfa = punti[0]  # indici 1, 3, 5: solo l'alimento 1 è imputato
    assert list(alfa.marker.symbol) == [SIMBOLO_IMPUTATO, SIMBOLO_OSSERVATO, SIMBOLO_OSSERVATO]
    assert set(punti[1].marker.symbol) == {SIMBOLO_OSSERVATO}
    assert "Alimento 1" in alfa.text[0] and "(imputata)" not in alfa.text[0]

    linee = next(t for t in figura.data if isinstance(t, go.Scatter3d) and t.mode == "lines")
    # Componenti = identità: ogni freccia finisce su un asse a distanza 4 (loading × fattore).
    assert list(linee.x) == [0.0, 4.0, None, 0.0, 0.0, None, 0.0, 0.0, None]
    assert list(linee.z) == [0.0, 0.0, None, 0.0, 0.0, None, 0.0, 4.0, None]
    coni = [t for t in figura.data if isinstance(t, go.Cone)]
    assert len(coni) == 1 and list(coni[0].x) == [4.0, 0.0, 0.0]
    assert all(t.legendgroup == "loadings" for t in [linee, *coni])

    assert figura.layout.scene.aspectmode == "data"
    assert figura.layout.scene.zaxis.title.text == "PC3 (10,0 %)"

    html = percorso.read_text(encoding="utf-8")
    assert "<html>" in html
    # Autonomo: plotly.js incorporato (più di 1 MB), nessuno script caricato da fuori.
    assert len(html) > 1_000_000 and '<script src="http' not in html


def test_nessun_imputato_nessuna_voce_rombo(tmp_path):
    argomenti = list(_input())
    argomenti[-1] = [False] * 6
    figura, _ = biplot_3d(*argomenti, tmp_path / "b.html", fattore_frecce=1.0)
    assert not any("rombo" in (t.name or "") for t in figura.data)


@pytest.mark.regression
def test_nota_predefinita_invariata_e_personalizzabile(tmp_path):
    figura, _ = biplot_3d(*_input(), tmp_path / "a.html", fattore_frecce=1.0)
    nota = figura.layout.annotations[0].text
    assert nota.startswith("Valori in g per 100 g, centrati e non standardizzati; stessa scala sui tre assi. ")
    figura, _ = biplot_3d(*_input(), tmp_path / "b.html", fattore_frecce=1.0, nota_valori="Altra nota.")
    assert figura.layout.annotations[0].text.startswith("Altra nota. Frecce:")


def test_input_non_validi(tmp_path):
    punteggi, componenti, *resto = _input()
    with pytest.raises(ValueError, match="tre componenti"):
        biplot_3d(punteggi[:, :2], componenti[:2], *resto, tmp_path / "b.html", fattore_frecce=1.0)
    argomenti = list(_input())
    argomenti[5] = argomenti[5][:-1]
    with pytest.raises(ValueError, match="lunghezze diverse"):
        biplot_3d(*argomenti, tmp_path / "b.html", fattore_frecce=1.0)
