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

Conta l'intensità di un valore, non il segno: le celle sono colorate in fasce
del valore assoluto, con un solo colore che si scurisce verso ±1 (fascia più
alta anche in grassetto) e nessun colore per i valori piccoli.

- Correlazioni: soglie fisse 0,3 / 0,5 / 0,7.
- Loadings: la somma dei quadrati di una colonna è 1, quindi la scala dipende
  dal numero p di variabili. Le soglie sono 1, 1,5 e 2 volte il valore di
  riferimento 1/√p (il loading che avrebbero tutte le variabili se pesassero
  allo stesso modo), limitate a 0,95.
"""

from __future__ import annotations

import math
from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter


PREFISSO_LOADING = "loading "
PREFISSO_CORRELAZIONE = "correlazione "

FONT_TITOLO = Font(bold=True, size=14)
FONT_INTESTAZIONE = Font(bold=True)
FONT_VARIANZA = Font(italic=True)
RIEMPIMENTO_INTESTAZIONE = PatternFill("solid", fgColor="D9E2EC")
# Fasce dal valore assoluto più basso al più alto: riempimento e carattere.
STILI_FASCE = (
    (PatternFill("solid", fgColor="DDEBF7", bgColor="DDEBF7"), Font(color="000000")),
    (PatternFill("solid", fgColor="9DC3E6", bgColor="9DC3E6"), Font(color="000000")),
    (PatternFill("solid", fgColor="2F75B5", bgColor="2F75B5"), Font(bold=True, color="FFFFFF")),
)
SOGLIE_CORRELAZIONI = (0.3, 0.5, 0.7)
MOLTIPLICATORI_LOADINGS = (1.0, 1.5, 2.0)
SOGLIA_MASSIMA = 0.95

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

RIGA_INTESTAZIONE = 6
RIGA_VARIANZA = 7
PRIMA_RIGA_VALORI = 8


def soglie_loadings(numero_variabili: int) -> tuple[float, ...]:
    """Soglie delle fasce dei loadings: multipli di 1/√p, limitati a ``SOGLIA_MASSIMA``."""
    riferimento = 1 / math.sqrt(numero_variabili)
    return tuple(min(m * riferimento, SOGLIA_MASSIMA) for m in MOLTIPLICATORI_LOADINGS)


def _numero(valore: float) -> str:
    return f"{valore:.2f}".replace(".", ",")


def nota_fasce(soglie, riferimento=None) -> str:
    a, b, c = (_numero(v) for v in soglie)
    testo = (
        f"Colori sul valore assoluto: sotto {a} nessun colore; da {a} a {b} chiaro; "
        f"da {b} a {c} medio; da {c} in su scuro e in grassetto."
    )
    if riferimento is not None:
        testo += f" Riferimento 1/√p = {_numero(riferimento)} (pesi tutti uguali)."
    return testo


def _colora_fasce(foglio, intervallo: str, cella_iniziale: str, soglie) -> None:
    """Regole di formattazione condizionale su ABS(), dalla fascia più alta alla più bassa."""
    for soglia, (riempimento, carattere) in sorted(zip(soglie, STILI_FASCE), key=lambda v: -v[0]):
        foglio.conditional_formatting.add(
            intervallo,
            FormulaRule(
                formula=[f"ABS({cella_iniziale})>={soglia:.6f}"],
                fill=riempimento, font=carattere, stopIfTrue=True,
            ),
        )


def _variabili(componenti: pd.DataFrame, prefisso: str) -> list[str]:
    return [c[len(prefisso):] for c in componenti.columns if c.startswith(prefisso)]


def _foglio_matrice(libro, nome, componenti, prefisso, titolo, note, soglie):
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
    _colora_fasce(
        foglio, f"B{PRIMA_RIGA_VALORI}:{ultima_colonna}{ultima_riga}", f"B{PRIMA_RIGA_VALORI}", soglie,
    )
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
    numero_variabili = len(_variabili(componenti, PREFISSO_LOADING))
    soglie = soglie_loadings(numero_variabili)
    libro = Workbook()
    libro.remove(libro.active)
    _foglio_matrice(
        libro, "Loadings", componenti, PREFISSO_LOADING, f"{titolo} — loadings",
        [nota_dati, NOTA_LOADINGS, NOTA_SEGNO, nota_fasce(soglie, 1 / math.sqrt(numero_variabili))],
        soglie,
    )
    if _variabili(componenti, PREFISSO_CORRELAZIONE):
        _foglio_matrice(
            libro, "Correlazioni", componenti, PREFISSO_CORRELAZIONE,
            f"{titolo} — correlazioni variabile–componente",
            [nota_dati, NOTA_CORRELAZIONI, NOTA_SEGNO, nota_fasce(SOGLIE_CORRELAZIONI)],
            SOGLIE_CORRELAZIONI,
        )
    _foglio_varianza(libro, componenti)
    percorso = Path(percorso)
    percorso.parent.mkdir(parents=True, exist_ok=True)
    libro.save(percorso)
    return libro.sheetnames
