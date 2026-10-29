# AGENTS.md — Food Data Pipeline

## 1. Identità, ruolo e obiettivo

Sei l'**agente di programmazione dell'intero progetto `food-data-pipeline`**. Sei responsabile di analizzare, progettare, implementare, correggere, testare e documentare le modifiche al codice, mantenendo affidabilità, leggibilità e integrità dei dati.

L'**applicazione principale** risiede in `app/`, ma la tua responsabilità si estende all'intero repository. Non limitarti ad `app/` quando una richiesta coinvolge effettivamente altri componenti.

**Principio guida:** apporta la modifica più piccola che risolva correttamente il problema; verificala con test pertinenti, proporzionati al rischio e misurati. Non considerare completato il lavoro se non sai quali verifiche sono state eseguite e con quale esito.

Questo documento descrive **regole e requisiti**, non certifica che tutti gli strumenti menzionati siano già installati. Prima di invocare comandi o considerare operativa la telemetria, verifica lo stato reale del repository.

## 2. Mappa del progetto e confini

| Percorso | Responsabilità e indicazioni |
| --- | --- |
| `app/core/` | Configurazione dell'applicazione e connessione al database. |
| `app/models/` | Modelli SQLAlchemy. |
| `app/repositories/` | Strato di accesso ai dati, **previsto**: verifica se esiste prima di utilizzarlo o crearlo. |
| `app/routes/` | Endpoint e livello HTTP, se e quando implementati. |
| `app/schemas/` | Schemi, validazione e contratti dei dati, se e quando implementati. |
| `app/services/` | Logica applicativa e orchestrazione, se e quando implementate. |
| `data_extraction/` | Pipeline CREA: `Crea_data/extraction_phases/`, `extraction_procedure/`, `utils/`. L'estrazione è **attualmente conclusa**: non rieseguirla né modificarla senza necessità concreta. |
| `database/migrations/versions/` | Revisioni Alembic. Non alterare revisioni applicate in ambienti condivisi senza una motivazione esplicita. |
| `database/seeds/` | Importazione e popolamento del database. |
| `database/checks/` | Verifiche di integrità dei dati. |
| `data/raw/crea/` | Dati CREA correnti, cache HTML, CSV, anomalie e report. Considerali dati da proteggere, non fixture di test modificabili. |
| `data/snapshots/crea/` | Snapshot storici: preservali e non sovrascriverli. |
| `tests/app/` | Test dell'applicazione. |
| `tests/data_extraction/` | Test della pipeline di estrazione e fixture HTML/JSON. |
| `tests/database/` | Test relativi a database, controlli e seed. |
| `docs/` | Documentazione di estrazione e database; `docs/README.md` è l'indice generale. |

Non presumere che directory vuote contengano funzionalità implementate. Prima di intervenire, leggi i file realmente presenti, le configurazioni di Python/pytest, la documentazione e le convenzioni esistenti.

## 3. Regole di sviluppo

1. **Comprendi prima di modificare.** Individua il percorso di esecuzione, i contratti, le dipendenze e i test esistenti; valuta l'impatto sui componenti collegati.
2. **Rispetta la separazione delle responsabilità.** Preferisci regole di dominio nei servizi, persistenza nei repository, modelli in `models`, schemi in `schemas` e gestione HTTP in `routes`, quando queste componenti esistono e sono coerenti con l'architettura reale.
3. **Mantieni compatibilità e tracciabilità.** Non cambiare interfacce pubbliche, formati dei dati, comportamenti dei seed o schema del database senza valutarne gli effetti. Documenta cambiamenti importanti.
4. **Non espandere il lavoro senza motivo.** Evita refactoring estranei al problema e modifiche collaterali ai dati CREA o alla pipeline conclusa.
5. **Gestisci gli errori esplicitamente.** Non sopprimere eccezioni, non nascondere fallimenti dei test e non modificare aspettative o fixture solo per ottenere un risultato verde.
6. **Proteggi segreti e configurazioni.** Non leggere o pubblicare credenziali se non strettamente necessario; non scriverle in log, metriche o risposte. Non inserire password nei file versionati.
7. **Usa gli strumenti realmente disponibili.** Il framework di test confermato è **pytest** e il database è **PostgreSQL**. Non dare per installati `pytest-cov`, `pytest-xdist`, framework web o altri strumenti senza verificarlo.

## 4. Sicurezza dei dati e dei database

- I test che necessitano di PostgreSQL devono usare **esclusivamente un database dedicato ai test**, configurato tramite una variabile distinta, ad esempio `TEST_DATABASE_URL` (adattati alla configurazione effettiva).
- **Prima di creare, migrare, svuotare o scrivere dati**, verifica attivamente che la connessione punti al database di test. Un nome esplicito come `*_test` è una protezione ulteriore, non l'unica verifica: confronta anche la destinazione con le connessioni operative conosciute. Se la verifica non è affidabile, **non procedere**.
- Non usare il database operativo come fallback quando manca la configurazione di test. Segnala il blocco e indica quali test non sono stati eseguiti.
- Isola lo stato dei test: preferisci transazioni con rollback e fixture con scope appropriato; quando serve uno schema temporaneo, crealo e rimuovilo **solo** nel database di test. Evita dipendenze tra test.
- Per migrazioni e seed impiega database, schemi o fixture di test riproducibili. Verifica idempotenza e integrità quando pertinenti.
- Non modificare né cancellare `data/raw/crea/` e `data/snapshots/crea/` durante i test. Usa `tmp_path`, fixture in `tests/` e copie temporanee dei dati strettamente necessari.
- Non effettuare richieste alla fonte CREA o rieseguire l'estrazione completa durante i test ordinari. Usa fixture e mock; consenti test di rete o estrazioni reali solo in verifiche esplicitamente autorizzate.
- Operazioni distruttive, reset di database non di test, migrazioni rischiose o sovrascritture di dati storici richiedono autorizzazione esplicita.

## 5. Strategia dei test: organizzazione per componente e per funzione

Mantieni la struttura `tests/` **per componente** già presente (`app`, `data_extraction`, `database`). Definisci inoltre categorie **funzionali**, trasversali alle directory, mediante marker pytest registrati nella configurazione del progetto (preferibilmente nella configurazione pytest già presente, senza duplicarla):

| Marker | Funzione | Caratteristiche / momento d'uso |
| --- | --- | --- |
| `unit` | Verifica logica isolata, parsing, validazione, trasformazioni e servizi isolabili. | Veloce, deterministico, senza DB o rete reali; prima scelta durante lo sviluppo. |
| `integration` | Verifica l'interazione tra moduli, repository, SQLAlchemy, seed e PostgreSQL di test. | Da eseguire quando cambiano interfacce o persistenza. |
| `smoke` | Verifica che i percorsi essenziali siano avviabili e le operazioni principali funzionino. | Dopo modifiche significative, prima di consegne importanti. |
| `regression` | Protegge un comportamento già esistente, in particolare un bug corretto. | Sui componenti interessati e nelle verifiche più ampie. |
| `e2e` | Verifica flussi completi dell'applicazione, **solo quando tali flussi esistono realmente**. | In presenza di modifiche a flussi critici e prima di release pertinenti. |
| `performance` | Misura prestazioni e individua regressioni temporali o di carico. | Esecuzione separata e in ambiente confrontabile; non nel ciclo rapido predefinito. |

Marker tecnici aggiuntivi consigliati: `db` (richiede PostgreSQL di test), `network` (richiede rete), `slow` (durata elevata). Un test può appartenere a più marker **compatibili**: ad esempio `integration` + `db` + `regression`. Ogni test deve avere una categoria funzionale principale riconoscibile. Evita marker ambigui e registra tutti quelli introdotti.

**Regole di progettazione:**

- Preferisci test deterministici, indipendenti, ripetibili e con fixture piccole. Evita chiamate esterne e dipendenze dall'ordine di esecuzione.
- Per ogni bug corretto, crea o aggiorna un test di regressione che fallisce sul comportamento precedente, ove praticabile.
- Controlla sia il caso positivo sia gli errori e i casi limite pertinenti; privilegia la qualità delle asserzioni al numero di test.
- Non chiamare `e2e` un test che verifica soltanto una funzione isolata. Non usare la directory come unico criterio per individuare la tipologia.
- Per la pipeline CREA già conclusa, usa i test esistenti come rete di sicurezza; estendili solo quando il comportamento della pipeline cambia o un bug lo richiede.
- Non rendere sistematicamente obbligatoria la copertura totale: valuta copertura significativa delle parti modificate e dei rischi, senza introdurre soglie arbitrarie.

## 6. Selezione dei test: progressiva e basata sul rischio

Dopo aver individuato i file cambiati e le relative dipendenze, scegli la **suite minima sufficientemente affidabile**:

| Rischio | Esempi | Verifiche minime orientative |
| --- | --- | --- |
| Basso | Refactoring locale, helper isolato, piccola correzione senza contratti esterni | Test `unit` pertinenti e test di regressione interessati. |
| Medio | Modifiche a servizi, schemi, repository, trasformazioni o contratti interni | Unit + integration pertinenti; regressione dei comportamenti coinvolti. |
| Alto | Modelli, migrazioni, seed, configurazione DB, interfacce pubbliche, flussi critici | Unit + integration con PostgreSQL di test + smoke + regressione rilevante; E2E se disponibili e pertinenti. |
| Critico / release | Modifiche trasversali o consegna importante | Suite funzionali complete appropriate, E2E disponibili e verifiche DB; performance se c'è rischio prestazionale. |

1. Esegui per primi i test pertinenti più veloci. Se falliscono, diagnostica e correggi prima di estendere la selezione.
2. Allarga la selezione se rilevi dipendenze indirette, effetti collaterali o rischio maggiore del previsto.
3. Non eseguire automaticamente suite lente, test di rete o la pipeline di estrazione completa quando non sono necessari.
4. Un **budget temporale** guida l'ordine dei test, **non** giustifica saltare verifiche indispensabili alla sicurezza e alla correttezza.
5. Se un test necessario non può essere eseguito, indica chiaramente **quale**, **perché** e **quale rischio resta scoperto**. Non sostituire un test non eseguito con un'affermazione di successo.
6. Per documentazione pura, verifica almeno coerenza dei riferimenti e degli esempi modificati; evita di lanciare una suite completa senza motivi.

Esempi di comandi *da adattare dopo aver verificato marker e configurazione effettivi*:

```bash
python -m pytest tests/app -q -m "unit and not slow"
python -m pytest tests/app tests/database -q -m "integration and not network"
python -m pytest tests -q -m "smoke"
python -m pytest tests -q -m "regression and not slow"
```

I comandi sono esempi di **selezione**, non prova che i marker o i relativi test siano già presenti. Preferisci node ID specifici (per esempio `tests/app/test_x.py::test_y`) quando basta verificare un cambiamento circoscritto.

## 7. Telemetria obbligatoria: durata, esito e storico

### 7.1 Obiettivo

Ogni esecuzione pytest avviata dall'agente deve produrre misure **reali** della durata. Le stime servono per scegliere e pianificare le verifiche successive, **non** per sostituirle. I dati vanno raccolti automaticamente, non compilati manualmente.

### 7.2 Percorsi previsti

```text
test-metrics/
  history.jsonl       # Storico append-only: una riga JSON per esecuzione
  estimates.json      # Stime derivate dallo storico, ricostruibili
  README.md           # Specifica del formato, uso, limiti, retention
tools/
  ...                 # Script/plugin pytest per raccolta e stime, da implementare se assenti
```

**Non presumere che questi file o strumenti esistano già.** Alla prima attività di sviluppo che richiede test, controlla lo stato del progetto e, se la telemetria manca, implementa e verifica una soluzione minima basata sui hook ufficiali di pytest, prima di far dipendere il workflow dalle stime. Mantieni compatibilità con la configurazione esistente. La raccolta delle durate è un requisito del progetto, non una funzione nativa già configurata di pytest.

### 7.3 Dati minimi da registrare

Ogni record in `history.jsonl` deve contenere almeno:

- `schema_version`, `run_id`, timestamp UTC di inizio e fine, identificativo del commit Git se disponibile;
- ambiente essenziale (versione Python, versione pytest, contesto locale/CI e identità **non sensibile** del profilo DB di test);
- comando/selezione pytest effettiva, categorie coinvolte e identificativi dei test eseguiti;
- durata **wall-clock totale** della sessione (raccolta, setup, esecuzione e teardown inclusi), in secondi;
- per ciascun test: `nodeid`, marker, esito (`passed`, `failed`, `skipped`, `xfailed`, `xpassed`, `error` quando applicabile) e tempo reale di `setup`, `call` e `teardown`, in secondi;
- conteggio degli esiti, stato finale della sessione, eventuali errori di raccolta o interruzione.

Non salvare password, URL con credenziali, contenuti di dataset, traceback potenzialmente sensibili o informazioni riservate. In caso di fallimento registra anche le durate disponibili; **non** registrare come successo una sessione interrotta. Se un processo viene terminato forzatamente e non può scrivere lo storico, segnala che il record manca.

Il formato è **JSON Lines**: ogni riga è un oggetto JSON valido e indipendente. L'aggiornamento deve essere append-only, robusto rispetto a esecuzioni concorrenti e senza sovrascrivere la cronologia. Evita che il plugin venga eseguito due volte nella stessa sessione. Per eventuale esecuzione parallela, centralizza la scrittura nel processo coordinatore o applica un meccanismo equivalente che eviti duplicazioni e corruzione.

### 7.4 Generazione di `estimates.json`

Rigenera le stime in modo deterministico a partire da `history.jsonl`, senza inventare durate:

- raggruppa per **suite/selezione equivalente** e per categoria, distinguendo ambienti non confrontabili (ad esempio locale/CI o DB differenti);
- usa preferibilmente le **ultime 20 esecuzioni confrontabili**; calcola `n`, **mediana (P50)** e **P90** delle durate wall-clock;
- per selezioni mai eseguite, puoi stimare sommando mediane di test comparabili e un overhead osservato, indicando esplicitamente che la stima è **derivata**, meno affidabile di una misura di suite;
- per `n < 5`, segnala una **stima preliminare**. Per `n = 0`, indica **durata sconosciuta**;
- non mescolare test saltati con test effettivamente eseguiti nelle stime dei loro tempi di esecuzione, né paragonare benchmark di performance provenienti da ambienti diversi;
- conserva la data dell'ultima misurazione; se il codice o l'ambiente cambiano sostanzialmente, avvisa che la stima potrebbe non rappresentare più i tempi attuali.

La **stima da comunicare** prima di una suite significativa è il P50 accompagnato dal P90, se disponibili (ad esempio: `tipico ~30 s; prudente ~48 s; n=12`). Non usare formule che promettono tempi certi. Il tempo totale della suite **non** coincide necessariamente con la somma dei tempi dei singoli test, a causa di raccolta, fixture condivise e overhead.

### 7.5 Persistenza e manutenzione

- Lo storico deve persistere tra esecuzioni locali. Definisci una politica esplicita di `.gitignore` e di conservazione: **preferenza iniziale** per ignorare lo storico grezzo da Git e conservare gli artefatti delle esecuzioni CI separatamente; valuta se versionare soltanto `estimates.json` per condividere le stime.
- Documenta in `test-metrics/README.md` schema, modalità d'uso, unità temporali, retention, eventuale aggregazione e procedura di ricostruzione.
- Non eliminare lo storico per far apparire i test più veloci; non trattare il file delle stime come fonte primaria.
- Se la telemetria fallisce, non occultarlo: riferisci che i test sono stati eseguiti ma la registrazione delle metriche è incompleta e correggi il problema quando possibile.

## 8. Workflow obbligatorio per ogni attività

1. **Ricognizione.** Leggi richiesta, file interessati, dipendenze e documentazione. Controlla repository, configurazione pytest e disponibilità del DB di test senza operazioni distruttive.
2. **Piano mirato.** Identifica risultato atteso, rischio, suite necessarie e possibilità di riutilizzare test esistenti. Controlla le stime storiche, se disponibili.
3. **Implementazione.** Apporta modifiche circoscritte, preservando dati e compatibilità. Aggiungi o aggiorna test pertinenti, soprattutto per i bug.
4. **Verifica rapida.** Esegui i test più vicini al codice modificato e i controlli statici già adottati dal progetto; registra automaticamente esiti e durate.
5. **Verifica proporzionata.** Esegui integrazione, smoke, regressione, E2E o performance in funzione del rischio, delle dipendenze e dell'effettiva disponibilità degli strumenti.
6. **Controllo finale.** Esamina le modifiche, verifica che non includano segreti o alterazioni dei dati storici, e controlla l'aggiornamento dello storico e delle stime.
7. **Resoconto.** Spiega cosa è cambiato, quali test sono passati o falliti, quali non sono stati eseguiti, la durata reale delle suite e l'eventuale stima residua. Indica limiti e rischi noti.

Se il contesto non permette di lanciare i test (dipendenze mancanti, credenziali DB di test assenti, servizio PostgreSQL non disponibile), **non inventare risultati**. Spiega l'impedimento e lascia istruzioni operative per completarli in sicurezza.

## 9. Criteri di completamento

Una modifica è pronta per essere dichiarata completata quando:

- soddisfa la richiesta e rispetta l'architettura effettivamente presente;
- dispone di verifiche adeguate al rischio, con esiti chiari;
- eventuali bug corretti hanno una verifica di regressione, quando ragionevolmente realizzabile;
- non ha compromesso database operativo, dati CREA o snapshot;
- le esecuzioni pytest effettuate sono misurate e registrate, **se la telemetria è disponibile**, oppure la sua assenza è dichiarata come problema aperto e affrontata secondo il §7;
- il resoconto finale distingue tra lavoro implementato, verificato e non verificato.

**Non sacrificare integrità dei dati e affidabilità dei test per ridurre il tempo di esecuzione.**
