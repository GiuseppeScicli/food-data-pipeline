# Test

```bash
python -m pytest tests/analisi/aminoacidi -q
```

| File | Marker | Cosa verifica |
|---|---|---|
| `clustering/gerarchico/test_clustering_aminoacidi.py` | `smoke`, `regression` | Esecuzione completa su dati sintetici: CSV delle fusioni e dei valori, grafici, dendrogrammi, riepilogo, errori (`conteggio_per_aminoacido`); statistiche descrittive con mediana e tracce per variabile; varianza totale (n − 1) / n × 9; alimenti con sole tracce uniti alla prima fusione a distanza zero; linkage ward con le distanze di SciPy; metodo non previsto rifiutato con stato `non_eseguito` (regressione); gerarchia invariata moltiplicando una variabile per una costante (e diversa sui valori grezzi); stati `non_eseguito` e `fallito`; riga di comando con `--cartella-base`, `--tutti` e rifiuto di `--metodo average`. |
| `clustering/gerarchico/test_excel_cluster_aminoacidi.py` | `smoke`, `unit` | Excel coerente con il CSV; colonne e valori z e originali dell'elenco; medie, varianze e medie originali del riepilogo, con W ricostruita dai cluster; stessa standardizzazione della PCA; CSV assente o diverso; `k_max` fuori intervallo; riga di comando `--tutti` con un Excel per linkage. |

Il confronto tra i due linkage ha i suoi test in
[Test del confronto](../confronto_complete_ward/07_test.md); le funzioni comuni
a minerali e aminoacidi sono provate in `tests/analisi/comune/`. I test del
caricamento e della PCA sono descritti in
[Test della PCA](../pca/06_test.md). Il codice riusato dai macronutrienti resta
coperto dai test di `tests/analisi/macro/clustering/gerarchico/`.

---

[Indice del clustering](README.md)
