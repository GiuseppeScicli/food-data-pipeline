"""Verifiche dell'importatore dei cataloghi nutrizionali su database SQLite isolato."""

import csv
import json
import sys

import pandas as pd
import pytest
from sqlalchemy import create_engine, event, func, select
from sqlalchemy.orm import sessionmaker

from app.core.database import Base
from app.models.alimenti import Altro, Macronutriente, Minerale, Tecnica
from database.seeds import import_cataloghi_crea as modulo


pytestmark = pytest.mark.integration


def riga(tipo="corponutriente", descrizione="Proteine (g)", unita="g", metodiche="Kjeldahl"):
    return {"tipo_nutriente": tipo, "descrizione": descrizione, "unita_misura": unita, "metodiche": metodiche}


@pytest.fixture
def scenario(monkeypatch, tmp_path):
    motore = create_engine("sqlite+pysqlite:///:memory:")
    with motore.connect() as connessione:
        connessione.exec_driver_sql("PRAGMA foreign_keys=ON")
    Base.metadata.create_all(motore)
    sessioni = sessionmaker(bind=motore, autoflush=False)
    codici = ["000001", "000002", "000003"]
    anagrafica = tmp_path / "foods.csv"
    with anagrafica.open("w", encoding="utf-8", newline="") as file:
        scrittore = csv.DictWriter(file, fieldnames=["Codice Alimento", "nome_alimento"])
        scrittore.writeheader()
        scrittore.writerows({"Codice Alimento": c, "nome_alimento": f"Alimento {c}"} for c in codici)
    composizioni = {
        "000001": [
            riga(),
            riga(descrizione="  Lipidi   (g) ", metodiche=""),
            riga(tipo="corpominerali", descrizione="Sodio (mg)", unita="mg", metodiche="ICP"),
        ],
        "000002": [
            riga(descrizione="Proteine (g)"),
            riga(tipo="corpoaltri", descrizione="Alcol (g)", unita="", metodiche="Kjeldahl"),
        ],
        "000003": [riga(tipo="corpominerali", descrizione="Ferro (mg)", unita="mg", metodiche="ICP")],
    }
    letture = []

    def estrai(codice):
        letture.append(codice)
        return pd.DataFrame(composizioni[codice])

    monkeypatch.setattr(modulo, "FOODS_FILE", anagrafica)
    monkeypatch.setattr(modulo, "estrazione_dati_alimento", estrai)
    monkeypatch.setattr(modulo, "SessionLocal", sessioni)
    monkeypatch.setattr(modulo, "REPORT_FILE", tmp_path / "report.json")
    yield {
        "motore": motore, "sessioni": sessioni, "anagrafica": anagrafica,
        "composizioni": composizioni, "letture": letture,
    }
    motore.dispose()


def elementi(sessioni, modello, attributo):
    with sessioni() as sessione:
        return {getattr(r, attributo): r.unita_di_misura for r in sessione.scalars(select(modello))}


def tecniche(sessioni):
    with sessioni() as sessione:
        return set(sessione.scalars(select(Tecnica.tipo_tecnica)))


def totale_record(sessioni):
    with sessioni() as sessione:
        return sum(
            sessione.scalar(select(func.count()).select_from(specifica.modello))
            for specifica in modulo.CATALOGHI.values()
        ) + sessione.scalar(select(func.count()).select_from(Tecnica))


def test_importa_elementi_unita_e_tecniche_normalizzati(scenario):
    riepilogo = modulo.importa_cataloghi()

    sessioni = scenario["sessioni"]
    assert elementi(sessioni, Macronutriente, "nome_macronutriente") == {"Lipidi (g)": "g", "Proteine (g)": "g"}
    assert elementi(sessioni, Minerale, "nome_minerale") == {"Ferro (mg)": "mg", "Sodio (mg)": "mg"}
    assert elementi(sessioni, Altro, "nome_altro") == {"Alcol (g)": modulo.UNITA_NON_SPECIFICATA}
    assert tecniche(sessioni) == {"ICP", "Kjeldahl", modulo.TECNICA_NON_SPECIFICATA}
    assert riepilogo["stato"] == "importato" and riepilogo["alimenti_analizzati"] == 3
    assert riepilogo["record_creati"]["corponutriente"] == 2
    assert riepilogo["record_creati"]["corpominerali"] == 2
    assert riepilogo["record_creati"]["corpovitamine"] == 0
    assert riepilogo["tecniche_create"] == 3
    assert riepilogo["righe_con_metodica_vuota"] == 1
    assert riepilogo["righe_con_unita_vuota"] == 1
    assert json.loads(modulo.REPORT_FILE.read_text(encoding="utf-8")) == riepilogo


def test_riesecuzione_riconosce_i_record_esistenti_senza_duplicarli(scenario):
    modulo.importa_cataloghi()
    totale = totale_record(scenario["sessioni"])

    secondo = modulo.importa_cataloghi()

    assert totale_record(scenario["sessioni"]) == totale
    assert sum(secondo["record_creati"].values()) == 0 and secondo["tecniche_create"] == 0
    assert secondo["record_esistenti"]["corponutriente"] == 2
    assert secondo["tecniche_esistenti"] == 3


def test_dry_run_valida_senza_aprire_scritture(scenario):
    scritture = []

    def registra(conn, cursor, statement, parameters, context, executemany):
        if statement.lstrip().lower().startswith(("insert", "update", "delete")):
            scritture.append(statement)

    event.listen(scenario["motore"], "before_cursor_execute", registra)
    simulazione = modulo.importa_cataloghi(dry_run=True)

    assert simulazione["stato"] == "validato" and simulazione["dry_run"]
    assert simulazione["elementi_univoci"]["corponutriente"] == 2
    assert simulazione["tecniche_univoche"] == 3
    assert not scritture and totale_record(scenario["sessioni"]) == 0
    assert json.loads(modulo.REPORT_FILE.read_text(encoding="utf-8"))["stato"] == "validato"


def test_limite_legge_solo_i_primi_alimenti(scenario):
    riepilogo = modulo.importa_cataloghi(limite=1)

    assert scenario["letture"] == ["000001"]
    assert riepilogo["alimenti_analizzati"] == 1
    assert "Ferro (mg)" not in elementi(scenario["sessioni"], Minerale, "nome_minerale")


def test_unita_nel_database_discordante_annulla_l_intera_transazione(scenario):
    with scenario["sessioni"].begin() as sessione:
        sessione.add(Altro(nome_altro="Alcol (g)", unita_di_misura="ml"))

    with pytest.raises(ValueError, match="Unità nel database non coerente"):
        modulo.importa_cataloghi()

    # Corponutriente e minerali precedono "corpoaltri": nessuno deve restare salvato.
    assert totale_record(scenario["sessioni"]) == 1
    assert not modulo.REPORT_FILE.exists()


@pytest.mark.parametrize("composizione,messaggio", [
    ([riga(), riga(descrizione="Proteine (g)", unita="mg")], "Unità discordanti"),
    ([riga(tipo="corpoinesistente")], "Classe nutrizionale non supportata"),
    ([riga(descrizione="   ")], "Descrizione assente"),
])
def test_sorgente_non_valida_blocca_l_importazione(scenario, composizione, messaggio):
    scenario["composizioni"]["000002"] = composizione

    with pytest.raises(ValueError, match=messaggio):
        modulo.importa_cataloghi()

    assert totale_record(scenario["sessioni"]) == 0
    assert not modulo.REPORT_FILE.exists()


def test_codice_alimento_assente_viene_rifiutato(scenario):
    scenario["anagrafica"].write_text("Codice Alimento,nome_alimento\n000001,A\n ,B\n", encoding="utf-8")

    with pytest.raises(ValueError, match="Codice Alimento assente"):
        modulo.importa_cataloghi()


@pytest.mark.parametrize("dry_run", [False, True])
def test_cli_riporta_stato_e_conteggi(scenario, monkeypatch, capsys, dry_run):
    monkeypatch.setattr(sys, "argv", ["import_cataloghi_crea", "--limite", "2"] + (["--dry-run"] if dry_run else []))

    modulo.main()

    stato = "validato" if dry_run else "importato"
    assert capsys.readouterr().out.strip() == f"{stato}: 2 alimenti, 4 elementi, 3 tecniche."


@pytest.mark.parametrize("limite", ["0", "-1"])
def test_cli_rifiuta_limite_non_positivo(scenario, monkeypatch, limite):
    monkeypatch.setattr(sys, "argv", ["import_cataloghi_crea", "--limite", limite])

    with pytest.raises(SystemExit):
        modulo.main()
    assert scenario["letture"] == []
