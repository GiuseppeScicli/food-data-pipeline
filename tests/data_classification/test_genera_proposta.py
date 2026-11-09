import csv

import pytest
from openpyxl import load_workbook

from data_classification.genera_proposta import (
    COLONNE,
    formula_selezionabile,
    scrivi_csv,
    scrivi_excel,
)
from data_classification.regole import Alimento, classifica


pytestmark = pytest.mark.unit

ALIMENTI = [
    Alimento("000020", "Farro perlato, crudo", "Cereali e derivati"),
    Alimento("000025", "Farro perlato, cotto, bollito", "Cereali e derivati"),
    Alimento("194000", "Olio di fegato di merluzzo", "Oli e grassi"),
]


def test_csv_mantiene_codici_e_usa_vuoto_per_da_decidere(tmp_path):
    percorso = tmp_path / "proposta.csv"

    scrivi_csv(classifica(ALIMENTI), percorso)

    with percorso.open(encoding="utf-8", newline="") as file:
        righe = list(csv.DictReader(file))
    assert [riga["codice_alimento"] for riga in righe] == ["000020", "000025", "194000"]
    assert righe[0]["selezionabile"] == "1"
    assert righe[1]["variante_cotta"] == "1"
    assert righe[2]["semilavorato"] == ""
    assert righe[2]["selezionabile"] == ""


def test_excel_codice_come_testo_e_selezionabile_come_formula(tmp_path):
    percorso = tmp_path / "classificazione.xlsx"

    scrivi_excel(classifica(ALIMENTI), percorso)

    foglio = load_workbook(percorso)["classificazione"]
    assert [cella.value for cella in foglio[1]] == list(COLONNE)
    codice = foglio.cell(2, COLONNE.index("codice_alimento") + 1)
    assert codice.value == "000020"
    assert codice.number_format == "@"
    selezionabile = foglio.cell(2, COLONNE.index("selezionabile") + 1)
    assert selezionabile.value == formula_selezionabile(2)
    assert foglio.data_validations.dataValidation


def test_formula_non_considera_condimento_grasso():
    formula = formula_selezionabile(2)

    # Colonne D-G: i quattro flag di esclusione; H (condimento_grasso) è escluso.
    assert "D2=1" in formula and "G2=1" in formula
    assert "H2" not in formula


def test_excel_esistente_non_viene_sovrascritto(tmp_path):
    percorso = tmp_path / "classificazione.xlsx"
    percorso.write_bytes(b"revisione manuale")

    with pytest.raises(FileExistsError):
        scrivi_excel(classifica(ALIMENTI), percorso)

    assert percorso.read_bytes() == b"revisione manuale"
