"""Grafici del confronto semantico e titolo configurabile del grafico ARI/AMI dei macronutrienti."""

import matplotlib.pyplot as plt
import pytest
from matplotlib.colors import to_hex

from analisi.macro.clustering.confronto_kmeans_vs_gerarchico import grafici as grafici_macro
from analisi.semantica.confronto_kmeans_vs_gerarchico import grafici


pytestmark = pytest.mark.unit


def _qualita(valori_k=range(2, 8)):
    return [
        {"k": k, "w_kmeans": 0.3 - 0.02 * i, "w_gerarchico": 0.31 - 0.02 * i,
         "silhouette_kmeans": 0.1 + 0.01 * i, "silhouette_gerarchico": 0.05 + 0.01 * i}
        for i, k in enumerate(valori_k)
    ]


@pytest.fixture
def figure(monkeypatch):
    registrate = []
    originale = plt.subplots

    def registra(*args, **kwargs):
        figura, assi = originale(*args, **kwargs)
        registrate.append((figura, assi))
        return figura, assi

    monkeypatch.setattr(grafici.plt, "subplots", registra)
    return registrate


def test_grafico_qualita_due_pannelli_con_due_serie(tmp_path, figure):
    percorso = grafici.grafico_qualita(_qualita(), tmp_path / "g" / "qualita.png", metodo="complete")

    assert percorso.is_file() and percorso.stat().st_size > 0
    figura, assi = figure[0]
    assert "gerarchico (complete)" in figura._suptitle.get_text()
    for asse in assi:
        linee = [linea for linea in asse.get_lines() if not linea.get_label().startswith("_")]
        assert [linea.get_label() for linea in linee] == ["k-means", "gerarchico (complete)"]
        assert {to_hex(linea.get_color()) for linea in linee} == {grafici.COLORE_KMEANS, grafici.COLORE_GERARCHICO}
        assert list(linee[0].get_xdata()) == list(range(2, 8))


@pytest.mark.parametrize(
    "qualita, messaggio",
    [
        ([], "Nessun K"),
        (list(reversed(_qualita())), "ordine crescente"),
        ([{**_qualita()[0], "silhouette_kmeans": float("nan")}], "silhouette"),
    ],
)
def test_grafico_qualita_dati_non_validi(tmp_path, qualita, messaggio):
    with pytest.raises(ValueError, match=messaggio):
        grafici.grafico_qualita(qualita, tmp_path / "g.png", metodo="complete")


@pytest.mark.regression
def test_grafico_ari_ami_titolo_predefinito_e_personalizzato(tmp_path, monkeypatch):
    titoli = []
    originale = plt.subplots

    def registra(*args, **kwargs):
        figura, asse = originale(*args, **kwargs)
        titoli.append(figura)
        return figura, asse

    monkeypatch.setattr(grafici_macro.plt, "subplots", registra)
    voci = [{"k": 2, "ari": 0.5, "ami": 0.4}, {"k": 3, "ari": 0.6, "ami": 0.5}]
    grafici_macro.grafico_ari_ami(voci, tmp_path / "a.png")
    grafici.grafico_ari_ami_semantico(voci, tmp_path / "b.png", metodo="average")

    assert titoli[0]._suptitle.get_text() == "Accordo tra k-means e gerarchico (complete) al variare di K"
    assert "(average) sulle chiavi" in titoli[1]._suptitle.get_text()
