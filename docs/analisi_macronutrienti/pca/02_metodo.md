# Metodo

## Nessuna standardizzazione

Le variabili sono **centrate ma non scalate**: la PCA lavora sulla matrice di
covarianza dei valori in grammi, non su quella di correlazione.

Motivazioni (le stesse del clustering, vedi
[Nessuna standardizzazione](../clustering_gerarchico/02_metodo.md#nessuna-standardizzazione)):
tutte le variabili sono nella stessa unità, quindi 1 g di lipidi e 1 g di
proteine sono la stessa quantità di massa; standardizzare darebbe lo stesso
peso a variabili che variano di decine di grammi (carboidrati, lipidi) e a
variabili che variano poco (alcool, fibra).

**Conseguenza.** Ogni variabile pesa in proporzione alla sua varianza. Le prime
componenti sono guidate da carboidrati e lipidi; alcool e fibra contribuiscono
solo alle ultime. La `quota_varianza_totale` di ogni nutriente in
`riepilogo.json` misura questo peso.

## PCA con scikit-learn

Si usa `sklearn.decomposition.PCA` con `n_components = min(n, p)` (qui 5) e
`svd_solver="full"`, deterministico. La classe centra sempre i dati e non li
scala. Si ottengono:

- **componenti** (`components_`): una riga per componente, vettori unitari di
  coefficienti sui cinque nutrienti (*loadings*);
- **varianza spiegata** (`explained_variance_`) e **quota** sul totale
  (`explained_variance_ratio_`);
- **punteggi** (`fit_transform`): le coordinate di ogni alimento sulle
  componenti, in grammi, perché i dati non sono scalati.

Il segno di una componente è arbitrario: invertire il segno di una componente
e dei suoi punteggi non cambia nulla. scikit-learn lo fissa in modo
deterministico.

## Controllo della varianza

Con tutte le componenti calcolate, la somma delle varianze spiegate deve
coincidere con la varianza totale, cioè la somma delle varianze delle cinque
variabili con denominatore n − 1, come in scikit-learn. Il controllo è eseguito
a ogni esecuzione: se lo scarto supera 10⁻⁹ della varianza totale, l'esecuzione
fallisce (`ScomposizioneVarianzaPCAError`). È l'equivalente del controllo
T = W + B del clustering.

Nota: le statistiche descrittive del riepilogo usano il denominatore n, come
nel clustering. Le quote di varianza non cambiano, perché il denominatore si
semplifica.

## Grafico della varianza spiegata

Barre: quota di varianza spiegata da ciascuna componente. Linea: quota cumulata
delle prime k componenti, da 1 a 5. Si legge come indicazione di quante
componenti bastano a descrivere i dati.

## Biplot PC1–PC2

- **Punti**: punteggi degli alimenti su PC1 e PC2, colorati per categoria (19
  colori fissi in ordine alfabetico, dalla stessa palette del clustering). Gli
  alimenti con fibra imputata hanno il bordo nero.
- **Frecce**: per ogni nutriente il loading su PC1 e PC2, moltiplicato per un
  **fattore unico**. Il fattore porta la freccia più lunga all'80 % della
  distanza dall'origine dell'alimento più lontano; è scritto sotto il grafico e
  in `riepilogo.json` (`fattore_scala_frecce`). Essendo lo stesso per tutte le
  frecce e per i due assi, lunghezze e angoli restano confrontabili.
- **Assi**: stessa scala in orizzontale e in verticale, così le distanze nel
  piano sono distanze in grammi e gli angoli non sono deformati. Ogni asse
  riporta la quota di varianza della componente.
- **Etichette**: si considerano i 10 gruppi di punti più lontani dall'origine.
  Un alimento entra nel gruppo di un capofila (l'alimento più lontano del
  gruppo) se ne dista al più il 3 % della distanza massima dall'origine; così
  gli oli, che hanno composizione quasi identica, ricevono una sola etichetta
  ("Olio di oliva (+16 vicini)"). Ogni etichetta prova otto posizioni attorno
  al punto. Se nessuna è libera da altre etichette o resta nel grafico,
  l'etichetta è omessa; in `riepilogo.json` ogni gruppo ha `etichettato` vero
  o falso.

**Come leggere le frecce.** Una freccia indica la direzione in cui il nutriente
cresce nel piano. La sua lunghezza (prima del fattore) è la radice della somma
dei quadrati dei loadings su PC1 e PC2: vicina a 1 se il nutriente è ben
rappresentato nel piano, vicina a 0 se varia soprattutto lungo le altre
componenti. Gli alimenti nella direzione di una freccia ne contengono più della
media.

## Biplot 3D PC1–PC2–PC3

PC3 rappresenta quasi solo le proteine e porta la varianza spiegata dall'89 %
al 98 %; nel piano PC1–PC2 le proteine sono quasi invisibili. Il biplot 3D
aggiunge questa terza direzione. È un file HTML interattivo, creato con
Plotly (`plotly.graph_objects`), che contiene la libreria e funziona senza
connessione.

- **Punti**: punteggi su PC1, PC2 e PC3, con gli stessi colori per categoria
  del biplot 2D. Gli alimenti con fibra imputata hanno il **simbolo a rombo**
  invece del cerchio (nei grafici 3D di Plotly il bordo dei punti non è
  affidabile).
- **Passaggio del mouse**: nome, categoria, i cinque valori usati in g (la fibra
  imputata è indicata) e i punteggi PC1–PC3. Non ci sono etichette fisse: in 3D
  si sovrapporrebbero a ogni rotazione.
- **Frecce**: linea più cono sulla punta, loadings su PC1–PC3 × un fattore
  unico, con la stessa regola dell'80 % calcolata nello spazio a tre
  dimensioni (`fattore_scala_frecce` del `biplot_3d` in `riepilogo.json`). Le
  frecce con lunghezza inferiore al 20 % della più lunga (alcool e fibra) non
  hanno il nome sul grafico, che altrimenti si sovrapporrebbe vicino
  all'origine: sono elencate nella nota sotto il grafico. Il passaggio del
  mouse sul nome di una freccia mostra i tre loadings.
- **Assi**: stessa scala sui tre assi (`aspectmode="data"`), così le distanze
  sono in grammi; l'asse PC3 appare più corto perché la sua varianza è minore.
- **Legenda**: un clic nasconde una categoria, un doppio clic la isola; la voce
  "Loadings" nasconde tutte le frecce.

Il biplot 3D è creato solo se la PCA ha almeno tre componenti; altrimenti
`riepilogo.json` riporta `biplot_3d.creato = false` con il motivo.

---

[Indice della PCA](README.md)
