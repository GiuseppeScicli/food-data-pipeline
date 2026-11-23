"""Genera il file Excel con lo stato di cottura degli alimenti dell'anagrafica.

Scrive ``data/classificazioni/cottura_alimenti.xlsx`` e lo sovrascrive a ogni
esecuzione: il file serve a leggere e controllare il risultato, le correzioni
si fanno in ``data_cottura/cottura.py``.

Il database viene letto in una transazione di sola lettura.
"""

import argparse
import os
import tempfile
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation
from sqlalchemy import text

from data_cottura.cottura import Alimento, classifica_cottura
from data_extraction.project_path import DATA_DIR


CLASSIFICAZIONI_DIR = DATA_DIR / "classificazioni"
COTTURA_XLSX = CLASSIFICAZIONI_DIR / "cottura_alimenti.xlsx"

COLONNE = (
    "codice_alimento",
    "nome_alimento",
    "categoria",
    "stato_cottura",
    "codice_alimento_crudo",
    "note",
)
COLONNE_CODICE = ("codice_alimento", "codice_alimento_crudo")
LARGHEZZE = {
    "codice_alimento": 16,
    "nome_alimento": 60,
    "categoria": 30,
    "stato_cottura": 15,
    "codice_alimento_crudo": 22,
    "note": 80,
}
QUERY_ANAGRAFICA = text(
    "SELECT codice_alimento, nome_alimento, categoria "
    "FROM anagrafica_alimenti ORDER BY codice_alimento"
)
LEGENDA = (
    ("Colonna", "Significato"),
    ("stato_cottura", "1 = versione cotta di un alimento presente anche crudo; 0 = altrimenti."),
    ("codice_alimento_crudo", "Codice dell'alimento crudo di riferimento; vuoto se stato_cottura = 0."),
    ("note", "Descrizione leggibile del collegamento; l'importazione non la usa."),
    ("Correzioni", "Non modificare questo file: viene rigenerato. Correggere data_cottura/cottura.py."),
)


def leggi_anagrafica(motore=None):
    if motore is None:
        from app.core.database import engine as motore

    with motore.connect() as connessione:
        connessione.execute(text("SET TRANSACTION READ ONLY"))
        righe = connessione.execute(QUERY_ANAGRAFICA).all()
        connessione.rollback()
    return [Alimento(*riga) for riga in righe]


def righe_tabella(voci):
    for voce in voci:
        alimento = voce.alimento
        yield {
            "codice_alimento": alimento.codice_alimento,
            "nome_alimento": alimento.nome_alimento,
            "categoria": alimento.categoria,
            "stato_cottura": int(voce.stato_cottura),
            "codice_alimento_crudo": voce.codice_alimento_crudo,
            "note": voce.nota,
        }


def crea_libro(voci):
    libro = Workbook()
    foglio = libro.active
    foglio.title = "cottura"
    foglio.append(COLONNE)
    for cella in foglio[1]:
        cella.font = Font(bold=True)

    indici_codice = [COLONNE.index(colonna) + 1 for colonna in COLONNE_CODICE]
    for numero, riga in enumerate(righe_tabella(voci), start=2):
        foglio.append([riga[colonna] for colonna in COLONNE])
        # Testo: Excel non deve togliere gli zeri iniziali (000020).
        for indice in indici_codice:
            foglio.cell(numero, indice).number_format = "@"

    ultima = foglio.max_row
    lettera_stato = get_column_letter(COLONNE.index("stato_cottura") + 1)
    validazione = DataValidation(
        type="list",
        formula1='"0,1"',
        allow_blank=False,
        showErrorMessage=True,
        errorTitle="Valore non ammesso",
        error="Inserire 0 oppure 1.",
    )
    foglio.add_data_validation(validazione)
    validazione.add(f"{lettera_stato}2:{lettera_stato}{max(ultima, 2)}")

    for indice, colonna in enumerate(COLONNE, start=1):
        foglio.column_dimensions[get_column_letter(indice)].width = LARGHEZZE[colonna]
    foglio.freeze_panes = "D2"
    foglio.auto_filter.ref = f"A1:{get_column_letter(len(COLONNE))}{ultima}"

    legenda = libro.create_sheet("legenda")
    for riga in LEGENDA:
        legenda.append(riga)
    legenda["A1"].font = legenda["B1"].font = Font(bold=True)
    legenda.column_dimensions["A"].width = 24
    legenda.column_dimensions["B"].width = 100
    return libro


def scrivi_excel(voci, percorso=COTTURA_XLSX):
    """Scrive l'Excel sostituendo il file esistente solo a scrittura completata."""
    percorso = Path(percorso)
    percorso.parent.mkdir(parents=True, exist_ok=True)
    libro = crea_libro(voci)

    descrittore, temporaneo = tempfile.mkstemp(
        suffix=".xlsx", prefix=f".{percorso.stem}_", dir=percorso.parent
    )
    os.close(descrittore)
    try:
        libro.save(temporaneo)
        # Fallisce con PermissionError se il file è aperto in Excel.
        os.replace(temporaneo, percorso)
    except BaseException:
        Path(temporaneo).unlink(missing_ok=True)
        raise


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.parse_args(argv)

    voci = classifica_cottura(leggi_anagrafica())
    scrivi_excel(voci)

    cotti = sum(voce.stato_cottura for voce in voci)
    print(f"File Excel: {COTTURA_XLSX}")
    print(f"Alimenti: {len(voci)}")
    print(f"  cotti: {cotti}")
    print(f"  non cotti: {len(voci) - cotti}")


if __name__ == "__main__":
    main()
