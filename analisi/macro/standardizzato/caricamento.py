"""Dati dei macronutrienti standardizzati, condivisi da PCA, k-means, gerarchico e confronto.

Gli alimenti e i valori sono quelli di ``carica_macronutrienti`` (stesse regole
del clustering non standardizzato: non cotti, senza bevande alcoliche, tracce =
0.0001, alimenti con un valore problematico esclusi). In più si legge la
categoria di ogni alimento, per i grafici e gli Excel.

La standardizzazione è ``standardizza`` della PCA dei minerali, la stessa di
minerali, aminoacidi e vitamine: (x − media) / deviazione standard con
denominatore n − 1. PCA e clustering lavorano sugli stessi valori standardizzati.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd
import sqlalchemy as sa

from analisi.macro.clustering.gerarchico.caricamento import (
    CATEGORIE_ESCLUSE,
    DESCRIZIONE_MOTIVI,
    MACRONUTRIENTI,
    VALORE_TRACCE,
    DatiMacronutrienti,
    DatiNonCoerentiError,
    carica_macronutrienti,
)
from analisi.minerali.pca.calcolo import standardizza


RADICE_PROGETTO = Path(__file__).resolve().parents[3]
CARTELLA_BASE_OUTPUT = RADICE_PROGETTO / "data" / "analysis" / "macronutrienti" / "standardizzato"
"""Cartella dei risultati standardizzati, separata da quelli in grammi di ``data/analysis/macronutrienti``."""

UNITA = "g per 100 g di parte edibile"
METODO_STANDARDIZZAZIONE = "(x − media) / deviazione standard con denominatore n − 1"
CAMPO_ESCLUSIONI = "nutriente"

QUERY_CATEGORIE = sa.text("SELECT codice_alimento, categoria FROM anagrafica_alimenti")

__all__ = [
    "CAMPO_ESCLUSIONI",
    "CARTELLA_BASE_OUTPUT",
    "CATEGORIE_ESCLUSE",
    "DESCRIZIONE_MOTIVI",
    "MACRONUTRIENTI",
    "METODO_STANDARDIZZAZIONE",
    "UNITA",
    "VALORE_TRACCE",
    "DatiMacroStandardizzati",
    "carica_macro_standardizzati",
    "etichetta_z",
    "standardizza_dati",
]


def etichetta_z(nutriente: str) -> str:
    """"Proteine (g)" → "Proteine (z)": nome della colonna standardizzata."""
    return nutriente[: -len(" (g)")] + " (z)" if nutriente.endswith(" (g)") else f"{nutriente} (z)"


def etichetta_grammi(nutriente: str) -> str:
    """"Proteine (g)" → "Proteine (g/100 g)"."""
    return nutriente.replace(" (g)", " (g/100 g)")


@dataclass
class DatiMacroStandardizzati:
    """Alimenti con valori originali (g per 100 g), categoria e valori standardizzati."""

    originali: DatiMacronutrienti
    """Dati del caricamento non standardizzato: valori in grammi, esclusioni, conteggi."""
    categorie: list[str]
    """Categoria di ogni alimento, nell'ordine di ``originali.valori``."""
    standardizzati: np.ndarray
    medie: np.ndarray
    deviazioni_standard: np.ndarray
    valori: pd.DataFrame = field(init=False)
    """Colonne ``codice_alimento``, ``nome_alimento``, ``categoria`` e i nutrienti in grammi."""

    def __post_init__(self):
        valori = self.originali.valori.copy()
        valori.insert(2, "categoria", list(self.categorie))
        self.valori = valori

    @property
    def variabili(self) -> list[str]:
        return [c for c in self.originali.valori.columns if c not in ("codice_alimento", "nome_alimento")]

    @property
    def variabili_z(self) -> list[str]:
        return [etichetta_z(v) for v in self.variabili]

    @property
    def codici(self) -> list[str]:
        return self.valori["codice_alimento"].astype(str).tolist()

    @property
    def nomi(self) -> list[str]:
        return self.valori["nome_alimento"].tolist()

    @property
    def valori_originali(self) -> np.ndarray:
        return self.valori[self.variabili].to_numpy(dtype=float)

    @property
    def esclusi(self) -> list[dict]:
        return self.originali.esclusi

    @property
    def codici_esclusi(self) -> list[str]:
        return self.originali.codici_esclusi

    @property
    def numero_tracce(self) -> dict[str, int]:
        return self.originali.numero_tracce

    def come_dati_z(self) -> DatiMacronutrienti:
        """Gli stessi alimenti come ``DatiMacronutrienti`` con le colonne standardizzate.

        Le colonne dei nutrienti si chiamano "Proteine (z)" ecc.: le funzioni del
        clustering non standardizzato (partizioni, verifiche, confronto,
        abbinamenti) lavorano così sui valori standardizzati senza modifiche.
        """
        valori = self.originali.valori[["codice_alimento", "nome_alimento"]].copy()
        for j, etichetta in enumerate(self.variabili_z):
            valori[etichetta] = self.standardizzati[:, j]
        return DatiMacronutrienti(
            valori=valori,
            esclusi=self.originali.esclusi,
            numero_alimenti_anagrafica=self.originali.numero_alimenti_anagrafica,
            numero_alimenti_cotti=self.originali.numero_alimenti_cotti,
            numero_tracce=self.originali.numero_tracce,
            esclusi_per_categoria=self.originali.esclusi_per_categoria,
        )

    def tabella_valori(self) -> pd.DataFrame:
        """Per alimento codice, nome, categoria, valori in grammi e valori standardizzati."""
        tabella = self.valori.copy()
        for j, etichetta in enumerate(self.variabili):
            tabella[f"z {etichetta}"] = self.standardizzati[:, j]
        return tabella


def standardizza_dati(originali: DatiMacronutrienti, categorie: dict[str, str]) -> DatiMacroStandardizzati:
    """Aggiunge le categorie e standardizza i nutrienti di ``originali``.

    Solleva DatiNonCoerentiError se un alimento non ha la categoria.
    """
    codici = originali.valori["codice_alimento"].astype(str).tolist()
    senza_categoria = [c for c in codici if not categorie.get(c)]
    if senza_categoria:
        raise DatiNonCoerentiError(
            f"{len(senza_categoria)} alimenti senza categoria: " + ", ".join(senza_categoria[:20])
        )
    variabili = [c for c in originali.valori.columns if c not in ("codice_alimento", "nome_alimento")]
    standardizzati, medie, deviazioni = standardizza(originali.valori[variabili].to_numpy(dtype=float))
    return DatiMacroStandardizzati(
        originali=originali,
        categorie=[categorie[c] for c in codici],
        standardizzati=standardizzati,
        medie=medie,
        deviazioni_standard=deviazioni,
    )


def _leggi_categorie(motore) -> dict[str, str]:
    with motore.connect() as connessione:
        if motore.dialect.name == "postgresql":
            connessione.execute(sa.text("SET TRANSACTION READ ONLY"))
        righe = connessione.execute(QUERY_CATEGORIE).all()
        connessione.rollback()
    return {str(codice): categoria for codice, categoria in righe}


def carica_macro_standardizzati(motore=None) -> DatiMacroStandardizzati:
    """Legge (in sola lettura) i macronutrienti del clustering e li standardizza."""
    if motore is None:
        from app.core.database import engine as motore

    originali = carica_macronutrienti(motore)
    return standardizza_dati(originali, _leggi_categorie(motore))
