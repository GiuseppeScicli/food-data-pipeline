# Clustering k-means sui macronutrienti

Questa analisi raggruppa gli alimenti dell'anagrafica CREA in base al contenuto
di tre macronutrienti (proteine, lipidi, carboidrati disponibili) con il
k-means di scikit-learn (`sklearn.cluster.KMeans`). Usa **gli stessi dati, le
stesse variabili e lo stesso stile di output** del
[clustering gerarchico](../clustering_gerarchico/README.md), per confrontare
direttamente i due metodi: K da 1 a 65 nel CSV e nei grafici degli indicatori
(come il gerarchico), K da 2 a 65 nell'Excel e da 2 a 16 nel grafico 3D.

Il modulo è in [`analisi/macro/clustering/kmeans/`](../../../analisi/macro/clustering/kmeans/).

## Stato attuale

- Versione 1: tre variabili (g per 100 g), distanza euclidea, nessuna
  standardizzazione, `k-means++` con `n_init = 50` e `random_state = 42`.
- Alimenti: 900 in anagrafica, 121 cotti e 13 bevande alcoliche esclusi,
  **766 usati**, gli stessi del gerarchico (controllo automatico superato).
- Partizioni da K = 1 a 65 (più K = 66 di supporto per le variazioni di W);
  T = W + B verificata a ogni K. Un avviso: W non diminuisce da K = 63 a 64
  (+0,7 %, ottimo locale; nessun effetto sui K fino a 63).
- Output dell'ultima esecuzione (23 novembre 2026, `nutrizione_db`): CSV delle
  partizioni (K = 1..65), 2 grafici degli indicatori (K = 1..65), grafico 3D
  interattivo (K = 2..16) ed Excel `composizione_cluster_K2_K65_kmeans.xlsx`
  (con varianze per cluster, generato il 24 novembre 2026).
- Il confronto quantitativo con il gerarchico (ARI e AMI per K = 2..65) è
  un'analisi a sé: [Confronto k-means vs gerarchico](../confronto_kmeans_gerarchico/README.md).
- La scelta di K e l'interpretazione dei gruppi restano da fare: vedi
  [Limiti e sviluppi](05_limiti_e_sviluppi.md).

## Indice

1. [Obiettivo e dati](01_obiettivo_e_dati.md): stessi dati del gerarchico e controllo.
2. [Metodo](02_metodo.md): k-means, inizializzazione, riproducibilità.
3. [Indicatori e numerazione dei cluster](03_indicatori.md): W, B, R²,
   variazioni, bilanciamento, abbinamento con K − 1.
4. [Risultati dell'esecuzione](04_risultati.md).
5. [Limiti e possibili estensioni](05_limiti_e_sviluppi.md).
6. [Esecuzione e output](06_esecuzione_e_output.md): comandi, moduli, file, colonne del CSV.
7. [Excel delle partizioni](07_excel_partizioni.md).
8. [Grafico 3D interattivo](08_grafico_3d.md).
9. [Test](09_test.md).

I file da 1 a 5 descrivono le scelte e i risultati; i file da 6 a 9 l'uso del
modulo. A ogni nuova esecuzione vanno aggiornati questo stato e
[Risultati](04_risultati.md).

## Comandi rapidi

```bash
python -m analisi.macro.clustering.kmeans.clustering_kmeans
python -m analisi.macro.clustering.kmeans.excel_cluster
python -m pytest tests/analisi/macro/clustering/kmeans -q
```

## Componenti principali

```text
analisi/macro/clustering/kmeans/calcolo.py
analisi/macro/clustering/kmeans/grafici.py
analisi/macro/clustering/kmeans/grafici_interattivi.py
analisi/macro/clustering/kmeans/clustering_kmeans.py
analisi/macro/clustering/kmeans/excel_cluster.py
tests/analisi/macro/clustering/kmeans/
data/analysis/macronutrienti/clustering_kmeans/
```
