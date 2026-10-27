"""Importa i soli corpi nutrizionali facoltativi dalle composizioni CREA."""

import argparse
import math
import re
from dataclasses import dataclass

import pandas as pd
from sqlalchemy import select

from app.core.database import SessionLocal
from app.models.alimenti import (
    Angrafica_alimenti,
    Corpoaltri,
    Corpoaminoacidi,
    Corpograssi,
    Corpominerale,
    Corponutriente,
    Corpovitamine,
    Corpozuccheri,
)
from database.seeds.import_anagrafica_crea import leggi_anagrafica
from data_extraction.Crea_data.extraction_phases.import_composizione_alimenti import (
    estrazione_dati_alimento,
)
from data_extraction.Crea_data.utils.utils import normalizza_spazi, salva_json
from data_extraction.project_path import RAW_DATA_DIR


REPORT_FILE = RAW_DATA_DIR / "summary" / "database_corpi_import.json"
CORPI_FACOLTATIVI = {
    "corpominerali": Corpominerale,
    "corpovitamine": Corpovitamine,
    "corpoaminoacidi": Corpoaminoacidi,
    "corpograssi": Corpograssi,
    "corpozuccheri": Corpozuccheri,
    "corpoaltri": Corpoaltri,
}
COLONNE_OBBLIGATORIE = {
    "codice_alimento", "tipo_nutriente", "porzione_quantita", "porzione_unita",
}
CAMPI_CORPO = (
    "quantita_riferimento", "unita_riferimento",
    "quantita_porzione_standard", "unita_porzione_standard",
)
PATTERN_QUANTITA = re.compile(r"^\d+(?:[.,]\d+)?$")


@dataclass(frozen=True)
class CorpiAlimentoImport:
    codice_alimento: str
    tipi: tuple[str, ...]
    quantita_porzione: float | None
    unita_porzione: str | None


def _testo_o_none(valore):
    if valore is None or pd.isna(valore):
        return None
    return normalizza_spazi(valore) or None


def _porzione(quantita, unita, contesto):
    quantita = _testo_o_none(quantita)
    unita = _testo_o_none(unita)
    if quantita is None and unita is None:
        return None, None
    if quantita is None or unita is None:
        raise ValueError(f"{contesto}: porzione incompleta.")
    if not PATTERN_QUANTITA.fullmatch(quantita):
        raise ValueError(f"{contesto}: quantità della porzione non valida: {quantita!r}.")
    numero = float(quantita.replace(",", "."))
    if not math.isfinite(numero) or numero <= 0:
        raise ValueError(f"{contesto}: quantità della porzione deve essere positiva e finita.")
    if len(unita) > 10:
        raise ValueError(f"{contesto}: unità della porzione supera i 10 caratteri.")
    return numero, unita


def estrai_corpi(limite=None):
    """Valida classi e porzioni dalla pipeline, senza accedere al database."""
    if limite is not None and limite <= 0:
        raise ValueError("--limite deve essere maggiore di zero.")
    alimenti, _ = leggi_anagrafica(limite=limite)
    risultati = []
    avvisi = []
    for alimento in alimenti:
        codice = alimento.codice_alimento
        composizione = estrazione_dati_alimento(codice)
        mancanti = COLONNE_OBBLIGATORIE - set(composizione.columns)
        if mancanti:
            raise ValueError(
                f"Alimento {codice}: colonne mancanti: {', '.join(sorted(mancanti))}."
            )
        if composizione.empty:
            raise ValueError(f"Alimento {codice}: composizione vuota.")
        tipi = set()
        porzioni = set()
        for numero_riga, riga in enumerate(composizione.to_dict(orient="records"), start=2):
            contesto = f"Alimento {codice}, riga composizione {numero_riga}"
            if _testo_o_none(riga["codice_alimento"]) != codice:
                raise ValueError(f"{contesto}: codice alimento discordante.")
            tipo = _testo_o_none(riga["tipo_nutriente"])
            if tipo not in CORPI_FACOLTATIVI and tipo != "corponutriente":
                raise ValueError(f"{contesto}: classe nutrizionale non supportata: {tipo!r}.")
            tipi.add(tipo)
            porzioni.add(_porzione(riga["porzione_quantita"], riga["porzione_unita"], contesto))
        if len(porzioni) != 1:
            raise ValueError(f"Alimento {codice}: porzioni discordanti nella composizione.")
        porzione = porzioni.pop()
        attesa = _porzione(
            alimento.quantita_porzione, alimento.unita_porzione, f"Anagrafica {codice}"
        )
        if porzione != attesa:
            raise ValueError(f"Alimento {codice}: porzione discordante con l'anagrafica.")
        if porzione == (None, None):
            avvisi.append({
                "codice_alimento": codice,
                "campo": "porzione",
                "valore_sorgente": None,
                "messaggio": "Porzione non dichiarata; quantità e unità conservate come NULL.",
            })
        risultati.append(CorpiAlimentoImport(
            codice_alimento=codice,
            tipi=tuple(tipo for tipo in CORPI_FACOLTATIVI if tipo in tipi),
            quantita_porzione=porzione[0],
            unita_porzione=porzione[1],
        ))
    return risultati, avvisi


def _metadati(dati):
    return dict(zip(CAMPI_CORPO, (
        100.0, "g", dati.quantita_porzione, dati.unita_porzione,
    )))


def importa_corpi(limite=None, dry_run=False):
    """Pianifica o importa i corpi in una sola transazione, senza duplicati."""
    tabelle = [modello.__tablename__ for modello in CORPI_FACOLTATIVI.values()]
    riepilogo = {
        "stato": "in_corso",
        "dry_run": dry_run,
        "limite_alimenti": limite,
        "alimenti_analizzati": 0,
        "alimenti_trovati": 0,
        "corponutriente_verificati": 0,
        **{chiave: dict.fromkeys(tabelle, 0) for chiave in (
            "corpi_previsti", "corpi_da_creare", "corpi_da_aggiornare",
            "corpi_invariati", "corpi_creati", "corpi_aggiornati",
        )},
        "commit_eseguito": False,
        "rollback_eseguito": False,
        "avvisi": [],
        "errori": [],
    }
    sessione = None
    try:
        dati_alimenti, riepilogo["avvisi"] = estrai_corpi(limite)
        codici = [dati.codice_alimento for dati in dati_alimenti]
        riepilogo["alimenti_analizzati"] = len(codici)
        sessione = SessionLocal()
        alimenti_presenti = set(sessione.scalars(select(
            Angrafica_alimenti.codice_alimento
        ).where(Angrafica_alimenti.codice_alimento.in_(codici))))
        riepilogo["alimenti_trovati"] = len(alimenti_presenti)
        mancanti = set(codici) - alimenti_presenti
        if mancanti:
            raise ValueError(f"Alimenti assenti nel database: {', '.join(sorted(mancanti))}.")
        nutrienti = {corpo.codice_alimento: corpo for corpo in sessione.scalars(
            select(Corponutriente).where(Corponutriente.codice_alimento.in_(codici))
        )}
        esistenti = {
            tipo: {corpo.codice_alimento: corpo for corpo in sessione.scalars(
                select(modello).where(modello.codice_alimento.in_(codici))
            )}
            for tipo, modello in CORPI_FACOLTATIVI.items()
        }
        operazioni = []
        for dati in dati_alimenti:
            codice = dati.codice_alimento
            metadati = _metadati(dati)
            nutriente = nutrienti.get(codice)
            if nutriente is None:
                raise ValueError(f"Alimento {codice}: Corponutriente assente; importare l'anagrafica.")
            if any(getattr(nutriente, campo) != valore for campo, valore in metadati.items()):
                raise ValueError(f"Alimento {codice}: metadati Corponutriente discordanti con la sorgente.")
            riepilogo["corponutriente_verificati"] += 1
            for tipo in dati.tipi:
                modello = CORPI_FACOLTATIVI[tipo]
                tabella = modello.__tablename__
                riepilogo["corpi_previsti"][tabella] += 1
                corpo = esistenti[tipo].get(codice)
                if corpo is None:
                    riepilogo["corpi_da_creare"][tabella] += 1
                elif any(getattr(corpo, campo) != valore for campo, valore in metadati.items()):
                    riepilogo["corpi_da_aggiornare"][tabella] += 1
                else:
                    riepilogo["corpi_invariati"][tabella] += 1
                    continue
                operazioni.append((modello, corpo, codice, metadati))
        if dry_run:
            sessione.rollback()
            riepilogo["rollback_eseguito"] = True
            riepilogo["stato"] = "validato"
        else:
            for modello, corpo, codice, metadati in operazioni:
                if corpo is None:
                    corpo = modello(codice_alimento=codice)
                    sessione.add(corpo)
                for campo, valore in metadati.items():
                    setattr(corpo, campo, valore)
            sessione.commit()
            riepilogo["commit_eseguito"] = True
            riepilogo["stato"] = "importato"
            riepilogo["corpi_creati"] = riepilogo["corpi_da_creare"].copy()
            riepilogo["corpi_aggiornati"] = riepilogo["corpi_da_aggiornare"].copy()
    except Exception as errore:
        if sessione is not None:
            sessione.rollback()
            riepilogo["rollback_eseguito"] = True
        riepilogo["stato"] = "errore"
        riepilogo["errori"].append({"tipo": type(errore).__name__, "messaggio": str(errore)})
        salva_json(riepilogo, REPORT_FILE)
        raise
    finally:
        if sessione is not None:
            sessione.close()
    salva_json(riepilogo, REPORT_FILE)
    return riepilogo


def main():
    parser = argparse.ArgumentParser(
        description="Importa i corpi nutrizionali facoltativi CREA nel database."
    )
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--limite", type=int)
    argomenti = parser.parse_args()
    if argomenti.limite is not None and argomenti.limite <= 0:
        parser.error("--limite deve essere maggiore di zero")
    riepilogo = importa_corpi(limite=argomenti.limite, dry_run=argomenti.dry_run)
    creazione = "corpi_da_creare" if argomenti.dry_run else "corpi_creati"
    aggiornamento = "corpi_da_aggiornare" if argomenti.dry_run else "corpi_aggiornati"
    etichetta_creazione = "da creare" if argomenti.dry_run else "creati"
    etichetta_aggiornamento = "da aggiornare" if argomenti.dry_run else "aggiornati"
    print(
        f"{riepilogo['stato']}: {riepilogo['alimenti_analizzati']} alimenti, "
        f"{sum(riepilogo[creazione].values())} corpi {etichetta_creazione}, "
        f"{sum(riepilogo[aggiornamento].values())} {etichetta_aggiornamento}, "
        f"{sum(riepilogo['corpi_invariati'].values())} invariati."
    )


if __name__ == "__main__":
    main()
