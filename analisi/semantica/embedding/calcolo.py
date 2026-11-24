"""Testo da embeddare, impronta per il riuso, normalizzazione e controlli dei vettori.

Le scelte sono descritte in docs/analisi_semantica/embedding/02_metodo.md.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Sequence

import numpy as np
import pandas as pd


TEMPLATE_TESTO = "Alimento: {nome}. Sapore: {descrizione}"


class EmbeddingNonValidoError(ValueError):
    """Vettori restituiti dal modello non utilizzabili (vuoti, non finiti, dimensioni diverse)."""


def costruisci_testo(nome: str, descrizione: str, template: str = TEMPLATE_TESTO) -> str:
    """Unisce nome e descrizione con il template, senza istruzioni aggiuntive per il modello."""
    return template.format(nome=nome, descrizione=descrizione)


def impronta(testo: str, modello: str, digest: str) -> str:
    """Identifica un embedding: cambia se cambiano il testo, il modello o la sua versione (digest)."""
    contenuto = json.dumps(
        {"testo": testo, "modello": modello, "digest": digest},
        ensure_ascii=False, sort_keys=True,
    )
    return hashlib.sha256(contenuto.encode("utf-8")).hexdigest()


def normalizza_l2(vettori: Sequence[Sequence[float]]) -> np.ndarray:
    """Converte in matrice float64 e porta ogni vettore a norma 1.

    Rifiuta liste vuote, dimensioni diverse, valori non finiti e vettori nulli,
    invece di produrre vettori silenziosamente sbagliati.
    """
    if len(vettori) == 0:
        raise EmbeddingNonValidoError("Nessun vettore da normalizzare.")
    dimensioni = {len(v) for v in vettori}
    if len(dimensioni) != 1 or 0 in dimensioni:
        raise EmbeddingNonValidoError(
            f"Dimensioni degli embedding non coerenti: {sorted(dimensioni)}."
        )
    matrice = np.asarray(vettori, dtype=float)
    if not np.isfinite(matrice).all():
        raise EmbeddingNonValidoError("Embedding con valori non finiti.")
    norme = np.linalg.norm(matrice, axis=1)
    if (norme == 0).any():
        raise EmbeddingNonValidoError("Embedding con norma zero.")
    return matrice / norme[:, None]


def pianifica(valide: pd.DataFrame, precedente: pd.DataFrame | None, modello: str, digest: str):
    """Aggiunge testo e impronta alle chiavi e decide quali riusare dal parquet precedente.

    Restituisce ``(tabella, riusati)``: ``tabella`` ha le colonne ``testo_embedding``
    e ``impronta``; ``riusati`` associa l'impronta al vettore già calcolato. Si
    riusa solo a parità esatta di impronta (stesso testo, modello e digest).
    """
    tabella = valide.copy()
    tabella["testo_embedding"] = [
        costruisci_testo(nome, descrizione)
        for nome, descrizione in zip(tabella["nome"], tabella["descrizione"])
    ]
    tabella["impronta"] = [impronta(t, modello, digest) for t in tabella["testo_embedding"]]

    riusati: dict[str, np.ndarray] = {}
    if precedente is not None and len(precedente):
        disponibili = dict(zip(precedente["impronta"], precedente["embedding"]))
        for chiave in tabella["impronta"]:
            if chiave in disponibili:
                riusati[chiave] = np.asarray(disponibili[chiave], dtype=float)
    return tabella, riusati
