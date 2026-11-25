"""Excel dei loadings di una PCA, per confrontare le componenti tra loro.

Parte dalla stessa tabella scritta in ``componenti.csv`` (una riga per
componente, colonne ``loading <variabile>`` ed eventualmente
``correlazione <variabile>``) e la ruota: nei fogli una riga per variabile e
una colonna per componente, così si leggono in verticale i pesi di ogni PC.

Fogli:

- "Loadings": loadings (componenti degli autovettori), con la percentuale di
  varianza spiegata sotto il nome di ogni componente;
- "Correlazioni": correlazioni variabile–componente, solo se presenti nella tabella;
- "Varianza": varianza spiegata, percentuale e percentuale cumulata.

I valori di loadings e correlazioni sono tra −1 e 1: una scala di colori fissa
(rosso −1, bianco 0, blu +1) rende confrontabili i colori tra componenti.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.formatting.rule import ColorScaleRule
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter


PREFISSO_LOADING = "loading "
PREFISSO_CORRELAZIONE = "correlazione "

FONT_TITOLO = Font(bold=True, size=14)
FONT_INTESTAZIONE = Font(bold=True)
FONT_VARIANZA = Font(italic=True)
RIEMPIMENTO_INTESTAZIONE = PatternFill("solid", fgColor="D9E2EC")
SCALA_COLORI = ColorScaleRule(
    start_type="num", start_value=-1, start_color="F8696B",
    mid_type="num", mid_value=0, mid_color="FFFFFF",
    end_type="num", end_value=1, end_color="5A8AC6",
)

NOTA_STANDARDIZZATI = "PCA su dati standardizzati: ogni variabile ha media 0 e deviazione standard 1."
NOTA_SEGNO = (
    "Il segno di una componente è arbitrario: conta il segno relativo tra le variabili "
    "della stessa componente."
)
NOTA_LOADINGS = (
    "Loadings: coefficienti della variabile nell'autovettore della componente; "
    "la somma dei quadrati di ogni colonna è 1."
)
NOTA_CORRELAZIONI = (
    "Correlazioni tra la variabile e il punteggio della componente; la somma dei quadrati "
    "di ogni riga su tutte le componenti è 1."
)

RIGA_INTESTAZIONE = 5
RIGA_VARIANZA = 6
PRIMA_RIGA_VALORI = 7


def _variabili(componenti: pd.DataFrame, prefisso: str) -> list[str]:
    return [c[len(prefisso):] for c in componenti.columns if c.startswith(prefisso)]


def _foglio_matrice(libro, nome, componenti, prefisso, titolo, note):
    """Una riga per variabile, una colonna per componente; restituisce il foglio."""
    foglio = libro.create_sheet(nome)
    foglio["A1"] = titolo
    foglio["A1"].font = FONT_TITOLO
    for i, nota in enumerate(note, start=2):
        foglio.cell(i, 1, nota)

    nomi_pc = componenti["componente"].astype(str).tolist()
    for titolo_colonna, colonna in zip(["Variabile", *nomi_pc], range(1, len(nomi_pc) + 2)):
        cella = foglio.cell(RIGA_INTESTAZIONE, colonna, titolo_colonna)
        cella.font = FONT_INTESTAZIONE
        cella.fill = RIEMPIMENTO_INTESTAZIONE

    foglio.cell(RIGA_VARIANZA, 1, "% varianza spiegata").font = FONT_VARIANZA
    for j, percentuale in enumerate(componenti["percentuale_varianza_spiegata"], start=2):
        cella = foglio.cell(RIGA_VARIANZA, j, float(percentuale) / 100)
        cella.number_format = "0.0%"
        cella.font = FONT_VARIANZA

    variabili = _variabili(componenti, prefisso)
    for i, variabile in enumerate(variabili):
        riga = PRIMA_RIGA_VALORI + i
        foglio.cell(riga, 1, variabile)
        for j, valore in enumerate(componenti[prefisso + variabile], start=2):
            foglio.cell(riga, j, float(valore)).number_format = "0.000"

    ultima_riga = PRIMA_RIGA_VALORI + len(variabili) - 1
    ultima_colonna = get_column_letter(len(nomi_pc) + 1)
    foglio.conditional_formatting.add(f"B{PRIMA_RIGA_VALORI}:{ultima_colonna}{ultima_riga}", SCALA_COLORI)
    foglio.freeze_panes = f"B{PRIMA_RIGA_VALORI}"
    foglio.column_dimensions["A"].width = max(20, max(len(v) for v in variabili) + 2)
    for j in range(2, len(nomi_pc) + 2):
        foglio.column_dimensions[get_column_letter(j)].width = 10
    return foglio


def _foglio_varianza(libro, componenti):
    foglio = libro.create_sheet("Varianza")
    titoli = ["Componente", "Varianza spiegata", "% varianza spiegata", "% varianza cumulata"]
    for colonna, titolo in enumerate(titoli, start=1):
        cella = foglio.cell(1, colonna, titolo)
        cella.font = FONT_INTESTAZIONE
        cella.fill = RIEMPIMENTO_INTESTAZIONE
    for riga, voce in enumerate(componenti.itertuples(index=False), start=2):
        foglio.cell(riga, 1, str(voce.componente))
        foglio.cell(riga, 2, float(voce.varianza_spiegata)).number_format = "0.000"
        foglio.cell(riga, 3, float(voce.percentuale_varianza_spiegata) / 100).number_format = "0.0%"
        foglio.cell(riga, 4, float(voce.percentuale_varianza_cumulata) / 100).number_format = "0.0%"
    foglio.freeze_panes = "A2"
    for colonna, larghezza in zip("ABCD", (13, 18, 20, 20)):
        foglio.column_dimensions[colonna].width = larghezza


def scrivi_excel_loadings(componenti: pd.DataFrame, percorso, *, titolo: str, nota_dati: str) -> list[str]:
    """Scrive l'Excel dei loadings a partire dalla tabella di ``componenti.csv``.

    ``nota_dati`` descrive su quali dati è calcolata la PCA (standardizzati o no).
    Restituisce i nomi dei fogli scritti.
    """
    if not _variabili(componenti, PREFISSO_LOADING):
        raise ValueError("La tabella delle componenti non contiene colonne 'loading <variabile>'.")
    libro = Workbook()
    libro.remove(libro.active)
    _foglio_matrice(
        libro, "Loadings", componenti, PREFISSO_LOADING,
        f"{titolo} — loadings", [nota_dati, NOTA_LOADINGS, NOTA_SEGNO],
    )
    if _variabili(componenti, PREFISSO_CORRELAZIONE):
        _foglio_matrice(
            libro, "Correlazioni", componenti, PREFISSO_CORRELAZIONE,
            f"{titolo} — correlazioni variabile–componente", [nota_dati, NOTA_CORRELAZIONI, NOTA_SEGNO],
        )
    _foglio_varianza(libro, componenti)
    percorso = Path(percorso)
    percorso.parent.mkdir(parents=True, exist_ok=True)
    libro.save(percorso)
    return libro.sheetnames
