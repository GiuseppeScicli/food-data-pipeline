"""Verifiche dell'importatore dello stato di cottura su database SQLite isolato."""

import json

import pytest
from openpyxl import Workbook
from sqlalchemy import create_engine, event, select
from sqlalchemy.orm import sessionmaker

from app.core.database import Base
from app.models.alimenti import Angrafica_alimenti, CotturaAlimento
from data_cottura.cottura import Alimento, classifica_cottura
from data_cottura.genera_cottura_alimenti import scrivi_excel
from database.seeds import import_cottura_alimenti as modulo


pytestmark = pytest.mark.integration

ALIMENTI = [
    Alimento("000020", "Farro perlato, crudo", "Cereali e derivati"),
    Alimento("000025", "Farro perlato, cotto, bollito", "Cereali e derivati"),
    Alimento("000026", "Farro perlato, cotto, al vapore", "Cereali e derivati"),
    Alimento("PC0001", "Prosciutto cotto", "Carni"),
]
COLONNE = ("codice_alimento", "nome_alimento", "stato_cottura", "codice_alimento_crudo")
VALIDE = [
    ("000020", "Farro perlato, crudo", 0, None),
    ("000025", "Farro perlato, cotto, bollito", 1, "000020"),
    ("000026", "Farro perlato, cotto, al vapore", 1, "000020"),
    ("PC0001", "Prosciutto cotto", 0, None),
]


@pytest.fixture
def scenario(monkeypatch, tmp_path):
    motore = create_engine("sqlite+pysqlite:///:memory:")

    @event.listens_for(motore, "connect")
    def attiva_chiavi_esterne(connessione_dbapi, _):
        connessione_dbapi.execute("PRAGMA foreign_keys=ON")

    Base.metadata.create_all(motore)
    sessioni = sessionmaker(bind=motore, autoflush=False)
    with sessioni() as sessione:
        sessione.add_all([
            Angrafica_alimenti(codice_alimento=a.codice_alimento, nome_alimento=a.nome_alimento,
                               categoria=a.categoria)
            for a in ALIMENTI
        ])
        sessione.commit()
    monkeypatch.setattr(modulo, "SessionLocal", sessioni)
    monkeypatch.setattr(modulo, "REPORT_FILE", tmp_path / "report.json")

    def righe_db():
        with sessioni() as sessione:
            return {
                riga.codice_alimento: (riga.stato_cottura, riga.codice_alimento_crudo)
                for riga in sessione.scalars(select(CotturaAlimento))
            }

    yield {"motore": motore, "sessioni": sessioni, "righe_db": righe_db, "tmp": tmp_path}
    motore.dispose()


def scrivi_file(percorso, righe, colonne=COLONNE, foglio="cottura"):
    libro = Workbook()
    libro.active.title = foglio
    libro.active.append(colonne)
    for riga in righe:
        libro.active.append(list(riga))
    libro.save(percorso)
    return percorso


def leggi_report(scenario):
    return json.loads((scenario["tmp"] / "report.json").read_text(encoding="utf-8"))


ATTESO = {
    "000020": (False, None),
    "000025": (True, "000020"),
    "000026": (True, "000020"),
    "PC0001": (False, None),
}


def test_importa_il_file_generato_e_riesecuzione_senza_modifiche(scenario):
    percorso = scenario["tmp"] / "cottura.xlsx"
    scrivi_excel(classifica_cottura(ALIMENTI), percorso)

    primo = modulo.importa_cottura(percorso)
    secondo = modulo.importa_cottura(percorso)

    assert scenario["righe_db"]() == ATTESO
    assert primo["stato"] == "importato"
    assert primo["righe_creati"] == {"cottura_alimento": 4}
    assert primo["alimenti_cotti"] == 2
    assert secondo["righe_creati"] == {"cottura_alimento": 0}
    assert secondo["righe_invariati"] == {"cottura_alimento": 4}
    report = leggi_report(scenario)
    assert report["esito_transazione"] == "commit"
    assert report["controlli"]["persistenza"]["esito"] == "superato"


def test_dry_run_non_scrive(scenario):
    percorso = scrivi_file(scenario["tmp"] / "cottura.xlsx", VALIDE)

    riepilogo = modulo.importa_cottura(percorso, dry_run=True)

    assert riepilogo["stato"] == "validato"
    assert riepilogo["righe_da_creare"] == {"cottura_alimento": 4}
    assert scenario["righe_db"]() == {}
    assert leggi_report(scenario)["esito_transazione"] == "sola_lettura"


def test_aggiorna_solo_le_righe_cambiate(scenario):
    modulo.importa_cottura(scrivi_file(scenario["tmp"] / "prima.xlsx", VALIDE))
    modificate = [riga if riga[0] != "000026" else ("000026", "x", 0, None) for riga in VALIDE]

    riepilogo = modulo.importa_cottura(scrivi_file(scenario["tmp"] / "dopo.xlsx", modificate))

    assert riepilogo["righe_aggiornati"] == {"cottura_alimento": 1}
    assert riepilogo["righe_invariati"] == {"cottura_alimento": 3}
    assert scenario["righe_db"]()["000026"] == (False, None)


@pytest.mark.regression
def test_codici_numerici_riprendono_gli_zeri_iniziali(scenario):
    numeriche = [(20, "", 0, None), (25, "", 1, 20), ("26", "", 1, "20"), ("PC0001", "", 0, None)]

    modulo.importa_cottura(scrivi_file(scenario["tmp"] / "cottura.xlsx", numeriche))

    assert scenario["righe_db"]() == ATTESO


def sostituisci(codice, nuova):
    return [nuova if riga[0] == codice else riga for riga in VALIDE]


@pytest.mark.parametrize(
    ("righe", "messaggio"),
    [
        pytest.param(sostituisci("000025", ("000025", "", 2, "000020")), "0 o 1", id="stato-non-ammesso"),
        pytest.param(sostituisci("000025", ("000025", "", None, "000020")), "0 o 1", id="stato-vuoto"),
        pytest.param(sostituisci("000025", ("000025", "", 1, None)), "cotto senza", id="cotto-senza-crudo"),
        pytest.param(sostituisci("PC0001", ("PC0001", "", 0, "000020")), "non cotto ma con", id="crudo-su-non-cotto"),
        pytest.param(sostituisci("000025", ("000025", "", 1, "000025")), "sé stesso", id="auto-riferito"),
        pytest.param(sostituisci("000026", ("000026", "", 1, "000025")), "a sua volta cotto", id="crudo-cotto"),
        pytest.param(sostituisci("000025", ("000025", "", 1, "000099")), "assente nel file", id="crudo-assente"),
        pytest.param(VALIDE + [VALIDE[0]], "più volte", id="duplicato"),
        pytest.param(sostituisci("PC0001", ("PC-01", "", 0, None)), "codice non valido", id="codice-non-valido"),
        pytest.param(VALIDE[:-1], "assente nel file", id="alimento-mancante-nel-file"),
        pytest.param(VALIDE + [("999999", "", 0, None)], "assente in anagrafica", id="alimento-non-in-anagrafica"),
    ],
)
def test_file_non_valido_bloccato_senza_scritture(scenario, righe, messaggio):
    modulo.importa_cottura(scrivi_file(scenario["tmp"] / "prima.xlsx", VALIDE))

    with pytest.raises(modulo.ErroreCottura, match=messaggio):
        modulo.importa_cottura(scrivi_file(scenario["tmp"] / "errato.xlsx", righe))

    assert scenario["righe_db"]() == ATTESO
    report = leggi_report(scenario)
    assert report["stato"] == "errore"
    assert report["commit_eseguito"] is False
    assert report["errori"][0]["problemi"]


@pytest.mark.parametrize(
    ("argomenti", "messaggio"),
    [
        pytest.param({"colonne": ("codice_alimento", "stato_cottura")}, "Colonne obbligatorie", id="colonna-mancante"),
        pytest.param({"foglio": "altro"}, "Foglio 'cottura' assente", id="foglio-mancante"),
    ],
)
def test_struttura_del_file_verificata(scenario, argomenti, messaggio):
    percorso = scrivi_file(scenario["tmp"] / "errato.xlsx", [], **argomenti)

    with pytest.raises(modulo.ErroreCottura, match=messaggio):
        modulo.importa_cottura(percorso)

    assert scenario["righe_db"]() == {}


def test_file_vuoto_bloccato(scenario):
    with pytest.raises(modulo.ErroreCottura, match="Nessuna riga"):
        modulo.importa_cottura(scrivi_file(scenario["tmp"] / "vuoto.xlsx", []))


@pytest.mark.unit
@pytest.mark.parametrize(
    ("valore", "atteso"),
    [(20, "000020"), (20.0, "000020"), (" 000020 ", "000020"), ("PC0001", "PC0001"), ("", None), (None, None)],
)
def test_normalizza_codice(valore, atteso):
    assert modulo.normalizza_codice(valore) == atteso


@pytest.mark.unit
@pytest.mark.parametrize("valore", [True, 1.5, "PC01", "1234567", "abc123"])
def test_normalizza_codice_rifiuta_valori_non_validi(valore):
    with pytest.raises(ValueError):
        modulo.normalizza_codice(valore)
