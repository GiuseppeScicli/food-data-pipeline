"""Standardizzazione e PCA sulla matrice di correlazione, su dati sintetici."""

import numpy as np
import pytest

from analisi.minerali.pca.calcolo import (
    VarianzaNullaError,
    esegui_pca_standardizzata,
    standardizza,
)


pytestmark = pytest.mark.unit


def _dati(numero=40, seme=0):
    rng = np.random.default_rng(seme)
    base = rng.normal(size=(numero, 2))
    # Scale molto diverse, come sodio (centinaia di mg) e ferro (pochi mg).
    return np.column_stack([
        500 + 300 * base[:, 0],
        2 + 0.5 * base[:, 1],
        100 + 40 * (base[:, 0] + 0.3 * rng.normal(size=numero)),
    ])


def test_standardizza_media_zero_e_deviazione_uno():
    standardizzati, medie, deviazioni = standardizza(_dati())
    assert np.allclose(standardizzati.mean(axis=0), 0, atol=1e-12)
    assert np.allclose(standardizzati.std(axis=0, ddof=1), 1)
    assert np.allclose(medie, _dati().mean(axis=0))
    assert np.allclose(deviazioni, _dati().std(axis=0, ddof=1))


def test_caso_calcolato_a_mano():
    standardizzati, medie, deviazioni = standardizza([[1.0, 10.0], [3.0, 10.0 + 4.0]])
    assert medie.tolist() == [2.0, 12.0]
    assert np.allclose(deviazioni, [np.sqrt(2), np.sqrt(8)])
    assert np.allclose(standardizzati, [[-1 / np.sqrt(2)] * 2, [1 / np.sqrt(2)] * 2])


def test_varianze_spiegate_sono_gli_autovalori_della_correlazione():
    dati = _dati()
    risultato = esegui_pca_standardizzata(dati)
    autovalori = np.sort(np.linalg.eigvalsh(np.corrcoef(dati, rowvar=False)))[::-1]
    assert np.allclose(risultato.pca.varianza_spiegata, autovalori)
    assert risultato.pca.varianza_totale == pytest.approx(3.0)
    assert risultato.pca.varianza_spiegata.sum() == pytest.approx(3.0)


def test_cambio_di_unita_non_cambia_il_risultato():
    dati = _dati()
    in_microgrammi = dati.copy()
    in_microgrammi[:, 1] *= 1000
    a = esegui_pca_standardizzata(dati).pca
    b = esegui_pca_standardizzata(in_microgrammi).pca
    assert np.allclose(a.varianza_spiegata, b.varianza_spiegata)
    assert np.allclose(np.abs(a.punteggi), np.abs(b.punteggi))
    assert np.allclose(np.abs(a.componenti), np.abs(b.componenti))


def test_senza_standardizzazione_dominerebbe_la_variabile_piu_ampia():
    # Controllo di senso della scelta: in mg il primo minerale avrebbe quasi tutta la varianza.
    varianze = _dati().var(axis=0, ddof=1)
    assert varianze[0] / varianze.sum() > 0.9
    loadings = esegui_pca_standardizzata(_dati()).pca.componenti
    assert abs(loadings[0, 0]) < 0.9


def test_correlazioni_variabili_componenti():
    dati = _dati()
    risultato = esegui_pca_standardizzata(dati)
    correlazioni = risultato.correlazioni_variabili_componenti()
    attese = np.array([
        [np.corrcoef(dati[:, j], risultato.pca.punteggi[:, k])[0, 1] for j in range(3)]
        for k in range(3)
    ])
    assert np.allclose(correlazioni, attese)
    # Per ogni variabile la somma dei quadrati sulle componenti è 1.
    assert np.allclose((correlazioni ** 2).sum(axis=0), 1)


def test_variabile_costante_non_standardizzabile():
    dati = _dati()
    dati[:, 1] = 7.0
    with pytest.raises(VarianzaNullaError, match="1"):
        standardizza(dati)


def test_input_non_validi():
    with pytest.raises(ValueError, match="due osservazioni"):
        standardizza([[1.0, 2.0]])
    with pytest.raises(ValueError, match="non finiti"):
        standardizza([[1.0, np.nan], [2.0, 3.0]])
    with pytest.raises(ValueError, match="matrice"):
        standardizza([1.0, 2.0, 3.0])
    with pytest.raises(ValueError, match="almeno due variabili"):
        esegui_pca_standardizzata([[1.0], [2.0], [4.0]])
