"""Funzioni proprie delle vitamine condivise da PCA, clustering gerarchico e confronto.

Le funzioni generiche (JSON, file degli errori, statistiche descrittive,
standardizzazione) stanno in ``analisi.comune`` e sono le stesse di minerali e
aminoacidi; qui restano gli adattamenti alle chiavi delle vitamine, le
etichette con l'unità per 100 g e la descrizione degli alimenti con sole tracce.
"""

from __future__ import annotations

from pathlib import Path

from analisi.comune.output import scrivi_errori as _scrivi_errori
from analisi.comune.statistiche import standardizza_colonne
from analisi.comune.statistiche import statistiche_descrittive as _statistiche_descrittive
from analisi.vitamine.caricamento import DESCRIZIONE_MOTIVI, VALORE_TRACCE, DatiVitamine


CAMPO_ESCLUSIONI = "vitamina"
"""Campo delle voci di esclusione con il nome della vitamina: dà le chiavi ``conteggio_per_vitamina``."""


def etichetta_per_100g(vitamina: str) -> str:
    """"Tiamina (mg)" → "Tiamina (mg/100 g)"; la μ greca del database diventa il simbolo µ."""
    for unita in ("mg", "μg", "µg"):
        suffisso = f" ({unita})"
        if vitamina.endswith(suffisso):
            return vitamina[: -len(suffisso)] + f" ({unita.replace('μ', 'µ')}/100 g)"
    return vitamina


def scrivi_errori(dati: DatiVitamine, percorso: Path) -> dict:
    """Scrive ``errori.json`` con le chiavi delle vitamine e restituisce i conteggi."""
    return _scrivi_errori(dati, percorso, campo=CAMPO_ESCLUSIONI, descrizioni=DESCRIZIONE_MOTIVI)


def statistiche_descrittive(dati: DatiVitamine) -> dict:
    """Statistiche per vitamina sui valori originali (mg o µg per 100 g), con mediana e tracce."""
    return _statistiche_descrittive(dati.valori, dati.variabili, dati.numero_tracce)


def descrizione_solo_tracce(dati: DatiVitamine) -> dict:
    """Gli alimenti inclusi con tutte le vitamine in tracce, per il riepilogo."""
    tabella = dati.valori.set_index("codice_alimento")
    return {
        "numero": len(dati.codici_solo_tracce),
        "nota": (
            f"alimenti inclusi con tutte le vitamine in tracce ({VALORE_TRACCE} ciascuna): "
            "hanno tutti lo stesso profilo"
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


def standardizza_variabili(dati: DatiVitamine):
    """Restituisce (valori standardizzati, medie, deviazioni standard n − 1) delle vitamine.

    Stessa standardizzazione della PCA: il clustering e la PCA lavorano sugli
    stessi valori standardizzati.
    """
    return standardizza_colonne(dati.valori, dati.variabili)
