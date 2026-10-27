"""Importa le misurazioni CREA, conservando risultati numerici e qualitativi."""

import argparse
import math
import re
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation

import pandas as pd
from sqlalchemy import select

from app.core.database import SessionLocal
from app.models.alimenti import (
    Angrafica_alimenti, Corponutriente, Tecnica,
    Valore_altro, Valore_aminoacido, Valore_grasso, Valore_macronutriente,
    Valore_minerale, Valore_vitamina, Valore_zucchero,
)
from database.seeds.import_anagrafica_crea import leggi_anagrafica
from database.seeds.import_cataloghi_crea import (
    CATALOGHI, TECNICA_NON_SPECIFICATA, UNITA_NON_SPECIFICATA,
)
from database.seeds.import_corpi_crea import CORPI_FACOLTATIVI, _porzione
from database.seeds.report_importazione import (
    metadati_report, salva_report, verifica_ripartizione,
)
from data_extraction.Crea_data.extraction_phases.import_composizione_alimenti import (
    estrazione_dati_alimento,
)
from data_extraction.Crea_data.utils.utils import normalizza_spazi
from data_extraction.project_path import COMPOSITION_DATA_DIR, HTML_FOODS_DIR, RAW_DATA_DIR


REPORT_FILE = RAW_DATA_DIR / "summary" / "database_valori_import.json"
MODELLI_VALORI = {
    "corponutriente": Valore_macronutriente,
    "corpominerali": Valore_minerale,
    "corpovitamine": Valore_vitamina,
    "corpoaminoacidi": Valore_aminoacido,
    "corpograssi": Valore_grasso,
    "corpozuccheri": Valore_zucchero,
    "corpoaltri": Valore_altro,
}
MODELLI_CORPI = {"corponutriente": Corponutriente, **CORPI_FACOLTATIVI}
CAMPI_VALORE = (
    "valore", "valore_testuale", "min", "max", "valore_porzione",
    "valore_porzione_testuale", "origine_dato", "referenze",
)
COLONNE_OBBLIGATORIE = {
    "codice_alimento", "tipo_nutriente", "descrizione", "unita_misura",
    "valore_100g", "min", "max", "valore_porzione", "porzione_quantita",
    "porzione_unita", "origine_dato", "metodiche", "referenze",
}
PATTERN_NUMERO = re.compile(r"^[+-]?(?:\d+(?:[.,]\d*)?|[.,]\d+)(?:[eE][+-]?\d+)?$")
NON_FINITI = {"nan", "+nan", "-nan", "inf", "+inf", "-inf",
              "infinity", "+infinity", "-infinity"}


@dataclass(frozen=True)
class MisurazioneImport:
    codice_alimento: str
    tipo_nutriente: str
    descrizione: str
    unita_misura: str
    tecnica: str
    porzione: tuple[float | None, str | None]
    contenuto: dict
    posizione: dict

    @property
    def chiave(self):
        return self.codice_alimento, self.tipo_nutriente, self.descrizione, self.tecnica


def _testo_o_none(valore):
    # I risultati numerici non finiti devono essere rifiutati, anche se pandas
    # considera float('nan') un valore mancante. Il parser usa stringhe/NA.
    if valore is None or valore is pd.NA:
        return None
    return normalizza_spazi(valore) or None


def _risultato(valore, campo, qualitativo=False, solo_numero=False):
    testo = _testo_o_none(valore)
    if testo is None:
        return None, None, "vuoti"
    if PATTERN_NUMERO.fullmatch(testo):
        numero = float(testo.replace(",", "."))
        if math.isfinite(numero):
            if numero == 0:
                try:
                    if Decimal(testo.replace(",", ".")) != 0:
                        raise ValueError(f"{campo}: numero troppo piccolo per il campo Float: {testo!r}.")
                except InvalidOperation as errore:
                    raise ValueError(f"{campo}: numero non rappresentabile: {testo!r}.") from errore
            return numero, None, "numerici"
    elif testo.lower() not in NON_FINITI and not solo_numero:
        if testo == "tr":
            return None, testo, "tracce"
        if qualitativo:
            return None, testo, "qualitativi"
    raise ValueError(f"{campo}: risultato non ammesso o non finito: {testo!r}.")


def _posizione(codice, numero_riga=None, riga=None):
    posizione = {
        "codice_alimento": codice,
        "file_sorgente": str(HTML_FOODS_DIR / f"{codice}.html"),
        "file_csv": str(COMPOSITION_DATA_DIR / f"alimento_{codice}.csv"),
        "numero_riga_csv": numero_riga,
    }
    if riga is not None:
        posizione.update({
            "tipo_nutriente": _testo_o_none(riga.get("tipo_nutriente")),
            "descrizione": _testo_o_none(riga.get("descrizione")),
            "tecnica": _testo_o_none(riga.get("metodiche")) or TECNICA_NON_SPECIFICATA,
            "valori_sorgente": {
                campo: None if valore is None or valore is pd.NA else str(valore)
                for campo, valore in riga.items()
            },
        })
    return posizione


def _contatori_sorgente():
    return {campo: dict.fromkeys(("numerici", "tracce", "qualitativi", "vuoti"), 0)
            for campo in ("valore_100g", "valore_porzione", "min", "max")}


def estrai_valori(limite=None):
    """Converte e deduplica le composizioni senza accedere al database."""
    if limite is not None and limite <= 0:
        raise ValueError("--limite deve essere maggiore di zero.")
    alimenti, _ = leggi_anagrafica(limite=limite)
    estrazione = {
        "codici": [alimento.codice_alimento for alimento in alimenti],
        "misurazioni": [], "righe_sorgente": 0, "righe_senza_risultati": 0,
        "risultati_sorgente": _contatori_sorgente(),
        "duplicati_identici": [], "conflitti": [], "avvisi": [], "errori": [],
    }
    uniche = {}
    for alimento in alimenti:
        codice = alimento.codice_alimento
        try:
            attesa = _porzione(alimento.quantita_porzione, alimento.unita_porzione,
                              f"Anagrafica {codice}")
            composizione = estrazione_dati_alimento(codice)
            mancanti = COLONNE_OBBLIGATORIE - set(composizione.columns)
            if mancanti:
                raise ValueError(f"Colonne mancanti: {', '.join(sorted(mancanti))}.")
            if composizione.empty:
                raise ValueError("Composizione vuota.")
        except Exception as errore:
            estrazione["errori"].append({**_posizione(codice), "messaggio": str(errore)})
            continue
        if attesa == (None, None):
            estrazione["avvisi"].append({
                **_posizione(codice), "tipo": "porzione_assente",
                "messaggio": "Porzione non dichiarata; quantità e unità restano NULL.",
            })
        for indice, riga in enumerate(composizione.to_dict(orient="records"), start=2):
            estrazione["righe_sorgente"] += 1
            posizione = _posizione(codice, indice, riga)
            try:
                misurazione, categorie = _converti_riga(riga, codice, attesa, posizione)
                for campo, categoria in categorie.items():
                    estrazione["risultati_sorgente"][campo][categoria] += 1
                contenuto = misurazione.contenuto
                if all(contenuto[campo] is None for campo in (
                    "valore", "valore_testuale", "valore_porzione", "valore_porzione_testuale",
                )):
                    estrazione["righe_senza_risultati"] += 1
                precedente = uniche.get(misurazione.chiave)
                if precedente is not None:
                    dettaglio = {
                        **posizione, "prima_riga_csv": precedente.posizione["numero_riga_csv"],
                    }
                    if (misurazione.contenuto == precedente.contenuto
                            and misurazione.porzione == precedente.porzione
                            and misurazione.unita_misura == precedente.unita_misura):
                        estrazione["duplicati_identici"].append(dettaglio)
                    else:
                        dettaglio.update({
                            "messaggio": "Misurazioni discordanti con la stessa chiave nel batch.",
                            "prima_occorrenza": precedente.posizione,
                            "contenuto_precedente": precedente.contenuto,
                            "contenuto_corrente": misurazione.contenuto,
                        })
                        estrazione["conflitti"].append(dettaglio)
                        estrazione["errori"].append(dettaglio)
                    continue
                uniche[misurazione.chiave] = misurazione
                numero = contenuto["valore"]
                minimo, massimo = contenuto["min"], contenuto["max"]
                if numero is not None and (
                    (minimo is not None and numero < minimo)
                    or (massimo is not None and numero > massimo)
                ):
                    estrazione["avvisi"].append({
                        **posizione, "tipo": "valore_fuori_limiti",
                        "messaggio": "Risultato fuori dai limiti disponibili; dati conservati.",
                    })
                if attesa == (None, None) and (
                    contenuto["valore_porzione"] is not None
                    or contenuto["valore_porzione_testuale"] is not None
                ):
                    estrazione["avvisi"].append({
                        **posizione, "tipo": "risultato_porzione_senza_metadati",
                        "messaggio": "Risultato per porzione conservato senza dedurre quantità o unità.",
                    })
            except ValueError as errore:
                estrazione["errori"].append({**posizione, "messaggio": str(errore)})
    estrazione["misurazioni"] = list(uniche.values())
    return estrazione


def _converti_riga(riga, codice, porzione_attesa, posizione):
    if _testo_o_none(riga["codice_alimento"]) != codice:
        raise ValueError("Codice alimento discordante.")
    tipo = _testo_o_none(riga["tipo_nutriente"])
    if tipo not in MODELLI_VALORI:
        raise ValueError(f"Classe nutrizionale non supportata: {tipo!r}.")
    descrizione = _testo_o_none(riga["descrizione"])
    if descrizione is None:
        raise ValueError("Descrizione dell'elemento assente.")
    porzione = _porzione(riga["porzione_quantita"], riga["porzione_unita"], f"Alimento {codice}")
    if porzione != porzione_attesa:
        raise ValueError("Porzione discordante tra composizione e anagrafica.")
    qualitativo = tipo == "corpoaminoacidi" and descrizione == "Aminoacido limitante"
    valore, testo, categoria = _risultato(riga["valore_100g"], "valore_100g", qualitativo)
    porzione_valore, porzione_testo, categoria_porzione = _risultato(
        riga["valore_porzione"], "valore_porzione", qualitativo,
    )
    minimo, _, categoria_min = _risultato(riga["min"], "min", solo_numero=True)
    massimo, _, categoria_max = _risultato(riga["max"], "max", solo_numero=True)
    if minimo is not None and massimo is not None and minimo > massimo:
        raise ValueError("Limiti discordanti: min maggiore di max.")
    return MisurazioneImport(
        codice_alimento=codice, tipo_nutriente=tipo, descrizione=descrizione,
        unita_misura=_testo_o_none(riga["unita_misura"]) or UNITA_NON_SPECIFICATA,
        tecnica=_testo_o_none(riga["metodiche"]) or TECNICA_NON_SPECIFICATA,
        porzione=porzione, posizione=posizione,
        contenuto=dict(zip(CAMPI_VALORE, (
            valore, testo, minimo, massimo, porzione_valore, porzione_testo,
            _testo_o_none(riga["origine_dato"]), _testo_o_none(riga["referenze"]),
        ))),
    ), {"valore_100g": categoria, "valore_porzione": categoria_porzione,
        "min": categoria_min, "max": categoria_max}


def _pianifica(sessione, estrazione, riepilogo):
    codici = estrazione["codici"]
    presenti = set(sessione.scalars(select(Angrafica_alimenti.codice_alimento).where(
        Angrafica_alimenti.codice_alimento.in_(codici),
    )))
    riepilogo["alimenti_trovati"] = len(presenti)
    for codice in sorted(set(codici) - presenti):
        riepilogo["errori"].append({**_posizione(codice), "messaggio": "Alimento assente nel database."})
    tecniche = {tecnica.tipo_tecnica: tecnica for tecnica in sessione.scalars(select(Tecnica))}
    corpi = {}
    cataloghi = {}
    esistenti = {}
    for tipo, modello in MODELLI_VALORI.items():
        corpo = MODELLI_CORPI[tipo]
        catalogo = CATALOGHI[tipo]
        corpi[tipo] = {record.codice_alimento: record for record in sessione.scalars(
            select(corpo).where(corpo.codice_alimento.in_(codici)),
        )}
        cataloghi[tipo] = {getattr(record, catalogo.attributo_nome): record
                          for record in sessione.scalars(select(catalogo.modello))}
        campo_corpo = getattr(modello, f"id_{corpo.__tablename__}")
        esistenti[tipo] = {
            (getattr(record, campo_corpo.key),
             getattr(record, f"id_{catalogo.modello.__tablename__}"), record.id_tecnica): record
            for record in sessione.scalars(select(modello).join(
                corpo, campo_corpo == corpo.id,
            ).where(corpo.codice_alimento.in_(codici)))
        }
    corpi_controllati = {}
    porzioni = {dati.codice_alimento: dati.porzione for dati in estrazione["misurazioni"]}
    # Il corpo obbligatorio va verificato anche se la sorgente selezionata
    # contiene soltanto righe di classi facoltative.
    for codice in codici:
        nutriente = corpi["corponutriente"].get(codice)
        errore = None
        if nutriente is None:
            errore = "Corponutriente assente; eseguire prima l'importazione dell'anagrafica."
        elif (nutriente.quantita_riferimento, nutriente.unita_riferimento,
              nutriente.quantita_porzione_standard, nutriente.unita_porzione_standard) != (100.0, "g", *porzioni[codice]):
            errore = "Metadati Corponutriente discordanti con la sorgente."
        corpi_controllati[codice, "corponutriente"] = errore is None
        if errore:
            riepilogo["errori"].append({**_posizione(codice), "messaggio": errore})
        else:
            riepilogo["corpi_verificati"]["corponutriente"] += 1
    elementi_risolti = {tipo: set() for tipo in MODELLI_VALORI}
    tecniche_risolte = set()
    operazioni = []
    attesi = {modello.__tablename__: {} for modello in MODELLI_VALORI.values()}
    for dati in estrazione["misurazioni"]:
        tipo = dati.tipo_nutriente
        modello = MODELLI_VALORI[tipo]
        tabella = modello.__tablename__
        corpo = corpi[tipo].get(dati.codice_alimento)
        chiave_corpo = dati.codice_alimento, tipo
        if chiave_corpo not in corpi_controllati:
            errore_corpo = None
            if corpo is None:
                errore_corpo = (
                    "Corponutriente assente; eseguire prima l'importazione dell'anagrafica."
                    if tipo == "corponutriente" else
                    "Corpo assente nel database; eseguire prima l'importazione dei corpi."
                )
            elif (corpo.quantita_riferimento, corpo.unita_riferimento,
                  corpo.quantita_porzione_standard, corpo.unita_porzione_standard) != (100.0, "g", *dati.porzione):
                errore_corpo = "Metadati del corpo discordanti con la sorgente."
            corpi_controllati[chiave_corpo] = errore_corpo is None
            if errore_corpo:
                riepilogo["errori"].append({**dati.posizione, "messaggio": errore_corpo})
            else:
                riepilogo["corpi_verificati"][MODELLI_CORPI[tipo].__tablename__] += 1
        if not corpi_controllati[chiave_corpo]:
            continue
        elemento = cataloghi[tipo].get(dati.descrizione)
        tecnica = tecniche.get(dati.tecnica)
        errore = None
        if elemento is None:
            errore = "Elemento assente nel catalogo."
        elif elemento.unita_di_misura != dati.unita_misura:
            errore = "Unità discordante con il catalogo."
        elif tecnica is None:
            errore = "Tecnica assente nel catalogo."
        if errore:
            riepilogo["errori"].append({**dati.posizione, "messaggio": errore})
            continue
        elementi_risolti[tipo].add(elemento.id)
        tecniche_risolte.add(tecnica.id)
        chiave = corpo.id, elemento.id, tecnica.id
        attesi[tabella][chiave] = dati.contenuto
        record = esistenti[tipo].get(chiave)
        if record is None:
            riepilogo["valori_da_creare"][tabella] += 1
        elif any(getattr(record, campo) != valore for campo, valore in dati.contenuto.items()):
            riepilogo["valori_da_aggiornare"][tabella] += 1
        else:
            riepilogo["valori_invariati"][tabella] += 1
            continue
        operazioni.append((modello, record, {
            f"id_{MODELLI_CORPI[tipo].__tablename__}": corpo.id,
            f"id_{CATALOGHI[tipo].modello.__tablename__}": elemento.id,
            "id_tecnica": tecnica.id, **dati.contenuto,
        }))
    riepilogo["elementi_risolti"] = {
        CATALOGHI[tipo].modello.__tablename__: len(ids) for tipo, ids in elementi_risolti.items()
    }
    riepilogo["tecniche_risolte"] = len(tecniche_risolte)
    return operazioni, attesi


def _verifica_conteggi_sorgente(riepilogo):
    righe = riepilogo["righe_sorgente"]
    differenze = {}
    riconciliate = riepilogo["misurazioni_uniche"] + len(riepilogo["duplicati_identici"])
    if righe != riconciliate:
        differenze["righe"] = {"sorgente": righe, "riconciliate": riconciliate}
    for campo, categorie in riepilogo["risultati_sorgente"].items():
        if sum(categorie.values()) != righe:
            differenze[campo] = {"sorgente": righe, "classificate": sum(categorie.values())}
    riepilogo["controlli"]["conteggi_sorgente"] = {
        "esito": "fallito" if differenze else "superato", "differenze": differenze,
    }
    if differenze:
        raise ValueError("Conteggi delle righe sorgente non riconciliati.")


def _verifica_persistenza(sessione, codici, attesi, riepilogo):
    controllo = {"esito": "superato", "tabelle": {}, "differenze": []}
    riepilogo["controlli"]["persistenza"] = controllo
    for tipo, modello in MODELLI_VALORI.items():
        corpo = MODELLI_CORPI[tipo]
        tabella = modello.__tablename__
        campi_chiave = (
            f"id_{corpo.__tablename__}",
            f"id_{CATALOGHI[tipo].modello.__tablename__}", "id_tecnica",
        )
        righe = sessione.execute(select(
            *(getattr(modello, campo) for campo in (*campi_chiave, *CAMPI_VALORE)),
        ).join(corpo, getattr(modello, campi_chiave[0]) == corpo.id).where(
            corpo.codice_alimento.in_(codici),
        )).mappings()
        presenti = {tuple(riga[campo] for campo in campi_chiave):
                    {campo: riga[campo] for campo in CAMPI_VALORE} for riga in righe}
        for chiave, contenuto in attesi[tabella].items():
            if presenti.get(chiave) != contenuto:
                controllo["differenze"].append({
                    "tabella": tabella, "chiave": dict(zip(campi_chiave, chiave)),
                    "atteso": contenuto, "trovato": presenti.get(chiave),
                })
        controllo["tabelle"][tabella] = {
            "attesi": len(attesi[tabella]),
            "fuori_sorgente": len(set(presenti) - set(attesi[tabella])),
        }
    if controllo["differenze"]:
        controllo["esito"] = "fallito"
        raise ValueError("Valori persistiti diversi dal piano; importazione annullata.")


def importa_valori(limite=None, dry_run=False):
    """Valida e importa le sette classi di valori in una sola transazione."""
    tabelle = [modello.__tablename__ for modello in MODELLI_VALORI.values()]
    riepilogo = {
        **metadati_report("valori_crea", limite, dry_run),
        "stato": "in_corso", "dry_run": dry_run, "limite_alimenti": limite,
        "alimenti_analizzati": 0, "alimenti_trovati": 0,
        "righe_sorgente": 0, "misurazioni_uniche": 0, "righe_senza_risultati": 0,
        "risultati_sorgente": _contatori_sorgente(),
        "duplicati_identici": [], "conflitti": [],
        "elementi_risolti": {catalogo.modello.__tablename__: 0 for catalogo in CATALOGHI.values()},
        "tecniche_risolte": 0,
        "corpi_verificati": {modello.__tablename__: 0 for modello in MODELLI_CORPI.values()},
        **{chiave: dict.fromkeys(tabelle, 0) for chiave in (
            "valori_previsti", "valori_da_creare", "valori_da_aggiornare",
            "valori_invariati", "valori_creati", "valori_aggiornati",
        )},
        "commit_eseguito": False, "rollback_eseguito": False,
        "avvisi": [], "errori": [],
    }
    sessione = None
    try:
        estrazione = estrai_valori(limite)
        riepilogo.update({chiave: valore for chiave, valore in estrazione.items()
                          if chiave not in ("codici", "misurazioni")})
        riepilogo["alimenti_analizzati"] = len(estrazione["codici"])
        riepilogo["misurazioni_uniche"] = len(estrazione["misurazioni"])
        for dati in estrazione["misurazioni"]:
            riepilogo["valori_previsti"][MODELLI_VALORI[dati.tipo_nutriente].__tablename__] += 1
        if riepilogo["errori"]:
            raise ValueError("Validazione sorgente fallita; consultare il report.")
        _verifica_conteggi_sorgente(riepilogo)
        riepilogo["fase"] = "verifica_database"
        sessione = SessionLocal()
        operazioni, attesi = _pianifica(sessione, estrazione, riepilogo)
        if riepilogo["errori"]:
            raise ValueError("Riferimenti nel database non validi; consultare il report.")
        riepilogo["controlli"]["riferimenti_database"] = {"esito": "superato"}
        riepilogo["fase"] = "verifica_piano"
        verifica_ripartizione(riepilogo, "valori")
        if dry_run:
            riepilogo["controlli"]["persistenza"] = {"esito": "non_eseguito", "motivo": "simulazione"}
            sessione.rollback()
            riepilogo["rollback_eseguito"] = True
            riepilogo["stato"] = "validato"
        else:
            riepilogo["fase"] = "scrittura"
            for modello, record, contenuto in operazioni:
                if record is None:
                    sessione.add(modello(**contenuto))
                else:
                    for campo, valore in contenuto.items():
                        setattr(record, campo, valore)
            sessione.flush()
            riepilogo["fase"] = "verifica_persistenza"
            _verifica_persistenza(sessione, estrazione["codici"], attesi, riepilogo)
            riepilogo["fase"] = "commit"
            sessione.commit()
            riepilogo["stato"] = "importato"
            riepilogo["commit_eseguito"] = True
            riepilogo["valori_creati"] = riepilogo["valori_da_creare"].copy()
            riepilogo["valori_aggiornati"] = riepilogo["valori_da_aggiornare"].copy()
        riepilogo["fase"] = "completato"
    except Exception as errore:
        if sessione is not None:
            sessione.rollback()
            riepilogo["rollback_eseguito"] = True
        riepilogo["stato"] = "errore"
        if not riepilogo["errori"]:
            riepilogo["errori"].append({"tipo": type(errore).__name__, "messaggio": str(errore)})
        salva_report(riepilogo, REPORT_FILE, errore_originale=errore)
        raise
    finally:
        if sessione is not None:
            sessione.close()
    salva_report(riepilogo, REPORT_FILE)
    return riepilogo


def main():
    parser = argparse.ArgumentParser(description="Importa i valori nutrizionali CREA nel database.")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--limite", type=int)
    argomenti = parser.parse_args()
    if argomenti.limite is not None and argomenti.limite <= 0:
        parser.error("--limite deve essere maggiore di zero")
    riepilogo = importa_valori(limite=argomenti.limite, dry_run=argomenti.dry_run)
    creazione = "valori_da_creare" if argomenti.dry_run else "valori_creati"
    aggiornamento = "valori_da_aggiornare" if argomenti.dry_run else "valori_aggiornati"
    print(
        f"{riepilogo['stato']}: {riepilogo['alimenti_analizzati']} alimenti, "
        f"{sum(riepilogo[creazione].values())} valori {'da creare' if argomenti.dry_run else 'creati'}, "
        f"{sum(riepilogo[aggiornamento].values())} {'da aggiornare' if argomenti.dry_run else 'aggiornati'}, "
        f"{sum(riepilogo['valori_invariati'].values())} invariati, "
        f"{len(riepilogo['duplicati_identici'])} duplicati accorpati."
    )


if __name__ == "__main__":
    main()
