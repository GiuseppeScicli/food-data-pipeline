# Confronto tra k-means e clustering gerarchico

Questa analisi misura quanto si somigliano le partizioni degli alimenti
ottenute con il [k-means](../kmeans/README.md) e con il
[clustering gerarchico](../clustering_gerarchico/README.md) (linkage completo),
per ogni K da 2 a 16. Usa l'**Adjusted Rand Index (ARI)** e
l'**Adjusted Mutual Information (AMI)**, affiancati dalla quota di alimenti
concordanti e dalle tabelle di contingenza. Le coppie di cluster abbinate
dall'assegnazione ungherese si possono confrontare una per una in un Excel
affiancato e in un grafico 3D interattivo.

Il modulo è in [`analisi/macro/clustering/confronto_kmeans_vs_gerarchico/`](../../../analisi/macro/clustering/confronto_kmeans_vs_gerarchico/).

## Stato attuale

- Versione 1: k-means (`k-means++`, `n_init = 50`, `random_state = 42`) contro
  gerarchico `complete`, stessi 766 alimenti e stesse tre variabili (g per 100 g,
  non standardizzate), K da 2 a 16.
- Partizioni ricalcolate dai dati e verificate: coincidono con
  `partizioni_kmeans.csv` e con `fusioni_clustering.csv` del gerarchico.
- Output dell'ultima esecuzione (23 novembre 2026, `nutrizione_db`): Excel
  `confronto_kmeans_gerarchico_K2_K16.xlsx` (5 fogli), grafico
  `ari_ami_per_k.png`, Excel `abbinamenti_cluster_K2_K16.xlsx` (16 fogli,
  135 coppie), pagina `confronto_3d_K2_K16.html` e `riepilogo.json`.
- In sintesi: accordo forte a K = 2 (ARI 0,80), poi moderato tra K = 5 e 12
  (ARI 0,31–0,48) e di nuovo buono da K = 13 (ARI 0,64–0,68; AMI fino a 0,80).
  Vedi [Risultati](03_risultati.md).
- Coppie abbinate deboli (Jaccard < 0,2): 18 su 135, nessuna a K = 2 e 3, poi
  1 o 2 per K; coinvolgono sempre un cluster gerarchico piccolo (2–19 alimenti).

## Indice

1. [Obiettivo e dati](01_obiettivo_e_dati.md): cosa si confronta e con quali controlli.
2. [Metodo](02_metodo.md): ARI, AMI, quota concordante, matrici, lettura dei valori.
3. [Risultati dell'esecuzione](03_risultati.md).
4. [Limiti e possibili estensioni](04_limiti_e_sviluppi.md).
5. [Esecuzione e output](05_esecuzione_e_output.md): comandi, moduli, file, grafico.
6. [Excel del confronto](06_excel.md).
7. [Test](07_test.md).
8. [Excel degli abbinamenti](08_excel_abbinamenti.md): cluster abbinati uno accanto all'altro.
9. [Grafico 3D delle coppie abbinate](09_grafico_3d.md): una coppia alla volta, con barra laterale.

I file da 1 a 4 descrivono le scelte e i risultati; i file da 5 a 9 l'uso del
modulo e dei suoi output. A ogni nuova esecuzione vanno aggiornati questo stato e
[Risultati](03_risultati.md).

## Comandi rapidi

```bash
python -m analisi.macro.clustering.confronto_kmeans_vs_gerarchico.confronto
python -m pytest tests/analisi/macro/clustering/confronto_kmeans_vs_gerarchico -q
```

## Componenti principali

```text
analisi/macro/clustering/confronto_kmeans_vs_gerarchico/calcolo.py
analisi/macro/clustering/confronto_kmeans_vs_gerarchico/excel_confronto.py
analisi/macro/clustering/confronto_kmeans_vs_gerarchico/grafici.py
analisi/macro/clustering/confronto_kmeans_vs_gerarchico/excel_abbinamenti.py
analisi/macro/clustering/confronto_kmeans_vs_gerarchico/grafici_interattivi.py
analisi/macro/clustering/confronto_kmeans_vs_gerarchico/stati.py
analisi/macro/clustering/confronto_kmeans_vs_gerarchico/confronto.py
tests/analisi/macro/clustering/confronto_kmeans_vs_gerarchico/
data/analysis/macronutrienti/clustering_confronto/
```
