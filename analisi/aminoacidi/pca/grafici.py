"""Grafici della PCA degli aminoacidi: riusa quelli della PCA dei macronutrienti.

Cambiano solo titoli e note, perché qui i valori sono in g per 100 g di
proteine e standardizzati. Nessun alimento ha valori imputati, quindi i grafici
non mostrano il simbolo dell'imputazione.
"""

from __future__ import annotations

import numpy as np

from analisi.macro.pca.grafici import biplot, grafico_varianza_spiegata
from analisi.macro.pca.grafici_interattivi import biplot_3d


TITOLO_BIPLOT = "PCA degli aminoacidi essenziali (standardizzati): biplot PC1–PC2"
TITOLO_BIPLOT_3D = "PCA degli aminoacidi essenziali (standardizzati): biplot 3D PC1–PC2–PC3"
TITOLO_VARIANZA = "PCA degli aminoacidi essenziali: varianza spiegata al variare del numero di componenti"
NOTA_BIPLOT = (
    "PCA su valori in g per 100 g di proteine standardizzati (media 0, deviazione standard 1)."
)
NOTA_BIPLOT_3D = (
    "PCA su valori in g per 100 g di proteine standardizzati (media 0, deviazione standard 1); "
    "al passaggio del mouse i valori originali. Stessa scala sui tre assi."
)

__all__ = ["biplot_aminoacidi", "biplot_3d_aminoacidi", "grafico_varianza_aminoacidi"]


def biplot_aminoacidi(punteggi, componenti, rapporto_varianza, variabili, categorie, nomi,
                      percorso, *, fattore_frecce, gruppi_etichette=()):
    """Biplot PC1–PC2; restituisce (percorso, etichettato per gruppo)."""
    return biplot(
        punteggi, componenti, rapporto_varianza, variabili, categorie, nomi,
        np.zeros(len(nomi), dtype=bool), percorso, fattore_frecce=fattore_frecce,
        gruppi_etichette=gruppi_etichette, titolo=TITOLO_BIPLOT, nota_valori=NOTA_BIPLOT,
    )


def biplot_3d_aminoacidi(punteggi, componenti, rapporto_varianza, variabili, categorie, nomi,
                         valori_originali, percorso, *, fattore_frecce):
    """Biplot 3D interattivo PC1–PC2–PC3; restituisce (figura, percorso)."""
    return biplot_3d(
        punteggi, componenti, rapporto_varianza, variabili, categorie, nomi, valori_originali,
        np.zeros(len(nomi), dtype=bool), percorso, fattore_frecce=fattore_frecce,
        titolo=TITOLO_BIPLOT_3D, nota_valori=NOTA_BIPLOT_3D,
    )


def grafico_varianza_aminoacidi(rapporto_varianza, percorso):
    return grafico_varianza_spiegata(rapporto_varianza, percorso, titolo=TITOLO_VARIANZA)
