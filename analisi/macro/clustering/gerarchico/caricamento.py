"""Lettura in sola lettura dei macronutrienti degli alimenti dal database.

Regole applicate (motivate in docs/analisi_macronutrienti/clustering_gerarchico/01_obiettivo_e_dati.md):
- si usano solo gli alimenti non cotti (``cottura_alimento.stato_cottura = false``);
  se un alimento non ha la riga di cottura l'esecuzione si blocca;
- si escludono gli alimenti delle categorie in ``CATEGORIE_ESCLUSE``; se una
  categoria indicata non esiste nell'anagrafica l'esecuzione si blocca;
- i valori sono quelli per 100 g di parte edibile;
- le tracce (``valore`` assente e ``valore_testuale = 'tr'``) valgono ``VALORE_TRACCE``;
- un alimento con un valore mancante, non numerico o non finito, o senza la riga
  di un nutriente, è escluso e registrato con il motivo.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

import pandas as pd
import sqlalchemy as sa


MACRONUTRIENTI = (
    "Proteine (g)",
    "Lipidi (g)",
    "Carboidrati disponibili (g)",
)
CATEGORIE_ESCLUSE = ("Bevande alcoliche",)
VALORE_TRACCE = 0.0001
TESTO_TRACCE = "tr"

MOTIVO_RIGA_ASSENTE = "riga_nutriente_assente"
MOTIVO_VALORE_MANCANTE = "valore_mancante"
MOTIVO_VALORE_NON_FINITO = "valore_non_finito"
MOTIVO_VALORE_NEGATIVO = "valore_negativo"

DESCRIZIONE_MOTIVI = {
    MOTIVO_RIGA_ASSENTE: "Nel database non esiste la riga del nutriente per l'alimento.",
    MOTIVO_VALORE_MANCANTE: "La riga esiste ma non contiene un valore numerico né tracce.",
    MOTIVO_VALORE_NON_FINITO: "Il valore numerico non è finito.",
    MOTIVO_VALORE_NEGATIVO: "Il valore è negativo, impossibile per un contenuto in grammi.",
}

QUERY_NUTRIENTI = sa.text(
    "SELECT nome_macronutriente FROM macronutriente "
    "WHERE nome_macronutriente IN :nomi"
).bindparams(sa.bindparam("nomi", expanding=True))

QUERY_ALIMENTI = sa.text(
    "SELECT a.codice_alimento, a.nome_alimento, a.categoria, k.stato_cottura "
    "FROM anagrafica_alimenti a "
    "LEFT JOIN cottura_alimento k ON k.codice_alimento = a.codice_alimento"
)

QUERY_VALORI = sa.text(
    "SELECT c.codice_alimento, m.nome_macronutriente, v.valore, v.valore_testuale "
    "FROM valore_macronutriente v "
    "JOIN corponutriente c ON c.id = v.id_corponutriente "
    "JOIN macronutriente m ON m.id = v.id_macronutriente "
    "WHERE m.nome_macronutriente IN :nomi"
).bindparams(sa.bindparam("nomi", expanding=True))


class DatiNonCoerentiError(ValueError):
    """Il database non rispetta un presupposto dell'analisi: l'esecuzione si blocca."""


@dataclass
class DatiMacronutrienti:
    """Matrice alimenti × macronutrienti pronta per il clustering e relativo resoconto."""

    valori: pd.DataFrame
    """Colonne ``codice_alimento``, ``nome_alimento`` e una per macronutriente."""
    esclusi: list[dict] = field(default_factory=list)
    """Una voce per valore problematico: codice, nome, nutriente, motivo, valore."""
    numero_alimenti_anagrafica: int = 0
    numero_alimenti_cotti: int = 0
    numero_tracce: dict[str, int] = field(default_factory=dict)
    esclusi_per_categoria: dict[str, int] = field(default_factory=dict)
    """Alimenti non cotti esclusi per scelta di categoria (non sono errori di dati)."""

    @property
    def codici_esclusi(self) -> list[str]:
        return sorted({voce["codice_alimento"] for voce in self.esclusi})


def _leggi(motore, nutrienti):
    with motore.connect() as connessione:
        if motore.dialect.name == "postgresql":
            connessione.execute(sa.text("SET TRANSACTION READ ONLY"))
        presenti = set(
            connessione.execute(QUERY_NUTRIENTI, {"nomi": list(nutrienti)}).scalars()
        )
        alimenti = connessione.execute(QUERY_ALIMENTI).all()
        valori = connessione.execute(QUERY_VALORI, {"nomi": list(nutrienti)}).all()
        connessione.rollback()
    return presenti, alimenti, valori


def _converti(valore, valore_testuale):
    """Restituisce (valore numerico, motivo di esclusione, è traccia)."""
    if valore is None:
        testo = (valore_testuale or "").strip().lower()
        if testo == TESTO_TRACCE:
            return VALORE_TRACCE, None, True
        return None, MOTIVO_VALORE_MANCANTE, False
    numero = float(valore)
    if not math.isfinite(numero):
        return None, MOTIVO_VALORE_NON_FINITO, False
    if numero < 0:
        return None, MOTIVO_VALORE_NEGATIVO, False
    return numero, None, False


def carica_macronutrienti(
    motore=None, nutrienti=MACRONUTRIENTI, categorie_escluse=CATEGORIE_ESCLUSE,
) -> DatiMacronutrienti:
    """Legge i macronutrienti degli alimenti non cotti e non esclusi per categoria."""
    if motore is None:
        from app.core.database import engine as motore

    nutrienti = tuple(nutrienti)
    if not nutrienti or len(set(nutrienti)) != len(nutrienti):
        raise ValueError("nutrienti deve contenere nomi non duplicati.")
    if isinstance(categorie_escluse, str):
        raise TypeError("categorie_escluse deve essere una sequenza di nomi, non una stringa.")
    categorie_escluse = tuple(categorie_escluse)

    presenti, alimenti, righe_valori = _leggi(motore, nutrienti)

    assenti = [nome for nome in nutrienti if nome not in presenti]
    if assenti:
        raise DatiNonCoerentiError(
            "Macronutrienti assenti dalla tabella macronutriente: " + ", ".join(assenti)
        )

    senza_cottura = sorted(codice for codice, _, _, stato in alimenti if stato is None)
    if senza_cottura:
        raise DatiNonCoerentiError(
            f"{len(senza_cottura)} alimenti senza riga in cottura_alimento: "
            + ", ".join(senza_cottura[:20])
            + (" ..." if len(senza_cottura) > 20 else "")
        )

    categorie_presenti = {categoria for _, _, categoria, _ in alimenti}
    categorie_inesistenti = [c for c in categorie_escluse if c not in categorie_presenti]
    if categorie_inesistenti:
        raise DatiNonCoerentiError(
            "Categorie da escludere assenti dall'anagrafica: " + ", ".join(categorie_inesistenti)
        )

    nomi = {codice: nome for codice, nome, _, _ in alimenti}
    non_cotti = [(codice, categoria) for codice, _, categoria, stato in alimenti if not stato]
    esclusi_per_categoria = {
        categoria: sum(1 for _, c in non_cotti if c == categoria)
        for categoria in categorie_escluse
    }
    crudi = sorted(codice for codice, categoria in non_cotti if categoria not in categorie_escluse)

    per_alimento: dict[str, dict[str, tuple]] = {}
    for codice, nutriente, valore, valore_testuale in righe_valori:
        righe = per_alimento.setdefault(codice, {})
        if nutriente in righe:
            raise DatiNonCoerentiError(
                f"Più righe del nutriente '{nutriente}' per l'alimento {codice}."
            )
        righe[nutriente] = (valore, valore_testuale)

    righe_matrice = []
    esclusi = []
    tracce = dict.fromkeys(nutrienti, 0)
    for codice in crudi:
        riga = {"codice_alimento": codice, "nome_alimento": nomi[codice]}
        problemi = []
        tracce_alimento = []
        for nutriente in nutrienti:
            if nutriente not in per_alimento.get(codice, {}):
                problemi.append((nutriente, MOTIVO_RIGA_ASSENTE, None))
                continue
            valore, valore_testuale = per_alimento[codice][nutriente]
            numero, motivo, traccia = _converti(valore, valore_testuale)
            if motivo is not None:
                originale = valore if valore is not None else valore_testuale
                problemi.append((nutriente, motivo, None if originale is None else str(originale)))
                continue
            riga[nutriente] = numero
            if traccia:
                tracce_alimento.append(nutriente)
        if problemi:
            esclusi.extend(
                {
                    "codice_alimento": codice,
                    "nome_alimento": nomi[codice],
                    "nutriente": nutriente,
                    "motivo": motivo,
                    "descrizione_motivo": DESCRIZIONE_MOTIVI[motivo],
                    "valore_originale": originale,
                }
                for nutriente, motivo, originale in problemi
            )
            continue
        for nutriente in tracce_alimento:
            tracce[nutriente] += 1
        righe_matrice.append(riga)

    colonne = ["codice_alimento", "nome_alimento", *nutrienti]
    matrice = pd.DataFrame(righe_matrice, columns=colonne)
    matrice[list(nutrienti)] = matrice[list(nutrienti)].astype(float)
    return DatiMacronutrienti(
        valori=matrice,
        esclusi=esclusi,
        numero_alimenti_anagrafica=len(alimenti),
        numero_alimenti_cotti=len(alimenti) - len(non_cotti),
        numero_tracce=tracce,
        esclusi_per_categoria=esclusi_per_categoria,
    )
