# Interfaccia a riga di comando

## Forme di avvio

Dalla root del repository è consigliato l'avvio come modulo:

```powershell
python -m data_extraction.main
```

È supportato anche l'avvio diretto:

```powershell
python data_extraction\main.py
```

Per visualizzare l'help:

```powershell
python -m data_extraction.main --help
```

## Opzioni

### `--modalita-link aggiorna`

È il valore predefinito. Recupera il catalogo CREA, aggiorna il JSON locale,
valida la cache e scarica gli HTML necessari.

```powershell
python -m data_extraction.main --modalita-link aggiorna
```

Se la rete non è disponibile può essere usato un catalogo locale valido, ma
l'esecuzione viene marcata come fallback offline e non genera snapshot.

### `--modalita-link esistenti`

Usa esclusivamente catalogo e HTML locali. Non esegue richieste di rete e non
crea snapshot.

```powershell
python -m data_extraction.main --modalita-link esistenti
```

Il catalogo atteso si trova in:

```text
data/raw/crea/links/food_links.json
```

Ogni HTML mancante o non valido viene registrato come errore.

### `--consenti-risultati-parziali`

Permette di continuare dopo un download incompleto:

```powershell
python -m data_extraction.main --consenti-risultati-parziali
```

Senza questa opzione, la pipeline salva un riepilogo di interruzione e solleva
un errore. L'opzione non forza la pubblicazione di una composizione parziale:
le garanzie atomiche del batch restano attive.

### `--limite N`

Elabora soltanto i primi `N` elementi del catalogo, dove `N` deve essere un
intero maggiore di zero:

```powershell
python -m data_extraction.main --limite 5
```

Il limite viene applicato in modo coerente a download, anagrafiche e
composizioni. Con questa opzione:

- il confronto con versioni precedenti non viene eseguito;
- non viene creato uno snapshot;
- il riepilogo contiene `esecuzione_limitata: true` e `limite_alimenti`;
- gli output correnti rappresentano soltanto il sottoinsieme selezionato.

Quest'ultimo punto è importante: il batch delle composizioni pubblicato
contiene solo i primi `N` alimenti. Dopo una prova limitata occorre eseguire una
pipeline completa prima di considerare gli output come dataset pubblicabile.

## Combinazioni utili

Prova rapida completamente offline:

```powershell
python -m data_extraction.main --modalita-link esistenti --limite 5
```

Prova limitata con aggiornamento della cache:

```powershell
python -m data_extraction.main --modalita-link aggiorna --limite 5
```

Aggiornamento best effort:

```powershell
python -m data_extraction.main --modalita-link aggiorna --consenti-risultati-parziali
```

Esecuzione completa destinata alla creazione di una nuova versione:

```powershell
python -m data_extraction.main --modalita-link aggiorna
```

## Codici di errore e diagnosi

Gli errori non vengono convertiti in codici di uscita applicativi specifici.
Un'eccezione non gestita produce un'uscita Python non riuscita. Prima di
propagare un download incompleto, la pipeline salva comunque il riepilogo e i
report disponibili.

