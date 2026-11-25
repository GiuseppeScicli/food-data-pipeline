"""Parti comuni dei riepiloghi delle analisi standardizzate dei macronutrienti."""

from __future__ import annotations

from collections import Counter
from pathlib import Path

from analisi.comune.output import scrivi_errori as _scrivi_errori
from analisi.comune.statistiche import parametri_standardizzazione
from analisi.comune.statistiche import statistiche_descrittive as _statistiche_descrittive
from analisi.macro.standardizzato.caricamento import (
    CAMPO_ESCLUSIONI,
    DESCRIZIONE_MOTIVI,
    METODO_STANDARDIZZAZIONE,
    UNITA,
    VALORE_TRACCE,
    DatiMacroStandardizzati,
)


NOTA_STANDARDIZZATI = (
    "Valori in g per 100 g standardizzati (media 0, deviazione standard 1): "
    "proteine, lipidi e carboidrati pesano allo stesso modo."
)
NOTA_3D = (
    "Valori standardizzati (z: media 0, deviazione standard 1, dai g per 100 g di parte edibile); "
    "stessa scala sui tre assi."
)


def scrivi_errori(dati: DatiMacroStandardizzati, percorso: Path) -> dict:
    """Scrive ``errori.json`` (chiavi ``conteggio_per_nutriente``) e restituisce i conteggi."""
    return _scrivi_errori(dati, percorso, campo=CAMPO_ESCLUSIONI, descrizioni=DESCRIZIONE_MOTIVI)


def statistiche_descrittive(dati: DatiMacroStandardizzati) -> dict:
    """Statistiche per nutriente sui grammi, con la quota che avrebbe senza standardizzazione."""
    return _statistiche_descrittive(dati.valori, dati.variabili, dati.numero_tracce)


def riepilogo_dati(dati: DatiMacroStandardizzati, conteggi: dict) -> dict:
    """Chiavi del riepilogo su dati, alimenti, esclusioni e standardizzazione, uguali in tutte le analisi."""
    originali = dati.originali
    return {
        "standardizzato": True,
        "metodo_standardizzazione": METODO_STANDARDIZZAZIONE,
        "unita": f"{UNITA} (prima della standardizzazione)",
        "nutrienti": dati.variabili,
        "valore_tracce": VALORE_TRACCE,
        "imputazione": "nessuna: alimenti con un valore problematico esclusi",
        "numero_alimenti_anagrafica": originali.numero_alimenti_anagrafica,
        "numero_alimenti_cotti_esclusi": originali.numero_alimenti_cotti,
        "numero_alimenti_non_cotti": originali.numero_alimenti_anagrafica - originali.numero_alimenti_cotti,
        "categorie_escluse": list(originali.esclusi_per_categoria),
        "numero_alimenti_esclusi_per_categoria": originali.esclusi_per_categoria,
        "numero_alimenti_esclusi_per_dati": len(dati.codici_esclusi),
        "numero_alimenti_utilizzati": len(dati.codici),
        "esclusi_per_motivo": conteggi["conteggio_per_motivo"],
        "alimenti_esclusi_per_motivo": conteggi["alimenti_per_motivo"],
        "alimenti_utilizzati_per_categoria": dict(sorted(Counter(dati.categorie).items())),
        "statistiche_descrittive": statistiche_descrittive(dati),
        "standardizzazione": parametri_standardizzazione(
            dati.variabili, dati.medie, dati.deviazioni_standard
        ),
    }
