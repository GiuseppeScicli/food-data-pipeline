"""Genera l'Excel delle chiavi degli alimenti e importa nel CSV quelle nuove.

Scrive ``data/chiavi/chiavi_alimenti.xlsx`` con quattro fogli:

- ``complessivo``: tutti gli alimenti dell'anagrafica. Per quelli senza chiave
  nel CSV la cella è una formula che riprende il foglio ``senza chiave``;
- ``con chiave``: gli alimenti che hanno già una chiave nel CSV;
- ``senza chiave``: gli alimenti senza chiave, con la colonna da compilare;
- ``legenda``.

Rigenerando il file, le chiavi già scritte nel foglio ``senza chiave`` vengono
conservate. Con ``--importa-chiavi`` quelle chiavi vengono aggiunte al CSV
(dopo averne fatto una copia di backup) e l'Excel viene rigenerato.

Il database viene letto in una transazione di sola lettura. Un codice del CSV
assente dall'anagrafica interrompe l'esecuzione senza scrivere nulla.
"""

import argparse
import os
import sys
import tempfile
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation
from sqlalchemy import text

from chiave_alimenti.chiavi import (
    Alimento,
    ErroreChiavi,
    backup_csv,
    chiavi_per_codice,
    leggi_csv,
    nuove_righe,
    scrivi_csv,
    testo_chiave,
    verifica_codici,
)
from data_extraction.project_path import DATA_DIR


CHIAVI_DIR = DATA_DIR / "chiavi"
CSV_CHIAVI = CHIAVI_DIR / "chiavi_specifiche_crea_raggruppate.csv"
EXCEL_CHIAVI = CHIAVI_DIR / "chiavi_alimenti.xlsx"

FOGLIO_COMPLESSIVO = "complessivo"
FOGLIO_CON_CHIAVE = "con chiave"
FOGLIO_SENZA_CHIAVE = "senza chiave"
FOGLIO_ELENCO = "elenco chiavi"
FOGLIO_LEGENDA = "legenda"

COLONNE = ("codice_alimento", "nome_alimento", "chiave", "categoria")
COLONNA_CHIAVE = get_column_letter(COLONNE.index("chiave") + 1)
LARGHEZZE = {"codice_alimento": 16, "nome_alimento": 70, "chiave": 30, "categoria": 32}

# Giallo: più chiavi unite in una cella. Azzurro: chiave ripresa dal foglio
# "senza chiave". Verde chiaro: cella da compilare.
RIEMPIMENTO_MULTIPLE = PatternFill("solid", fgColor="FFF2CC")
RIEMPIMENTO_DA_FOGLIO_3 = PatternFill("solid", fgColor="DDEBF7")
RIEMPIMENTO_DA_COMPILARE = PatternFill("solid", fgColor="E2EFDA")

QUERY_ANAGRAFICA = text(
    "SELECT codice_alimento, nome_alimento, categoria "
    "FROM anagrafica_alimenti ORDER BY codice_alimento"
)
LEGENDA = (
    ("Voce", "Significato"),
    ("complessivo", "Tutti gli alimenti. Le celle azzurre riprendono la chiave scritta nel foglio 'senza chiave'."),
    ("con chiave", "Alimenti che hanno già una chiave in chiavi_specifiche_crea_raggruppate.csv."),
    ("senza chiave", "Alimenti senza chiave: scrivere la chiave nella colonna verde (menu con le chiavi esistenti o testo libero)."),
    ("Più chiavi", "Celle gialle: l'alimento ha più chiavi, unite con ', '. Nel foglio 'senza chiave' si possono scrivere allo stesso modo."),
    ("Rigenerazione", "python -m chiave_alimenti.genera_excel: ricrea il file conservando le chiavi del foglio 'senza chiave'."),
    ("Importazione", "python -m chiave_alimenti.genera_excel --importa-chiavi: aggiunge al CSV le chiavi del foglio 'senza chiave' (salvare prima l'Excel)."),
)


def leggi_anagrafica(motore=None):
    if motore is None:
        from app.core.database import engine as motore

    with motore.connect() as connessione:
        connessione.execute(text("SET TRANSACTION READ ONLY"))
        righe = connessione.execute(QUERY_ANAGRAFICA).all()
        connessione.rollback()
    return [Alimento(*riga) for riga in righe]


def normalizza_codice(valore):
    """Codice come testo: un numero (zeri iniziali persi da Excel) torna a 6 cifre."""
    if valore is None:
        return None
    if isinstance(valore, (int, float)):
        return f"{int(valore):06d}"
    return str(valore).strip() or None


def leggi_chiavi_inserite(percorso=EXCEL_CHIAVI):
    """Chiavi scritte a mano nel foglio "senza chiave": ``{codice: testo}``."""
    percorso = Path(percorso)
    if not percorso.exists():
        return {}
    libro = load_workbook(percorso, read_only=True)
    try:
        if FOGLIO_SENZA_CHIAVE not in libro.sheetnames:
            raise ErroreChiavi(f"Nel file {percorso.name} manca il foglio '{FOGLIO_SENZA_CHIAVE}'.")
        foglio = libro[FOGLIO_SENZA_CHIAVE]
        righe = foglio.iter_rows(values_only=True)
        intestazione = next(righe, ())
        if tuple(intestazione[: len(COLONNE)]) != COLONNE:
            raise ErroreChiavi(
                f"Intestazione del foglio '{FOGLIO_SENZA_CHIAVE}' non riconosciuta: {intestazione}."
            )
        indice_codice, indice_chiave = COLONNE.index("codice_alimento"), COLONNE.index("chiave")
        inserite = {}
        for valori in righe:
            codice = normalizza_codice(valori[indice_codice] if valori else None)
            chiave = valori[indice_chiave] if len(valori) > indice_chiave else None
            if codice and chiave is not None and str(chiave).strip():
                inserite[codice] = str(chiave).strip()
        return inserite
    finally:
        libro.close()


def imposta_foglio(foglio, ultima_riga):
    for cella in foglio[1]:
        cella.font = Font(bold=True)
    for indice, colonna in enumerate(COLONNE, start=1):
        foglio.column_dimensions[get_column_letter(indice)].width = LARGHEZZE[colonna]
    for riga in range(2, ultima_riga + 1):
        foglio.cell(riga, 1).number_format = "@"  # Excel non deve togliere gli zeri iniziali.
    foglio.freeze_panes = "A2"
    foglio.auto_filter.ref = f"A1:{get_column_letter(len(COLONNE))}{max(ultima_riga, 1)}"


def scrivi_righe(foglio, alimenti, chiavi):
    foglio.append(COLONNE)
    for alimento in alimenti:
        lista = chiavi[alimento.codice_alimento]
        foglio.append([alimento.codice_alimento, alimento.nome_alimento, testo_chiave(lista), alimento.categoria])
        if len(lista) > 1:
            foglio.cell(foglio.max_row, 3).fill = RIEMPIMENTO_MULTIPLE
    imposta_foglio(foglio, foglio.max_row)


def crea_libro(alimenti, chiavi, inserite=None):
    """Crea il libro Excel.

    ``chiavi`` è ``{codice: [chiavi]}`` dal CSV; ``inserite`` sono le chiavi già
    scritte nel foglio "senza chiave", riportate nella nuova versione del foglio.
    """
    inserite = inserite or {}
    con_chiave = [alimento for alimento in alimenti if alimento.codice_alimento in chiavi]
    senza_chiave = [alimento for alimento in alimenti if alimento.codice_alimento not in chiavi]

    libro = Workbook()
    complessivo = libro.active
    complessivo.title = FOGLIO_COMPLESSIVO
    foglio_con = libro.create_sheet(FOGLIO_CON_CHIAVE)
    foglio_senza = libro.create_sheet(FOGLIO_SENZA_CHIAVE)

    scrivi_righe(foglio_con, con_chiave, chiavi)

    foglio_senza.append(COLONNE)
    riga_senza = {}
    for alimento in senza_chiave:
        foglio_senza.append([
            alimento.codice_alimento,
            alimento.nome_alimento,
            inserite.get(alimento.codice_alimento),
            alimento.categoria,
        ])
        riga_senza[alimento.codice_alimento] = foglio_senza.max_row
        foglio_senza.cell(foglio_senza.max_row, 3).fill = RIEMPIMENTO_DA_COMPILARE
    imposta_foglio(foglio_senza, foglio_senza.max_row)

    complessivo.append(COLONNE)
    for alimento in alimenti:
        codice = alimento.codice_alimento
        if codice in chiavi:
            valore = testo_chiave(chiavi[codice])
        else:
            origine = f"'{FOGLIO_SENZA_CHIAVE}'!{COLONNA_CHIAVE}{riga_senza[codice]}"
            valore = f'=IF({origine}="","",{origine})'
        complessivo.append([codice, alimento.nome_alimento, valore, alimento.categoria])
        cella = complessivo.cell(complessivo.max_row, 3)
        if codice not in chiavi:
            cella.fill = RIEMPIMENTO_DA_FOGLIO_3
        elif len(chiavi[codice]) > 1:
            cella.fill = RIEMPIMENTO_MULTIPLE
    imposta_foglio(complessivo, complessivo.max_row)

    aggiungi_menu_chiavi(libro, foglio_senza, chiavi)

    legenda = libro.create_sheet(FOGLIO_LEGENDA)
    for riga in LEGENDA:
        legenda.append(riga)
    legenda["A1"].font = legenda["B1"].font = Font(bold=True)
    legenda.column_dimensions["A"].width = 18
    legenda.column_dimensions["B"].width = 120
    return libro


def aggiungi_menu_chiavi(libro, foglio_senza, chiavi):
    """Menu a tendina con le chiavi esistenti; è ammesso anche testo libero."""
    elenco = sorted({chiave for lista in chiavi.values() for chiave in lista}, key=str.casefold)
    ultima = foglio_senza.max_row
    if not elenco or ultima < 2:
        return
    foglio_elenco = libro.create_sheet(FOGLIO_ELENCO)
    for chiave in elenco:
        foglio_elenco.append([chiave])
    foglio_elenco.sheet_state = "hidden"
    validazione = DataValidation(
        type="list",
        formula1=f"'{FOGLIO_ELENCO}'!$A$1:$A${len(elenco)}",
        allow_blank=True,
        showErrorMessage=False,  # Chiavi nuove ammesse.
    )
    foglio_senza.add_data_validation(validazione)
    validazione.add(f"{COLONNA_CHIAVE}2:{COLONNA_CHIAVE}{ultima}")


def verifica_scrivibile(percorso):
    """Fallisce subito se l'Excel è aperto (su Windows Excel blocca il file)."""
    percorso = Path(percorso)
    if not percorso.exists():
        return
    try:
        with percorso.open("r+b"):
            pass
    except PermissionError as errore:
        raise ErroreChiavi(f"Chiudere {percorso.name} in Excel e riprovare.") from errore


def scrivi_excel(libro, percorso=EXCEL_CHIAVI):
    """Scrive l'Excel sostituendo il file esistente solo a scrittura completata."""
    percorso = Path(percorso)
    percorso.parent.mkdir(parents=True, exist_ok=True)
    descrittore, temporaneo = tempfile.mkstemp(
        suffix=".xlsx", prefix=f".{percorso.stem}_", dir=percorso.parent
    )
    os.close(descrittore)
    try:
        libro.save(temporaneo)
        os.replace(temporaneo, percorso)
    except BaseException:
        Path(temporaneo).unlink(missing_ok=True)
        raise


def esegui(alimenti, percorso_csv, percorso_excel, importa=False):
    """Logica completa senza database: restituisce un riepilogo per la stampa."""
    righe = leggi_csv(percorso_csv)
    chiavi = chiavi_per_codice(righe)
    verifica_codici(chiavi, [alimento.codice_alimento for alimento in alimenti])
    verifica_scrivibile(percorso_excel)
    inserite = leggi_chiavi_inserite(percorso_excel)

    riepilogo = {"importate": 0, "backup": None, "scartate": []}
    if importa and inserite:
        aggiunte = nuove_righe(inserite, alimenti, chiavi)
        riepilogo["backup"] = backup_csv(percorso_csv)
        scrivi_csv(righe + aggiunte, percorso_csv)
        chiavi = chiavi_per_codice(leggi_csv(percorso_csv))
        riepilogo["importate"] = len(aggiunte)
        inserite = {}
    else:
        # Un codice nel frattempo aggiunto al CSV: vale la chiave del CSV.
        riepilogo["scartate"] = sorted(codice for codice in inserite if codice in chiavi)
        inserite = {codice: chiave for codice, chiave in inserite.items() if codice not in chiavi}

    scrivi_excel(crea_libro(alimenti, chiavi, inserite), percorso_excel)

    codici_db = {alimento.codice_alimento for alimento in alimenti}
    riepilogo.update(
        alimenti=len(alimenti),
        con_chiave=len(codici_db & set(chiavi)),
        senza_chiave=len(codici_db - set(chiavi)),
        inserite=len(inserite),
        multiple=sorted(
            (codice, testo_chiave(lista)) for codice, lista in chiavi.items() if len(lista) > 1
        ),
    )
    return riepilogo


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--importa-chiavi",
        action="store_true",
        help="aggiunge al CSV le chiavi scritte nel foglio 'senza chiave' (con backup del CSV)",
    )
    argomenti = parser.parse_args(argv)

    try:
        riepilogo = esegui(leggi_anagrafica(), CSV_CHIAVI, EXCEL_CHIAVI, argomenti.importa_chiavi)
    except ErroreChiavi as errore:
        print(f"ERRORE: {errore}", file=sys.stderr)
        print("Nessun file è stato modificato.", file=sys.stderr)
        return 1

    if riepilogo["backup"]:
        print(f"Backup del CSV: {riepilogo['backup']}")
        print(f"Chiavi importate nel CSV: {riepilogo['importate']}")
    print(f"File Excel: {EXCEL_CHIAVI}")
    print(f"Alimenti: {riepilogo['alimenti']}")
    print(f"  con chiave: {riepilogo['con_chiave']}")
    print(f"  senza chiave: {riepilogo['senza_chiave']} (già compilati nel foglio 3: {riepilogo['inserite']})")
    for codice in riepilogo["scartate"]:
        print(f"  ATTENZIONE: {codice} ha ora una chiave nel CSV; quella del foglio 3 è stata scartata.")
    if riepilogo["multiple"]:
        print("Alimenti con più chiavi (unite con ', ', celle gialle):")
        for codice, testo in riepilogo["multiple"]:
            print(f"  {codice}: {testo}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
