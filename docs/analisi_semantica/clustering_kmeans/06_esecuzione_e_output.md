# Esecuzione e output

## Comandi

Dalla radice del repository (il database è letto in sola lettura):

```bash
python -m analisi.semantica.clustering_kmeans.clustering_kmeans
python -m analisi.semantica.clustering_kmeans.excel_cluster
```

Opzioni di `clustering_kmeans`:

| Opzione | Default | Significato |
| --- | --- | --- |
| `--k-max` | 65 | K massimo di calcolo, CSV e grafici (limitato a chiavi − 1) |
| `--modello` | `qwen3-embedding:4b` | modello degli embedding |
| `--csv-gerarchico` | `data/analysis/semantica/clustering_gerarchico/complete/fusioni_clustering.csv` | CSV per il controllo delle chiavi |
| `--cartella-output` | `data/analysis/semantica/clustering_kmeans` | cartella dei risultati |

Opzioni di `excel_cluster`: `--k-min` (2), `--k-max` (65), `--modello`, `--cartella`.

## Output

```text
data/analysis/semantica/clustering_kmeans/
  partizioni_kmeans.csv         una riga per K = 1..65 con indicatori e composizione
  errori.json                   chiavi escluse con il motivo
  riepilogo.json                parametri, metrica, conteggi, avvisi, partizioni, stato
  grafici/indicatori_varianza.png
  grafici/indicatori_bilanciamento.png
  partizioni/composizione_cluster_K2_K65_kmeans.xlsx
```

Colonne del CSV oltre agli indicatori per K ([Indicatori](03_indicatori.md)):
`numero_alimenti_per_cluster`, `similarita_media_per_cluster`,
`rappresentante_per_cluster`, `composizione_cluster` (identificativi delle chiavi)
e `nomi_composizione_cluster`. Le liste sono scritte come testo Python, leggibile
con `ast.literal_eval`.

`riepilogo.json` è scritto anche in caso di errore, con `stato` `non_eseguito`
(parametri o dati insufficienti) o `fallito` (errore durante il calcolo, con il
motivo). In `partizioni` riporta per ogni K, W, R², iterazioni, chiavi che
cambiano cluster e gli indicatori di ogni cluster.

---

[Indice del k-means semantico](README.md)
