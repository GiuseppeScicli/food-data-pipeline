# Obiettivo e dati

## Perché standardizzare

Nelle analisi in grammi la distanza euclidea e la PCA pesano ogni nutriente in
proporzione alla sua varianza. Sui 766 alimenti del clustering le quote sono:

| Nutriente | Deviazione standard (g) | Quota della varianza in grammi |
|---|---|---|
| Carboidrati disponibili | 24,0 | 55 % |
| Lipidi | 19,2 | 35 % |
| Proteine | 10,0 | 10 % |

Le proteine quindi contano poco: per esempio verdure (~3 g di proteine) e pesce
(~20 g) restano nello stesso gruppo del gerarchico complete fino a K = 7.
Standardizzando, ogni nutriente ha varianza 1 e pesa 1/3, come già fatto per
minerali, aminoacidi e vitamine.

## Alimenti

Gli stessi del clustering in grammi (`carica_macronutrienti`):

- solo alimenti non cotti (`cottura_alimento.stato_cottura = false`);
- esclusa la categoria "Bevande alcoliche";
- valori per 100 g di parte edibile; tracce = 0,0001 g;
- un alimento con un valore mancante, negativo o non finito è escluso e
  registrato in `errori.json` (nessuna imputazione).

In più si legge la categoria di ogni alimento (`anagrafica_alimenti.categoria`),
usata nei grafici della PCA e negli Excel.

## Variabili

Proteine, lipidi e carboidrati disponibili, **anche per la PCA**. La PCA in
grammi usa cinque variabili (con alcool e fibra) su 779 alimenti, bevande
alcoliche comprese. Standardizzando, l'alcool (zero quasi ovunque, alto solo in
13 bevande) peserebbe 1/5 e prenderebbe da solo una componente; la fibra
richiederebbe l'imputazione di 24 valori. Con le tre variabili del clustering,
PCA e clustering standardizzati lavorano sugli stessi valori e si possono
sovrapporre.
