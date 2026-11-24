# Test

```bash
python -m pytest tests/analisi/macro/clustering/kmeans -q
```

I dati sintetici (`conftest.py`) sono 30 alimenti in tre gruppi ben separati.

| File | Marker | Cosa verifica |
|---|---|---|
| `test_calcolo_kmeans.py` | `unit` | Allineamento delle etichette su casi costruiti a mano (numeri conservati, cluster nuovo = K, massima sovrapposizione totale, rifiuto di input non validi); origine dei cluster; T = W + B, W ≤ inerzia/n, K = 1; variazioni di W definite come nel gerarchico; numerazione coerente con K − 1; riproducibilità con lo stesso seme; `k_max` non valido; punti duplicati; avvisi su W. |
| `test_grafici_kmeans.py` | `unit`, `regression` | I due gruppi riusano quelli del gerarchico; grafici salvati con asse e tacche da 1 a K massimo; percorsi mancanti e `k_massimo` non valido; grafico 3D (tracce per K, passi del cursore, visibilità, scala uguale, vista conservata, titoli e linee degli assi neri con l'unità). Regressione: `grafici_indicatori` del gerarchico senza parametri nuovi produce ancora i tre grafici. |
| `test_excel_kmeans.py` | `unit`, `integration`, `smoke` | Partizioni incoerenti rifiutate (alimento duplicato, cluster mancante, numerazione errata); struttura dei fogli, valori del Riepilogo, colori, colonna Origine; varianze per nutriente, varianza e deviazione standard totali ricalcolate e W come media pesata; Excel fino a K = 5 coerente con un CSV calcolato fino a K = 8 e blocco se il CSV differisce; nome `_kmeans.xlsx`; CSV assente segnalato; riga di comando. |
| `test_clustering_kmeans.py` | `smoke` | Esecuzione completa in una cartella temporanea; CSV fino a K massimo e grafico 3D fermo a K = 16; costanti di K uguali a quelle del gerarchico (65 e 2..65) e `K_MAX_3D` = 16; controllo degli alimenti con il gerarchico (coincidono, diversi → blocco, CSV assente); stati `non_eseguito` e `fallito`; riga di comando. |

Nessun test si collega a un database: il calcolo riceve i dati già caricati e
il caricamento è quello del gerarchico, già coperto dai suoi test.

---

[Indice del k-means](README.md)
