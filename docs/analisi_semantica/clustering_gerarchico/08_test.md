# Test

```bash
python -m pytest tests/analisi/semantica/clustering_gerarchico -q
```

Nessun accesso al database operativo: i vettori sono sintetici (tre gruppi ben
separati di 3, 4 e 2 chiavi, in `conftest.py`) o letti da SQLite in memoria; gli
output sono scritti in `tmp_path`.

| File | Marker | Cosa verifica |
| --- | --- | --- |
| `test_calcolo_clustering_semantico.py` | `unit` | i quattro metodi ritrovano i gruppi; altezze uguali alle distanze coseno; indipendenza dalla norma; metodi euclidei rifiutati; vettori non validi; similarità, statistiche e indicatori dei cluster (rappresentante, cluster di una chiave) |
| `test_caricamento_clustering_semantico.py` | `integration` (SQLite), `regression` | vettori normalizzati e ordinati, numero di alimenti, lettura per modello, esclusione di "Dolce verde", blocco per embedding non allineati, impronta, digest e dimensioni incoerenti, vettore nullo, modello assente |
| `test_esecuzione_clustering_semantico.py` | `unit` | tutti i file prodotti e il loro contenuto, partizioni e indicatori nel riepilogo, numero di dendrogrammi, K limitato al numero di chiavi (con il default 65), metodo non ammesso, errore registrato come `fallito` |
| `test_default_clustering_semantico.py` | `unit` | K massimo predefinito 65 (uguale ai colori della palette) per clustering ed Excel, nome dell'Excel K2_K65, default passati dalla riga di comando, margine inferiore dei dendrogrammi che cresce con le righe di legenda |
| `test_excel_clustering_semantico.py` | `unit` | fogli, elenco e riepilogo per cluster, coerenza con il CSV, blocco con CSV diverso, ogni chiave in un solo cluster, K fuori intervallo |

Esecuzione del 25 novembre 2026: 44 test superati in 36 s (wall-clock; la
maggior parte del tempo è la creazione dei PNG). Suite veloce completa
(`-m "not slow and not network"`): 663 test superati in 3 min 53 s.
