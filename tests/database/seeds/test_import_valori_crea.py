"""Verifiche di conversione e persistenza dei valori su database isolato."""

import csv
import json
import sys

import pandas as pd
import pytest
from sqlalchemy import create_engine, event, func, select
from sqlalchemy.orm import sessionmaker

from app.core.database import Base
from app.models.alimenti import Angrafica_alimenti, Corponutriente, Tecnica
from database.seeds import import_valori_crea as modulo
from database.seeds.import_anagrafica_crea import leggi_anagrafica
from database.seeds import report_importazione


pytestmark = pytest.mark.integration


def riga(codice="000001", tipo="corponutriente", descrizione="Proteine (g)", **campi):
    return {
        "codice_alimento": codice, "tipo_nutriente": tipo, "descrizione": descrizione,
        "unita_misura": "g", "valore_100g": "14.6", "min": "", "max": "",
        "valore_porzione": "11.7", "porzione_quantita": 80.0,
        "porzione_unita": "g", "origine_dato": " A ", "metodiche": "Analisi",
        "referenze": " R1  R2 ", **campi,
    }


@pytest.fixture
def scenario(monkeypatch, tmp_path):
    motore = create_engine("sqlite+pysqlite:///:memory:")
    with motore.connect() as connessione:
        connessione.exec_driver_sql("PRAGMA foreign_keys=ON")
    Base.metadata.create_all(motore)
    sessioni = sessionmaker(bind=motore, autoflush=False)
    righe_anagrafica = [{
        "nome_alimento": codice, "Categoria": "Categoria", "Codice Alimento": codice,
        "Nome Scientifico": "", "English Name": "", "Parte Edibile": "100%",
        "Porzione": "80 g", "Informazioni": "", "Numero Campioni": "1",
    } for codice in ("000001", "PC0001")]
    percorso = tmp_path / "foods.csv"

    def scrivi_anagrafica():
        with percorso.open("w", encoding="utf-8", newline="") as file:
            scrittore = csv.DictWriter(file, fieldnames=list(righe_anagrafica[0]))
            scrittore.writeheader()
            scrittore.writerows(righe_anagrafica)

    scrivi_anagrafica()
    prima = [
        riga(min="10", max="20"),
        riga(tipo="corpominerali", descrizione="Sodio (mg)", unita_misura="mg",
             valore_100g="0", valore_porzione="0", metodiche=""),
        riga(tipo="corpovitamine", descrizione="Vitamina C (mg)", unita_misura="mg",
             valore_100g="tr", valore_porzione="tr"),
        riga(tipo="corpoaminoacidi", descrizione="Aminoacido limitante", unita_misura="",
             valore_100g="Lisina", valore_porzione="Leucina", metodiche=""),
        riga(tipo="corpoaminoacidi", descrizione="Isoleucina", unita_misura="",
             valore_100g="1,2", valore_porzione=""),
        riga(tipo="corpograssi", descrizione="Grasso", valore_100g="2",
             valore_porzione="1.7", min="1"),
        riga(tipo="corpozuccheri", descrizione="Zucchero", valore_100g="",
             valore_porzione="", min="0.2"),
        riga(tipo="corpoaltri", descrizione="Fitosteroli (mg)", unita_misura="mg",
             valore_100g="100", valore_porzione="80"),
    ]
    prima.append(prima[5].copy())
    composizioni = {"000001": prima, "PC0001": [
        riga(codice="PC0001", descrizione="Acqua (g)", valore_100g="90",
             valore_porzione="72", metodiche="Drying"),
    ]}
    letture = []

    def estrai(codice):
        letture.append(codice)
        return pd.DataFrame(composizioni[codice])

    monkeypatch.setattr(modulo, "leggi_anagrafica", lambda limite=None: leggi_anagrafica(
        percorso=percorso, limite=limite,
    ))
    monkeypatch.setattr(modulo, "estrazione_dati_alimento", estrai)
    monkeypatch.setattr(modulo, "SessionLocal", sessioni)
    monkeypatch.setattr(modulo, "REPORT_FILE", tmp_path / "report.json")
    with sessioni.begin() as sessione:
        for codice in composizioni:
            sessione.add(Angrafica_alimenti(
                codice_alimento=codice, nome_alimento=codice, categoria="Categoria",
                corponutriente=Corponutriente(
                    quantita_porzione_standard=80, unita_porzione_standard="g",
                ),
            ))
        sessione.flush()
        for modello in modulo.CORPI_FACOLTATIVI.values():
            sessione.add(modello(codice_alimento="000001", quantita_porzione_standard=80,
                                 unita_porzione_standard="g"))
        elementi = set()
        for righe in composizioni.values():
            for dati in righe:
                chiave = dati["tipo_nutriente"], dati["descrizione"]
                if chiave in elementi:
                    continue
                elementi.add(chiave)
                catalogo = modulo.CATALOGHI[chiave[0]]
                sessione.add(catalogo.modello(**{
                    catalogo.attributo_nome: chiave[1],
                    "unita_di_misura": dati["unita_misura"] or "Non specificata",
                }))
        sessione.add_all([Tecnica(tipo_tecnica=nome) for nome in (
            "Analisi", "Non specificata", "Drying",
        )])
    yield {
        "motore": motore, "sessioni": sessioni, "composizioni": composizioni,
        "anagrafica": righe_anagrafica, "scrivi_anagrafica": scrivi_anagrafica,
        "letture": letture,
    }
    motore.dispose()


def conteggi(sessioni):
    with sessioni() as sessione:
        return {modello.__tablename__: sessione.scalar(select(func.count()).select_from(modello))
                for modello in modulo.MODELLI_VALORI.values()}


def test_importa_tutte_le_classi_conservando_risultati_limiti_e_metadati(scenario):
    report = modulo.importa_valori()
    assert report["commit_eseguito"] and report["alimenti_trovati"] == 2
    assert report["righe_sorgente"] == 10 and report["misurazioni_uniche"] == 9
    assert sum(report["valori_creati"].values()) == 9
    assert len(report["duplicati_identici"]) == 1
    duplicato = report["duplicati_identici"][0]
    assert (duplicato["prima_riga_csv"], duplicato["numero_riga_csv"]) == (7, 10)
    assert report["righe_senza_risultati"] == 1
    with scenario["sessioni"]() as sessione:
        macro = sessione.scalars(select(modulo.Valore_macronutriente).join(Corponutriente).where(
            Corponutriente.codice_alimento == "000001",
        )).one()
        assert (macro.valore, macro.min, macro.max, macro.valore_porzione) == (14.6, 10, 20, 11.7)
        assert macro.valore_testuale is None and macro.valore_porzione_testuale is None
        assert macro.origine_dato == "A" and macro.referenze == "R1 R2"
        minerale = sessione.scalars(select(modulo.Valore_minerale)).one()
        assert minerale.valore == minerale.valore_porzione == 0
        assert minerale.tecnica.tipo_tecnica == "Non specificata"
        vitamina = sessione.scalars(select(modulo.Valore_vitamina)).one()
        assert vitamina.valore is vitamina.valore_porzione is None
        assert vitamina.valore_testuale == vitamina.valore_porzione_testuale == "tr"
        amino = sessione.scalars(select(modulo.Valore_aminoacido)).all()
        limitante = next(v for v in amino if v.aminoacido.nome_aminoacido == "Aminoacido limitante")
        assert limitante.valore is None and limitante.valore_testuale == "Lisina"
        assert limitante.valore_porzione is None and limitante.valore_porzione_testuale == "Leucina"
        assert next(v for v in amino if v.aminoacido.nome_aminoacido == "Isoleucina").valore == 1.2
        grasso = sessione.scalars(select(modulo.Valore_grasso)).one()
        assert (grasso.min, grasso.max, grasso.valore_porzione) == (1, None, 1.7)
        zucchero = sessione.scalars(select(modulo.Valore_zucchero)).one()
        assert zucchero.valore is zucchero.valore_testuale is None
        assert zucchero.min == 0.2


def test_dry_run_non_scrive_e_prevede_gli_stessi_conteggi(scenario):
    scritture = []

    def registra(conn, cursor, statement, parameters, context, executemany):
        if statement.lstrip().lower().startswith(("insert", "update", "delete")):
            scritture.append(statement)

    event.listen(scenario["motore"], "before_cursor_execute", registra)
    simulazione = modulo.importa_valori(dry_run=True)
    assert simulazione["stato"] == "validato" and not simulazione["commit_eseguito"]
    assert simulazione["rollback_eseguito"] and not scritture
    assert simulazione["esito_transazione"] == "sola_lettura"
    assert simulazione["controlli"]["conteggi_sorgente"]["esito"] == "superato"
    assert simulazione["controlli"]["persistenza"]["esito"] == "non_eseguito"
    assert sum(conteggi(scenario["sessioni"]).values()) == 0
    reale = modulo.importa_valori()
    assert simulazione["valori_da_creare"] == reale["valori_creati"]


def test_riesecuzione_riconosce_le_misurazioni_invariate(scenario):
    primo = modulo.importa_valori()
    secondo = modulo.importa_valori()
    assert secondo["valori_invariati"] == primo["valori_creati"]
    assert sum(secondo["valori_creati"].values()) == sum(secondo["valori_aggiornati"].values()) == 0
    assert sum(conteggi(scenario["sessioni"]).values()) == 9


def test_nuova_versione_aggiorna_e_azzera_i_campi_divenuti_vuoti(scenario):
    modulo.importa_valori()
    dati = scenario["composizioni"]["000001"][0]
    dati.update(valore_100g="tr", valore_porzione="", min="", max="", origine_dato="", referenze="")
    simulazione = modulo.importa_valori(dry_run=True)
    assert simulazione["valori_da_aggiornare"]["valore_macronutriente"] == 1
    risultato = modulo.importa_valori()
    assert risultato["valori_aggiornati"]["valore_macronutriente"] == 1
    with scenario["sessioni"]() as sessione:
        valore = sessione.scalars(select(modulo.Valore_macronutriente).join(Corponutriente).where(
            Corponutriente.codice_alimento == "000001",
        )).one()
        assert valore.valore is None and valore.valore_testuale == "tr"
        assert all(getattr(valore, campo) is None for campo in (
            "min", "max", "valore_porzione", "valore_porzione_testuale", "origine_dato", "referenze",
        ))


def test_conversione_da_tracce_a_numeri_non_lascia_testi_residui(scenario):
    modulo.importa_valori()
    scenario["composizioni"]["000001"][2].update(valore_100g="0,5", valore_porzione="0.4")
    modulo.importa_valori()
    with scenario["sessioni"]() as sessione:
        valore = sessione.scalars(select(modulo.Valore_vitamina)).one()
        assert (valore.valore, valore.valore_porzione) == (0.5, 0.4)
        assert valore.valore_testuale is valore.valore_porzione_testuale is None


def test_misurazioni_assenti_nella_nuova_sorgente_non_vengono_cancellate(scenario):
    modulo.importa_valori()
    scenario["composizioni"]["000001"] = [r for r in scenario["composizioni"]["000001"]
                                              if r["tipo_nutriente"] != "corpograssi"]
    report = modulo.importa_valori()
    assert conteggi(scenario["sessioni"])["valore_grasso"] == 1
    assert report["controlli"]["persistenza"]["tabelle"]["valore_grasso"]["fuori_sorgente"] == 1


def test_tecniche_diverse_per_lo_stesso_elemento_restano_distinte(scenario):
    aggiunta = scenario["composizioni"]["000001"][0].copy()
    aggiunta.update(metodiche="Drying", valore_100g="15")
    scenario["composizioni"]["000001"].append(aggiunta)
    report = modulo.importa_valori()
    assert report["valori_creati"]["valore_macronutriente"] == 3
    assert not report["conflitti"]


def test_duplicati_normalizzati_equivalenti_vengono_accorpati(scenario):
    scenario["composizioni"]["000001"][-1].update(
        valore_100g="2,000", descrizione=" Grasso ", unita_misura=" g ", metodiche=" Analisi ",
    )
    report = modulo.importa_valori()
    assert len(report["duplicati_identici"]) == 1 and report["misurazioni_uniche"] == 9


@pytest.mark.parametrize("campo,valore", [
    ("valore_100g", "3"), ("min", "1.1"), ("valore_porzione", "2.4"),
    ("origine_dato", "B"), ("referenze", "Altra fonte"), ("unita_misura", "mg"),
])
def test_duplicati_discordanti_bloccano_il_batch_con_dettaglio(scenario, campo, valore):
    scenario["composizioni"]["000001"][-1][campo] = valore
    with pytest.raises(ValueError, match="Validazione sorgente"):
        modulo.importa_valori()
    assert sum(conteggi(scenario["sessioni"]).values()) == 0
    report = json.loads(modulo.REPORT_FILE.read_text(encoding="utf-8"))
    conflitto = report["conflitti"][0]
    assert (conflitto["prima_riga_csv"], conflitto["numero_riga_csv"]) == (7, 10)
    assert conflitto["valori_sorgente"][campo] == valore
    assert conflitto["prima_occorrenza"]["valori_sorgente"][campo] != valore


@pytest.mark.parametrize("campo,valore", [
    ("valore_100g", "non disponibile"), ("valore_100g", "NaN"),
    ("valore_100g", float("nan")), ("valore_100g", "Infinity"),
    ("valore_100g", "1e999"), ("valore_100g", "1e-999"), ("valore_100g", "12 g"),
    ("valore_porzione", "qualcosa"), ("min", "tr"), ("max", "NaN"),
    ("min", "21"), ("descrizione", ""), ("tipo_nutriente", "corposconosciuto"),
    ("codice_alimento", "000002"), ("porzione_quantita", 90),
    ("porzione_unita", ""),
])
def test_sorgente_non_valida_blocca_il_batch_e_conserva_la_posizione(scenario, campo, valore):
    scenario["composizioni"]["000001"][0][campo] = valore
    with pytest.raises(ValueError, match="Validazione sorgente"):
        modulo.importa_valori()
    assert sum(conteggi(scenario["sessioni"]).values()) == 0
    report = json.loads(modulo.REPORT_FILE.read_text(encoding="utf-8"))
    errore = report["errori"][0]
    assert errore["codice_alimento"] == "000001" and errore["numero_riga_csv"] == 2
    assert errore["file_sorgente"].endswith("000001.html")
    assert campo in errore["valori_sorgente"]


@pytest.mark.parametrize("dry_run", [False, True])
@pytest.mark.parametrize("problema", ["corpo", "alimento", "elemento", "tecnica", "unita", "metadati"])
def test_riferimenti_database_invalidi_bloccano_anche_dry_run(scenario, problema, dry_run):
    with scenario["sessioni"].begin() as sessione:
        alimento = sessione.get(Angrafica_alimenti, "000001")
        if problema == "corpo":
            sessione.delete(alimento.corponutriente)
        elif problema == "alimento":
            sessione.delete(alimento)
        elif problema == "elemento":
            catalogo = modulo.CATALOGHI["corponutriente"]
            sessione.delete(sessione.scalars(select(catalogo.modello).where(
                getattr(catalogo.modello, catalogo.attributo_nome) == "Proteine (g)",
            )).one())
        elif problema == "tecnica":
            sessione.delete(sessione.scalars(select(Tecnica).where(Tecnica.tipo_tecnica == "Analisi")).one())
        elif problema == "unita":
            catalogo = modulo.CATALOGHI["corponutriente"]
            sessione.scalars(select(catalogo.modello).where(
                getattr(catalogo.modello, catalogo.attributo_nome) == "Proteine (g)",
            )).one().unita_di_misura = "mg"
        else:
            alimento.corponutriente.quantita_porzione_standard = 90
    with pytest.raises(ValueError, match="Riferimenti nel database"):
        modulo.importa_valori(dry_run=dry_run)
    assert sum(conteggi(scenario["sessioni"]).values()) == 0
    report = json.loads(modulo.REPORT_FILE.read_text(encoding="utf-8"))
    assert report["stato"] == "errore" and report["rollback_eseguito"]


def test_errore_dopo_insert_provoca_rollback_completo(scenario):
    inserimenti = []

    def interrompi(conn, cursor, statement, parameters, context, executemany):
        if statement.lstrip().lower().startswith("insert into valore_"):
            inserimenti.append(statement)
            if len(inserimenti) == 2:
                raise RuntimeError("Errore simulato dopo due inserimenti")

    event.listen(scenario["motore"], "after_cursor_execute", interrompi)
    with pytest.raises(RuntimeError, match="dopo due inserimenti"):
        modulo.importa_valori()
    assert len(inserimenti) == 2 and sum(conteggi(scenario["sessioni"]).values()) == 0
    report = json.loads(modulo.REPORT_FILE.read_text(encoding="utf-8"))
    assert report["rollback_eseguito"] and not report["commit_eseguito"]
    assert sum(report["valori_creati"].values()) == 0


@pytest.mark.parametrize("limiti", [{"min": "15", "max": "20"}, {"min": "", "max": "10"}])
def test_risultato_fuori_dai_limiti_viene_conservato_con_avviso(scenario, limiti):
    scenario["composizioni"]["000001"][0].update(limiti)
    report = modulo.importa_valori()
    avvisi = [v for v in report["avvisi"] if v["tipo"] == "valore_fuori_limiti"]
    assert len(avvisi) == 1 and avvisi[0]["valori_sorgente"]["valore_100g"] == "14.6"
    with scenario["sessioni"]() as sessione:
        valore = sessione.scalars(select(modulo.Valore_macronutriente).join(Corponutriente).where(
            Corponutriente.codice_alimento == "000001",
        )).one()
        assert valore.valore == 14.6


def test_risultati_per_porzione_senza_metadati_vengono_conservati(scenario):
    scenario["anagrafica"][0]["Porzione"] = ""
    scenario["scrivi_anagrafica"]()
    for dati in scenario["composizioni"]["000001"]:
        dati.update(porzione_quantita=pd.NA, porzione_unita=pd.NA)
    with scenario["sessioni"].begin() as sessione:
        for modello in modulo.MODELLI_CORPI.values():
            corpo = sessione.scalars(select(modello).where(modello.codice_alimento == "000001")).one()
            corpo.quantita_porzione_standard = corpo.unita_porzione_standard = None
    report = modulo.importa_valori()
    assert sum(v["tipo"] == "porzione_assente" for v in report["avvisi"]) == 1
    assert any(v["tipo"] == "risultato_porzione_senza_metadati" for v in report["avvisi"])
    with scenario["sessioni"]() as sessione:
        assert sessione.scalars(select(modulo.Valore_vitamina)).one().valore_porzione_testuale == "tr"


def test_nuovo_nome_di_aminoacido_limitante_e_ammesso(scenario):
    scenario["composizioni"]["000001"][3]["valore_100g"] = "Fenilalanina + Tirosina"
    report = modulo.importa_valori()
    assert report["risultati_sorgente"]["valore_100g"]["qualitativi"] == 1


def test_limite_non_legge_alimenti_successivi(scenario):
    del scenario["composizioni"]["PC0001"]
    report = modulo.importa_valori(limite=1)
    assert report["alimenti_analizzati"] == 1 and report["misurazioni_uniche"] == 8
    assert scenario["letture"] == ["000001"]


@pytest.mark.parametrize("limite", [0, -1])
def test_limite_non_positivo_viene_rifiutato(scenario, limite):
    with pytest.raises(ValueError, match="maggiore di zero"):
        modulo.importa_valori(limite=limite)
    assert not scenario["letture"]
    report = json.loads(modulo.REPORT_FILE.read_text(encoding="utf-8"))
    assert report["esito_transazione"] == "non_avviata"
    assert report["duplicati_identici"] == report["conflitti"] == []
    assert report["misurazioni_uniche"] == report["righe_sorgente"] == 0


@pytest.mark.parametrize("dry_run", [False, True])
def test_cli_distingue_previsioni_e_importazioni(scenario, monkeypatch, capsys, dry_run):
    monkeypatch.setattr(sys, "argv", ["import_valori_crea", "--limite", "1"] + (["--dry-run"] if dry_run else []))
    modulo.main()
    output = capsys.readouterr().out
    assert ("8 valori da creare" if dry_run else "8 valori creati") in output
    assert "1 duplicati accorpati" in output


@pytest.mark.parametrize("problema", ["vuota", "colonna_assente", "file_assente"])
def test_composizioni_incomplete_vengono_segnalate(scenario, monkeypatch, problema):
    def estrai(codice):
        if problema == "file_assente":
            raise FileNotFoundError("HTML non trovato")
        frame = pd.DataFrame(scenario["composizioni"][codice])
        return frame.iloc[:0] if problema == "vuota" else frame.drop(columns=["valore_100g"])

    monkeypatch.setattr(modulo, "estrazione_dati_alimento", estrai)
    with pytest.raises(ValueError, match="Validazione sorgente"):
        modulo.importa_valori()
    assert sum(conteggi(scenario["sessioni"]).values()) == 0
    assert json.loads(modulo.REPORT_FILE.read_text(encoding="utf-8"))["errori"]


def test_trigger_che_altera_un_valore_viene_rilevato_prima_del_commit(scenario):
    with scenario["motore"].begin() as connessione:
        connessione.exec_driver_sql("""
            CREATE TRIGGER altera_valore AFTER INSERT ON valore_macronutriente
            BEGIN
                UPDATE valore_macronutriente SET valore = 999 WHERE id = NEW.id;
            END
        """)
    with pytest.raises(ValueError, match="Valori persistiti diversi"):
        modulo.importa_valori()
    assert sum(conteggi(scenario["sessioni"]).values()) == 0
    report = json.loads(modulo.REPORT_FILE.read_text(encoding="utf-8"))
    assert report["fase"] == "verifica_persistenza" and report["esito_transazione"] == "rollback"
    assert report["controlli"]["persistenza"]["esito"] == "fallito"


def test_errore_report_dopo_commit_conserva_i_valori_e_dichiara_il_commit(scenario, monkeypatch):
    modulo.REPORT_FILE.write_text('{"precedente": true}', encoding="utf-8")

    def fallisci(*args):
        raise PermissionError("Report occupato")

    monkeypatch.setattr(report_importazione.os, "replace", fallisci)
    with pytest.raises(report_importazione.ErroreScritturaReport) as catturato:
        modulo.importa_valori()
    assert sum(conteggi(scenario["sessioni"]).values()) == 9
    assert catturato.value.riepilogo["esito_transazione"] == "commit"
    assert catturato.value.riepilogo["controlli"]["persistenza"]["esito"] == "superato"
    assert json.loads(modulo.REPORT_FILE.read_text(encoding="utf-8")) == {"precedente": True}


def test_errore_sorgente_non_viene_nascosto_dal_report_non_scrivibile(scenario, monkeypatch):
    scenario["composizioni"]["000001"][0]["valore_100g"] = "non valido"

    def fallisci(*args):
        raise PermissionError("Report occupato")

    monkeypatch.setattr(report_importazione.os, "replace", fallisci)
    with pytest.raises(ValueError, match="Validazione sorgente") as catturato:
        modulo.importa_valori()
    assert any("Esito transazione: non_avviata" in nota for nota in catturato.value.__notes__)
    assert sum(conteggi(scenario["sessioni"]).values()) == 0


def test_corponutriente_richiesto_anche_senza_righe_macro_nella_sorgente(scenario):
    scenario["composizioni"]["000001"] = [r for r in scenario["composizioni"]["000001"]
                                              if r["tipo_nutriente"] != "corponutriente"]
    with scenario["sessioni"].begin() as sessione:
        sessione.delete(sessione.get(Angrafica_alimenti, "000001").corponutriente)
    with pytest.raises(ValueError, match="Riferimenti nel database"):
        modulo.importa_valori()
    report = json.loads(modulo.REPORT_FILE.read_text(encoding="utf-8"))
    assert any("Corponutriente assente" in errore["messaggio"] for errore in report["errori"])
    assert sum(conteggi(scenario["sessioni"]).values()) == 0


def test_commit_fallito_annulla_anche_gli_aggiornamenti_gia_inviati(scenario):
    modulo.importa_valori()
    scenario["composizioni"]["000001"][0]["valore_100g"] = "14.7"

    def interrompi(sessione):
        raise RuntimeError("Commit non riuscito")

    classe_sessione = scenario["sessioni"].class_
    event.listen(classe_sessione, "before_commit", interrompi)
    try:
        with pytest.raises(RuntimeError, match="Commit non riuscito"):
            modulo.importa_valori()
    finally:
        event.remove(classe_sessione, "before_commit", interrompi)
    with scenario["sessioni"]() as sessione:
        valori = sessione.scalars(select(modulo.Valore_macronutriente).join(Corponutriente).where(
            Corponutriente.codice_alimento == "000001",
        )).one()
        assert valori.valore == 14.6
    report = json.loads(modulo.REPORT_FILE.read_text(encoding="utf-8"))
    assert report["fase"] == "commit" and report["esito_transazione"] == "rollback"
    assert sum(report["valori_aggiornati"].values()) == 0
