# Il database

## Messaggio chiave

I file estratti sono stati caricati in un **database relazionale PostgreSQL**
progettato attorno alla struttura della fonte: un'anagrafica degli alimenti,
sette "corpi" nutrizionali, cataloghi degli elementi misurabili e tabelle dei
valori. Il popolamento è **idempotente** (rieseguito, non crea duplicati),
**atomico** (una transazione per importatore) e **verificato** da un controllo
indipendente che rilegge le sorgenti e confronta il database tabella per tabella.
Sopra i dati CREA il progetto ha aggiunto tre livelli propri: stato di cottura,
chiavi di sapore ed embedding. Sono questi livelli a rendere possibili le
analisi.

## Tecnologie

| Componente | Strumento | Dove |
|---|---|---|
| Database | PostgreSQL (`nutrizione_db`) | connessione da variabile d'ambiente, mai nei file versionati |
| Modelli ORM | SQLAlchemy | `app/models/alimenti.py` |
| Versionamento dello schema | Alembic, 9 revisioni | `database/migrations/versions/` |
| Popolamento | Script di seed | `database/seeds/` |
| Controlli di integrità | Script di verifica in sola lettura | `database/checks/` |

## Struttura: come è articolato

Il modello separa **chi è l'alimento** (anagrafica), **quali gruppi di nutrienti
ha** (corpi), **cosa si può misurare** (cataloghi), **quanto vale** (valori) e
**come è stato misurato** (tecnica).

```mermaid
erDiagram
    ANAGRAFICA_ALIMENTI ||--|| CORPONUTRIENTE : "1-1"
    ANAGRAFICA_ALIMENTI ||--o| CORPOMINERALE : "0..1"
    ANAGRAFICA_ALIMENTI ||--o| CORPOVITAMINE : "0..1"
    ANAGRAFICA_ALIMENTI ||--o| CORPOAMINOACIDI : "0..1"
    ANAGRAFICA_ALIMENTI ||--o| CORPOGRASSI : "0..1"
    ANAGRAFICA_ALIMENTI ||--o| CORPOZUCCHERI : "0..1"
    ANAGRAFICA_ALIMENTI ||--o| CORPOALTRI : "0..1"
    CORPONUTRIENTE ||--o{ VALORE_MACRONUTRIENTE : contiene
    MACRONUTRIENTE ||--o{ VALORE_MACRONUTRIENTE : "elemento"
    TECNICA ||--o{ VALORE_MACRONUTRIENTE : "metodica"
    ANAGRAFICA_ALIMENTI ||--|| COTTURA_ALIMENTO : "stato cottura"
    ANAGRAFICA_ALIMENTI ||--o{ COTTURA_ALIMENTO : "crudo di riferimento"
    ANAGRAFICA_ALIMENTI ||--|| CHIAVE_ALIMENTO : "ha una chiave"
    CHIAVE ||--|{ CHIAVE_ALIMENTO : "condivisa da"
    CHIAVE ||--o{ EMBEDDING_CHIAVE : "vettore per modello"
```

*Il diagramma mostra per esteso la catena dei macronutrienti. Le altre sei
classi seguono lo stesso schema: corpo → `valore_*` ← catalogo e tecnica.*

### I livelli del modello

| Livello | Tabelle | Cosa garantisce |
|---|---|---|
| Anagrafica | `anagrafica_alimenti` (900 righe) | Codice alimento come **stringa** di 6 caratteri, per non perdere gli zeri iniziali (`000020`) e i prefissi `PC`/`PE` |
| Corpi | `corponutriente` (900, uno per alimento) + 6 corpi facoltativi | `UNIQUE` sull'alimento: al massimo un corpo per classe |
| Cataloghi | `macronutriente`, `minerale`, `vitamina`, `aminoacido`, `grasso`, `zucchero`, `altro` (123 elementi) e `tecnica` (38) | Un nome univoco per ogni elemento e metodica |
| Valori | 7 tabelle `valore_*` (28 807 misurazioni) | `UNIQUE (corpo, elemento, tecnica)`: nessun duplicato, ma più misurazioni con tecniche diverse; valore numerico e valore testuale (`tr`, aminoacido limitante) **separati** |
| Arricchimenti del progetto | `cottura_alimento`, `chiave`, `chiave_alimento`, `embedding_chiave` | Vedi sotto |

### Copertura per classe di nutrienti

Su 900 alimenti, cotti compresi. È la tabella che spiega perché le analisi sui
micronutrienti lavorano su sottoinsiemi.

| Corpo | Alimenti con il corpo | Misurazioni |
|---|---:|---:|
| Macronutrienti (`corponutriente`) | 900 | 9 963 |
| Vitamine | 809 | 3 744 |
| Minerali | 765 | 4 733 |
| Altri | 495 | 548 |
| Grassi (acidi grassi) | 281 | 5 636 |
| Aminoacidi | 207 | 3 964 |
| Zuccheri | 50 | 219 |

Fonte: [Caricamento applicativo](../../database/12_caricamento_applicativo.md).

## Regole sui dati: fedeltà alla fonte

- **Zero ≠ mancante ≠ tracce.** `0` è un valore noto. Una cella vuota diventa
  `NULL` e non viene mai trasformata in zero. `tr` resta in un campo testuale
  dedicato. Le analisi decidono poi in modo esplicito come trattare ciascun caso.
- **Nessuna deduzione.** Unità e metodiche assenti diventano `Non specificata`.
  Descrizioni e metodiche non vengono tradotte né rinominate.
- **Duplicati.** Le 28 818 righe sorgente diventano 28 807 misurazioni uniche:
  le 11 copie identiche vengono accorpate, e due valori in conflitto
  bloccherebbero l'importazione.

## Processo di popolamento e verifica

1. **Migrazioni Alembic** creano e fanno evolvere lo schema (tabelle alimenti,
   metadati CREA, vincoli, campi testuali e porzioni, cottura, chiavi,
   descrizioni, embedding).
2. **Seed** in sequenza: anagrafica → cataloghi e tecniche → corpi → valori.
   Ognuno gira in una sola transazione, con simulazione in sola lettura prima
   dell'esecuzione reale.
3. **Riesecuzione** di controllo: 2 607 corpi e 28 807 valori risultano
   invariati, con zero creazioni e zero aggiornamenti (idempotenza dimostrata).
4. **Verifica indipendente** (`database/checks/verifica_dataset_crea.py`):
   rilegge `foods.csv` e i 900 CSV con una propria logica di conversione, in
   una transazione di sola lettura. Esito: 23 confronti per tabella superati,
   zero errori, nessun duplicato né riferimento orfano.

## Gli arricchimenti che abilitano le analisi

| Tabella | Contenuto | Perché serve |
|---|---|---|
| `cottura_alimento` | 900 righe: 121 alimenti cotti collegati al loro crudo (99 crudi distinti) | Permette di escludere i cotti, che sono trasformazioni del crudo. Tenerli conterebbe lo stesso alimento più volte (**pseudo-replicazione**): le patate crude, per esempio, hanno 5 versioni cotte |
| `chiave` + `chiave_alimento` | 465 chiavi assegnate a mano, una per alimento, 464 con una descrizione del sapore | Raggruppano alimenti affini (es. `Farro` per farro crudo e cotto) e sono il testo dell'analisi semantica |
| `embedding_chiave` | 464 vettori a 2560 dimensioni (`qwen3-embedding:4b`) | Rappresentazione numerica del sapore, su cui lavora la semantica |

I file di lavoro da cui nascono cottura e chiavi
(`data/classificazioni/cottura_alimenti.xlsx`,
`data/chiavi/chiavi_alimenti_descrizioni.xlsx`) passano da un **controllo
umano** prima dell'importazione. Ogni tabella ha il proprio controllo di
integrità in `database/checks/`.

## Materiale per la presentazione

| Slide proposta | Contenuto | Materiale | Note per la slide |
|---|---|---|---|
| "Un database relazionale sulla struttura della fonte" | Livelli del modello | Diagramma ER Mermaid qui sopra, oppure lo schema testuale in [Modello relazionale](../../database/02_modello_relazionale.md) | Colorare in modo diverso le tabelle CREA e gli arricchimenti del progetto |
| "Copertura dei nutrienti" | Quanti alimenti hanno ogni classe | Tabella "Copertura per classe" (meglio come grafico a barre orizzontali) | Collega il database alle scelte di perimetro delle analisi |
| "Qualità del dato" | Zero/mancante/tracce, idempotenza, verifica indipendente | Sezioni "Regole sui dati" e "Processo di popolamento" | Tre icone: fedeltà, idempotenza, verifica (23/23 confronti superati) |
| "Arricchimenti del progetto" | Cottura, chiavi, embedding | Tabella "Gli arricchimenti" | Ponte verso le analisi: senza `cottura_alimento` niente perimetro pulito, senza chiavi niente semantica |

---

[Indice dell'interpretazione](../README.md) · Precedente: [Estrazione dei dati](02_estrazione_dati.md) · Successivo: [Dalla base dati alle analisi](04_dalla_base_dati_alle_analisi.md)
