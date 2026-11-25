# Clustering gerarchico sui minerali

Questa analisi raggruppa gli alimenti non cotti dell'anagrafica CREA in base al
contenuto di cinque minerali (calcio, ferro, fosforo, potassio, sodio), con un
clustering gerarchico agglomerativo e due metodi di fusione: **complete**
(come nei macronutrienti) e **ward**. Segue il
[clustering gerarchico dei macronutrienti](../../analisi_macronutrienti/clustering_gerarchico/README.md)
e ne riusa calcolo degli indicatori, grafici, dendrogrammi e verifiche
dell'Excel; le variabili sono **standardizzate**, come nella
[PCA dei minerali](../pca/README.md), e gli alimenti sono gli stessi della PCA.
Le partizioni dei due metodi sono confrontate nel
[confronto complete vs ward](../confronto_complete_ward/README.md).

Il modulo è in [`analisi/minerali/clustering/gerarchico/`](../../../analisi/minerali/clustering/gerarchico/)
e legge i dati direttamente dal database, in sola lettura.

## Stato attuale

- Versione 1: cinque minerali standardizzati, distanza euclidea, linkage
  complete e ward.
- Alimenti: gli stessi della PCA, **484 usati**; 121 cotti e 295 esclusi per dati.
- Scomposizione della varianza T = W + B verificata a tutte le 483 fusioni,
  per entrambi i metodi.
- Output dell'ultima esecuzione (25 novembre 2026), per metodo: CSV delle
  fusioni, CSV dei valori originali e standardizzati, 3 grafici degli
  indicatori, 64 dendrogrammi (K = 2..65) ed Excel delle divisioni da K = 2 a 65.
- Complete stacca prima gli alimenti estremi (milza di bovini, salsa di soia e
  minestrone liofilizzato, latticini molto ricchi di calcio) e tiene un gruppo di
  339 alimenti fino a K = 16; Ward forma subito gruppi per tipo di alimento
  (a K = 6: vegetali, legumi e frutta secca, formaggi, salumi, carni e pesce,
  milza). La scelta di K resta da fare: vedi [Risultati](04_risultati.md).

## Indice

1. [Obiettivo e dati](01_obiettivo_e_dati.md).
2. [Metodo](02_metodo.md): standardizzazione, distanza, complete e ward.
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
python -m analisi.minerali.clustering.gerarchico.clustering_gerarchico --tutti
python -m analisi.minerali.clustering.gerarchico.excel_cluster --tutti
python -m pytest tests/analisi/minerali/clustering/gerarchico -q
```

## Componenti principali

```text
analisi/minerali/clustering/gerarchico/clustering_gerarchico.py
analisi/minerali/clustering/gerarchico/excel_cluster.py
tests/analisi/minerali/clustering/gerarchico/
data/analysis/minerali/clustering_gerarchico/{complete,ward}/
```
