# Test

```bash
python -m pytest tests/analisi/aminoacidi -q
```

I dati sintetici condivisi sono in `tests/analisi/aminoacidi/conftest.py`
(14 alimenti, di cui 2 con sole tracce).

| File | Marker | Cosa verifica |
|---|---|---|
| `test_caricamento_aminoacidi.py` | `integration` | Su SQLite in memoria: esclusione dei cotti, esclusione delle bevande alcoliche per categoria senza contarle come errori (`regression`), blocco per categoria da escludere inesistente, somme delle componenti, tracce a 0,0001 anche nelle somme, tracce contate per variabile se almeno una componente è in tracce (`regression`), alimento con sole tracce incluso e registrato, aminoacidi fuori selezione ignorati, esclusione con motivo per corpoaminoacidi assente, riga assente, valore vuoto e negativo, blocco per riga di cottura mancante, parametri non validi. |
| `pca/test_pca_aminoacidi.py` | `smoke` | Esecuzione completa su dati sintetici in una cartella temporanea: CSV, grafici, riepilogo, errori, varianza totale 9, valori z con media 0 e deviazione standard 1, statistiche descrittive con mediana e tracce per variabile, punteggi uguali per gli alimenti con sole tracce, stati `non_eseguito` e `fallito` (variabile costante), riga di comando. |

I test del clustering sono descritti in
[Test del clustering](../clustering_gerarchico/08_test.md).

Nessun test si collega a PostgreSQL: SQLite verifica le query, non il
comportamento specifico di PostgreSQL (per esempio la transazione di sola
lettura). Il calcolo della PCA standardizzata è coperto dai test della
[PCA dei minerali](../../analisi_minerali/pca/06_test.md), che restano la rete di
sicurezza del codice riusato.

---

[Indice della PCA](README.md)
