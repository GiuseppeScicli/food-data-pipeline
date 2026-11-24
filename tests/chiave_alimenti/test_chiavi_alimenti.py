import json
from datetime import datetime

import pytest
from openpyxl import load_workbook

from chiave_alimenti.chiavi import (
    Alimento,
    ErroreChiavi,
    backup_csv,
    chiavi_per_codice,
    leggi_csv,
    nuove_righe,
    scrivi_csv,
    separa_chiavi,
    verifica_codici,
)
from chiave_alimenti.genera_excel import (
    FOGLIO_COMPLESSIVO,
    FOGLIO_CON_CHIAVE,
    FOGLIO_SENZA_CHIAVE,
    esegui,
    leggi_chiavi_inserite,
    normalizza_codice,
)


pytestmark = pytest.mark.unit

INTESTAZIONE = "chiave_specifica,chiave,forma,codici_alimento,categorie"
CSV_BASE = (
    "﻿" + INTESTAZIONE + "\r\n"
    'Farro perlato,"[""Farro""]",[],"[""000020"", ""000025""]","[""Cereali e derivati""]"\r\n'
    'Limoni,"[""Limone"", ""Succo""]",[],"[""002000""]","[""Frutta""]"\r\n'
    '"Prosciutto cotto, scelto","[""Prosciutto""]",[],"[""110420""]","[""Carni""]"\r\n'
)
ALIMENTI = [
    Alimento("000020", "Farro perlato, crudo", "Cereali e derivati"),
    Alimento("000025", "Farro perlato, cotto", "Cereali e derivati"),
    Alimento("001000", "Crackers, al formaggio", "Cereali e derivati"),
    Alimento("002000", "Limoni", "Frutta"),
    Alimento("110420", "Prosciutto cotto, scelto", "Carni"),
    Alimento("PC0009", "Risotto alla parmigiana", "Piatti composti"),
]


@pytest.fixture
def csv_chiavi(tmp_path):
    percorso = tmp_path / "chiavi.csv"
    percorso.write_bytes(CSV_BASE.encode("utf-8"))
    return percorso


def righe_foglio(percorso, nome):
    foglio = load_workbook(percorso)[nome]
    return [list(riga) for riga in foglio.iter_rows(min_row=2, values_only=True)]


def scrivi_chiave_foglio_3(percorso, codice, chiave):
    libro = load_workbook(percorso)
    foglio = libro[FOGLIO_SENZA_CHIAVE]
    for riga in foglio.iter_rows(min_row=2):
        if riga[0].value == codice:
            riga[2].value = chiave
    libro.save(percorso)


def test_chiavi_per_codice_espande_i_codici_di_ogni_riga(csv_chiavi):
    chiavi = chiavi_per_codice(leggi_csv(csv_chiavi))

    assert chiavi == {
        "000020": ["Farro"],
        "000025": ["Farro"],
        "002000": ["Limone", "Succo"],
        "110420": ["Prosciutto"],
    }


def test_csv_separato_da_punto_e_virgola_viene_rifiutato(tmp_path):
    percorso = tmp_path / "chiavi.csv"
    percorso.write_text(INTESTAZIONE.replace(",", ";") + ";;;\n", encoding="utf-8-sig")

    with pytest.raises(ErroreChiavi, match="punto e virgola"):
        leggi_csv(percorso)


def test_lista_json_troncata_viene_rifiutata(tmp_path):
    percorso = tmp_path / "chiavi.csv"
    percorso.write_text(
        INTESTAZIONE + '\nPasta di semola,"[""Pasta""]","[""Semola",[],[]\n', encoding="utf-8-sig"
    )

    with pytest.raises(ErroreChiavi, match="riga 2, colonna forma"):
        leggi_csv(percorso)


def test_codice_ripetuto_nel_csv_e_un_errore(tmp_path):
    percorso = tmp_path / "chiavi.csv"
    percorso.write_text(
        INTESTAZIONE + '\nA,"[""A""]",[],"[""000020""]",[]\nB,"[""B""]",[],"[""000020""]",[]\n',
        encoding="utf-8-sig",
    )

    with pytest.raises(ErroreChiavi, match="000020 compare in più righe"):
        chiavi_per_codice(leggi_csv(percorso))


def test_codice_del_csv_assente_dal_database_interrompe():
    with pytest.raises(ErroreChiavi, match="1 codici del CSV non sono nel database: 999999"):
        verifica_codici({"000020": ["Farro"], "999999": ["X"]}, ["000020"])


def test_separa_chiavi():
    assert separa_chiavi(" Limone , Succo ,") == ["Limone", "Succo"]
    assert separa_chiavi("Farro") == ["Farro"]


def test_nuove_righe_usano_nome_e_categoria_del_database():
    righe = nuove_righe({"001000": "Cracker, Formaggio"}, ALIMENTI, {"000020": ["Farro"]})

    assert righe == [{
        "chiave_specifica": "Crackers, al formaggio",
        "chiave": '["Cracker", "Formaggio"]',
        "forma": "[]",
        "codici_alimento": '["001000"]',
        "categorie": '["Cereali e derivati"]',
    }]


def test_nuove_righe_rifiutano_codici_gia_presenti_o_sconosciuti():
    with pytest.raises(ErroreChiavi) as errore:
        nuove_righe({"000020": "Farro", "999999": "X"}, ALIMENTI, {"000020": ["Farro"]})

    assert "000020: ha già una chiave nel CSV" in str(errore.value)
    assert "999999: codice non presente nel database" in str(errore.value)


def test_scrivi_csv_conserva_le_righe_esistenti_byte_per_byte(csv_chiavi):
    scrivi_csv(leggi_csv(csv_chiavi), csv_chiavi)

    assert csv_chiavi.read_bytes() == CSV_BASE.encode("utf-8")


def test_backup_csv_crea_una_copia_con_data_e_ora(csv_chiavi):
    copia = backup_csv(csv_chiavi, datetime(2026, 11, 24, 13, 5, 0))

    assert copia.name == "chiavi_backup_20261124_130500.csv"
    assert copia.read_bytes() == csv_chiavi.read_bytes()
    with pytest.raises(ErroreChiavi, match="esiste già"):
        backup_csv(csv_chiavi, datetime(2026, 11, 24, 13, 5, 0))


def test_normalizza_codice_ripristina_gli_zeri_iniziali():
    assert normalizza_codice(1000) == "001000"
    assert normalizza_codice(" PC0009 ") == "PC0009"
    assert normalizza_codice(None) is None


def test_excel_ha_i_tre_fogli_e_le_formule_verso_il_foglio_3(csv_chiavi, tmp_path):
    excel = tmp_path / "chiavi.xlsx"

    riepilogo = esegui(ALIMENTI, csv_chiavi, excel)

    complessivo = righe_foglio(excel, FOGLIO_COMPLESSIVO)
    assert [riga[0] for riga in complessivo] == [a.codice_alimento for a in ALIMENTI]
    assert complessivo[0][:3] == ["000020", "Farro perlato, crudo", "Farro"]
    assert complessivo[3][2] == "Limone, Succo"
    # 001000 e PC0009 sono le righe 2 e 3 del foglio "senza chiave".
    assert complessivo[2][2] == "=IF('senza chiave'!C2=\"\",\"\",'senza chiave'!C2)"
    assert complessivo[5][2] == "=IF('senza chiave'!C3=\"\",\"\",'senza chiave'!C3)"

    assert [riga[0] for riga in righe_foglio(excel, FOGLIO_CON_CHIAVE)] == [
        "000020", "000025", "002000", "110420",
    ]
    assert righe_foglio(excel, FOGLIO_SENZA_CHIAVE) == [
        ["001000", "Crackers, al formaggio", None, "Cereali e derivati"],
        ["PC0009", "Risotto alla parmigiana", None, "Piatti composti"],
    ]
    assert riepilogo["multiple"] == [("002000", "Limone, Succo")]
    assert (riepilogo["con_chiave"], riepilogo["senza_chiave"]) == (4, 2)


def test_codice_del_csv_assente_dal_database_non_scrive_nulla(csv_chiavi, tmp_path):
    excel = tmp_path / "chiavi.xlsx"

    with pytest.raises(ErroreChiavi, match="non sono nel database: 110420"):
        esegui(ALIMENTI[:4], csv_chiavi, excel)

    assert not excel.exists()
    assert csv_chiavi.read_bytes() == CSV_BASE.encode("utf-8")


@pytest.mark.regression
def test_rigenerazione_conserva_le_chiavi_scritte_nel_foglio_3(csv_chiavi, tmp_path):
    excel = tmp_path / "chiavi.xlsx"
    esegui(ALIMENTI, csv_chiavi, excel)
    scrivi_chiave_foglio_3(excel, "PC0009", "Risotto")

    riepilogo = esegui(ALIMENTI, csv_chiavi, excel)

    assert leggi_chiavi_inserite(excel) == {"PC0009": "Risotto"}
    assert riepilogo["inserite"] == 1
    assert csv_chiavi.read_bytes() == CSV_BASE.encode("utf-8")


def test_importazione_aggiunge_le_chiavi_al_csv_con_backup(csv_chiavi, tmp_path):
    excel = tmp_path / "chiavi.xlsx"
    esegui(ALIMENTI, csv_chiavi, excel)
    scrivi_chiave_foglio_3(excel, "001000", "Cracker")

    riepilogo = esegui(ALIMENTI, csv_chiavi, excel, importa=True)

    assert riepilogo["importate"] == 1
    assert riepilogo["backup"].read_bytes() == CSV_BASE.encode("utf-8")
    testo = csv_chiavi.read_bytes().decode("utf-8")
    assert testo.startswith(CSV_BASE)
    assert testo[len(CSV_BASE):] == (
        '"Crackers, al formaggio","[""Cracker""]",[],"[""001000""]","[""Cereali e derivati""]"\r\n'
    )
    # L'alimento passa dal foglio "senza chiave" al foglio "con chiave".
    assert [riga[0] for riga in righe_foglio(excel, FOGLIO_SENZA_CHIAVE)] == ["PC0009"]
    assert "001000" in [riga[0] for riga in righe_foglio(excel, FOGLIO_CON_CHIAVE)]
    assert json.loads(leggi_csv(csv_chiavi)[-1]["chiave"]) == ["Cracker"]


def test_importazione_senza_chiavi_nuove_non_tocca_il_csv(csv_chiavi, tmp_path):
    excel = tmp_path / "chiavi.xlsx"
    esegui(ALIMENTI, csv_chiavi, excel)

    riepilogo = esegui(ALIMENTI, csv_chiavi, excel, importa=True)

    assert riepilogo["backup"] is None
    assert list(tmp_path.glob("*backup*")) == []
    assert csv_chiavi.read_bytes() == CSV_BASE.encode("utf-8")
