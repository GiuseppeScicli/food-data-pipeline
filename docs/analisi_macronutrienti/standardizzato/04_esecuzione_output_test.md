# Esecuzione, output e test

## Comandi

Dalla radice del repository (il database è letto in sola lettura):

```bash
python -m analisi.macro.standardizzato.esegui_tutto
```

esegue in ordine PCA, gerarchico complete con Excel, k-means con Excel e
confronto, leggendo i dati una volta. I singoli passi:

```bash
python -m analisi.macro.standardizzato.pca
python -m analisi.macro.standardizzato.clustering_gerarchico          # --metodo ward, --senza-excel
python -m analisi.macro.standardizzato.clustering_kmeans              # --senza-excel
python -m analisi.macro.standardizzato.confronto
python -m analisi.macro.standardizzato.excel_gerarchico               # solo l'Excel
python -m analisi.macro.standardizzato.excel_kmeans                   # solo l'Excel
```

Il k-means controlla che gli alimenti coincidano con quelli del gerarchico
standardizzato; il confronto controlla che le partizioni coincidano con i due
CSV standardizzati. Conviene quindi eseguire il gerarchico per primo.

## Output

In `data/analysis/macronutrienti/standardizzato/`:

```text
pca/                      punteggi.csv, componenti.csv, loadings.xlsx, errori.json, riepilogo.json,
                          grafici/{biplot_pc1_pc2.png, varianza_spiegata.png, biplot_3d_pc1_pc2_pc3.html}
clustering_gerarchico/complete/
                          fusioni_clustering.csv, valori_alimenti.csv, errori.json, riepilogo.json,
                          grafici/indicatori_{distanze,varianza,bilanciamento}.png,
                          dendrogrammi/dendrogramma_{K}_cluster.png (K = 2..65),
                          fusioni_clustering/composizione_cluster_K2_K65_gerarchico.xlsx
clustering_kmeans/        partizioni_kmeans.csv, errori.json, riepilogo.json,
                          grafici/{indicatori_varianza,indicatori_bilanciamento}.png,
                          grafici/kmeans_3d_K2_K16.html,
                          partizioni/composizione_cluster_K2_K65_kmeans.xlsx
clustering_confronto/     confronto_kmeans_gerarchico_K2_K65.xlsx, abbinamenti_cluster_K2_K65.xlsx,
                          grafici/{ari_ami_per_k.png, confronto_3d_K2_K16.html}, riepilogo.json
```

Nei CSV i centroidi e gli indicatori sono sui valori standardizzati;
`valori_alimenti.csv` e `pca/punteggi.csv` riportano sia i grammi sia gli z.

## Test

In `tests/analisi/macro/standardizzato/`, su dati sintetici e SQLite in memoria
(nessun accesso al database operativo):

- `test_caricamento_macro_standardizzati.py`: standardizzazione con n − 1,
  colonne z, categoria obbligatoria, lettura da SQLite (`unit`, `integration`);
- `test_pca_macro_standardizzata.py`: output completi, varianza totale = 3,
  PC1 guidata dalle proteine e non dai carboidrati come in grammi (`smoke`, `regression`);
- `test_clustering_macro_standardizzato.py`: gerarchico e k-means sui valori z,
  a K = 2 il k-means separa i gruppi proteici solo se standardizzato, Excel e
  confronto coerenti con i CSV, metadati e pagina 3D "standardizzati"
  (`smoke`, `integration`, `regression`, `unit`);
- `test_assi_3d_valori_negativi.py`: assi da 0 con valori non negativi
  (comportamento in grammi invariato), dal minimo con valori z (`unit`, `regression`).

```bash
python -m pytest tests/analisi/macro -q
```
