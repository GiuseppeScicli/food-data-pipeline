# Importazione dei cataloghi

## Obiettivo

Lo script `database/seeds/import_cataloghi_crea.py` estrae le descrizioni e le
metodiche univoche dalle 900 composizioni CREA. Ogni elemento viene salvato una
sola volta e sarà riutilizzato tramite il proprio ID durante l'importazione dei
valori.

Esempio:

```text
Proteine → una riga in macronutriente
Farro 14,6 g → riferimento all'ID di Proteine
Pasta 12,5 g → riferimento allo stesso ID
```

## Riutilizzo della pipeline esistente

Lo script richiama `estrazione_dati_alimento()` già usata dalla pipeline CREA.
In questo modo beneficia delle verifiche esistenti su:

- classi nutrizionali;
- numero e ordine delle colonne;
- intestazioni HTML;
- codice alimento;
- quantità e unità della porzione;
- normalizzazione dell'output.

## Mappatura

| Classe CREA | Modello | Campo del nome |
|---|---|---|
| `corponutriente` | `Macronutriente` | `nome_macronutriente` |
| `corpominerali` | `Minerale` | `nome_minerale` |
| `corpovitamine` | `Vitamina` | `nome_vitamina` |
| `corpoaminoacidi` | `Aminoacido` | `nome_aminoacido` |
| `corpograssi` | `Grasso` | `nome_grasso` |
| `corpozuccheri` | `Zucchero` | `nome_zucchero` |
| `corpoaltri` | `Altro` | `nome_altro` |

## Controlli

Prima della scrittura lo script:

- normalizza gli spazi;
- rifiuta descrizioni vuote;
- verifica che la stessa descrizione non abbia unità discordanti;
- deduplica le metodiche;
- crea una tecnica convenzionale `Non specificata` se la metodica è vuota;
- usa `Non specificata` come unità quando la fonte non ne dichiara una.

L'unità non viene dedotta scientificamente: una deduzione non documentata
altererebbe la fonte. Le 4.230 unità vuote riguardano soprattutto le righe degli
aminoacidi e vengono rese visibili nel report.

## Modalità operative

Validazione completa:

```powershell
python -m database.seeds.import_cataloghi_crea --dry-run
```

Importazione:

```powershell
python -m database.seeds.import_cataloghi_crea
```

## Risultato verificato

| Catalogo | Elementi |
|---|---:|
| Macronutrienti | 13 |
| Minerali | 13 |
| Vitamine | 22 |
| Aminoacidi | 20 |
| Grassi | 35 |
| Zuccheri | 8 |
| Altri | 12 |
| Tecniche | 38 |

Totale elementi nutrizionali: 123.

Sono state rilevate:

- 1.695 righe con metodica vuota;
- 4.230 righe con unità vuota.

Il report è scritto in:

```text
data/raw/crea/summary/database_cataloghi_import.json
```
