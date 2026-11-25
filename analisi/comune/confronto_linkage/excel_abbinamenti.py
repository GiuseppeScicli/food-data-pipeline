"""Excel di sola visualizzazione dei cluster abbinati tra complete e ward, uno accanto all'altro.

Stessa struttura dell'Excel degli abbinamenti del confronto dei macronutrienti,
per le variabili di un'analisi standardizzata (minerali, aminoacidi). Fogli:

- "Riepilogo abbinamenti": una riga per coppia abbinata (assegnazione
  ungherese) con numerosità, alimenti in comune, Jaccard, segnale di
  abbinamento debole e medie dei due cluster nelle unità originali;
- "K=2" … "K=65": un blocco per coppia, complete a sinistra e ward a destra.
  Prima gli alimenti in comune (stesso alimento sulla stessa riga), poi quelli
  solo complete e solo ward; la colonna "Stato" li distingue.

I valori sono quelli originali (tracce = 0,0001), non standardizzati, per
leggere i cluster nelle unità del CREA: l'unità e le etichette delle colonne le
sceglie il chiamante. Numeri e colori dei cluster sono quelli degli Excel dei
due metodi.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from analisi.macro.clustering.confronto_kmeans_vs_gerarchico.calcolo import SOGLIA_JACCARD_DEBOLE
from analisi.macro.clustering.confronto_kmeans_vs_gerarchico.excel_abbinamenti import (
    NOTA_FILE,
    RIEMPIMENTO_DEBOLE,
    TESTO_DEBOLE,
)
from analisi.macro.clustering.gerarchico.excel_cluster import (
    FONT_TITOLO,
    _cella_cluster,
    _intestazione,
    _larghezze,
)
from analisi.comune.confronto_linkage.stati import (
    CHIAVI_INDICI,
    COLORI_STATO,
    IN_COMUNE,
    NOME_COLONNE,
    NOME_RIGHE,
    SOLO_COLONNE,
    SOLO_RIGHE,
)


NOME_FILE = "abbinamenti_cluster_K{k_min}_K{k_max}.xlsx"


def percorso_excel(cartella, k_min, k_max) -> Path:
    return Path(cartella) / NOME_FILE.format(k_min=k_min, k_max=k_max)


def _cella_stato(cella, stato):
    cella.value = stato
    cella.fill = PatternFill("solid", fgColor=COLORI_STATO[stato].lstrip("#"))
    cella.font = Font(bold=True, color="FFFFFF")
    cella.alignment = Alignment(horizontal="center")


def _foglio_riepilogo(libro, abbinamenti, etichette, unita):
    foglio = libro.active
    foglio.title = "Riepilogo abbinamenti"
    foglio["A1"] = f"Cluster abbinati tra linkage {NOME_RIGHE.lower()} e {NOME_COLONNE.lower()}"
    foglio["A1"].font = FONT_TITOLO
    foglio["A2"] = (
        "Abbinamento uno a uno dei cluster che massimizza gli alimenti in comune "
        "(assegnazione ungherese). Jaccard = in comune / unione dei due cluster; "
        f"abbinamento debole se Jaccard < {str(SOGLIA_JACCARD_DEBOLE).replace('.', ',')} "
        f"(righe rosate). Medie in {unita}. {NOTA_FILE}"
    )
    a, b = NOME_RIGHE.lower(), NOME_COLONNE.lower()
    titoli = [
        "K", f"Cluster {a}", f"Cluster {b}", f"Alimenti {a}", f"Alimenti {b}",
        "In comune", f"Solo {a}", f"Solo {b}", "Jaccard", "Debole",
        *[f"Media {a} {e}" for e in etichette],
        *[f"Media {b} {e}" for e in etichette],
    ]
    _intestazione(foglio, 4, 1, titoli)
    riga = 5
    for k in sorted(abbinamenti):
        for coppia in abbinamenti[k]:
            foglio.cell(riga, 1, k)
            _cella_cluster(foglio.cell(riga, 2), coppia["cluster_kmeans"])
            _cella_cluster(foglio.cell(riga, 3), coppia["cluster_gerarchico"])
            valori = [
                coppia["numerosita_kmeans"], coppia["numerosita_gerarchico"], coppia["in_comune"],
                len(coppia["indici_solo_kmeans"]), len(coppia["indici_solo_gerarchico"]),
            ]
            for colonna, valore in enumerate(valori, start=4):
                foglio.cell(riga, colonna, valore)
            foglio.cell(riga, 9, coppia["jaccard"]).number_format = "0.000"
            foglio.cell(riga, 10, TESTO_DEBOLE if coppia["debole"] else "")
            medie = [*coppia["centroide_kmeans"], *coppia["centroide_gerarchico"]]
            for colonna, valore in enumerate(medie, start=11):
                foglio.cell(riga, colonna, float(valore)).number_format = "0.00"
            if coppia["debole"]:
                for colonna in [1, *range(4, 11 + len(medie))]:
                    foglio.cell(riga, colonna).fill = RIEMPIMENTO_DEBOLE
            riga += 1
    foglio.freeze_panes = "D5"
    larghezze = {"A": 6, "B": 11, "C": 9, "D": 13, "E": 10, "F": 10, "G": 13, "H": 10, "I": 9, "J": 8}
    larghezze.update({get_column_letter(c): 20 for c in range(11, 11 + 2 * len(etichette))})
    _larghezze(foglio, larghezze)


def _scrivi_alimento(foglio, riga, colonna, numero_cluster, indice, codici, nomi, valori):
    _cella_cluster(foglio.cell(riga, colonna), numero_cluster)
    foglio.cell(riga, colonna + 1, codici[indice])
    foglio.cell(riga, colonna + 2, nomi[indice])
    for j, valore in enumerate(valori[indice]):
        foglio.cell(riga, colonna + 3 + j, float(valore)).number_format = "0.00"


def _foglio_k(libro, k, coppie, codici, nomi, valori, etichette, unita):
    colonna_destra = 2 + 3 + len(etichette) + 1  # stato, lato sinistro, una colonna vuota
    foglio = libro.create_sheet(f"K={k}")
    foglio["A1"] = (
        f"Coppie abbinate con K = {k}: {NOME_RIGHE.lower()} a sinistra, {NOME_COLONNE.lower()} a destra"
    )
    foglio["A1"].font = FONT_TITOLO
    deboli = sum(c["debole"] for c in coppie)
    foglio["A2"] = (
        f"{len(coppie)} coppie, {deboli} deboli. In ogni blocco prima gli alimenti in comune "
        f"(stesso alimento sulla stessa riga), poi quelli {SOLO_RIGHE} e {SOLO_COLONNE}, "
        f"in ordine di nome. Valori in {unita}. {NOTA_FILE}"
    )
    ordine = lambda indici: sorted(indici, key=lambda i: (nomi[i], codici[i]))  # noqa: E731
    riga = 4
    for coppia in coppie:
        sinistra, destra = coppia["cluster_kmeans"], coppia["cluster_gerarchico"]
        titolo = (
            f"Cluster {NOME_RIGHE.lower()} {sinistra} ({coppia['numerosita_kmeans']} alimenti) ↔ cluster "
            f"{NOME_COLONNE.lower()} {destra} ({coppia['numerosita_gerarchico']}): "
            f"{coppia['in_comune']} in comune, Jaccard {coppia['jaccard']:.3f}".replace(".", ",")
            + (" — abbinamento debole" if coppia["debole"] else "")
        )
        cella = foglio.cell(riga, 1, titolo)
        cella.font = Font(bold=True, size=12, color="B00020" if coppia["debole"] else "000000")
        riga += 1
        colonne_lato = ["Cluster", "Codice", "Nome alimento", *etichette]
        _intestazione(foglio, riga, 1, ["Stato"])
        _intestazione(foglio, riga, 2, [f"{NOME_RIGHE}: {c}" if i == 0 else c for i, c in enumerate(colonne_lato)])
        _intestazione(foglio, riga, colonna_destra,
                      [f"{NOME_COLONNE}: {c}" if i == 0 else c for i, c in enumerate(colonne_lato)])
        riga += 1
        for stato in (IN_COMUNE, SOLO_RIGHE, SOLO_COLONNE):
            for indice in ordine(coppia[CHIAVI_INDICI[stato]]):
                _cella_stato(foglio.cell(riga, 1), stato)
                if stato != SOLO_COLONNE:
                    _scrivi_alimento(foglio, riga, 2, sinistra, indice, codici, nomi, valori)
                if stato != SOLO_RIGHE:
                    _scrivi_alimento(foglio, riga, colonna_destra, destra, indice, codici, nomi, valori)
                riga += 1
        riga += 1
    larghezze = {"A": 16, get_column_letter(colonna_destra - 1): 3}
    for inizio in (2, colonna_destra):
        larghezze[get_column_letter(inizio)] = 18
        larghezze[get_column_letter(inizio + 1)] = 9
        larghezze[get_column_letter(inizio + 2)] = 44
        larghezze.update({get_column_letter(inizio + 3 + j): 16 for j in range(len(etichette))})
    _larghezze(foglio, larghezze)


def scrivi_excel_abbinamenti(abbinamenti: dict, codici, nomi, valori, etichette, percorso, *, unita) -> int:
    """Scrive il riepilogo e un foglio per K; restituisce il numero di fogli.

    ``abbinamenti`` è il risultato di ``abbinamenti_per_k`` calcolato con
    ``valori`` (valori originali, una riga per alimento, una colonna per
    variabile, nello stesso ordine di ``codici`` e ``nomi``). ``etichette`` sono
    le intestazioni delle colonne delle variabili, unità compresa; ``unita`` è
    l'unità scritta nelle note (per esempio ``"mg per 100 g"``).
    """
    if not abbinamenti:
        raise ValueError("Nessun abbinamento da scrivere.")
    codici = [str(c) for c in codici]
    nomi = list(nomi)
    etichette = list(etichette)
    valori = np.asarray(valori, dtype=float)
    if valori.ndim != 2 or valori.shape[1] != len(etichette):
        raise ValueError("valori deve avere una colonna per etichetta.")
    if not len(valori) == len(codici) == len(nomi):
        raise ValueError("Valori, codici e nomi hanno lunghezze diverse.")
    for coppie in abbinamenti.values():
        for coppia in coppie:
            if len(coppia["centroide_kmeans"]) != len(etichette):
                raise ValueError("Le medie delle coppie devono avere un valore per variabile.")
    libro = Workbook()
    _foglio_riepilogo(libro, abbinamenti, etichette, unita)
    for k in sorted(abbinamenti):
        _foglio_k(libro, k, abbinamenti[k], codici, nomi, valori, etichette, unita)
    percorso = Path(percorso)
    percorso.parent.mkdir(parents=True, exist_ok=True)
    libro.save(percorso)
    return len(libro.sheetnames)
