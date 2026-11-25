# Test

```bash
python -m pytest tests/analisi/vitamine -q
```

| File | Marker | Cosa verifica |
|---|---|---|
| `clustering/gerarchico/test_clustering_vitamine.py` | `smoke`, `regression` | Esecuzione completa su dati sintetici: CSV delle fusioni e dei valori, grafici, dendrogrammi, riepilogo, errori (`conteggio_per_vitamina`); statistiche descrittive con mediana e tracce per vitamina; varianza totale (n − 1) / n × 5; alimenti con sole tracce uniti alla prima fusione a distanza zero; linkage ward con le distanze di SciPy; metodo non previsto rifiutato con stato `non_eseguito` (regressione); gerarchia invariata moltiplicando la Vitamina A RE per 1000 (e diversa sui valori grezzi); stati `non_eseguito` e `fallito`; riga di comando con `--cartella-base`, `--tutti` e rifiuto di `--metodo average`. |
| `clustering/gerarchico/test_excel_cluster_vitamine.py` | `smoke`, `unit` | Excel coerente con il CSV; colonne e valori z e originali dell'elenco, con le unità per 100 g (mg e µg); medie, varianze e medie originali del riepilogo, con W ricostruita dai cluster; stessa standardizzazione della PCA; CSV assente o diverso; `k_max` fuori intervallo; riga di comando `--tutti` con un Excel per linkage. |

Il confronto tra i due linkage ha i suoi test in
[Test del confronto](../confronto_complete_ward/07_test.md); le funzioni comuni
a minerali, aminoacidi e vitamine sono provate in `tests/analisi/comune/`. I test del
caricamento e della PCA sono descritti in
[Test della PCA](../pca/06_test.md). Il codice riusato dai macronutrienti resta
coperto dai test di `tests/analisi/macro/clustering/gerarchico/`.

---

[Indice del clustering](README.md)
