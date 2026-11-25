"""Biplot PC1–PC2: le frecce dei loadings restano dentro gli assi."""

import numpy as np
import pytest

from analisi.macro.pca import grafici


pytestmark = [pytest.mark.unit, pytest.mark.regression]


def test_punte_delle_frecce_dentro_gli_assi(tmp_path, monkeypatch):
    # Un punto lontano a sinistra e frecce verso destra e verso l'alto, oltre i punti:
    # prima della correzione i limiti seguivano solo i punti e queste frecce sparivano.
    punteggi = np.array([[-8.0, 0.0], [0.5, 0.3], [-0.4, -0.6], [0.2, 0.5], [0.1, -0.2]])
    componenti = np.array([[0.6, 0.3, 0.5], [0.0, 0.9, -0.6]])
    fattore = 6.0
    limiti = {}

    def salva(figura, percorso):
        asse = figura.axes[0]
        limiti["x"], limiti["y"] = asse.get_xlim(), asse.get_ylim()
        return percorso

    monkeypatch.setattr(grafici, "_salva", salva)
    grafici.biplot(
        punteggi, componenti, [0.6, 0.3], ["A", "B", "C"], ["X"] * 5, list("abcde"),
        np.zeros(5, dtype=bool), tmp_path / "b.png", fattore_frecce=fattore,
    )
    for x, y in componenti.T * fattore:
        assert limiti["x"][0] < x < limiti["x"][1]
        assert limiti["y"][0] < y < limiti["y"][1]
