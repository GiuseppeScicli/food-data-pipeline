"""Standardizzazione e PCA sulla matrice di correlazione dei minerali.

Le scelte sono documentate in docs/analisi_minerali/pca/02_metodo.md.

- Standardizzazione: ogni minerale è centrato sulla media e diviso per la sua
  deviazione standard con denominatore n − 1, lo stesso delle varianze di
  scikit-learn. Così ogni variabile standardizzata ha varianza 1 e la PCA
  equivale a quella sulla matrice di correlazione.
- PCA: ``esegui_pca`` della PCA dei macronutrienti (tutte le componenti,
  controllo che la somma delle varianze spiegate coincida con la varianza
  totale). In più si verifica che la varianza totale sia uguale al numero di
  variabili, come deve essere per dati standardizzati.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from analisi.macro.pca.calcolo import (
    QUOTA_FRECCE,
    QUOTA_VICINANZA,
    TOLLERANZA_RELATIVA_VARIANZA,
    RisultatoPCA,
    ScomposizioneVarianzaPCAError,
    esegui_pca,
    fattore_scala_frecce,
    gruppi_estremi,
)


__all__ = [
    "QUOTA_FRECCE",
    "QUOTA_VICINANZA",
    "RisultatoPCAStandardizzata",
    "ScomposizioneVarianzaPCAError",
    "VarianzaNullaError",
    "esegui_pca_standardizzata",
    "fattore_scala_frecce",
    "gruppi_estremi",
    "standardizza",
]


class VarianzaNullaError(ValueError):
    """Una variabile ha varianza nulla: non si può standardizzare."""


@dataclass
class RisultatoPCAStandardizzata:
    """Esito della PCA sui dati standardizzati, con i parametri della standardizzazione."""

    pca: RisultatoPCA
    medie: np.ndarray
    """Media di ogni variabile nelle unità originali."""
    deviazioni_standard: np.ndarray
    """Deviazione standard (n − 1) di ogni variabile nelle unità originali."""

    def correlazioni_variabili_componenti(self) -> np.ndarray:
        """Correlazione tra ogni variabile e ogni componente: loading × √(varianza spiegata).

        Righe = componenti, colonne = variabili, come ``pca.componenti``.
        """
        return self.pca.componenti * np.sqrt(self.pca.varianza_spiegata)[:, None]


def standardizza(valori) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Restituisce (valori standardizzati, medie, deviazioni standard con n − 1)."""
    try:
        matrice = np.asarray(valori, dtype=float)
    except (TypeError, ValueError) as errore:
        raise ValueError("valori deve contenere dati numerici.") from errore
    if matrice.ndim != 2:
        raise ValueError("valori deve essere una matrice osservazioni × variabili.")
    if matrice.shape[0] < 2:
        raise ValueError("Servono almeno due osservazioni per standardizzare.")
    if not np.isfinite(matrice).all():
        raise ValueError("valori contiene dati non finiti.")
    medie = matrice.mean(axis=0)
    deviazioni = matrice.std(axis=0, ddof=1)
    nulle = np.flatnonzero(deviazioni <= 0)
    if nulle.size:
        raise VarianzaNullaError(
            "Varianza nulla nelle colonne " + ", ".join(map(str, nulle.tolist()))
            + ": impossibile standardizzare."
        )
    return (matrice - medie) / deviazioni, medie, deviazioni


def esegui_pca_standardizzata(valori) -> RisultatoPCAStandardizzata:
    """Standardizza le variabili ed esegue la PCA con tutte le componenti."""
    standardizzati, medie, deviazioni = standardizza(valori)
    risultato = esegui_pca(standardizzati)
    numero_variabili = standardizzati.shape[1]
    if abs(risultato.varianza_totale - numero_variabili) > TOLLERANZA_RELATIVA_VARIANZA * numero_variabili:
        raise ScomposizioneVarianzaPCAError(
            f"Varianza totale {risultato.varianza_totale!r} dei dati standardizzati "
            f"diversa dal numero di variabili {numero_variabili}."
        )
    return RisultatoPCAStandardizzata(pca=risultato, medie=medie, deviazioni_standard=deviazioni)
