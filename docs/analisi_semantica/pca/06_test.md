# Test

```bash
python -m pytest tests/analisi/semantica/pca -q
```

Nessun accesso al database: gli embedding sono sintetici (12 vettori a norma 1
in 20 dimensioni, con varianza concentrata nelle prime) e gli output sono
scritti in `tmp_path`.

| File | Marker | Cosa verifica |
| --- | --- | --- |
| `test_calcolo_pca_semantica.py` | `unit` | componenti per soglia, soglia raggiunta a meno degli arrotondamenti, soglia mai raggiunta, input e soglie non validi |
| `test_grafici_pca_semantica.py` | `unit` | PNG creati, N maggiore del numero di componenti, soglie non raggiunte, input non validi senza file creati |
| `test_pca_semantica.py` | `smoke` | tutti gli output e il loro contenuto (componenti = min(chiavi, dimensioni), ultima a varianza nulla, punteggi centrati, soglie ordinate), meno di due chiavi → `non_eseguito`, vettori uguali → `fallito`, riga di comando |

Esecuzione del 25 novembre 2026: 20 test superati in 6,6 s (wall-clock).
Regressione su `tests/analisi/macro/pca` e `tests/analisi/semantica` (codice
riusato): 123 test superati in 37,7 s.
