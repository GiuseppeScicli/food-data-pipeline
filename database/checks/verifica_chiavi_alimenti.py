"""Verifica in sola lettura le tabelle chiave e chiave_alimento.

Controlli:
- ogni alimento di ``anagrafica_alimenti`` ha esattamente una riga in
  ``chiave_alimento`` e non esistono righe senza alimento;
- ogni chiave del catalogo è usata da almeno un alimento;
- non esistono chiavi che differiscono solo per maiuscole o spazi;
- se ``data/chiavi/conteggio_chiavi.json`` esiste, i conteggi per chiave
  coincidono con quelli del database.

Il numero di chiavi senza descrizione è riportato come informazione: la
descrizione è facoltativa.

Esce con codice 1 se un controllo fallisce.
"""

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

import sqlalchemy as sa

from app.core.database import engine
from chiavi.conteggio_chiavi import JSON_CONTEGGIO, chiavi_quasi_uguali


QUERY_ANAGRAFICA = sa.text("SELECT codice_alimento FROM anagrafica_alimenti")
QUERY_CATALOGO = sa.text("SELECT id, nome, descrizione FROM chiave")
QUERY_ASSEGNAZIONI = sa.text("SELECT codice_alimento, id_chiave FROM chiave_alimento")


def verifica_chiavi(motore=None, json_conteggio=JSON_CONTEGGIO):
    """Restituisce un riepilogo con conteggi ed elenco dei problemi trovati."""
    motore = engine if motore is None else motore
    with motore.connect() as connessione:
        if motore.dialect.name == "postgresql":
            connessione.execute(sa.text("SET TRANSACTION READ ONLY"))
        anagrafica = set(connessione.execute(QUERY_ANAGRAFICA).scalars())
        righe_catalogo = connessione.execute(QUERY_CATALOGO).all()
        assegnazioni = dict(connessione.execute(QUERY_ASSEGNAZIONI).all())
        connessione.rollback()

    catalogo = {id_chiave: nome for id_chiave, nome, _ in righe_catalogo}
    senza_descrizione = sum(1 for *_, descrizione in righe_catalogo if descrizione is None)
    problemi = []
    problemi += [f"{codice}: senza chiave" for codice in sorted(anagrafica - assegnazioni.keys())]
    problemi += [
        f"{codice}: riga di chiave_alimento senza alimento"
        for codice in sorted(assegnazioni.keys() - anagrafica)
    ]
    usate = Counter(assegnazioni.values())
    problemi += [
        f"chiave {catalogo[id_chiave]!r} (id {id_chiave}) senza alimenti"
        for id_chiave in sorted(catalogo.keys() - usate.keys())
    ]
    problemi += chiavi_quasi_uguali(catalogo.values())

    conteggio_db = {catalogo[id_chiave]: n for id_chiave, n in usate.items() if id_chiave in catalogo}
    json_conteggio = Path(json_conteggio) if json_conteggio is not None else None
    if json_conteggio is not None and json_conteggio.exists():
        atteso = json.loads(json_conteggio.read_text(encoding="utf-8"))
        diverse = sorted(
            nome for nome in atteso.keys() | conteggio_db.keys()
            if atteso.get(nome) != conteggio_db.get(nome)
        )
        problemi += [
            f"chiave {nome!r}: JSON {atteso.get(nome)}, database {conteggio_db.get(nome)}"
            for nome in diverse
        ]
        confronto_json = "eseguito"
    else:
        confronto_json = "non_eseguito (file assente)"

    return {
        "esito": "fallito" if problemi else "superato",
        "alimenti_in_anagrafica": len(anagrafica),
        "righe_chiave_alimento": len(assegnazioni),
        "chiavi_nel_catalogo": len(catalogo),
        "chiavi_senza_descrizione": senza_descrizione,
        "confronto_json": confronto_json,
        "problemi": problemi,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--json", type=Path, default=JSON_CONTEGGIO)
    argomenti = parser.parse_args(argv)
    riepilogo = verifica_chiavi(json_conteggio=argomenti.json)
    for chiave, valore in riepilogo.items():
        if chiave != "problemi":
            print(f"{chiave}: {valore}")
    for problema in riepilogo["problemi"]:
        print(f"  - {problema}")
    return 0 if riepilogo["esito"] == "superato" else 1


if __name__ == "__main__":
    sys.exit(main())
