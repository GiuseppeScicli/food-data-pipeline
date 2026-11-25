# Esecuzione e output

## Comandi

Dalla radice del repository, con `DATABASE_URL` configurata (`.env`):

```bash
python -m analisi.aminoacidi.clustering.gerarchico.clustering_gerarchico            # complete
python -m analisi.aminoacidi.clustering.gerarchico.clustering_gerarchico --metodo ward
python -m analisi.aminoacidi.clustering.gerarchico.clustering_gerarchico --tutti    # complete e ward
python -m analisi.aminoacidi.clustering.gerarchico.excel_cluster --tutti
```

`--cartella-base <dir>` cambia la cartella che contiene una sottocartella per
metodo (predefinita `data/analysis/aminoacidi/clustering_gerarchico`); `--metodo`
e `--tutti` sono alternativi e accettano solo `complete` e `ward`. Stessa riga di
comando del [clustering dei minerali](../../analisi_minerali/clustering_gerarchico/06_esecuzione_e_output.md).

Il database è letto in sola lettura. L'Excel va generato dopo il clustering,
perché ne verifica la coerenza con `fusioni_clustering.csv`.

## Struttura del modulo

| File | Ruolo |
|---|---|
| `analisi/aminoacidi/caricamento.py` | Lettura, somme, tracce, esclusioni (condiviso con la PCA). |
| `analisi/aminoacidi/comune.py` | Adattamenti agli aminoacidi delle funzioni comuni (`errori.json` con `conteggio_per_aminoacido`, statistiche descrittive con le tracce per variabile, standardizzazione) e descrizione degli alimenti con sole tracce (condiviso con la PCA). |
| `analisi/comune/output.py`, `analisi/comune/statistiche.py` | Funzioni comuni a minerali e aminoacidi: scrittura dei JSON, file degli errori, statistiche descrittive (media, mediana, deviazione standard, minimo, massimo, quota di varianza, zeri, tracce), standardizzazione e suoi parametri. |
| `analisi/aminoacidi/clustering/gerarchico/clustering_gerarchico.py` | Standardizzazione, linkage, fusioni, grafici, dendrogrammi, riepilogo. |
| `analisi/aminoacidi/clustering/gerarchico/excel_cluster.py` | Excel delle divisioni. |

Riusati senza modifiche dal clustering dei macronutrienti: `calcola_linkage`,
`ricostruisci_fusioni_cluster`, `aggiungi_nomi_alle_fusioni`, `storia_divisioni`,
`calcola_dispersione_cluster`, `grafici_indicatori`,
`crea_dendrogrammi_colorati`, le verifiche e il foglio "Storia" dell'Excel, la
palette.

## File prodotti

In `data/analysis/aminoacidi/clustering_gerarchico/<metodo>/` (ignorata da Git):

| File | Contenuto |
|---|---|
| `fusioni_clustering.csv` | Una riga per fusione: cluster uniti, distanza, W, B, T, composizione e numerosità della partizione (colonne come nei macronutrienti). |
| `valori_alimenti.csv` | Per alimento: codice, nome, categoria, valori originali e standardizzati (`z <variabile>`). |
| `errori.json` | Alimenti esclusi, con aminoacido e motivo. |
| `riepilogo.json` | Stato, parametri, standardizzazione, conteggi, alimenti con sole tracce, statistiche descrittive (per variabile: media, mediana, deviazione standard, minimo, massimo, quota di varianza non standardizzata, alimenti con valore zero, alimenti con tracce), varianza totale e verifica della scomposizione. |
| `grafici/indicatori_{distanze,varianza,bilanciamento}.png` | Indicatori per K da 1 a 65. |
| `dendrogrammi/dendrogramma_{K}_cluster.png` | Dendrogrammi colorati per K = 2..65. |
| `fusioni_clustering/composizione_cluster_K2_K65_gerarchico.xlsx` | Excel delle divisioni. |

---

[Indice del clustering](README.md)
