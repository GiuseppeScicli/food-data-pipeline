# Clustering gerarchico sui macronutrienti

Questa analisi raggruppa gli alimenti dell'anagrafica CREA in base alla loro
composizione in tre macronutrienti (proteine, lipidi, carboidrati disponibili),
con un clustering gerarchico agglomerativo. La documentazione descrive le
**scelte statistiche** con le loro motivazioni e i loro limiti, come leggere gli
**indicatori** prodotti e l'**uso tecnico** del modulo.

Il modulo è in [`analisi/macro/clustering/gerarchico/`](../../../analisi/macro/clustering/gerarchico/)
e riproduce, in modo indipendente, il procedimento del clustering gerarchico
sul profilo nutrizionale usato in precedenza in un altro progetto, con i dati
letti direttamente dal database.

## Stato attuale

- Versione 2: tre variabili (g per 100 g), distanza euclidea, linkage completo,
  nessuna standardizzazione.
- Alimenti: 900 in anagrafica, 121 cotti e 13 bevande alcoliche esclusi,
  **766 usati**, nessuno escluso per dati mancanti.
- Scomposizione della varianza T = W + B verificata a tutte le 765 fusioni.
- Output dell'ultima esecuzione (23 novembre 2026, `nutrizione_db`): CSV delle
  fusioni, 3 grafici degli indicatori, 64 dendrogrammi (K = 2..65) ed Excel delle
  divisioni da K = 2 a 65 (con varianze per cluster, generato il 24 novembre 2026).
- La scelta di K e l'interpretazione dei gruppi restano da fare: gli indicatori
  sono in [Risultati](04_risultati.md).

## Indice

1. [Obiettivo e dati](01_obiettivo_e_dati.md): alimenti inclusi ed esclusi,
   variabili, tracce, dati mancanti.
2. [Metodo](02_metodo.md): standardizzazione, distanza, linkage.
3. [Indicatori e come leggerli](03_indicatori.md): distanze, varianze,
   bilanciamento, scelta di K, numerazione dei cluster, lettura dall'alto.
4. [Risultati dell'esecuzione](04_risultati.md): conteggi, statistiche,
   indicatori, cluster a K = 6, divisioni da 2 a 16.
5. [Limiti e possibili estensioni](05_limiti_e_sviluppi.md), con la storia
   delle versioni.
6. [Esecuzione e output](06_esecuzione_e_output.md): comandi, struttura del
   modulo, file prodotti, colonne del CSV.
7. [Excel delle divisioni](07_excel_divisioni.md): fogli, varianze per cluster, controlli, comando.
8. [Test](08_test.md).

I file da 1 a 5 descrivono le scelte e i risultati; i file da 6 a 8 l'uso del
modulo. A ogni nuova esecuzione vanno aggiornati questo stato,
[Risultati](04_risultati.md) e, se cambiano le scelte, la storia delle versioni.

## Comandi rapidi

```bash
python -m analisi.macro.clustering.gerarchico.clustering_gerarchico
python -m analisi.macro.clustering.gerarchico.excel_cluster
python -m pytest tests/analisi -q
```

## Componenti principali

```text
analisi/macro/clustering/gerarchico/caricamento.py
analisi/macro/clustering/gerarchico/calcolo.py
analisi/macro/clustering/gerarchico/grafici.py
analisi/macro/clustering/gerarchico/palette.py
analisi/macro/clustering/gerarchico/clustering_gerarchico.py
analisi/macro/clustering/gerarchico/excel_cluster.py
tests/analisi/macro/clustering/gerarchico/
data/analysis/macronutrienti/clustering_gerarchico/<metodo>/
```
