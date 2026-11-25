"""Lettura in sola lettura delle vitamine, condivisa da PCA e clustering gerarchico.

Riusa la conversione dei valori (``_converti``), il valore delle tracce, i codici
dei motivi di esclusione e l'eccezione del caricamento dei macronutrienti
(``analisi.macro.clustering.gerarchico.caricamento``), senza modificarlo; le
query sono proprie perché leggono le tabelle delle vitamine. Regole (motivate
in docs/analisi_vitamine/pca/01_obiettivo_e_dati.md):

- si usano tutti gli alimenti non cotti (``cottura_alimento.stato_cottura = false``),
  di ogni categoria; se un alimento non ha la riga di cottura l'esecuzione si blocca;
- le variabili sono cinque (``VITAMINE``), con i nomi del database, unità
  compresa: quattro in mg e la Vitamina A retinolo equivalente in µg;
- i valori sono quelli per 100 g di parte edibile come pubblicati dal CREA; le
  tracce (``valore_testuale = 'tr'``) valgono ``VALORE_TRACCE`` come nelle
  analisi di macronutrienti, minerali e aminoacidi;
- nessuna imputazione: un alimento senza corpovitamine, o a cui manca anche una
  sola delle vitamine (riga assente o riga senza valore né tracce), è escluso;
  lo stesso per un valore negativo o non finito. Ogni esclusione è registrata
  con il motivo.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import pandas as pd
import sqlalchemy as sa

from analisi.macro.clustering.gerarchico.caricamento import (
    MOTIVO_RIGA_ASSENTE,
    MOTIVO_VALORE_MANCANTE,
    MOTIVO_VALORE_NEGATIVO,
    MOTIVO_VALORE_NON_FINITO,
    VALORE_TRACCE,
    DatiNonCoerentiError,
    _converti,
)


VITAMINE = (
    "Tiamina (mg)",
    "Riboflavina (mg)",
    "Niacina (mg)",
    "Vitamina A retinolo equivalente (μg)",
    "Vitamina C (mg)",
)
"""Nomi esatti nella tabella ``vitamina`` (la Vitamina A RE usa la lettera greca μ)."""

UNITA = "mg per 100 g di parte edibile (Vitamina A retinolo equivalente in µg per 100 g)"

MOTIVO_CORPO_ASSENTE = "corpovitamine_assente"

DESCRIZIONE_MOTIVI = {
    MOTIVO_CORPO_ASSENTE: "L'alimento non ha la riga in corpovitamine: nessuna vitamina nel database.",
    MOTIVO_RIGA_ASSENTE: "Nel database non esiste la riga della vitamina per l'alimento.",
    MOTIVO_VALORE_MANCANTE: "La riga esiste ma non contiene un valore numerico né tracce.",
    MOTIVO_VALORE_NON_FINITO: "Il valore numerico non è finito.",
    MOTIVO_VALORE_NEGATIVO: "Il valore è negativo, impossibile per un contenuto.",
}

QUERY_VITAMINE = sa.text(
    "SELECT nome_vitamina FROM vitamina WHERE nome_vitamina IN :nomi"
).bindparams(sa.bindparam("nomi", expanding=True))

QUERY_ALIMENTI = sa.text(
    "SELECT a.codice_alimento, a.nome_alimento, a.categoria, k.stato_cottura "
    "FROM anagrafica_alimenti a "
    "LEFT JOIN cottura_alimento k ON k.codice_alimento = a.codice_alimento"
)

QUERY_CORPI = sa.text("SELECT codice_alimento FROM corpovitamine")

QUERY_VALORI = sa.text(
    "SELECT c.codice_alimento, m.nome_vitamina, v.valore, v.valore_testuale "
    "FROM valore_vitamina v "
    "JOIN corpovitamine c ON c.id = v.id_corpovitamine "
    "JOIN vitamina m ON m.id = v.id_vitamina "
    "WHERE m.nome_vitamina IN :nomi"
).bindparams(sa.bindparam("nomi", expanding=True))

COLONNE_ANAGRAFICA = ("codice_alimento", "nome_alimento", "categoria")

__all__ = [
    "DESCRIZIONE_MOTIVI",
    "MOTIVO_CORPO_ASSENTE",
    "UNITA",
    "VALORE_TRACCE",
    "VITAMINE",
    "DatiNonCoerentiError",
    "DatiVitamine",
    "carica_vitamine",
]


@dataclass
class DatiVitamine:
    """Matrice alimenti × vitamine, senza valori mancanti."""

    valori: pd.DataFrame
    """Colonne ``codice_alimento``, ``nome_alimento``, ``categoria`` e una per vitamina."""
    esclusi: list[dict] = field(default_factory=list)
    """Una voce per valore problematico che esclude l'alimento: codice, nome, categoria, vitamina, motivo, valore."""
    numero_alimenti_anagrafica: int = 0
    numero_alimenti_cotti: int = 0
    numero_tracce: dict[str, int] = field(default_factory=dict)
    """Per vitamina, quanti alimenti utilizzati hanno tracce (valore ``VALORE_TRACCE``)."""
    codici_solo_tracce: list[str] = field(default_factory=list)
    """Alimenti utilizzati con tutte le vitamine in tracce (profilo costante)."""

    @property
    def codici_esclusi(self) -> list[str]:
        return sorted({voce["codice_alimento"] for voce in self.esclusi})

    @property
    def variabili(self) -> list[str]:
        return [c for c in self.valori.columns if c not in COLONNE_ANAGRAFICA]


def _leggi(motore, vitamine):
    with motore.connect() as connessione:
        if motore.dialect.name == "postgresql":
            connessione.execute(sa.text("SET TRANSACTION READ ONLY"))
        presenti = set(connessione.execute(QUERY_VITAMINE, {"nomi": list(vitamine)}).scalars())
        alimenti = connessione.execute(QUERY_ALIMENTI).all()
        con_corpo = set(connessione.execute(QUERY_CORPI).scalars())
        valori = connessione.execute(QUERY_VALORI, {"nomi": list(vitamine)}).all()
        connessione.rollback()
    return presenti, alimenti, con_corpo, valori


def carica_vitamine(motore=None, vitamine=VITAMINE) -> DatiVitamine:
    """Legge le vitamine di tutti gli alimenti non cotti; esclude chi ne ha anche una mancante."""
    if motore is None:
        from app.core.database import engine as motore

    if isinstance(vitamine, str):
        raise TypeError("vitamine deve essere una sequenza di nomi, non una stringa.")
    vitamine = tuple(vitamine)
    if not vitamine or len(set(vitamine)) != len(vitamine):
        raise ValueError("vitamine deve contenere nomi non duplicati.")

    presenti, alimenti, con_corpo, righe_valori = _leggi(motore, vitamine)

    assenti = [nome for nome in vitamine if nome not in presenti]
    if assenti:
        raise DatiNonCoerentiError("Vitamine assenti dalla tabella vitamina: " + ", ".join(assenti))

    senza_cottura = sorted(codice for codice, _, _, stato in alimenti if stato is None)
    if senza_cottura:
        raise DatiNonCoerentiError(
            f"{len(senza_cottura)} alimenti senza riga in cottura_alimento: "
            + ", ".join(senza_cottura[:20])
            + (" ..." if len(senza_cottura) > 20 else "")
        )

    anagrafica = {codice: (nome, categoria) for codice, nome, categoria, _ in alimenti}
    non_cotti = sorted(codice for codice, _, _, stato in alimenti if not stato)

    per_alimento: dict[str, dict[str, tuple]] = {}
    for codice, vitamina, valore, valore_testuale in righe_valori:
        righe = per_alimento.setdefault(codice, {})
        if vitamina in righe:
            raise DatiNonCoerentiError(
                f"Più righe della vitamina '{vitamina}' per l'alimento {codice}."
            )
        righe[vitamina] = (valore, valore_testuale)

    righe_matrice = []
    esclusi = []
    tracce = dict.fromkeys(vitamine, 0)
    solo_tracce = []
    for codice in non_cotti:
        nome, categoria = anagrafica[codice]
        voce_base = {"codice_alimento": codice, "nome_alimento": nome, "categoria": categoria}
        if codice not in con_corpo:
            esclusi.append({
                **voce_base, "vitamina": None, "motivo": MOTIVO_CORPO_ASSENTE,
                "descrizione_motivo": DESCRIZIONE_MOTIVI[MOTIVO_CORPO_ASSENTE],
                "valore_originale": None,
            })
            continue
        numeri = {}
        problemi = []
        tracce_alimento = []
        for vitamina in vitamine:
            if vitamina not in per_alimento.get(codice, {}):
                problemi.append((vitamina, MOTIVO_RIGA_ASSENTE, None))
                continue
            valore, valore_testuale = per_alimento[codice][vitamina]
            numero, motivo, traccia = _converti(valore, valore_testuale)
            if motivo is not None:
                originale = valore if valore is not None else valore_testuale
                problemi.append((vitamina, motivo, None if originale is None else str(originale)))
                continue
            numeri[vitamina] = numero
            if traccia:
                tracce_alimento.append(vitamina)
        if problemi:
            esclusi.extend(
                {
                    **voce_base,
                    "vitamina": vitamina,
                    "motivo": motivo,
                    "descrizione_motivo": DESCRIZIONE_MOTIVI[motivo],
                    "valore_originale": originale,
                }
                for vitamina, motivo, originale in problemi
            )
            continue
        for vitamina in tracce_alimento:
            tracce[vitamina] += 1
        if len(tracce_alimento) == len(vitamine):
            solo_tracce.append(codice)
        righe_matrice.append({**voce_base, **numeri})

    colonne = [*COLONNE_ANAGRAFICA, *vitamine]
    matrice = pd.DataFrame(righe_matrice, columns=colonne)
    matrice[list(vitamine)] = matrice[list(vitamine)].astype(float)
    return DatiVitamine(
        valori=matrice,
        esclusi=esclusi,
        numero_alimenti_anagrafica=len(alimenti),
        numero_alimenti_cotti=len(alimenti) - len(non_cotti),
        numero_tracce=tracce,
        codici_solo_tracce=solo_tracce,
    )
