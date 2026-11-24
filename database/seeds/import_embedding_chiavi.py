"""Importa gli embedding delle chiavi da ``data/analysis/semantica/embedding_chiavi.parquet``.

Popola ``embedding_chiave`` (una riga per chiave e modello) con i vettori
prodotti da ``analisi.semantica.embedding.embedding``. Dopo l'importazione la
fonte principale è il database; il parquet resta l'output della generazione.

Regole bloccanti (nessuna scrittura se una è violata):
- i metadati indicano modello, digest e dimensione;
- ogni ``id_chiave`` del parquet compare una sola volta ed esiste nel database
  con lo stesso nome e una descrizione;
- il testo ricostruito da nome e descrizione **attuali** del database coincide
  con ``testo_embedding``, e l'impronta ricalcolata con ``impronta``: se una
  descrizione è cambiata dopo la generazione, l'embedding va rigenerato;
- ogni vettore ha la dimensione dei metadati, valori finiti e norma 1.

Le chiavi con descrizione assenti dal parquet sono riportate come avviso.
Le righe dello stesso modello per chiavi non più nel parquet vengono
eliminate; quelle di altri modelli non vengono toccate.

Tutto avviene in una sola transazione; prima del commit il contenuto della
tabella viene riletto e confrontato con il parquet.

Uso: ``python -m database.seeds.import_embedding_chiavi [--dry-run]``
"""

import argparse
import json
import math
from datetime import datetime
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq
from sqlalchemy import select

from analisi.semantica.embedding.calcolo import TEMPLATE_TESTO, costruisci_testo, impronta
from analisi.semantica.embedding.embedding import CARTELLA_OUTPUT_PREDEFINITA, percorsi_output
from app.core.database import SessionLocal
from app.models.alimenti import Chiave, EmbeddingChiave
from database.seeds.report_importazione import (
    metadati_report, salva_report, verifica_ripartizione,
)


PERCORSI = percorsi_output(CARTELLA_OUTPUT_PREDEFINITA)
PARQUET = PERCORSI["parquet"]
METADATI = PERCORSI["json_metadata"]
REPORT_FILE = CARTELLA_OUTPUT_PREDEFINITA / "report" / "embedding_chiavi_import.json"
TABELLA = EmbeddingChiave.__tablename__
TOLLERANZA_NORMA = 1e-4
MAX_PROBLEMI_REPORT = 20
COLONNE_RICHIESTE = {"id_chiave", "nome", "testo_embedding", "impronta", "embedding"}


class DiscrepanzaEmbeddingError(ValueError):
    """Parquet non coerente con il database o con i propri metadati."""

    def __init__(self, errori):
        super().__init__(
            f"{len(errori)} problemi negli embedding da importare: "
            + "; ".join(errori[:5]) + (" ..." if len(errori) > 5 else "")
        )
        self.errori = errori


def leggi_sorgente(parquet=PARQUET, metadati=METADATI):
    """Restituisce ``(righe, metadati)``; ogni riga ha id, nome, testo, impronta e vettore float32."""
    metadati = json.loads(Path(metadati).read_text(encoding="utf-8"))
    mancanti = [k for k in ("modello", "digest_modello", "dimensione_embedding", "creato_il") if not metadati.get(k)]
    if mancanti:
        raise DiscrepanzaEmbeddingError([f"metadati senza {k}" for k in mancanti])
    if metadati.get("template_testo") != TEMPLATE_TESTO:
        raise DiscrepanzaEmbeddingError([
            f"template dei metadati {metadati.get('template_testo')!r} diverso da {TEMPLATE_TESTO!r}"
        ])
    tabella = pq.read_table(parquet)
    assenti = sorted(COLONNE_RICHIESTE - set(tabella.column_names))
    if assenti:
        raise DiscrepanzaEmbeddingError([f"colonna {c} assente dal parquet" for c in assenti])
    righe = [
        {
            "id_chiave": int(riga["id_chiave"]),
            "nome": riga["nome"],
            "testo_embedding": riga["testo_embedding"],
            "impronta": riga["impronta"],
            "embedding": np.asarray(riga["embedding"], dtype=np.float32),
        }
        for riga in tabella.select(sorted(COLONNE_RICHIESTE)).to_pylist()
    ]
    return righe, metadati


def verifica_righe(righe, metadati, catalogo):
    """Elenco dei problemi bloccanti; ``catalogo`` è ``{id: (nome, descrizione)}`` dal database."""
    modello, digest = metadati["modello"], metadati["digest_modello"]
    dimensione = int(metadati["dimensione_embedding"])
    errori = []
    if not righe:
        errori.append("nessun embedding nel parquet")
    visti = set()
    for riga in righe:
        id_chiave, nome = riga["id_chiave"], riga["nome"]
        etichetta = f"chiave {nome!r} (id {id_chiave})"
        if id_chiave in visti:
            errori.append(f"{etichetta}: duplicata nel parquet")
            continue
        visti.add(id_chiave)
        if id_chiave not in catalogo:
            errori.append(f"{etichetta}: non esiste nel database")
            continue
        nome_db, descrizione_db = catalogo[id_chiave]
        if nome_db != nome:
            errori.append(f"{etichetta}: nel database si chiama {nome_db!r}")
            continue
        if descrizione_db is None:
            errori.append(f"{etichetta}: nel database non ha più una descrizione")
            continue
        testo = costruisci_testo(nome_db, descrizione_db)
        if testo != riga["testo_embedding"]:
            errori.append(f"{etichetta}: descrizione cambiata dopo la generazione, rigenerare l'embedding")
            continue
        if impronta(testo, modello, digest) != riga["impronta"]:
            errori.append(f"{etichetta}: impronta diversa da quella ricalcolata")
        vettore = riga["embedding"]
        if vettore.shape != (dimensione,):
            errori.append(f"{etichetta}: dimensione {vettore.size}, attesa {dimensione}")
        elif not np.isfinite(vettore).all():
            errori.append(f"{etichetta}: valori non finiti")
        elif not math.isclose(float(np.linalg.norm(vettore.astype(float))), 1.0, abs_tol=TOLLERANZA_NORMA):
            errori.append(f"{etichetta}: norma diversa da 1")
    return errori


def _valori(riga, metadati):
    return {
        "digest_modello": metadati["digest_modello"],
        "dimensione": int(metadati["dimensione_embedding"]),
        "testo_embedding": riga["testo_embedding"],
        "impronta": riga["impronta"],
        "embedding": [float(x) for x in riga["embedding"]],
    }


def _uguale(esistente, valori):
    return (
        esistente.digest_modello == valori["digest_modello"]
        and esistente.dimensione == valori["dimensione"]
        and esistente.testo_embedding == valori["testo_embedding"]
        and esistente.impronta == valori["impronta"]
        and np.array_equal(
            np.asarray(esistente.embedding, dtype=np.float32),
            np.asarray(valori["embedding"], dtype=np.float32),
        )
    )


def _verifica_persistenza(sessione, modello, attese, riepilogo):
    presenti = {
        riga.id_chiave: riga
        for riga in sessione.scalars(select(EmbeddingChiave).where(EmbeddingChiave.modello == modello))
    }
    differenze = sorted(
        id_chiave for id_chiave in attese.keys() | presenti.keys()
        if id_chiave not in attese or id_chiave not in presenti
        or not _uguale(presenti[id_chiave], attese[id_chiave])
    )
    esito = "fallito" if differenze else "superato"
    riepilogo["controlli"]["persistenza"] = {
        "esito": esito,
        "differenze": differenze[:MAX_PROBLEMI_REPORT],
        "numero_differenze": len(differenze),
    }
    if differenze:
        raise ValueError("Righe persistite diverse dal parquet; importazione annullata.")


def _riepilogo_iniziale(parquet, dry_run):
    contatori = (
        "righe_previsti", "righe_da_creare", "righe_da_aggiornare",
        "righe_invariati", "righe_creati", "righe_aggiornati",
    )
    return {
        **metadati_report("embedding_chiavi", None, dry_run),
        "stato": "in_corso",
        "dry_run": dry_run,
        "file": Path(parquet).name,
        "modello": None,
        "digest_modello": None,
        "dimensione": None,
        "embedding_nel_file": 0,
        "chiavi_nel_database": 0,
        **{voce: {TABELLA: 0} for voce in contatori},
        "righe_da_eliminare": [],
        "righe_eliminate": [],
        "chiavi_con_descrizione_senza_embedding": [],
        "commit_eseguito": False,
        "rollback_eseguito": False,
        "avvisi": [],
        "errori": [],
    }


def importa_embedding(parquet=PARQUET, metadati=METADATI, dry_run=False):
    """Pianifica o importa gli embedding delle chiavi in una sola transazione."""
    riepilogo = _riepilogo_iniziale(parquet, dry_run)
    sessione = None
    try:
        righe, meta = leggi_sorgente(parquet, metadati)
        modello = meta["modello"]
        riepilogo.update(
            modello=modello, digest_modello=meta["digest_modello"],
            dimensione=int(meta["dimensione_embedding"]), embedding_nel_file=len(righe),
        )

        riepilogo["fase"] = "verifica_database"
        sessione = SessionLocal()
        catalogo = {
            id_chiave: (nome, descrizione)
            for id_chiave, nome, descrizione in sessione.execute(
                select(Chiave.id, Chiave.nome, Chiave.descrizione)
            )
        }
        riepilogo["chiavi_nel_database"] = len(catalogo)
        errori = verifica_righe(righe, meta, catalogo)
        if errori:
            raise DiscrepanzaEmbeddingError(errori)
        riepilogo["controlli"]["corrispondenza_chiavi"] = {"esito": "superato"}

        riepilogo["fase"] = "piano"
        attese = {riga["id_chiave"]: _valori(riga, meta) for riga in righe}
        senza = sorted(
            catalogo[i][0] for i, (_, descrizione) in catalogo.items()
            if descrizione is not None and i not in attese
        )
        riepilogo["chiavi_con_descrizione_senza_embedding"] = senza
        if senza:
            riepilogo["avvisi"].append({
                "tipo": "chiavi_senza_embedding",
                "messaggio": f"{len(senza)} chiavi con descrizione senza embedding nel parquet: "
                + ", ".join(senza[:10]) + (" ..." if len(senza) > 10 else ""),
            })
        esistenti = {
            riga.id_chiave: riga
            for riga in sessione.scalars(select(EmbeddingChiave).where(EmbeddingChiave.modello == modello))
        }
        da_creare = sorted(attese.keys() - esistenti.keys())
        da_aggiornare = sorted(
            i for i in attese.keys() & esistenti.keys() if not _uguale(esistenti[i], attese[i])
        )
        da_eliminare = sorted(esistenti.keys() - attese.keys())
        riepilogo["righe_previsti"][TABELLA] = len(attese)
        riepilogo["righe_da_creare"][TABELLA] = len(da_creare)
        riepilogo["righe_da_aggiornare"][TABELLA] = len(da_aggiornare)
        riepilogo["righe_invariati"][TABELLA] = len(attese) - len(da_creare) - len(da_aggiornare)
        riepilogo["righe_da_eliminare"] = da_eliminare

        riepilogo["fase"] = "verifica_piano"
        verifica_ripartizione(riepilogo, "righe")
        if dry_run:
            riepilogo["controlli"]["persistenza"] = {"esito": "non_eseguito", "motivo": "simulazione"}
            sessione.rollback()
            riepilogo["rollback_eseguito"] = True
            riepilogo["stato"] = "validato"
        else:
            riepilogo["fase"] = "scrittura"
            creato_il = datetime.fromisoformat(meta["creato_il"])
            for id_chiave in da_creare:
                sessione.add(EmbeddingChiave(
                    id_chiave=id_chiave, modello=modello, creato_il=creato_il, **attese[id_chiave],
                ))
            for id_chiave in da_aggiornare:
                riga = esistenti[id_chiave]
                for campo, valore in attese[id_chiave].items():
                    setattr(riga, campo, valore)
                riga.creato_il = creato_il
            for id_chiave in da_eliminare:
                sessione.delete(esistenti[id_chiave])
            sessione.flush()
            sessione.expire_all()

            riepilogo["fase"] = "verifica_persistenza"
            _verifica_persistenza(sessione, modello, attese, riepilogo)
            riepilogo["fase"] = "commit"
            sessione.commit()
            riepilogo["commit_eseguito"] = True
            riepilogo["stato"] = "importato"
            riepilogo["righe_creati"] = dict(riepilogo["righe_da_creare"])
            riepilogo["righe_aggiornati"] = dict(riepilogo["righe_da_aggiornare"])
            riepilogo["righe_eliminate"] = da_eliminare
        riepilogo["fase"] = "completato"
    except Exception as errore:
        if sessione is not None:
            sessione.rollback()
            riepilogo["rollback_eseguito"] = True
        riepilogo["stato"] = "errore"
        dettaglio = {"tipo": type(errore).__name__, "messaggio": str(errore)}
        if isinstance(errore, DiscrepanzaEmbeddingError):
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
    parser = argparse.ArgumentParser(description="Importa gli embedding delle chiavi nel database.")
    parser.add_argument("--dry-run", action="store_true", help="valida senza scrivere")
    parser.add_argument("--parquet", type=Path, default=PARQUET)
    parser.add_argument("--metadati", type=Path, default=METADATI)
    argomenti = parser.parse_args(argv)
    try:
        riepilogo = importa_embedding(argomenti.parquet, argomenti.metadati, dry_run=argomenti.dry_run)
    except DiscrepanzaEmbeddingError as errore:
        print(f"Importazione annullata, nessuna scrittura. {len(errore.errori)} problemi:")
        for problema in errore.errori:
            print(f"  - {problema}")
        print(f"Report: {REPORT_FILE}")
        return 1
    if argomenti.dry_run:
        creati, aggiornati, eliminati = (
            riepilogo["righe_da_creare"], riepilogo["righe_da_aggiornare"], riepilogo["righe_da_eliminare"]
        )
        etichette = ("da creare", "da aggiornare", "da eliminare")
    else:
        creati, aggiornati, eliminati = (
            riepilogo["righe_creati"], riepilogo["righe_aggiornati"], riepilogo["righe_eliminate"]
        )
        etichette = ("create", "aggiornate", "eliminate")
    print(
        f"{riepilogo['stato']}: {riepilogo['embedding_nel_file']} embedding, modello "
        f"{riepilogo['modello']}, dimensione {riepilogo['dimensione']}."
    )
    print(
        f"  {TABELLA}: {creati[TABELLA]} {etichette[0]}, {aggiornati[TABELLA]} {etichette[1]}, "
        f"{len(eliminati)} {etichette[2]}, {riepilogo['righe_invariati'][TABELLA]} invariate"
    )
    for avviso in riepilogo["avvisi"]:
        print(f"  avviso: {avviso['messaggio']}")
    print(f"Report: {REPORT_FILE}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
