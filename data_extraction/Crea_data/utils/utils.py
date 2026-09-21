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


def codice_da_link(link):
    """Ricava l'ultimo segmento non vuoto di un URL."""
    return link.rstrip("/").split("/")[-1]


def carica_link_per_codice(percorso):
    """Carica una lista JSON di URL e la indicizza per codice alimento."""
    percorso = Path(percorso)
    with percorso.open(encoding="utf-8") as file:
        links = json.load(file)

    if not isinstance(links, list):
        raise ValueError(f"Lista link non valida: {percorso}")

    link_per_codice = {}
    for link in links:
        if not isinstance(link, str) or not link.strip():
            raise ValueError(f"Link non valido in: {percorso}")
        codice = codice_da_link(link)
        if not codice or codice in link_per_codice:
            raise ValueError(
                f"Codice alimento assente o duplicato in: {percorso}"
            )
        link_per_codice[codice] = link
    return link_per_codice


def ricostruisci_percorso_relativo(percorso, radice, destinazione):
    """Ricostruisce sotto ``destinazione`` un percorso relativo a ``radice``."""
    percorso = Path(percorso)
    radice = Path(radice)
    destinazione = Path(destinazione)
    try:
        relativo = percorso.relative_to(radice)
    except ValueError as errore:
        raise ValueError(
            f"Percorso esterno alla radice {radice}: {percorso}"
        ) from errore
    return destinazione / relativo
