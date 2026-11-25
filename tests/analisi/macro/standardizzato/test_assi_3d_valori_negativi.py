"""Assi dei grafici 3D: da 0 per i grammi (comportamento invariato), dal minimo per i valori z."""

import numpy as np
import pytest

from analisi.macro.clustering.confronto_kmeans_vs_gerarchico import grafici_interattivi as confronto_3d
from analisi.macro.clustering.kmeans.grafici_interattivi import MARGINE_ASSI, intervalli_assi


pytestmark = pytest.mark.unit


@pytest.mark.regression
def test_valori_non_negativi_partono_da_zero():
    minimi, massimi = intervalli_assi(np.array([[0.0, 1.0, 5.0], [10.0, 2.0, 0.0]]))
    assert minimi.tolist() == [0.0, 0.0, 0.0]
    assert massimi == pytest.approx(np.array([10.0, 2.0, 5.0]) * MARGINE_ASSI)


def test_valori_negativi_scendono_al_minimo_con_margine():
    minimi, massimi = intervalli_assi(np.array([[-2.0, 1.0, -0.5], [3.0, 2.0, 4.0]]))
    assert minimi == pytest.approx(np.array([-2.0, 0.0, -0.5]) * MARGINE_ASSI)
    assert massimi == pytest.approx(np.array([3.0, 2.0, 4.0]) * MARGINE_ASSI)


def test_layout_del_confronto_con_valori_z():
    valori = np.array([[-2.0, -1.0, -1.0], [2.0, 1.0, 3.0]])
    layout = confronto_3d._layout(valori, ["Proteine (z)", "Lipidi (z)", "Carboidrati disponibili (z)"])
    scena = layout["scene"]
    assert scena["xaxis"]["range"] == pytest.approx([-2 * MARGINE_ASSI, 2 * MARGINE_ASSI])
    assert scena["xaxis"]["title"]["text"] == "<b>Proteine (z)</b>"
    # Ampiezze 4.2, 2.1, 4.2: rapporti rispetto alla più ampia.
    assert [scena["aspectratio"][a] for a in "xyz"] == pytest.approx([1.0, 0.5, 1.0])
