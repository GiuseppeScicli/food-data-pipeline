"""Dati sintetici condivisi dai test del confronto."""

import numpy as np
import pandas as pd
import pytest

from analisi.macro.clustering.gerarchico.caricamento import MACRONUTRIENTI, DatiMacronutrienti


def crea_dati(numero_alimenti=30, seme=0):
    """Tre gruppi ben separati nello spazio dei macronutrienti, più rumore."""
    generatore = np.random.default_rng(seme)
    centri = np.array([[20.0, 5.0, 2.0], [5.0, 60.0, 5.0], [8.0, 2.0, 70.0]])
    righe = []
    for i in range(numero_alimenti):
        punto = centri[i % 3] + generatore.normal(0, 1.5, 3)
        righe.append({
            "codice_alimento": f"{i:06d}",
            "nome_alimento": f"Alimento {i}",
            **{n: float(abs(v)) for n, v in zip(MACRONUTRIENTI, punto)},
        })
    valori = pd.DataFrame(righe, columns=["codice_alimento", "nome_alimento", *MACRONUTRIENTI])
    return DatiMacronutrienti(
        valori=valori, esclusi=[], numero_alimenti_anagrafica=numero_alimenti,
        numero_alimenti_cotti=0, numero_tracce=dict.fromkeys(MACRONUTRIENTI, 0),
        esclusi_per_categoria={},
    )


@pytest.fixture
def dati():
    return crea_dati()
