"""Dati sintetici per il clustering semantico: tre gruppi di chiavi ben separati."""

import numpy as np
import pandas as pd
import pytest

from analisi.semantica.clustering_gerarchico.caricamento import DatiEmbeddingChiavi


GRUPPI = {
    "Agrumi": ["Arancia", "Limone", "Pompelmo"],
    "Pesci": ["Cernia", "Orata", "Spigola", "Trota"],
    "Formaggi": ["Brie", "Fontina"],
}


def vettori_sintetici(seme=7, dimensione=6, rumore=0.05):
    """Ogni gruppo vicino a un asse diverso; restituisce (nomi, gruppo di ogni nome, matrice)."""
    generatore = np.random.default_rng(seme)
    nomi, gruppi, righe = [], [], []
    for asse, (gruppo, membri) in enumerate(GRUPPI.items()):
        for nome in membri:
            vettore = np.zeros(dimensione)
            vettore[asse] = 1.0
            vettore += rumore * generatore.standard_normal(dimensione)
            nomi.append(nome)
            gruppi.append(gruppo)
            righe.append(vettore / np.linalg.norm(vettore))
    return nomi, gruppi, np.vstack(righe)


@pytest.fixture
def gruppi_sintetici():
    """(nomi, gruppo di ogni nome, matrice dei vettori a norma 1)."""
    return vettori_sintetici()


@pytest.fixture
def dati_sintetici():
    nomi, _, vettori = vettori_sintetici()
    ordine = np.argsort(nomi)
    chiavi = pd.DataFrame({
        "id_chiave": [int(i) + 1 for i in ordine],
        "nome": [nomi[i] for i in ordine],
        "numero_alimenti": [2 if nomi[i] == "Orata" else 1 for i in ordine],
    })
    return DatiEmbeddingChiavi(
        chiavi=chiavi,
        vettori=vettori[ordine],
        modello="finto:4b",
        digest_modello="sha256:aaa",
        escluse=[{
            "id_chiave": 99, "nome": "Dolce verde", "numero_alimenti": 1,
            "motivo": "senza_descrizione",
            "descrizione_motivo": "la chiave non ha descrizione e quindi nessun embedding",
        }],
        numero_chiavi_catalogo=10,
    )
