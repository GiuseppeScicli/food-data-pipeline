# Estrazione dei dati CREA

## Messaggio chiave

I dati sono stati estratti dalle pagine web del CREA con una **pipeline Python
progettata per essere affidabile, non solo per funzionare**. Ogni fase usa solo
l'output validato della fase precedente. Gli errori finiscono in report
separati dai dati. La pubblicazione è atomica: o tutto il batch è valido, o
resta la versione precedente. Gli snapshot storicizzano le versioni complete.
In una presentazione da curriculum questo è il punto che mostra competenze di
*data engineering*, oltre che di analisi.

## Il problema da risolvere

La fonte non offre un file scaricabile: ogni alimento è una **pagina HTML** con
una tabella anagrafica e una tabella nutrizionale. Bisognava quindi:

1. trovare tutti gli alimenti pubblicati, cioè il catalogo dei link;
2. scaricare le pagine senza sovraccaricare il sito e senza scaricare di nuovo
   quelle già valide;
3. trasformare le tabelle HTML in dati strutturati, controllando che ogni
   pagina corrisponda davvero all'alimento atteso;
4. accorgersi se la fonte cambia nel tempo.

## Le fasi della pipeline

Codice in `data_extraction/` (entry point `python -m data_extraction.main`).

| Fase | Cosa fa | Controlli principali | Output |
|---|---|---|---|
| 1. Catalogo e HTML | Legge la pagina indice CREA, costruisce il catalogo dei link e scarica o riusa le pagine | Un HTML in cache è riusato solo se contiene entrambe le tabelle e il codice alimento dichiarato coincide con il nome del file | `links/food_links.json`, `html_foods/<codice>.html` |
| 2. Anagrafica e LanguaL | Estrae nome, categoria, nome scientifico, parte edibile, ecc. e i descrittori LanguaL | Codice dichiarato = nome del file; anomalie LanguaL registrate ma non bloccanti | `food_data/foods.csv`, `food_langual.json` |
| 3. Composizione | Estrae un CSV nutrizionale per alimento (valore per 100 g, min, max, porzione, metodica, origine, referenze) | Classe nutrizionale riconosciuta, nove celle coerenti con le intestazioni; **batch atomico**: un solo errore annulla la pubblicazione | `composition/data/alimento_<codice>.csv` (900 file) |
| Confronto tra versioni | Confronta link e hash SHA-256 degli HTML con l'ultimo snapshot, poi i dati estratti degli HTML cambiati | Solo in un aggiornamento online completo | `summary/version_comparison.json` |
| Snapshot | Copia immutabile dei dati correnti con un manifest | Creato solo se l'aggiornamento è completo, online e i dati sono cambiati | `data/snapshots/crea/<id>/` |

## Scelte progettuali da raccontare

- **Validazione prima del riuso.** Una pagina in cache vecchia o corrotta non
  entra mai nell'output: viene riscaricata, oppure segnalata.
- **Pubblicazione atomica.** I CSV vengono scritti in una cartella temporanea e
  sostituiscono quelli pubblicati solo se *tutti* gli alimenti sono validi.
  Non esiste quindi uno stato "metà vecchio e metà nuovo".
- **Errori separati dai dati.** Quattro report JSON (link non validi, errori di
  download, anomalie anagrafiche, errori di composizione) vengono riscritti a
  ogni esecuzione, anche vuoti. Così un errore vecchio non viene scambiato per
  uno attuale.
- **Modalità senza rete.** Con `--modalita-link esistenti` la pipeline lavora
  solo sulla cache, senza nessuna richiesta HTTP: utile per i test e per non
  sollecitare la fonte.
- **Test automatici con fixture.** La pipeline è coperta da test pytest su HTML
  e JSON di esempio in `tests/data_extraction/`, senza chiamate al sito reale.

## Stato attuale

- 900 alimenti nel catalogo, 900 HTML validi, 900 CSV di composizione.
- L'ultima esecuzione registrata (`data/raw/crea/summary/import_summary.json`)
  è in modalità `esistenti`, con stato `completata`: la pipeline rilegge la
  cache senza riscaricare.
- La cartella `data/snapshots/crea/` oggi è vuota: nessun aggiornamento online
  completo con dati cambiati ha ancora prodotto uno snapshot. In
  presentazione conviene presentare lo snapshot come *meccanismo previsto*,
  non come archivio già popolato.
- L'estrazione è considerata **conclusa**: le analisi lavorano sul database
  popolato da questi file, non rieseguono la pipeline.

## Schema per la slide

Versione semplificata del flusso. Quella completa, con tutti i rami di errore,
è in [Flusso della pipeline](../../data_extraction/pipeline_flow.md).

```mermaid
flowchart LR
    A[Sito CREA<br/>pagine HTML] --> B[Catalogo link<br/>+ cache HTML validata]
    B --> C[Anagrafica<br/>+ LanguaL]
    C --> D[Composizione<br/>900 CSV, batch atomico]
    D --> E[(Database<br/>PostgreSQL)]
    B -.-> R[Report errori JSON]
    C -.-> R
    D -.-> R
    D -.-> S[Snapshot versionati<br/>+ confronto tra versioni]
```

## Materiale per la presentazione

| Slide proposta | Contenuto | Materiale | Note per la slide |
|---|---|---|---|
| "Dal web ai dati strutturati" | Le tre fasi e i loro output | Schema Mermaid qui sopra (esportabile in PNG/SVG da GitHub o da mermaid.live) | Un'icona per fase; evidenziare le frecce tratteggiate dei report |
| "Affidabilità by design" | Validazione cache, batch atomico, report separati, snapshot | Elenco "Scelte progettuali" | È la slide che mostra competenze di ingegneria dei dati: 4 punti, una riga ciascuno |
| (facoltativa) "Architettura del codice" | Moduli e responsabilità | Diagramma in [Architettura](../../data_extraction/architecture.md) | Solo se il pubblico è tecnico |
| (facoltativa) Esempio di output | Un CSV di composizione | `data/raw/crea/composition/data/alimento_000020.csv` (screenshot di poche righe) | Mostra concretamente cosa si estrae da una pagina |

---

[Indice dell'interpretazione](../README.md) · Precedente: [Il CREA](01_crea_e_fonte_dati.md) · Successivo: [Il database](03_database.md)
