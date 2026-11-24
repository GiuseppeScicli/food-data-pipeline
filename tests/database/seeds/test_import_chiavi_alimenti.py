"""Verifiche dell'importatore delle chiavi degli alimenti su database SQLite isolato."""

import json

import pytest
from openpyxl import Workbook
from sqlalchemy import create_engine, event, select
from sqlalchemy.orm import sessionmaker

from app.core.database import Base
from app.models.alimenti import Angrafica_alimenti, Chiave, ChiaveAlimento
from chiavi.conteggio_chiavi import DiscrepanzaChiaviError
from database.seeds import import_chiavi_alimenti as modulo


pytestmark = pytest.mark.integration

COLONNE = ("codice_alimento", "nome_alimento", "chiave", "categoria", "chiave_proposta")
VALIDE = [
    ("000020", "Farro perlato, crudo", "Farro", "Cereali e derivati"),
    ("000025", "Farro perlato, cotto, bollito", "Farro", "Cereali e derivati"),
    ("002000", "Limoni", "Agrumi", "Frutta"),
    ("PC0001", "Prosciutto cotto", "Prosciutto", "Carni"),
]
ATTESO = {"000020": "Farro", "000025": "Farro", "002000": "Agrumi", "PC0001": "Prosciutto"}
DESCRIZIONI = [("Farro", "Cereale antico"), ("Agrumi", "  Frutti aspri  ")]  # Prosciutto senza
DESCRIZIONI_ATTESE = {"Farro": "Cereale antico", "Agrumi": "Frutti aspri", "Prosciutto": None}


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
            Angrafica_alimenti(codice_alimento=codice, nome_alimento=nome, categoria=categoria)
            for codice, nome, _, categoria in VALIDE
        ])
        sessione.commit()
    monkeypatch.setattr(modulo, "SessionLocal", sessioni)
    monkeypatch.setattr(modulo, "REPORT_FILE", tmp_path / "report.json")

    def stato_db():
        with sessioni() as sessione:
            assegnazioni = dict(sessione.execute(
                select(ChiaveAlimento.codice_alimento, Chiave.nome)
                .join(Chiave, Chiave.id == ChiaveAlimento.id_chiave)
            ).all())
            catalogo = dict(sessione.execute(select(Chiave.nome, Chiave.id)).all())
        return assegnazioni, catalogo

    def descrizioni_db():
        with sessioni() as sessione:
            return dict(sessione.execute(select(Chiave.nome, Chiave.descrizione)).all())

    yield {"stato_db": stato_db, "descrizioni_db": descrizioni_db, "tmp": tmp_path}
    motore.dispose()


def scrivi_file(percorso, righe, descrizioni=DESCRIZIONI):
    """Chiave nuova in chiave_proposta; la colonna chiave (vecchia) è ignorata."""
    libro = Workbook()
    libro.active.title = "complessivo"
    libro.active.append(COLONNE)
    for codice, nome, chiave, categoria in righe:
        libro.active.append([codice, nome, "Vecchia", categoria, chiave])
    foglio = libro.create_sheet("descrizioni")
    foglio.append(("chiave", "descrizione"))
    for riga in descrizioni:
        foglio.append(list(riga))
    libro.save(percorso)
    return percorso


def leggi_report(scenario):
    return json.loads((scenario["tmp"] / "report.json").read_text(encoding="utf-8"))


def con_chiave(codice, chiave, righe=VALIDE):
    return [(c, n, chiave if c == codice else k, cat) for c, n, k, cat in righe]


def test_importa_e_riesecuzione_senza_modifiche(scenario):
    percorso = scrivi_file(scenario["tmp"] / "chiavi.xlsx", VALIDE)

    primo = modulo.importa_chiavi(percorso)
    _, catalogo_dopo_primo = scenario["stato_db"]()
    secondo = modulo.importa_chiavi(percorso)

    assegnazioni, catalogo = scenario["stato_db"]()
    assert assegnazioni == ATTESO
    assert catalogo == catalogo_dopo_primo
    assert set(catalogo) == {"Farro", "Agrumi", "Prosciutto"}
    assert scenario["descrizioni_db"]() == DESCRIZIONI_ATTESE
    assert primo["chiavi_senza_descrizione"] == ["Prosciutto"]
    assert primo["stato"] == "importato"
    assert primo["righe_creati"] == {"chiave": 3, "chiave_alimento": 4}
    assert secondo["righe_creati"] == {"chiave": 0, "chiave_alimento": 0}
    assert secondo["righe_aggiornati"] == {"chiave": 0, "chiave_alimento": 0}
    assert secondo["righe_invariati"] == {"chiave": 3, "chiave_alimento": 4}
    report = leggi_report(scenario)
    assert report["esito_transazione"] == "commit"
    assert report["controlli"]["persistenza"]["esito"] == "superato"


def test_dry_run_non_scrive(scenario):
    percorso = scrivi_file(scenario["tmp"] / "chiavi.xlsx", VALIDE)

    riepilogo = modulo.importa_chiavi(percorso, dry_run=True)

    assert riepilogo["stato"] == "validato"
    assert riepilogo["righe_da_creare"] == {"chiave": 3, "chiave_alimento": 4}
    assert scenario["stato_db"]() == ({}, {})
    assert leggi_report(scenario)["esito_transazione"] == "sola_lettura"


def test_cambio_chiave_di_un_alimento(scenario):
    modulo.importa_chiavi(scrivi_file(scenario["tmp"] / "prima.xlsx", VALIDE))
    _, prima = scenario["stato_db"]()

    riepilogo = modulo.importa_chiavi(
        scrivi_file(scenario["tmp"] / "dopo.xlsx", con_chiave("000025", "Agrumi"))
    )

    assegnazioni, catalogo = scenario["stato_db"]()
    assert assegnazioni["000025"] == "Agrumi"
    assert catalogo == prima  # nessuna chiave creata o eliminata, id invariati
    assert riepilogo["righe_aggiornati"] == {"chiave": 0, "chiave_alimento": 1}
    assert riepilogo["chiavi_eliminate"] == []


def test_chiave_rinominata_crea_la_nuova_ed_elimina_la_vecchia(scenario):
    modulo.importa_chiavi(scrivi_file(scenario["tmp"] / "prima.xlsx", VALIDE))
    _, prima = scenario["stato_db"]()

    rinominate = con_chiave("PC0001", "Salumi")
    riepilogo = modulo.importa_chiavi(scrivi_file(scenario["tmp"] / "dopo.xlsx", rinominate))

    assegnazioni, catalogo = scenario["stato_db"]()
    assert assegnazioni["PC0001"] == "Salumi"
    assert "Prosciutto" not in catalogo
    assert catalogo["Farro"] == prima["Farro"]
    assert riepilogo["righe_creati"]["chiave"] == 1
    assert riepilogo["chiavi_eliminate"] == ["Prosciutto"]


def test_descrizione_cambiata_aggiorna_solo_la_chiave(scenario):
    modulo.importa_chiavi(scrivi_file(scenario["tmp"] / "prima.xlsx", VALIDE))
    _, prima = scenario["stato_db"]()
    nuove = [("Farro", "Cereale antico"), ("Prosciutto", "Salume cotto")]  # Agrumi tolta

    riepilogo = modulo.importa_chiavi(scrivi_file(scenario["tmp"] / "dopo.xlsx", VALIDE, nuove))

    assert scenario["descrizioni_db"]() == {
        "Farro": "Cereale antico", "Agrumi": None, "Prosciutto": "Salume cotto",
    }
    assert scenario["stato_db"]()[1] == prima  # stessi id
    assert riepilogo["righe_aggiornati"] == {"chiave": 2, "chiave_alimento": 0}
    assert riepilogo["righe_invariati"] == {"chiave": 1, "chiave_alimento": 4}
    assert leggi_report(scenario)["controlli"]["persistenza"]["esito"] == "superato"


def test_scambio_di_chiavi_tra_alimenti(scenario):
    modulo.importa_chiavi(scrivi_file(scenario["tmp"] / "prima.xlsx", VALIDE))
    scambiate = con_chiave("002000", "Prosciutto", con_chiave("PC0001", "Agrumi"))

    modulo.importa_chiavi(scrivi_file(scenario["tmp"] / "dopo.xlsx", scambiate))

    assegnazioni, _ = scenario["stato_db"]()
    assert assegnazioni["002000"] == "Prosciutto"
    assert assegnazioni["PC0001"] == "Agrumi"


@pytest.mark.parametrize(
    ("righe", "messaggio"),
    [
        pytest.param(con_chiave("000025", "farro"), "solo per maiuscole", id="maiuscole"),
        pytest.param(con_chiave("000025", "Farro "), "spazi all'inizio o alla fine", id="spazio-finale"),
        pytest.param(con_chiave("000025", None), "senza chiave", id="chiave-vuota"),
        pytest.param(VALIDE[:-1], "non nell'Excel", id="alimento-mancante"),
        pytest.param(VALIDE + [("999999", "Nuovo", "X", "")], "non presente nel database", id="non-in-anagrafica"),
        pytest.param(VALIDE + [VALIDE[0]], "duplicato", id="duplicato"),
        pytest.param(
            [("000020", "Farro perlato crudo", "Farro", "")] + VALIDE[1:], "nome diverso", id="nome-diverso",
        ),
    ],
)
def test_file_non_valido_bloccato_senza_scritture(scenario, righe, messaggio):
    modulo.importa_chiavi(scrivi_file(scenario["tmp"] / "prima.xlsx", VALIDE))
    prima = scenario["stato_db"]()

    with pytest.raises(DiscrepanzaChiaviError, match=messaggio):
        modulo.importa_chiavi(scrivi_file(scenario["tmp"] / "errato.xlsx", righe))

    assert scenario["stato_db"]() == prima
    report = leggi_report(scenario)
    assert report["stato"] == "errore"
    assert report["commit_eseguito"] is False
    assert report["errori"][0]["problemi"]


@pytest.mark.parametrize(
    ("descrizioni", "messaggio"),
    [
        pytest.param(DESCRIZIONI + [("Riso", "x")], "'Riso' non usata", id="chiave-non-usata"),
        pytest.param(DESCRIZIONI + [("Farro", "x")], "'Farro' duplicata", id="chiave-duplicata"),
    ],
)
def test_descrizioni_non_valide_bloccate_senza_scritture(scenario, descrizioni, messaggio):
    modulo.importa_chiavi(scrivi_file(scenario["tmp"] / "prima.xlsx", VALIDE))
    prima = scenario["stato_db"](), scenario["descrizioni_db"]()

    with pytest.raises(DiscrepanzaChiaviError, match=messaggio):
        modulo.importa_chiavi(scrivi_file(scenario["tmp"] / "errato.xlsx", VALIDE, descrizioni))

    assert (scenario["stato_db"](), scenario["descrizioni_db"]()) == prima
    assert leggi_report(scenario)["commit_eseguito"] is False


def test_colonna_mancante_bloccata(scenario):
    percorso = scenario["tmp"] / "errato.xlsx"
    libro = Workbook()
    libro.active.title = "complessivo"
    libro.active.append(("codice_alimento", "nome_alimento", "chiave"))
    libro.active.append(("000020", "Farro perlato, crudo", "Farro"))
    libro.save(percorso)

    with pytest.raises(DiscrepanzaChiaviError, match="colonne mancanti"):
        modulo.importa_chiavi(percorso)

    assert scenario["stato_db"]() == ({}, {})


def test_file_vuoto_bloccato(scenario):
    with pytest.raises(DiscrepanzaChiaviError, match="nessun alimento"):
        modulo.importa_chiavi(scrivi_file(scenario["tmp"] / "vuoto.xlsx", []))
