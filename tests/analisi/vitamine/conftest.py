"""Dati sintetici delle vitamine condivisi dai test di PCA, clustering ed Excel."""

import numpy as np
import pandas as pd
import pytest

from analisi.vitamine.caricamento import VALORE_TRACCE, VITAMINE, DatiVitamine


def crea_dati(numero_alimenti=14, *, solo_tracce=2, seme=5):
    """Alimenti con profili diversi; gli ultimi ``solo_tracce`` hanno tutte le vitamine in tracce.

    Le scale imitano quelle reali: decimi di mg per le vitamine B, centinaia di
    µg per la Vitamina A RE, decine di mg per la Vitamina C.
    """
    rng = np.random.default_rng(seme)
    scale = [0.1, 0.1, 1.0, 100.0, 10.0]
    categorie = ["Verdure e ortaggi", "Frattaglie", "Cereali e derivati"]
    righe = []
    for i in range(numero_alimenti):
        riga = {
            "codice_alimento": f"{i:06d}",
            "nome_alimento": f"Alimento {i:02d}",
            "categoria": categorie[i % 3],
        }
        traccia = i >= numero_alimenti - solo_tracce
        for j, vitamina in enumerate(VITAMINE):
            if traccia:
                riga[vitamina] = VALORE_TRACCE
            else:
                riga[vitamina] = scale[j] * float(1 + 2 * (i % 3 == j % 3) + rng.uniform(0, 1.5))
        righe.append(riga)
    valori = pd.DataFrame(righe, columns=["codice_alimento", "nome_alimento", "categoria", *VITAMINE])
    esclusi = [
        {"codice_alimento": "999998", "nome_alimento": "Senza corpo", "categoria": "Dolci",
         "vitamina": None, "motivo": "corpovitamine_assente", "descrizione_motivo": "x",
         "valore_originale": None},
        {"codice_alimento": "999999", "nome_alimento": "Senza niacina", "categoria": "Frutta",
         "vitamina": "Niacina (mg)", "motivo": "riga_nutriente_assente", "descrizione_motivo": "x",
         "valore_originale": None},
    ]
    codici_tracce = valori["codice_alimento"].tolist()[numero_alimenti - solo_tracce:] if solo_tracce else []
    return DatiVitamine(
        valori=valori, esclusi=esclusi, numero_alimenti_anagrafica=numero_alimenti + 8,
        numero_alimenti_cotti=6, numero_tracce=dict.fromkeys(VITAMINE, solo_tracce),
        codici_solo_tracce=codici_tracce,
    )


@pytest.fixture
def dati_sintetici():
    return crea_dati
