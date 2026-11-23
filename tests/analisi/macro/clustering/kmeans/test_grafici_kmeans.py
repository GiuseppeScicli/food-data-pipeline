"""Grafici degli indicatori e grafico 3D del k-means, su dati sintetici."""

import numpy as np
import pandas as pd
import pytest

from analisi.macro.clustering.gerarchico import grafici as grafici_gerarchico
from analisi.macro.clustering.kmeans.calcolo import partizioni_kmeans
from analisi.macro.clustering.kmeans.clustering_kmeans import tabella_partizioni
from analisi.macro.clustering.kmeans.grafici import GRUPPI_KMEANS, grafici_indicatori_kmeans
from analisi.macro.clustering.kmeans.grafici_interattivi import grafico_3d_partizioni


pytestmark = pytest.mark.unit

NUTRIENTI = ["Proteine (g)", "Lipidi (g)", "Carboidrati disponibili (g)"]


@pytest.fixture
def partizioni(dati):
    valori = dati.valori[NUTRIENTI].to_numpy(dtype=float)
    codici = dati.valori["codice_alimento"].tolist()
    voci, _ = partizioni_kmeans(valori, codici, 5, n_init=3)
    return voci, valori, codici, dati.valori["nome_alimento"].tolist()


def test_gruppi_kmeans_sono_varianza_e_bilanciamento_del_gerarchico():
    assert list(GRUPPI_KMEANS) == ["varianza", "bilanciamento"]
    for nome, gruppo in GRUPPI_KMEANS.items():
        assert gruppo is grafici_gerarchico.GRUPPI_INDICATORI[nome]


def test_salva_i_due_grafici_con_asse_fino_a_k_massimo(partizioni, tmp_path, monkeypatch):
    voci, _, codici, nomi = partizioni
    tabella = tabella_partizioni(voci, dict(zip(codici, nomi)))
    figure = []
    chiudi = grafici_gerarchico.plt.close
    monkeypatch.setattr(grafici_gerarchico.plt, "close", lambda f: (figure.append(f), chiudi(f))[1])
    percorsi = {nome: tmp_path / f"{nome}.png" for nome in GRUPPI_KMEANS}
    salvati = grafici_indicatori_kmeans(tabella, percorsi, 5)
    assert set(salvati) == {"varianza", "bilanciamento"}
    assert all(p.stat().st_size > 0 for p in salvati.values())
    assert len(figure) == 2
    for figura in figure:
        for asse in figura.axes:
            assert asse.get_xlim() == (1, 5)
            assert list(asse.get_xticks()) == [1, 2, 3, 4, 5]


def test_grafici_gerarchico_rifiuta_percorsi_mancanti(partizioni, tmp_path):
    voci, _, codici, nomi = partizioni
    tabella = tabella_partizioni(voci, dict(zip(codici, nomi)))
    with pytest.raises(ValueError, match="Servono i percorsi"):
        grafici_indicatori_kmeans(tabella, {"varianza": tmp_path / "v.png"}, 5)


@pytest.mark.regression
def test_grafici_gerarchico_valori_predefiniti_invariati(tmp_path):
    """Senza parametri nuovi la funzione resta quella del gerarchico: tre gruppi, asse fino a 65."""
    fusioni = pd.DataFrame({"numero_cluster": [1, 2, 3]})
    for _, variabili in grafici_gerarchico.GRUPPI_INDICATORI.values():
        for colonna, _ in variabili:
            fusioni[colonna] = [3.0, 2.0, 1.0]
    with pytest.raises(ValueError, match="distanze"):
        grafici_gerarchico.grafici_indicatori(fusioni, {"varianza": tmp_path / "v.png"})
    percorsi = {nome: tmp_path / f"{nome}.png" for nome in grafici_gerarchico.GRUPPI_INDICATORI}
    assert set(grafici_gerarchico.grafici_indicatori(fusioni, percorsi)) == {
        "distanze", "varianza", "bilanciamento"
    }


@pytest.mark.parametrize("k_massimo", [0, 2.5, True])
def test_k_massimo_non_valido(partizioni, tmp_path, k_massimo):
    voci, _, codici, nomi = partizioni
    tabella = tabella_partizioni(voci, dict(zip(codici, nomi)))
    percorsi = {nome: tmp_path / f"{nome}.png" for nome in GRUPPI_KMEANS}
    with pytest.raises(ValueError, match="k_massimo"):
        grafici_indicatori_kmeans(tabella, percorsi, k_massimo)


def test_grafico_3d_un_gruppo_di_tracce_per_k_e_cursore(partizioni, tmp_path):
    voci, valori, codici, nomi = partizioni
    da_mostrare = [v for v in voci if v["numero_cluster"] >= 2]  # K = 2..5
    figura, percorso = grafico_3d_partizioni(
        da_mostrare, valori, codici, nomi, NUTRIENTI, tmp_path / "g" / "kmeans_3d.html"
    )
    assert percorso.is_file() and percorso.stat().st_size > 1_000_000  # plotly.js incorporato
    # K cluster + 1 traccia dei centroidi per ogni K.
    assert len(figura.data) == sum(k + 1 for k in range(2, 6))
    passi = figura.layout.sliders[0].steps
    assert [p.label for p in passi] == ["2", "3", "4", "5"]
    inizio = 0
    for passo, voce in zip(passi, da_mostrare):
        k = voce["numero_cluster"]
        visibili = passo.args[0]["visible"]
        assert [i for i, v in enumerate(visibili) if v] == list(range(inizio, inizio + k + 1))
        inizio += k + 1
    # All'apertura è visibile solo K = 2, e ogni alimento compare una volta.
    visibili = [t for t in figura.data if t.visible is True]
    assert len(visibili) == 3
    assert sum(len(t.x) for t in visibili[:2]) == len(codici)
    assert figura.data[0].name.startswith("Cluster 1 (n=")
    assert figura.layout.uirevision == "kmeans"
    for lettera, nutriente in zip("xyz", NUTRIENTI):
        asse = figura.layout.scene[f"{lettera}axis"]
        assert asse.title.text == f"<b>{nutriente.replace(' (g)', ' (g/100 g)')}</b>"
        assert asse.title.font.color == asse.tickfont.color == asse.linecolor == "#000000"
        assert asse.showline is True
    rapporti = figura.layout.scene.aspectratio
    intervalli = [figura.layout.scene[f"{a}axis"].range[1] for a in "xyz"]
    assert [rapporti.x, rapporti.y, rapporti.z] == pytest.approx(
        list(np.array(intervalli) / max(intervalli))
    )


def test_grafico_3d_rifiuta_numero_di_nutrienti_diverso_da_tre(partizioni, tmp_path):
    voci, valori, codici, nomi = partizioni
    with pytest.raises(ValueError, match="tre nutrienti"):
        grafico_3d_partizioni(voci[1:], valori[:, :2], codici, nomi, NUTRIENTI[:2], tmp_path / "x.html")
