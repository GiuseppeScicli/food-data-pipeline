"""Lettura in sola lettura degli embedding delle chiavi per il clustering gerarchico.

Legge ``chiave``, ``embedding_chiave`` (un modello) e il numero di alimenti per
chiave da ``chiave_alimento``. Regole (motivate in
docs/analisi_semantica/clustering_gerarchico/01_obiettivo_e_dati.md):

- una chiave senza embedding del modello è esclusa e registrata con il motivo
  (``senza_descrizione`` se non ha descrizione, come "Dolce verde";
  ``descrizione_senza_embedding`` se la descrizione c'è ma l'embedding manca);
- un embedding non allineato a nome e descrizione attuali, con impronta alterata,
  dimensione diversa, valori non finiti o norma nulla, oppure digest o dimensioni
  diverse tra le righe del modello, **blocca** l'esecuzione con l'elenco dei
  problemi: il database va prima riallineato (rigenerazione e importazione);
- i vettori sono rinormalizzati in float64 (norma 1).
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd
import sqlalchemy as sa

from analisi.semantica.embedding.calcolo import costruisci_testo, impronta
from analisi.semantica.embedding.client import MODELLO_PREDEFINITO
from app.models.alimenti import EmbeddingChiave


MOTIVO_SENZA_DESCRIZIONE = "senza_descrizione"
MOTIVO_DESCRIZIONE_SENZA_EMBEDDING = "descrizione_senza_embedding"

DESCRIZIONE_MOTIVI = {
    MOTIVO_SENZA_DESCRIZIONE: "la chiave non ha descrizione e quindi nessun embedding",
    MOTIVO_DESCRIZIONE_SENZA_EMBEDDING: (
        "la chiave ha una descrizione ma nessun embedding del modello: "
        "rigenerare e importare gli embedding"
    ),
}

QUERY_CHIAVI = sa.text(
    """
    SELECT k.id, k.nome, k.descrizione, COUNT(ca.codice_alimento) AS numero_alimenti
    FROM chiave AS k
    LEFT JOIN chiave_alimento AS ca ON ca.id_chiave = k.id
    GROUP BY k.id, k.nome, k.descrizione
    """
)
QUERY_EMBEDDING = sa.select(
    EmbeddingChiave.id_chiave, EmbeddingChiave.digest_modello, EmbeddingChiave.dimensione,
    EmbeddingChiave.testo_embedding, EmbeddingChiave.impronta, EmbeddingChiave.embedding,
)

__all__ = [
    "DESCRIZIONE_MOTIVI",
    "DatiEmbeddingChiavi",
    "EmbeddingNonCoerentiError",
    "carica_embedding_chiavi",
]


class EmbeddingNonCoerentiError(RuntimeError):
    """Embedding nel database non utilizzabili: il clustering non viene eseguito."""

    def __init__(self, problemi):
        super().__init__(
            f"{len(problemi)} problemi negli embedding del database: "
            + "; ".join(problemi[:5]) + (" ..." if len(problemi) > 5 else "")
            + ". Verificare con python -m database.checks.verifica_embedding_chiavi."
        )
        self.problemi = problemi


@dataclass
class DatiEmbeddingChiavi:
    """Chiavi con embedding (ordinate per nome) e chiavi escluse."""

    chiavi: pd.DataFrame
    """Colonne ``id_chiave``, ``nome``, ``numero_alimenti``; una riga per vettore."""
    vettori: np.ndarray
    """Matrice chiavi × dimensioni, righe a norma 1, nello stesso ordine di ``chiavi``."""
    modello: str
    digest_modello: str | None = None
    escluse: list[dict] = field(default_factory=list)
    numero_chiavi_catalogo: int = 0

    @property
    def etichette(self) -> list[str]:
        """Identificativi testuali delle chiavi, usati nelle composizioni dei cluster."""
        return [str(i) for i in self.chiavi["id_chiave"]]

    @property
    def nomi_per_etichetta(self) -> dict[str, str]:
        return dict(zip(self.etichette, self.chiavi["nome"]))


def _leggi(motore, modello):
    with motore.connect() as connessione:
        if motore.dialect.name == "postgresql":
            connessione.execute(sa.text("SET TRANSACTION READ ONLY"))
        chiavi = connessione.execute(QUERY_CHIAVI).all()
        righe = connessione.execute(
            QUERY_EMBEDDING.where(EmbeddingChiave.modello == modello)
        ).all()
        connessione.rollback()
    return chiavi, righe


def carica_embedding_chiavi(motore=None, modello=MODELLO_PREDEFINITO) -> DatiEmbeddingChiavi:
    """Legge e verifica gli embedding di un modello; solleva EmbeddingNonCoerentiError se non coerenti."""
    if motore is None:
        from app.core.database import engine as motore

    chiavi, righe = _leggi(motore, modello)
    catalogo = {int(i): (nome, descrizione, int(n)) for i, nome, descrizione, n in chiavi}
    problemi = []
    if not righe:
        problemi.append(f"nessun embedding del modello {modello!r}")

    digest = sorted({r[1] for r in righe})
    dimensioni = sorted({int(r[2]) for r in righe})
    if len(digest) > 1:
        problemi.append(f"digest diversi tra le righe: {digest}")
    if len(dimensioni) > 1:
        problemi.append(f"dimensioni diverse tra le righe: {dimensioni}")

    validi = []
    for id_chiave, digest_riga, dimensione, testo, valore_impronta, vettore in righe:
        id_chiave = int(id_chiave)
        if id_chiave not in catalogo:
            problemi.append(f"id {id_chiave}: chiave inesistente")
            continue
        nome, descrizione, numero_alimenti = catalogo[id_chiave]
        etichetta = f"chiave {nome!r} (id {id_chiave})"
        if descrizione is None or testo != costruisci_testo(nome, descrizione):
            problemi.append(f"{etichetta}: embedding non allineato a nome e descrizione attuali")
            continue
        if impronta(testo, modello, digest_riga) != valore_impronta:
            problemi.append(f"{etichetta}: impronta diversa da quella ricalcolata")
            continue
        valori = np.asarray(vettore, dtype=float)
        if valori.ndim != 1 or valori.size != int(dimensione):
            problemi.append(f"{etichetta}: lunghezza {valori.size}, dimensione {dimensione}")
            continue
        if not np.isfinite(valori).all():
            problemi.append(f"{etichetta}: valori non finiti")
            continue
        norma = float(np.linalg.norm(valori))
        if norma == 0:
            problemi.append(f"{etichetta}: vettore nullo")
            continue
        validi.append((id_chiave, nome, numero_alimenti, valori / norma))
    if problemi:
        raise EmbeddingNonCoerentiError(problemi)

    con_embedding = {v[0] for v in validi}
    escluse = []
    for id_chiave, (nome, descrizione, numero_alimenti) in sorted(catalogo.items(), key=lambda v: v[1][0]):
        if id_chiave in con_embedding:
            continue
        motivo = MOTIVO_SENZA_DESCRIZIONE if descrizione is None else MOTIVO_DESCRIZIONE_SENZA_EMBEDDING
        escluse.append({
            "id_chiave": id_chiave,
            "nome": nome,
            "numero_alimenti": numero_alimenti,
            "motivo": motivo,
            "descrizione_motivo": DESCRIZIONE_MOTIVI[motivo],
        })

    validi.sort(key=lambda v: (v[1], v[0]))
    return DatiEmbeddingChiavi(
        chiavi=pd.DataFrame(
            [(i, nome, n) for i, nome, n, _ in validi],
            columns=["id_chiave", "nome", "numero_alimenti"],
        ),
        vettori=np.vstack([v[3] for v in validi]),
        modello=modello,
        digest_modello=digest[0] if digest else None,
        escluse=escluse,
        numero_chiavi_catalogo=len(catalogo),
    )
