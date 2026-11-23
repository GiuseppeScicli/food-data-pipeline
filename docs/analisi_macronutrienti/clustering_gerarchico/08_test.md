# Test

```bash
python -m pytest tests/analisi -q
```

| File | Marker | Cosa verifica |
|---|---|---|
| `test_calcolo_macronutrienti.py` | `unit` | Varianze su casi calcolati a mano, T = W + B e suo fallimento, numerosità, fusioni e numerazione dei cluster, nomi. |
| `test_caricamento_macronutrienti.py` | `integration` | Su SQLite in memoria: esclusione dei cotti e delle bevande alcoliche (contate a parte, non come errori), nutrienti non selezionati ignorati, tracce, motivi di esclusione, blocco per riga di cottura mancante, categoria inesistente o nutriente assente dal catalogo. |
| `test_clustering_macronutrienti.py` | `smoke` | Esecuzione completa su dati sintetici in una cartella temporanea, stati `non_eseguito` e `fallito`, riga di comando. |
| `test_excel_cluster.py` | `unit`, `smoke` | Storia delle divisioni su un caso calcolato a mano; rifiuto di storie incoerenti; Excel generato e coerente con il CSV (fogli, numerazione, colori, conteggi); CSV assente segnalato; CSV diverso blocca senza scrivere; riga di comando. |

Nessun test si collega a PostgreSQL: SQLite verifica le query, non il
comportamento specifico di PostgreSQL (per esempio la transazione di sola
lettura).

---

[Indice del clustering gerarchico](README.md)
