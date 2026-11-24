"""Conta gli alimenti associati a ogni chiave di ``data/chiavi/chiavi_alimenti.xlsx``.

L'Excel è compilato a mano: ogni alimento ha una sola chiave, una chiave può
essere condivisa da più alimenti. Prima di scrivere il conteggio l'Excel viene
confrontato con ``anagrafica_alimenti`` (letta in una transazione di sola
lettura): codici e nomi devono coincidere esattamente, senza normalizzazioni.
Se c'è anche una sola discrepanza l'esecuzione si interrompe con l'elenco
completo degli errori e il JSON non viene scritto né modificato.

Uso: ``python -m chiavi.conteggio_chiavi``
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
from collections import Counter
from pathlib import Path

from openpyxl import load_workbook
from sqlalchemy import text

from data_extraction.project_path import DATA_DIR


CHIAVI_DIR = DATA_DIR / "chiavi"
EXCEL_CHIAVI = CHIAVI_DIR / "chiavi_alimenti.xlsx"
JSON_CONTEGGIO = CHIAVI_DIR / "conteggio_chiavi.json"

COLONNE_OBBLIGATORIE = ("codice_alimento", "nome_alimento", "chiave")
QUERY_ANAGRAFICA = text(
    "SELECT codice_alimento, nome_alimento FROM anagrafica_alimenti"
)


class DiscrepanzaChiaviError(Exception):
    """L'Excel delle chiavi non è coerente: contiene l'elenco degli errori."""

    def __init__(self, errori):
        self.errori = list(errori)
        righe = "\n".join(f"- {errore}" for errore in self.errori)
        super().__init__(
            f"Trovate {len(self.errori)} discrepanze, JSON non scritto:\n{righe}"
        )


def _testo(valore):
    """Valore di cella come stringa, ``None`` se vuoto. Non tocca gli spazi."""
    if valore is None:
        return None
    testo = valore if isinstance(valore, str) else str(valore)
    return testo if testo.strip() else None


def leggi_excel(percorso=EXCEL_CHIAVI):
    """Restituisce le righe dell'Excel come dizionari con numero di riga.

    Usa il primo foglio; le righe completamente vuote sono ignorate.
    """
    libro = load_workbook(percorso, read_only=True, data_only=True)
    try:
        foglio = libro.worksheets[0]
        righe = foglio.iter_rows(values_only=True)
        intestazione = [_testo(cella) for cella in next(righe, ())]
        mancanti = [c for c in COLONNE_OBBLIGATORIE if c not in intestazione]
        if mancanti:
            raise DiscrepanzaChiaviError(
                [f"colonne mancanti nell'Excel: {', '.join(mancanti)}"]
            )
        indici = {c: intestazione.index(c) for c in COLONNE_OBBLIGATORIE}
        risultato = []
        for numero, riga in enumerate(righe, start=2):
            if all(_testo(cella) is None for cella in riga):
                continue
            valori = {
                colonna: _testo(riga[indice]) if indice < len(riga) else None
                for colonna, indice in indici.items()
            }
            valori["riga"] = numero
            risultato.append(valori)
        return risultato
    finally:
        libro.close()


def leggi_anagrafica(motore=None):
    """Restituisce ``{codice_alimento: nome_alimento}`` dal database."""
    if motore is None:
        from app.core.database import engine as motore

    with motore.connect() as connessione:
        if motore.dialect.name == "postgresql":
            connessione.execute(text("SET TRANSACTION READ ONLY"))
        righe = connessione.execute(QUERY_ANAGRAFICA).all()
        connessione.rollback()
    return {codice: nome for codice, nome in righe}


def verifica(righe_excel, anagrafica):
    """Restituisce l'elenco delle discrepanze (vuoto se tutto coincide)."""
    errori = []
    visti = {}
    for riga in righe_excel:
        numero, codice = riga["riga"], riga["codice_alimento"]
        nome, chiave = riga["nome_alimento"], riga["chiave"]
        if codice is None:
            errori.append(f"riga {numero}: codice_alimento vuoto")
            continue
        if codice in visti:
            errori.append(
                f"riga {numero}: codice {codice} duplicato (già alla riga {visti[codice]})"
            )
            continue
        visti[codice] = numero
        if chiave is None:
            errori.append(f"riga {numero}: codice {codice} senza chiave")
        elif chiave != chiave.strip():
            errori.append(f"riga {numero}: chiave {chiave!r} con spazi all'inizio o alla fine")
        if codice not in anagrafica:
            errori.append(f"riga {numero}: codice {codice} non presente nel database")
        elif nome != anagrafica[codice]:
            errori.append(
                f"riga {numero}: codice {codice} nome diverso: "
                f"Excel {nome!r}, database {anagrafica[codice]!r}"
            )
    for codice in sorted(set(anagrafica) - set(visti)):
        errori.append(
            f"codice {codice} ({anagrafica[codice]!r}) presente nel database ma non nell'Excel"
        )
    errori.extend(chiavi_quasi_uguali(riga["chiave"] for riga in righe_excel))
    return errori


def forma_normalizzata(chiave):
    """Chiave senza differenze di maiuscole e spazi, per scovare refusi."""
    return " ".join(chiave.split()).casefold()


def chiavi_quasi_uguali(chiavi):
    """Errori per le chiavi distinte che differiscono solo per maiuscole o spazi."""
    gruppi = {}
    for chiave in set(chiavi):
        if chiave is not None:
            gruppi.setdefault(forma_normalizzata(chiave), set()).add(chiave)
    return [
        "chiavi che differiscono solo per maiuscole o spazi: "
        + ", ".join(repr(chiave) for chiave in sorted(gruppo))
        for _, gruppo in sorted(gruppi.items())
        if len(gruppo) > 1
    ]


def conta_chiavi(righe_excel):
    """``{chiave: numero di alimenti}`` in ordine alfabetico di chiave."""
    conteggio = Counter(riga["chiave"] for riga in righe_excel)
    return dict(sorted(conteggio.items()))


def scrivi_json(conteggio, percorso=JSON_CONTEGGIO):
    """Scrittura atomica: il file finale è sostituito solo a scrittura riuscita."""
    percorso = Path(percorso)
    descrittore, temporaneo = tempfile.mkstemp(
        dir=percorso.parent, prefix=percorso.stem, suffix=".tmp"
    )
    try:
        with os.fdopen(descrittore, "w", encoding="utf-8", newline="\n") as file:
            json.dump(conteggio, file, ensure_ascii=False, indent=2)
            file.write("\n")
        os.replace(temporaneo, percorso)
    except BaseException:
        Path(temporaneo).unlink(missing_ok=True)
        raise


def esegui(excel=EXCEL_CHIAVI, destinazione=JSON_CONTEGGIO, motore=None):
    """Verifica l'Excel contro il database e scrive il conteggio delle chiavi."""
    righe = leggi_excel(excel)
    errori = verifica(righe, leggi_anagrafica(motore))
    if errori:
        raise DiscrepanzaChiaviError(errori)
    conteggio = conta_chiavi(righe)
    scrivi_json(conteggio, destinazione)
    return conteggio


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--excel", type=Path, default=EXCEL_CHIAVI)
    parser.add_argument("--output", type=Path, default=JSON_CONTEGGIO)
    argomenti = parser.parse_args(argv)
    try:
        conteggio = esegui(argomenti.excel, argomenti.output)
    except DiscrepanzaChiaviError as errore:
        print(f"ERRORE: {errore}", file=sys.stderr)
        return 1
    print(
        f"Scritto {argomenti.output}: {len(conteggio)} chiavi, "
        f"{sum(conteggio.values())} alimenti."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
