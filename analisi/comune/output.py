"""Scrittura dei file JSON e del riepilogo delle esclusioni, condivisa da minerali e aminoacidi.

Le chiavi dei JSON restano quelle di ciascuna analisi: ``campo`` è il nome del
campo che, nelle voci di ``dati.esclusi``, indica la variabile problematica
(``"minerale"`` o ``"aminoacido"``) e dà il nome a ``conteggio_per_<campo>``.
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path


def scrivi_json(percorso, contenuto: dict) -> None:
    """Scrive ``contenuto`` in UTF-8 leggibile, creando le cartelle mancanti."""
    percorso = Path(percorso)
    percorso.parent.mkdir(parents=True, exist_ok=True)
    with percorso.open("w", encoding="utf-8") as file_json:
        json.dump(contenuto, file_json, ensure_ascii=False, indent=2)


def riepilogo_esclusioni(esclusi, campo: str) -> dict:
    """Valori problematici per motivo, alimenti esclusi per motivo, valori problematici per variabile."""
    per_motivo = dict(Counter(v["motivo"] for v in esclusi))
    return {
        "conteggio_per_motivo": per_motivo,
        "alimenti_per_motivo": {
            motivo: len({v["codice_alimento"] for v in esclusi if v["motivo"] == motivo})
            for motivo in per_motivo
        },
        f"conteggio_per_{campo}": dict(Counter(v[campo] for v in esclusi if v[campo])),
    }


def scrivi_errori(dati, percorso, *, campo: str, descrizioni: dict) -> dict:
    """Scrive ``errori.json`` e restituisce i conteggi di ``riepilogo_esclusioni``.

    ``dati`` deve avere ``esclusi`` (una voce per valore problematico) e ``codici_esclusi``.
    """
    conteggi = riepilogo_esclusioni(dati.esclusi, campo)
    scrivi_json(
        percorso,
        {
            "numero_alimenti_esclusi": len(dati.codici_esclusi),
            "numero_valori_problematici": len(dati.esclusi),
            **conteggi,
            "descrizione_motivi": descrizioni,
            "esclusi": dati.esclusi,
        },
    )
    return conteggi


def percorsi_leggibili(percorsi: dict) -> dict:
    """Percorsi di output come stringhe, anche quelli raggruppati in un dizionario."""
    return {
        nome: str(p) if isinstance(p, Path) else {k: str(v) for k, v in p.items()}
        for nome, p in percorsi.items()
    }
