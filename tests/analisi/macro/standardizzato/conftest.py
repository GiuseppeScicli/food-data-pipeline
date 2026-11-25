"""Dati sintetici dei macronutrienti standardizzati condivisi dai test.

I due gruppi differiscono solo per le proteine (2 g contro 25 g), mentre i
carboidrati sono sparsi su 0–80 g in entrambi: in grammi la dispersione dei
carboidrati domina le distanze, sui valori standardizzati prevalgono le proteine.
"""

import numpy as np
import pandas as pd
import pytest

from analisi.macro.clustering.gerarchico.caricamento import MACRONUTRIENTI, DatiMacronutrienti
from analisi.macro.standardizzato.caricamento import standardizza_dati


def crea_dati(numero_alimenti=30, *, seme=3):
    generatore = np.random.default_rng(seme)
    righe = []
    categorie = {}
    for i in range(numero_alimenti):
        legume = i % 2 == 1
        codice = f"{i:06d}"
        righe.append({
            "codice_alimento": codice,
            "nome_alimento": f"{'Legume' if legume else 'Cereale'} {i:02d}",
            "Proteine (g)": (25.0 if legume else 2.0) + float(generatore.normal(0, 0.5)),
            "Lipidi (g)": 1.0 + float(generatore.uniform(0, 0.5)),
            "Carboidrati disponibili (g)": float(generatore.uniform(0, 80)),
        })
        categorie[codice] = "Legumi" if legume else "Cereali e derivati"
    valori = pd.DataFrame(righe, columns=["codice_alimento", "nome_alimento", *MACRONUTRIENTI])
    esclusi = [{
        "codice_alimento": "999999", "nome_alimento": "Escluso", "nutriente": "Lipidi (g)",
        "motivo": "valore_mancante", "descrizione_motivo": "x", "valore_originale": "-",
    }]
    originali = DatiMacronutrienti(
        valori=valori, esclusi=esclusi, numero_alimenti_anagrafica=numero_alimenti + 5,
        numero_alimenti_cotti=3, numero_tracce={**dict.fromkeys(MACRONUTRIENTI, 0), "Lipidi (g)": 1},
        esclusi_per_categoria={"Bevande alcoliche": 1},
    )
    return standardizza_dati(originali, categorie)


@pytest.fixture
def dati():
    return crea_dati()


@pytest.fixture
def fabbrica_dati():
    return crea_dati
