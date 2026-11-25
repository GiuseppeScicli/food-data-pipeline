"""Excel di sola visualizzazione del confronto semantico tra k-means e gerarchico.

Il file è generato da ``confronto`` e sovrascritto a ogni esecuzione: non va
modificato a mano. Ha i fogli dell'Excel del confronto dei macronutrienti
("Matrice ARI", "Matrice AMI", "Contingenze", "Metadati", con le stesse funzioni
di scrittura) e un primo foglio "Indici per K" che aggiunge, per i due metodi,
W, R² e silhouette coseno.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill

from analisi.macro.clustering.confronto_kmeans_vs_gerarchico.excel_confronto import (
    NOTA_FILE,
    SOGLIA_TESTO_BIANCO,
    _foglio_contingenze,
    _foglio_matrice,
    _foglio_metadati,
    colore_calore,
    testo_soglie,
)
from analisi.macro.clustering.gerarchico.excel_cluster import FONT_TITOLO, _intestazione, _larghezze


NOME_FILE = "confronto_kmeans_gerarchico_K{k_min}_K{k_max}.xlsx"
RIEMPIMENTO_AVVISO = PatternFill("solid", fgColor="FDE2E1")


def percorso_excel(cartella, k_min, k_max) -> Path:
    return Path(cartella) / NOME_FILE.format(k_min=k_min, k_max=k_max)


def _foglio_per_k(libro, voci, qualita, metodo):
    foglio = libro.active
    foglio.title = "Indici per K"
    foglio["A1"] = f"Accordo e qualità: k-means e gerarchico ({metodo}) sulle chiavi, per K"
    foglio["A1"].font = FONT_TITOLO
    foglio["A2"] = (
        "ARI e AMI: 1 = partizioni identiche, circa 0 = accordo casuale. "
        f"Lettura convenzionale: {testo_soglie()}. {NOTA_FILE}"
    )
    foglio["A3"] = (
        "Quota concordante: chiavi nello stesso cluster dopo l'abbinamento uno a uno dei cluster. "
        "W e R² sui vettori a norma 1 (il k-means minimizza W: righe rosate se il suo W supera "
        "quello del gerarchico). Silhouette con distanza coseno, tra −1 e 1."
    )
    titoli = [
        "K", "ARI", "Lettura ARI", "AMI", "Lettura AMI", "Quota concordante",
        "W k-means", "W gerarchico", "R² k-means", "R² gerarchico",
        "Silhouette k-means", "Silhouette gerarchico",
        "Numerosità k-means", "Numerosità gerarchico",
    ]
    _intestazione(foglio, 5, 1, titoli)
    per_k = {q["k"]: q for q in qualita}
    for riga, voce in enumerate(voci, start=6):
        q = per_k[voce["k"]]
        foglio.cell(riga, 1, voce["k"])
        foglio.cell(riga, 2, voce["ari"]).number_format = "0.000"
        foglio.cell(riga, 3, voce["interpretazione_ari"])
        foglio.cell(riga, 4, voce["ami"]).number_format = "0.000"
        foglio.cell(riga, 5, voce["interpretazione_ami"])
        foglio.cell(riga, 6, voce["quota_concordante"]).number_format = "0.0%"
        for colonna, chiave in enumerate(
            ["w_kmeans", "w_gerarchico", "r2_kmeans", "r2_gerarchico",
             "silhouette_kmeans", "silhouette_gerarchico"], start=7,
        ):
            foglio.cell(riga, colonna, q[chiave]).number_format = "0.0000"
        foglio.cell(riga, 13, ", ".join(map(str, voce["numerosita_kmeans"])))
        foglio.cell(riga, 14, ", ".join(map(str, voce["numerosita_gerarchico"])))
        for colonna in (2, 4):
            valore = foglio.cell(riga, colonna).value
            foglio.cell(riga, colonna).fill = PatternFill("solid", fgColor=colore_calore(valore))
            if valore >= SOGLIA_TESTO_BIANCO:
                foglio.cell(riga, colonna).font = Font(color="FFFFFF", bold=True)
        if q["w_kmeans_maggiore"]:
            for colonna in (1, 7, 8):
                foglio.cell(riga, colonna).fill = RIEMPIMENTO_AVVISO
    foglio.freeze_panes = "B6"
    larghezze = {"A": 6, "B": 9, "C": 12, "D": 9, "E": 12, "F": 13}
    larghezze.update({c: 12 for c in "GHIJKL"})
    larghezze.update({"M": 70, "N": 70})
    _larghezze(foglio, larghezze)


def scrivi_excel(
    voci, qualita, matrice_ari: pd.DataFrame, matrice_ami: pd.DataFrame, metadati: dict, percorso,
    *, metodo,
) -> int:
    """Scrive i cinque fogli; restituisce il numero di fogli."""
    if not voci:
        raise ValueError("Nessun K da scrivere.")
    attesi = [voce["k"] for voce in voci]
    if [q["k"] for q in qualita] != attesi:
        raise ValueError(f"Gli indicatori di qualità devono riguardare K = {attesi}.")
    for nome, matrice in (("ARI", matrice_ari), ("AMI", matrice_ami)):
        if list(matrice.index) != attesi or list(matrice.columns) != attesi:
            raise ValueError(f"La matrice {nome} deve avere righe e colonne per K = {attesi}.")
    libro = Workbook()
    _foglio_per_k(libro, voci, qualita, metodo)
    _foglio_matrice(libro, "ARI", matrice_ari)
    _foglio_matrice(libro, "AMI", matrice_ami)
    _foglio_contingenze(libro, voci)
    contingenze = libro["Contingenze"]
    contingenze["A1"] = "Tabelle di contingenza: chiavi in comune tra i cluster dei due metodi"
    _foglio_metadati(libro, metadati)
    percorso = Path(percorso)
    percorso.parent.mkdir(parents=True, exist_ok=True)
    libro.save(percorso)
    return len(libro.sheetnames)
