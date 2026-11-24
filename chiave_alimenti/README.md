# Chiavi degli alimenti

Mostra in un Excel la chiave assegnata a ogni alimento dell'anagrafica e permette di
assegnarne di nuove. La fonte delle chiavi è
`data/chiavi/chiavi_specifiche_crea_raggruppate.csv`; codice e nome degli alimenti
vengono letti dal database (`anagrafica_alimenti`) in sola lettura.

## Uso

```bash
python -m chiave_alimenti.genera_excel
python -m chiave_alimenti.genera_excel --importa-chiavi
```

Il primo comando scrive `data/chiavi/chiavi_alimenti.xlsx`. Il secondo aggiunge al CSV
le chiavi scritte nel foglio `senza chiave` e poi rigenera l'Excel. Prima di
importare, salvare e chiudere l'Excel.

## Fogli

| Foglio | Contenuto |
| --- | --- |
| `complessivo` | Tutti gli alimenti: `codice_alimento`, `nome_alimento`, `chiave`, `categoria`. Per gli alimenti senza chiave la cella (azzurra) è una formula che riprende il foglio `senza chiave`. |
| `con chiave` | Alimenti con una chiave nel CSV. |
| `senza chiave` | Alimenti senza chiave: la colonna `chiave` (verde) si compila a mano, con menu delle chiavi esistenti o testo libero. |
| `legenda` | Significato di fogli e colori. |

Più chiavi per lo stesso alimento sono unite con `, ` e la cella è gialla; lo script le
elenca a fine esecuzione. Nel foglio `senza chiave` si possono scrivere allo stesso
modo (es. `Limone, Succo`).

## Regole

- Un codice del CSV assente dal database, un codice ripetuto o una lista JSON non valida
  interrompono l'esecuzione senza modificare alcun file.
- Rigenerando l'Excel, le chiavi già scritte nel foglio `senza chiave` vengono
  conservate. Se nel frattempo lo stesso alimento ha ricevuto una chiave nel CSV, vale
  quella del CSV e lo script lo segnala.
- `--importa-chiavi` crea prima una copia del CSV
  (`..._backup_AAAAMMGG_HHMMSS.csv`), poi aggiunge una riga per alimento:
  `chiave_specifica` = nome dell'alimento, `forma` = `[]`, `categorie` = categoria del
  database. Le righe esistenti restano invariate.
- Il CSV deve restare separato da virgole. Se viene salvato da Excel con il punto e
  virgola, lo script si ferma e segnala l'intestazione non valida.

## Test

```bash
python -m pytest tests/chiave_alimenti -q
```

Test unitari con file temporanei: non usano il database né i dati in `data/`.
