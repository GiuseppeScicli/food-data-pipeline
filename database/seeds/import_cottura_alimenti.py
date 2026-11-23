"""Importa lo stato di cottura degli alimenti da ``cottura_alimenti.xlsx``.

Il file è generato da ``data_cottura.genera_cottura_alimenti``. L'importazione
usa solo ``codice_alimento``, ``stato_cottura`` e ``codice_alimento_crudo``:
nomi, categoria e note servono alla lettura umana.

Regole bloccanti (nessuna scrittura se una è violata):
- il file contiene esattamente gli alimenti di ``anagrafica_alimenti``, una volta ciascuno;
- ``stato_cottura`` vale 0 o 1;
- un alimento cotto ha il codice crudo, un alimento non cotto no;
- il crudo esiste, è diverso dall'alimento e non è a sua volta cotto.
"""

import argparse
import re
from dataclasses import dataclass
from pathlib import Path

from openpyxl import load_workbook
from sqlalchemy import select

from app.core.database import SessionLocal
from app.models.alimenti import Angrafica_alimenti, CotturaAlimento
from database.seeds.report_importazione import (
    metadati_report, salva_report, verifica_ripartizione,
)
from data_extraction.project_path import DATA_DIR


CLASSIFICAZIONI_DIR = DATA_DIR / "classificazioni"
COTTURA_XLSX = CLASSIFICAZIONI_DIR / "cottura_alimenti.xlsx"
REPORT_FILE = CLASSIFICAZIONI_DIR / "report" / "cottura_alimenti_import.json"
FOGLIO = "cottura"
COLONNE_OBBLIGATORIE = ("codice_alimento", "stato_cottura", "codice_alimento_crudo")
TABELLA = CotturaAlimento.__tablename__
PATTERN_CODICE = re.compile(r"^[A-Z0-9]{6}$")
MAX_PROBLEMI_MESSAGGIO = 10


@dataclass(frozen=True)
class RigaCottura:
    codice_alimento: str
    stato_cottura: bool
    codice_alimento_crudo: str | None


class ErroreCottura(ValueError):
    def __init__(self, messaggio, problemi=None):
        super().__init__(messaggio)
        self.posizione = {"problemi": problemi or []}


def _solleva(titolo, problemi):
    elenco = "; ".join(problemi[:MAX_PROBLEMI_MESSAGGIO])
    altri = len(problemi) - MAX_PROBLEMI_MESSAGGIO
    if altri > 0:
        elenco += f"; altri {altri}"
    raise ErroreCottura(f"{titolo}: {elenco}.", problemi)


def normalizza_codice(valore):
    """Testo di sei caratteri; i codici numerici persi da Excel riprendono gli zeri."""
    if valore is None:
        return None
    if isinstance(valore, bool):
        raise ValueError(f"codice non valido: {valore!r}")
    if isinstance(valore, int):
        testo = str(valore)
    elif isinstance(valore, float) and valore.is_integer():
        testo = str(int(valore))
    else:
        testo = str(valore).strip()
    if testo == "":
        return None
    if testo.isdigit():
        testo = testo.zfill(6)
    if not PATTERN_CODICE.fullmatch(testo):
        raise ValueError(f"codice non valido: {valore!r}")
    return testo


def normalizza_stato(valore):
    if isinstance(valore, bool):
        return valore
    if isinstance(valore, (int, float)) and valore in (0, 1):
        return bool(valore)
    if isinstance(valore, str) and valore.strip() in ("0", "1"):
        return valore.strip() == "1"
    raise ValueError(f"stato_cottura deve valere 0 o 1, trovato {valore!r}")


def leggi_excel(percorso=COTTURA_XLSX):
    """Legge e valida il file; restituisce le righe in ordine di file."""
    percorso = Path(percorso)
    libro = load_workbook(percorso, read_only=True, data_only=True)
    try:
        if FOGLIO not in libro.sheetnames:
            raise ErroreCottura(f"Foglio '{FOGLIO}' assente in {percorso.name}.")
        righe = libro[FOGLIO].iter_rows(values_only=True)
        intestazione = [str(cella).strip() if cella is not None else "" for cella in next(righe, ())]
        mancanti = [colonna for colonna in COLONNE_OBBLIGATORIE if colonna not in intestazione]
        if mancanti:
            raise ErroreCottura(f"Colonne obbligatorie assenti: {', '.join(mancanti)}.")
        indici = {colonna: intestazione.index(colonna) for colonna in COLONNE_OBBLIGATORIE}

        risultato, problemi = [], []
        for numero, riga in enumerate(righe, start=2):
            valori = {colonna: (riga[i] if i < len(riga) else None) for colonna, i in indici.items()}
            if all(valore in (None, "") for valore in valori.values()):
                continue
            try:
                codice = normalizza_codice(valori["codice_alimento"])
                if codice is None:
                    raise ValueError("codice_alimento vuoto")
                risultato.append(RigaCottura(
                    codice,
                    normalizza_stato(valori["stato_cottura"]),
                    normalizza_codice(valori["codice_alimento_crudo"]),
                ))
            except ValueError as errore:
                problemi.append(f"riga {numero}: {errore}")
    finally:
        libro.close()

    if problemi:
        _solleva("Valori non validi nel file", problemi)
    if not risultato:
        raise ErroreCottura(f"Nessuna riga nel foglio '{FOGLIO}'.")
    verifica_coerenza(risultato)
    return risultato


def verifica_coerenza(righe):
    """Controlli che non dipendono dal database."""
    problemi = []
    visti, stati = set(), {}
    for riga in righe:
        if riga.codice_alimento in visti:
            problemi.append(f"{riga.codice_alimento}: presente più volte")
        visti.add(riga.codice_alimento)
        stati[riga.codice_alimento] = riga.stato_cottura

    for riga in righe:
        codice, crudo = riga.codice_alimento, riga.codice_alimento_crudo
        if riga.stato_cottura and crudo is None:
            problemi.append(f"{codice}: cotto senza codice_alimento_crudo")
        elif not riga.stato_cottura and crudo is not None:
            problemi.append(f"{codice}: non cotto ma con codice_alimento_crudo {crudo}")
        elif crudo is not None:
            if crudo == codice:
                problemi.append(f"{codice}: collegato a sé stesso")
            elif crudo not in stati:
                problemi.append(f"{codice}: crudo {crudo} assente nel file")
            elif stati[crudo]:
                problemi.append(f"{codice}: crudo {crudo} è a sua volta cotto")
    if problemi:
        _solleva("File incoerente", problemi)


def _verifica_persistenza(sessione, righe, riepilogo):
    presenti = {
        riga.codice_alimento: (riga.stato_cottura, riga.codice_alimento_crudo)
        for riga in sessione.scalars(select(CotturaAlimento))
    }
    attesi = {riga.codice_alimento: (riga.stato_cottura, riga.codice_alimento_crudo) for riga in righe}
    differenze = sorted(codice for codice in attesi.keys() | presenti.keys()
                        if attesi.get(codice) != presenti.get(codice))
    riepilogo["controlli"]["persistenza"] = {
        "esito": "fallito" if differenze else "superato",
        "differenze": differenze[:MAX_PROBLEMI_MESSAGGIO],
        "numero_differenze": len(differenze),
    }
    if differenze:
        raise ValueError("Righe persistite diverse dal piano; importazione annullata.")


def importa_cottura(percorso=COTTURA_XLSX, dry_run=False):
    """Pianifica o importa lo stato di cottura in una sola transazione."""
    riepilogo = {
        **metadati_report("cottura_alimenti", None, dry_run),
        "stato": "in_corso",
        "dry_run": dry_run,
        "file": Path(percorso).name,
        "alimenti_nel_file": 0,
        "alimenti_cotti": 0,
        "alimenti_non_cotti": 0,
        "alimenti_in_anagrafica": 0,
        **{chiave: {TABELLA: 0} for chiave in (
            "righe_previsti", "righe_da_creare", "righe_da_aggiornare",
            "righe_invariati", "righe_creati", "righe_aggiornati",
        )},
        "commit_eseguito": False,
        "rollback_eseguito": False,
        "avvisi": [],
        "errori": [],
    }
    sessione = None
    try:
        righe = leggi_excel(percorso)
        cotti = sum(riga.stato_cottura for riga in righe)
        riepilogo.update(
            alimenti_nel_file=len(righe), alimenti_cotti=cotti, alimenti_non_cotti=len(righe) - cotti,
        )
        riepilogo["righe_previsti"][TABELLA] = len(righe)
        riepilogo["controlli"]["sorgente"] = {"esito": "superato", "righe": len(righe)}

        riepilogo["fase"] = "verifica_database"
        sessione = SessionLocal()
        anagrafica = set(sessione.scalars(select(Angrafica_alimenti.codice_alimento)))
        riepilogo["alimenti_in_anagrafica"] = len(anagrafica)
        nel_file = {riga.codice_alimento for riga in righe}
        problemi = (
            [f"{codice}: assente in anagrafica_alimenti" for codice in sorted(nel_file - anagrafica)]
            + [f"{codice}: in anagrafica_alimenti ma assente nel file" for codice in sorted(anagrafica - nel_file)]
        )
        if problemi:
            _solleva("File e anagrafica non corrispondono", problemi)
        riepilogo["controlli"]["corrispondenza_anagrafica"] = {"esito": "superato"}

        esistenti = {riga.codice_alimento: riga for riga in sessione.scalars(select(CotturaAlimento))}
        operazioni = []
        for riga in righe:
            attuale = esistenti.get(riga.codice_alimento)
            if attuale is None:
                riepilogo["righe_da_creare"][TABELLA] += 1
            elif (attuale.stato_cottura, attuale.codice_alimento_crudo) != (
                riga.stato_cottura, riga.codice_alimento_crudo,
            ):
                riepilogo["righe_da_aggiornare"][TABELLA] += 1
            else:
                riepilogo["righe_invariati"][TABELLA] += 1
                continue
            operazioni.append((attuale, riga))

        riepilogo["fase"] = "verifica_piano"
        verifica_ripartizione(riepilogo, "righe")
        if dry_run:
            riepilogo["controlli"]["persistenza"] = {"esito": "non_eseguito", "motivo": "simulazione"}
            sessione.rollback()
            riepilogo["rollback_eseguito"] = True
            riepilogo["stato"] = "validato"
        else:
            riepilogo["fase"] = "scrittura"
            for attuale, riga in operazioni:
                if attuale is None:
                    attuale = CotturaAlimento(codice_alimento=riga.codice_alimento)
                    sessione.add(attuale)
                attuale.stato_cottura = riga.stato_cottura
                attuale.codice_alimento_crudo = riga.codice_alimento_crudo
            sessione.flush()
            riepilogo["fase"] = "verifica_persistenza"
            _verifica_persistenza(sessione, righe, riepilogo)
            riepilogo["fase"] = "commit"
            sessione.commit()
            riepilogo["commit_eseguito"] = True
            riepilogo["stato"] = "importato"
            riepilogo["righe_creati"] = riepilogo["righe_da_creare"].copy()
            riepilogo["righe_aggiornati"] = riepilogo["righe_da_aggiornare"].copy()
        riepilogo["fase"] = "completato"
    except Exception as errore:
        if sessione is not None:
            sessione.rollback()
            riepilogo["rollback_eseguito"] = True
        riepilogo["stato"] = "errore"
        riepilogo["errori"].append({
            **getattr(errore, "posizione", {}),
            "tipo": type(errore).__name__, "messaggio": str(errore),
        })
        salva_report(riepilogo, REPORT_FILE, errore_originale=errore)
        raise
    finally:
        if sessione is not None:
            sessione.close()
    salva_report(riepilogo, REPORT_FILE)
    return riepilogo


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Importa lo stato di cottura degli alimenti nel database."
    )
    parser.add_argument("--dry-run", action="store_true", help="valida senza scrivere")
    parser.add_argument("--file", type=Path, default=COTTURA_XLSX)
    argomenti = parser.parse_args(argv)
    riepilogo = importa_cottura(argomenti.file, dry_run=argomenti.dry_run)
    if argomenti.dry_run:
        creati, aggiornati = riepilogo["righe_da_creare"], riepilogo["righe_da_aggiornare"]
        etichette = ("da creare", "da aggiornare")
    else:
        creati, aggiornati = riepilogo["righe_creati"], riepilogo["righe_aggiornati"]
        etichette = ("creati", "aggiornati")
    print(
        f"{riepilogo['stato']}: {riepilogo['alimenti_nel_file']} alimenti "
        f"({riepilogo['alimenti_cotti']} cotti), {creati[TABELLA]} {etichette[0]}, "
        f"{aggiornati[TABELLA]} {etichette[1]}, {riepilogo['righe_invariati'][TABELLA]} invariati."
    )
    print(f"Report: {REPORT_FILE}")


if __name__ == "__main__":
    main()
