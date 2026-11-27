# Food Data Pipeline

**Dalle pagine web ai cluster nutrizionali e di sapore.**
Un'analisi statistica end-to-end delle *Tabelle di composizione degli alimenti*
del CREA: estrazione dei dati, database relazionale, PCA, clustering con
verifica della stabilità ed embedding testuali.

> **Fonte dei dati:** CREA – Centro di ricerca Alimenti e Nutrizione,
> *Tabelle di composizione degli alimenti*,
> <https://www.alimentinutrizione.it/tabelle-nutrizionali/ricerca-per-alimento>

`Python` · `PostgreSQL` · `SQLAlchemy` · `Alembic` · `pandas` · `scikit-learn` ·
`SciPy` · `Plotly` · `Ollama` · `pytest`

📊 **Presentazione del progetto:**
[italiano (PDF)](presentazione_progetto/Food%20Data%20Pipeline%20%E2%80%93%20Analisi%20statistica%20delle%20tabelle%20di%20composizione%20degli%20alimenti%20CREA.pdf) ·
[English (PDF)](presentazione_progetto/Food%20Data%20Pipeline%20%E2%80%93%20Statistical%20Analysis%20of%20CREA%20Food%20Composition%20Tables%20%E2%80%93%20EN%20images.pdf)

---

## In sintesi

| 900 | 28 807 | 98 % | 5 |
|:---:|:---:|:---:|:---:|
| alimenti estratti dal CREA | misurazioni verificate | della varianza nutrizionale da 3 macronutrienti | famiglie nutrizionali stabili tra metodi e scale |

1. **Una fonte autorevole**, estratta con una pipeline validata in un database
   PostgreSQL che supera 23 controlli indipendenti su 23.
2. **Un perimetro pulito**: solo alimenti non cotti, nessun dato inventato; ogni
   area usa gli alimenti con tutte le sue variabili (766, 142, 433, 484).
3. **Tre macronutrienti** (carboidrati, lipidi, proteine) spiegano il 98 % delle
   differenze tra gli alimenti.
4. **Cinque famiglie stabili**: acquosi, proteici magri, proteici e grassi,
   amidacei/zuccherini, grassi. La standardizzazione le separa prima e in modo
   più pulito.
5. **I micronutrienti ritrovano la nutrizione nota**: qualità proteica animale e
   vegetale, cereali poveri di lisina, minerali "firma", super-fonti di vitamine.
6. **Due metodi come verifica**: ARI e AMI distinguono i gruppi robusti dagli
   artefatti dell'algoritmo; ricorre il pattern "stessi gruppi, ordine diverso".
7. **Il sapore si può rappresentare, ma è un continuum**: famiglie di sapore
   riconoscibili e legami trasversali, con gruppi sovrapposti.

![Biplot PC1–PC2 dei macronutrienti in grammi: lo spazio degli alimenti è una V, con l'acqua al vertice](data/analysis/macronutrienti/pca/grafici/biplot_pc1_pc2.png)

*PCA dei macronutrienti in grammi (779 alimenti non cotti): il braccio dei
carboidrati, quello dei lipidi e, al vertice, gli alimenti ricchi d'acqua.*

---

## Il problema

Le tabelle di composizione del CREA sono il riferimento italiano su che cosa
contengono gli alimenti: valori per 100 g di parte edibile, con metodica,
origine e referenze per ogni valore. Sono però pubblicate come **una pagina
HTML per alimento**, senza un file da scaricare: il dataset andava costruito.

## Architettura

```mermaid
flowchart LR
    A[Sito CREA<br/>indice + 900 pagine HTML] --> B[1 · Catalogo<br/>food_links.json]
    B --> C[2 · Anagrafica<br/>foods.csv]
    C --> D[3 · Composizione<br/>900 CSV, batch atomico]
    D --> E[(PostgreSQL<br/>seed idempotenti<br/>+ verifica 23/23)]
    E --> F[Analisi nutrizionali<br/>PCA · gerarchico · k-means · ARI/AMI]
    E --> G[Analisi semantica<br/>embedding locali · clustering]
```

### 1. Estrazione dei dati — `data_extraction/`

Pipeline Python in tre fasi: ogni fase usa solo l'output validato della
precedente.

- **Validare prima di riusare**: una pagina in cache è riusata solo se contiene
  entrambe le tabelle e il codice coincide con il nome del file.
- **Pubblicazione atomica**: i file di composizione sostituiscono quelli
  pubblicati solo se tutti i 900 alimenti sono validi.
- **Errori separati dai dati**: quattro report JSON riscritti a ogni esecuzione,
  anche vuoti.
- **Modalità senza rete** (`--modalita-link esistenti`): lavora solo sulla cache,
  per i test e per non sollecitare il sito.
- **Versionamento**: hash SHA-256 di ogni pagina rispetto all'ultimo snapshot.

### 2. Database — `app/`, `database/`

Modello relazionale costruito sulla fonte: anagrafica (900 alimenti), corpi
nutrizionali, 7 tabelle di valori (28 807 righe), cataloghi di 123 elementi e
38 metodiche. Il progetto aggiunge le tabelle `cottura_alimento` (121 cotti
collegati al crudo), `chiave` / `chiave_alimento` (465 chiavi di sapore) ed
`embedding_chiave` (464 vettori × 2 560 dimensioni).

- **Zero ≠ mancante ≠ tracce**: 0 è un valore noto, una cella vuota diventa
  `NULL`, "tr" resta in un campo testuale dedicato.
- **Caricamento idempotente e transazionale**: una transazione per importatore,
  con simulazione preliminare (`--dry-run`); rieseguito non crea né modifica
  nulla.
- **Verifica indipendente**: uno script separato rilegge le sorgenti in sola
  lettura: 23 confronti su 23 superati, nessun duplicato né orfano.
- Schema gestito con **Alembic** (SQLAlchemy ORM).

### 3. Analisi — `analisi/`

Uno schema unico per ogni area: **descrivere** (PCA), **raggruppare** (due
metodi di clustering, K = 2…65), **verificare la stabilità** (ARI e AMI, matrici
K × K, cluster abbinati con Jaccard). Un gruppo trovato da entrambi i metodi è
un risultato; trovato da uno solo è un'ipotesi.

| Area | Alimenti | Variabili | Metodi confrontati |
|---|---:|---|---|
| Macronutrienti (grammi e z-score) | 766 | proteine, lipidi, carboidrati | k-means vs complete |
| Aminoacidi essenziali | 142 | 9 essenziali per 100 g di proteine | complete vs Ward |
| Vitamine | 433 | B1, B2, B3, A (RE), C | complete vs Ward |
| Minerali | 484 | Ca, Fe, P, K, Na | complete vs Ward |
| Semantica (sapore) | 464 chiavi | embedding a 2 560 dimensioni | k-means vs complete (coseno) |

Ogni analisi legge il database in una transazione di sola lettura e scrive
`riepilogo.json` (parametri, conteggi, stato) ed `errori.json` (ogni esclusione
con il motivo). k-means++ con 50 avvii e seme fisso 42.

L'**analisi semantica** descrive il sapore di ogni chiave con un testo scritto a
mano e lo trasforma in un vettore con il modello locale `qwen3-embedding:4b`
tramite Ollama: nessun costo, e i testi non escono dal computer.

---

## Struttura del repository

```text
data_extraction/        Pipeline di estrazione CREA (fasi, orchestrazione, utilità)
app/core/               Configurazione e connessione al database
app/models/             Modelli SQLAlchemy
database/migrations/    Revisioni Alembic
database/seeds/         Importatori idempotenti dei dati nel database
database/checks/        Verifiche di integrità in sola lettura
data_cottura/, chiavi/  Arricchimenti: stato di cottura e chiavi di sapore
analisi/                PCA e clustering per macronutrienti, aminoacidi,
                        vitamine, minerali e semantica
data/analysis/          Risultati: grafici PNG/HTML, Excel, riepilogo.json
docs/                   Documentazione tecnica e interpretazione dei risultati
tests/                  Suite pytest organizzata per componente
tools/, test-metrics/   Telemetria delle esecuzioni dei test
presentazione_progetto/ Presentazione in PDF (italiano e inglese)
```

I dati grezzi CREA (`data/raw/`) e gli snapshot (`data/snapshots/`) non sono
versionati: si rigenerano con la pipeline di estrazione.

## Riprodurre il progetto

**Requisiti:** Python 3.13, PostgreSQL; [Ollama](https://ollama.com) con il
modello `qwen3-embedding:4b` solo per l'analisi semantica.

```bash
python -m pip install -r requirements-dev.txt
cp .env.example .env          # imposta DATABASE_URL
```

```bash
# 1. Estrazione (scarica le pagine dal sito CREA)
python -m data_extraction.main

# 2. Schema del database
alembic upgrade head

# 3. Popolamento (ogni importatore accetta --dry-run)
python -m database.seeds.import_anagrafica_crea
python -m database.seeds.import_cataloghi_crea
python -m database.seeds.import_corpi_crea
python -m database.seeds.import_valori_crea
python -m database.checks.verifica_dataset_crea

# 4. Un'analisi, per esempio la PCA dei macronutrienti
python -m analisi.macro.pca.pca
```

Arricchimenti (cottura, chiavi, embedding) e comandi di ogni analisi sono
descritti nella [documentazione](docs/README.md).

## Test

```bash
python -m pytest tests -q -m "unit and not slow"
python -m pytest tests -q
```

I test usano fixture HTML e JSON, senza chiamate al sito CREA. Il database
operativo è bloccato per l'intera sessione di test (`conftest.py`): ogni
connessione aperta tramite l'engine dell'applicazione fallisce subito, e i test
che usano un database lavorano su una sessione di test dedicata. I marker pytest (`unit`, `integration`, `smoke`, `regression`, `db`,
…) sono registrati in `pytest.ini`; durate ed esiti di ogni esecuzione vengono
registrati automaticamente ([telemetria dei test](test-metrics/README.md)).

---

## Documentazione

- [Indice generale](docs/README.md)
- [Estrazione dei dati CREA](docs/data_extraction/README.md)
- [Database alimentare](docs/database/README.md)
- **[Interpretazione dei risultati](docs/interpretazione_risultati/README.md)**:
  la lettura complessiva, dalla fonte alla semantica
- Analisi: [macronutrienti](docs/analisi_macronutrienti/README.md) ·
  [aminoacidi](docs/analisi_aminoacidi/README.md) ·
  [vitamine](docs/analisi_vitamine/README.md) ·
  [minerali](docs/analisi_minerali/README.md) ·
  [semantica](docs/analisi_semantica/README.md)

## Limiti dichiarati

- **Campioni non casuali**: dipendono da che cosa il CREA ha analizzato per
  intero (aminoacidi sbilanciati sui proteici; ai minerali mancano i fast food).
- **Valori medi puntuali**: nessuna incertezza sui singoli alimenti.
- **Code lunghe non trasformate** in vitamine e minerali: gli estremi guidano
  componenti e prime divisioni.
- **Contenuto per 100 g, non profilo**: gli alimenti acquosi si raggruppano a
  prescindere dalla composizione relativa.
- **Nessuna scelta formale di K**: la scelta resta interpretativa ed è
  dichiarata come tale.

Sviluppi previsti: trasformazione logaritmica o metodi robusti per i
micronutrienti, validazione interna e bootstrap in tutte le aree, un indice di
purezza per categoria, confronto tra cluster nutrizionali e cluster di sapore.

## Fonte dei dati

Tutti i dati nutrizionali di questo progetto provengono da:

**CREA – Consiglio per la ricerca in agricoltura e l'analisi dell'economia
agraria, Centro di ricerca Alimenti e Nutrizione — *Tabelle di composizione
degli alimenti*.**

- Tabelle di composizione: <https://www.alimentinutrizione.it/tabelle-nutrizionali/ricerca-per-alimento>
- Sito del CREA: <https://www.crea.gov.it>

I dati appartengono al CREA. Questo progetto ne propone una rielaborazione
statistica a scopo di studio e non è affiliato al CREA né da esso approvato.
Per qualsiasi uso dei dati fare riferimento alla fonte originale e alle sue
condizioni d'uso.

## Licenza

| Cosa | Licenza |
|---|---|
| Codice sorgente | [MIT](LICENSE) |
| Analisi, documentazione e presentazioni (`docs/`, `data/analysis/`, `data/chiavi/`, `data/classificazioni/`, `presentazione_progetto/`) | [CC BY 4.0](LICENSE-CC-BY-4.0.md) |
| Dati nutrizionali di origine | Condizioni d'uso del CREA |

La licenza CC BY 4.0 copre il contributo originale dell'autore; i valori
nutrizionali restano del CREA anche quando compaiono nei risultati. Chi
riutilizza le analisi deve citare sia l'autore sia il CREA (vedi
[come citare](LICENSE-CC-BY-4.0.md#come-citare)).

## Autore

**Giuseppe Scicli** · [github.com/GiuseppeScicli](https://github.com/GiuseppeScicli)
