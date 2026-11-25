# Test

```bash
python -m pytest tests/analisi/aminoacidi -q
```

| File | Marker | Cosa verifica |
|---|---|---|
| `clustering/gerarchico/test_clustering_aminoacidi.py` | `smoke` | Esecuzione completa su dati sintetici: CSV delle fusioni e dei valori, grafici, dendrogrammi, riepilogo, errori; varianza totale (n − 1) / n × 9; alimenti con sole tracce uniti alla prima fusione a distanza zero; gerarchia invariata moltiplicando una variabile per una costante (e diversa sui valori grezzi); stati `non_eseguito` e `fallito`; riga di comando. |
| `clustering/gerarchico/test_excel_cluster_aminoacidi.py` | `smoke`, `unit` | Excel coerente con il CSV; colonne e valori z e originali dell'elenco; medie, varianze e medie originali del riepilogo, con W ricostruita dai cluster; stessa standardizzazione della PCA; CSV assente o diverso; `k_max` fuori intervallo. |

I test del caricamento e della PCA sono descritti in
[Test della PCA](../pca/06_test.md). Il codice riusato dai macronutrienti resta
coperto dai test di `tests/analisi/macro/clustering/gerarchico/`.

---

[Indice del clustering](README.md)
