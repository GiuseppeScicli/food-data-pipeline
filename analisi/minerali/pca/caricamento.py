"""Lettura in sola lettura dei minerali per la PCA.

Riusa la conversione dei valori (``_converti``), il valore delle tracce, i
codici dei motivi di esclusione e l'eccezione del caricamento dei
macronutrienti (``analisi.macro.clustering.gerarchico.caricamento``), senza
modificarlo; le query sono proprie perché leggono le tabelle dei minerali.
Regole (motivate in docs/analisi_minerali/pca/01_obiettivo_e_dati.md):

- si usano tutti gli alimenti non cotti (``cottura_alimento.stato_cottura = false``);
  se un alimento non ha la riga di cottura l'esecuzione si blocca;
- i valori sono quelli per 100 g di parte edibile, in mg; le tracce valgono
  ``VALORE_TRACCE`` come nella PCA dei macronutrienti;
- nessuna imputazione: un alimento senza corpominerale, o a cui manca anche uno
  solo dei minerali (riga assente o riga senza valore né tracce), è escluso; lo
  stesso per un valore negativo o non finito. Ogni esclusione è registrata con
  il motivo.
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


MINERALI_PCA = (
    "Calcio (mg)",
    "Ferro (mg)",
    "Fosforo (mg)",
    "Potassio (mg)",
    "Sodio (mg)",
)

MOTIVO_CORPO_ASSENTE = "corpominerale_assente"

DESCRIZIONE_MOTIVI = {
    MOTIVO_CORPO_ASSENTE: "L'alimento non ha la riga in corpominerale: nessun minerale nel database.",
    MOTIVO_RIGA_ASSENTE: "Nel database non esiste la riga del minerale per l'alimento.",
    MOTIVO_VALORE_MANCANTE: "La riga esiste ma non contiene un valore numerico né tracce.",
    MOTIVO_VALORE_NON_FINITO: "Il valore numerico non è finito.",
    MOTIVO_VALORE_NEGATIVO: "Il valore è negativo, impossibile per un contenuto in mg.",
}

QUERY_MINERALI = sa.text(
    "SELECT nome_minerale FROM minerale WHERE nome_minerale IN :nomi"
).bindparams(sa.bindparam("nomi", expanding=True))

QUERY_ALIMENTI = sa.text(
    "SELECT a.codice_alimento, a.nome_alimento, a.categoria, k.stato_cottura "
    "FROM anagrafica_alimenti a "
    "LEFT JOIN cottura_alimento k ON k.codice_alimento = a.codice_alimento"
)

QUERY_CORPI = sa.text("SELECT codice_alimento FROM corpominerale")

QUERY_VALORI = sa.text(
    "SELECT c.codice_alimento, m.nome_minerale, v.valore, v.valore_testuale "
    "FROM valore_minerale v "
    "JOIN corpominerale c ON c.id = v.id_corpominerale "
    "JOIN minerale m ON m.id = v.id_minerale "
    "WHERE m.nome_minerale IN :nomi"
).bindparams(sa.bindparam("nomi", expanding=True))

__all__ = [
    "DESCRIZIONE_MOTIVI",
    "MINERALI_PCA",
    "MOTIVO_CORPO_ASSENTE",
    "VALORE_TRACCE",
    "DatiNonCoerentiError",
    "DatiPCAMinerali",
    "carica_dati_pca_minerali",
]


@dataclass
class DatiPCAMinerali:
    """Matrice alimenti × minerali per la PCA, senza valori mancanti."""

    valori: pd.DataFrame
    """Colonne ``codice_alimento``, ``nome_alimento``, ``categoria`` e una per minerale (mg per 100 g)."""
    esclusi: list[dict] = field(default_factory=list)
    """Una voce per valore problematico che esclude l'alimento: codice, nome, categoria, minerale, motivo, valore."""
    numero_alimenti_anagrafica: int = 0
    numero_alimenti_cotti: int = 0
    numero_tracce: dict[str, int] = field(default_factory=dict)
    """Per minerale, quanti alimenti utilizzati hanno tracce (valore ``VALORE_TRACCE``)."""

    @property
    def codici_esclusi(self) -> list[str]:
        return sorted({voce["codice_alimento"] for voce in self.esclusi})

    @property
    def minerali(self) -> list[str]:
        return [
            c for c in self.valori.columns
            if c not in ("codice_alimento", "nome_alimento", "categoria")
        ]


def _leggi(motore, minerali):
    with motore.connect() as connessione:
        if motore.dialect.name == "postgresql":
            connessione.execute(sa.text("SET TRANSACTION READ ONLY"))
        presenti = set(connessione.execute(QUERY_MINERALI, {"nomi": list(minerali)}).scalars())
        alimenti = connessione.execute(QUERY_ALIMENTI).all()
        con_corpo = set(connessione.execute(QUERY_CORPI).scalars())
        valori = connessione.execute(QUERY_VALORI, {"nomi": list(minerali)}).all()
        connessione.rollback()
    return presenti, alimenti, con_corpo, valori


def carica_dati_pca_minerali(motore=None, minerali=MINERALI_PCA) -> DatiPCAMinerali:
    """Legge i minerali di tutti gli alimenti non cotti; esclude chi ne ha anche uno mancante."""
    if motore is None:
        from app.core.database import engine as motore

    if isinstance(minerali, str):
        raise TypeError("minerali deve essere una sequenza di nomi, non una stringa.")
    minerali = tuple(minerali)
    if not minerali or len(set(minerali)) != len(minerali):
        raise ValueError("minerali deve contenere nomi non duplicati.")

    presenti, alimenti, con_corpo, righe_valori = _leggi(motore, minerali)

    assenti = [nome for nome in minerali if nome not in presenti]
    if assenti:
        raise DatiNonCoerentiError("Minerali assenti dalla tabella minerale: " + ", ".join(assenti))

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
    for codice, minerale, valore, valore_testuale in righe_valori:
        righe = per_alimento.setdefault(codice, {})
        if minerale in righe:
            raise DatiNonCoerentiError(
                f"Più righe del minerale '{minerale}' per l'alimento {codice}."
            )
        righe[minerale] = (valore, valore_testuale)

    righe_matrice = []
    esclusi = []
    tracce = dict.fromkeys(minerali, 0)
    for codice in non_cotti:
        nome, categoria = anagrafica[codice]
        voce_base = {"codice_alimento": codice, "nome_alimento": nome, "categoria": categoria}
        if codice not in con_corpo:
            esclusi.append({
                **voce_base, "minerale": None, "motivo": MOTIVO_CORPO_ASSENTE,
                "descrizione_motivo": DESCRIZIONE_MOTIVI[MOTIVO_CORPO_ASSENTE],
                "valore_originale": None,
            })
            continue
        riga = dict(voce_base)
        problemi = []
        tracce_alimento = []
        for minerale in minerali:
            if minerale not in per_alimento.get(codice, {}):
                numero, motivo, traccia, originale = None, MOTIVO_RIGA_ASSENTE, False, None
            else:
                valore, valore_testuale = per_alimento[codice][minerale]
                numero, motivo, traccia = _converti(valore, valore_testuale)
                originale = valore if valore is not None else valore_testuale
                originale = None if originale is None else str(originale)
            if motivo is None:
                riga[minerale] = numero
                if traccia:
                    tracce_alimento.append(minerale)
            else:
                problemi.append((minerale, motivo, originale))
        if problemi:
            esclusi.extend(
                {
                    **voce_base,
                    "minerale": minerale,
                    "motivo": motivo,
                    "descrizione_motivo": DESCRIZIONE_MOTIVI[motivo],
                    "valore_originale": originale,
                }
                for minerale, motivo, originale in problemi
            )
            continue
        for minerale in tracce_alimento:
            tracce[minerale] += 1
        righe_matrice.append(riga)

    colonne = ["codice_alimento", "nome_alimento", "categoria", *minerali]
    matrice = pd.DataFrame(righe_matrice, columns=colonne)
    matrice[list(minerali)] = matrice[list(minerali)].astype(float)
    return DatiPCAMinerali(
        valori=matrice,
        esclusi=esclusi,
        numero_alimenti_anagrafica=len(alimenti),
        numero_alimenti_cotti=len(alimenti) - len(non_cotti),
        numero_tracce=tracce,
    )
