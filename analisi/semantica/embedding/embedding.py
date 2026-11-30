"""Embedding delle chiavi degli alimenti (nome + descrizione del sapore) con un modello locale.

Uso (dalla radice del repository, con Ollama avviato; legge il database in sola lettura):

    python -m analisi.semantica.embedding.embedding
    python -m analisi.semantica.embedding.embedding --modello qwen3-embedding:0.6b --cartella-output <dir>

Ogni chiave con descrizione diventa il testo ``Alimento: {nome}. Sapore: {descrizione}``;
le chiavi senza descrizione sono escluse. Durante il calcolo il terminale mostra
quante chiavi sono state elaborate sul totale e quante ne mancano.

Produce nella cartella di output (default ``data/analysis/semantica``):

- ``embedding_chiavi.parquet``: una riga per chiave con testo, impronta e vettore normalizzato;
- ``embedding_metadata.json``: modello, digest, dimensione, template, data;
- ``errori.json``: chiavi escluse con il motivo;
- ``riepilogo.json``: parametri, conteggi (calcolate, riusate, escluse), durata, stato finale.

Se il parquet esiste già, le chiavi con la stessa impronta (testo, modello e
digest invariati) vengono riusate e non ricalcolate.

Le scelte sono descritte in docs/analisi_semantica/embedding/.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

from analisi.comune.output import percorsi_relativi
from analisi.semantica.embedding.avanzamento import Avanzamento
from analisi.semantica.embedding.calcolo import (
    TEMPLATE_TESTO,
    EmbeddingNonValidoError,
    normalizza_l2,
    pianifica,
)
from analisi.semantica.embedding.caricamento import DESCRIZIONE_MOTIVI, DatiChiavi, carica_chiavi
from analisi.semantica.embedding.client import (
    HOST_PREDEFINITO,
    MODELLO_PREDEFINITO,
    ClientEmbedding,
    ClientOllama,
)


RADICE_PROGETTO = Path(__file__).resolve().parents[3]
CARTELLA_OUTPUT_PREDEFINITA = RADICE_PROGETTO / "data" / "analysis" / "semantica"
DIMENSIONE_LOTTO = 16
VERSIONE_SCHEMA = 1

COLONNE_PARQUET = [
    "id_chiave", "nome", "descrizione", "numero_alimenti", "testo_embedding", "impronta", "embedding",
]


def percorsi_output(cartella) -> dict[str, Path]:
    cartella = Path(cartella)
    return {
        "parquet": cartella / "embedding_chiavi.parquet",
        "json_metadata": cartella / "embedding_metadata.json",
        "json_errori": cartella / "errori.json",
        "json_riepilogo": cartella / "riepilogo.json",
    }


def _sostituisci_atomico(percorso: Path, scrivi) -> None:
    """Scrive in un file temporaneo nella stessa cartella e poi lo sostituisce al definitivo."""
    percorso.parent.mkdir(parents=True, exist_ok=True)
    descrittore, temporaneo = tempfile.mkstemp(
        dir=percorso.parent, prefix=f".{percorso.name}.", suffix=".tmp"
    )
    os.close(descrittore)
    temporaneo = Path(temporaneo)
    try:
        scrivi(temporaneo)
        os.replace(temporaneo, percorso)
    finally:
        if temporaneo.exists():
            temporaneo.unlink()


def _scrivi_json(percorso: Path, contenuto: dict) -> None:
    def scrivi(destinazione: Path) -> None:
        with destinazione.open("w", encoding="utf-8") as file_json:
            json.dump(percorsi_relativi(contenuto), file_json, ensure_ascii=False, indent=2)

    _sostituisci_atomico(percorso, scrivi)


def scrivi_parquet(tabella: pd.DataFrame, percorso: Path) -> None:
    """Salva gli embedding come ``list<float32>`` con le colonne descrittive."""
    schema = pa.schema([
        ("id_chiave", pa.int64()),
        ("nome", pa.string()),
        ("descrizione", pa.string()),
        ("numero_alimenti", pa.int64()),
        ("testo_embedding", pa.string()),
        ("impronta", pa.string()),
        ("embedding", pa.list_(pa.float32())),
    ])
    colonne = {nome: tabella[nome].tolist() for nome in COLONNE_PARQUET if nome != "embedding"}
    colonne["embedding"] = [np.asarray(v, dtype=np.float32) for v in tabella["embedding"]]
    tabella_arrow = pa.table(colonne, schema=schema)
    _sostituisci_atomico(percorso, lambda destinazione: pq.write_table(tabella_arrow, destinazione))


def leggi_parquet_precedente(percorso: Path) -> pd.DataFrame | None:
    """Legge il parquet di un'esecuzione precedente; se manca o ha colonne diverse non si riusa nulla."""
    if not percorso.exists():
        return None
    tabella = pq.read_table(percorso).to_pandas()
    if not {"impronta", "embedding"}.issubset(tabella.columns):
        return None
    return tabella


def genera_embedding(
    dati: DatiChiavi, client: ClientEmbedding, cartella_output, *,
    dimensione_lotto: int = DIMENSIONE_LOTTO, flusso=None,
) -> dict:
    """Calcola gli embedding mancanti, riusa quelli invariati e salva tutti gli output.

    Restituisce il riepilogo scritto in ``riepilogo.json``, che viene scritto
    anche in caso di errore (stato ``non_eseguito`` o ``fallito``). Il parquet
    viene sostituito solo a calcolo completato: un'interruzione lascia intatto
    quello precedente.
    """
    if dimensione_lotto < 1:
        raise ValueError("dimensione_lotto deve essere almeno 1.")
    flusso = flusso if flusso is not None else sys.stdout
    percorsi = percorsi_output(cartella_output)

    _scrivi_json(
        percorsi["json_errori"],
        {
            "numero_chiavi_escluse": len(dati.escluse),
            "numero_alimenti_delle_chiavi_escluse": dati.numero_alimenti_esclusi,
            "conteggio_per_motivo": dict(Counter(v["motivo"] for v in dati.escluse)),
            "descrizione_motivi": DESCRIZIONE_MOTIVI,
            "escluse": dati.escluse,
        },
    )

    riepilogo = {
        "tipo_analisi": "embedding delle chiavi degli alimenti (nome + descrizione del sapore)",
        "eseguito_il": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "modello": client.modello,
        "template_testo": TEMPLATE_TESTO,
        "istruzione_modello": None,
        "normalizzazione": "L2 (norma 1 per vettore)",
        "dimensione_lotto": dimensione_lotto,
        "numero_chiavi_database": dati.numero_chiavi_database,
        "numero_chiavi_escluse": len(dati.escluse),
        "numero_alimenti_delle_chiavi_escluse": dati.numero_alimenti_esclusi,
        "numero_chiavi_valide": len(dati.valide),
        "numero_chiavi_senza_alimenti": int((dati.valide["numero_alimenti"] == 0).sum()),
        "percorsi": {nome: str(p) for nome, p in percorsi.items()},
    }

    def chiudi(stato, motivo=None):
        _scrivi_json(percorsi["json_riepilogo"], {"stato": stato, "motivo": motivo, **riepilogo})

    if len(dati.valide) == 0:
        motivo = "Nessuna chiave con descrizione da embeddare."
        chiudi("non_eseguito", motivo)
        raise ValueError(motivo)

    avanzamento = None
    try:
        digest = client.digest()
        riepilogo["digest_modello"] = digest
        precedente = leggi_parquet_precedente(percorsi["parquet"])
        tabella, riusati = pianifica(dati.valide, precedente, client.modello, digest)
        da_calcolare = [i for i, chiave in enumerate(tabella["impronta"]) if chiave not in riusati]
        riepilogo["numero_chiavi_riusate"] = len(tabella) - len(da_calcolare)
        riepilogo["numero_chiavi_calcolate"] = len(da_calcolare)

        flusso.write(
            f"Chiavi nel database: {dati.numero_chiavi_database} | escluse: {len(dati.escluse)} | "
            f"riusate: {riepilogo['numero_chiavi_riusate']} | da calcolare: {len(da_calcolare)} "
            f"| modello: {client.modello}\n"
        )
        vettori: dict[int, np.ndarray] = {
            i: riusati[chiave] for i, chiave in enumerate(tabella["impronta"]) if chiave in riusati
        }
        avanzamento = Avanzamento(len(da_calcolare), flusso)
        if da_calcolare:
            avanzamento.avvia()
        testi = tabella["testo_embedding"].tolist()
        for inizio in range(0, len(da_calcolare), dimensione_lotto):
            indici = da_calcolare[inizio:inizio + dimensione_lotto]
            risultato = client.embed([testi[i] for i in indici])
            if len(risultato) != len(indici):
                raise EmbeddingNonValidoError(
                    f"Il modello ha restituito {len(risultato)} vettori per {len(indici)} testi."
                )
            for i, vettore in zip(indici, normalizza_l2(risultato)):
                vettori[i] = vettore
            avanzamento.aggiorna(len(indici))
        if da_calcolare:
            avanzamento.chiudi()
        riepilogo["secondi_calcolo"] = round(avanzamento.trascorsi, 3)

        matrice = normalizza_l2([vettori[i] for i in range(len(tabella))])
        tabella["embedding"] = list(matrice)
        dimensione = matrice.shape[1]
        riepilogo["dimensione_embedding"] = dimensione

        scrivi_parquet(tabella, percorsi["parquet"])
        _scrivi_json(
            percorsi["json_metadata"],
            {
                "schema_version": VERSIONE_SCHEMA,
                "creato_il": riepilogo["eseguito_il"],
                "modello": client.modello,
                "digest_modello": digest,
                "fornitore": "Ollama (locale)",
                "dimensione_embedding": dimensione,
                "tipo_valori": "float32",
                "normalizzazione": riepilogo["normalizzazione"],
                "template_testo": TEMPLATE_TESTO,
                "istruzione_modello": None,
                "numero_chiavi": len(tabella),
                "file_embedding": percorsi["parquet"].name,
                "colonne": COLONNE_PARQUET,
            },
        )
    except BaseException as errore:
        if avanzamento is not None and avanzamento.interattivo:
            flusso.write("\n")
        stato = "interrotto" if isinstance(errore, KeyboardInterrupt) else "fallito"
        chiudi(stato, f"{type(errore).__name__}: {errore}")
        raise

    chiudi("completato")
    return {"stato": "completato", "motivo": None, **riepilogo}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--modello", default=MODELLO_PREDEFINITO,
                        help=f"modello Ollama (default: {MODELLO_PREDEFINITO})")
    parser.add_argument("--host", default=HOST_PREDEFINITO,
                        help=f"indirizzo del server Ollama (default: {HOST_PREDEFINITO})")
    parser.add_argument("--dimensione-lotto", type=int, default=DIMENSIONE_LOTTO,
                        help=f"testi per richiesta (default: {DIMENSIONE_LOTTO})")
    parser.add_argument("--cartella-output", type=Path, default=None,
                        help="cartella dei risultati (default: data/analysis/semantica)")
    argomenti = parser.parse_args(argv)
    cartella = argomenti.cartella_output or CARTELLA_OUTPUT_PREDEFINITA

    dati = carica_chiavi()
    client = ClientOllama(argomenti.modello, argomenti.host)
    riepilogo = genera_embedding(dati, client, cartella, dimensione_lotto=argomenti.dimensione_lotto)
    print(
        f"Embedding completato: {riepilogo['numero_chiavi_valide']} chiavi "
        f"({riepilogo['numero_chiavi_calcolate']} calcolate, {riepilogo['numero_chiavi_riusate']} riusate), "
        f"{riepilogo['numero_chiavi_escluse']} escluse, dimensione {riepilogo['dimensione_embedding']}, "
        f"{riepilogo['secondi_calcolo']:.1f} s. Output in {cartella}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
