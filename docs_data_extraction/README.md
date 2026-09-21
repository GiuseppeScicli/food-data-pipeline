# Documentazione dell'estrazione dati CREA

Questa cartella descrive la parte del progetto che acquisisce, valida, estrae e
versiona i dati alimentari pubblicati da CREA. La pipeline produce un catalogo
di link, una cache HTML, le anagrafiche degli alimenti, i descrittori LanguaL e
un CSV nutrizionale per ogni alimento.

## Indice

- [Architettura e responsabilità dei moduli](architecture.md)
- [Flusso completo della pipeline](pipeline_flow.md)
- [Interfaccia a riga di comando](cli.md)
- [Struttura di dati, report e snapshot](data_layout.md)
- [Test automatici](testing.md)
- [Risoluzione dei problemi](troubleshooting.md)

## Avvio rapido

Dalla root del repository:

```powershell
python -m pip install -r requirements.txt
python -m data_extraction.main
```

Per una prova su pochi alimenti già presenti nella cache:

```powershell
python -m data_extraction.main --modalita-link esistenti --limite 5
```

La modalità limitata modifica gli output correnti usando soltanto il
sottoinsieme selezionato. Non crea snapshot e non esegue il confronto tra
versioni; non deve quindi essere usata per pubblicare un dataset completo.

## Principi della pipeline

1. Ogni fase usa solo l'output validato dalla fase precedente.
2. Gli HTML sono riutilizzati solo quando contengono entrambe le tabelle attese
   e dichiarano il codice alimento corretto.
3. La composizione viene pubblicata come batch atomico: un singolo errore
   impedisce la sostituzione del batch completo precedente.
4. Gli snapshot vengono creati soltanto dopo un aggiornamento online completo.
5. Errori e anomalie vengono salvati in report strutturati, separati dai dati.

