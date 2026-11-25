"""Funzioni condivise da PCA e clustering gerarchico degli aminoacidi: JSON, esclusioni, tracce."""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

from analisi.aminoacidi.caricamento import DESCRIZIONE_MOTIVI, VALORE_TRACCE, DatiAminoacidi
from analisi.minerali.pca.calcolo import standardizza


def scrivi_json(percorso: Path, contenuto: dict) -> None:
    percorso = Path(percorso)
    percorso.parent.mkdir(parents=True, exist_ok=True)
    with percorso.open("w", encoding="utf-8") as file_json:
        json.dump(contenuto, file_json, ensure_ascii=False, indent=2)


def riepilogo_esclusioni(dati: DatiAminoacidi) -> dict:
    """Valori problematici per motivo, alimenti esclusi per motivo, valori problematici per aminoacido."""
    per_motivo = dict(Counter(v["motivo"] for v in dati.esclusi))
    return {
        "conteggio_per_motivo": per_motivo,
        "alimenti_per_motivo": {
            motivo: len({v["codice_alimento"] for v in dati.esclusi if v["motivo"] == motivo})
            for motivo in per_motivo
        },
        "conteggio_per_aminoacido": dict(
            Counter(v["aminoacido"] for v in dati.esclusi if v["aminoacido"])
        ),
    }


def scrivi_errori(dati: DatiAminoacidi, percorso: Path) -> dict:
    """Scrive ``errori.json`` e restituisce i conteggi di ``riepilogo_esclusioni``."""
    conteggi = riepilogo_esclusioni(dati)
    scrivi_json(
        percorso,
        {
            "numero_alimenti_esclusi": len(dati.codici_esclusi),
            "numero_valori_problematici": len(dati.esclusi),
            **conteggi,
            "descrizione_motivi": DESCRIZIONE_MOTIVI,
            "esclusi": dati.esclusi,
        },
    )
    return conteggi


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

    Stessa standardizzazione della PCA (``analisi.minerali.pca.calcolo.standardizza``):
    il clustering e la PCA lavorano sugli stessi valori standardizzati.
    """
    return standardizza(dati.valori[dati.variabili].to_numpy(dtype=float))


def parametri_standardizzazione(variabili, medie, deviazioni) -> dict:
    return {
        variabile: {"media": float(medie[j]), "deviazione_standard": float(deviazioni[j])}
        for j, variabile in enumerate(variabili)
    }
