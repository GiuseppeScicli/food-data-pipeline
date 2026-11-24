# Esecuzione e output

## Esecuzione

Dalla radice del repository, con l'ambiente del progetto attivo e `DATABASE_URL`
configurata (la lettura avviene in una transazione di sola lettura):

```bash
python -m analisi.macro.clustering.kmeans.clustering_kmeans
python -m analisi.macro.clustering.kmeans.clustering_kmeans --cartella-output <cartella>
python -m analisi.macro.clustering.kmeans.clustering_kmeans --k-max 65
python -m analisi.macro.clustering.kmeans.clustering_kmeans --csv-gerarchico <fusioni_clustering.csv>
python -m analisi.macro.clustering.kmeans.excel_cluster
```

Conviene eseguire prima il gerarchico, così il controllo degli alimenti può
confrontare i due insiemi ([Obiettivo e dati](01_obiettivo_e_dati.md#controllo-di-coerenza-con-il-gerarchico)),
e poi l'Excel, che verifica le composizioni sul CSV del k-means.

L'output predefinito è `data/analysis/macronutrienti/clustering_kmeans/`,
esclusa da Git come tutta la cartella `data/`. Una nuova esecuzione sovrascrive
i file della stessa cartella. Tempo indicativo: circa 18 s per lo script
principale (K fino a 66) e circa 45 s per l'Excel (K fino a 65).

Intervalli di K (costanti in `calcolo.py`):

| Costante | Valore | Uso |
|---|---:|---|
| `K_MAX_CALCOLO` | 65 | Calcolo, CSV e grafici degli indicatori (come `K_MASSIMO` del gerarchico); servono più di 65 alimenti. |
| `K_MIN_EXCEL`, `K_MAX_EXCEL` | 2, 65 | Excel e K predefiniti del [confronto](../confronto_kmeans_gerarchico/README.md) (come l'Excel del gerarchico). |
| `K_MAX_3D` | 16 | Grafico 3D del k-means e pagina 3D del confronto, che restano a K = 2..16. |

## Struttura del modulo

| File | Responsabilità |
|---|---|
| `calcolo.py` | KMeans per ogni K, allineamento delle etichette al K precedente, origine dei cluster, W/B/T e controlli, variazioni di W, avvisi. |
| `grafici.py` | Grafici di varianza e bilanciamento con la funzione del gerarchico (`grafici_indicatori` con `gruppi` e `k_massimo`). |
| `grafici_interattivi.py` | Grafico 3D interattivo con cursore per K ([Grafico 3D](08_grafico_3d.md)). |
| `clustering_kmeans.py` | Orchestrazione, controllo degli alimenti con il gerarchico, CSV e JSON, riga di comando. |
| `excel_cluster.py` | Excel di sola visualizzazione da K = 2 a 65, con varianze per cluster ([Excel delle partizioni](07_excel_partizioni.md)). |

Caricamento dei dati, funzioni di varianza e bilanciamento, stile dei grafici,
stile dell'Excel e palette sono riusati dal modulo del gerarchico. L'unica
modifica al gerarchico è l'aggiunta dei parametri facoltativi `gruppi` e
`k_massimo` a `grafici_indicatori`: con i valori predefiniti il suo
comportamento è invariato (verificato da un test di regressione).

## File prodotti

| File | Contenuto |
|---|---|
| `partizioni_kmeans.csv` | Una riga per K = 1..65. |
| `errori.json` | Alimenti esclusi per dati, con conteggio per motivo. |
| `riepilogo.json` | `stato` (`completato`, `non_eseguito`, `fallito`) e `motivo`, parametri di KMeans, conteggi, statistiche descrittive, esito del controllo con il gerarchico, varianza totale, W di K = 66, scarto massimo con l'inerzia, `avvisi`, indicatori sintetici per K, percorsi. Scritto anche in caso di errore. |
| `grafici/indicatori_varianza.png` | Varianza intracluster e sue variazioni, K = 1..65. |
| `grafici/indicatori_bilanciamento.png` | Coefficiente di variazione, numerosità media, minima e massima, K = 1..65. |
| `grafici/kmeans_3d_K2_K16.html` | Grafico 3D interattivo, K = 2..16, un solo file autonomo (circa 8 MB). |
| `partizioni/composizione_cluster_K2_K65_kmeans.xlsx` | Excel, prodotto dal comando separato `excel_cluster`. |

Colonne di `partizioni_kmeans.csv`:

| Colonna | Significato |
|---|---|
| `numero_cluster` | K. |
| `varianza_intracluster`, `variazione_assoluta_varianza_intracluster`, `variazione_percentuale_varianza_intracluster`, `varianza_tra_cluster`, `varianza_totale`, `r2` | [Indicatori](03_indicatori.md). |
| `inerzia_kmeans`, `scarto_relativo_inerzia`, `iterazioni_kmeans` | Inerzia e iterazioni restituite da scikit-learn; scarto (inerzia/n − W)/T. |
| `alimenti_che_cambiano_cluster`, `origine_cluster` | [Continuità con K − 1](03_indicatori.md#numerazione-e-colori-dei-cluster); `origine_cluster` è una lista di `[cluster di K − 1, alimenti in comune, numerosità]`. |
| `numero_osservazioni_per_cluster` e indicatori `*_osservazioni_cluster` | Bilanciamento. |
| `centroidi` | Lista dei centroidi (medie dei membri) in g per 100 g, nell'ordine proteine, lipidi, carboidrati disponibili. |
| `composizione_cluster`, `nomi_composizione_cluster` | Partizione completa (codici e nomi) nella numerazione dei cluster. |

Le colonne con liste sono salvate come testo nel formato delle liste Python; per
rileggerle da codice si usa `ast.literal_eval`.

---

[Indice del k-means](README.md)
