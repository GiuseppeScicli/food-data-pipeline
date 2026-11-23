# Test

```bash
python -m pytest tests/analisi/macro/pca -q
```

| File | Marker | Cosa verifica |
|---|---|---|
| `test_calcolo_pca.py` | `unit` | Mediana per categoria su casi calcolati a mano, nessun uso di altre categorie, blocco se una categoria non ha valori osservati, input non validi; PCA su un caso noto senza standardizzazione (quote 80 % e 20 %, non 50 % e 50 %), somma delle varianze uguale alla varianza totale, punteggi coerenti con i loadings, componenti ortonormali; fattore delle frecce; gruppi di punti da etichettare, con la regressione sugli oli coincidenti. |
| `test_caricamento_pca.py` | `integration` | Su SQLite in memoria: esclusione dei cotti, bevande alcoliche incluse, fibra mancante (riga assente o senza valore) lasciata da imputare senza escludere l'alimento, tracce non imputate, fibra negativa e altri nutrienti mancanti esclusi con il motivo, blocco per riga di cottura mancante, nutriente assente dal catalogo e parametri non validi. |
| `test_pca_macronutrienti.py` | `smoke` | Esecuzione completa su dati sintetici in una cartella temporanea (CSV, grafici, riepilogo, imputazioni), stati `non_eseguito` e `fallito` (categoria senza fibra osservata), riga di comando. |

Nessun test si collega a PostgreSQL: SQLite verifica le query, non il
comportamento specifico di PostgreSQL (per esempio la transazione di sola
lettura).

---

[Indice della PCA](README.md)
