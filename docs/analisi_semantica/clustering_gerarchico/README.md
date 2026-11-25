# Clustering gerarchico semantico delle chiavi

Raggruppa le chiavi degli alimenti in base al loro embedding (nome + descrizione
del sapore) con un clustering gerarchico agglomerativo e la **distanza coseno**.
Segue struttura, output e convenzioni del
[clustering gerarchico dei macronutrienti](../../analisi_macronutrienti/clustering_gerarchico/README.md),
di cui riusa il calcolo delle fusioni, degli indicatori e della storia delle divisioni.

Il modulo è in [`analisi/semantica/clustering_gerarchico/`](../../../analisi/semantica/clustering_gerarchico/)
e legge il database in sola lettura (tabelle `chiave`, `embedding_chiave`, `chiave_alimento`).

## Stato attuale

- Versione 2: 464 chiavi (899 alimenti), modello `qwen3-embedding:4b`,
  distanza coseno, linkage `complete`, partizioni da K = 2 a K = 65.
- Esclusa "Dolce verde" (senza descrizione, 1 alimento).
- Scomposizione T = W + B verificata a ogni fusione (scarto massimo 5,6 · 10⁻¹⁶).
- Output dell'ultima esecuzione (25 novembre 2026): CSV delle fusioni, 64
  dendrogrammi, 3 grafici degli indicatori, Excel `composizione_cluster_K2_K65_gerarchico.xlsx`
  (65 fogli).

## Indice

1. [Obiettivo e dati](01_obiettivo_e_dati.md): chiavi, embedding, esclusioni e blocchi.
2. [Metodo](02_metodo.md): distanza coseno, linkage, legame con le varianze.
3. [Indicatori](03_indicatori.md): indicatori delle fusioni e dei cluster.
4. [Risultati dell'esecuzione](04_risultati.md).
5. [Limiti e possibili estensioni](05_limiti_e_sviluppi.md), con la storia delle versioni.
6. [Esecuzione e output](06_esecuzione_e_output.md).
7. [Excel delle partizioni](07_excel.md).
8. [Test](08_test.md).

A ogni nuova esecuzione vanno aggiornati questo stato e i [Risultati](04_risultati.md).

## Comandi rapidi

```bash
python -m analisi.semantica.clustering_gerarchico.clustering_gerarchico
python -m analisi.semantica.clustering_gerarchico.excel_cluster
python -m pytest tests/analisi/semantica/clustering_gerarchico -q
```

## Componenti principali

```text
analisi/semantica/clustering_gerarchico/caricamento.py          lettura e verifica degli embedding
analisi/semantica/clustering_gerarchico/calcolo.py              linkage coseno, similarità, indicatori dei cluster
analisi/semantica/clustering_gerarchico/grafici.py              dendrogrammi con i nomi, etichette coseno
analisi/semantica/clustering_gerarchico/clustering_gerarchico.py punto d'ingresso e output
analisi/semantica/clustering_gerarchico/excel_cluster.py        Excel delle partizioni
tests/analisi/semantica/clustering_gerarchico/
data/analysis/semantica/clustering_gerarchico/<metodo>/
```
