# Stato di cottura degli alimenti

## Esito

Tabella `cottura_alimento` creata con la migrazione `b7d3e5a1c924` e popolata il
23 novembre 2026 sul database `nutrizione_db`:

| Voce | Valore |
|---|---:|
| Righe, una per alimento dell'anagrafica | 900 |
| Alimenti cotti (`stato_cottura = true`) | 121 |
| Alimenti non cotti | 779 |
| Alimenti crudi di riferimento distinti | 99 |

La riesecuzione dell'importatore ha restituito 900 righe invariate e il controllo
`verifica_cottura_alimenti` è stato superato.

## Significato dei dati

Un alimento è **cotto** quando è la versione cotta di un alimento presente anche
crudo nell'anagrafica; `codice_alimento_crudo` indica quel crudo. Gli alimenti
con "cotto" nel nome ma senza controparte cruda (es. "Prosciutto cotto") hanno
`stato_cottura = false`. Più cotti possono riferirsi allo stesso crudo: ad esempio
`006500` (Patate, crude) ha cinque versioni cotte.

## Struttura

```text
ANAGRAFICA_ALIMENTI 1 ── 1    COTTURA_ALIMENTO          (codice_alimento)
ANAGRAFICA_ALIMENTI 1 ── 0..N COTTURA_ALIMENTO          (codice_alimento_crudo)
```

| Colonna | Tipo | Obbligatoria | Significato |
|---|---|---:|---|
| `codice_alimento` | `VARCHAR(6)` | sì | Chiave primaria ed esterna verso `anagrafica_alimenti` |
| `stato_cottura` | `BOOLEAN` | sì | `true` se versione cotta di un crudo presente |
| `codice_alimento_crudo` | `VARCHAR(6)` | no | Chiave esterna verso `anagrafica_alimenti`; indicizzata |

Vincoli del database:

- `ck_cottura_alimento_crudo_coerente`: il crudo è presente se e solo se
  `stato_cottura` è `true`;
- `ck_cottura_alimento_crudo_diverso`: il crudo è diverso dall'alimento stesso.

Che il crudo di riferimento non sia a sua volta cotto non è esprimibile con un
vincolo CHECK: lo garantiscono il generatore, l'importatore e il controllo.

Nel modello `CotturaAlimento` (`app/models/alimenti.py`) le relazioni sono
`alimento`, `alimento_crudo` e, dal lato dell'anagrafica, `Angrafica_alimenti.cottura`.

## Flusso

```text
anagrafica_alimenti ──(sola lettura)──> data_cottura/genera_cottura_alimenti.py
                                           │
                                           ▼
                         data/classificazioni/cottura_alimenti.xlsx   (controllo umano)
                                           │
                                           ▼
                         database/seeds/import_cottura_alimenti.py ──> cottura_alimento
                                           │
                                           ▼
                         database/checks/verifica_cottura_alimenti.py (sola lettura)
```

```powershell
python -m data_cottura.genera_cottura_alimenti
python -m database.seeds.import_cottura_alimenti --dry-run
python -m database.seeds.import_cottura_alimenti
python -m database.checks.verifica_cottura_alimenti
```

**Le correzioni si fanno nel codice, non nell'Excel.** Il file viene rigenerato a
ogni esecuzione; collegamenti mancanti o errati si correggono con `VARIANTI_COTTE`
e `NON_VARIANTI_COTTE` in `data_cottura/cottura.py` (vedi il
[README del modulo](../../data_cottura/README.md)), poi si rigenera e si reimporta.

## Importatore

`database/seeds/import_cottura_alimenti.py` legge dal foglio `cottura` solo
`codice_alimento`, `stato_cottura` e `codice_alimento_crudo`; nome, categoria e
note servono alla lettura umana. I codici numerici riprendono gli zeri iniziali.

Bloccano l'importazione, senza alcuna scrittura:

- foglio o colonne obbligatorie assenti, file vuoto;
- codici non validi o ripetuti, `stato_cottura` diverso da 0/1;
- cotto senza crudo, non cotto con crudo, alimento collegato a sé stesso;
- crudo assente nel file o a sua volta cotto;
- file e `anagrafica_alimenti` che non contengono esattamente gli stessi alimenti.

Sono elencati tutti i problemi trovati, non solo il primo. Come gli altri
importatori, opera in una sola transazione, supporta `--dry-run`, crea, aggiorna
o lascia invariata ogni riga senza duplicati, verifica la persistenza prima del
commit e salva un report JSON atomico in
`data/classificazioni/report/cottura_alimenti_import.json`. Il report contiene
solo l'ultima esecuzione e, come tutta la cartella `data/`, non è versionato.

## Controllo

`database/checks/verifica_cottura_alimenti.py` legge il database in sola lettura e
verifica che ogni alimento abbia esattamente una riga, che stato e crudo siano
coerenti e che nessun crudo di riferimento sia cotto. Esce con codice 1 se un
controllo fallisce.

## Verifiche eseguite

- Il generatore riproduce i 121 collegamenti cotto→crudo del file rivisto a mano
  `classificazione_alimenti_.xlsx`, senza differenze di stato, crudo o nome.
- Migrazione: test su SQLite di upgrade, conformità al modello e downgrade; SQL
  PostgreSQL generato in modalità offline; dopo l'applicazione a `nutrizione_db`,
  nessuna differenza fra modelli e schema.
- Importazione: simulazione, importazione (900 creati, commit), riesecuzione
  (900 invariati) e controllo superato.
- Test: `tests/data_cottura/`, `tests/database/test_modello_cottura_alimento.py`,
  `tests/database/seeds/test_import_cottura_alimenti.py` e
  `tests/database/checks/test_verifica_cottura_alimenti.py`.

Non è stato usato un PostgreSQL di test dedicato: la migrazione non è stata
provata su PostgreSQL prima dell'applicazione a `nutrizione_db`.

## Effetto sulla verifica finale CREA

`verifica_dataset_crea` confrontava l'impronta di **tutte** le tabelle con lo
stato certificato del [caricamento applicativo](12_caricamento_applicativo.md):
dopo questa modifica il controllo `caricamento_step7` falliva perché
differivano `alembic_version` e la nuova `cottura_alimento`, pur con tabelle
CREA, sequenze e file sorgente identici allo stato certificato.

Il confronto è stato quindi limitato alle tabelle e alle sequenze CREA (vedi
[Verifica finale](13_verifica_finale.md#riconciliazione-con-lo-step-7)). La
verifica rieseguita risulta `verificato`, con zero errori, 23 tabelle
confrontate ed escluse `alembic_version` e `cottura_alimento`.
