"""Numero di componenti necessario per raggiungere una soglia di varianza cumulata."""

import numpy as np
import pytest

from analisi.semantica.pca.calcolo import componenti_per_soglia


pytestmark = pytest.mark.unit


def test_prima_componente_che_raggiunge_ogni_soglia():
    rapporto = [0.5, 0.25, 0.15, 0.06, 0.04]  # cumulata 0.5, 0.75, 0.90, 0.96, 1.0
    assert componenti_per_soglia(rapporto, (0.5, 0.8, 0.9, 0.95, 1.0)) == {
        0.5: 1, 0.8: 3, 0.9: 3, 0.95: 4, 1.0: 5,
    }


def test_soglia_raggiunta_a_meno_degli_arrotondamenti():
    # 0.1 sommato dieci volte vale 0.9999999999999999 in virgola mobile.
    assert componenti_per_soglia([0.1] * 10, (1.0,)) == {1.0: 10}


def test_soglia_mai_raggiunta_vale_none():
    assert componenti_per_soglia(np.array([0.4, 0.3]), (0.5, 0.9)) == {0.5: 2, 0.9: None}


@pytest.mark.parametrize("rapporto", [[], [[0.5, 0.5]], [0.5, np.nan], [0.6, -0.1]])
def test_rapporto_non_valido(rapporto):
    with pytest.raises(ValueError):
        componenti_per_soglia(rapporto)


@pytest.mark.parametrize("soglia", [0, 1.2, -0.5])
def test_soglia_fuori_intervallo(soglia):
    with pytest.raises(ValueError, match="fuori"):
        componenti_per_soglia([0.6, 0.4], (soglia,))
