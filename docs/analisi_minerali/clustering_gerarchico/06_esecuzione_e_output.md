# Esecuzione e output

## Esecuzione

Dalla radice del repository, con l'ambiente del progetto attivo e `DATABASE_URL`
configurata. La lettura avviene in una transazione di sola lettura.

```bash
python -m analisi.minerali.clustering.gerarchico.clustering_gerarchico --tutti
python -m analisi.minerali.clustering.gerarchico.excel_cluster --tutti
```

`--tutti` esegue `complete` e `ward`; con `--metodo complete` o `--metodo ward`
se ne esegue uno solo. `--cartella-base` cambia la cartella che contiene una
sottocartella per metodo (default `data/analysis/minerali/clustering_gerarchico/`,
esclusa da Git come tutta `data/`). Generare l'Excel dopo il clustering, così
le composizioni vengono verificate contro `fusioni_clustering.csv`.

## Struttura del modulo

| File | Responsabilità |
|---|---|
| `clustering_gerarchico.py` | Caricamento (lo stesso della PCA), standardizzazione, linkage, fusioni con indicatori e verifica T = W + B, grafici, dendrogrammi, riepilogo, riga di comando. |
| `excel_cluster.py` | Excel delle divisioni da K = 2 a 65, con valori z e in mg; riusa verifiche, foglio "Storia" e stili dell'Excel dei macronutrienti. |

I calcoli (`calcola_linkage`, `ricostruisci_fusioni_cluster`, `storia_divisioni`,
`calcola_dispersione_cluster`), i grafici degli indicatori e i dendrogrammi
sono quelli di `analisi/macro/clustering/gerarchico/`, usati senza modifiche.

## File prodotti (per ciascun metodo)

| File | Contenuto |
|---|---|
| `fusioni_clustering.csv` | Una riga per fusione con partizione e indicatori, calcolati sui valori standardizzati. |
| `valori_alimenti.csv` | Per alimento: codice, nome, categoria, cinque valori in mg, cinque valori standardizzati (`z <minerale>`). |
| `errori.json` | Alimenti esclusi con il motivo (stesso contenuto della PCA). |
| `riepilogo.json` | Stato, metodo, parametri, conteggi, statistiche descrittive, standardizzazione, varianza totale, scarto massimo di T = W + B. |
| `grafici/indicatori_{distanze,varianza,bilanciamento}.png` | Indicatori per K da 2 a 65. |
| `dendrogrammi/dendrogramma_{K}_cluster.png` | Dendrogramma colorato per K = 2..65. |
| `fusioni_clustering/composizione_cluster_K2_K65_gerarchico.xlsx` | Excel delle divisioni ([descrizione](07_excel_divisioni.md)). |

---

[Indice del clustering](README.md)
