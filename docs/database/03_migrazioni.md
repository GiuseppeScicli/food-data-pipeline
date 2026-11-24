# Migrazioni Alembic

## Configurazione

`alembic.ini` si trova nella root e usa:

```ini
script_location = database/migrations
```

`database/migrations/env.py`:

- legge `DATABASE_URL` dalla configurazione applicativa;
- importa i modelli alimentari;
- espone `Base.metadata` ad Alembic;
- abilita il confronto dei tipi;
- supporta modalità online e offline.

## Cronologia

### `69a181bdc7ed` — Creazione tabelle alimenti

Ha creato:

- anagrafica;
- sette corpi nutrizionali;
- sette cataloghi;
- sette tabelle dei valori;
- tabella delle tecniche;
- chiavi esterne e vincoli anti-duplicato.

La migrazione ha inoltre rimosso tre vecchie tabelle utenti. L'ordine è stato
corretto per eliminare prima le tabelle figlie e infine `users`. Anche il
`downgrade` ricrea prima la tabella padre e poi le figlie.

### `6b2b7c42b38a` — Aggiunta metadati CREA

Ha aggiunto all'anagrafica:

- `categoria`;
- `parte_edibile`;
- `numero_campioni`.

Ha aggiunto a tutte le tabelle `Valore_*`:

- `origine_dato`;
- `referenze`.

### `1f4f27aeb051` — Vincoli dell'anagrafica

Ha reso:

- `nome_scientifico` facoltativo;
- `categoria` obbligatoria.

La scelta riflette la qualità reale della fonte: la categoria è sempre
presente, mentre il nome scientifico può mancare.

### `1621b75ff1ec` — Unità della porzione standard

Ha aggiunto `unita_porzione_standard` a tutti i corpi. Quantità della porzione
e unità sono così conservate separatamente senza confonderle con il riferimento
standard di `100 g`.

### `9c4a2f0d7e61` — Risultati testuali, limiti e valori per porzione

Applicata il 27 ottobre 2026, dopo la revisione `1621b75ff1ec`.
Ha aggiunto cinque colonne nullable a ciascuna delle sette tabelle `valore_*`,
per un totale di 35 colonne:

| Colonna | Tipo SQLAlchemy | Significato |
|---|---|---|
| `valore_testuale` | `String` | Tracce e risultati qualitativi per 100 g |
| `min` | `Float` | Minimo nutrizionale dichiarato dalla fonte |
| `max` | `Float` | Massimo nutrizionale dichiarato dalla fonte |
| `valore_porzione` | `Float` | Risultato numerico per porzione |
| `valore_porzione_testuale` | `String` | Risultato testuale per porzione |

L'upgrade aggiunge esclusivamente le colonne, senza modificare valori
preesistenti, chiavi esterne o vincoli univoci. Il downgrade rimuove le cinque
colonne da ogni tabella, in ordine inverso; eventuali dati successivamente
inseriti in queste colonne vengono rimossi insieme ad esse.

Verifiche eseguite:

- SQL PostgreSQL offline: 35 aggiunte nell'upgrade e 35 rimozioni nel downgrade,
  senza operazioni di rimozione delle tabelle;
- upgrade e downgrade su una copia isolata dello schema PostgreSQL, comprensiva
  dei dati esistenti e di una misurazione di prova per ciascuna classe;
- scrittura e lettura dei nuovi risultati numerici e testuali sulla copia;
- conservazione dei dati preesistenti, delle chiavi esterne e dei vincoli
  univoci dopo il ciclo upgrade/downgrade;
- rimozione della copia di verifica tramite rollback della transazione;
- applicazione al database `nutrizione_db` e confronto finale con i modelli:
  nessuna differenza di schema residua;
- confronto di conteggi e contenuti delle colonne preesistenti, prima e dopo
  l'applicazione: dati identici in tutte le 23 tabelle applicative.

Restano presenti 900 anagrafiche, 900 `corponutriente`, 123 elementi nei
cataloghi e 38 tecniche. Questa migrazione prepara lo schema; il caricamento
dei corpi facoltativi e dei valori appartiene agli step successivi.

### `b7d3e5a1c924` — Tabella `cottura_alimento`

Applicata il 23 novembre 2026, dopo la revisione `9c4a2f0d7e61`. Crea la
tabella `cottura_alimento` con chiave primaria, due chiavi esterne verso
`anagrafica_alimenti`, i vincoli `ck_cottura_alimento_crudo_coerente` e
`ck_cottura_alimento_crudo_diverso` e l'indice
`ix_cottura_alimento_codice_alimento_crudo`. Non modifica tabelle esistenti.
Il downgrade rimuove indice e tabella, con i dati eventualmente presenti.

Verifiche eseguite:

- test su SQLite: upgrade, schema conforme al modello, downgrade;
- SQL PostgreSQL generato in modalità offline per upgrade e downgrade;
- applicazione a `nutrizione_db` e confronto con i modelli: nessuna differenza.

A differenza della `9c4a2f0d7e61`, non è stata provata su una copia PostgreSQL
isolata prima dell'applicazione. Contenuto e popolamento in
[Stato di cottura degli alimenti](14_cottura_alimenti.md).

### `d4c8a1f2b6e3` — Tabelle `chiave` e `chiave_alimento`

Applicata il 24 novembre 2026, dopo la revisione `b7d3e5a1c924`. Crea `chiave`
(chiave primaria `id`, vincoli `uq_chiave_nome` e `ck_chiave_nome_valido`) e
`chiave_alimento` (chiave primaria `codice_alimento`, chiavi esterne verso
`anagrafica_alimenti` e `chiave`, indice `ix_chiave_alimento_id_chiave`). Non
modifica tabelle esistenti. Il downgrade rimuove indice e tabelle, con i dati
eventualmente presenti.

Verifiche eseguite: test su SQLite di upgrade, schema conforme ai modelli e
downgrade; SQL PostgreSQL generato in modalità offline; dopo l'applicazione a
`nutrizione_db`, nessuna differenza fra modelli e schema. Non provata su una
copia PostgreSQL isolata prima dell'applicazione. Contenuto e popolamento in
[Chiavi degli alimenti](15_chiavi_alimenti.md).

### `e5f1b9c3a7d2` — Descrizione delle chiavi

Applicata il 24 novembre 2026, dopo la revisione `d4c8a1f2b6e3`. Aggiunge a
`chiave` la colonna facoltativa `descrizione` (`VARCHAR`, `NULL` ammesso). Il
downgrade rimuove la colonna e le descrizioni presenti.

Verifiche eseguite: test su SQLite di upgrade (righe esistenti con descrizione
`NULL`), schema conforme ai modelli e downgrade; dopo l'applicazione a
`nutrizione_db`, nessuna differenza fra modelli e schema. Non provata su una
copia PostgreSQL isolata prima dell'applicazione.

## Comandi operativi

Stato corrente:

```powershell
alembic current
```

Generazione di una nuova migrazione:

```powershell
alembic revision --autogenerate -m "descrizione"
```

Applicazione:

```powershell
alembic upgrade head
```

Rollback di una revisione:

```powershell
alembic downgrade -1
```

## Regola di sicurezza

Ogni migrazione autogenerata deve essere revisionata prima dell'applicazione.
Alembic confronta il database con i modelli caricati: una tabella esistente ma
non importata nei metadata può essere interpretata come rimossa e generare un
`drop_table` indesiderato.

### `f6a2c8d4e1b5` — Tabella `embedding_chiave`

Applicata il 24 novembre 2026, dopo la revisione `e5f1b9c3a7d2`.
Crea `embedding_chiave` (chiave primaria `id_chiave, modello`, chiave esterna
verso `chiave` con `ON DELETE CASCADE`, colonna `embedding REAL[]`, vincoli CHECK
su dimensione, testi e impronta; su PostgreSQL anche
`ck_embedding_chiave_vettore` sull'array). Non modifica tabelle esistenti. Il
downgrade rimuove la tabella con i dati.

Verifiche eseguite: test su SQLite di upgrade, schema conforme al modello e
downgrade; SQL PostgreSQL generato in modalità offline; dopo l'applicazione a
`nutrizione_db`, vincolo sull'array presente e nessuna differenza fra modello e
schema. Non provata su una copia PostgreSQL isolata. Contenuto e popolamento in
[Embedding delle chiavi](16_embedding_chiavi.md).
