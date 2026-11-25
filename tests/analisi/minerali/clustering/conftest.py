"""Dati sintetici dei minerali condivisi dai test di clustering, Excel e confronto."""

import numpy as np
import pandas as pd
import pytest

from analisi.minerali.pca.caricamento import MINERALI_PCA, VALORE_TRACCE, DatiPCAMinerali


def crea_dati(numero_alimenti=24, *, seme=7):
    """Tre gruppi di alimenti con profili diversi (latticini, legumi, salumi) più un estremo isolato."""
    rng = np.random.default_rng(seme)
    profili = {
        "Formaggi e latticini": [800, 0.5, 600, 120, 600],
        "Legumi": [100, 7, 400, 1200, 10],
        "Carni trasformate e conservate": [15, 1.5, 200, 300, 1800],
    }
    categorie = list(profili)
    righe = []
    for i in range(numero_alimenti):
        categoria = categorie[i % 3]
        base = np.array(profili[categoria], dtype=float)
        valori = base * rng.uniform(0.8, 1.2, size=5)
        riga = {"codice_alimento": f"{i:06d}", "nome_alimento": f"Alimento {i:02d}", "categoria": categoria}
        riga.update(dict(zip(MINERALI_PCA, map(float, valori))))
        righe.append(riga)
    righe[-1].update({"nome_alimento": "Salsa estrema", "Sodio (mg)": 9000.0, "Ferro (mg)": VALORE_TRACCE})
    valori = pd.DataFrame(righe, columns=["codice_alimento", "nome_alimento", "categoria", *MINERALI_PCA])
    esclusi = [
        {"codice_alimento": "999998", "nome_alimento": "Senza corpo", "categoria": "Fast-food",
         "minerale": None, "motivo": "corpominerale_assente", "descrizione_motivo": "x",
         "valore_originale": None},
        {"codice_alimento": "999999", "nome_alimento": "Senza sodio", "categoria": "Frutta",
         "minerale": "Sodio (mg)", "motivo": "riga_nutriente_assente", "descrizione_motivo": "x",
         "valore_originale": None},
    ]
    return DatiPCAMinerali(
        valori=valori, esclusi=esclusi, numero_alimenti_anagrafica=numero_alimenti + 8,
        numero_alimenti_cotti=6, numero_tracce={**dict.fromkeys(MINERALI_PCA, 0), "Ferro (mg)": 1},
    )


@pytest.fixture
def dati_sintetici():
    return crea_dati
