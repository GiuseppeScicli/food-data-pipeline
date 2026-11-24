"""Lettura in sola lettura delle chiavi degli alimenti da embeddare.

Legge ``chiave`` (nome e descrizione del sapore) con il numero di alimenti
collegati in ``chiave_alimento``. Regole (motivate in
docs/analisi_semantica/embedding/01_obiettivo_e_dati.md):

- una chiave senza descrizione (``NULL`` o solo spazi) è esclusa dall'embedding
  e registrata con il motivo, mai embeddata con il solo nome;
- nome o descrizione con spazi ai bordi, oppure con il carattere di sostituzione
  Unicode (segno di un problema di codifica), escludono la chiave: i testi non
  vengono mai corretti in silenzio;
- le chiavi senza alimenti collegati restano incluse; il loro numero è riportato
  nel riepilogo.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import pandas as pd
import sqlalchemy as sa


MOTIVO_DESCRIZIONE_ASSENTE = "descrizione_assente"
MOTIVO_NOME_NON_VALIDO = "nome_non_valido"
MOTIVO_SPAZI_AI_BORDI = "spazi_ai_bordi"
MOTIVO_CODIFICA = "carattere_non_valido"

DESCRIZIONE_MOTIVI = {
    MOTIVO_DESCRIZIONE_ASSENTE: "la chiave non ha una descrizione del sapore",
    MOTIVO_NOME_NON_VALIDO: "il nome della chiave è vuoto",
    MOTIVO_SPAZI_AI_BORDI: "nome o descrizione hanno spazi all'inizio o alla fine",
    MOTIVO_CODIFICA: "nome o descrizione contengono il carattere di sostituzione U+FFFD",
}

CARATTERE_SOSTITUZIONE = "�"

QUERY_CHIAVI = sa.text(
    """
    SELECT k.id, k.nome, k.descrizione, COUNT(ca.codice_alimento) AS numero_alimenti
    FROM chiave AS k
    LEFT JOIN chiave_alimento AS ca ON ca.id_chiave = k.id
    GROUP BY k.id, k.nome, k.descrizione
    ORDER BY k.nome, k.id
    """
)

COLONNE = ["id_chiave", "nome", "descrizione", "numero_alimenti"]

__all__ = [
    "DESCRIZIONE_MOTIVI",
    "DatiChiavi",
    "carica_chiavi",
    "motivo_esclusione",
]


@dataclass
class DatiChiavi:
    """Chiavi valide da embeddare e chiavi escluse con il motivo."""

    valide: pd.DataFrame
    """Colonne ``id_chiave``, ``nome``, ``descrizione``, ``numero_alimenti``, ordinate per nome."""
    escluse: list[dict] = field(default_factory=list)
    """Una voce per chiave esclusa: id, nome, numero di alimenti, motivo, descrizione del motivo."""
    numero_chiavi_database: int = 0

    @property
    def numero_alimenti_esclusi(self) -> int:
        return sum(voce["numero_alimenti"] for voce in self.escluse)


def motivo_esclusione(nome, descrizione) -> str | None:
    """Restituisce il motivo per cui la chiave non è embeddabile, oppure ``None``."""
    if nome is None or not str(nome).strip():
        return MOTIVO_NOME_NON_VALIDO
    if descrizione is None or not str(descrizione).strip():
        return MOTIVO_DESCRIZIONE_ASSENTE
    nome, descrizione = str(nome), str(descrizione)
    if nome != nome.strip() or descrizione != descrizione.strip():
        return MOTIVO_SPAZI_AI_BORDI
    if CARATTERE_SOSTITUZIONE in nome or CARATTERE_SOSTITUZIONE in descrizione:
        return MOTIVO_CODIFICA
    return None


def _leggi(motore):
    with motore.connect() as connessione:
        if motore.dialect.name == "postgresql":
            connessione.execute(sa.text("SET TRANSACTION READ ONLY"))
        righe = connessione.execute(QUERY_CHIAVI).all()
        connessione.rollback()
    return righe


def carica_chiavi(motore=None) -> DatiChiavi:
    """Legge le chiavi dal database e separa quelle embeddabili da quelle escluse."""
    if motore is None:
        from app.core.database import engine as motore

    righe = _leggi(motore)
    valide = []
    escluse = []
    for id_chiave, nome, descrizione, numero_alimenti in righe:
        motivo = motivo_esclusione(nome, descrizione)
        if motivo is None:
            valide.append((int(id_chiave), nome, descrizione, int(numero_alimenti)))
        else:
            escluse.append({
                "id_chiave": int(id_chiave),
                "nome": nome,
                "numero_alimenti": int(numero_alimenti),
                "motivo": motivo,
                "descrizione_motivo": DESCRIZIONE_MOTIVI[motivo],
            })
    return DatiChiavi(
        valide=pd.DataFrame(valide, columns=COLONNE),
        escluse=escluse,
        numero_chiavi_database=len(righe),
    )
