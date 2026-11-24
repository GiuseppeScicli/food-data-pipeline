"""Importa chiavi e descrizioni da ``data/chiavi/chiavi_alimenti_descrizioni.xlsx``.

Popola ``chiave`` (catalogo: id interno, nome unico, descrizione facoltativa) e
``chiave_alimento`` (una chiave per alimento, letta dalla colonna
``chiave_proposta`` del foglio ``complessivo``). Le descrizioni vengono dal
foglio ``descrizioni``; una chiave senza descrizione riceve ``NULL``. Le chiavi
sono abbinate per nome: un nome nuovo crea una chiave, una chiave non più usata
viene eliminata, una descrizione cambiata aggiorna la chiave.

Regole bloccanti (nessuna scrittura se una è violata), condivise con
``chiavi.conteggio_chiavi``:
- l'Excel contiene esattamente gli alimenti di ``anagrafica_alimenti``, una
  volta ciascuno, con codice e nome identici al database;
- ogni alimento ha una chiave non vuota e senza spazi ai bordi;
- non esistono chiavi che differiscono solo per maiuscole o spazi;
- nel foglio ``descrizioni`` ogni chiave compare una sola volta ed è usata da
  almeno un alimento.

Tutto avviene in una sola transazione; prima del commit il contenuto delle
tabelle viene riletto e confrontato con il piano.
"""

import argparse
from pathlib import Path

from sqlalchemy import select

from app.core.database import SessionLocal
from app.models.alimenti import Angrafica_alimenti, Chiave, ChiaveAlimento
from chiavi.conteggio_chiavi import (
    CHIAVI_DIR,
    EXCEL_CHIAVI,
    DiscrepanzaChiaviError,
    descrizioni_per_chiave,
    leggi_descrizioni,
    leggi_excel,
    verifica,
    verifica_descrizioni,
)
from database.seeds.report_importazione import (
    metadati_report, salva_report, verifica_ripartizione,
)


REPORT_FILE = CHIAVI_DIR / "report" / "chiavi_alimenti_import.json"
TABELLA_CHIAVE = Chiave.__tablename__
TABELLA_ASSOCIAZIONE = ChiaveAlimento.__tablename__
MAX_PROBLEMI_REPORT = 10


def _leggi_assegnazioni(sessione):
    """``{codice_alimento: nome chiave}`` come risulta dal database."""
    righe = sessione.execute(
        select(ChiaveAlimento.codice_alimento, Chiave.nome)
        .join(Chiave, Chiave.id == ChiaveAlimento.id_chiave)
    ).all()
    return dict(righe)


def _verifica_persistenza(sessione, attese, testi, riepilogo):
    presenti = _leggi_assegnazioni(sessione)
    catalogo = dict(sessione.execute(select(Chiave.nome, Chiave.descrizione)).all())
    differenze = sorted(
        codice for codice in attese.keys() | presenti.keys()
        if attese.get(codice) != presenti.get(codice)
    )
    chiavi_diverse = sorted(
        nome for nome in catalogo.keys() | testi.keys()
        if nome not in catalogo or nome not in testi or catalogo[nome] != testi[nome]
    )
    esito = "fallito" if differenze or chiavi_diverse else "superato"
    riepilogo["controlli"]["persistenza"] = {
        "esito": esito,
        "differenze": differenze[:MAX_PROBLEMI_REPORT],
        "numero_differenze": len(differenze),
        "chiavi_diverse": chiavi_diverse[:MAX_PROBLEMI_REPORT],
        "numero_chiavi_diverse": len(chiavi_diverse),
    }
    if esito == "fallito":
        raise ValueError("Righe persistite diverse dal piano; importazione annullata.")


def _riepilogo_iniziale(percorso, dry_run):
    contatori = (
        "righe_previsti", "righe_da_creare", "righe_da_aggiornare",
        "righe_invariati", "righe_creati", "righe_aggiornati",
    )
    return {
        **metadati_report("chiavi_alimenti", None, dry_run),
        "stato": "in_corso",
        "dry_run": dry_run,
        "file": Path(percorso).name,
        "alimenti_nel_file": 0,
        "chiavi_nel_file": 0,
        "alimenti_in_anagrafica": 0,
        **{voce: {TABELLA_CHIAVE: 0, TABELLA_ASSOCIAZIONE: 0} for voce in contatori},
        "chiavi_senza_descrizione": [],
        "chiavi_da_eliminare": [],
        "chiavi_eliminate": [],
        "commit_eseguito": False,
        "rollback_eseguito": False,
        "avvisi": [],
        "errori": [],
    }


def importa_chiavi(percorso=EXCEL_CHIAVI, dry_run=False):
    """Pianifica o importa le chiavi degli alimenti in una sola transazione."""
    riepilogo = _riepilogo_iniziale(percorso, dry_run)
    sessione = None
    try:
        righe = leggi_excel(percorso)
        descrizioni = leggi_descrizioni(percorso)
        if not righe:
            raise DiscrepanzaChiaviError(["nessun alimento nell'Excel"])
        attese = {riga["codice_alimento"]: riga["chiave"] for riga in righe}
        riepilogo["alimenti_nel_file"] = len(righe)

        riepilogo["fase"] = "verifica_database"
        sessione = SessionLocal()
        anagrafica = dict(sessione.execute(
            select(Angrafica_alimenti.codice_alimento, Angrafica_alimenti.nome_alimento)
        ).all())
        riepilogo["alimenti_in_anagrafica"] = len(anagrafica)
        errori = verifica(righe, anagrafica) + verifica_descrizioni(righe, descrizioni)
        if errori:
            raise DiscrepanzaChiaviError(errori)
        riepilogo["controlli"]["corrispondenza_anagrafica"] = {"esito": "superato"}

        riepilogo["fase"] = "piano"
        testi = descrizioni_per_chiave(righe, descrizioni)
        nomi_attesi = set(testi)
        riepilogo["chiavi_nel_file"] = len(nomi_attesi)
        riepilogo["chiavi_senza_descrizione"] = sorted(n for n, t in testi.items() if t is None)
        catalogo = {chiave.nome: chiave for chiave in sessione.scalars(select(Chiave))}
        nomi_da_creare = sorted(nomi_attesi - catalogo.keys())
        nomi_da_aggiornare = sorted(
            nome for nome in nomi_attesi & catalogo.keys()
            if catalogo[nome].descrizione != testi[nome]
        )
        nomi_da_eliminare = sorted(catalogo.keys() - nomi_attesi)
        riepilogo["righe_previsti"][TABELLA_CHIAVE] = len(nomi_attesi)
        riepilogo["righe_da_creare"][TABELLA_CHIAVE] = len(nomi_da_creare)
        riepilogo["righe_da_aggiornare"][TABELLA_CHIAVE] = len(nomi_da_aggiornare)
        riepilogo["righe_invariati"][TABELLA_CHIAVE] = (
            len(nomi_attesi) - len(nomi_da_creare) - len(nomi_da_aggiornare)
        )
        riepilogo["chiavi_da_eliminare"] = nomi_da_eliminare

        assegnate = _leggi_assegnazioni(sessione)
        operazioni = []
        riepilogo["righe_previsti"][TABELLA_ASSOCIAZIONE] = len(attese)
        for codice, nome in attese.items():
            if codice not in assegnate:
                riepilogo["righe_da_creare"][TABELLA_ASSOCIAZIONE] += 1
            elif assegnate[codice] != nome:
                riepilogo["righe_da_aggiornare"][TABELLA_ASSOCIAZIONE] += 1
            else:
                riepilogo["righe_invariati"][TABELLA_ASSOCIAZIONE] += 1
                continue
            operazioni.append((codice, nome))

        riepilogo["fase"] = "verifica_piano"
        verifica_ripartizione(riepilogo, "righe")
        if dry_run:
            riepilogo["controlli"]["persistenza"] = {"esito": "non_eseguito", "motivo": "simulazione"}
            sessione.rollback()
            riepilogo["rollback_eseguito"] = True
            riepilogo["stato"] = "validato"
        else:
            riepilogo["fase"] = "scrittura"
            for nome in nomi_da_creare:
                catalogo[nome] = Chiave(nome=nome, descrizione=testi[nome])
                sessione.add(catalogo[nome])
            for nome in nomi_da_aggiornare:
                catalogo[nome].descrizione = testi[nome]
            sessione.flush()
            for codice, nome in operazioni:
                associazione = sessione.get(ChiaveAlimento, codice)
                if associazione is None:
                    associazione = ChiaveAlimento(codice_alimento=codice)
                    sessione.add(associazione)
                associazione.id_chiave = catalogo[nome].id
            sessione.flush()
            for nome in nomi_da_eliminare:
                sessione.delete(catalogo[nome])
            sessione.flush()
            sessione.expire_all()

            riepilogo["fase"] = "verifica_persistenza"
            _verifica_persistenza(sessione, attese, testi, riepilogo)
            riepilogo["fase"] = "commit"
            sessione.commit()
            riepilogo["commit_eseguito"] = True
            riepilogo["stato"] = "importato"
            riepilogo["righe_creati"] = {k: v for k, v in riepilogo["righe_da_creare"].items()}
            riepilogo["righe_aggiornati"] = {k: v for k, v in riepilogo["righe_da_aggiornare"].items()}
            riepilogo["chiavi_eliminate"] = nomi_da_eliminare
        riepilogo["fase"] = "completato"
    except Exception as errore:
        if sessione is not None:
            sessione.rollback()
            riepilogo["rollback_eseguito"] = True
        riepilogo["stato"] = "errore"
        dettaglio = {"tipo": type(errore).__name__, "messaggio": str(errore)}
        if isinstance(errore, DiscrepanzaChiaviError):
            dettaglio["problemi"] = errore.errori
        riepilogo["errori"].append(dettaglio)
        salva_report(riepilogo, REPORT_FILE, errore_originale=errore)
        raise
    finally:
        if sessione is not None:
            sessione.close()
    salva_report(riepilogo, REPORT_FILE)
    return riepilogo


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Importa le chiavi degli alimenti nel database."
    )
    parser.add_argument("--dry-run", action="store_true", help="valida senza scrivere")
    parser.add_argument("--file", type=Path, default=EXCEL_CHIAVI)
    argomenti = parser.parse_args(argv)
    riepilogo = importa_chiavi(argomenti.file, dry_run=argomenti.dry_run)
    if argomenti.dry_run:
        creati, aggiornati = riepilogo["righe_da_creare"], riepilogo["righe_da_aggiornare"]
        eliminate, etichette = riepilogo["chiavi_da_eliminare"], ("da creare", "da aggiornare", "da eliminare")
    else:
        creati, aggiornati = riepilogo["righe_creati"], riepilogo["righe_aggiornati"]
        eliminate, etichette = riepilogo["chiavi_eliminate"], ("create", "aggiornate", "eliminate")
    invariati = riepilogo["righe_invariati"]
    print(
        f"{riepilogo['stato']}: {riepilogo['alimenti_nel_file']} alimenti, "
        f"{riepilogo['chiavi_nel_file']} chiavi."
    )
    print(
        f"  chiave: {creati[TABELLA_CHIAVE]} {etichette[0]}, "
        f"{aggiornati[TABELLA_CHIAVE]} {etichette[1]} (descrizione), "
        f"{len(eliminate)} {etichette[2]}, {invariati[TABELLA_CHIAVE]} invariate; "
        f"{len(riepilogo['chiavi_senza_descrizione'])} senza descrizione"
    )
    print(
        f"  chiave_alimento: {creati[TABELLA_ASSOCIAZIONE]} {etichette[0]}, "
        f"{aggiornati[TABELLA_ASSOCIAZIONE]} {etichette[1]}, "
        f"{invariati[TABELLA_ASSOCIAZIONE]} invariate"
    )
    print(f"Report: {REPORT_FILE}")


if __name__ == "__main__":
    main()
