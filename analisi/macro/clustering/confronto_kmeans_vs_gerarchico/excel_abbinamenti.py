"""Excel di sola visualizzazione dei cluster abbinati tra k-means e gerarchico, uno accanto all'altro.

Il file è generato da ``confronto`` e sovrascritto a ogni esecuzione: non va
modificato a mano. Fogli:

- "Riepilogo abbinamenti": una riga per coppia abbinata (assegnazione
  ungherese) con numerosità, alimenti in comune, Jaccard, segnale di
  abbinamento debole e centroidi dei due cluster;
- "K=2" … "K=65": un blocco per coppia, k-means a sinistra e gerarchico a
  destra. Prima gli alimenti in comune (stesso alimento sulla stessa riga), poi
  quelli solo k-means e solo gerarchico; la colonna "Stato" li distingue.

Numeri e colori dei cluster sono quelli degli Excel dei due metodi.
"""

from __future__ import annotations

from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from analisi.macro.clustering.confronto_kmeans_vs_gerarchico.calcolo import SOGLIA_JACCARD_DEBOLE
from analisi.macro.clustering.confronto_kmeans_vs_gerarchico.stati import (
    CHIAVI_INDICI,
    COLORI_STATO,
    IN_COMUNE,
    SOLO_GERARCHICO,
    SOLO_KMEANS,
)
from analisi.macro.clustering.gerarchico.excel_cluster import (
    FONT_TITOLO,
    _cella_cluster,
    _intestazione,
    _larghezze,
    _nutrienti,
)


NOME_FILE = "abbinamenti_cluster_K{k_min}_K{k_max}.xlsx"
NOTA_FILE = "File generato dal codice: non modificare a mano."
TESTO_DEBOLE = "sì"
RIEMPIMENTO_DEBOLE = PatternFill("solid", fgColor="FDE2E1")
COLONNA_GERARCHICO = 9  # I: inizio del lato gerarchico (A stato, B–G k-means, H vuota)


def percorso_excel(cartella, k_min, k_max) -> Path:
    return Path(cartella) / NOME_FILE.format(k_min=k_min, k_max=k_max)


def _etichetta_nutriente(nutriente):
    return nutriente.replace(" (g)", " (g/100 g)")


def _cella_stato(cella, stato):
    cella.value = stato
    cella.fill = PatternFill("solid", fgColor=COLORI_STATO[stato].lstrip("#"))
    cella.font = Font(bold=True, color="FFFFFF")
    cella.alignment = Alignment(horizontal="center")


def _foglio_riepilogo(libro, abbinamenti, nutrienti):
    foglio = libro.active
    foglio.title = "Riepilogo abbinamenti"
    foglio["A1"] = "Cluster abbinati tra k-means e gerarchico (complete)"
    foglio["A1"].font = FONT_TITOLO
    foglio["A2"] = (
        "Abbinamento uno a uno dei cluster che massimizza gli alimenti in comune "
        "(assegnazione ungherese). Jaccard = in comune / unione dei due cluster; "
        f"abbinamento debole se Jaccard < {str(SOGLIA_JACCARD_DEBOLE).replace('.', ',')} "
        f"(righe rosate). {NOTA_FILE}"
    )
    etichette = [_etichetta_nutriente(n) for n in nutrienti]
    titoli = [
        "K", "Cluster k-means", "Cluster gerarchico", "Alimenti k-means", "Alimenti gerarchico",
        "In comune", "Solo k-means", "Solo gerarchico", "Jaccard", "Debole",
        *[f"Centroide k-means {e}" for e in etichette],
        *[f"Centroide gerarchico {e}" for e in etichette],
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
            centroidi = [*coppia["centroide_kmeans"], *coppia["centroide_gerarchico"]]
            for colonna, valore in enumerate(centroidi, start=11):
                foglio.cell(riga, colonna, float(valore)).number_format = "0.00"
            if coppia["debole"]:
                for colonna in [1, *range(4, 11 + len(centroidi))]:
                    foglio.cell(riga, colonna).fill = RIEMPIMENTO_DEBOLE
            riga += 1
    foglio.freeze_panes = "D5"
    larghezze = {"A": 6, "B": 10, "C": 12, "D": 10, "E": 12, "F": 10, "G": 12, "H": 14, "I": 9, "J": 8}
    larghezze.update({get_column_letter(c): 18 for c in range(11, 11 + 2 * len(nutrienti))})
    _larghezze(foglio, larghezze)


def _scrivi_alimento(foglio, riga, colonna, numero_cluster, indice, codici, nomi, valori):
    _cella_cluster(foglio.cell(riga, colonna), numero_cluster)
    foglio.cell(riga, colonna + 1, codici[indice])
    foglio.cell(riga, colonna + 2, nomi[indice])
    for j, valore in enumerate(valori[indice]):
        foglio.cell(riga, colonna + 3 + j, float(valore)).number_format = "0.00"


def _foglio_k(libro, k, coppie, codici, nomi, valori, nutrienti):
    foglio = libro.create_sheet(f"K={k}")
    foglio["A1"] = f"Coppie abbinate con K = {k}: k-means a sinistra, gerarchico a destra"
    foglio["A1"].font = FONT_TITOLO
    deboli = sum(c["debole"] for c in coppie)
    foglio["A2"] = (
        f"{len(coppie)} coppie, {deboli} deboli. In ogni blocco prima gli alimenti in comune "
        "(stesso alimento sulla stessa riga), poi quelli solo k-means e solo gerarchico, "
        f"in ordine di nome. {NOTA_FILE}"
    )
    etichette = [_etichetta_nutriente(n) for n in nutrienti]
    ordine = lambda indici: sorted(indici, key=lambda i: (nomi[i], codici[i]))  # noqa: E731
    riga = 4
    for coppia in coppie:
        km, ge = coppia["cluster_kmeans"], coppia["cluster_gerarchico"]
        titolo = (
            f"Cluster k-means {km} ({coppia['numerosita_kmeans']} alimenti) ↔ cluster gerarchico "
            f"{ge} ({coppia['numerosita_gerarchico']}): {coppia['in_comune']} in comune, "
            f"Jaccard {coppia['jaccard']:.3f}".replace(".", ",")
            + (" — abbinamento debole" if coppia["debole"] else "")
        )
        cella = foglio.cell(riga, 1, titolo)
        cella.font = Font(bold=True, size=12, color="B00020" if coppia["debole"] else "000000")
        riga += 1
        colonne_lato = ["Cluster", "Codice", "Nome alimento", *etichette]
        _intestazione(foglio, riga, 1, ["Stato"])
        _intestazione(foglio, riga, 2, [f"K-means: {c}" if i == 0 else c for i, c in enumerate(colonne_lato)])
        _intestazione(foglio, riga, COLONNA_GERARCHICO,
                      [f"Gerarchico: {c}" if i == 0 else c for i, c in enumerate(colonne_lato)])
        riga += 1
        for stato in (IN_COMUNE, SOLO_KMEANS, SOLO_GERARCHICO):
            for indice in ordine(coppia[CHIAVI_INDICI[stato]]):
                _cella_stato(foglio.cell(riga, 1), stato)
                if stato != SOLO_GERARCHICO:
                    _scrivi_alimento(foglio, riga, 2, km, indice, codici, nomi, valori)
                if stato != SOLO_KMEANS:
                    _scrivi_alimento(foglio, riga, COLONNA_GERARCHICO, ge, indice, codici, nomi, valori)
                riga += 1
        riga += 1
    larghezze = {"A": 16, "H": 3}
    for inizio in (2, COLONNA_GERARCHICO):
        larghezze[get_column_letter(inizio)] = 18
        larghezze[get_column_letter(inizio + 1)] = 9
        larghezze[get_column_letter(inizio + 2)] = 44
        larghezze.update({get_column_letter(inizio + 3 + j): 15 for j in range(len(nutrienti))})
    _larghezze(foglio, larghezze)


def scrivi_excel_abbinamenti(abbinamenti: dict, dati, percorso) -> int:
    """Scrive il riepilogo e un foglio per K; restituisce il numero di fogli.

    ``abbinamenti`` è il risultato di ``abbinamenti_per_k`` calcolato sugli
    alimenti di ``dati`` nello stesso ordine.
    """
    if not abbinamenti:
        raise ValueError("Nessun abbinamento da scrivere.")
    nutrienti = _nutrienti(dati)
    if len(nutrienti) != 3:
        raise ValueError("L'Excel degli abbinamenti prevede tre nutrienti.")
    codici = dati.valori["codice_alimento"].astype(str).tolist()
    nomi = dati.valori["nome_alimento"].tolist()
    valori = dati.valori[nutrienti].to_numpy(dtype=float)
    libro = Workbook()
    _foglio_riepilogo(libro, abbinamenti, nutrienti)
    for k in sorted(abbinamenti):
        _foglio_k(libro, k, abbinamenti[k], codici, nomi, valori, nutrienti)
    percorso = Path(percorso)
    percorso.parent.mkdir(parents=True, exist_ok=True)
    libro.save(percorso)
    return len(libro.sheetnames)
