"""Foglio di una partizione negli Excel standardizzati (gerarchico e k-means).

Stessa impostazione dell'Excel standardizzato dei minerali:

- l'elenco degli alimenti riporta categoria, valori standardizzati (z) usati nel
  clustering e, a destra, i valori in g per 100 g;
- il riepilogo per cluster riporta numerosità, centroide e varianze sui valori
  standardizzati (varianze di popolazione, divisore n_k, coerenti con W), poi le
  medie in grammi per leggere i cluster nelle unità del CREA.
"""

from __future__ import annotations

import numpy as np
from openpyxl.utils import get_column_letter

from analisi.macro.clustering.gerarchico.calcolo import calcola_dispersione_cluster
from analisi.macro.clustering.gerarchico.excel_cluster import (
    _cella_cluster,
    _intestazione,
    _larghezze,
)
from analisi.macro.standardizzato.caricamento import DatiMacroStandardizzati


NOTA_DISPERSIONE = (
    "Medie e varianze sui valori standardizzati (z) usati nel clustering; varianze di popolazione "
    "(divisore n_k) intorno al centroide; la varianza totale intragruppo è la somma delle varianze "
    "e W = Σ (n_k / n) · varianza totale. A destra le medie in g per 100 g."
)


def breve(nutriente: str) -> str:
    """"Proteine (g)" → "Proteine": l'unità è nelle intestazioni."""
    return nutriente.replace(" (g)", "")


def titoli_riepilogo_cluster(variabili) -> list[str]:
    nomi = [breve(v) for v in variabili]
    return [
        "Cluster", "Alimenti",
        *[f"Media z {n}" for n in nomi],
        *[f"Varianza z {n}" for n in nomi],
        "Varianza totale intragruppo (z)",
        "Deviazione standard totale intragruppo (z)",
        *[f"Media {n} (g/100 g)" for n in nomi],
        "Origine",
    ]


def _scrivi_riga_riepilogo(foglio, riga, colonna, numero, z_cluster, grammi_cluster, origine):
    dispersione = calcola_dispersione_cluster(z_cluster)
    _cella_cluster(foglio.cell(riga, colonna), numero)
    foglio.cell(riga, colonna + 1, len(z_cluster))
    numeri = [
        *[float(v) for v in np.mean(z_cluster, axis=0)],
        *dispersione["varianze"],
        dispersione["varianza_totale"],
        dispersione["deviazione_standard_totale"],
        *[float(v) for v in np.mean(grammi_cluster, axis=0)],
    ]
    for j, valore in enumerate(numeri):
        foglio.cell(riga, colonna + 2 + j, valore).number_format = "0.00"
    foglio.cell(riga, colonna + 2 + len(numeri), origine)


def scrivi_partizione(foglio, composizione, origini, dati: DatiMacroStandardizzati, *, larghezza_origine=42):
    """Scrive dalla riga 5 l'elenco degli alimenti per cluster e, a destra, il riepilogo per cluster.

    ``composizione`` è una lista di cluster (codici), ``origini`` il testo
    "Origine" di ogni cluster. Le righe 1–3 restano al chiamante.
    """
    variabili = dati.variabili
    numero_variabili = len(variabili)
    codici = dati.codici
    posizione = {codice: i for i, codice in enumerate(codici)}
    nomi = dict(zip(codici, dati.nomi))
    categorie = dict(zip(codici, dati.categorie))
    standardizzati = dati.standardizzati
    grammi = dati.valori_originali

    titoli = [
        "Cluster", "Codice", "Nome alimento", "Categoria",
        *[f"z {breve(v)}" for v in variabili],
        *[f"{breve(v)} (g/100 g)" for v in variabili],
    ]
    _intestazione(foglio, 5, 1, titoli)
    riga = 6
    for numero, cluster in enumerate(composizione, start=1):
        for codice in sorted(cluster, key=lambda c: nomi[c]):
            i = posizione[codice]
            _cella_cluster(foglio.cell(riga, 1), numero)
            foglio.cell(riga, 2, codice)
            foglio.cell(riga, 3, nomi[codice])
            foglio.cell(riga, 4, categorie[codice])
            for j, valore in enumerate([*standardizzati[i], *grammi[i]]):
                foglio.cell(riga, 5 + j, float(valore)).number_format = "0.00"
            riga += 1

    inizio = 5 + 2 * numero_variabili + 1
    foglio.cell(4, inizio, NOTA_DISPERSIONE)
    _intestazione(foglio, 5, inizio, titoli_riepilogo_cluster(variabili))
    for numero, (cluster, origine) in enumerate(zip(composizione, origini), start=1):
        indici = [posizione[c] for c in cluster]
        _scrivi_riga_riepilogo(
            foglio, 5 + numero, inizio, numero, standardizzati[indici], grammi[indici], origine,
        )

    foglio.freeze_panes = "A6"
    larghezze = {"A": 9, "B": 9, "C": 48, "D": 28}
    larghezze.update({get_column_letter(5 + j): 14 for j in range(2 * numero_variabili)})
    numerici = 3 * numero_variabili + 2
    larghezze.update({get_column_letter(inizio): 9, get_column_letter(inizio + 1): 9})
    larghezze.update({get_column_letter(inizio + 2 + j): 18 for j in range(numerici)})
    larghezze[get_column_letter(inizio + 2 + numerici)] = larghezza_origine
    _larghezze(foglio, larghezze)
