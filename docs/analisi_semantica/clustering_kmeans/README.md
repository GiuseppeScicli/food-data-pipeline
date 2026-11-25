# K-means semantico delle chiavi

Raggruppa le chiavi degli alimenti in base al loro embedding (nome + descrizione
del sapore) con il **k-means euclideo su vettori a norma 1**. L'obiettivo W dipende
solo dalle similarità coseno tra le chiavi ed è lo stesso W del
[clustering gerarchico semantico](../clustering_gerarchico/README.md). Segue
struttura, output e convenzioni del
[k-means dei macronutrienti](../../analisi_macronutrienti/kmeans/README.md), di cui
riusa il calcolo delle partizioni, della numerazione e degli indicatori.

Il modulo è in [`analisi/semantica/clustering_kmeans/`](../../../analisi/semantica/clustering_kmeans/)
e legge il database in sola lettura, con lo stesso caricamento del gerarchico.
Il confronto con il gerarchico è in [Confronto k-means vs gerarchico](../confronto_kmeans_gerarchico/README.md).

## Stato attuale

- Versione 1: 464 chiavi (899 alimenti), modello `qwen3-embedding:4b`, K = 1..65,
  `n_init = 50`, `random_state = 42`.
- Esclusa "Dolce verde" (senza descrizione, 1 alimento); chiavi coincidenti con
  il gerarchico `complete`.
- Scomposizione T = W + B verificata a ogni K.
- Avviso: W non decrescente da K = 62 a 63 (ottimo locale).
- Output dell'ultima esecuzione (25 novembre 2026): CSV delle partizioni, 2 grafici
  degli indicatori, Excel `composizione_cluster_K2_K65_kmeans.xlsx` (65 fogli).

## Indice

1. [Obiettivo e dati](01_obiettivo_e_dati.md).
2. [Metodo](02_metodo.md): metrica e legame con il coseno, differenza dallo spherical k-means.
3. [Indicatori](03_indicatori.md).
4. [Risultati dell'esecuzione](04_risultati.md).
5. [Limiti e possibili estensioni](05_limiti_e_sviluppi.md), con la storia delle versioni.
6. [Esecuzione e output](06_esecuzione_e_output.md).
7. [Excel delle partizioni](07_excel.md).
8. [Test](08_test.md).

A ogni nuova esecuzione vanno aggiornati questo stato e i [Risultati](04_risultati.md).

## Comandi rapidi

```bash
python -m analisi.semantica.clustering_kmeans.clustering_kmeans
python -m analisi.semantica.clustering_kmeans.excel_cluster
python -m pytest tests/analisi/semantica/clustering_kmeans -q
```

## Componenti principali

```text
analisi/semantica/clustering_kmeans/calcolo.py            k-means sui vettori a norma 1, indicatori per cluster
analisi/semantica/clustering_kmeans/clustering_kmeans.py  punto d'ingresso, controllo delle chiavi, output
analisi/semantica/clustering_kmeans/excel_cluster.py      Excel delle partizioni
tests/analisi/semantica/clustering_kmeans/
data/analysis/semantica/clustering_kmeans/
```
