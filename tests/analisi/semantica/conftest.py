"""Dati sintetici per il k-means semantico e il confronto: tre gruppi di chiavi ben separati.

Le fixture hanno nomi propri (``dati_chiavi``, ``fabbrica_chiavi``) per non
interferire con quelle del clustering gerarchico semantico.
"""

import numpy as np
import pandas as pd
import pytest

from analisi.semantica.clustering_gerarchico.caricamento import DatiEmbeddingChiavi


GRUPPI_CHIAVI = {
    "Agrumi": ["Arancia", "Bergamotto", "Limone", "Pompelmo"],
    "Pesci": ["Cernia", "Orata", "Spigola", "Trota"],
    "Formaggi": ["Brie", "Fontina", "Gorgonzola", "Taleggio"],
}


def crea_dati_chiavi(seme=3, dimensione=8, rumore=0.05, scala=1.0):
    """Ogni gruppo vicino a un asse diverso; vettori a norma ``scala`` (1 come dal caricamento)."""
    generatore = np.random.default_rng(seme)
    nomi, righe = [], []
    for asse, membri in enumerate(GRUPPI_CHIAVI.values()):
        for nome in membri:
            vettore = np.zeros(dimensione)
            vettore[asse] = 1.0
            vettore += rumore * generatore.standard_normal(dimensione)
            nomi.append(nome)
            righe.append(scala * vettore / np.linalg.norm(vettore))
    ordine = np.argsort(nomi)
    chiavi = pd.DataFrame({
        "id_chiave": [int(i) + 1 for i in ordine],
        "nome": [nomi[i] for i in ordine],
        "numero_alimenti": [3 if nomi[i] == "Orata" else 1 for i in ordine],
    })
    return DatiEmbeddingChiavi(
        chiavi=chiavi,
        vettori=np.vstack(righe)[ordine],
        modello="finto:4b",
        digest_modello="sha256:aaa",
        escluse=[{
            "id_chiave": 99, "nome": "Dolce verde", "numero_alimenti": 1,
            "motivo": "senza_descrizione",
            "descrizione_motivo": "la chiave non ha descrizione e quindi nessun embedding",
        }],
        numero_chiavi_catalogo=13,
    )


@pytest.fixture
def gruppi_chiavi():
    """Nomi delle chiavi per gruppo, in ordine alfabetico: la partizione attesa con K = 3."""
    return sorted(sorted(membri) for membri in GRUPPI_CHIAVI.values())


@pytest.fixture
def dati_chiavi():
    return crea_dati_chiavi()


@pytest.fixture
def fabbrica_chiavi():
    return crea_dati_chiavi
