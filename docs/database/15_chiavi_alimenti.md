# Chiavi degli alimenti

## Esito

Tabelle `chiave` e `chiave_alimento` create con la migrazione `d4c8a1f2b6e3`;
colonna `chiave.descrizione` aggiunta con la migrazione `e5f1b9c3a7d2`. Stato di
`nutrizione_db` dopo l'importazione del 24 novembre 2026 da
`chiavi_alimenti_descrizioni.xlsx`:

| Voce | Valore |
|---|---:|
| Righe di `chiave_alimento`, una per alimento dell'anagrafica | 900 |
| Chiavi nel catalogo `chiave` | 465 |
| Chiavi con descrizione | 464 |
| Chiavi senza descrizione (`Dolce verde`) | 1 |

Rispetto alla prima importazione (360 chiavi, da `chiavi_alimenti.xlsx`), la
seconda ha creato 124 chiavi, eliminato 19 chiavi non più usate, aggiunto la
descrizione a 340 chiavi esistenti e cambiato la chiave di 197 alimenti. La
riesecuzione ha restituito tutto invariato, il controllo
`verifica_chiavi_alimenti` è stato superato e le descrizioni nel database sono
identiche a quelle dell'Excel (spazi ai bordi esclusi).

Durante la prima importazione il controllo sulle chiavi quasi uguali aveva
trovato `Cavolo ` (con spazio finale) su 8 righe accanto a `Cavolo`; lo spazio
era stato rimosso nell'Excel.

## Significato dei dati

Una **chiave** raggruppa alimenti affini (es. `Farro` per farro perlato crudo e
cotto) ed è assegnata a mano. Ogni alimento ha una sola chiave; una chiave può
essere condivisa da più alimenti e può avere una descrizione.

La fonte è `data/chiavi/chiavi_alimenti_descrizioni.xlsx`:

- foglio `complessivo`: un alimento per riga, chiave nella colonna
  **`chiave_proposta`** (la colonna `chiave` conserva la versione precedente e
  non è usata);
- foglio `descrizioni`: colonne `chiave` e `descrizione`;
- i fogli `vocabolario` e `riepilogo_modifiche` sono note di lavoro, non letti.

La versione precedente, `chiavi_alimenti_vecchia_versione.xlsx`, è conservata
ma non più usata.

## Struttura

```text
CHIAVE 1 ── 1..N CHIAVE_ALIMENTO 1 ── 1 ANAGRAFICA_ALIMENTI
```

`chiave`:

| Colonna | Tipo | Obbligatoria | Significato |
|---|---|---:|---|
| `id` | `INTEGER` | sì | Chiave primaria, assegnata dal database; solo interna |
| `nome` | `VARCHAR` | sì | Nome della chiave, unico (`uq_chiave_nome`) |
| `descrizione` | `VARCHAR` | no | Descrizione della chiave; `NULL` se assente nell'Excel |

`chiave_alimento`:

| Colonna | Tipo | Obbligatoria | Significato |
|---|---|---:|---|
| `codice_alimento` | `VARCHAR(6)` | sì | Chiave primaria ed esterna verso `anagrafica_alimenti` |
| `id_chiave` | `INTEGER` | sì | Chiave esterna verso `chiave.id`; indicizzata |

Vincoli del database:

- chiave primaria su `chiave_alimento.codice_alimento`: una sola chiave per alimento;
- `uq_chiave_nome`: due chiavi non possono avere lo stesso nome;
- `ck_chiave_nome_valido`: nome non vuoto e senza spazi all'inizio o alla fine;
- `fk_chiave_alimento_id_chiave`: una chiave usata da almeno un alimento non può
  essere eliminata.

Restano a carico di importatore e controllo, perché non esprimibili con vincoli
semplici: ogni alimento dell'anagrafica ha la sua riga, nessuna chiave è senza
alimenti, nessuna coppia di chiavi differisce solo per maiuscole o spazi.

Nel modello (`app/models/alimenti.py`) le relazioni sono `Chiave.alimenti`,
`ChiaveAlimento.chiave`, `ChiaveAlimento.alimento` e, dal lato dell'anagrafica,
`Angrafica_alimenti.chiave` (eliminare un alimento ne elimina l'assegnazione).

## Flusso

```text
data/chiavi/chiavi_alimenti_descrizioni.xlsx  (compilato a mano)
        │
        ├──> chiavi/conteggio_chiavi.py ──> data/chiavi/conteggio_chiavi.json
        │
        ▼
database/seeds/import_chiavi_alimenti.py ──> chiave, chiave_alimento
        │
        ▼
database/checks/verifica_chiavi_alimenti.py (sola lettura)
```

Applicazione a `nutrizione_db` (eseguita il 24 novembre 2026 per entrambe le
migrazioni, ogni volta con backup `pg_dump` preventivo conservato fuori dal
repository):

```powershell
pg_dump -Fc -f nutrizione_db_backup.dump nutrizione_db
alembic upgrade head
python -m chiavi.conteggio_chiavi
python -m database.seeds.import_chiavi_alimenti --dry-run
python -m database.seeds.import_chiavi_alimenti
python -m database.checks.verifica_chiavi_alimenti
```

Dopo una modifica dell'Excel bastano gli ultimi quattro comandi. L'Excel deve
essere chiuso, altrimenti risulta bloccato e la lettura fallisce.

## Importatore

`database/seeds/import_chiavi_alimenti.py` legge i fogli `complessivo` e
`descrizioni` e applica gli stessi controlli di `chiavi/conteggio_chiavi.py`.
Bloccano l'importazione, senza alcuna scrittura:

- fogli o colonne obbligatorie assenti, file vuoto;
- codice vuoto o ripetuto, chiave vuota o con spazi ai bordi;
- codice assente dall'anagrafica o alimento dell'anagrafica assente dall'Excel;
- nome diverso da quello del database (confronto esatto);
- chiavi che differiscono solo per maiuscole o spazi (es. `Farro` e `farro`);
- nel foglio `descrizioni`: chiave vuota, con spazi ai bordi, ripetuta o non
  usata da nessun alimento.

Una chiave senza descrizione è ammessa e riceve `NULL`. Gli spazi all'inizio e
alla fine delle descrizioni vengono tolti; una descrizione vuota equivale a
nessuna descrizione.

Sono elencati tutti i problemi trovati. Le chiavi sono abbinate **per nome**:

- un nome nuovo crea una chiave con un nuovo id;
- una descrizione cambiata aggiorna la chiave, che mantiene il suo id;
- un alimento che cambia chiave aggiorna solo `id_chiave`;
- una chiave non più usata viene eliminata; una chiave rinominata nell'Excel
  risulta quindi come chiave nuova più eliminazione della vecchia.

Come gli altri importatori, opera in una sola transazione, supporta `--dry-run`,
è rieseguibile senza modifiche, verifica la persistenza (assegnazioni, catalogo
e descrizioni) prima del commit e salva un report JSON atomico in
`data/chiavi/report/chiavi_alimenti_import.json`, non versionato, con l'elenco
delle chiavi senza descrizione.

## Controllo

`database/checks/verifica_chiavi_alimenti.py` legge il database in sola lettura e
verifica che ogni alimento abbia una sola riga, che non esistano righe senza
alimento, chiavi senza alimenti o chiavi quasi uguali e, se
`data/chiavi/conteggio_chiavi.json` esiste, che i conteggi per chiave coincidano.
Riporta il numero di chiavi senza descrizione come informazione. Esce con codice
1 se un controllo fallisce.

## Effetto sulla verifica finale CREA

`verifica_dataset_crea` confronta solo le tabelle e le sequenze elencate in
`TABELLE_CREA`: `chiave` e `chiave_alimento` sono escluse dal confronto come
`cottura_alimento` e non invalidano la certificazione dei dati CREA. Rieseguita
dopo ciascuna importazione, la verifica risulta `verificato` con zero errori.

## Verifiche eseguite

- Test su SQLite in memoria: `tests/chiavi/`,
  `tests/database/test_modello_chiave_alimento.py`,
  `tests/database/seeds/test_import_chiavi_alimenti.py` e
  `tests/database/checks/test_verifica_chiavi_alimenti.py` (vincoli, upgrade,
  conformità al modello, downgrade di entrambe le migrazioni, importazione,
  riesecuzione, rinomina, cambio di descrizione, simulazione e casi bloccanti).
- SQL PostgreSQL generato in modalità offline per la prima migrazione.
- Migrazioni applicate a `nutrizione_db` (`b7d3e5a1c924` → `d4c8a1f2b6e3` →
  `e5f1b9c3a7d2`): nessuna differenza fra modelli e schema dopo ciascuna.
- Seconda importazione: conteggio (465 chiavi, 900 alimenti, nessuna
  discrepanza), simulazione, importazione con commit e persistenza verificata,
  riesecuzione invariata, controllo superato con confronto del JSON, descrizioni
  del database confrontate con l'Excel: identiche.

Non è configurato un PostgreSQL di test (`TEST_DATABASE_URL`): migrazioni e
importatore non sono stati provati su PostgreSQL prima dell'applicazione.
