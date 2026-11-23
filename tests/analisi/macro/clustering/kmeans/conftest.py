"""Dati sintetici condivisi dai test del k-means."""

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
    esclusi = [{
        "codice_alimento": "999999", "nome_alimento": "Escluso", "nutriente": "Lipidi (g)",
        "motivo": "valore_mancante", "descrizione_motivo": "x", "valore_originale": "-",
    }]
    return DatiMacronutrienti(
        valori=valori, esclusi=esclusi, numero_alimenti_anagrafica=numero_alimenti + 5,
        numero_alimenti_cotti=3, numero_tracce=dict.fromkeys(MACRONUTRIENTI, 0),
        esclusi_per_categoria={"Bevande alcoliche": 1},
    )


@pytest.fixture
def dati():
    return crea_dati()


@pytest.fixture
def fabbrica_dati():
    """Funzione ``crea_dati`` per i test che scelgono numero di alimenti o seme."""
    return crea_dati
