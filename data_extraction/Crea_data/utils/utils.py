"""Utilità condivise dagli importatori dei dati alimentari CREA.

Questo modulo contiene soltanto operazioni generiche con la stessa semantica
nei diversi stadi della pipeline. Le regole di validazione e la gestione degli
errori restano nei rispettivi importatori, dove il contesto è più chiaro.
"""

import json
from pathlib import Path


def normalizza_spazi(testo):
    """Restituisce il testo con whitespace consecutivo ridotto a uno spazio.

    La conversione esplicita in stringa consente di usare la funzione anche con
    valori provenienti da attributi HTML o strutture dati non strettamente
    testuali, mantenendo un risultato deterministico.
    """
    return " ".join(str(testo).split())


def salva_json(dati, percorso):
    """Scrive dati JSON leggibili in UTF-8 e restituisce il percorso usato.

    La directory padre viene creata qui per applicare lo stesso comportamento
    in ogni fase della pipeline. La funzione non rende atomica la scrittura:
    conserva intenzionalmente la semantica degli importatori esistenti.
    """
    percorso = Path(percorso)
    percorso.parent.mkdir(parents=True, exist_ok=True)

    with percorso.open("w", encoding="utf-8") as file:
        json.dump(dati, file, ensure_ascii=False, indent=2)

    return percorso
