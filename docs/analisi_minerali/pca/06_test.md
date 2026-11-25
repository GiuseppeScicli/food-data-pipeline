# Test

```bash
python -m pytest tests/analisi/minerali/pca -q
```

| File | Marker | Cosa verifica |
|---|---|---|
| `test_calcolo_pca_minerali.py` | `unit` | Standardizzazione (media 0, deviazione standard 1, caso calcolato a mano); varianze spiegate uguali agli autovalori della matrice di correlazione e varianza totale uguale al numero di variabili; risultato invariato cambiando unità di misura; senza standardizzazione la variabile più ampia dominerebbe; correlazioni variabile–componente; blocco per variabile costante; input non validi. |
| `test_grafici_pca_minerali.py` | `unit` | Biplot e grafico della varianza creati; biplot 3D con titolo e nota "standardizzati", nessuna voce di imputazione, valori in mg al passaggio del mouse. |
| `test_caricamento_pca_minerali.py` | `integration` | Su SQLite in memoria: esclusione dei cotti, tracce a 0,0001 senza esclusione, minerali fuori selezione ignorati, esclusione con motivo per corpominerale assente, riga assente, valore vuoto e negativo, blocco per riga di cottura mancante, parametri non validi. |
| `test_pca_minerali.py` | `smoke` | Esecuzione completa su dati sintetici in una cartella temporanea (CSV, grafici, riepilogo, errori, varianza totale 5), biplot 3D saltato con due minerali, stati `non_eseguito` e `fallito` (minerale costante), riga di comando. |

In `tests/analisi/macro/pca/test_grafici_interattivi_pca.py` un test
`regression` verifica che la nota predefinita del biplot 3D dei
macronutrienti sia invariata e che `nota_valori` la sostituisca.

Nessun test si collega a PostgreSQL: SQLite verifica le query, non il
comportamento specifico di PostgreSQL (per esempio la transazione di sola
lettura).

---

[Indice della PCA](README.md)
