# Limiti e sviluppi

## Limiti

- La varianza spiegata misura quanto della **geometria** degli embedding si
  conserva, non quanto del **significato**: una componente piccola può
  separare chiavi semanticamente importanti.
- Le componenti non hanno un'interpretazione diretta (le dimensioni degli
  embedding non ne hanno una), per questo i loadings non sono salvati.
- Con 464 chiavi le componenti informative sono al massimo 463: le quote oltre
  le prime decine di componenti risentono del numero limitato di chiavi.
- I risultati valgono per un modello: un altro modello di embedding dà
  componenti e soglie diverse.

## Possibili sviluppi

- Clustering semantico sulle prime 159 componenti (90 %) e confronto con quello
  sugli embedding completi.
- Proiezione 2D/3D delle chiavi sulle prime componenti, colorata per cluster,
  sapendo che rappresenta meno del 19 % della varianza.

## Versioni

- Versione 1 (25 novembre 2026): prima esecuzione.
