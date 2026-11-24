import json

import pytest
import sqlalchemy as sa
from openpyxl import Workbook

from chiavi.conteggio_chiavi import (
    DiscrepanzaChiaviError,
    chiavi_quasi_uguali,
    conta_chiavi,
    esegui,
    leggi_anagrafica,
    leggi_excel,
    main,
    verifica,
)


pytestmark = pytest.mark.unit

INTESTAZIONE = ("codice_alimento", "nome_alimento", "chiave", "categoria")
RIGHE = [
    ("000020", "Farro perlato, crudo", "Farro", "Cereali e derivati"),
    ("000025", "Farro perlato, cotto, bollito", "Farro", "Cereali e derivati"),
    ("000030", "Frumento duro", "Frumento", "Cereali e derivati"),
    ("002000", "Limoni", "Agrumi", "Frutta"),
]
ANAGRAFICA = {codice: nome for codice, nome, _, _ in RIGHE}


def crea_excel(percorso, righe=RIGHE, intestazione=INTESTAZIONE):
    libro = Workbook()
    foglio = libro.active
    foglio.title = "complessivo"
    foglio.append(intestazione)
    for riga in righe:
        foglio.append(riga)
    libro.save(percorso)
    return percorso


@pytest.fixture
def motore_sqlite():
    motore = sa.create_engine("sqlite://")
    with motore.begin() as connessione:
        connessione.execute(sa.text(
            "CREATE TABLE anagrafica_alimenti "
            "(codice_alimento VARCHAR(6) PRIMARY KEY, nome_alimento VARCHAR NOT NULL)"
        ))
        connessione.execute(
            sa.text("INSERT INTO anagrafica_alimenti VALUES (:c, :n)"),
            [{"c": c, "n": n} for c, n in ANAGRAFICA.items()],
        )
    yield motore
    motore.dispose()


def righe(*valori):
    return [
        {"codice_alimento": c, "nome_alimento": n, "chiave": k, "riga": i}
        for i, (c, n, k) in enumerate(valori, start=2)
    ]


def test_leggi_excel_mantiene_zeri_iniziali_e_salta_righe_vuote(tmp_path):
    percorso = crea_excel(tmp_path / "chiavi.xlsx", RIGHE[:1] + [(None,) * 4] + RIGHE[1:2])
    lette = leggi_excel(percorso)
    assert [r["codice_alimento"] for r in lette] == ["000020", "000025"]
    assert [r["riga"] for r in lette] == [2, 4]


def test_leggi_excel_colonna_mancante(tmp_path):
    percorso = crea_excel(tmp_path / "chiavi.xlsx", [("000020", "Farro")],
                          intestazione=("codice_alimento", "nome_alimento"))
    with pytest.raises(DiscrepanzaChiaviError, match="colonne mancanti.*chiave"):
        leggi_excel(percorso)


def test_leggi_anagrafica(motore_sqlite):
    assert leggi_anagrafica(motore_sqlite) == ANAGRAFICA


def test_verifica_senza_discrepanze():
    assert verifica(righe(*[r[:3] for r in RIGHE]), ANAGRAFICA) == []


@pytest.mark.parametrize(
    ("modifica", "atteso"),
    [
        ({"nome_alimento": "Farro perlato crudo"}, "nome diverso"),
        ({"nome_alimento": "Farro perlato, crudo "}, "nome diverso"),
        ({"nome_alimento": "farro perlato, crudo"}, "nome diverso"),
        ({"codice_alimento": "20"}, "codice 20 non presente nel database"),
        ({"chiave": None}, "senza chiave"),
        ({"chiave": "Farro "}, "spazi all'inizio o alla fine"),
        ({"chiave": "farro"}, "solo per maiuscole o spazi"),
        ({"codice_alimento": None}, "codice_alimento vuoto"),
    ],
)
def test_verifica_discrepanze_su_una_riga(modifica, atteso):
    excel = righe(*[r[:3] for r in RIGHE])
    excel[0].update(modifica)
    errori = verifica(excel, ANAGRAFICA)
    assert any(atteso in e for e in errori), errori


def test_verifica_codice_duplicato():
    excel = righe(*[r[:3] for r in RIGHE], RIGHE[0][:3])
    errori = verifica(excel, ANAGRAFICA)
    assert errori == ["riga 6: codice 000020 duplicato (già alla riga 2)"]


def test_verifica_alimento_del_database_assente_dall_excel():
    errori = verifica(righe(*[r[:3] for r in RIGHE[:-1]]), ANAGRAFICA)
    assert errori == ["codice 002000 ('Limoni') presente nel database ma non nell'Excel"]


def test_verifica_riporta_tutte_le_discrepanze():
    excel = righe(("000020", "Sbagliato", "Farro"), ("999999", "Nuovo", "X"))
    assert len(verifica(excel, ANAGRAFICA)) == 2 + 3  # 2 righe errate + 3 mancanti


def test_chiavi_quasi_uguali():
    assert chiavi_quasi_uguali(["Farro", "Farro", "Riso"]) == []
    assert chiavi_quasi_uguali(["Pasta  ripiena", "pasta ripiena", "Riso", None]) == [
        "chiavi che differiscono solo per maiuscole o spazi: 'Pasta  ripiena', 'pasta ripiena'"
    ]


def test_conta_chiavi_ordinato():
    conteggio = conta_chiavi(righe(*[r[:3] for r in RIGHE]))
    assert conteggio == {"Agrumi": 1, "Farro": 2, "Frumento": 1}
    assert list(conteggio) == sorted(conteggio)


def test_esegui_scrive_json(tmp_path, motore_sqlite):
    excel = crea_excel(tmp_path / "chiavi.xlsx")
    destinazione = tmp_path / "conteggio_chiavi.json"
    conteggio = esegui(excel, destinazione, motore_sqlite)
    assert json.loads(destinazione.read_text(encoding="utf-8")) == conteggio
    assert conteggio == {"Agrumi": 1, "Farro": 2, "Frumento": 1}


def test_esegui_con_discrepanza_non_tocca_il_json(tmp_path, motore_sqlite):
    righe_errate = [("000020", "Farro", "Farro")] + RIGHE[1:]
    excel = crea_excel(tmp_path / "chiavi.xlsx", righe_errate)
    destinazione = tmp_path / "conteggio_chiavi.json"
    destinazione.write_text('{"vecchio": 1}\n', encoding="utf-8")
    with pytest.raises(DiscrepanzaChiaviError, match="1 discrepanze"):
        esegui(excel, destinazione, motore_sqlite)
    assert destinazione.read_text(encoding="utf-8") == '{"vecchio": 1}\n'
    assert list(tmp_path.glob("*.tmp")) == []


def test_main_con_discrepanza_esce_con_errore(tmp_path, monkeypatch, capsys):
    import chiavi.conteggio_chiavi as modulo

    monkeypatch.setattr(modulo, "leggi_anagrafica", lambda motore=None: {})
    excel = crea_excel(tmp_path / "chiavi.xlsx")
    destinazione = tmp_path / "out.json"
    assert main(["--excel", str(excel), "--output", str(destinazione)]) == 1
    assert "ERRORE" in capsys.readouterr().err
    assert not destinazione.exists()
