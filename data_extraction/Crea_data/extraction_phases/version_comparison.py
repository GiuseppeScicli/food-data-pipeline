"""Confronta l'aggiornamento CREA corrente con l'ultimo snapshot pubblicato."""

import csv
import hashlib
import json
from datetime import datetime
from pathlib import Path

from ..utils.utils import salva_json
from ..project_path import (
    COMPOSITION_DATA_DIR,
    FOODS_FILE,
    FOOD_LINKS_FILE,
    FOOD_LANGUAL_FILE,
    HTML_FOODS_DIR,
    RAW_DATA_DIR,
    SNAPSHOTS_DIR,
    VERSION_COMPARISON_FILE,
)

CAMPI_IDENTITA_COMPOSIZIONE = (
    "descrizione",
    "unita_misura",
    "tipo_nutriente",
)


def _codice_da_link(link):
    """Ricava il codice alimento dall'ultimo segmento dell'URL."""
    return link.rstrip("/").split("/")[-1]


def _carica_link_per_codice(percorso):
    """Carica una lista di URL e la indicizza per codice alimento."""
    percorso = Path(percorso)
    with percorso.open(encoding="utf-8") as file:
        links = json.load(file)

    if not isinstance(links, list):
        raise ValueError(f"Lista link non valida: {percorso}")

    link_per_codice = {}
    for link in links:
        if not isinstance(link, str) or not link.strip():
            raise ValueError(f"Link non valido in: {percorso}")
        codice = _codice_da_link(link)
        if not codice or codice in link_per_codice:
            raise ValueError(
                f"Codice alimento assente o duplicato in: {percorso}"
            )
        link_per_codice[codice] = link
    return link_per_codice


def _calcola_hash_file(percorso):
    """Calcola SHA-256 sui byte del file senza caricarlo interamente in memoria."""
    hash_file = hashlib.sha256()
    with Path(percorso).open("rb") as file:
        for blocco in iter(lambda: file.read(8192), b""):
            hash_file.update(blocco)
    return hash_file.hexdigest()


def _carica_csv_per_chiave(percorso, campo_chiave):
    """Carica un CSV come dizionario, preservando tutti i valori come stringhe."""
    percorso = Path(percorso)
    with percorso.open(encoding="utf-8-sig", newline="") as file:
        lettore = csv.DictReader(file)
        if not lettore.fieldnames or campo_chiave not in lettore.fieldnames:
            raise ValueError(
                f"Campo {campo_chiave!r} assente nel CSV: {percorso}"
            )
        record_per_chiave = {}
        for record in lettore:
            chiave = record.get(campo_chiave)
            if not chiave or chiave in record_per_chiave:
                raise ValueError(
                    f"Chiave assente o duplicata nel CSV: {percorso}"
                )
            record_per_chiave[chiave] = {
                campo: "" if valore is None else valore
                for campo, valore in record.items()
                if campo == campo_chiave or valore not in (None, "")
            }
    return record_per_chiave


def _carica_json_dizionario(percorso):
    """Carica un JSON la cui radice deve essere un dizionario."""
    percorso = Path(percorso)
    with percorso.open(encoding="utf-8") as file:
        dati = json.load(file)
    if not isinstance(dati, dict):
        raise ValueError(f"Dizionario JSON non valido: {percorso}")
    return dati


def _carica_composizione(percorso, codice):
    """Indicizza le righe nutrizionali tramite la loro identità semantica."""
    percorso = Path(percorso)
    with percorso.open(encoding="utf-8-sig", newline="") as file:
        lettore = csv.DictReader(file)
        intestazioni = lettore.fieldnames or []
        campi_mancanti = [
            campo
            for campo in CAMPI_IDENTITA_COMPOSIZIONE
            if campo not in intestazioni
        ]
        if campi_mancanti:
            raise ValueError(
                f"Campi identità mancanti per {codice}: {campi_mancanti}"
            )

        righe = {}
        for record in lettore:
            record = {
                campo: "" if valore is None else valore
                for campo, valore in record.items()
            }
            identita = tuple(
                record[campo] for campo in CAMPI_IDENTITA_COMPOSIZIONE
            )
            if identita in righe:
                raise ValueError(
                    f"Nutriente duplicato per {codice}: {identita}"
                )
            righe[identita] = record
    return righe


def _confronta_dizionari(precedente, corrente, campi_ignorati=()):
    """Restituisce differenze campo per campo tra due dizionari."""
    campi_ignorati = set(campi_ignorati)
    chiavi_precedenti = set(precedente) - campi_ignorati
    chiavi_correnti = set(corrente) - campi_ignorati
    chiavi_comuni = chiavi_precedenti & chiavi_correnti
    return {
        "aggiunti": {
            chiave: corrente[chiave]
            for chiave in sorted(chiavi_correnti - chiavi_precedenti)
        },
        "rimossi": {
            chiave: precedente[chiave]
            for chiave in sorted(chiavi_precedenti - chiavi_correnti)
        },
        "modificati": {
            chiave: {
                "precedente": precedente[chiave],
                "corrente": corrente[chiave],
            }
            for chiave in sorted(chiavi_comuni)
            if precedente[chiave] != corrente[chiave]
        },
    }


def _contiene_differenze(differenze):
    """Indica se almeno una delle categorie del confronto non è vuota."""
    return any(differenze.values())


def _confronta_composizioni(precedente, corrente):
    """Confronta nutrienti aggiunti, rimossi e modificati."""
    identita_precedenti = set(precedente)
    identita_correnti = set(corrente)

    def descrivi_riga(identita, record):
        return {
            "identita": dict(zip(CAMPI_IDENTITA_COMPOSIZIONE, identita)),
            "dati": record,
        }

    aggiunti = [
        descrivi_riga(identita, corrente[identita])
        for identita in sorted(identita_correnti - identita_precedenti)
    ]
    rimossi = [
        descrivi_riga(identita, precedente[identita])
        for identita in sorted(identita_precedenti - identita_correnti)
    ]
    modificati = []
    for identita in sorted(identita_precedenti & identita_correnti):
        differenze = _confronta_dizionari(
            precedente[identita],
            corrente[identita],
            campi_ignorati=("codice_alimento", *CAMPI_IDENTITA_COMPOSIZIONE),
        )
        if _contiene_differenze(differenze):
            modificati.append(
                {
                    "identita": dict(
                        zip(CAMPI_IDENTITA_COMPOSIZIONE, identita)
                    ),
                    "differenze": differenze,
                }
            )
    return {
        "aggiunti": aggiunti,
        "rimossi": rimossi,
        "modificati": modificati,
    }


def _ultimo_snapshot(directory_snapshots):
    """Restituisce l'ultimo snapshot pubblicato, ignorando le temporanee."""
    directory_snapshots = Path(directory_snapshots)
    if not directory_snapshots.is_dir():
        return None

    candidati = [
        percorso
        for percorso in directory_snapshots.iterdir()
        if percorso.is_dir()
        and not percorso.name.startswith(".")
        and (percorso / "manifest_snapshot.json").is_file()
    ]
    return max(candidati, key=lambda percorso: percorso.name, default=None)


def _percorso_archiviato(percorso_corrente, snapshot, raw_data_dir):
    """Ricostruisce nello snapshot il percorso relativo ai dati CREA."""
    try:
        percorso_relativo = Path(percorso_corrente).relative_to(raw_data_dir)
    except ValueError as errore:
        raise ValueError(
            f"Percorso esterno ai dati CREA: {percorso_corrente}"
        ) from errore
    return snapshot / percorso_relativo


def genera_confronto_versione_precedente(
    percorso_links=FOOD_LINKS_FILE,
    directory_html=HTML_FOODS_DIR,
    directory_snapshots=SNAPSHOTS_DIR,
    percorso_report=VERSION_COMPARISON_FILE,
    raw_data_dir=RAW_DATA_DIR,
):
    """Confronta link e hash HTML correnti con l'ultimo snapshot e salva il report.

    Gli HTML sono considerati uguali soltanto quando il loro SHA-256 coincide.
    Non viene effettuata alcuna normalizzazione o interpretazione semantica.
    """
    percorso_links = Path(percorso_links)
    directory_html = Path(directory_html)
    raw_data_dir = Path(raw_data_dir)
    snapshot_precedente = _ultimo_snapshot(directory_snapshots)
    link_correnti = _carica_link_per_codice(percorso_links)

    if snapshot_precedente is None:
        link_precedenti = {}
        directory_html_precedente = None
    else:
        link_precedenti = _carica_link_per_codice(
            _percorso_archiviato(
                percorso_links,
                snapshot_precedente,
                raw_data_dir,
            )
        )
        directory_html_precedente = _percorso_archiviato(
            directory_html,
            snapshot_precedente,
            raw_data_dir,
        )

    codici_correnti = set(link_correnti)
    codici_precedenti = set(link_precedenti)
    codici_comuni = codici_correnti & codici_precedenti

    link_aggiunti = [
        {"codice": codice, "link": link_correnti[codice]}
        for codice in sorted(codici_correnti - codici_precedenti)
    ]
    link_rimossi = [
        {"codice": codice, "link": link_precedenti[codice]}
        for codice in sorted(codici_precedenti - codici_correnti)
    ]
    link_modificati = [
        {
            "codice": codice,
            "link_precedente": link_precedenti[codice],
            "link_corrente": link_correnti[codice],
        }
        for codice in sorted(codici_comuni)
        if link_precedenti[codice] != link_correnti[codice]
    ]

    html_nuovi = []
    html_rimossi = []
    html_modificati = []
    html_invariati = 0
    html_assenti_in_entrambe = []

    for codice in sorted(codici_correnti | codici_precedenti):
        html_corrente = directory_html / f"{codice}.html"
        html_precedente = (
            directory_html_precedente / f"{codice}.html"
            if directory_html_precedente is not None
            else None
        )
        # La cache può conservare HTML obsoleti: un file conta come corrente
        # soltanto se il suo codice appartiene anche al catalogo corrente.
        corrente_presente = (
            codice in codici_correnti and html_corrente.is_file()
        )
        precedente_presente = (
            codice in codici_precedenti
            and html_precedente is not None
            and html_precedente.is_file()
        )

        if corrente_presente and not precedente_presente:
            html_nuovi.append(codice)
        elif precedente_presente and not corrente_presente:
            html_rimossi.append(codice)
        elif not corrente_presente and not precedente_presente:
            html_assenti_in_entrambe.append(codice)
        else:
            hash_corrente = _calcola_hash_file(html_corrente)
            hash_precedente = _calcola_hash_file(html_precedente)
            if hash_corrente == hash_precedente:
                html_invariati += 1
            else:
                html_modificati.append(
                    {
                        "codice": codice,
                        "hash_precedente": hash_precedente,
                        "hash_corrente": hash_corrente,
                    }
                )

    report = {
        "versione_report": 1,
        "generato_il": datetime.now().astimezone().isoformat(
            timespec="microseconds"
        ),
        "confronto_completato": True,
        "snapshot_precedente_disponibile": snapshot_precedente is not None,
        "snapshot_precedente": (
            snapshot_precedente.name if snapshot_precedente is not None else None
        ),
        "percorso_snapshot_precedente": (
            str(snapshot_precedente)
            if snapshot_precedente is not None
            else None
        ),
        "metodo_confronto_html": "sha256_byte_per_byte",
        "link": {
            "aggiunti": link_aggiunti,
            "rimossi": link_rimossi,
            "modificati": link_modificati,
            "invariati": len(codici_comuni) - len(link_modificati),
        },
        "html": {
            "nuovi": html_nuovi,
            "rimossi": html_rimossi,
            "modificati": html_modificati,
            "invariati": html_invariati,
            "assenti_in_entrambe": html_assenti_in_entrambe,
        },
    }
    salva_json(report, percorso_report)
    return report


def approfondisci_confronto_dati_estratti(
    report,
    percorso_anagrafica=FOODS_FILE,
    percorso_langual=FOOD_LANGUAL_FILE,
    directory_composizioni=COMPOSITION_DATA_DIR,
    directory_snapshots=SNAPSHOTS_DIR,
    percorso_report=VERSION_COMPARISON_FILE,
    raw_data_dir=RAW_DATA_DIR,
):
    """Confronta i dati estratti soltanto per HTML nuovi o modificati."""
    if not report.get("confronto_completato"):
        raise ValueError("Il confronto degli hash HTML non è stato completato.")

    html = report.get("html")
    if not isinstance(html, dict):
        raise ValueError("La sezione HTML del report non è valida.")

    codici_nuovi = set(html.get("nuovi", []))
    codici_modificati = {
        elemento["codice"]
        for elemento in html.get("modificati", [])
    }
    codici_da_approfondire = sorted(codici_nuovi | codici_modificati)

    # Con tutti gli hash invariati non serve aprire anagrafica, LanguaL o CSV
    # nutrizionali. Gli HTML rimossi restano comunque visibili nel riepilogo.
    if not codici_da_approfondire:
        report["confronto_dati_estratti"] = {
            "completato": True,
            "criterio_selezione": "html_nuovo_o_hash_sha256_modificato",
            "codici_analizzati": [],
            "codici_con_dati_modificati": [],
            "codici_senza_dati_modificati": [],
            "codici_html_rimossi": html.get("rimossi", []),
            "dettagli": {},
        }
        salva_json(report, percorso_report)
        return report

    anagrafiche_correnti = _carica_csv_per_chiave(
        percorso_anagrafica,
        "Codice Alimento",
    )
    langual_corrente = _carica_json_dizionario(percorso_langual)
    directory_composizioni = Path(directory_composizioni)
    raw_data_dir = Path(raw_data_dir)

    id_snapshot_precedente = report.get("snapshot_precedente")
    if codici_modificati and not id_snapshot_precedente:
        raise ValueError(
            "HTML modificati presenti senza uno snapshot precedente."
        )

    if id_snapshot_precedente:
        snapshot_precedente = (
            Path(directory_snapshots) / id_snapshot_precedente
        )
        anagrafiche_precedenti = _carica_csv_per_chiave(
            _percorso_archiviato(
                percorso_anagrafica,
                snapshot_precedente,
                raw_data_dir,
            ),
            "Codice Alimento",
        )
        langual_precedente = _carica_json_dizionario(
            _percorso_archiviato(
                percorso_langual,
                snapshot_precedente,
                raw_data_dir,
            )
        )
        composizioni_precedenti = _percorso_archiviato(
            directory_composizioni,
            snapshot_precedente,
            raw_data_dir,
        )
    else:
        anagrafiche_precedenti = {}
        langual_precedente = {}
        composizioni_precedenti = None

    dettagli = {}
    codici_con_dati_modificati = []
    codici_senza_dati_modificati = []

    for codice in codici_da_approfondire:
        if codice not in anagrafiche_correnti:
            raise ValueError(f"Anagrafica corrente assente per {codice}.")
        if codice not in langual_corrente:
            raise ValueError(f"Dati LanguaL correnti assenti per {codice}.")

        composizione_corrente = _carica_composizione(
            directory_composizioni / f"alimento_{codice}.csv",
            codice,
        )

        if codice in codici_nuovi:
            dettaglio = {
                "tipo_html": "nuovo",
                "dati_estratti_modificati": True,
                "anagrafica": {
                    "stato": "aggiunta",
                    "corrente": anagrafiche_correnti[codice],
                },
                "langual": {
                    "stato": "aggiunto",
                    "corrente": langual_corrente[codice],
                },
                "composizione": {
                    "stato": "aggiunta",
                    "corrente": list(composizione_corrente.values()),
                },
            }
            codici_con_dati_modificati.append(codice)
        else:
            if codice not in anagrafiche_precedenti:
                raise ValueError(
                    f"Anagrafica precedente assente per {codice}."
                )
            if codice not in langual_precedente:
                raise ValueError(
                    f"Dati LanguaL precedenti assenti per {codice}."
                )

            differenze_anagrafica = _confronta_dizionari(
                anagrafiche_precedenti[codice],
                anagrafiche_correnti[codice],
                campi_ignorati=("Codice Alimento",),
            )
            differenze_langual = _confronta_dizionari(
                langual_precedente[codice],
                langual_corrente[codice],
            )
            composizione_precedente = _carica_composizione(
                composizioni_precedenti / f"alimento_{codice}.csv",
                codice,
            )
            differenze_composizione = _confronta_composizioni(
                composizione_precedente,
                composizione_corrente,
            )
            dati_modificati = any(
                (
                    _contiene_differenze(differenze_anagrafica),
                    _contiene_differenze(differenze_langual),
                    _contiene_differenze(differenze_composizione),
                )
            )
            dettaglio = {
                "tipo_html": "modificato",
                "dati_estratti_modificati": dati_modificati,
                "anagrafica": differenze_anagrafica,
                "langual": differenze_langual,
                "composizione": differenze_composizione,
            }
            if dati_modificati:
                codici_con_dati_modificati.append(codice)
            else:
                codici_senza_dati_modificati.append(codice)

        dettagli[codice] = dettaglio

    report["confronto_dati_estratti"] = {
        "completato": True,
        "criterio_selezione": "html_nuovo_o_hash_sha256_modificato",
        "codici_analizzati": codici_da_approfondire,
        "codici_con_dati_modificati": codici_con_dati_modificati,
        "codici_senza_dati_modificati": codici_senza_dati_modificati,
        "codici_html_rimossi": html.get("rimossi", []),
        "dettagli": dettagli,
    }
    salva_json(report, percorso_report)
    return report
