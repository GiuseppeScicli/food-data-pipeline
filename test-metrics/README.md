# Telemetria dei test

Ogni sessione pytest avviata dalla radice del progetto viene misurata dal plugin
[`tools/pytest_telemetria.py`](../tools/pytest_telemetria.py), caricato da
[`conftest.py`](../conftest.py). La raccolta è automatica: non serve alcuna opzione.

| File | Contenuto | Git |
| --- | --- | --- |
| `history.jsonl` | Storico append-only, una riga JSON per sessione. È la fonte primaria. | ignorato |
| `estimates.json` | Stime derivate dallo storico, rigenerate a fine sessione. | ignorato |
| `README.md` | Questo documento. | versionato |

Storico e stime restano locali perché le durate dipendono dalla macchina: confrontare
tempi di ambienti diversi non è significativo. In CI lo storico va conservato come
artefatto dell'esecuzione.

## Uso

```bash
python -m pytest tests -q -m "unit"
python -m tools.stime_test
```

Il secondo comando rigenera `estimates.json` e stampa le stime, ad esempio
`tipico ~3.1 s; prudente ~3.6 s; n=12`. A fine sessione pytest stampa una riga
`test-metrics:` con l'identificativo del record salvato, oppure un errore esplicito
se la registrazione non è riuscita. In quel caso i test sono stati eseguiti ma lo
storico è incompleto.

Variabili d'ambiente:

- `TEST_METRICS_DIR`: directory alternativa per storico e stime (usata dai test del plugin);
- `TEST_METRICS_DISABLE=1`: disattiva la registrazione (solo per casi eccezionali, da dichiarare);
- `CI`: se valorizzata, il contesto registrato è `ci` invece di `local`;
- `TEST_DATABASE_URL`: se valorizzata, viene registrato solo `backend:nome_database`.

## Formato di `history.jsonl` (schema_version 1)

Tutte le durate sono in **secondi**, i timestamp sono UTC in formato ISO 8601.

| Campo | Significato |
| --- | --- |
| `schema_version`, `run_id` | Versione del formato e identificativo univoco della sessione. |
| `started_at`, `finished_at` | Inizio (`pytest_configure`) e fine (`pytest_sessionfinish`). |
| `git.commit`, `git.dirty` | Commit corrente e presenza di modifiche non committate ai file tracciati. |
| `environment` | `python`, `pytest`, `platform`, `context` (`local`/`ci`), `db_profile`. |
| `invocation.args` | Argomenti pytest, con eventuali credenziali negli URL rimosse. |
| `invocation.selection` | Selezione normalizzata: percorsi relativi, `-m`, `-k`, `--lf`, `--ff`, `--maxfail` e `coverage` (sessione con `--cov`, stimata a parte perché più lenta). |
| `categories` | Marker funzionali dei test eseguiti. |
| `wall_clock_seconds` | Durata reale della sessione: raccolta, setup, esecuzione e teardown. |
| `session_status`, `exit_code` | `passed`, `failed`, `interrupted`, `collection_error`, `internal_error`, `usage_error`, `no_tests_collected`. |
| `counts` | Numero di test per esito. |
| `collected`, `unclassified` | Test selezionati e test privi di marker funzionale. |
| `collection_errors` | Node ID dei moduli non raccolti (senza traceback). |
| `tests[]` | Per ogni test: `nodeid`, `markers`, `outcome`, `setup`, `call`, `teardown`. |

Esiti dei singoli test: `passed`, `failed`, `skipped`, `xfailed`, `xpassed`, `error`
(errore in setup o teardown), `incomplete` (sessione interrotta durante il test).

Non vengono salvati password, URL con credenziali, contenuti dei dataset o traceback.
Se il processo viene terminato forzatamente il record non viene scritto: la sessione
va segnalata come non registrata.

La scrittura avviene con un lock su file (`.history.lock`) e in append, così sessioni
concorrenti non si sovrascrivono. Con pytest-xdist scrive solo il processo coordinatore.

## Calcolo di `estimates.json`

- **suites**: raggruppate per ambiente (contesto, piattaforma, versione Python, profilo
  DB) e selezione equivalente. Si usano solo sessioni `passed` o `failed` (mai
  interrotte), con le ultime 20 esecuzioni: `n`, mediana (`p50`) e `p90` della durata
  wall-clock.
- **tests**: durata `setup + call + teardown` di ogni test eseguito, escludendo
  `skipped`, `error` e `incomplete`.
- **overhead**: tempo della sessione non attribuito ai test (raccolta, plugin, report).
- **categories**: stima **derivata** per marker funzionale = somma delle mediane dei
  test della categoria + overhead. È meno affidabile di una misura di suite.

Con `n < 5` la stima è marcata `preliminary`. Una selezione assente dalle stime ha
durata **sconosciuta**. Il P90 è calcolato con interpolazione lineare tra i ranghi.
`last_measured` e `last_commit` indicano quando è stata presa l'ultima misura: dopo
cambiamenti sostanziali al codice o all'ambiente la stima può non essere più attuale.
La somma dei tempi dei singoli test non coincide con la durata della suite.

## Conservazione

Lo storico non viene sfoltito automaticamente; le stime usano comunque solo le ultime
20 esecuzioni per gruppo. Non cancellare lo storico per far apparire i test più
veloci. Se diventa troppo grande, archiviarlo (ad esempio `history-2026.jsonl`) e
ricominciare con un file vuoto. `estimates.json` si può sempre eliminare e
ricostruire con `python -m tools.stime_test`.
