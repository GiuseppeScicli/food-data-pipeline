"""Excel di sola visualizzazione del confronto tra i linkage complete e ward dei minerali.

Stessi fogli dell'Excel del confronto k-means vs gerarchico dei macronutrienti,
di cui riusa stili, mappa di calore e testo delle soglie; cambiano i nomi dei
metodi (righe = complete, colonne = ward). Fogli:

- "ARI e AMI per K": una riga per K con ARI, AMI, lettura convenzionale,
  quota concordante e numerosità dei cluster dei due metodi;
- "Matrice ARI" e "Matrice AMI": ogni K di complete (righe) contro ogni K di
  ward (colonne), colorate come una mappa di calore, diagonale in grassetto;
- "Contingenze": una tabella per K, cluster complete sulle righe e ward sulle
  colonne, con numeri e colori degli Excel dei due metodi;
- "Metadati": parametri, dati, versioni ed esiti delle verifiche.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

from analisi.macro.clustering.confronto_kmeans_vs_gerarchico.excel_confronto import (
    BORDO_DIAGONALE,
    CENTRATO,
    FONT_GRASSETTO,
    NOTA_FILE,
    SOGLIA_TESTO_BIANCO,
    _foglio_metadati,
    colore_calore,
    testo_soglie,
)
from analisi.macro.clustering.gerarchico.excel_cluster import (
    FONT_TITOLO,
    _cella_cluster,
    _intestazione,
    _larghezze,
)
from analisi.minerali.clustering.confronto_complete_vs_ward.stati import NOME_COLONNE, NOME_RIGHE


NOME_FILE = "confronto_complete_ward_K{k_min}_K{k_max}.xlsx"
TITOLO = f"Accordo tra linkage {NOME_RIGHE.lower()} e {NOME_COLONNE.lower()} per K"


def percorso_excel(cartella, k_min, k_max) -> Path:
    return Path(cartella) / NOME_FILE.format(k_min=k_min, k_max=k_max)


def _colora(cella, valore):
    cella.fill = PatternFill("solid", fgColor=colore_calore(valore))
    if valore >= SOGLIA_TESTO_BIANCO:
        cella.font = Font(color="FFFFFF", bold=True)


def _foglio_per_k(libro, voci):
    foglio = libro.active
    foglio.title = "ARI e AMI per K"
    foglio["A1"] = TITOLO
    foglio["A1"].font = FONT_TITOLO
    foglio["A2"] = (
        "ARI e AMI: 1 = partizioni identiche, circa 0 = accordo casuale. "
        f"Lettura convenzionale: {testo_soglie()}. {NOTA_FILE}"
    )
    foglio["A3"] = (
        "Quota concordante: alimenti nello stesso cluster dopo l'abbinamento uno a uno "
        "dei cluster dei due metodi con il massimo di alimenti in comune."
    )
    titoli = [
        "K", "ARI", "Lettura ARI", "AMI", "Lettura AMI", "Quota concordante",
        f"Numerosità {NOME_RIGHE.lower()}", f"Numerosità {NOME_COLONNE.lower()}",
    ]
    _intestazione(foglio, 5, 1, titoli)
    for riga, voce in enumerate(voci, start=6):
        foglio.cell(riga, 1, voce["k"])
        foglio.cell(riga, 2, voce["ari"]).number_format = "0.000"
        foglio.cell(riga, 3, voce["interpretazione_ari"])
        foglio.cell(riga, 4, voce["ami"]).number_format = "0.000"
        foglio.cell(riga, 5, voce["interpretazione_ami"])
        foglio.cell(riga, 6, voce["quota_concordante"]).number_format = "0.0%"
        foglio.cell(riga, 7, ", ".join(map(str, voce["numerosita_kmeans"])))
        foglio.cell(riga, 8, ", ".join(map(str, voce["numerosita_gerarchico"])))
        for colonna in (2, 4):
            _colora(foglio.cell(riga, colonna), foglio.cell(riga, colonna).value)
    foglio.freeze_panes = "A6"
    _larghezze(foglio, {"A": 6, "B": 10, "C": 13, "D": 10, "E": 13, "F": 18, "G": 70, "H": 70})


def _foglio_matrice(libro, nome, matrice: pd.DataFrame):
    foglio = libro.create_sheet(f"Matrice {nome}")
    foglio["A1"] = f"Matrice {nome}: K di {NOME_RIGHE.lower()} (righe) × K di {NOME_COLONNE.lower()} (colonne)"
    foglio["A1"].font = FONT_TITOLO
    foglio["A2"] = (
        "La diagonale (bordo nero, grassetto) confronta i due metodi con lo stesso K; "
        f"fuori diagonale si vede se le partizioni si somigliano di più a K diversi. {NOTA_FILE}"
    )
    valori_k = list(matrice.index)
    _intestazione(foglio, 4, 1, [f"K {NOME_RIGHE.lower()} \\ K {NOME_COLONNE.lower()}", *valori_k])
    for riga, k_righe in enumerate(valori_k, start=5):
        cella = foglio.cell(riga, 1, k_righe)
        cella.font = FONT_GRASSETTO
        cella.alignment = CENTRATO
        for colonna, k_colonne in enumerate(valori_k, start=2):
            valore = float(matrice.loc[k_righe, k_colonne])
            cella = foglio.cell(riga, colonna, valore)
            cella.number_format = "0.00"
            cella.alignment = CENTRATO
            cella.fill = PatternFill("solid", fgColor=colore_calore(valore))
            diagonale = k_righe == k_colonne
            bianco = valore >= SOGLIA_TESTO_BIANCO
            if diagonale or bianco:
                cella.font = Font(bold=diagonale, color="FFFFFF" if bianco else "000000")
            if diagonale:
                cella.border = BORDO_DIAGONALE
    foglio.freeze_panes = "B5"
    larghezze = {"A": 24}
    larghezze.update({get_column_letter(i): 7 for i in range(2, len(valori_k) + 2)})
    _larghezze(foglio, larghezze)


def _foglio_contingenze(libro, voci):
    foglio = libro.create_sheet("Contingenze")
    foglio["A1"] = "Tabelle di contingenza: alimenti in comune tra i cluster dei due metodi"
    foglio["A1"].font = FONT_TITOLO
    foglio["A2"] = (
        f"Righe: cluster {NOME_RIGHE.lower()}; colonne: cluster {NOME_COLONNE.lower()}, con numeri e "
        "colori dei rispettivi Excel. In grassetto con bordo le celle dell'abbinamento uno a uno "
        f"usato per la quota concordante. {NOTA_FILE}"
    )
    riga = 4
    for voce in voci:
        k, tabella = voce["k"], voce["contingenza"]
        foglio.cell(riga, 1, (
            f"K = {k}: ARI = {voce['ari']:.3f}, AMI = {voce['ami']:.3f}, "
            f"quota concordante = {voce['quota_concordante']:.1%}"
        ).replace(".", ",")).font = Font(bold=True, size=12)
        riga += 1
        _intestazione(foglio, riga, 1, [f"{NOME_RIGHE.lower()} \\ {NOME_COLONNE.lower()}"])
        for j in range(tabella.shape[1]):
            _cella_cluster(foglio.cell(riga, 2 + j), j + 1)
        _intestazione(foglio, riga, 2 + tabella.shape[1], ["Totale"])
        abbinate = {(r, c) for r, c, _ in voce["abbinamento"]}
        for i in range(tabella.shape[0]):
            r = riga + 1 + i
            _cella_cluster(foglio.cell(r, 1), i + 1)
            for j in range(tabella.shape[1]):
                cella = foglio.cell(r, 2 + j, int(tabella[i, j]))
                cella.alignment = CENTRATO
                if (i + 1, j + 1) in abbinate:
                    cella.font = FONT_GRASSETTO
                    cella.border = BORDO_DIAGONALE
            foglio.cell(r, 2 + tabella.shape[1], int(tabella[i].sum())).font = FONT_GRASSETTO
        r = riga + 1 + tabella.shape[0]
        _intestazione(foglio, r, 1, ["Totale"])
        for j in range(tabella.shape[1]):
            cella = foglio.cell(r, 2 + j, int(tabella[:, j].sum()))
            cella.font = FONT_GRASSETTO
            cella.alignment = CENTRATO
        foglio.cell(r, 2 + tabella.shape[1], int(tabella.sum())).font = FONT_GRASSETTO
        riga = r + 2
    k_massimo = max(voce["contingenza"].shape[1] for voce in voci)
    larghezze = {"A": 22}
    larghezze.update({get_column_letter(i): 7 for i in range(2, k_massimo + 3)})
    _larghezze(foglio, larghezze)


def scrivi_excel(voci, matrice_ari: pd.DataFrame, matrice_ami: pd.DataFrame, metadati: dict, percorso) -> int:
    """Scrive i cinque fogli; restituisce il numero di fogli."""
    if not voci:
        raise ValueError("Nessun K da scrivere.")
    attesi = [voce["k"] for voce in voci]
    for nome, matrice in (("ARI", matrice_ari), ("AMI", matrice_ami)):
        if list(matrice.index) != attesi or list(matrice.columns) != attesi:
            raise ValueError(f"La matrice {nome} deve avere righe e colonne per K = {attesi}.")
    libro = Workbook()
    _foglio_per_k(libro, voci)
    _foglio_matrice(libro, "ARI", matrice_ari)
    _foglio_matrice(libro, "AMI", matrice_ami)
    _foglio_contingenze(libro, voci)
    _foglio_metadati(libro, metadati)
    percorso = Path(percorso)
    percorso.parent.mkdir(parents=True, exist_ok=True)
    libro.save(percorso)
    return len(libro.sheetnames)
