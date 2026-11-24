# Test

```bash
python -m pytest tests/analisi/semantica -q
```

I test non usano Ollama, la rete né il database operativo: il modello è
sostituito da un client finto, le chiavi da un SQLite in memoria e gli output
sono scritti in `tmp_path`.

| File | Marker | Cosa verifica |
| --- | --- | --- |
| `test_caricamento_chiavi_embedding.py` | `integration` (SQLite), `unit`, `regression` | query delle chiavi, conteggio degli alimenti, esclusioni con motivo; "Dolce verde" (descrizione `NULL`) esclusa |
| `test_calcolo_embedding.py` | `unit` | template del testo, impronta, normalizzazione L2 e rifiuto di vettori non validi, scelta delle chiavi da riusare |
| `test_esecuzione_embedding.py` | `unit`, `regression` | file prodotti e loro contenuto, float32 a norma 1, riuso e ricalcolo delle sole chiavi modificate, ricalcolo completo con digest diverso, parquet precedente intatto dopo un errore, righe di avanzamento nel terminale |
| `test_client_ollama.py` | `unit` | digest del modello, messaggi per server spento e modello assente, numero di vettori incoerente |

Non c'è un test con il modello reale: il primo lancio con Ollama fa da verifica
end-to-end e il suo esito è nel `riepilogo.json`.

Esecuzione del 24 novembre 2026: 32 test superati in 3,5 s (wall-clock).
