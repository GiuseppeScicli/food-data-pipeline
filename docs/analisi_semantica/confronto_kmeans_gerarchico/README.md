# Confronto k-means vs gerarchico (semantico)

Confronta, per ogni K da 2 a 65, le partizioni delle chiavi prodotte dal
[k-means semantico](../clustering_kmeans/README.md) e dal
[clustering gerarchico semantico](../clustering_gerarchico/README.md) (`complete`
di default). Usa gli indici del
[confronto dei macronutrienti](../../analisi_macronutrienti/confronto_kmeans_gerarchico/README.md)
(ARI, AMI, quota concordante, contingenze, abbinamenti con Jaccard) e aggiunge,
per ciascun metodo, W, R² e silhouette coseno.

Il modulo è in [`analisi/semantica/confronto_kmeans_vs_gerarchico/`](../../../analisi/semantica/confronto_kmeans_vs_gerarchico/)
e legge il database in sola lettura.

## Stato attuale

- Esecuzione del 25 novembre 2026 con `complete`: 464 chiavi, K = 2..65, partizioni
  verificate rispetto ai CSV dei due metodi.
- ARI moderato (0,25–0,49, massimo a K = 4), AMI buono da K = 7 (massimo 0,62 a K = 55).
- Silhouette coseno bassa per entrambi (0,06–0,15); k-means migliore fino a K ≈ 40,
  gerarchico migliore oltre K ≈ 45.
- 9 avvisi: a K = 54 e da 57 a 64 il W del k-means supera quello del gerarchico
  (ottimi locali del k-means).

## Indice

1. [Obiettivo e dati](01_obiettivo_e_dati.md).
2. [Metodo](02_metodo.md): indici di accordo, W, R², silhouette coseno.
3. [Risultati dell'esecuzione](03_risultati.md).
4. [Limiti e possibili estensioni](04_limiti_e_sviluppi.md).
5. [Esecuzione e output](05_esecuzione_e_output.md).
6. [Excel del confronto e degli abbinamenti](06_excel.md).
7. [Test](07_test.md).

## Comandi rapidi

```bash
python -m analisi.semantica.confronto_kmeans_vs_gerarchico.confronto
python -m analisi.semantica.confronto_kmeans_vs_gerarchico.confronto --metodo average
python -m pytest tests/analisi/semantica/confronto_kmeans_vs_gerarchico -q
```

## Componenti principali

```text
analisi/semantica/confronto_kmeans_vs_gerarchico/calcolo.py            W, R², silhouette coseno, similarità dei centroidi
analisi/semantica/confronto_kmeans_vs_gerarchico/confronto.py          punto d'ingresso, verifiche, output
analisi/semantica/confronto_kmeans_vs_gerarchico/excel_confronto.py    Excel degli indici
analisi/semantica/confronto_kmeans_vs_gerarchico/excel_abbinamenti.py  Excel delle coppie abbinate
analisi/semantica/confronto_kmeans_vs_gerarchico/grafici.py            ARI/AMI e qualità per K
tests/analisi/semantica/confronto_kmeans_vs_gerarchico/
data/analysis/semantica/clustering_confronto/<metodo>/
```
