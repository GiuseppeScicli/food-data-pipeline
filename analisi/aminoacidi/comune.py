"""Funzioni proprie degli aminoacidi condivise da PCA, clustering gerarchico e confronto.

Le funzioni generiche (JSON, file degli errori, statistiche descrittive,
standardizzazione) stanno in ``analisi.comune`` e sono le stesse dei minerali;
qui restano solo gli adattamenti alle chiavi degli aminoacidi e la descrizione
degli alimenti con sole tracce.
"""

from __future__ import annotations

from pathlib import Path

from analisi.aminoacidi.caricamento import DESCRIZIONE_MOTIVI, VALORE_TRACCE, DatiAminoacidi
from analisi.comune.output import scrivi_errori as _scrivi_errori
from analisi.comune.statistiche import standardizza_colonne
from analisi.comune.statistiche import statistiche_descrittive as _statistiche_descrittive


CAMPO_ESCLUSIONI = "aminoacido"
"""Campo delle voci di esclusione con il nome dell'aminoacido: dà le chiavi ``conteggio_per_aminoacido``."""


def scrivi_errori(dati: DatiAminoacidi, percorso: Path) -> dict:
    """Scrive ``errori.json`` con le chiavi degli aminoacidi e restituisce i conteggi."""
    return _scrivi_errori(dati, percorso, campo=CAMPO_ESCLUSIONI, descrizioni=DESCRIZIONE_MOTIVI)


def statistiche_descrittive(dati: DatiAminoacidi) -> dict:
    """Statistiche per variabile sui valori originali (g per 100 g di proteine), con mediana e tracce.

    Le tracce sono contate per variabile: per una somma conta l'alimento con
    almeno una componente in tracce (``numero_tracce_variabili``).
    """
    return _statistiche_descrittive(dati.valori, dati.variabili, dati.numero_tracce_variabili)


def descrizione_solo_tracce(dati: DatiAminoacidi) -> dict:
    """Gli alimenti inclusi con tutte le componenti in tracce, per il riepilogo."""
    tabella = dati.valori.set_index("codice_alimento")
    return {
        "numero": len(dati.codici_solo_tracce),
        "nota": (
            f"alimenti inclusi con tutte le componenti in tracce ({VALORE_TRACCE} ciascuna, "
            f"{2 * VALORE_TRACCE:g} nelle somme di due componenti): hanno tutti lo stesso profilo"
        ),
        "alimenti": [
            {
                "codice_alimento": codice,
                "nome_alimento": str(tabella.at[codice, "nome_alimento"]),
                "categoria": str(tabella.at[codice, "categoria"]),
            }
            for codice in dati.codici_solo_tracce
        ],
    }


def standardizza_variabili(dati: DatiAminoacidi):
    """Restituisce (valori standardizzati, medie, deviazioni standard n − 1) delle variabili.

    Stessa standardizzazione della PCA: il clustering e la PCA lavorano sugli
    stessi valori standardizzati.
    """
    return standardizza_colonne(dati.valori, dati.variabili)
