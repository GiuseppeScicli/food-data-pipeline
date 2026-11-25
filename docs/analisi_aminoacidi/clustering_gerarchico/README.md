# Clustering gerarchico sugli aminoacidi essenziali

Questa analisi raggruppa gli alimenti non cotti dell'anagrafica CREA in base al
profilo degli aminoacidi essenziali (nove variabili, g per 100 g di proteine),
con un clustering gerarchico agglomerativo. Segue il
[clustering gerarchico dei macronutrienti](../../analisi_macronutrienti/clustering_gerarchico/README.md)
e ne riusa calcolo degli indicatori, grafici, dendrogrammi e verifiche
dell'Excel, con una differenza di metodo: le variabili sono **standardizzate**,
come nella [PCA degli aminoacidi](../pca/README.md).

Il modulo è in [`analisi/aminoacidi/clustering/gerarchico/`](../../../analisi/aminoacidi/clustering/gerarchico/)
e legge i dati direttamente dal database, in sola lettura.

## Stato attuale

- Versione 1: nove variabili standardizzate, distanza euclidea, linkage completo.
- Alimenti: gli stessi della PCA, **154 usati** (di cui 12 bevande alcoliche
  con sole tracce); 121 cotti e 625 esclusi per dati.
- Scomposizione della varianza T = W + B verificata a tutte le 153 fusioni.
- Output dell'ultima esecuzione (25 novembre 2026): CSV delle fusioni, CSV dei
  valori originali e standardizzati, 3 grafici degli indicatori, 64
  dendrogrammi (K = 2..65) ed Excel delle divisioni da K = 2 a 65.
- La prima divisione separa le 12 bevande (R² = 0,60). La scelta di K e
  l'interpretazione dei gruppi restano da fare: gli indicatori sono in
  [Risultati](04_risultati.md).

## Indice

1. [Obiettivo e dati](01_obiettivo_e_dati.md).
2. [Metodo](02_metodo.md): standardizzazione, distanza, linkage.
3. [Indicatori](03_indicatori.md).
4. [Risultati dell'esecuzione](04_risultati.md).
5. [Limiti e possibili estensioni](05_limiti_e_sviluppi.md), con la storia
   delle versioni.
6. [Esecuzione e output](06_esecuzione_e_output.md).
7. [Excel delle divisioni](07_excel_divisioni.md).
8. [Test](08_test.md).

A ogni nuova esecuzione vanno aggiornati questo stato e [Risultati](04_risultati.md).

## Comandi rapidi

```bash
python -m analisi.aminoacidi.clustering.gerarchico.clustering_gerarchico
python -m analisi.aminoacidi.clustering.gerarchico.excel_cluster
python -m pytest tests/analisi/aminoacidi -q
```

## Componenti principali

```text
analisi/aminoacidi/caricamento.py
analisi/aminoacidi/comune.py
analisi/aminoacidi/clustering/gerarchico/clustering_gerarchico.py
analisi/aminoacidi/clustering/gerarchico/excel_cluster.py
tests/analisi/aminoacidi/clustering/gerarchico/
data/analysis/aminoacidi/clustering_gerarchico/complete/
```
