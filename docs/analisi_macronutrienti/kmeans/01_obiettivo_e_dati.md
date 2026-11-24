# Obiettivo e dati

## Obiettivo

Ottenere partizioni degli alimenti da K = 2 a K = 65 con il k-means e
confrontarle, file per file, con quelle del
[clustering gerarchico](../clustering_gerarchico/README.md) (linkage completo).

## Dati

Il caricamento è **lo stesso** del gerarchico: il modulo k-means usa
`carica_macronutrienti()` di `analisi/macro/clustering/gerarchico/caricamento.py`
senza modificarlo. Valgono quindi le regole descritte in
[Obiettivo e dati del gerarchico](../clustering_gerarchico/01_obiettivo_e_dati.md):

- solo alimenti non cotti (`cottura_alimento.stato_cottura = false`);
- esclusa la categoria `Bevande alcoliche`;
- proteine, lipidi e carboidrati disponibili in g per 100 g di parte edibile;
- tracce (`tr`) = 0,0001;
- alimenti con valori mancanti, negativi o non finiti esclusi e registrati in `errori.json`.

## Controllo di coerenza con il gerarchico

Prima di calcolare, lo script confronta l'insieme dei codici alimento con quello
della partizione in un cluster di
`data/analysis/macronutrienti/clustering_gerarchico/complete/fusioni_clustering.csv`:

| Esito (`verifica_alimenti_gerarchico` nel riepilogo) | Significato |
|---|---|
| `coincidono` | Stessi alimenti: il confronto tra i due metodi è valido. |
| `csv_gerarchico_assente` | Il CSV del gerarchico non esiste: k-means eseguito, confronto non garantito. |
| `non_richiesto` | Controllo disattivato (solo da codice, per esempio nei test). |

Se gli insiemi differiscono l'esecuzione si blocca
(`AlimentiDiversiDalGerarchicoError`) con stato `fallito`, senza scrivere il CSV
delle partizioni: va rieseguito il gerarchico o verificato il database.

---

[Indice del k-means](README.md)
