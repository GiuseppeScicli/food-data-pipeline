import pytest
from openpyxl import load_workbook

from data_cottura.cottura import Alimento, classifica_cottura
from data_cottura.genera_cottura_alimenti import COLONNE, scrivi_excel


pytestmark = pytest.mark.unit

ALIMENTI = [
    Alimento("000020", "Farro perlato, crudo", "Cereali e derivati"),
    Alimento("000025", "Farro perlato, cotto, bollito", "Cereali e derivati"),
    Alimento("110400", "Prosciutto cotto", "Carni trasformate e conservate"),
]


def colonna(nome):
    return COLONNE.index(nome) + 1


def leggi_righe(percorso):
    foglio = load_workbook(percorso)["cottura"]
    intestazione = [cella.value for cella in foglio[1]]
    righe = [dict(zip(intestazione, riga)) for riga in foglio.iter_rows(min_row=2, values_only=True)]
    return foglio, intestazione, righe


def test_excel_contiene_colonne_e_valori_attesi(tmp_path):
    percorso = tmp_path / "cottura.xlsx"

    scrivi_excel(classifica_cottura(ALIMENTI), percorso)

    _, intestazione, righe = leggi_righe(percorso)
    assert intestazione == list(COLONNE)
    assert [riga["codice_alimento"] for riga in righe] == ["000020", "000025", "110400"]
    assert [riga["stato_cottura"] for riga in righe] == [0, 1, 0]
    assert [riga["codice_alimento_crudo"] for riga in righe] == [None, "000020", None]
    assert righe[1]["note"] == "Versione cotta di 000020 (Farro perlato, crudo)."
    assert righe[0]["note"] is None


def test_excel_codici_come_testo_e_stato_validato(tmp_path):
    percorso = tmp_path / "cottura.xlsx"

    scrivi_excel(classifica_cottura(ALIMENTI), percorso)

    foglio, _, _ = leggi_righe(percorso)
    for nome in ("codice_alimento", "codice_alimento_crudo"):
        assert foglio.cell(3, colonna(nome)).number_format == "@"
    assert foglio.cell(3, colonna("codice_alimento_crudo")).value == "000020"
    validazioni = foglio.data_validations.dataValidation
    assert len(validazioni) == 1
    assert validazioni[0].formula1 == '"0,1"'
    assert "legenda" in load_workbook(percorso).sheetnames


def test_excel_esistente_viene_sostituito(tmp_path):
    percorso = tmp_path / "cottura.xlsx"
    percorso.write_bytes(b"versione precedente")

    scrivi_excel(classifica_cottura(ALIMENTI), percorso)

    _, _, righe = leggi_righe(percorso)
    assert len(righe) == 3
    assert list(tmp_path.iterdir()) == [percorso]


@pytest.mark.regression
def test_errore_di_scrittura_non_lascia_file_temporanei(tmp_path, monkeypatch):
    percorso = tmp_path / "cottura.xlsx"
    percorso.write_bytes(b"versione precedente")

    def sostituzione_negata(*_):
        raise PermissionError("file aperto in Excel")

    monkeypatch.setattr("data_cottura.genera_cottura_alimenti.os.replace", sostituzione_negata)

    with pytest.raises(PermissionError):
        scrivi_excel(classifica_cottura(ALIMENTI), percorso)

    assert percorso.read_bytes() == b"versione precedente"
    assert list(tmp_path.iterdir()) == [percorso]
