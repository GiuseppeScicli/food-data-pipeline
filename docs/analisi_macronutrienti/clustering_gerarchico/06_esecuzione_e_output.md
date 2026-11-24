# Esecuzione e output

## Esecuzione

Dalla radice del repository, con l'ambiente del progetto attivo e `DATABASE_URL`
configurata (la lettura avviene in una transazione di sola lettura):

```bash
python -m analisi.macro.clustering.gerarchico.clustering_gerarchico
python -m analisi.macro.clustering.gerarchico.clustering_gerarchico --metodo ward
python -m analisi.macro.clustering.gerarchico.clustering_gerarchico --cartella-output <cartella>
```

L'output predefinito è `data/analysis/macronutrienti/clustering_gerarchico/<metodo>/`,
esclusa da Git come tutta la cartella `data/`. Una nuova esecuzione sovrascrive i
file della stessa cartella.

## Struttura del modulo

| File | Responsabilità |
|---|---|
| `caricamento.py` | Query in sola lettura, esclusione dei cotti e delle categorie in `CATEGORIE_ESCLUSE`, tracce, esclusioni con motivo. Restituisce `DatiMacronutrienti`. |
| `calcolo.py` | Linkage, varianze W/B/T e controllo di coerenza, numerosità, ricostruzione delle fusioni, numerazione dei cluster, storia delle divisioni (lettura dall'alto), varianze di un singolo cluster (`calcola_dispersione_cluster`), nomi. |
| `grafici.py` | Grafici degli indicatori e dendrogrammi colorati. `grafici_indicatori` accetta i parametri facoltativi `gruppi` e `k_massimo` (predefiniti: i tre gruppi e K = 65), usati dal [k-means](../kmeans/README.md) per avere grafici identici. |
| `clustering_gerarchico.py` | Orchestrazione, scrittura di CSV e JSON, riga di comando. |
| `excel_cluster.py` | Excel di sola visualizzazione delle divisioni da K = 2 a 65, con varianze per cluster ([Excel delle divisioni](07_excel_divisioni.md)). |
| `palette.py` | Colori dei cluster, comuni a dendrogrammi ed Excel. |

Il calcolo (`esegui_clustering`) riceve i dati già caricati e non accede al
database: si può usare e testare con qualsiasi tabella alimenti × nutrienti.

## File prodotti

| File | Contenuto |
|---|---|
| `fusioni_clustering.csv` | Una riga per fusione (n − 1 righe). |
| `errori.json` | Alimenti esclusi per dati, con conteggio per motivo e descrizione dei motivi. |
| `riepilogo.json` | `stato` (`completato`, `non_eseguito`, `fallito`) e `motivo`, parametri, conteggi (cotti, esclusi per categoria, esclusi per dati), statistiche descrittive per nutriente, varianza totale, scarto massimo della scomposizione, percorsi. Scritto anche in caso di errore. |
| `grafici/indicatori_distanze.png` | Distanza di fusione e sue variazioni, K = 1..65. |
| `grafici/indicatori_varianza.png` | Varianza intracluster e sue variazioni, K = 1..65. |
| `grafici/indicatori_bilanciamento.png` | Coefficiente di variazione, numerosità media, minima e massima. |
| `dendrogrammi/dendrogramma_{K}_cluster.png` | Dendrogramma colorato per K = 2..65, etichette = codici alimento. |
| `fusioni_clustering/composizione_cluster_K2_K65_gerarchico.xlsx` | Excel di sola visualizzazione delle divisioni, prodotto dal comando separato `excel_cluster` ([Excel delle divisioni](07_excel_divisioni.md)). |

Colonne di `fusioni_clustering.csv`:

| Colonna | Significato |
|---|---|
| `iterazione`, `numero_cluster` | Numero della fusione e K dopo la fusione. |
| `id_cluster_sinistro`, `id_cluster_destro`, `id_nuovo_cluster` | Identificativi dei nodi nella matrice di linkage di SciPy (0..n − 1 foglie, poi n + iterazione − 1). |
| `cluster_sinistro`, `cluster_destro`, `nuovo_cluster` e `nomi_*` | Codici e nomi degli alimenti nei cluster uniti e nel nuovo cluster. |
| `distanza`, `variazione_assoluta_distanza`, `variazione_percentuale_distanza` | [Distanza di fusione](03_indicatori.md#distanza-di-fusione). |
| `varianza_intracluster`, `variazione_assoluta_varianza_intracluster`, `variazione_percentuale_varianza_intracluster`, `varianza_tra_cluster`, `varianza_totale` | [Varianza intracluster, tra cluster e totale](03_indicatori.md#varianza-intracluster-tra-cluster-e-totale). |
| `composizione_cluster`, `nomi_composizione_cluster` | Partizione completa (lista di liste) nella [numerazione dei cluster](03_indicatori.md#numerazione-e-colori-dei-cluster). |
| `numero_osservazioni_per_cluster` e indicatori `*_osservazioni_cluster` | [Bilanciamento](03_indicatori.md#bilanciamento). |
| `numero_osservazioni_nuovo_cluster` | Numerosità del cluster appena formato. |

Le colonne con liste sono salvate come testo nel formato delle liste Python; per
rileggerle da codice si usa `ast.literal_eval`.

---

[Indice del clustering gerarchico](README.md)
