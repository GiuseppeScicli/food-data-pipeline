"""Excel di sola visualizzazione del confronto tra k-means e gerarchico (complete).

Il file è generato da ``confronto`` e sovrascritto a ogni esecuzione: non va
modificato a mano. Fogli:

- "ARI e AMI per K": una riga per K con ARI, AMI, lettura convenzionale,
  quota concordante e numerosità dei cluster dei due metodi;
- "Matrice ARI" e "Matrice AMI": ogni K del k-means (righe) contro ogni K del
  gerarchico (colonne), colorate come una mappa di calore, diagonale in grassetto;
- "Contingenze": una tabella per K, cluster k-means sulle righe e gerarchici
  sulle colonne, con numeri e colori degli Excel dei due metodi;
- "Metadati": parametri, dati, versioni ed esiti delle verifiche.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from analisi.macro.clustering.confronto_kmeans_vs_gerarchico.calcolo import (
    INTERPRETAZIONE_MINIMA,
    SOGLIE_INTERPRETAZIONE,
)
from analisi.macro.clustering.gerarchico.excel_cluster import (
    FONT_TITOLO,
    _cella_cluster,
    _intestazione,
    _larghezze,
)


NOME_FILE = "confronto_kmeans_gerarchico_K{k_min}_K{k_max}.xlsx"
NOTA_FILE = "File generato dal codice: non modificare a mano."

# Mappa di calore: dal bianco (0 o meno) al blu della palette (1).
COLORE_MINIMO = (255, 255, 255)
COLORE_MASSIMO = (32, 120, 183)
SOGLIA_TESTO_BIANCO = 0.6
_LATO = Side(style="medium", color="000000")
BORDO_DIAGONALE = Border(left=_LATO, right=_LATO, top=_LATO, bottom=_LATO)
FONT_GRASSETTO = Font(bold=True)
CENTRATO = Alignment(horizontal="center")


def percorso_excel(cartella, k_min, k_max) -> Path:
    return Path(cartella) / NOME_FILE.format(k_min=k_min, k_max=k_max)


def testo_soglie() -> str:
    parti = [f"{testo} ≥ {soglia:g}" for soglia, testo in SOGLIE_INTERPRETAZIONE]
    minima = SOGLIE_INTERPRETAZIONE[-1][0]
    parti.append(f"{INTERPRETAZIONE_MINIMA} < {minima:g}")
    return ("; ".join(parti)).replace(".", ",")


def colore_calore(valore) -> str:
    """Colore esadecimale (senza #) della mappa di calore per un valore tra 0 e 1."""
    quota = min(max(float(valore), 0.0), 1.0)
    return "".join(
        f"{round(minimo + (massimo - minimo) * quota):02X}"
        for minimo, massimo in zip(COLORE_MINIMO, COLORE_MASSIMO)
    )


def _foglio_per_k(libro, voci):
    foglio = libro.active
    foglio.title = "ARI e AMI per K"
    foglio["A1"] = "Accordo tra k-means e gerarchico (complete) per K"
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
        "Numerosità k-means", "Numerosità gerarchico",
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
            valore = foglio.cell(riga, colonna).value
            foglio.cell(riga, colonna).fill = PatternFill("solid", fgColor=colore_calore(valore))
            if valore >= SOGLIA_TESTO_BIANCO:
                foglio.cell(riga, colonna).font = Font(color="FFFFFF", bold=True)
    foglio.freeze_panes = "A6"
    _larghezze(foglio, {"A": 6, "B": 10, "C": 13, "D": 10, "E": 13, "F": 18, "G": 70, "H": 70})


def _foglio_matrice(libro, nome, matrice: pd.DataFrame):
    foglio = libro.create_sheet(f"Matrice {nome}")
    foglio["A1"] = f"Matrice {nome}: K del k-means (righe) × K del gerarchico (colonne)"
    foglio["A1"].font = FONT_TITOLO
    foglio["A2"] = (
        "La diagonale (bordo nero, grassetto) confronta i due metodi con lo stesso K; "
        f"fuori diagonale si vede se le partizioni si somigliano di più a K diversi. {NOTA_FILE}"
    )
    valori_k = list(matrice.index)
    _intestazione(foglio, 4, 1, ["K k-means \\ K gerarchico", *valori_k])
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
        "Righe: cluster k-means; colonne: cluster gerarchici, con numeri e colori dei "
        "rispettivi Excel. In grassetto con bordo le celle dell'abbinamento uno a uno "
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
        _intestazione(foglio, riga, 1, ["k-means \\ gerarchico"])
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


def _foglio_metadati(libro, metadati: dict):
    foglio = libro.create_sheet("Metadati")
    foglio["A1"] = "Metadati del confronto"
    foglio["A1"].font = FONT_TITOLO
    _intestazione(foglio, 3, 1, ["Voce", "Valore"])
    for riga, (voce, valore) in enumerate(metadati.items(), start=4):
        foglio.cell(riga, 1, voce).font = FONT_GRASSETTO
        foglio.cell(riga, 2, "" if valore is None else str(valore))
    _larghezze(foglio, {"A": 38, "B": 100})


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
