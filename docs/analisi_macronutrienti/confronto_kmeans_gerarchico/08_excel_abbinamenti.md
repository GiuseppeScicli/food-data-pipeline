# Excel degli abbinamenti

File: `data/analysis/macronutrienti/clustering_confronto/abbinamenti_cluster_K2_K65.xlsx`.

Mette uno accanto all'altro i cluster dei due metodi abbinati dall'assegnazione
ungherese (le stesse coppie usate per la [quota concordante](02_metodo.md#quota-concordante)).
È di sola visualizzazione, generato dal comando del confronto e sovrascritto a
ogni esecuzione; viene scritto solo se tutte le verifiche sono superate.

## Abbinamenti e coppie deboli

Con K uguale nei due metodi ogni cluster k-means riceve esattamente un cluster
gerarchico (K coppie per K, 2144 in tutto da K = 2 a 65). L'abbinamento
massimizza gli alimenti in comune **nel complesso**, quindi una singola coppia
può avere pochi alimenti in comune o nessuno: succede quando il gerarchico isola
gruppi di pochi alimenti che il k-means non riconosce come gruppo a sé.

Per ogni coppia si calcola l'**indice di Jaccard** = alimenti in comune / alimenti
nell'unione dei due cluster (1 = stessi alimenti, 0 = nessuno in comune). Una
coppia è **debole** se Jaccard < 0,2 (`SOGLIA_JACCARD_DEBOLE` in `calcolo.py`):
in quel caso i due cluster non vanno letti come "lo stesso gruppo".

## Fogli

- **Riepilogo abbinamenti**: una riga per coppia con `K`, numero del cluster
  k-means e del cluster gerarchico (colorati come negli Excel dei due metodi),
  alimenti di ciascuno, `In comune`, `Solo k-means`, `Solo gerarchico`,
  `Jaccard`, `Debole` ("sì") e i centroidi dei due cluster (g per 100 g). Le
  coppie deboli hanno la riga rosata.
- **K=2 … K=65**: un blocco per coppia, uno sotto l'altro, separati da una riga
  vuota.
  - titolo del blocco: i due cluster con le numerosità, alimenti in comune,
    Jaccard ed eventuale "abbinamento debole" (in rosso);
  - colonna A `Stato`, colorata: `in comune` (verde), `solo k-means` (blu),
    `solo gerarchico` (arancio), gli stessi colori del grafico 3D;
  - colonne B–G: lato k-means (cluster, codice, nome, tre nutrienti);
  - colonne I–N: lato gerarchico, con le stesse colonne;
  - prima gli alimenti in comune, con lo stesso alimento sulla stessa riga nei
    due lati; poi quelli solo k-means (lato destro vuoto) e solo gerarchico
    (lato sinistro vuoto); in ogni gruppo in ordine di nome.

Il file è grande (circa 0,9 MB): ogni foglio K elenca tutti i 766 alimenti
almeno una volta.

---

[Indice del confronto](README.md)
