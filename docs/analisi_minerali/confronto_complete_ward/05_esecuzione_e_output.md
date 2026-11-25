# Esecuzione e output

## Esecuzione

Dopo il [clustering gerarchico](../clustering_gerarchico/06_esecuzione_e_output.md)
dei due metodi (per la verifica con i CSV), dalla radice del repository:

```bash
python -m analisi.minerali.clustering.confronto_complete_vs_ward.confronto
python -m analisi.minerali.clustering.confronto_complete_vs_ward.confronto --k-min 2 --k-max 20 --cartella-output <dir>
```

Opzioni `--csv-complete` e `--csv-ward` per indicare CSV delle fusioni diversi
da quelli predefiniti (`data/analysis/minerali/clustering_gerarchico/<metodo>/fusioni_clustering.csv`).
L'output predefinito è `data/analysis/minerali/clustering_confronto/`.

## Struttura del modulo

Il confronto complete vs ward è comune a minerali e
[aminoacidi](../../analisi_aminoacidi/confronto_complete_ward/README.md): il
procedimento e gli output stanno in `analisi/comune/confronto_linkage/`, e il
modulo dei minerali prepara solo dati e testi.

| File | Responsabilità |
|---|---|
| `analisi/minerali/clustering/confronto_complete_vs_ward/confronto.py` | Dati dei minerali (alimenti, valori in mg, partizioni dall'Excel del clustering dei minerali), testi e unità (`PROFILO`), riga di comando. |
| `analisi/comune/confronto_linkage/esecuzione.py` | Ricalcolo e verifica delle partizioni, indici, abbinamenti, scrittura di Excel, grafici e riepilogo (`esegui_confronto`, `ProfiloConfronto`). |
| `analisi/comune/confronto_linkage/stati.py` | Nomi dei due metodi, stati di un alimento in una coppia (in comune, solo complete, solo ward), colori, traduzione delle chiavi interne. |
| `analisi/comune/confronto_linkage/excel_confronto.py` | Excel di ARI e AMI per K, matrici, contingenze, metadati. |
| `analisi/comune/confronto_linkage/excel_abbinamenti.py` | Excel dei cluster abbinati, con etichette delle colonne e unità scelte dall'analisi (qui mg per 100 g). |
| `analisi/comune/confronto_linkage/grafici_interattivi.py` | Pagina HTML 3D sugli assi PC1–PC3, con i testi di `EtichetteGrafico3D`. |

I calcoli (ARI, AMI, quota concordante, contingenze, abbinamento ungherese,
Jaccard), il grafico di ARI e AMI, gli stili degli Excel e della pagina 3D sono
quelli di `analisi/macro/clustering/confronto_kmeans_vs_gerarchico/`, usati
senza modifiche. Le chiavi interne di quel modulo parlano di "kmeans" (righe) e
"gerarchico" (colonne): qui corrispondono a `complete` e `ward`, e la
traduzione è solo in `stati.py`, così Excel, grafici e riepilogo usano i nomi
corretti. I moduli degli Excel e della pagina 3D sono propri perché quelli dei
macronutrienti hanno i nomi dei metodi e il numero di variabili (tre) fissati
nel codice.

Il passaggio al modulo comune (25 novembre 2026) non ha cambiato gli output dei
minerali: stesse chiavi, stessi valori e stessi testi; l'unica differenza è il
nome interno dei dati incorporati nella pagina 3D (`variabili` invece di
`minerali`). Lo controlla `tests/analisi/minerali/clustering/test_chiavi_output_minerali.py`.

## File prodotti

| File | Contenuto |
|---|---|
| `confronto_complete_ward_K2_K65.xlsx` | Fogli "ARI e AMI per K", "Matrice ARI", "Matrice AMI", "Contingenze", "Metadati" ([descrizione](06_excel.md)). |
| `abbinamenti_cluster_K2_K65.xlsx` | Riepilogo delle coppie abbinate e un foglio per K ([descrizione](06_excel.md#excel-degli-abbinamenti)). |
| `grafici/ari_ami_per_k.png` | ARI e AMI al variare di K. |
| `grafici/confronto_3d_K2_K16.html` | Pagina 3D autonoma, una coppia abbinata alla volta, K da 2 a 16. |
| `riepilogo.json` | Stato, parametri, verifiche, indici per K, K con ARI e AMI massimi, coppie abbinate per K, assi del grafico 3D. |

---

[Indice del confronto](README.md)
