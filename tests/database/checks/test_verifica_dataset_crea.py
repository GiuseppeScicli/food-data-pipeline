"""Prove del verificatore indipendente su sorgenti e database isolati."""

import csv
import hashlib
import json

import pytest
import sqlalchemy as sa

from app.core.database import Base
from database.checks import verifica_dataset_crea as modulo


pytestmark = pytest.mark.integration


def scrivi_csv(percorso, righe):
    with percorso.open("w", encoding="utf-8", newline="") as file:
        scrittore = csv.DictWriter(file, fieldnames=list(righe[0]))
        scrittore.writeheader()
        scrittore.writerows(righe)


@pytest.fixture
def scenario(tmp_path):
    motore = sa.create_engine("sqlite+pysqlite:///:memory:")
    with motore.connect() as connessione:
        connessione.exec_driver_sql("PRAGMA foreign_keys=ON")
    Base.metadata.create_all(motore)
    anagrafica = tmp_path / "foods.csv"
    composizioni = tmp_path / "composition"
    composizioni.mkdir()
    alimenti = [{
        "nome_alimento": f"Alimento {codice}", "Categoria": "Categoria",
        "Codice Alimento": codice, "Nome Scientifico": "", "English Name": "",
        "Parte Edibile": "100 %", "Porzione": "80 g" if codice == "000001" else "",
        "Informazioni": "", "Numero Campioni": "1" if codice == "000001" else "2 preparazioni",
    } for codice in ("000001", "PC0001")]
    scrivi_csv(anagrafica, alimenti)
    # Contenuti prescritti dalla fixture, senza chiamare convertitori o seed.
    casi = [
        ("000001", "corponutriente", "Proteine (g)", "g", "Analisi",
         (14.6, None, 10.0, 20.0, 11.7, None, "A", "R1")),
        ("000001", "corpominerali", "Sodio (mg)", "mg", "",
         (0.0, None, None, None, 0.0, None, "A", None)),
        ("000001", "corpovitamine", "Vitamina C (mg)", "mg", "Analisi",
         (None, "tr", None, None, None, "tr", "A", None)),
        ("000001", "corpoaminoacidi", "Aminoacido limitante", "", "",
         (None, "Lisina", None, None, None, "Leucina", None, None)),
        ("000001", "corpograssi", "Grasso", "g", "Analisi",
         (2.0, None, 3.0, 5.0, 1.7, None, "A", None)),
        ("000001", "corpozuccheri", "Zucchero", "g", "Analisi",
         (None, None, 0.2, None, None, None, None, None)),
        ("000001", "corpoaltri", "Fitosteroli (mg)", "mg", "Analisi",
         (100.0, None, None, None, 80.0, None, "A", None)),
        ("PC0001", "corponutriente", "Acqua (g)", "g", "Drying",
         (90.0, None, None, None, 72.0, None, "A", None)),
    ]
    righe = {"000001": [], "PC0001": []}
    for codice, tipo, nome, unita, tecnica, valori in casi:
        valore, testo, minimo, massimo, porzione, testo_porzione, origine, referenze = valori
        righe[codice].append({
            "codice_alimento": codice, "descrizione": nome, "unita_misura": unita,
            "valore_100g": str(valore) if valore is not None else testo or "",
            "min": str(minimo) if minimo is not None else "",
            "max": str(massimo) if massimo is not None else "",
            "valore_porzione": str(porzione) if porzione is not None else testo_porzione or "",
            "porzione_quantita": "80.0" if codice == "000001" else "",
            "porzione_unita": "g" if codice == "000001" else "",
            "origine_dato": origine or "", "metodiche": tecnica, "referenze": referenze or "",
            "tipo_nutriente": tipo,
        })
    righe["000001"].append(righe["000001"][4].copy())

    def salva_composizioni():
        for codice, dati in righe.items():
            scrivi_csv(composizioni / f"alimento_{codice}.csv", dati)

    salva_composizioni()
    with motore.begin() as connessione:
        foods = Base.metadata.tables["anagrafica_alimenti"]
        for codice in righe:
            connessione.execute(foods.insert().values(
                codice_alimento=codice, nome_alimento=f"Alimento {codice}", categoria="Categoria",
                parte_edibile=100, numero_campioni=1 if codice == "000001" else None,
            ))
        for id_tecnica, nome in enumerate(("Analisi", "Non specificata", "Drying"), 1):
            connessione.execute(Base.metadata.tables["tecnica"].insert().values(id=id_tecnica, tipo_tecnica=nome))
        corpi = {}
        for codice, tipo, nome, unita, tecnica, valori in casi:
            corpo, catalogo, attributo_nome, tabella_valori = modulo.CLASSI[tipo]
            if (corpo, codice) not in corpi:
                identificativo = 2 if codice == "PC0001" else 1
                corpi[corpo, codice] = identificativo
                connessione.execute(Base.metadata.tables[corpo].insert().values(
                    id=identificativo, codice_alimento=codice, quantita_riferimento=100,
                    unita_riferimento="g", quantita_porzione_standard=80 if codice == "000001" else None,
                    unita_porzione_standard="g" if codice == "000001" else None,
                ))
            id_elemento = 2 if codice == "PC0001" else 1
            connessione.execute(Base.metadata.tables[catalogo].insert().values(**{
                "id": id_elemento, attributo_nome: nome, "unita_di_misura": unita or "Non specificata",
            }))
            connessione.execute(Base.metadata.tables[tabella_valori].insert().values(**{
                "id": 2 if codice == "PC0001" else 1,
                f"id_{corpo}": corpi[corpo, codice], f"id_{catalogo}": id_elemento,
                "id_tecnica": {"Analisi": 1, "": 2, "Drying": 3}[tecnica],
                **dict(zip(modulo.CAMPI_VALORE, valori)),
            }))
    report_path = tmp_path / "verifica.json"

    def verifica():
        return modulo.verifica_dataset(
            motore=motore, anagrafica=anagrafica, composizioni=composizioni,
            percorso_report=report_path, caricamento=None,
        )

    yield {"motore": motore, "verifica": verifica, "report": report_path,
           "righe": righe, "salva_composizioni": salva_composizioni,
           "anagrafica": anagrafica, "composizioni": composizioni}
    motore.dispose()


def test_dataset_conforme_verifica_ogni_classe_senza_scritture(scenario):
    scritture = []

    def registra(conn, cursor, statement, parameters, context, executemany):
        if statement.lstrip().lower().startswith(("insert", "update", "delete", "create", "alter", "drop")):
            scritture.append(statement)

    sa.event.listen(scenario["motore"], "before_cursor_execute", registra)
    report = scenario["verifica"]()
    assert report["stato"] == "verificato" and not report["errori"]
    assert report["sola_lettura"] and not scritture
    assert len(report["confronti"]) == 23
    assert all(dati["esito"] == "superato" for dati in report["confronti"].values())
    assert report["sorgente"]["righe_composizione"] == 9
    assert report["sorgente"]["misurazioni_uniche"] == 8
    assert len(report["duplicati_sorgente"]) == 1
    assert report["sorgente"]["profilo_deduplicato"] == report["profilo_database"]
    assert report["numero_avvisi"] == 4
    assert json.loads(scenario["report"].read_text(encoding="utf-8"))["stato"] == "verificato"
    with scenario["motore"].connect() as connessione:
        assert connessione.exec_driver_sql("PRAGMA query_only").scalar_one() == 0


@pytest.mark.parametrize("campo,valore", [
    ("valore", 14.7), ("valore_testuale", "tr"), ("min", 9.0), ("max", 21.0),
    ("valore_porzione", 11.68), ("valore_porzione_testuale", "tr"),
    ("origine_dato", "B"), ("referenze", "R2"),
])
def test_ogni_campo_alterato_viene_rilevato(scenario, campo, valore):
    tabella = Base.metadata.tables["valore_macronutriente"]
    with scenario["motore"].begin() as connessione:
        connessione.execute(tabella.update().where(tabella.c.id == 1).values(**{campo: valore}))
    report = scenario["verifica"]()
    assert report["stato"] == "non_conforme"
    differenza = report["confronti"]["valore_macronutriente"]["differenze"][0]
    assert campo in differenza["campi"]


def test_misurazione_mancante_e_corpo_facoltativo_vuoto_vengono_rilevati(scenario):
    with scenario["motore"].begin() as connessione:
        connessione.execute(Base.metadata.tables["valore_grasso"].delete())
    report = scenario["verifica"]()
    assert report["confronti"]["valore_grasso"]["differenze"][0]["tipo"] == "mancante"
    assert report["corpi_facoltativi_vuoti"][0]["tabella"] == "corpograssi"


def test_record_in_eccesso_non_viene_ignorato(scenario):
    tabella = Base.metadata.tables["tecnica"]
    with scenario["motore"].begin() as connessione:
        connessione.execute(tabella.insert().values(id=100, tipo_tecnica="Extra"))
    report = scenario["verifica"]()
    assert report["stato"] == "non_conforme"
    assert report["confronti"]["tecnica"]["differenze"] == [{"chiave": "Extra", "tipo": "in_eccesso"}]


def test_orfani_vengono_rilevati_anche_con_vincoli_disabilitati(scenario):
    with scenario["motore"].connect() as connessione:
        connessione.exec_driver_sql("PRAGMA foreign_keys=OFF")
        connessione.exec_driver_sql("UPDATE valore_minerale SET id_tecnica=999 WHERE id=1")
        connessione.commit()
    report = scenario["verifica"]()
    assert report["stato"] == "non_conforme"
    assert any(r["tipo"] == "valore_senza_tecnica" for r in report["relazioni_non_valide"])


def test_duplicati_database_vengono_rilevati_anche_senza_vincolo_univoco(scenario):
    with scenario["motore"].begin() as connessione:
        connessione.exec_driver_sql("CREATE TABLE copia_macro AS SELECT * FROM valore_macronutriente")
        connessione.exec_driver_sql("DROP TABLE valore_macronutriente")
        connessione.exec_driver_sql("ALTER TABLE copia_macro RENAME TO valore_macronutriente")
        connessione.exec_driver_sql("INSERT INTO valore_macronutriente SELECT * FROM valore_macronutriente WHERE id=1")
    report = scenario["verifica"]()
    assert report["stato"] == "non_conforme"
    assert report["duplicati_database"]
    assert report["controlli"]["schema"]["esito"] == "fallito"


def test_numeri_non_finiti_vengono_segnalati_con_report_json_valido(scenario):
    tabella = Base.metadata.tables["valore_macronutriente"]
    with scenario["motore"].begin() as connessione:
        connessione.execute(tabella.update().where(tabella.c.id == 1).values(valore=float("inf")))
    report = scenario["verifica"]()
    assert any(v["tipo"] == "numero_non_finito" for v in report["valori_non_validi"])
    salvato = json.loads(scenario["report"].read_text(encoding="utf-8"))
    assert salvato["stato"] == "non_conforme"


@pytest.mark.parametrize("campo,valore", [
    ("tipo_nutriente", "sconosciuto"), ("codice_alimento", "000002"),
    ("valore_100g", "NaN"), ("min", "21"), ("porzione_quantita", "90"),
])
def test_sorgente_non_valida_non_viene_certificata(scenario, campo, valore):
    scenario["righe"]["000001"][0][campo] = valore
    scenario["salva_composizioni"]()
    report = scenario["verifica"]()
    assert report["stato"] == "non_conforme"
    assert report["controlli"]["sorgente"]["esito"] == "fallito"
    assert any(e.get("numero_riga_csv") == 2 for e in report["errori"])


def test_duplicati_sorgente_discordanti_non_vengono_accorpati(scenario):
    scenario["righe"]["000001"][-1]["valore_100g"] = "2.5"
    scenario["salva_composizioni"]()
    report = scenario["verifica"]()
    assert report["stato"] == "non_conforme" and report["sorgente"]["righe_non_valide"] == 1
    assert any("Duplicati sorgente discordanti" in e["messaggio"] for e in report["errori"])


def test_mancanza_di_csv_viene_documentata(scenario):
    (scenario["composizioni"] / "alimento_PC0001.csv").unlink()
    report = scenario["verifica"]()
    assert report["stato"] == "non_conforme"
    assert any(e.get("codice_alimento") == "PC0001" for e in report["errori"])


def test_nome_qualitativo_nuovo_con_cifre_non_viene_rifiutato(scenario):
    nome = "Acido 2-aminobutirrico"
    scenario["righe"]["000001"][3]["valore_100g"] = nome
    scenario["salva_composizioni"]()
    tabella = Base.metadata.tables["valore_aminoacido"]
    with scenario["motore"].begin() as connessione:
        connessione.execute(tabella.update().values(valore_testuale=nome))
    assert scenario["verifica"]()["stato"] == "verificato"


@pytest.mark.parametrize("modifica", [None, "sorgente", "database"])
def test_provenienza_confronta_manifest_e_stato_certificato(tmp_path, modifica):
    sorgente = tmp_path / "sorgente.csv"
    sorgente.write_bytes(b"originale")
    manifest = tmp_path / "manifest.json"
    manifest.write_text(json.dumps({"sorgente.csv": hashlib.sha256(b"originale").hexdigest()}), encoding="utf-8")
    snapshot = {"tabelle": {"tecnica": {"righe": 1, "sha256": "impronta"}}, "sequenze": []}
    caricamento = tmp_path / "step7.json"
    caricamento.write_text(json.dumps({
        "manifest_sorgenti": str(manifest), "stato_finale": snapshot,
        "stato": "completato", "id_esecuzione": "verifica-provenienza",
    }), encoding="utf-8")
    if modifica == "sorgente":
        sorgente.write_bytes(b"modificato")
    elif modifica == "database":
        snapshot["tabelle"]["tecnica"]["righe"] = 2
    report = {"controlli": {}, "errori": []}
    modulo._provenienza(caricamento, snapshot, report, tmp_path)
    assert report["controlli"]["caricamento_step7"]["esito"] == ("superato" if modifica is None else "fallito")
    assert bool(report["errori"]) == (modifica is not None)


def _provenienza_con_snapshot(tmp_path, certificato, attuale):
    manifest = tmp_path / "manifest.json"
    manifest.write_text("{}", encoding="utf-8")
    caricamento = tmp_path / "step7.json"
    caricamento.write_text(json.dumps({
        "manifest_sorgenti": str(manifest), "stato_finale": certificato,
        "stato": "completato", "id_esecuzione": "verifica-tabelle-crea",
    }), encoding="utf-8")
    report = {"controlli": {}, "errori": []}
    modulo._provenienza(caricamento, attuale, report, tmp_path)
    return report["controlli"]["caricamento_step7"]


def _snapshot_crea(**sovrascritture):
    tabelle = {nome: {"righe": 1, "sha256": nome} for nome in sorted(modulo.TABELLE_CREA)}
    tabelle["alembic_version"] = {"righe": 1, "sha256": "9c4a2f0d7e61"}
    tabelle.update(sovrascritture)
    sequenze = [{"sequencename": "tecnica_id_seq", "last_value": 38}]
    return {"tabelle": tabelle, "sequenze": sequenze}


@pytest.mark.regression
def test_provenienza_ignora_tabelle_non_crea_e_alembic_version(tmp_path):
    attuale = _snapshot_crea(
        alembic_version={"righe": 1, "sha256": "b7d3e5a1c924"},
        cottura_alimento={"righe": 900, "sha256": "cottura"},
    )
    attuale["sequenze"].append({"sequencename": "nuova_tabella_id_seq", "last_value": 5})

    risultato = _provenienza_con_snapshot(tmp_path, _snapshot_crea(), attuale)

    assert risultato["esito"] == "superato"
    assert risultato["tabelle_confrontate"] == 23
    assert risultato["tabelle_escluse"] == ["alembic_version", "cottura_alimento"]


@pytest.mark.regression
@pytest.mark.parametrize("modifica", ["contenuto", "tabella_mancante", "sequenza"])
def test_provenienza_rileva_ancora_modifiche_alle_tabelle_crea(tmp_path, modifica):
    attuale = _snapshot_crea()
    if modifica == "contenuto":
        attuale["tabelle"]["valore_minerale"] = {"righe": 2, "sha256": "alterata"}
    elif modifica == "tabella_mancante":
        del attuale["tabelle"]["anagrafica_alimenti"]
    else:
        attuale["sequenze"][0]["last_value"] = 39

    risultato = _provenienza_con_snapshot(tmp_path, _snapshot_crea(), attuale)

    assert risultato["esito"] == "fallito"
    assert risultato["database_e_sequenze_identici"] is False


def test_provenienza_non_legge_sorgenti_esterne_alla_radice(tmp_path):
    radice = tmp_path / "progetto"
    radice.mkdir()
    manifest = radice / "manifest.json"
    manifest.write_text(json.dumps({"../esterno.csv": "impronta"}), encoding="utf-8")
    caricamento = radice / "step7.json"
    caricamento.write_text(json.dumps({"manifest_sorgenti": str(manifest)}), encoding="utf-8")
    with pytest.raises(ValueError, match="Percorso sorgente esterno"):
        modulo._provenienza(caricamento, {}, {"controlli": {}, "errori": []}, radice)


@pytest.mark.parametrize("modifica", [None, "conteggio", "identificativo"])
def test_provenienza_verifica_i_conteggi_e_gli_identificativi_delle_sei_fasi(tmp_path, modifica):
    manifest = tmp_path / "manifest.json"
    manifest.write_text("{}", encoding="utf-8")
    snapshot = {"tabelle": {}, "sequenze": []}
    fasi = []
    confronti = {}
    for prefisso in ("corpi", "valori"):
        tabelle = ([corpo for corpo, *_ in modulo.CLASSI.values() if corpo != "corponutriente"]
                   if prefisso == "corpi" else [valori for *_, valori in modulo.CLASSI.values()])
        confronti.update({tabella: {"attesi": 1} for tabella in tabelle})
        for azione in ("simulazione", "importazione", "riesecuzione"):
            nome = f"{prefisso}_{azione}"
            report_fase = {
                "id_esecuzione": nome, "fase": "completato", "numero_errori": 0,
                "dry_run": azione == "simulazione", f"{prefisso}_previsti": dict.fromkeys(tabelle, 1),
                f"{prefisso}_da_creare": dict.fromkeys(tabelle, int(azione != "riesecuzione")),
                f"{prefisso}_da_aggiornare": dict.fromkeys(tabelle, 0),
                f"{prefisso}_invariati": dict.fromkeys(tabelle, int(azione == "riesecuzione")),
                f"{prefisso}_creati": dict.fromkeys(tabelle, int(azione == "importazione")),
                f"{prefisso}_aggiornati": dict.fromkeys(tabelle, 0),
            }
            if nome == "valori_importazione" and modifica == "conteggio":
                report_fase[f"{prefisso}_creati"][tabelle[0]] = 2
            if nome == "valori_importazione" and modifica == "identificativo":
                report_fase["id_esecuzione"] = "id_alterato"
            percorso = tmp_path / f"{nome}.json"
            percorso.write_text(json.dumps(report_fase), encoding="utf-8")
            fasi.append({"nome": nome, "report": str(percorso), "id_esecuzione_importatore": nome})
    caricamento = tmp_path / "step7.json"
    caricamento.write_text(json.dumps({
        "manifest_sorgenti": str(manifest), "stato_finale": snapshot,
        "stato": "completato", "id_esecuzione": "verifica-fasi", "fasi": fasi,
    }), encoding="utf-8")
    report = {"controlli": {}, "errori": [], "confronti": confronti}
    modulo._provenienza(caricamento, snapshot, report, tmp_path)
    risultato = report["controlli"]["caricamento_step7"]
    assert risultato["report_fasi_verificati"] == 6
    assert risultato["esito"] == ("superato" if modifica is None else "fallito")
    assert bool(risultato["errori_fasi"]) == (modifica is not None)
