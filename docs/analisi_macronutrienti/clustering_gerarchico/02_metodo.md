# Metodo

## Nessuna standardizzazione

Le variabili **non** sono standardizzate.

Motivazioni:

- sono tutte nella stessa unità (grammi per 100 g), quindi le differenze sono
  direttamente confrontabili: 1 g di lipidi e 1 g di proteine sono la stessa
  quantità di massa;
- la standardizzazione (z-score) darebbe a ogni variabile lo stesso peso
  indipendentemente dalla quantità: una differenza di 10 g di proteine
  conterebbe più di una differenza di 10 g di carboidrati solo perché le
  proteine variano meno. Si perderebbe il significato fisico della distanza
  (grammi di differenza di composizione).

Conseguenza: il peso di ogni variabile nella distanza è proporzionale alla sua
varianza. Le variabili con valori più alti e più variabili (carboidrati e
lipidi) guidano i raggruppamenti; le proteine contano meno. La
`quota_varianza_totale` di ogni nutriente in `riepilogo.json` misura questo
peso (le quote sommano a 1).

## Distanza euclidea

La dissimilarità tra due alimenti x e y è la distanza euclidea nello spazio
dei tre nutrienti:

d(x, y) = √( Σ_j (x_j − y_j)² )

espressa in grammi. È la distanza naturale per variabili quantitative nella
stessa unità ed è coerente con la scomposizione della varianza usata negli
indicatori (vedi [Indicatori](03_indicatori.md)).

## Linkage completo (`complete`)

Il clustering parte da cluster di un solo alimento e a ogni passo unisce i due
cluster più vicini, fino ad averne uno solo (n − 1 fusioni). Con il linkage
completo la distanza tra due cluster è la **massima** distanza tra un alimento
del primo e uno del secondo: due cluster si uniscono solo quando *tutti* i loro
alimenti sono abbastanza vicini.

Proprietà rilevanti:

- produce cluster **compatti**, con diametro contenuto, ed evita l'effetto
  catena del linkage singolo (cluster allungati uniti da anelli intermedi);
- è **monotono**: le distanze di fusione non diminuiscono mai, quindi il
  dendrogramma non ha inversioni e tagliarlo a K cluster è sempre ben definito;
- è **sensibile ai valori estremi**: alimenti molto diversi da tutti gli altri
  restano isolati in piccoli cluster fino alle ultime fusioni. Nei grafici del
  bilanciamento questo si vede come un numero minimo di alimenti per cluster
  molto basso anche per K piccoli (vedi [Risultati](04_risultati.md#controllo-di-coerenza-e-indicatori));
- a differenza del metodo di Ward, non minimizza la varianza intracluster:
  la curva della varianza è una conseguenza delle fusioni, non il criterio che
  le guida.

Il metodo è un parametro (`--metodo`); l'output di ogni metodo va in una
cartella separata.

---

[Indice del clustering gerarchico](README.md)
