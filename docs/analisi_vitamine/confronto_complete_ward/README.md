# Confronto tra linkage complete e ward sulle vitamine

Questa analisi misura quanto si somigliano le partizioni degli alimenti
ottenute dal [clustering gerarchico delle vitamine](../clustering_gerarchico/README.md)
con il linkage **complete** e con il metodo di **Ward**, per ogni K da 2 a 65.
Procedimento, indici e output sono gli stessi dei confronti di
[minerali](../../analisi_minerali/confronto_complete_ward/README.md) e
[aminoacidi](../../analisi_aminoacidi/confronto_complete_ward/README.md), con lo
stesso codice: **Adjusted Rand Index (ARI)**, **Adjusted Mutual Information
(AMI)**, quota di alimenti concordanti, tabelle di contingenza, abbinamento dei
cluster con l'assegnazione ungherese e indice di Jaccard. Le coppie abbinate si
possono confrontare in un Excel affiancato e in una pagina 3D interattiva.

Il modulo è in [`analisi/vitamine/clustering/confronto_complete_vs_ward/`](../../../analisi/vitamine/clustering/confronto_complete_vs_ward/)
e usa il procedimento comune di [`analisi/comune/confronto_linkage/`](../../../analisi/comune/confronto_linkage/).

## Stato attuale

- Versione 1: complete (righe) contro ward (colonne), stessi 433 alimenti e
  stesse cinque vitamine standardizzate, K da 2 a 65 (pagina 3D da 2 a 16, assi
  PC1–PC3 della PCA delle vitamine, 83,2 % della varianza).
- Partizioni ricalcolate e verificate: coincidono con i `fusioni_clustering.csv`
  dei due metodi.
- Output dell'ultima esecuzione (25 novembre 2026): Excel
  `confronto_complete_ward_K2_K65.xlsx` (5 fogli), grafico `ari_ami_per_k.png`,
  Excel `abbinamenti_cluster_K2_K65.xlsx` (65 fogli, 2 144 coppie, 312 deboli),
  pagina `confronto_3d_K2_K16.html` e `riepilogo.json`.
- In sintesi: a K = 2 le partizioni coincidono (ARI = AMI = 1: entrambi
  staccano i quattro fegati e l'olio di fegato di merluzzo); da K = 3 a 9
  accordo scarso (ARI 0,07–0,25), perché complete stacca solo piccoli gruppi
  estremi e Ward divide subito il grosso degli alimenti; da K = 25 ARI tra
  0,40 e 0,55 e AMI tra 0,72 e 0,81, con i massimi a K = 29 (ARI 0,545) e K = 52 (AMI
  0,810). Vedi [Risultati](03_risultati.md).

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
python -m analisi.vitamine.clustering.gerarchico.clustering_gerarchico --tutti
python -m analisi.vitamine.clustering.confronto_complete_vs_ward.confronto
python -m pytest tests/analisi/vitamine/clustering/confronto_complete_vs_ward -q
```

## Componenti principali

```text
analisi/vitamine/clustering/confronto_complete_vs_ward/confronto.py
analisi/comune/confronto_linkage/esecuzione.py
analisi/comune/confronto_linkage/stati.py
analisi/comune/confronto_linkage/excel_confronto.py
analisi/comune/confronto_linkage/excel_abbinamenti.py
analisi/comune/confronto_linkage/grafici_interattivi.py
tests/analisi/vitamine/clustering/confronto_complete_vs_ward/
data/analysis/vitamine/clustering_confronto/
```
