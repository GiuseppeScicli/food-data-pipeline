# Test

```bash
python -m pytest tests/analisi/vitamine -q
```

I dati sintetici condivisi sono in `tests/analisi/vitamine/conftest.py`
(14 alimenti, di cui 2 con sole tracce, con scale simili a quelle reali: decimi
di mg per le vitamine B, centinaia di µg per la Vitamina A RE, decine di mg per
la Vitamina C).

| File | Marker | Cosa verifica |
|---|---|---|
| `test_caricamento_vitamine.py` | `integration` (più `regression` e `unit`) | Su SQLite in memoria: esclusione dei cotti, tracce a 0,0001 contate per vitamina, alimento con sole tracce incluso e registrato, vitamine fuori selezione ignorate, nessuna categoria esclusa, esclusione con motivo per corpovitamine assente, riga assente, valore vuoto e negativo, blocco per riga di cottura mancante, parametri non validi; nomi delle vitamine identici al database, con la μ greca (`regression`); etichette per 100 g con il simbolo µ (`unit`). |
| `pca/test_pca_vitamine.py` | `smoke` | Esecuzione completa su dati sintetici in una cartella temporanea: CSV, grafici, riepilogo, errori (`conteggio_per_vitamina`), varianza totale 5, valori z con media 0 e deviazione standard 1, statistiche descrittive con mediana e tracce per vitamina, punteggi uguali per gli alimenti con sole tracce, stati `non_eseguito` e `fallito` (variabile costante), riga di comando. |

I test del clustering sono descritti in
[Test del clustering](../clustering_gerarchico/08_test.md).

Nessun test si collega a PostgreSQL: SQLite verifica le query, non il
comportamento specifico di PostgreSQL (per esempio la transazione di sola
lettura). Il calcolo della PCA standardizzata è coperto dai test della
[PCA dei minerali](../../analisi_minerali/pca/06_test.md), che restano la rete di
sicurezza del codice riusato.

---

[Indice della PCA](README.md)
