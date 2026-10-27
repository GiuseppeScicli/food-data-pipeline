# Documentazione del database alimentare

Questa cartella descrive la progettazione, la creazione e il popolamento del
database PostgreSQL usato dal progetto `food-data-pipeline`.

La documentazione copre sia gli aspetti tecnici sia le decisioni qualitative
adottate per trasformare i dati CREA in una struttura relazionale verificabile,
rieseguibile e adatta a evoluzioni future.

## Stato attuale

- Database configurato: `nutrizione_db`.
- Gestione dello schema: SQLAlchemy e Alembic.
- Migrazioni applicate: cinque; revisione corrente `9c4a2f0d7e61`.
- Anagrafiche importate: 900.
- `Corponutriente` creati: 900, uno per alimento.
- Cataloghi nutrizionali popolati: 123 elementi.
- Tecniche popolate: 38.
- Corpi facoltativi e valori nutrizionali: da importare nella fase successiva.
- Regole di conversione e deduplicazione dei valori: definite e verificate
  sui dati sorgente.
- Modelli delle sette tabelle `valore_*`: estesi con campi testuali, limiti e
  risultati per porzione; migrazione applicata e schema allineato ai modelli.
- Importatore dei corpi facoltativi: implementato e verificato in simulazione
  su 900 alimenti, con 2.607 corpi previsti; caricamento da eseguire nello step 7.
- Importatore dei valori: implementato e verificato nello step 5 su una copia
  isolata, con 28.807 misurazioni uniche; caricamento applicativo da eseguire
  nello step 7.
- Controlli e report: rafforzati nello step 6, con verifica della persistenza
  prima del commit, riconciliazione dei conteggi e salvataggio JSON atomico.

## Indice

1. [Architettura e configurazione](01_architettura_e_configurazione.md)
2. [Modello relazionale](02_modello_relazionale.md)
3. [Migrazioni](03_migrazioni.md)
4. [Importazione dell'anagrafica](04_importazione_anagrafica.md)
5. [Importazione dei cataloghi](05_importazione_cataloghi.md)
6. [Qualità e decisioni sui dati](06_qualita_dati.md)
7. [Sviluppi futuri](07_sviluppi_futuri.md)
8. [Regole di importazione dei valori](08_regole_importazione_valori.md)
9. [Importazione dei corpi facoltativi](09_importazione_corpi.md)
10. [Importazione dei valori](10_importazione_valori.md)
11. [Controlli e report](11_controlli_e_report.md)

## Componenti principali

```text
app/core/config.py
app/core/database.py
app/models/alimenti.py
database/migrations/
database/seeds/import_anagrafica_crea.py
database/seeds/import_cataloghi_crea.py
database/seeds/import_corpi_crea.py
database/seeds/import_valori_crea.py
database/seeds/report_importazione.py
data/raw/crea/
```

Le migrazioni gestiscono la struttura del database. Gli script in
`database/seeds` gestiscono invece il caricamento dei dati già estratti e
validati dalla pipeline CREA.
