# Confronto tra linkage complete e ward sui minerali

Questa analisi misura quanto si somigliano le partizioni degli alimenti
ottenute dal [clustering gerarchico dei minerali](../clustering_gerarchico/README.md)
con il linkage **complete** e con il metodo di **Ward**, per ogni K da 2 a 65.
Usa gli stessi indici e lo stesso codice di calcolo del
[confronto k-means vs gerarchico dei macronutrienti](../../analisi_macronutrienti/confronto_kmeans_gerarchico/README.md):
**Adjusted Rand Index (ARI)**, **Adjusted Mutual Information (AMI)**, quota di
alimenti concordanti, tabelle di contingenza, abbinamento dei cluster con
l'assegnazione ungherese e indice di Jaccard. Le coppie abbinate si possono
confrontare in un Excel affiancato e in una pagina 3D interattiva.

Il modulo è in [`analisi/minerali/clustering/confronto_complete_vs_ward/`](../../../analisi/minerali/clustering/confronto_complete_vs_ward/)
e usa il procedimento comune di [`analisi/comune/confronto_linkage/`](../../../analisi/comune/confronto_linkage/),
lo stesso del [confronto degli aminoacidi](../../analisi_aminoacidi/confronto_complete_ward/README.md).

## Stato attuale

- Versione 1: complete (righe) contro ward (colonne), stessi 484 alimenti e
  stessi cinque minerali standardizzati, K da 2 a 65 (pagina 3D da 2 a 16, assi
  PC1–PC3 della PCA dei minerali).
- Partizioni ricalcolate e verificate: coincidono con i `fusioni_clustering.csv`
  dei due metodi.
- Output dell'ultima esecuzione (25 novembre 2026): Excel
  `confronto_complete_ward_K2_K65.xlsx` (5 fogli), grafico `ari_ami_per_k.png`,
  Excel `abbinamenti_cluster_K2_K65.xlsx` (65 fogli, 2 144 coppie), pagina
  `confronto_3d_K2_K16.html` e `riepilogo.json`.
- In sintesi: accordo basso fino a K = 9 (ARI ≤ 0,34), perché complete stacca
  gli alimenti estremi e Ward divide la massa; tra K = 10 e 33 AMI buono
  (0,5–0,64) con ARI basso (0,2–0,27); da K ≈ 45 accordo buono (ARI circa 0,6,
  AMI circa 0,8; massimi 0,646 e 0,809 a K = 56). Vedi [Risultati](03_risultati.md).

## Indice

1. [Obiettivo e dati](01_obiettivo_e_dati.md): cosa si confronta e con quali controlli.
2. [Metodo](02_metodo.md): indici, attese sui due metodi, grafico 3D.
3. [Risultati dell'esecuzione](03_risultati.md).
4. [Limiti e possibili estensioni](04_limiti_e_sviluppi.md).
5. [Esecuzione e output](05_esecuzione_e_output.md): comandi, moduli, file.
6. [Excel del confronto e degli abbinamenti](06_excel.md).
7. [Test](07_test.md).

A ogni nuova esecuzione vanno aggiornati questo stato e [Risultati](03_risultati.md).

## Comandi rapidi

```bash
python -m analisi.minerali.clustering.confronto_complete_vs_ward.confronto
python -m pytest tests/analisi/minerali/clustering/confronto_complete_vs_ward -q
```

## Componenti principali

```text
analisi/minerali/clustering/confronto_complete_vs_ward/confronto.py
analisi/comune/confronto_linkage/esecuzione.py
analisi/comune/confronto_linkage/stati.py
analisi/comune/confronto_linkage/excel_confronto.py
analisi/comune/confronto_linkage/excel_abbinamenti.py
analisi/comune/confronto_linkage/grafici_interattivi.py
tests/analisi/minerali/clustering/confronto_complete_vs_ward/
data/analysis/minerali/clustering_confronto/
```
