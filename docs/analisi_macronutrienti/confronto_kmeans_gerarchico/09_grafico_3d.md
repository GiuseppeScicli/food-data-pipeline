# Grafico 3D delle coppie abbinate

File: `data/analysis/macronutrienti/clustering_confronto/grafici/confronto_3d_K2_K16.html`.

La pagina resta limitata a K = 2..16 (`K_MAX_3D`) anche se ARI, AMI e i due
Excel del confronto arrivano a K = 65: oltre 16 cluster l'elenco delle coppie e
la vista 3D diventano poco leggibili.

Pagina HTML autonoma (circa 5 MB, quasi tutti di plotly.js incluso): si apre con
un doppio clic e funziona senza connessione. Mostra **una coppia abbinata alla
volta** nello spazio dei tre macronutrienti, con gli stessi assi del
[grafico 3D del k-means](../kmeans/08_grafico_3d.md): g per 100 g, stessa scala
sui tre assi, intervalli fissi, titoli in grassetto con l'unità.

## Barra laterale

- **Numero di cluster**: menu con K da 2 a 16 e pulsanti − / + per passare al K
  precedente o successivo. Cambiando K si seleziona la prima coppia.
- **Mostra gli altri alimenti in grigio**: attiva all'apertura; mostra in grigio
  chiaro, senza dettagli al passaggio del mouse, gli alimenti fuori dalla
  coppia, per orientarsi nello spazio.
- **Legenda degli stati**: verde in comune, blu solo k-means, arancio solo gerarchico.
- **Elenco delle K coppie**: per ciascuna, i numeri dei due cluster con i colori
  degli Excel dei due metodi, numerosità, alimenti in comune, Jaccard e la
  scritta rossa "debole" se Jaccard < 0,2. Un clic mostra la coppia; quella
  attiva ha il bordo scuro.

## Grafico

- alimenti della coppia colorati per stato (in comune, solo k-means, solo
  gerarchico); una traccia vuota non compare in legenda;
- due rombi bordati di nero: centroide del cluster k-means (blu) e del cluster
  gerarchico (arancio);
- titolo con K e i due cluster, e sotto Jaccard, alimenti in comune ed eventuale
  "abbinamento debole";
- passando su un punto: nome, codice, stato e i tre valori;
- rotazione e zoom restano gli stessi quando si cambia coppia o K
  (`uirevision`), così le coppie si confrontano dallo stesso punto di vista.

## Realizzazione

A differenza del 3D del k-means, che usa `write_html` di Plotly con un cursore,
la pagina è costruita dal modulo: Plotly da solo non permette un elenco di
coppie che dipende dal K scelto. I dati sono incorporati **una sola volta** in un
blocco JSON (coordinate, codici e nomi degli alimenti; per ogni K le coppie con
gli indici degli alimenti in comune e solo di un metodo) e le tracce sono
costruite nel browser con `Plotly.react`. Su schermi stretti la barra laterale
va sopra il grafico.

---

[Indice del confronto](README.md)
