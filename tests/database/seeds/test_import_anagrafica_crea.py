"""Verifiche dell'importatore dell'anagrafica CREA su database SQLite isolato."""

import csv
import json
import sys

import pytest
from sqlalchemy import create_engine, event, func, select
from sqlalchemy.orm import sessionmaker

from app.core.database import Base
from app.models.alimenti import Angrafica_alimenti, Corponutriente
from database.seeds import import_anagrafica_crea as modulo


pytestmark = pytest.mark.integration

COLONNE = [
    "nome_alimento", "Categoria", "Codice Alimento", "Nome Scientifico", "English Name",
    "Parte Edibile", "Porzione", "Informazioni", "Numero Campioni",
]


def riga(codice, **valori):
    base = {
        "nome_alimento": f"Alimento {codice}", "Categoria": "Cereali", "Codice Alimento": codice,
        "Nome Scientifico": "", "English Name": "", "Parte Edibile": "100%",
        "Porzione": "80 g", "Informazioni": "", "Numero Campioni": "1",
    }
    base.update(valori)
    return base


def scrivi_csv(percorso, righe, colonne=COLONNE):
    with percorso.open("w", encoding="utf-8", newline="") as file:
        scrittore = csv.DictWriter(file, fieldnames=colonne, extrasaction="ignore")
        scrittore.writeheader()
        scrittore.writerows(righe)
    return percorso


@pytest.fixture
def scenario(monkeypatch, tmp_path):
    motore = create_engine("sqlite+pysqlite:///:memory:")
    with motore.connect() as connessione:
        connessione.exec_driver_sql("PRAGMA foreign_keys=ON")
    Base.metadata.create_all(motore)
    sessioni = sessionmaker(bind=motore, autoflush=False)
    monkeypatch.setattr(modulo, "SessionLocal", sessioni)
    monkeypatch.setattr(modulo, "REPORT_FILE", tmp_path / "report.json")
    yield {"motore": motore, "sessioni": sessioni, "percorso": tmp_path / "foods.csv"}
    motore.dispose()


def conteggi(sessioni):
    with sessioni() as sessione:
        return (
            sessione.scalar(select(func.count()).select_from(Angrafica_alimenti)),
            sessione.scalar(select(func.count()).select_from(Corponutriente)),
        )


def test_importa_alimenti_convertendo_i_campi_sorgente(scenario):
    percorso = scrivi_csv(scenario["percorso"], [
        riga(
            "000001", nome_alimento="  Pane   di grano ", **{
                "Nome Scientifico": "Triticum", "English Name": "Bread", "Parte Edibile": "85,5 %",
                "Porzione": "50,5 g", "Informazioni": "Cotto", "Numero Campioni": "3",
            },
        ),
        riga("000002", **{"Parte Edibile": "", "Porzione": "", "Numero Campioni": "vari lotti"}),
    ])

    riepilogo = modulo.importa_anagrafica(percorso)

    with scenario["sessioni"]() as sessione:
        pane = sessione.get(Angrafica_alimenti, "000001")
        assert (pane.nome_alimento, pane.nome_scientifico, pane.nome_inglese) == ("Pane di grano", "Triticum", "Bread")
        assert (pane.Informazioni, pane.categoria) == ("Cotto", "Cereali")
        assert (pane.parte_edibile, pane.numero_campioni) == (85.5, 3)
        corpo = pane.corponutriente
        assert (corpo.quantita_riferimento, corpo.unita_riferimento) == (100.0, "g")
        assert (corpo.quantita_porzione_standard, corpo.unita_porzione_standard) == (50.5, "g")
        vuoto = sessione.get(Angrafica_alimenti, "000002")
        assert (vuoto.nome_scientifico, vuoto.parte_edibile, vuoto.numero_campioni) == (None, None, None)
        assert vuoto.corponutriente.quantita_porzione_standard is None
        assert vuoto.corponutriente.unita_porzione_standard is None
    assert riepilogo["alimenti_creati"] == 2 and riepilogo["corpi_nutriente_creati"] == 2
    assert [a["codice_alimento"] for a in riepilogo["avvisi"]] == ["000002"]
    assert riepilogo["avvisi"][0]["valore_sorgente"] == "vari lotti"
    assert json.loads(modulo.REPORT_FILE.read_text(encoding="utf-8")) == riepilogo


def test_riesecuzione_aggiorna_senza_duplicare_ne_ricreare_il_corpo(scenario):
    percorso = scrivi_csv(scenario["percorso"], [riga("000001"), riga("000002")])
    modulo.importa_anagrafica(percorso)
    with scenario["sessioni"]() as sessione:
        id_corpo = sessione.get(Angrafica_alimenti, "000001").corponutriente.id

    scrivi_csv(percorso, [
        riga("000001", nome_alimento="Nuovo nome", Porzione="", **{"Nome Scientifico": ""}),
        riga("000002"),
    ])
    secondo = modulo.importa_anagrafica(percorso)

    assert conteggi(scenario["sessioni"]) == (2, 2)
    assert (secondo["alimenti_creati"], secondo["alimenti_aggiornati"]) == (0, 2)
    assert secondo["corpi_nutriente_creati"] == 0
    with scenario["sessioni"]() as sessione:
        alimento = sessione.get(Angrafica_alimenti, "000001")
        assert alimento.nome_alimento == "Nuovo nome"
        assert alimento.corponutriente.id == id_corpo
        assert alimento.corponutriente.quantita_porzione_standard is None


def test_dry_run_valida_senza_scrivere(scenario):
    percorso = scrivi_csv(scenario["percorso"], [riga("000001"), riga("000002")])
    scritture = []

    def registra(conn, cursor, statement, parameters, context, executemany):
        if statement.lstrip().lower().startswith(("insert", "update", "delete")):
            scritture.append(statement)

    event.listen(scenario["motore"], "before_cursor_execute", registra)
    riepilogo = modulo.importa_anagrafica(percorso, dry_run=True)

    assert riepilogo["stato"] == "validato" and riepilogo["alimenti_validati"] == 2
    assert riepilogo["alimenti_creati"] == 0
    assert not scritture and conteggi(scenario["sessioni"]) == (0, 0)
    assert json.loads(modulo.REPORT_FILE.read_text(encoding="utf-8"))["stato"] == "validato"


def test_limite_importa_solo_i_primi_alimenti(scenario):
    percorso = scrivi_csv(scenario["percorso"], [riga("000001"), riga("000002"), riga("000003")])

    riepilogo = modulo.importa_anagrafica(percorso, limite=2)

    assert riepilogo["alimenti_validati"] == 2
    assert conteggi(scenario["sessioni"]) == (2, 2)


def test_errore_durante_la_scrittura_annulla_l_intera_transazione(scenario):
    percorso = scrivi_csv(scenario["percorso"], [riga("000001"), riga("000002")])

    def fallisci(conn, cursor, statement, parameters, context, executemany):
        if statement.lstrip().lower().startswith("insert into corponutriente"):
            raise RuntimeError("errore simulato")

    event.listen(scenario["motore"], "before_cursor_execute", fallisci)
    with pytest.raises(RuntimeError, match="errore simulato"):
        modulo.importa_anagrafica(percorso)

    event.remove(scenario["motore"], "before_cursor_execute", fallisci)
    assert conteggi(scenario["sessioni"]) == (0, 0)
    assert not modulo.REPORT_FILE.exists()


@pytest.mark.parametrize("righe,messaggio", [
    ([riga("00001")], "Codice Alimento deve avere 6 caratteri"),
    ([riga("0000001")], "Codice Alimento deve avere 6 caratteri"),
    ([riga("000001"), riga("000001")], "Codice Alimento duplicato"),
    ([riga("000001", nome_alimento="  ")], "nome_alimento obbligatorio"),
    ([riga("000001", Categoria="")], "Categoria obbligatoria"),
    ([riga("000001", **{"Parte Edibile": "metà"})], "Parte Edibile non valida"),
    ([riga("000001", **{"Parte Edibile": "85"})], "Parte Edibile non valida"),
    ([riga("000001", Porzione="80")], "Porzione non valida"),
    ([riga("000001", Porzione="g 80")], "Porzione non valida"),
    ([], "Nessun alimento disponibile"),
])
def test_sorgente_non_valida_blocca_l_import_senza_scritture(scenario, righe, messaggio):
    percorso = scrivi_csv(scenario["percorso"], righe)

    with pytest.raises(ValueError, match=messaggio):
        modulo.importa_anagrafica(percorso)

    assert conteggi(scenario["sessioni"]) == (0, 0)
    assert not modulo.REPORT_FILE.exists()


def test_colonne_obbligatorie_mancanti_vengono_elencate(scenario):
    percorso = scrivi_csv(scenario["percorso"], [riga("000001")], colonne=COLONNE[:-2])

    with pytest.raises(ValueError, match="Colonne obbligatorie mancanti: Informazioni, Numero Campioni"):
        modulo.importa_anagrafica(percorso)


def test_errore_riporta_la_riga_del_file(scenario):
    percorso = scrivi_csv(scenario["percorso"], [riga("000001"), riga("000002", Porzione="tanto")])

    with pytest.raises(ValueError, match="^Riga 3: Porzione non valida"):
        modulo.importa_anagrafica(percorso)


@pytest.mark.parametrize("dry_run", [False, True])
def test_cli_usa_il_file_indicato_e_riporta_l_esito(scenario, monkeypatch, capsys, dry_run):
    percorso = scrivi_csv(scenario["percorso"], [riga("000001"), riga("000002", **{"Numero Campioni": "n.d."})])
    argomenti = ["import_anagrafica_crea", "--file", str(percorso)] + (["--dry-run"] if dry_run else [])
    monkeypatch.setattr(sys, "argv", argomenti)

    modulo.main()

    stato = "validato" if dry_run else "importato"
    assert capsys.readouterr().out.strip() == f"{stato}: 2 alimenti, 1 avvisi."
    assert conteggi(scenario["sessioni"]) == ((0, 0) if dry_run else (2, 2))


@pytest.mark.parametrize("limite", ["0", "-1"])
def test_cli_rifiuta_limite_non_positivo(scenario, monkeypatch, limite):
    percorso = scrivi_csv(scenario["percorso"], [riga("000001")])
    monkeypatch.setattr(sys, "argv", ["import_anagrafica_crea", "--file", str(percorso), "--limite", limite])

    with pytest.raises(SystemExit):
        modulo.main()
    assert conteggi(scenario["sessioni"]) == (0, 0)
