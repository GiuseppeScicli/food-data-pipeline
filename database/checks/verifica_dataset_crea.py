"""Confronta i CSV CREA con il database senza riusare gli importatori."""

import argparse
import csv
import hashlib
import io
import json
import math
import os
import re
import tempfile
import uuid
from collections import Counter
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path

import sqlalchemy as sa
from alembic.autogenerate import compare_metadata
from alembic.migration import MigrationContext

from app.core.database import Base, engine
from app.models import alimenti  # noqa: F401: registra i modelli per il controllo schema
from data_extraction.project_path import (
    COMPOSITION_DATA_DIR, FOODS_FILE, PROJECT_ROOT, RAW_DATA_DIR,
)


REPORT_FILE = RAW_DATA_DIR / "summary" / "database_verifica_finale.json"
CARICAMENTO_FILE = RAW_DATA_DIR / "summary" / "database_step7_importazione.json"
# Mappatura del contratto relazionale, indipendente dalle mappature dei seed.
CLASSI = {
    "corponutriente": ("corponutriente", "macronutriente", "nome_macronutriente", "valore_macronutriente"),
    "corpominerali": ("corpominerale", "minerale", "nome_minerale", "valore_minerale"),
    "corpovitamine": ("corpovitamine", "vitamina", "nome_vitamina", "valore_vitamina"),
    "corpoaminoacidi": ("corpoaminoacidi", "aminoacido", "nome_aminoacido", "valore_aminoacido"),
    "corpograssi": ("corpograssi", "grasso", "nome_grasso", "valore_grasso"),
    "corpozuccheri": ("corpozuccheri", "zucchero", "nome_zucchero", "valore_zucchero"),
    "corpoaltri": ("corpoaltri", "altro", "nome_altro", "valore_altro"),
}
# Tabelle e sequenze certificate dal caricamento CREA: la provenienza confronta
# solo queste, così tabelle applicative successive (es. cottura_alimento) e
# alembic_version non invalidano la certificazione dei dati CREA.
TABELLE_CREA = frozenset(
    {"anagrafica_alimenti", "tecnica"}
    | {tabella for classe in CLASSI.values() for tabella in (classe[0], classe[1], classe[3])}
)
SEQUENZE_CREA = frozenset(f"{tabella}_id_seq" for tabella in TABELLE_CREA)
CAMPI_VALORE = (
    "valore", "valore_testuale", "min", "max", "valore_porzione",
    "valore_porzione_testuale", "origine_dato", "referenze",
)
CAMPI_CORPO = (
    "quantita_riferimento", "unita_riferimento",
    "quantita_porzione_standard", "unita_porzione_standard",
)
COLONNE_ALIMENTI = {
    "nome_alimento", "Categoria", "Codice Alimento", "Nome Scientifico",
    "English Name", "Parte Edibile", "Porzione", "Informazioni", "Numero Campioni",
}
COLONNE_COMPOSIZIONE = {
    "codice_alimento", "tipo_nutriente", "descrizione", "unita_misura",
    "valore_100g", "min", "max", "valore_porzione", "porzione_quantita",
    "porzione_unita", "origine_dato", "metodiche", "referenze",
}


def _testo(valore):
    return " ".join(str(valore).split()) if valore is not None else ""


def _numero(testo):
    testo = _testo(testo)
    if not testo:
        return None
    if any(c not in "+-0123456789.,eE" for c in testo):
        raise ValueError(f"Numero non valido: {testo!r}.")
    try:
        decimale = Decimal(testo.replace(",", "."))
    except InvalidOperation as errore:
        raise ValueError(f"Numero non valido: {testo!r}.") from errore
    numero = float(decimale)
    if not decimale.is_finite() or not math.isfinite(numero) or (decimale != 0 and numero == 0):
        raise ValueError(f"Numero non rappresentabile: {testo!r}.")
    return numero


def _risultato(testo, qualitativo):
    testo = _testo(testo)
    if not testo:
        return None, None
    if testo == "tr":
        return None, testo
    try:
        return _numero(testo), None
    except ValueError:
        non_finito = testo.lower().lstrip("+-") in {"nan", "inf", "infinity"}
        sembra_numero = all(c in "+-0123456789.,eE" for c in testo)
        if qualitativo and not non_finito and not sembra_numero:
            return None, testo
        raise


def _porzione(quantita, unita):
    quantita, unita = _testo(quantita), _testo(unita)
    if not quantita and not unita:
        return None, None
    numero = _numero(quantita)
    if numero is None or numero <= 0 or not unita or len(unita) > 10:
        raise ValueError("Quantità/unità della porzione mancanti o non valide.")
    return numero, unita


def _csv(percorso, colonne, impronte):
    contenuto = percorso.read_bytes()
    impronte[str(percorso.resolve())] = hashlib.sha256(contenuto).hexdigest()
    lettore = csv.DictReader(io.StringIO(contenuto.decode("utf-8-sig"), newline=""))
    mancanti = colonne - set(lettore.fieldnames or [])
    if mancanti:
        raise ValueError(f"Colonne mancanti in {percorso}: {sorted(mancanti)}.")
    return list(enumerate(lettore, start=2))


def _profilo(contenuti):
    risultato = {campo: dict.fromkeys(("numerici", "tracce", "qualitativi", "vuoti"), 0)
                 for campo in ("valore_100g", "valore_porzione", "min", "max")}
    for dati in contenuti:
        for campo, numero, testo in (
            ("valore_100g", dati["valore"], dati["valore_testuale"]),
            ("valore_porzione", dati["valore_porzione"], dati["valore_porzione_testuale"]),
            ("min", dati["min"], None), ("max", dati["max"], None),
        ):
            categoria = ("numerici" if numero is not None else "tracce" if testo == "tr"
                         else "qualitativi" if testo is not None else "vuoti")
            risultato[campo][categoria] += 1
    return risultato


def _sorgenti(anagrafica, composizioni, report):
    attesi = {"anagrafica_alimenti": {}, "tecnica": {}}
    for corpo, catalogo, _, valori in CLASSI.values():
        attesi[corpo], attesi[catalogo], attesi[valori] = {}, {}, {}
    porzioni = {}
    impronte = {}
    righe_grezze = []
    posizioni = {}
    raw_count = 0
    errori_iniziali = len(report["errori"])
    for indice, riga in _csv(anagrafica, COLONNE_ALIMENTI, impronte):
        posizione = {"file": str(anagrafica), "numero_riga_csv": indice}
        try:
            if None in riga or any(riga[campo] is None for campo in COLONNE_ALIMENTI):
                raise ValueError("Riga anagrafica incompleta o con celle in eccesso.")
            codice = _testo(riga["Codice Alimento"])
            posizione["codice_alimento"] = codice
            if len(codice) != 6 or codice in porzioni:
                raise ValueError("Codice alimento assente, non valido o duplicato.")
            if not _testo(riga["nome_alimento"]) or not _testo(riga["Categoria"]):
                raise ValueError("Nome alimento o categoria assenti.")
            testo_porzione = _testo(riga["Porzione"])
            if testo_porzione:
                match = re.fullmatch(r"(\d+(?:[.,]\d+)?)\s*([^\d\s]+)", testo_porzione)
                if match is None:
                    raise ValueError("Porzione anagrafica non valida.")
                porzione = _porzione(*match.groups())
            else:
                porzione = None, None
                report["avvisi"].append({**posizione, "tipo": "porzione_assente"})
            edibile = _testo(riga["Parte Edibile"])
            if edibile and not edibile.endswith("%"):
                raise ValueError("Parte edibile priva del simbolo percentuale.")
            campioni = _testo(riga["Numero Campioni"])
            if campioni and not campioni.isdigit():
                report["avvisi"].append({**posizione, "tipo": "numero_campioni_descrittivo",
                                         "valore_sorgente": campioni})
            attesi["anagrafica_alimenti"][codice] = {
                "nome_alimento": _testo(riga["nome_alimento"]),
                "categoria": _testo(riga["Categoria"]),
                "nome_scientifico": _testo(riga["Nome Scientifico"]) or None,
                "nome_inglese": _testo(riga["English Name"]) or None,
                "Informazioni": _testo(riga["Informazioni"]) or None,
                "parte_edibile": _numero(edibile[:-1]) if edibile else None,
                "numero_campioni": int(campioni) if campioni.isdigit() else None,
            }
            porzioni[codice] = porzione
            attesi["corponutriente"][codice] = dict(zip(CAMPI_CORPO, (100.0, "g", *porzione)))
        except ValueError as errore:
            report["errori"].append({**posizione, "ambito": "sorgente", "messaggio": str(errore),
                                     "valori_sorgente": riga})
    if not porzioni:
        raise ValueError("Anagrafica sorgente vuota o priva di righe valide.")
    previsti = {f"alimento_{codice}.csv" for codice in porzioni}
    presenti = {p.name for p in composizioni.glob("*.csv")}
    for nome in sorted(presenti - previsti):
        report["errori"].append({"ambito": "sorgente", "file": str(composizioni / nome),
                                 "messaggio": "CSV di composizione senza alimento in anagrafica."})
    for codice, porzione in porzioni.items():
        percorso = composizioni / f"alimento_{codice}.csv"
        try:
            righe = _csv(percorso, COLONNE_COMPOSIZIONE, impronte)
            if not righe:
                raise ValueError("Composizione vuota.")
        except (OSError, ValueError) as errore:
            report["errori"].append({"ambito": "sorgente", "codice_alimento": codice,
                                     "file": str(percorso), "messaggio": str(errore)})
            continue
        for indice, riga in righe:
            raw_count += 1
            posizione = {"file": str(percorso), "numero_riga_csv": indice, "codice_alimento": codice}
            try:
                if None in riga or any(riga[campo] is None for campo in COLONNE_COMPOSIZIONE):
                    raise ValueError("Riga composizione incompleta o con celle in eccesso.")
                tipo = _testo(riga["tipo_nutriente"])
                if _testo(riga["codice_alimento"]) != codice or tipo not in CLASSI:
                    raise ValueError("Codice alimento o classe nutrizionale non validi.")
                corpo, catalogo, _, valori = CLASSI[tipo]
                descrizione = _testo(riga["descrizione"])
                if not descrizione:
                    raise ValueError("Descrizione dell'elemento assente.")
                posizione.update(tipo_nutriente=tipo, descrizione=descrizione)
                if _porzione(riga["porzione_quantita"], riga["porzione_unita"]) != porzione:
                    raise ValueError("Porzione discordante con l'anagrafica.")
                unita = _testo(riga["unita_misura"]) or "Non specificata"
                if descrizione in attesi[catalogo] and attesi[catalogo][descrizione]["unita_di_misura"] != unita:
                    raise ValueError("Unità discordanti per lo stesso elemento.")
                tecnica = _testo(riga["metodiche"]) or "Non specificata"
                qualitativo = tipo == "corpoaminoacidi" and descrizione == "Aminoacido limitante"
                valore, testo = _risultato(riga["valore_100g"], qualitativo)
                valore_porzione, testo_porzione = _risultato(riga["valore_porzione"], qualitativo)
                minimo, massimo = _numero(riga["min"]), _numero(riga["max"])
                if minimo is not None and massimo is not None and minimo > massimo:
                    raise ValueError("Minimo maggiore del massimo.")
                contenuto = dict(zip(CAMPI_VALORE, (
                    valore, testo, minimo, massimo, valore_porzione, testo_porzione,
                    _testo(riga["origine_dato"]) or None, _testo(riga["referenze"]) or None,
                )))
                righe_grezze.append(contenuto)
                attesi[corpo][codice] = dict(zip(CAMPI_CORPO, (100.0, "g", *porzione)))
                attesi[catalogo][descrizione] = {"unita_di_misura": unita}
                attesi["tecnica"][tecnica] = {}
                chiave = codice, descrizione, tecnica
                if chiave in attesi[valori]:
                    dettaglio = {**posizione, "prima_riga_csv": posizioni[valori, chiave]["numero_riga_csv"],
                                 "valori_sorgente": riga}
                    if attesi[valori][chiave] != contenuto:
                        raise ValueError("Duplicati sorgente discordanti.")
                    report["duplicati_sorgente"].append(dettaglio)
                    continue
                attesi[valori][chiave] = contenuto
                posizioni[valori, chiave] = posizione
                if valore is not None and ((minimo is not None and valore < minimo)
                                           or (massimo is not None and valore > massimo)):
                    report["avvisi"].append({**posizione, "tipo": "valore_fuori_limiti",
                                             "valori_sorgente": riga})
                if porzione == (None, None) and (valore_porzione is not None or testo_porzione is not None):
                    report["avvisi"].append({**posizione, "tipo": "risultato_porzione_senza_metadati",
                                             "valori_sorgente": riga})
            except ValueError as errore:
                report["errori"].append({**posizione, "ambito": "sorgente", "messaggio": str(errore),
                                         "valori_sorgente": riga})
    uniche = [contenuto for *_, valori in CLASSI.values() for contenuto in attesi[valori].values()]
    report["sorgente"] = {
        "alimenti": len(porzioni), "file_letti": len(impronte), "righe_composizione": raw_count,
        "misurazioni_uniche": len(uniche), "copie_identiche": len(report["duplicati_sorgente"]),
        "righe_non_valide": len(report["errori"]) - errori_iniziali,
        "profilo_grezzo": _profilo(righe_grezze), "profilo_deduplicato": _profilo(uniche),
    }
    return attesi, impronte


def _indice(righe, campi_chiave, report, tabella):
    indice = {}
    for riga in righe:
        chiave = tuple(riga[campo] for campo in campi_chiave)
        chiave = chiave[0] if len(chiave) == 1 else chiave
        if chiave in indice:
            report["duplicati_database"].append({"tabella": tabella, "chiave": chiave})
        indice[chiave] = riga
    return indice


def _confronta(tabella, attesi, presenti, report):
    differenze = []
    for chiave in attesi.keys() - presenti.keys():
        differenze.append({"chiave": chiave, "tipo": "mancante"})
    for chiave in presenti.keys() - attesi.keys():
        differenze.append({"chiave": chiave, "tipo": "in_eccesso"})
    for chiave in attesi.keys() & presenti.keys():
        campi = {campo: {"atteso": valore, "trovato": presenti[chiave].get(campo)}
                 for campo, valore in attesi[chiave].items() if presenti[chiave].get(campo) != valore}
        if campi:
            differenze.append({"chiave": chiave, "tipo": "contenuto_discordante", "campi": campi})
    report["confronti"][tabella] = {
        "esito": "fallito" if differenze else "superato",
        "attesi": len(attesi), "trovati": len(presenti), "differenze": differenze,
    }
    if differenze:
        report["errori"].append({"ambito": "confronto", "tabella": tabella,
                                 "messaggio": f"{len(differenze)} differenze rispetto alla sorgente."})


def _database(dati, attesi, report):
    alimenti_db = _indice(dati["anagrafica_alimenti"], ("codice_alimento",), report, "anagrafica_alimenti")
    tecniche = _indice(dati["tecnica"], ("id",), report, "tecnica")
    tecniche_per_nome = _indice(dati["tecnica"], ("tipo_tecnica",), report, "tecnica")
    if attesi is not None:
        _confronta("anagrafica_alimenti", attesi["anagrafica_alimenti"], alimenti_db, report)
        _confronta("tecnica", attesi["tecnica"], tecniche_per_nome, report)
    for codice in alimenti_db:
        if not any(r["codice_alimento"] == codice for r in dati["corponutriente"]):
            report["relazioni_non_valide"].append({"tipo": "alimento_senza_corponutriente", "codice_alimento": codice})
    for tipo, (corpo, catalogo, nome, valori) in CLASSI.items():
        corpi_id = _indice(dati[corpo], ("id",), report, corpo)
        corpi_codice = _indice(dati[corpo], ("codice_alimento",), report, corpo)
        elementi_id = _indice(dati[catalogo], ("id",), report, catalogo)
        elementi_nome = _indice(dati[catalogo], (nome,), report, catalogo)
        _indice(dati[valori], (f"id_{corpo}", f"id_{catalogo}", "id_tecnica"), report, valori)
        for record in dati[corpo]:
            if record["codice_alimento"] not in alimenti_db:
                report["relazioni_non_valide"].append({"tabella": corpo, "id": record["id"], "tipo": "corpo_senza_alimento"})
        if corpo != "corponutriente":
            collegati = {r[f"id_{corpo}"] for r in dati[valori]}
            for id_corpo in corpi_id.keys() - collegati:
                report["corpi_facoltativi_vuoti"].append({"tabella": corpo, "id": id_corpo,
                                                         "codice_alimento": corpi_id[id_corpo]["codice_alimento"]})
        naturali = {}
        for record in dati[valori]:
            corpo_db, elemento, tecnica = (corpi_id.get(record[f"id_{corpo}"]),
                                          elementi_id.get(record[f"id_{catalogo}"]), tecniche.get(record["id_tecnica"]))
            for riferimento, contenuto in (("corpo", corpo_db), ("elemento", elemento), ("tecnica", tecnica)):
                if contenuto is None:
                    report["relazioni_non_valide"].append({"tabella": valori, "id": record["id"], "tipo": f"valore_senza_{riferimento}"})
            for numerico, testuale in (("valore", "valore_testuale"), ("valore_porzione", "valore_porzione_testuale")):
                testo = record[testuale]
                if (record[numerico] is not None and testo is not None) or testo == "":
                    report["valori_non_validi"].append({"tabella": valori, "id": record["id"], "tipo": "coppia_numerico_testuale_non_valida"})
                qualitativo = tipo == "corpoaminoacidi" and elemento and elemento[nome] == "Aminoacido limitante"
                if testo is not None and testo != "tr" and not qualitativo:
                    report["valori_non_validi"].append({"tabella": valori, "id": record["id"], "tipo": "testo_non_ammesso"})
            for campo in ("valore", "min", "max", "valore_porzione"):
                if record[campo] is not None and not math.isfinite(record[campo]):
                    report["valori_non_validi"].append({"tabella": valori, "id": record["id"], "tipo": "numero_non_finito", "campo": campo})
            if record["min"] is not None and record["max"] is not None and record["min"] > record["max"]:
                report["valori_non_validi"].append({"tabella": valori, "id": record["id"], "tipo": "min_maggiore_max"})
            if corpo_db and elemento and tecnica:
                naturali[corpo_db["codice_alimento"], elemento[nome], tecnica["tipo_tecnica"]] = record
        if attesi is not None:
            _confronta(corpo, attesi[corpo], corpi_codice, report)
            _confronta(catalogo, attesi[catalogo], elementi_nome, report)
            _confronta(valori, attesi[valori], naturali, report)
    for campo in ("duplicati_database", "relazioni_non_valide", "corpi_facoltativi_vuoti", "valori_non_validi"):
        report["controlli"][campo] = {"esito": "fallito" if report[campo] else "superato", "numero": len(report[campo])}
        if report[campo]:
            report["errori"].append({"ambito": "integrita", "messaggio": campo, "numero": len(report[campo])})
    report["profilo_database"] = _profilo(record for *_, valori in CLASSI.values() for record in dati[valori])


def _snapshot(connessione, schema):
    metadata = sa.MetaData(schema=schema)
    metadata.reflect(connessione)
    dati = {}
    tabelle = {}
    for tabella in metadata.sorted_tables:
        righe = list(connessione.execute(sa.select(tabella)).mappings())
        dati[tabella.name] = [dict(riga) for riga in righe]
        ordinati = sorted([tuple(riga.values()) for riga in righe], key=repr)
        tabelle[tabella.name] = {"righe": len(righe), "sha256": hashlib.sha256(repr(ordinati).encode("utf-8")).hexdigest()}
    sequenze = []
    if connessione.dialect.name == "postgresql":
        sequenze = [dict(riga) for riga in connessione.execute(sa.text(
            "SELECT sequencename,last_value FROM pg_sequences WHERE schemaname='public' ORDER BY sequencename"
        )).mappings()]
    return dati, {"tabelle": tabelle, "sequenze": sequenze}


def _impronta_crea(snapshot):
    """Restringe uno snapshot alle tabelle e alle sequenze CREA."""
    return {
        "tabelle": {nome: dati for nome, dati in snapshot["tabelle"].items() if nome in TABELLE_CREA},
        "sequenze": [sequenza for sequenza in snapshot["sequenze"]
                     if sequenza["sequencename"] in SEQUENZE_CREA],
    }


def _provenienza(percorso, snapshot, report, radice):
    if percorso is None or not percorso.is_file():
        report["controlli"]["caricamento_step7"] = {"esito": "non_disponibile"}
        return
    caricamento = json.loads(percorso.read_text(encoding="utf-8"))
    manifest_path = Path(caricamento["manifest_sorgenti"]).resolve()
    if not manifest_path.is_relative_to(radice.resolve()):
        raise ValueError("Manifest del caricamento esterno alla radice del progetto.")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    diverse = []
    for nome, impronta in manifest.items():
        sorgente = (radice / nome).resolve()
        if not sorgente.is_relative_to(radice.resolve()):
            raise ValueError("Percorso sorgente esterno alla radice del progetto.")
        if not sorgente.is_file() or hashlib.sha256(sorgente.read_bytes()).hexdigest() != impronta:
            diverse.append(nome)
    stato_finale = caricamento["stato_finale"]
    database_uguale = _impronta_crea(snapshot) == _impronta_crea(stato_finale)
    tabelle_escluse = sorted((set(snapshot["tabelle"]) | set(stato_finale["tabelle"])) - TABELLE_CREA)
    errori_fasi = []
    fasi = caricamento.get("fasi", [])
    nomi_fasi = {f"{prefisso}_{azione}" for prefisso in ("corpi", "valori")
                 for azione in ("simulazione", "importazione", "riesecuzione")}
    if fasi and (len(fasi) != 6 or {fase["nome"] for fase in fasi} != nomi_fasi):
        errori_fasi.append({"messaggio": "Archivio delle sei fasi incompleto o duplicato."})
    for fase in fasi:
        archivio = Path(fase["report"]).resolve()
        if not archivio.is_relative_to(radice.resolve()):
            raise ValueError("Report di importazione esterno alla radice del progetto.")
        importazione = json.loads(archivio.read_text(encoding="utf-8"))
        prefisso = "corpi" if fase["nome"].startswith("corpi_") else "valori"
        tabelle = ([corpo for corpo, *_ in CLASSI.values() if corpo != "corponutriente"]
                   if prefisso == "corpi" else [valori for *_, valori in CLASSI.values()])
        confronti = report.get("confronti", {})
        if all(tabella in confronti for tabella in tabelle):
            attesi = {tabella: confronti[tabella]["attesi"] for tabella in tabelle}
            coerenti = importazione[f"{prefisso}_previsti"] == attesi
            for tabella, numero in attesi.items():
                coerenti = coerenti and numero == sum(importazione[f"{prefisso}_{voce}"][tabella]
                                                     for voce in ("da_creare", "da_aggiornare", "invariati"))
                if not importazione["dry_run"]:
                    coerenti = coerenti and numero == sum(importazione[f"{prefisso}_{voce}"][tabella]
                                                         for voce in ("creati", "aggiornati", "invariati"))
            if not coerenti:
                errori_fasi.append({"fase": fase["nome"], "messaggio": "Conteggi importatore discordanti dalla sorgente."})
        if (importazione["id_esecuzione"] != fase["id_esecuzione_importatore"]
                or importazione["fase"] != "completato" or importazione["numero_errori"] != 0):
            errori_fasi.append({"fase": fase["nome"], "messaggio": "Identificativo o esito del report non coerente."})
    valido = caricamento["stato"] == "completato" and not diverse and database_uguale and not errori_fasi
    report["controlli"]["caricamento_step7"] = {
        "esito": "superato" if valido else "fallito", "id_esecuzione": caricamento["id_esecuzione"],
        "file_manifest": len(manifest), "sorgenti_discordanti": diverse,
        "database_e_sequenze_identici": database_uguale,
        "tabelle_confrontate": len(TABELLE_CREA), "tabelle_escluse": tabelle_escluse,
        "report_fasi_verificati": len(fasi), "errori_fasi": errori_fasi,
    }
    if not valido:
        report["errori"].append({"ambito": "provenienza", "messaggio": "Sorgenti o stato database diversi dal caricamento certificato."})


def _json_sicuro(valore):
    if isinstance(valore, float) and not math.isfinite(valore):
        return str(valore)
    if isinstance(valore, dict):
        return {chiave: _json_sicuro(contenuto) for chiave, contenuto in valore.items()}
    if isinstance(valore, (list, tuple)):
        return [_json_sicuro(contenuto) for contenuto in valore]
    return valore


def _salva(report, percorso):
    percorso = Path(percorso)
    percorso.parent.mkdir(parents=True, exist_ok=True)
    temporaneo = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=percorso.parent,
                                         prefix=f".{percorso.name}.", suffix=".tmp", delete=False) as file:
            temporaneo = Path(file.name)
            json.dump(_json_sicuro(report), file, ensure_ascii=False, indent=2, allow_nan=False)
        os.replace(temporaneo, percorso)
    finally:
        if temporaneo is not None:
            temporaneo.unlink(missing_ok=True)


def verifica_dataset(motore=engine, anagrafica=FOODS_FILE, composizioni=COMPOSITION_DATA_DIR,
                     percorso_report=REPORT_FILE, caricamento=CARICAMENTO_FILE, radice=PROJECT_ROOT):
    """Verifica tutte le sorgenti e legge il database con protezione read-only."""
    report = {
        "versione_report": 1, "id_verifica": str(uuid.uuid4()), "stato": "in_corso",
        "inizio_utc": datetime.now(timezone.utc).isoformat(), "fine_utc": None,
        "controlli": {}, "confronti": {}, "avvisi": [], "errori": [],
        "duplicati_sorgente": [], "duplicati_database": [], "relazioni_non_valide": [],
        "corpi_facoltativi_vuoti": [], "valori_non_validi": [],
    }
    connessione = None
    query_only_precedente = None
    try:
        attesi, impronte = _sorgenti(Path(anagrafica), Path(composizioni), report)
        sorgente_valida = not report["errori"]
        report["controlli"]["sorgente"] = {"esito": "superato" if sorgente_valida else "fallito"}
        connessione = motore.connect()
        schema = "public" if connessione.dialect.name == "postgresql" else None
        if connessione.dialect.name == "postgresql":
            connessione = connessione.execution_options(isolation_level="REPEATABLE READ", postgresql_readonly=True)
            protetto = connessione.scalar(sa.text("SHOW transaction_read_only")) == "on"
            report["database"] = connessione.scalar(sa.text("SELECT current_database()"))
        elif connessione.dialect.name == "sqlite":
            query_only_precedente = connessione.exec_driver_sql("PRAGMA query_only").scalar_one()
            connessione.exec_driver_sql("PRAGMA query_only=ON")
            protetto = connessione.exec_driver_sql("PRAGMA query_only").scalar_one() == 1
            report["database"] = "sqlite"
        else:
            raise ValueError("Motore non supportato dalla verifica protetta in sola lettura.")
        report["sola_lettura"] = protetto
        if not protetto:
            raise ValueError("Connessione non protetta in sola lettura.")
        differenze_schema = compare_metadata(MigrationContext.configure(connessione, opts={"compare_type": True}), Base.metadata)
        report["controlli"]["schema"] = {"esito": "fallito" if differenze_schema else "superato",
                                           "differenze": [repr(d) for d in differenze_schema]}
        if differenze_schema:
            report["errori"].append({"ambito": "schema", "messaggio": "Schema diverso dai modelli."})
        dati, prima = _snapshot(connessione, schema)
        _database(dati, attesi if sorgente_valida else None, report)
        if sorgente_valida:
            if report["profilo_database"] != report["sorgente"]["profilo_deduplicato"]:
                report["errori"].append({"ambito": "profili", "messaggio": "Profili numerici/testuali discordanti."})
            report["controlli"]["profili_campi"] = {"esito": "superato" if report["profilo_database"] == report["sorgente"]["profilo_deduplicato"] else "fallito"}
        _provenienza(Path(caricamento) if caricamento is not None else None, prima, report, Path(radice))
        _, dopo = _snapshot(connessione, schema)
        report["snapshot_database"] = dopo
        stabili = all(Path(nome).is_file() and hashlib.sha256(Path(nome).read_bytes()).hexdigest() == impronta
                      for nome, impronta in impronte.items())
        report["controlli"]["verifica_non_modificante"] = {
            "esito": "superato" if prima == dopo and stabili else "fallito",
            "database_e_sequenze_invariati": prima == dopo, "csv_invariati": stabili,
        }
        if prima != dopo or not stabili:
            report["errori"].append({"ambito": "stabilita", "messaggio": "Sorgenti o snapshot cambiati durante la verifica."})
        report["stato"] = "non_conforme" if report["errori"] else "verificato"
    except Exception as errore:
        report["stato"] = "errore"
        report["errori"].append({"ambito": "esecuzione", "tipo": type(errore).__name__, "messaggio": str(errore)})
    finally:
        if connessione is not None:
            try:
                connessione.rollback()
                if query_only_precedente is not None:
                    connessione.exec_driver_sql(f"PRAGMA query_only={query_only_precedente}")
                    connessione.rollback()
            finally:
                connessione.close()
    report["fine_utc"] = datetime.now(timezone.utc).isoformat()
    report["numero_errori"] = len(report["errori"])
    report["numero_avvisi"] = len(report["avvisi"])
    report["avvisi_per_tipo"] = dict(Counter(avviso["tipo"] for avviso in report["avvisi"]))
    _salva(report, percorso_report)
    return report


def main():
    parser = argparse.ArgumentParser(description="Verifica indipendente e in sola lettura del dataset CREA.")
    parser.add_argument("--anagrafica", type=Path, default=FOODS_FILE)
    parser.add_argument("--composizioni", type=Path, default=COMPOSITION_DATA_DIR)
    parser.add_argument("--report", type=Path, default=REPORT_FILE)
    argomenti = parser.parse_args()
    report = verifica_dataset(anagrafica=argomenti.anagrafica, composizioni=argomenti.composizioni,
                              percorso_report=argomenti.report)
    print(f"{report['stato']}: {report['numero_errori']} errori, {report['numero_avvisi']} avvisi. Report: {argomenti.report}")
    raise SystemExit(0 if report["stato"] == "verificato" else 1)


if __name__ == "__main__":
    main()
