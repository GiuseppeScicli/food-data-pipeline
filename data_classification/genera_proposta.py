"""Genera la proposta di classificazione degli alimenti dall'anagrafica nel database.

Produce due file in ``data/classificazioni/``:

- ``proposta_classificazione_alimenti.csv``: rigenerato a ogni esecuzione;
- ``classificazione_alimenti.xlsx``: il file da rivedere a mano. Viene creato
  solo se non esiste, così le correzioni non vengono mai sovrascritte.

Il database viene letto in una transazione di sola lettura.
"""

import argparse
import csv
from collections import Counter
from pathlib import Path

from openpyxl import Workbook
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation
from sqlalchemy import text

from data_classification.regole import (
    FLAG,
    FLAG_ESCLUSIONE,
    SEPARATORE_NOTE,
    Alimento,
    classifica,
)
from data_extraction.project_path import DATA_DIR


CLASSIFICAZIONI_DIR = DATA_DIR / "classificazioni"
PROPOSTA_CSV = CLASSIFICAZIONI_DIR / "proposta_classificazione_alimenti.csv"
CLASSIFICAZIONE_XLSX = CLASSIFICAZIONI_DIR / "classificazione_alimenti.xlsx"

COLONNE = (
    ("codice_alimento", "nome_alimento", "categoria")
    + FLAG
    + ("selezionabile", "note")
)
LARGHEZZE = {"codice_alimento": 16, "nome_alimento": 60, "categoria": 30, "note": 80}
QUERY_ANAGRAFICA = text(
    "SELECT codice_alimento, nome_alimento, categoria "
    "FROM anagrafica_alimenti ORDER BY codice_alimento"
)
LEGENDA = (
    ("Colonna", "Significato"),
    ("piatto_composto", "1 = piatto già composto da più elementi (pizza, lasagna). Esclude."),
    ("semilavorato", "1 = non si mangia così com'è, serve a preparare altro (farina). Esclude."),
    ("variante_cotta", "1 = versione cotta di un alimento presente anche crudo. Esclude."),
    ("condimento_aromatico", "1 = dà solo sapore, kcal trascurabili nell'uso tipico. Esclude."),
    ("condimento_grasso", "1 = condimento con kcal significative (olio, burro). NON esclude: indica il ruolo."),
    ("selezionabile", "Formula: 0 se un flag di esclusione è 1, vuoto se manca una decisione, altrimenti 1."),
    ("Valori", "Ammessi solo 0, 1 o cella vuota (= da decidere, NULL nel database)."),
)


def leggi_anagrafica(motore=None):
    if motore is None:
        from app.core.database import engine as motore

    with motore.connect() as connessione:
        connessione.execute(text("SET TRANSACTION READ ONLY"))
        righe = connessione.execute(QUERY_ANAGRAFICA).all()
        connessione.rollback()
    return [Alimento(*riga) for riga in righe]


def valore_cella(valore):
    """True/False/None -> 1/0/vuoto."""
    if valore is None:
        return None
    return int(valore)


def righe_tabella(classificazioni):
    for voce in classificazioni:
        alimento = voce.alimento
        yield {
            "codice_alimento": alimento.codice_alimento,
            "nome_alimento": alimento.nome_alimento,
            "categoria": alimento.categoria,
            **{flag: valore_cella(getattr(voce, flag)) for flag in FLAG},
            "selezionabile": valore_cella(voce.selezionabile),
            "note": SEPARATORE_NOTE.join(voce.note),
        }


def scrivi_csv(classificazioni, percorso=PROPOSTA_CSV):
    percorso = Path(percorso)
    percorso.parent.mkdir(parents=True, exist_ok=True)
    with percorso.open("w", encoding="utf-8", newline="") as file:
        scrittore = csv.DictWriter(file, fieldnames=COLONNE)
        scrittore.writeheader()
        scrittore.writerows(righe_tabella(classificazioni))


def formula_selezionabile(riga):
    lettere = [get_column_letter(COLONNE.index(flag) + 1) for flag in FLAG_ESCLUSIONE]
    celle = [f"{lettera}{riga}" for lettera in lettere]
    almeno_uno = ",".join(f"{cella}=1" for cella in celle)
    vuote = "+".join(f'({cella}="")' for cella in celle)
    return f'=IF(OR({almeno_uno}),0,IF({vuote}>0,"",1))'


def scrivi_excel(classificazioni, percorso=CLASSIFICAZIONE_XLSX):
    """Crea il file Excel da rivedere. Non sovrascrive mai un file esistente."""
    percorso = Path(percorso)
    if percorso.exists():
        raise FileExistsError(
            f"{percorso} esiste già e contiene la revisione manuale: non viene sovrascritto."
        )
    percorso.parent.mkdir(parents=True, exist_ok=True)

    libro = Workbook()
    foglio = libro.active
    foglio.title = "classificazione"
    foglio.append(COLONNE)
    for cella in foglio[1]:
        cella.font = Font(bold=True)

    colonna_codice = COLONNE.index("codice_alimento") + 1
    colonna_selezionabile = COLONNE.index("selezionabile") + 1
    for numero, riga in enumerate(righe_tabella(classificazioni), start=2):
        riga["selezionabile"] = formula_selezionabile(numero)
        foglio.append([riga[colonna] for colonna in COLONNE])
        # Testo: Excel non deve togliere gli zeri iniziali (000020).
        foglio.cell(numero, colonna_codice).number_format = "@"

    ultima = foglio.max_row
    prima_flag = get_column_letter(COLONNE.index(FLAG[0]) + 1)
    ultima_flag = get_column_letter(COLONNE.index(FLAG[-1]) + 1)
    validazione = DataValidation(
        type="list",
        formula1='"0,1"',
        allow_blank=True,
        showErrorMessage=True,
        errorTitle="Valore non ammesso",
        error="Inserire 0, 1 oppure lasciare la cella vuota (= da decidere).",
    )
    foglio.add_data_validation(validazione)
    validazione.add(f"{prima_flag}2:{ultima_flag}{ultima}")

    lettera_sel = get_column_letter(colonna_selezionabile)
    intervallo = f"A2:{get_column_letter(len(COLONNE))}{ultima}"
    colori = (
        (f'${lettera_sel}2=""', "FFF2CC"),
        (f"${lettera_sel}2=0", "F8CBAD"),
    )
    for formula, colore in colori:
        riempimento = PatternFill(start_color=colore, end_color=colore, fill_type="solid")
        foglio.conditional_formatting.add(
            intervallo, FormulaRule(formula=[formula], fill=riempimento)
        )

    for indice, colonna in enumerate(COLONNE, start=1):
        larghezza = LARGHEZZE.get(colonna, len(colonna) + 2)
        foglio.column_dimensions[get_column_letter(indice)].width = larghezza
    foglio.freeze_panes = "D2"
    foglio.auto_filter.ref = f"A1:{get_column_letter(len(COLONNE))}{ultima}"

    legenda = libro.create_sheet("legenda")
    for riga in LEGENDA:
        legenda.append(riga)
    legenda["A1"].font = legenda["B1"].font = Font(bold=True)
    legenda.column_dimensions["A"].width = 24
    legenda.column_dimensions["B"].width = 100

    libro.save(percorso)


def riepilogo(classificazioni):
    conteggi = Counter()
    for voce in classificazioni:
        stato = {True: "selezionabili", False: "esclusi", None: "da decidere"}[voce.selezionabile]
        conteggi[stato] += 1
        for flag in FLAG:
            valore = getattr(voce, flag)
            if valore is True:
                conteggi[flag] += 1
            elif valore is None:
                conteggi[f"{flag} da decidere"] += 1
    return conteggi


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.parse_args(argv)

    classificazioni = classifica(leggi_anagrafica())
    scrivi_csv(classificazioni)
    print(f"Proposta CSV: {PROPOSTA_CSV}")
    try:
        scrivi_excel(classificazioni)
        print(f"File Excel da rivedere: {CLASSIFICAZIONE_XLSX}")
    except FileExistsError as errore:
        print(f"Excel non creato: {errore}")

    print(f"Alimenti classificati: {len(classificazioni)}")
    for chiave, numero in sorted(riepilogo(classificazioni).items()):
        print(f"  {chiave}: {numero}")


if __name__ == "__main__":
    main()
