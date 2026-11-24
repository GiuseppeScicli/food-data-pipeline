# Obiettivo e dati

## Obiettivo

Quantificare, per ogni K da 2 a 65, quanto le partizioni del k-means e del
clustering gerarchico (linkage completo) raggruppano gli alimenti nello stesso
modo, indipendentemente dalla numerazione dei cluster. È lo sviluppo previsto
nei [limiti del k-means](../kmeans/05_limiti_e_sviluppi.md), realizzato come
analisi a sé con un proprio Excel e un proprio grafico.

## Dati e partizioni

- Dati: `carica_macronutrienti()` del gerarchico, senza modifiche (alimenti non
  cotti, esclusa la categoria `Bevande alcoliche`, proteine, lipidi e
  carboidrati disponibili in g per 100 g; vedi
  [Obiettivo e dati del gerarchico](../clustering_gerarchico/01_obiettivo_e_dati.md)).
- Partizioni k-means: `costruisci_partizioni` di `kmeans/excel_cluster.py`, con
  gli stessi parametri dello script del k-means (`n_init = 50`,
  `random_state = 42`). Sono le partizioni dell'Excel del k-means, con la stessa
  numerazione e gli stessi colori.
- Partizioni gerarchiche: `costruisci_storia` di `gerarchico/excel_cluster.py`
  con linkage `complete`. Sono le partizioni dell'Excel del gerarchico.

Le partizioni sono **ricalcolate** dai dati, non lette dai file salvati: il
confronto non dipende dal formato dei CSV. I file salvati servono come controllo.

## Controlli prima del confronto

1. A ogni K ogni metodo ha K cluster non vuoti e ogni alimento compare in un
   solo cluster (verifiche degli Excel dei due metodi, riusate).
2. I due metodi coprono esattamente gli stessi alimenti
   (`PartizioniNonConfrontabiliError` altrimenti).
3. Le composizioni coincidono con i CSV salvati dai due metodi:

| Esito (`verifiche` nel riepilogo) | Significato |
|---|---|
| `coincide` | Le partizioni ricalcolate sono quelle già salvate e documentate. |
| `assente` | Il CSV non esiste: confronto eseguito, la mancanza è segnalata. |
| `non_richiesto` | Controllo disattivato (solo da codice, per esempio nei test). |

Se un CSV esiste ma differisce, l'esecuzione si blocca con stato `fallito` senza
scrivere Excel né grafico: i dati sono cambiati dall'ultima esecuzione di quel
metodo, che va rieseguito prima del confronto.

---

[Indice del confronto](README.md)
