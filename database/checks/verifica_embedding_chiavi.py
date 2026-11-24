"""Verifica in sola lettura la tabella embedding_chiave.

Controlli, per ogni modello presente:
- ogni chiave con descrizione ha il suo embedding;
- ogni embedding appartiene a una chiave che ha ancora una descrizione e il suo
  testo coincide con quello ricostruito da nome e descrizione attuali (altrimenti
  l'embedding non è più allineato e va rigenerato);
- l'impronta coincide con quella ricalcolata da testo, modello e digest;
- il vettore ha lunghezza ``dimensione``, valori finiti e norma 1;
- tutte le righe dello stesso modello hanno la stessa dimensione e lo stesso digest.

Le chiavi senza descrizione (e quindi senza embedding) sono riportate come
informazione. Esce con codice 1 se un controllo fallisce o se la tabella è vuota.
"""

import argparse
import math
import sys
from collections import defaultdict

import numpy as np
import sqlalchemy as sa

from analisi.semantica.embedding.calcolo import costruisci_testo, impronta
from app.core.database import engine
from app.models.alimenti import EmbeddingChiave


TOLLERANZA_NORMA = 1e-4
QUERY_CATALOGO = sa.text("SELECT id, nome, descrizione FROM chiave")
QUERY_EMBEDDING = sa.select(
    EmbeddingChiave.id_chiave, EmbeddingChiave.modello, EmbeddingChiave.digest_modello,
    EmbeddingChiave.dimensione, EmbeddingChiave.testo_embedding, EmbeddingChiave.impronta,
    EmbeddingChiave.embedding,
)


def _problemi_riga(riga, catalogo):
    id_chiave, modello, digest, dimensione, testo, valore_impronta, vettore = riga
    if id_chiave not in catalogo:
        return [f"[{modello}] id {id_chiave}: chiave inesistente"]
    nome, descrizione = catalogo[id_chiave]
    etichetta = f"[{modello}] chiave {nome!r} (id {id_chiave})"
    problemi = []
    if descrizione is None:
        problemi.append(f"{etichetta}: embedding di una chiave senza descrizione")
    elif testo != costruisci_testo(nome, descrizione):
        problemi.append(f"{etichetta}: non allineato a nome e descrizione attuali, rigenerare")
    if impronta(testo, modello, digest) != valore_impronta:
        problemi.append(f"{etichetta}: impronta diversa da quella ricalcolata")
    valori = np.asarray(vettore, dtype=float)
    if valori.ndim != 1 or valori.size != dimensione:
        problemi.append(f"{etichetta}: lunghezza {valori.size}, dimensione dichiarata {dimensione}")
    elif not np.isfinite(valori).all():
        problemi.append(f"{etichetta}: valori non finiti")
    elif not math.isclose(float(np.linalg.norm(valori)), 1.0, abs_tol=TOLLERANZA_NORMA):
        problemi.append(f"{etichetta}: norma diversa da 1")
    return problemi


def verifica_embedding(motore=None, modello=None):
    """Restituisce un riepilogo con conteggi per modello ed elenco dei problemi."""
    motore = engine if motore is None else motore
    query = QUERY_EMBEDDING if modello is None else QUERY_EMBEDDING.where(EmbeddingChiave.modello == modello)
    with motore.connect() as connessione:
        if motore.dialect.name == "postgresql":
            connessione.execute(sa.text("SET TRANSACTION READ ONLY"))
        catalogo = {i: (n, d) for i, n, d in connessione.execute(QUERY_CATALOGO).all()}
        righe = connessione.execute(query).all()
        connessione.rollback()

    con_descrizione = {i for i, (_, d) in catalogo.items() if d is not None}
    senza_descrizione = sorted(n for n, d in catalogo.values() if d is None)
    per_modello = defaultdict(list)
    for riga in righe:
        per_modello[riga[1]].append(riga)

    problemi = []
    if not righe:
        problemi.append(
            "nessun embedding" + (f" per il modello {modello!r}" if modello else "") + " nella tabella"
        )
    modelli = {}
    for nome_modello, righe_modello in sorted(per_modello.items()):
        for riga in righe_modello:
            problemi += _problemi_riga(riga, catalogo)
        presenti = {riga[0] for riga in righe_modello}
        mancanti = sorted(catalogo[i][0] for i in con_descrizione - presenti)
        problemi += [f"[{nome_modello}] chiave {nome!r}: descrizione senza embedding" for nome in mancanti]
        dimensioni = sorted({riga[3] for riga in righe_modello})
        digest = sorted({riga[2] for riga in righe_modello})
        if len(dimensioni) > 1:
            problemi.append(f"[{nome_modello}] dimensioni diverse tra le righe: {dimensioni}")
        if len(digest) > 1:
            problemi.append(f"[{nome_modello}] digest diversi tra le righe: {digest}")
        modelli[nome_modello] = {
            "righe": len(righe_modello),
            "dimensioni": dimensioni,
            "digest": digest,
            "chiavi_con_descrizione_senza_embedding": len(mancanti),
        }

    return {
        "esito": "fallito" if problemi else "superato",
        "chiavi_nel_catalogo": len(catalogo),
        "chiavi_con_descrizione": len(con_descrizione),
        "chiavi_senza_descrizione": senza_descrizione,
        "righe_embedding": len(righe),
        "modelli": modelli,
        "problemi": problemi,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--modello", default=None, help="verifica un solo modello")
    argomenti = parser.parse_args(argv)
    riepilogo = verifica_embedding(modello=argomenti.modello)
    for chiave, valore in riepilogo.items():
        if chiave != "problemi":
            print(f"{chiave}: {valore}")
    for problema in riepilogo["problemi"]:
        print(f"  - {problema}")
    return 0 if riepilogo["esito"] == "superato" else 1


if __name__ == "__main__":
    sys.exit(main())
