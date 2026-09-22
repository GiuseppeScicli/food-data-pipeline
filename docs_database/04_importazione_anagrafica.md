# Importazione dell'anagrafica

## Sorgente

Lo script `database/seeds/import_anagrafica_crea.py` usa:

```text
data/raw/crea/food_data/foods.csv
```

Il file è l'output già validato della pipeline di estrazione. L'importatore non
ripete il parsing HTML e mantiene separati estrazione e caricamento.

## Trasformazioni

| Campo sorgente | Destinazione | Regola |
|---|---|---|
| `Codice Alimento` | `codice_alimento` | Stringa di sei caratteri; zeri preservati |
| `Categoria` | `categoria` | Obbligatoria |
| `Nome Scientifico` | `nome_scientifico` | Vuoto → `NULL` |
| `English Name` | `nome_inglese` | Vuoto → `NULL` |
| `Informazioni` | `Informazioni` | Vuoto → `NULL` |
| `Parte Edibile` | `parte_edibile` | `100 %` → `100.0` |
| `Porzione` | corpo nutriente | `80 g` → `80.0` e `g` |
| `Numero Campioni` | `numero_campioni` | Intero puro oppure `NULL` |

Tutte le celle testuali vengono ripulite dagli spazi ridondanti. Una riga senza
codice, nome o categoria interrompe l'importazione prima di qualunque scrittura.

## Corpo nutriente obbligatorio

Per ogni alimento viene creato un `Corponutriente` con:

```text
quantita_riferimento = 100.0
unita_riferimento = "g"
quantita_porzione_standard = valore estratto dalla Porzione
unita_porzione_standard = unità estratta dalla Porzione
```

Lo script crea il corpo soltanto se assente, quindi può essere rieseguito senza
duplicarlo.

## Gestione di Numero Campioni

La fonte contiene sia interi sia descrizioni quali:

```text
10 da 5 pizzerie
3 da takeaway, 2 da commercio
4 preparazioni sperimentali
```

Questi testi non vengono interpretati arbitrariamente. Il campo numerico viene
salvato come `NULL` e l'informazione anomala viene registrata nel report. Sono
stati rilevati 66 casi descrittivi.

## Modalità operative

Validazione senza scrittura:

```powershell
python -m database.seeds.import_anagrafica_crea --dry-run
```

Importazione:

```powershell
python -m database.seeds.import_anagrafica_crea
```

Test limitato:

```powershell
python -m database.seeds.import_anagrafica_crea --dry-run --limite 10
```

## Risultato verificato

- 900 righe validate;
- 900 alimenti creati;
- 900 corpi nutrienti creati;
- 0 alimenti senza corpo nutriente;
- 66 avvisi sul numero di campioni.

Il report è scritto in:

```text
data/raw/crea/summary/database_anagrafica_import.json
```
