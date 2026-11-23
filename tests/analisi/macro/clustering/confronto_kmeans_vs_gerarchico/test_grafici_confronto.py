"""Grafico di ARI e AMI al variare di K."""

import matplotlib.pyplot as plt
import pytest
from matplotlib.colors import to_hex

from analisi.macro.clustering.confronto_kmeans_vs_gerarchico import grafici


pytestmark = pytest.mark.unit


def _voci(valori_k=range(2, 17)):
    return [{"k": k, "ari": 0.9 - 0.04 * i, "ami": 0.8 - 0.03 * i} for i, k in enumerate(valori_k)]


@pytest.fixture
def assi(monkeypatch):
    """Registra gli assi creati dal modulo per ispezionarli dopo il salvataggio."""
    registrati = []
    originale = plt.subplots

    def registra(*args, **kwargs):
        figura, asse = originale(*args, **kwargs)
        registrati.append(asse)
        return figura, asse

    monkeypatch.setattr(grafici.plt, "subplots", registra)
    return registrati


def test_grafico_salvato_con_due_serie_di_colori_diversi(tmp_path, assi):
    percorso = grafici.grafico_ari_ami(_voci(), tmp_path / "sotto" / "ari_ami.png")

    assert percorso.is_file() and percorso.stat().st_size > 0
    asse = assi[0]
    linee = [linea for linea in asse.get_lines() if linea.get_label() in {s[1] for s in grafici.SERIE}]
    assert len(linee) == 2
    colori = {to_hex(linea.get_color()) for linea in linee}
    assert colori == {grafici.COLORE_ARI, grafici.COLORE_AMI} and len(colori) == 2
    assert [t.get_text() for t in asse.get_legend().get_texts()] == [s[1] for s in grafici.SERIE]
    assert list(asse.get_xticks()) == list(range(2, 17))
    assert asse.get_ylim() == pytest.approx((0.0, 1.0))
    assert list(linee[0].get_xdata()) == list(range(2, 17))


def test_asse_y_scende_sotto_zero_con_indici_negativi(tmp_path, assi):
    voci = _voci(range(2, 5))
    voci[0]["ari"] = -0.05
    grafici.grafico_ari_ami(voci, tmp_path / "g.png")
    assert assi[0].get_ylim() == pytest.approx((-0.05, 1.0))


@pytest.mark.parametrize(
    "voci, messaggio",
    [
        ([], "Nessun K"),
        ([{"k": 3, "ari": 0.5, "ami": 0.5}, {"k": 2, "ari": 0.5, "ami": 0.5}], "ordine crescente"),
        ([{"k": 2, "ari": float("nan"), "ami": 0.5}], "ARI"),
        ([{"k": 2, "ari": 0.5, "ami": 1.5}], "AMI"),
    ],
)
def test_input_non_validi(tmp_path, voci, messaggio):
    with pytest.raises(ValueError, match=messaggio):
        grafici.grafico_ari_ami(voci, tmp_path / "g.png")
