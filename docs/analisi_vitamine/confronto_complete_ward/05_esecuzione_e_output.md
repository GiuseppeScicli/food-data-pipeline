# Esecuzione e output

## Esecuzione

Dopo il [clustering gerarchico](../clustering_gerarchico/06_esecuzione_e_output.md)
dei due metodi (per la verifica con i CSV), dalla radice del repository, con
`DATABASE_URL` configurata (il database è letto in sola lettura):

```bash
python -m analisi.vitamine.clustering.gerarchico.clustering_gerarchico --tutti
python -m analisi.vitamine.clustering.confronto_complete_vs_ward.confronto
python -m analisi.vitamine.clustering.confronto_complete_vs_ward.confronto --k-min 2 --k-max 20 --cartella-output <dir>
```

Opzioni `--csv-complete` e `--csv-ward` per indicare CSV delle fusioni diversi
da quelli predefiniti (`data/analysis/vitamine/clustering_gerarchico/<metodo>/fusioni_clustering.csv`).
L'output predefinito è `data/analysis/vitamine/clustering_confronto/`.

## Struttura del modulo

| File | Responsabilità |
|---|---|
| `analisi/vitamine/clustering/confronto_complete_vs_ward/confronto.py` | Dati delle vitamine (alimenti, valori in mg o µg per 100 g, partizioni dall'Excel del clustering delle vitamine), testi ed etichette con l'unità per vitamina (`PROFILO`), riga di comando. |
| `analisi/comune/confronto_linkage/esecuzione.py` | Ricalcolo e verifica delle partizioni, indici, abbinamenti, scrittura di Excel, grafici e riepilogo. |
| `analisi/comune/confronto_linkage/stati.py` | Nomi dei due metodi, stati di un alimento in una coppia, colori, traduzione delle chiavi interne. |
| `analisi/comune/confronto_linkage/excel_confronto.py` | Excel di ARI e AMI per K, matrici, contingenze, metadati. |
| `analisi/comune/confronto_linkage/excel_abbinamenti.py` | Excel dei cluster abbinati, con valori e medie in mg o µg per 100 g. |
| `analisi/comune/confronto_linkage/grafici_interattivi.py` | Pagina HTML 3D sugli assi PC1–PC3. |

Gli stessi moduli comuni servono il [confronto dei minerali](../../analisi_minerali/confronto_complete_ward/05_esecuzione_e_output.md)
e quello degli aminoacidi:
cambiano solo i dati e il profilo dei testi.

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
