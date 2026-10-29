"""Verifiche dell'importatore dei corpi su database SQLite isolato."""

import csv
import json
import sys

import pandas as pd
import pytest
from sqlalchemy import create_engine, event, func, select
from sqlalchemy.orm import sessionmaker

from app.core.database import Base
from app.models.alimenti import Angrafica_alimenti, Corponutriente
from database.seeds import import_corpi_crea as modulo
from database.seeds.import_anagrafica_crea import leggi_anagrafica
from database.seeds import report_importazione


pytestmark = pytest.mark.integration


@pytest.fixture
def scenario(monkeypatch, tmp_path):
    motore = create_engine("sqlite+pysqlite:///:memory:")
    with motore.connect() as connessione:
        connessione.exec_driver_sql("PRAGMA foreign_keys=ON")
    Base.metadata.create_all(motore)
    sessioni = sessionmaker(bind=motore, autoflush=False)
    codici = ("000001", "PC0001")
    righe = [{
        "nome_alimento": f"Alimento {codice}", "Categoria": "Categoria",
        "Codice Alimento": codice, "Nome Scientifico": "", "English Name": "",
        "Parte Edibile": "100%", "Porzione": "80 g", "Informazioni": "",
        "Numero Campioni": "1",
    } for codice in codici]
    percorso = tmp_path / "foods.csv"

    def scrivi_anagrafica():
        with percorso.open("w", encoding="utf-8", newline="") as file:
            scrittore = csv.DictWriter(file, fieldnames=list(righe[0]))
            scrittore.writeheader()
            scrittore.writerows(righe)

    scrivi_anagrafica()
    composizioni = {}
    for codice in codici:
        tipi = ["corponutriente"]
        if codice == codici[0]:
            tipi += list(modulo.CORPI_FACOLTATIVI) + ["corpograssi"]
        composizioni[codice] = pd.DataFrame([{
            "codice_alimento": codice, "tipo_nutriente": tipo,
            "porzione_quantita": 80.0, "porzione_unita": "g",
        } for tipo in tipi])
    letture = []

    def estrai(codice):
        letture.append(codice)
        return composizioni[codice].copy()

    monkeypatch.setattr(modulo, "leggi_anagrafica", lambda limite=None: leggi_anagrafica(
        percorso=percorso, limite=limite,
    ))
    monkeypatch.setattr(modulo, "estrazione_dati_alimento", estrai)
    monkeypatch.setattr(modulo, "SessionLocal", sessioni)
    monkeypatch.setattr(modulo, "REPORT_FILE", tmp_path / "report.json")
    with sessioni.begin() as sessione:
        for codice in codici:
            sessione.add(Angrafica_alimenti(
                codice_alimento=codice, nome_alimento=f"Alimento {codice}",
                categoria="Categoria", corponutriente=Corponutriente(
                    quantita_porzione_standard=80.0, unita_porzione_standard="g",
                ),
            ))
    yield {
        "motore": motore, "sessioni": sessioni, "codici": codici,
        "righe": righe, "scrivi_anagrafica": scrivi_anagrafica,
        "composizioni": composizioni, "letture": letture,
    }
    motore.dispose()


def conteggi(sessioni):
    with sessioni() as sessione:
        return {modello.__tablename__: sessione.scalar(
            select(func.count()).select_from(modello)
        ) for modello in modulo.CORPI_FACOLTATIVI.values()}


def test_importa_solo_classi_presenti_e_riesegue_senza_duplicati(scenario):
    primo = modulo.importa_corpi()
    assert primo["commit_eseguito"] and primo["corponutriente_verificati"] == 2
    assert set(primo["corpi_creati"].values()) == {1}
    with scenario["sessioni"]() as sessione:
        for modello in modulo.CORPI_FACOLTATIVI.values():
            corpo = sessione.scalars(select(modello)).one()
            assert corpo.codice_alimento == "000001"
            assert (corpo.quantita_riferimento, corpo.unita_riferimento) == (100, "g")
            assert (corpo.quantita_porzione_standard, corpo.unita_porzione_standard) == (80, "g")
        assert sessione.scalar(select(func.count()).select_from(Corponutriente)) == 2
    secondo = modulo.importa_corpi()
    assert sum(secondo["corpi_creati"].values()) == 0
    assert sum(secondo["corpi_aggiornati"].values()) == 0
    assert set(secondo["corpi_invariati"].values()) == {1}
    assert set(conteggi(scenario["sessioni"]).values()) == {1}


def test_dry_run_prevede_il_caricamento_senza_eseguire_scritture(scenario):
    scritture = []

    def registra(conn, cursor, statement, parameters, context, executemany):
        if statement.lstrip().lower().startswith(("insert", "update", "delete")):
            scritture.append(statement)

    event.listen(scenario["motore"], "before_cursor_execute", registra)
    simulazione = modulo.importa_corpi(dry_run=True)
    assert simulazione["stato"] == "validato" and not simulazione["commit_eseguito"]
    assert simulazione["rollback_eseguito"]
    assert simulazione["esito_transazione"] == "sola_lettura"
    assert simulazione["controlli"]["ripartizione_piano"]["esito"] == "superato"
    assert simulazione["controlli"]["persistenza"]["esito"] == "non_eseguito"
    assert not scritture
    assert set(conteggi(scenario["sessioni"]).values()) == {0}
    assert sum(simulazione["corpi_creati"].values()) == 0
    reale = modulo.importa_corpi()
    assert simulazione["corpi_da_creare"] == reale["corpi_creati"]
    assert json.loads(modulo.REPORT_FILE.read_text(encoding="utf-8"))["stato"] == "importato"


def test_aggiorna_metadati_del_corpo_esistente_senza_ricrearlo(scenario):
    modello = modulo.CORPI_FACOLTATIVI["corpominerali"]
    with scenario["sessioni"].begin() as sessione:
        corpo = modello(codice_alimento="000001", quantita_riferimento=50,
                        quantita_porzione_standard=90, unita_porzione_standard="ml")
        sessione.add(corpo)
        sessione.flush()
        identificativo = corpo.id
    simulazione = modulo.importa_corpi(dry_run=True)
    assert simulazione["corpi_da_aggiornare"]["corpominerale"] == 1
    with scenario["sessioni"]() as sessione:
        assert sessione.get(modello, identificativo).quantita_porzione_standard == 90
    risultato = modulo.importa_corpi()
    assert risultato["corpi_aggiornati"]["corpominerale"] == 1
    assert risultato["corpi_creati"]["corpominerale"] == 0
    with scenario["sessioni"]() as sessione:
        corpo = sessione.scalars(select(modello)).one()
        assert corpo.id == identificativo
        assert (corpo.quantita_riferimento, corpo.quantita_porzione_standard, corpo.unita_porzione_standard) == (100, 80, "g")


def test_rollback_annulla_anche_insert_gia_eseguiti(scenario):
    inserimenti = []

    def interrompi(conn, cursor, statement, parameters, context, executemany):
        if statement.lstrip().lower().startswith("insert into corpo"):
            inserimenti.append(statement)
            if len(inserimenti) == 2:
                raise RuntimeError("Errore simulato dopo due inserimenti")

    event.listen(scenario["motore"], "after_cursor_execute", interrompi)
    with pytest.raises(RuntimeError, match="dopo due inserimenti"):
        modulo.importa_corpi()
    assert len(inserimenti) == 2
    assert set(conteggi(scenario["sessioni"]).values()) == {0}
    report = json.loads(modulo.REPORT_FILE.read_text(encoding="utf-8"))
    assert report["stato"] == "errore" and report["rollback_eseguito"]
    assert not report["commit_eseguito"] and sum(report["corpi_creati"].values()) == 0


@pytest.mark.parametrize("dry_run", [False, True])
@pytest.mark.parametrize("problema", ["alimento_assente", "nutriente_assente", "nutriente_discordante"])
def test_riferimenti_database_invalidi_bloccano_anche_la_simulazione(scenario, problema, dry_run):
    with scenario["sessioni"].begin() as sessione:
        alimento = sessione.get(Angrafica_alimenti, "PC0001")
        if problema == "alimento_assente":
            sessione.delete(alimento)
        elif problema == "nutriente_assente":
            sessione.delete(alimento.corponutriente)
        else:
            alimento.corponutriente.unita_porzione_standard = "ml"
    with pytest.raises(ValueError):
        modulo.importa_corpi(dry_run=dry_run)
    assert set(conteggi(scenario["sessioni"]).values()) == {0}
    report = json.loads(modulo.REPORT_FILE.read_text(encoding="utf-8"))
    assert report["stato"] == "errore" and report["errori"]


@pytest.mark.parametrize("campo,valore,messaggio", [
    ("porzione_quantita", pd.NA, "porzione incompleta"),
    ("porzione_unita", "", "porzione incompleta"),
    ("porzione_quantita", "NaN", "non valida"),
    ("porzione_quantita", "inf", "non valida"),
    ("porzione_quantita", 0, "positiva e finita"),
    ("porzione_unita", "unita_troppo_lunga", "10 caratteri"),
    ("tipo_nutriente", "corposconosciuto", "non supportata"),
    ("codice_alimento", "000002", "codice alimento discordante"),
])
def test_sorgenti_non_valide_non_creano_corpi(scenario, campo, valore, messaggio):
    frame = scenario["composizioni"]["000001"].astype(object)
    frame.loc[0, campo] = valore
    scenario["composizioni"]["000001"] = frame
    with pytest.raises(ValueError, match=messaggio):
        modulo.importa_corpi()
    assert set(conteggi(scenario["sessioni"]).values()) == {0}
    report = json.loads(modulo.REPORT_FILE.read_text(encoding="utf-8"))
    assert report["stato"] == "errore"
    assert report["fase"] == "validazione_sorgente"
    assert report["errori"][0]["codice_alimento"] == "000001"
    assert report["errori"][0]["numero_riga_csv"] == 2
    assert campo in report["errori"][0]["valori_sorgente"]


@pytest.mark.parametrize("discordanza", ["tra_righe", "anagrafica"])
def test_porzione_discordante_non_viene_scelta_arbitrariamente(scenario, discordanza):
    frame = scenario["composizioni"]["000001"]
    if discordanza == "tra_righe":
        frame.loc[0, "porzione_quantita"] = 90
    else:
        frame["porzione_quantita"] = 90
    with pytest.raises(ValueError, match="discordant"):
        modulo.importa_corpi()


def test_porzione_assente_conserva_null_e_produce_avviso(scenario):
    scenario["righe"][0]["Porzione"] = ""
    scenario["scrivi_anagrafica"]()
    scenario["composizioni"]["000001"][["porzione_quantita", "porzione_unita"]] = pd.NA
    with scenario["sessioni"].begin() as sessione:
        corpo = sessione.scalars(select(Corponutriente).where(Corponutriente.codice_alimento == "000001")).one()
        corpo.quantita_porzione_standard = None
        corpo.unita_porzione_standard = None
    risultato = modulo.importa_corpi()
    assert len(risultato["avvisi"]) == 1
    assert risultato["avvisi"][0]["codice_alimento"] == "000001"
    with scenario["sessioni"]() as sessione:
        for modello in modulo.CORPI_FACOLTATIVI.values():
            corpo = sessione.scalars(select(modello)).one()
            assert corpo.quantita_porzione_standard is None
            assert corpo.unita_porzione_standard is None


def test_limite_seleziona_solo_i_primi_alimenti(scenario):
    del scenario["composizioni"]["PC0001"]
    risultato = modulo.importa_corpi(limite=1)
    assert risultato["alimenti_analizzati"] == risultato["alimenti_trovati"] == 1
    assert scenario["letture"] == ["000001"]


@pytest.mark.parametrize("limite", [0, -1])
def test_limite_non_positivo_viene_rifiutato(scenario, limite):
    with pytest.raises(ValueError, match="maggiore di zero"):
        modulo.importa_corpi(limite=limite)
    assert not scenario["letture"]


@pytest.mark.parametrize("problema", ["vuota", "colonna_assente"])
def test_composizione_incompleta_viene_rifiutata(scenario, problema):
    frame = scenario["composizioni"]["000001"]
    scenario["composizioni"]["000001"] = (
        frame.iloc[:0] if problema == "vuota" else frame.drop(columns=["tipo_nutriente"])
    )
    with pytest.raises(ValueError, match="vuota|colonne mancanti"):
        modulo.importa_corpi()


@pytest.mark.parametrize("dry_run", [False, True])
def test_cli_distingue_operazioni_previste_e_confermate(scenario, monkeypatch, capsys, dry_run):
    argomenti = ["import_corpi_crea", "--limite", "1"]
    if dry_run:
        argomenti.append("--dry-run")
    monkeypatch.setattr(sys, "argv", argomenti)
    modulo.main()
    output = capsys.readouterr().out
    assert "1 alimenti" in output
    assert ("6 corpi da creare" if dry_run else "6 corpi creati") in output
    assert set(conteggi(scenario["sessioni"]).values()) == ({0} if dry_run else {1})


def test_trigger_che_altera_i_metadati_viene_rilevato_prima_del_commit(scenario):
    with scenario["motore"].begin() as connessione:
        connessione.exec_driver_sql("""
            CREATE TRIGGER altera_corpo AFTER INSERT ON corpominerale
            BEGIN
                UPDATE corpominerale SET quantita_porzione_standard = 999 WHERE id = NEW.id;
            END
        """)
    with pytest.raises(ValueError, match="Corpi persistiti diversi"):
        modulo.importa_corpi()
    assert set(conteggi(scenario["sessioni"]).values()) == {0}
    report = json.loads(modulo.REPORT_FILE.read_text(encoding="utf-8"))
    assert report["fase"] == "verifica_persistenza" and report["esito_transazione"] == "rollback"
    assert report["controlli"]["persistenza"]["esito"] == "fallito"
    differenza = report["controlli"]["persistenza"]["differenze"][0]
    assert differenza["atteso"]["quantita_porzione_standard"] == 80
    assert differenza["trovato"]["quantita_porzione_standard"] == 999


def test_errore_report_dopo_commit_non_viene_presentato_come_rollback(scenario, monkeypatch):
    modulo.REPORT_FILE.write_text('{"precedente": true}', encoding="utf-8")

    def fallisci(*args):
        raise PermissionError("Report occupato")

    monkeypatch.setattr(report_importazione.os, "replace", fallisci)
    with pytest.raises(report_importazione.ErroreScritturaReport) as catturato:
        modulo.importa_corpi()
    assert set(conteggi(scenario["sessioni"]).values()) == {1}
    assert catturato.value.riepilogo["esito_transazione"] == "commit"
    assert not catturato.value.riepilogo["rollback_eseguito"]
    assert json.loads(modulo.REPORT_FILE.read_text(encoding="utf-8")) == {"precedente": True}


def test_errore_sorgente_non_viene_nascosto_se_fallisce_il_report(scenario, monkeypatch):
    scenario["composizioni"]["000001"].loc[0, "tipo_nutriente"] = "non_supportata"

    def fallisci(*args):
        raise PermissionError("Report occupato")

    monkeypatch.setattr(report_importazione.os, "replace", fallisci)
    with pytest.raises(modulo.ErroreCorpi, match="non supportata") as catturato:
        modulo.importa_corpi()
    assert any("Report non salvato" in nota for nota in catturato.value.__notes__)
    assert set(conteggi(scenario["sessioni"]).values()) == {0}


def test_nan_numerico_nella_porzione_non_viene_trattato_come_cella_vuota(scenario):
    scenario["righe"][0]["Porzione"] = ""
    scenario["scrivi_anagrafica"]()
    scenario["composizioni"]["000001"]["porzione_quantita"] = float("nan")
    scenario["composizioni"]["000001"]["porzione_unita"] = pd.NA
    with pytest.raises(ValueError):
        modulo.importa_corpi()
    assert set(conteggi(scenario["sessioni"]).values()) == {0}


def test_corpi_fuori_dalla_sorgente_selezionata_vengono_segnalati_e_conservati(scenario):
    modello = modulo.CORPI_FACOLTATIVI["corpominerali"]
    with scenario["sessioni"].begin() as sessione:
        sessione.add(modello(codice_alimento="PC0001", quantita_porzione_standard=80,
                            unita_porzione_standard="g"))
    report = modulo.importa_corpi()
    assert report["controlli"]["persistenza"]["esito"] == "superato"
    assert report["controlli"]["persistenza"]["tabelle"]["corpominerale"]["fuori_sorgente"] == 1
    assert conteggi(scenario["sessioni"])["corpominerale"] == 2
