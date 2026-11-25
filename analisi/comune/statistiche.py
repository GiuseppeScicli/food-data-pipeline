"""Statistiche descrittive e parametri di standardizzazione, condivisi da minerali e aminoacidi."""

from __future__ import annotations

import numpy as np
import pandas as pd

from analisi.minerali.pca.calcolo import standardizza


def statistiche_descrittive(valori: pd.DataFrame, variabili, numero_tracce=None) -> dict:
    """Statistiche per variabile sui valori originali (prima della standardizzazione).

    ``quota_varianza_non_standardizzata`` mostra quanto ciascuna variabile
    peserebbe in una PCA o in una distanza euclidea senza standardizzazione
    (somma delle quote = 1): è il motivo per cui i dati sono standardizzati.
    ``alimenti_con_tracce`` viene da ``numero_tracce`` (variabile → numero di
    alimenti utilizzati con tracce); 0 se la variabile non vi compare.
    """
    variabili = list(variabili)
    numero_tracce = numero_tracce or {}
    matrice = valori[variabili].to_numpy(dtype=float)
    if len(matrice) == 0:
        return {}
    varianze = matrice.var(axis=0, ddof=1) if len(matrice) > 1 else np.zeros(matrice.shape[1])
    totale = float(varianze.sum())
    return {
        nome: {
            "media": float(matrice[:, j].mean()),
            "mediana": float(np.median(matrice[:, j])),
            "deviazione_standard": float(np.sqrt(varianze[j])),
            "minimo": float(matrice[:, j].min()),
            "massimo": float(matrice[:, j].max()),
            "quota_varianza_non_standardizzata": float(varianze[j] / totale) if totale > 0 else None,
            "alimenti_con_valore_zero": int((matrice[:, j] == 0).sum()),
            "alimenti_con_tracce": int(numero_tracce.get(nome, 0)),
        }
        for j, nome in enumerate(variabili)
    }


def standardizza_colonne(valori: pd.DataFrame, variabili):
    """(valori standardizzati, medie, deviazioni standard n − 1) delle colonne ``variabili``.

    Usa ``analisi.minerali.pca.calcolo.standardizza``, la stessa funzione della
    PCA: clustering e PCA lavorano sugli stessi valori standardizzati.
    """
    return standardizza(valori[list(variabili)].to_numpy(dtype=float))


def parametri_standardizzazione(variabili, medie, deviazioni) -> dict:
    """Media e deviazione standard usate per standardizzare ogni variabile."""
    return {
        variabile: {"media": float(medie[j]), "deviazione_standard": float(deviazioni[j])}
        for j, variabile in enumerate(variabili)
    }
