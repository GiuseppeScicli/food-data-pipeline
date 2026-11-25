"""Dati sintetici degli aminoacidi condivisi dai test di PCA, clustering ed Excel."""

import numpy as np
import pandas as pd
import pytest

from analisi.aminoacidi.caricamento import COMPONENTI, VALORE_TRACCE, VARIABILI, DatiAminoacidi


def crea_dati(numero_alimenti=14, *, solo_tracce=2, seme=5):
    """Alimenti con profili diversi; gli ultimi ``solo_tracce`` hanno tutte le componenti in tracce."""
    rng = np.random.default_rng(seme)
    categorie = ["Carni fresche", "Legumi", "Cereali e derivati"]
    righe = []
    for i in range(numero_alimenti):
        riga = {
            "codice_alimento": f"{i:06d}",
            "nome_alimento": f"Alimento {i:02d}",
            "categoria": categorie[i % 3],
        }
        traccia = i >= numero_alimenti - solo_tracce
        for j, (variabile, componenti) in enumerate(VARIABILI.items()):
            if traccia:
                riga[variabile] = VALORE_TRACCE * len(componenti)
            else:
                riga[variabile] = float(1 + j + 2 * (i % 3 == j % 3) + rng.uniform(0, 1.5))
        righe.append(riga)
    valori = pd.DataFrame(righe, columns=["codice_alimento", "nome_alimento", "categoria", *VARIABILI])
    esclusi = [
        {"codice_alimento": "999998", "nome_alimento": "Senza corpo", "categoria": "Verdure e ortaggi",
         "aminoacido": None, "motivo": "corpoaminoacidi_assente", "descrizione_motivo": "x",
         "valore_originale": None},
        {"codice_alimento": "999999", "nome_alimento": "Senza lisina", "categoria": "Frutta",
         "aminoacido": "Lisina", "motivo": "riga_nutriente_assente", "descrizione_motivo": "x",
         "valore_originale": None},
    ]
    codici_tracce = valori["codice_alimento"].tolist()[numero_alimenti - solo_tracce:] if solo_tracce else []
    return DatiAminoacidi(
        valori=valori, esclusi=esclusi, numero_alimenti_anagrafica=numero_alimenti + 8,
        numero_alimenti_cotti=6, numero_tracce=dict.fromkeys(COMPONENTI, solo_tracce),
        numero_tracce_variabili=dict.fromkeys(VARIABILI, solo_tracce),
        codici_solo_tracce=codici_tracce, esclusi_per_categoria={"Bevande alcoliche": 12},
    )


@pytest.fixture
def dati_sintetici():
    return crea_dati
