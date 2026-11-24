"""Lettura, verifica e aggiornamento del CSV delle chiavi degli alimenti.

Il CSV ``data/chiavi/chiavi_specifiche_crea_raggruppate.csv`` è la fonte delle
chiavi: una riga per ``chiave_specifica``, con le colonne ``chiave``, ``forma``,
``codici_alimento`` e ``categorie`` scritte come liste JSON. È separato da
virgole e codificato in UTF-8 con BOM.

Le righe già presenti vengono riscritte con il testo originale: aggiungere
chiavi nuove non modifica le righe esistenti.
"""

import csv
import json
import os
import shutil
import tempfile
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path


COLONNE_CSV = ("chiave_specifica", "chiave", "forma", "codici_alimento", "categorie")
COLONNE_LISTA = ("chiave", "forma", "codici_alimento", "categorie")
# Separatore usato per mostrare più chiavi in una sola cella e per leggerle
# quando vengono inserite a mano nell'Excel.
SEPARATORE_CHIAVI = ", "


class ErroreChiavi(Exception):
    """Errore grave nei dati delle chiavi: l'operazione va interrotta."""


@dataclass(frozen=True)
class Alimento:
    codice_alimento: str
    nome_alimento: str
    categoria: str


def leggi_csv(percorso):
    """Restituisce le righe del CSV come dizionari di stringhe, senza modificarle.

    Ogni lista JSON viene comunque decodificata per verificare che sia valida.
    """
    percorso = Path(percorso)
    with percorso.open(encoding="utf-8-sig", newline="") as file:
        lettore = csv.reader(file)
        intestazione = next(lettore, None)
        if intestazione is None or tuple(intestazione) != COLONNE_CSV:
            raise ErroreChiavi(
                f"Intestazione di {percorso.name} non valida: attesa "
                f"{','.join(COLONNE_CSV)}, trovata {intestazione}. "
                "Il file deve essere separato da virgole (non da punto e virgola)."
            )
        righe = []
        for numero, valori in enumerate(lettore, start=2):
            if not any(valori):
                continue
            if len(valori) != len(COLONNE_CSV):
                raise ErroreChiavi(
                    f"{percorso.name}, riga {numero}: attese {len(COLONNE_CSV)} colonne, "
                    f"trovate {len(valori)}."
                )
            riga = dict(zip(COLONNE_CSV, valori))
            for colonna in COLONNE_LISTA:
                lista_json(riga, colonna, numero)
            righe.append(riga)
    return righe


def lista_json(riga, colonna, numero=None):
    try:
        valore = json.loads(riga[colonna])
    except json.JSONDecodeError:
        valore = None
    if not isinstance(valore, list) or not all(isinstance(voce, str) for voce in valore):
        dove = f"riga {numero}, " if numero is not None else ""
        raise ErroreChiavi(
            f"{dove}colonna {colonna}: atteso un elenco JSON di testi, trovato {riga[colonna]!r}."
        )
    return valore


def chiavi_per_codice(righe):
    """Restituisce ``{codice_alimento: [chiavi]}``; un codice ripetuto è un errore."""
    chiavi = {}
    for riga in righe:
        lista_chiavi = lista_json(riga, "chiave")
        if not lista_chiavi:
            raise ErroreChiavi(f"La riga {riga['chiave_specifica']!r} non ha alcuna chiave.")
        for codice in lista_json(riga, "codici_alimento"):
            if codice in chiavi:
                raise ErroreChiavi(f"Il codice {codice} compare in più righe del CSV.")
            chiavi[codice] = lista_chiavi
    return chiavi


def verifica_codici(chiavi, codici_db):
    """Interrompe se il CSV contiene codici assenti dall'anagrafica."""
    mancanti = sorted(set(chiavi) - set(codici_db))
    if mancanti:
        raise ErroreChiavi(
            f"{len(mancanti)} codici del CSV non sono nel database: {', '.join(mancanti)}."
        )


def testo_chiave(chiavi):
    return SEPARATORE_CHIAVI.join(chiavi)


def separa_chiavi(testo):
    """Trasforma il testo di una cella (es. "Limone, Succo") nell'elenco di chiavi."""
    return [parte.strip() for parte in str(testo).split(",") if parte.strip()]


def nuove_righe(chiavi_inserite, alimenti, chiavi_esistenti):
    """Righe CSV per le chiavi inserite a mano, una per alimento.

    ``chiave_specifica`` è il nome dell'alimento, ``forma`` è vuota e
    ``categorie`` è la categoria dell'anagrafica. Tutti i controlli avvengono
    prima di restituire qualcosa: se uno fallisce non viene prodotta alcuna riga.
    """
    per_codice = {alimento.codice_alimento: alimento for alimento in alimenti}
    errori, righe = [], []
    for codice, testo in sorted(chiavi_inserite.items()):
        chiavi = separa_chiavi(testo)
        if codice not in per_codice:
            errori.append(f"{codice}: codice non presente nel database")
        elif codice in chiavi_esistenti:
            errori.append(f"{codice}: ha già una chiave nel CSV")
        elif not chiavi:
            errori.append(f"{codice}: chiave vuota")
        else:
            alimento = per_codice[codice]
            righe.append({
                "chiave_specifica": alimento.nome_alimento,
                "chiave": scrivi_lista(chiavi),
                "forma": "[]",
                "codici_alimento": scrivi_lista([codice]),
                "categorie": scrivi_lista([alimento.categoria]),
            })
    if errori:
        raise ErroreChiavi("Chiavi inserite non importabili: " + "; ".join(errori) + ".")
    return righe


def scrivi_lista(valori):
    return json.dumps(list(valori), ensure_ascii=False)


def backup_csv(percorso, adesso=None):
    """Copia il CSV accanto all'originale, con data e ora nel nome."""
    percorso = Path(percorso)
    adesso = adesso or datetime.now()
    copia = percorso.with_name(f"{percorso.stem}_backup_{adesso:%Y%m%d_%H%M%S}{percorso.suffix}")
    if copia.exists():
        raise ErroreChiavi(f"Il backup {copia.name} esiste già.")
    shutil.copy2(percorso, copia)
    return copia


def scrivi_csv(righe, percorso):
    """Scrive il CSV sostituendo il file solo a scrittura completata."""
    percorso = Path(percorso)
    descrittore, temporaneo = tempfile.mkstemp(
        suffix=".csv", prefix=f".{percorso.stem}_", dir=percorso.parent
    )
    try:
        with os.fdopen(descrittore, "w", encoding="utf-8-sig", newline="") as file:
            scrittore = csv.writer(file, lineterminator="\r\n")
            scrittore.writerow(COLONNE_CSV)
            for riga in righe:
                scrittore.writerow([riga[colonna] for colonna in COLONNE_CSV])
        os.replace(temporaneo, percorso)
    except BaseException:
        Path(temporaneo).unlink(missing_ok=True)
        raise
