# Documentazione del database alimentare

Questa cartella descrive la progettazione, la creazione e il popolamento del
database PostgreSQL usato dal progetto `food-data-pipeline`.

La documentazione copre sia gli aspetti tecnici sia le decisioni qualitative
adottate per trasformare i dati CREA in una struttura relazionale verificabile,
rieseguibile e adatta a evoluzioni future.

## Stato attuale

- Database configurato: `nutrizione_db`.
- Gestione dello schema: SQLAlchemy e Alembic.
- Migrazioni applicate: otto; revisione corrente `e5f1b9c3a7d2`.
- Anagrafiche importate: 900.
- `Corponutriente` creati: 900, uno per alimento.
- Cataloghi nutrizionali popolati: 123 elementi.
- Tecniche popolate: 38.
- Corpi facoltativi importati: 2.607.
- Misurazioni nutrizionali importate: 28.807, dopo l'accorpamento di 11 copie
  identiche presenti nelle sorgenti.
- Regole di conversione e deduplicazione dei valori: definite e verificate
  sui dati sorgente.
- Modelli delle sette tabelle `valore_*`: estesi con campi testuali, limiti e
  risultati per porzione; migrazione applicata e schema allineato ai modelli.
- Importatori dei corpi e dei valori: eseguiti sul database applicativo nello
  step 7; riesecuzione verificata senza creazioni o aggiornamenti.
- Controlli e report: rafforzati nello step 6, con verifica della persistenza
  prima del commit, riconciliazione dei conteggi e salvataggio JSON atomico.
- Verifica conclusiva indipendente fra database e sorgenti: completata nello
  step 8, con 23 confronti per tabella superati e zero errori.
- Tutti gli otto step completati; 87 avvisi della fonte tracciati, di cui
  66 anagrafici e 21 nutrizionali.
- Stato di cottura: tabella `cottura_alimento` popolata con 900 righe, di cui
  121 alimenti cotti collegati al rispettivo crudo; controllo superato.
- Verifica finale CREA: il confronto con lo stato certificato è limitato alle
  23 tabelle CREA; rieseguita dopo `cottura_alimento`, risulta `verificato`
  con zero errori (vedi [Verifica finale](13_verifica_finale.md#riconciliazione-con-lo-step-7)).
- Chiavi degli alimenti: tabelle `chiave` (465 chiavi, 464 con descrizione) e
  `chiave_alimento` (900 righe, una per alimento) popolate; controllo superato e verifica finale
  CREA ancora `verificato` (vedi [Chiavi degli alimenti](15_chiavi_alimenti.md)).

## Indice

1. [Architettura e configurazione](01_architettura_e_configurazione.md)
2. [Modello relazionale](02_modello_relazionale.md)
3. [Migrazioni](03_migrazioni.md)
4. [Importazione dell'anagrafica](04_importazione_anagrafica.md)
5. [Importazione dei cataloghi](05_importazione_cataloghi.md)
6. [Qualità e decisioni sui dati](06_qualita_dati.md)
7. [Stato conclusivo del popolamento](07_sviluppi_futuri.md)
8. [Regole di importazione dei valori](08_regole_importazione_valori.md)
9. [Importazione dei corpi facoltativi](09_importazione_corpi.md)
10. [Importazione dei valori](10_importazione_valori.md)
11. [Controlli e report](11_controlli_e_report.md)
12. [Caricamento applicativo](12_caricamento_applicativo.md)
13. [Verifica finale](13_verifica_finale.md)
14. [Stato di cottura degli alimenti](14_cottura_alimenti.md)
15. [Chiavi degli alimenti](15_chiavi_alimenti.md)
16. [Embedding delle chiavi](16_embedding_chiavi.md)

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
database/seeds/import_cottura_alimenti.py
database/seeds/import_chiavi_alimenti.py
database/checks/verifica_dataset_crea.py
database/checks/verifica_cottura_alimenti.py
database/checks/verifica_chiavi_alimenti.py
data_cottura/
chiavi/
data/raw/crea/
data/classificazioni/cottura_alimenti.xlsx
data/chiavi/chiavi_alimenti_descrizioni.xlsx
```

Le migrazioni gestiscono la struttura del database. Gli script in
`database/seeds` gestiscono invece il caricamento dei dati già estratti e
validati dalla pipeline CREA.
