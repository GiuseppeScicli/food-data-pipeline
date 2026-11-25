# Esecuzione e output

## Prerequisiti

Embedding importati nel database e allineati alle chiavi: il controllo
`python -m database.checks.verifica_embedding_chiavi` deve essere superato.

## Comandi

Dalla radice del repository:

```bash
python -m analisi.semantica.clustering_gerarchico.clustering_gerarchico
python -m analisi.semantica.clustering_gerarchico.excel_cluster
```

| Opzione | Default | Significato |
| --- | --- | --- |
| `--metodo` | `complete` | `single`, `complete`, `average` o `weighted` |
| `--modello` | `qwen3-embedding:4b` | modello degli embedding da leggere |
| `--k-max` | `65` | numero massimo di cluster per dendrogrammi, grafici e partizioni |
| `--cartella-output` | `data/analysis/semantica/clustering_gerarchico/<metodo>` | cartella dei risultati |

L'Excel accetta `--k-min`, `--k-max`, `--metodo`, `--modello` e `--cartella-metodo`;
va generato dopo il clustering, con cui confronta le composizioni.

## File prodotti

In `data/analysis/semantica/clustering_gerarchico/<metodo>/`:

| File | Contenuto |
| --- | --- |
| `fusioni_clustering.csv` | una riga per fusione: cluster uniti (id e nomi), distanza coseno, W, B, T, composizione, bilanciamento |
| `errori.json` | chiavi escluse con il motivo e numero di alimenti |
| `riepilogo.json` | stato, parametri, modello e digest, conteggi, similarità tra le coppie, varianza totale, verifica T = W + B, partizioni da K = 2 al massimo con indicatori per cluster |
| `grafici/indicatori_distanze.png` | distanza coseno di fusione e sue variazioni al variare di K |
| `grafici/indicatori_varianza.png` | varianza intracluster e sue variazioni |
| `grafici/indicatori_bilanciamento.png` | numerosità dei cluster |
| `dendrogrammi/dendrogramma_{K}_cluster.png` | K = 2..65, nomi delle chiavi colorati per cluster; legenda sotto i nomi, su 17 colonne |
| `fusioni_clustering/composizione_cluster_K2_K65_gerarchico.xlsx` | vedi [Excel](07_excel.md) |

`riepilogo.json` ed `errori.json` vengono scritti anche quando l'esecuzione
fallisce (stato `fallito` o `non_eseguito`). Gli output di cartelle diverse per
metodo non si sovrascrivono; quelli dell'embedding, in `data/analysis/semantica/`,
non vengono toccati.

I dendrogrammi sono larghi (circa 7 600 pixel) per rendere leggibili i 464 nomi:
vanno aperti con lo zoom.

Il margine sotto l'asse dipende dalle righe di legenda richieste dal K massimo
dell'esecuzione (K cluster più la voce dei collegamenti, 17 per riga: 4 righe
con K = 65) ed è lo stesso per tutti i K, così assi e dimensioni restano
confrontabili tra un dendrogramma e l'altro.
