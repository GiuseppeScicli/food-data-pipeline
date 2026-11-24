# Chiavi degli alimenti

`data/chiavi/chiavi_alimenti_descrizioni.xlsx` è compilato a mano e ha due fogli usati:

- `complessivo`: un alimento per riga; la chiave è nella colonna **`chiave_proposta`**
  (la colonna `chiave` conserva la versione precedente e non è usata). Ogni
  alimento ha **una sola** chiave, una chiave può essere condivisa da più alimenti;
- `descrizioni`: colonne `chiave` e `descrizione`, una descrizione per chiave.

Gli altri fogli (`vocabolario`, `riepilogo_modifiche`) sono note di lavoro e non
sono letti. La versione precedente del file è conservata come
`data/chiavi/chiavi_alimenti_vecchia_versione.xlsx` e non è più usata.

Lo script `chiavi/conteggio_chiavi.py` ricava il numero di alimenti per chiave.

```bash
python -m chiavi.conteggio_chiavi
```

Opzioni: `--excel` (default `data/chiavi/chiavi_alimenti_descrizioni.xlsx`) e `--output`
(default `data/chiavi/conteggio_chiavi.json`). L'Excel deve essere chiuso: se è
aperto in Excel il file risulta bloccato e la lettura fallisce.

## Controllo con il database

Prima di scrivere il JSON il foglio `complessivo` viene confrontato con
`anagrafica_alimenti`, letta in una transazione di sola lettura. Sono errori:

- fogli `complessivo` o `descrizioni` assenti, colonne `codice_alimento`,
  `nome_alimento`, `chiave_proposta` (o, in `descrizioni`, `chiave` e
  `descrizione`) assenti;
- `codice_alimento` vuoto o duplicato;
- `chiave` vuota;
- codice presente nell'Excel ma non nel database;
- codice presente nel database ma non nell'Excel;
- `nome_alimento` diverso da quello del database. Il confronto è **esatto**:
  maiuscole, spazi e punteggiatura contano;
- `chiave` con spazi all'inizio o alla fine;
- chiavi che differiscono solo per maiuscole o spazi (es. `Farro` e `farro`);
- nel foglio `descrizioni`: chiave vuota, con spazi ai bordi, ripetuta o non usata
  da nessun alimento.

Una chiave senza descrizione **non** è un errore (nel database avrà
`descrizione` NULL). Gli spazi all'inizio e alla fine delle descrizioni vengono
tolti; una descrizione vuota equivale a nessuna descrizione.

Le righe completamente vuote sono ignorate; le altre colonne (es. `categoria`)
non sono controllate. Se c'è almeno un errore lo script stampa l'elenco completo,
esce con codice 1 e **non** scrive né modifica il JSON.

## Output

`data/chiavi/conteggio_chiavi.json`: oggetto `{"chiave": numero_alimenti}` con le
chiavi in ordine alfabetico, UTF-8. Il file viene rigenerato a ogni esecuzione
riuscita (scrittura atomica tramite file temporaneo).

## Importazione nel database

Chiavi e descrizioni si importano nelle tabelle `chiave` e `chiave_alimento` con
`database/seeds/import_chiavi_alimenti.py`, che usa gli stessi controlli di
questo script, e si verificano con `database/checks/verifica_chiavi_alimenti.py`.
Struttura, regole e comandi in
[Chiavi degli alimenti](../docs/database/15_chiavi_alimenti.md).

## Test

```bash
python -m pytest tests/chiavi -q
```

Test `unit`: Excel creato in `tmp_path` e anagrafica in SQLite in memoria, nessun
accesso al database operativo.
