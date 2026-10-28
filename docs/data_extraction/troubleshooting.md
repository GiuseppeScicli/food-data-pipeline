# Risoluzione dei problemi

## Il catalogo locale non viene trovato

La modalità `esistenti` richiede:

```text
data/raw/crea/links/food_links.json
```

Se il file si trova ancora nel vecchio percorso `data/raw/crea/food_links.json`,
spostarlo nella directory `links` oppure rigenerarlo con la modalità
`aggiorna`.

## Il JSON dei link è rifiutato

Controllare che:

- la radice sia una lista non vuota;
- ogni elemento sia una stringa URL HTTP o HTTPS;
- l'ultimo segmento sia un codice numerico, `PC...` o `PE...`;
- non esistano URL duplicati;
- codici uguali non siano associati a URL diversi.

## CREA non è raggiungibile

In modalità `aggiorna`, se esiste un catalogo locale valido, la pipeline può
usarlo come fallback. Il riepilogo avrà `cache_link_offline_usata: true`; il
confronto di versione e lo snapshot non verranno creati.

Se manca anche il catalogo locale, l'esecuzione termina con `RuntimeError`.

## La modalità `esistenti` segnala HTML mancanti

Questa modalità non scarica mai file. Ripetere l'esecuzione in modalità
`aggiorna` oppure aggiungere alla cache gli HTML validi richiesti dal catalogo.

Il dettaglio è disponibile in `errors/download_errors_html.json`.

## Un HTML presente viene considerato non valido

Verificare nel report uno dei motivi:

- `tabella_anagrafica_mancante`;
- `codice_alimento_mancante`;
- `codice_alimento_non_corrispondente`;
- `tabella_composizione_mancante`.

In modalità `aggiorna` viene tentato un nuovo download; in modalità `esistenti`
il file viene soltanto segnalato.

## Il batch delle composizioni non viene pubblicato

Un solo alimento non valido rende il batch parziale. I file temporanei vengono
scartati e la directory precedentemente pubblicata resta invariata. Consultare:

```text
data/raw/crea/errors/composition_errors.json
```

Gli errori con `codice_alimento` valorizzato riguardano singoli alimenti. Quelli
con codice nullo descrivono il batch o la pubblicazione.

## Lo snapshot non viene creato

Controllare `motivo_snapshot_non_creato` nel riepilogo. I valori più comuni
sono:

- `modalita_link_esistenti`;
- `catalogo_online_non_disponibile`;
- `nessun_dato_sorgente_aggiornato`;
- `html_incompleti`;
- `anagrafiche_incomplete`;
- `composizioni_non_pubblicate`;
- `esecuzione_limitata`;
- `errore_creazione_snapshot`.

## Il confronto dei dati estratti non è completato

Il confronto semantico richiede output correnti completi e uno snapshot valido
per gli HTML modificati. Il campo
`motivo_confronto_dati_estratti_non_completato` distingue un confronto omesso
da un errore di lettura o validazione.

## I percorsi del riepilogo o dei link sembrano obsoleti

La configurazione corrente usa:

```text
data/raw/crea/links/food_links.json
data/raw/crea/summary/import_summary.json
```

I file creati prima della modifica di `project_path.py` non vengono migrati
automaticamente.

## Una prova con `--limite` ha lasciato pochi output

È il comportamento previsto: anagrafiche e composizioni correnti vengono
prodotte per il solo sottoinsieme. Eseguire nuovamente la pipeline senza
`--limite` per ricostruire il dataset completo.

## `pytest` restituisce `PermissionError` su Windows

Usare una directory temporanea esplicita:

```powershell
python -m pytest --basetemp=.test-tmp -p no:cacheprovider
```

OneDrive, antivirus e indicizzatori possono inoltre bloccare brevemente una
rinomina. La pubblicazione degli snapshot effettua alcuni tentativi automatici;
se il problema persiste, chiudere i processi che stanno leggendo la directory.

