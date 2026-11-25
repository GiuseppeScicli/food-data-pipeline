# Test

```bash
python -m pytest tests/analisi/minerali/clustering/gerarchico -q
```

I dati sintetici (`tests/analisi/minerali/clustering/conftest.py`) hanno 24
alimenti in tre gruppi con profili diversi (latticini, legumi, salumi) più un
alimento estremo con sodio molto alto e ferro in tracce.

| File | Marker | Cosa verifica |
|---|---|---|
| `test_clustering_minerali.py` | `smoke` | Per `complete` e `ward`: tutti gli output (CSV, grafici, 23 dendrogrammi, errori, riepilogo), T = (n − 1)/n × 5 e scarto di T = W + B trascurabile, valori z con media 0 e deviazione standard 1; distanze di fusione uguali al linkage calcolato sugli z; Ward separa i tre gruppi a K = 3; metodo non previsto (`non_eseguito`), meno di due alimenti, minerale costante (`fallito`); riga di comando con `--tutti`. |
| `test_excel_cluster_minerali.py` | `smoke`, `unit` | Excel coerente con il CSV per entrambi i metodi; nel foglio K valori z e in mg dell'alimento, medie z e medie in mg per cluster ricalcolate; stessa standardizzazione della PCA; K non validi. |

Nessun test usa PostgreSQL: il caricamento è quello della PCA, già verificato
su SQLite in `tests/analisi/minerali/pca/`.

I test con dendrogrammi sono i più lenti (circa due minuti per l'intera
cartella `tests/analisi/minerali/clustering`, confronto compreso).

---

[Indice del clustering](README.md)
