# Test

```bash
python -m pytest tests/analisi/semantica/clustering_kmeans -q
```

Nessun accesso al database: i vettori sono sintetici (tre gruppi ben separati di
quattro chiavi, in `tests/analisi/semantica/conftest.py`, fixture `dati_chiavi`)
e gli output sono scritti in `tmp_path`.

| File | Marker | Cosa verifica |
| --- | --- | --- |
| `test_calcolo_kmeans_semantico.py` | `unit` | con K = 3 ritrova i gruppi; T = W + B; stessa partizione con vettori di norma qualsiasi; W uguale alla formula con i soli coseni; etichette conservate; K massimo e vettori nulli rifiutati; indicatori per cluster (chiavi, alimenti, rappresentante, coesione) |
| `test_esecuzione_kmeans_semantico.py` | `smoke`, `unit` | tutti i file prodotti e il loro contenuto (colonne rinominate, nessun centroide, metrica e nota nel riepilogo); K limitato a chiavi − 1; meno di tre chiavi e K non valido registrati come `non_eseguito`; controllo delle chiavi con il CSV del gerarchico (coincidono, assente, diverse con stato `fallito`); riga di comando |
| `test_excel_kmeans_semantico.py` | `unit`, `integration` | fogli, elenco e riepilogo per cluster, coerenza con il CSV, blocco con CSV diverso, K fuori intervallo, testo dell'origine dei cluster |

Esecuzione del 25 novembre 2026: 24 test superati in 17,8 s (wall-clock).
Regressione su `tests/analisi` (macro e semantica, `-m "not slow and not network"`):
312 test superati in 3 min 2 s.

---

[Indice del k-means semantico](README.md)
