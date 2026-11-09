# Classificazione degli alimenti

Stabilisce quali alimenti dell'anagrafica possono essere scelti nella creazione del
piano alimentare. È la fase 1: produce un file da rivedere a mano. Il caricamento nel
database (tabella, migrazione e seed) è una fase successiva.

## Flag

| Colonna | Tipo | 1 significa |
| --- | --- | --- |
| `piatto_composto` | esclusione | piatto già composto da più elementi (pizza, lasagna) |
| `semilavorato` | esclusione | non si mangia così com'è, serve a preparare altro (farina) |
| `variante_cotta` | esclusione | versione cotta di un alimento presente anche crudo |
| `condimento_aromatico` | esclusione | dà solo sapore, kcal trascurabili nell'uso tipico (aglio, erbe) |
| `condimento_grasso` | ruolo | condimento con kcal significative (olio, burro): resta selezionabile |

Valori: 1, 0 oppure vuoto (= da decidere, `NULL` nel database).
`selezionabile` vale 0 se un flag di esclusione è 1, vuoto se manca una decisione,
altrimenti 1: è la stessa logica di `NOT (a OR b OR c OR d)` in PostgreSQL.

## Uso

```bash
python -m data_classification.genera_proposta
```

Legge `anagrafica_alimenti` in una transazione di sola lettura e scrive in
`data/classificazioni/`:

- `proposta_classificazione_alimenti.csv`: rigenerato a ogni esecuzione, utile per
  vedere l'effetto di una modifica alle regole;
- `classificazione_alimenti.xlsx`: il file da rivedere. Viene creato solo se non
  esiste e non viene mai sovrascritto. `codice_alimento` è testo (gli zeri iniziali
  restano), i flag accettano solo 0, 1 o vuoto e `selezionabile` è una formula.

Le regole sono in [`regole.py`](regole.py): categorie e prefissi del nome, elenchi per
codice e, per ultime, le `DECISIONI` puntuali. `variante_cotta` si calcola cercando un
alimento con lo stesso nome senza le indicazioni di cottura o di stato crudo/fresco.
