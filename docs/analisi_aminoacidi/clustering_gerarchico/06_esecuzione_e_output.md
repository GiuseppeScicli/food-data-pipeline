# Esecuzione e output

## Comandi

Dalla radice del repository, con `DATABASE_URL` configurata (`.env`):

```bash
python -m analisi.aminoacidi.clustering.gerarchico.clustering_gerarchico
python -m analisi.aminoacidi.clustering.gerarchico.clustering_gerarchico --metodo complete --cartella-output <dir>
python -m analisi.aminoacidi.clustering.gerarchico.excel_cluster
```

Il database è letto in sola lettura. L'Excel va generato dopo il clustering,
perché ne verifica la coerenza con `fusioni_clustering.csv`.

## Struttura del modulo

| File | Ruolo |
|---|---|
| `analisi/aminoacidi/caricamento.py` | Lettura, somme, tracce, esclusioni (condiviso con la PCA). |
| `analisi/aminoacidi/comune.py` | `errori.json`, alimenti con sole tracce, standardizzazione (condiviso). |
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
| `riepilogo.json` | Stato, parametri, standardizzazione, conteggi, alimenti con sole tracce, statistiche descrittive, varianza totale e verifica della scomposizione. |
| `grafici/indicatori_{distanze,varianza,bilanciamento}.png` | Indicatori per K da 1 a 65. |
| `dendrogrammi/dendrogramma_{K}_cluster.png` | Dendrogrammi colorati per K = 2..65. |
| `fusioni_clustering/composizione_cluster_K2_K65_gerarchico.xlsx` | Excel delle divisioni. |

---

[Indice del clustering](README.md)
