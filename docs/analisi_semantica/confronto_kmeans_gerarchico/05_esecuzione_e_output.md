# Esecuzione e output

## Comandi

Dalla radice del repository (il database è letto in sola lettura). Conviene
eseguire prima i due clustering, così il confronto verifica le partizioni
rispetto ai loro CSV:

```bash
python -m analisi.semantica.clustering_gerarchico.clustering_gerarchico
python -m analisi.semantica.clustering_kmeans.clustering_kmeans
python -m analisi.semantica.confronto_kmeans_vs_gerarchico.confronto
python -m analisi.semantica.confronto_kmeans_vs_gerarchico.confronto --metodo average
```

| Opzione | Default | Significato |
| --- | --- | --- |
| `--metodo` | `complete` | linkage del gerarchico (`single`, `complete`, `average`, `weighted`) |
| `--k-min`, `--k-max` | 2, 65 | K confrontati (al massimo 65 colori e chiavi − 1) |
| `--modello` | `qwen3-embedding:4b` | modello degli embedding |
| `--csv-kmeans` | `data/analysis/semantica/clustering_kmeans/partizioni_kmeans.csv` | controllo delle partizioni k-means |
| `--csv-gerarchico` | `data/analysis/semantica/clustering_gerarchico/<metodo>/fusioni_clustering.csv` | controllo delle partizioni gerarchiche |
| `--cartella-output` | `data/analysis/semantica/clustering_confronto/<metodo>` | cartella dei risultati |

Il confronto ricalcola il k-means da K = 1 a 65: richiede qualche minuto.

## Output

```text
data/analysis/semantica/clustering_confronto/<metodo>/
  confronto_kmeans_gerarchico_K2_K65.xlsx   indici per K, matrici ARI e AMI, contingenze, metadati
  abbinamenti_cluster_K2_K65.xlsx           coppie abbinate affiancate, riepilogo delle coppie
  grafici/ari_ami_per_k.png                 ARI e AMI al variare di K
  grafici/qualita_per_k.png                 W e silhouette coseno dei due metodi al variare di K
  riepilogo.json                            parametri, verifiche, indici per K, avvisi, stato
```

`riepilogo.json` è scritto anche in caso di errore (`non_eseguito` o `fallito`).
Contiene, per ogni K, ARI, AMI, letture, quota concordante, W, R² e silhouette dei
due metodi, segnale `w_kmeans_maggiore` e numerosità; i K con ARI, AMI e
silhouette massimi; per ogni K le coppie abbinate con Jaccard e segnale di debolezza.
Nessun grafico 3D (vedi [Metodo del k-means semantico](../clustering_kmeans/02_metodo.md#nessun-grafico-3d)).

---

[Indice del confronto](README.md)
