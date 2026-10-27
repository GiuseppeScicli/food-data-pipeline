# Regole di importazione dei valori CREA

## Stato e ambito

Decisioni definite nello step 1 e verificate sui 900 CSV presenti in
`data/raw/crea/composition/data` il 27 ottobre 2026. Queste regole costituiscono
il contratto per i successivi importatori. Nello step 2 sono state aggiunte ai
sette modelli SQLAlchemy le colonne previste; la migrazione e l'aggiornamento
del database sono stati completati nello step 3 con la revisione
`9c4a2f0d7e61`. Le regole sono state implementate negli importatori dei corpi
(step 4) e dei valori (step 5). Il caricamento applicativo è stato eseguito
nello step 7, come descritto in [Caricamento applicativo](12_caricamento_applicativo.md).

Sono interessate le sette tabelle `valore_*` e i rispettivi corpi nutrizionali.
Le classificazioni di `food_langual.json` sono escluse da questo intervento.
I file sorgente rimangono inalterati, anche in presenza di duplicati o anomalie.

## Normalizzazione e identificazione

- Conservare `codice_alimento` come stringa, inclusi zeri iniziali e prefissi.
- Normalizzare gli spazi iniziali, finali e ripetuti nei campi testuali.
- Conservare descrizioni, unità, metodiche, origine e referenze senza tradurle
  o modificarne il significato.
- Risolvere elemento e tecnica nei cataloghi già popolati. Una metodica vuota
  corrisponde alla tecnica `Non specificata`; un'unità vuota corrisponde
  all'unità di catalogo `Non specificata`, senza deduzioni.
- Segnalare come errori bloccanti classi sconosciute, descrizioni o codici
  assenti, riferimenti mancanti e unità discordanti con il catalogo.

## Risultati numerici, testuali e mancanti

La conversione si applica separatamente a `valore_100g` e `valore_porzione`.

| Contenuto sorgente | Campo numerico | Campo testuale | Regola |
|---|---|---|---|
| `14.6` oppure `14,6` | `14.6` | `NULL` | Convertire il numero |
| `0` | `0.0` | `NULL` | Conservare lo zero come risultato noto |
| `tr` | `NULL` | `tr` | Conservare l'indicazione di tracce |
| `Lisina`, `Leucina`, ecc. nella riga `Aminoacido limitante` | `NULL` | Testo sorgente | Conservare il risultato qualitativo |
| Cella vuota | `NULL` | `NULL` | Rappresentare il dato non disponibile |
| Altro testo in una riga quantitativa | Nessuna scrittura | Nessuna scrittura | Segnalare un errore di conversione |

Destinazioni presenti nei modelli e nel database dopo la migrazione:

| Colonna sorgente | Campo numerico | Campo testuale |
|---|---|---|
| `valore_100g` | `valore` (già presente) | `valore_testuale` |
| `valore_porzione` | `valore_porzione` | `valore_porzione_testuale` |

Per ogni coppia è ammesso al massimo un campo valorizzato. Entrambi i campi
possono essere `NULL` soltanto quando la corrispondente cella è vuota.
L'assenza del risultato non comporta l'eliminazione della riga sorgente:
eventuali limiti, origine e referenze devono poter essere conservati. Le righe
prive sia del risultato per 100 g sia di quello per porzione vanno conteggiate
separatamente nel report.

La virgola è accettata come separatore decimale; non si interpretano separatori
delle migliaia o stringhe contenenti unità come numeri. Sono ammessi soltanto
numeri finiti: `NaN` e infinito sono errori, non dati mancanti. Non applicare
arrotondamenti aggiuntivi o sostituzioni automatiche con zero.

`tr` è un risultato ammesso, non uno scarto. Il nome dell'aminoacido limitante
è anch'esso un risultato ammesso e rimane collegato all'elemento di catalogo
`Aminoacido limitante`, nella tabella `valore_aminoacido`. Non occorre creare
un elemento di catalogo per ogni nome riportato come risultato. Nuovi nomi
testuali sono ammessi in questa riga qualitativa senza limitarli agli otto
nomi osservati nel dataset attuale.

## Minimo, massimo e porzione

- Salvare `min` e `max` come campi numerici nullable della stessa riga
  `valore_*`. Rappresentano i limiti del contenuto nutrizionale riportati
  dalla fonte accanto al risultato per 100 g, non la quantità da consumare.
- Consentire un solo limite valorizzato; non inventare quello mancante.
- Rifiutare limiti testuali o non finiti. Se entrambi sono presenti e
  `min > max`, segnalare un errore bloccante senza invertirli automaticamente.
- Quando il risultato numerico per 100 g è fuori dall'intervallo disponibile,
  conservare risultato e limiti e produrre un avviso. Non imporre un vincolo
  che impedisca di rappresentare queste anomalie già presenti nella fonte.
- Conservare `valore_porzione` esattamente come risultato fornito dalla fonte,
  con la relativa alternativa testuale. Non ricalcolarlo dal valore per 100 g:
  arrotondamenti o incongruenze devono rimanere riconoscibili.
- Salvare `porzione_quantita` e `porzione_unita` nei campi
  `quantita_porzione_standard` e `unita_porzione_standard` del corpo. Verificare
  la coerenza delle coppie presenti tra righe, classi e anagrafica, senza
  scegliere arbitrariamente una porzione in caso di discordanza.
- Quantità e unità entrambe mancanti restano `NULL` e producono un avviso;
  una coppia incompleta o più coppie discordanti costituiscono un errore.
  Un eventuale risultato per porzione senza metadati rimane conservato e
  segnalato, senza attribuirgli una quantità o un'unità dedotta.

## Duplicati e riesecuzioni

La chiave naturale di una misurazione è:

```text
codice_alimento + tipo_nutriente + elemento + tecnica
```

Nel database corrisponde al vincolo già presente
`id_corpo + id_elemento + id_tecnica`. La tecnica vuota deve essere risolta
prima del confronto, usando `Non specificata`.

All'interno dello stesso batch, due righe con questa chiave:

- vengono accorpate se tutti i contenuti coincidono dopo la normalizzazione
  prevista, inclusi risultati, limiti, porzione, unità, origine e referenze;
- producono un errore bloccante se almeno un contenuto è discordante. La
  posizione nel file non costituisce un criterio di precedenza.

Il report deve identificare codice, classe, elemento, tecnica, file e righe
CSV coinvolte, indicando prima occorrenza e copie accorpate. Un duplicato
identico è una copia rimossa dall'importazione, non una misurazione perduta.

Tra batch successivi, una riga sorgente valida con la stessa chiave aggiorna
il record esistente se cambia un contenuto; se coincide viene conteggiata come
invariata. Le celle divenute vuote aggiornano i campi corrispondenti a `NULL`.
Le righe già nel database ma assenti dal nuovo batch non vengono cancellate
automaticamente. Elementi o tecniche differenti restano misurazioni distinte.

## Errori, avvisi e tracciabilità

Gli errori bloccanti impediscono il commit dell'intero importatore. Gli avvisi
conservano il dato sorgente e ne rendono visibile l'anomalia. La stessa
validazione deve valere per `--dry-run` e importazione reale.

Il report deve distinguere risultati numerici, tracce, risultati qualitativi,
campi vuoti, limiti presenti, duplicati accorpati, conflitti, avvisi e record
creati, aggiornati o invariati. Per ogni anomalia deve includere il valore
sorgente e le informazioni necessarie per ritrovare la riga. Una riga con
`tr` o con un aminoacido limitante non deve essere classificata come scartata.

## Riscontro sui dati attuali

I seguenti conteggi riguardano tutte le 28.818 righe sorgente, prima della
deduplicazione. Sono un riferimento del dataset verificato, non costanti da
imporre alle versioni future.

| Campo | Numeri | Testi ammessi | Celle vuote |
|---|---:|---:|---:|
| `valore_100g` | 27.745 | 1.073 | 0 |
| `min` | 93 | 0 | 28.725 |
| `max` | 96 | 0 | 28.722 |
| `valore_porzione` | 18.606 | 622 | 9.590 |

I 1.073 risultati testuali per 100 g comprendono 895 `tr` e 178 aminoacidi
limitanti: Lisina (41), Leucina (51), Solforati (26), Valina (48), Isoleucina
(6), Triptofano (1), Treonina (3) e Istidina (2). Per porzione sono presenti
621 `tr` e un risultato `Leucina`. Non risultano testi nei limiti, coppie di
porzione incomplete, risultati entrambi vuoti o casi con `min > max`.

### Conteggi dopo l'accorpamento dei duplicati

| Classe CREA | Righe sorgente | Copie duplicate | Misurazioni uniche |
|---|---:|---:|---:|
| `corponutriente` | 9.963 | 0 | 9.963 |
| `corpominerali` | 4.733 | 0 | 4.733 |
| `corpovitamine` | 3.744 | 0 | 3.744 |
| `corpoaminoacidi` | 3.964 | 0 | 3.964 |
| `corpograssi` | 5.646 | 10 | 5.636 |
| `corpozuccheri` | 219 | 0 | 219 |
| `corpoaltri` | 549 | 1 | 548 |
| Totale | 28.818 | 11 | 28.807 |

Le 11 copie sono identiche in tutte le colonne e si trovano in
`data/raw/crea/composition/data/alimento_008605.csv`. I numeri di riga includono
l'intestazione CSV come riga 1.

| Elemento | Prima riga | Riga duplicata |
|---|---:|---:|
| C14:0 acido miristico (%) | 39 | 40 |
| C16:0 acido palmitico (%) | 41 | 42 |
| C18:0 acido stearico (%) | 43 | 44 |
| C20:0 acido arachidico (%) | 45 | 46 |
| C22:0 acido beenico (%) | 47 | 48 |
| C16:1 acido palmitoleico (%) | 50 | 51 |
| C18:1 acido oleico (%) | 52 | 53 |
| C20:1 acido eicosenoico (%) | 54 | 55 |
| C18:2 acido linoleico (%) | 57 | 58 |
| C18:3 acido linolenico (%) | 59 | 60 |
| Fitosteroli (mg) | 65 | 66 |

### Anomalie da conservare e segnalare

In `alimento_008003.csv` sono presenti sei risultati per 100 g fuori
dall'intervallo dichiarato. Devono essere importati fedelmente con avviso:

| Elemento | Valore per 100 g | Min | Max |
|---|---:|---:|---:|
| Proteine (g) | 1.0 | 0.1 | 0.2 |
| Lipidi (g) | 0.2 | 0.4 | 0.5 |
| Calcio (mg) | 49 | 19.12 | 26.15 |
| Riboflavina (mg) | 0.04 | 0.05 | 0.05 |
| Vitamina C (mg) | 56 | 0.037 | 0.053 |
| Vitamina A retinolo equivalente (μg) | 319 | 0.049 | 0.062 |

Il controllo dei limiti singoli introdotto nello step 5 rileva anche
`Riboflavina (mg)` in `alimento_008006.csv`, riga 17: valore `0.06`, minimo
assente, massimo `0.05`. Anche questo dato deve essere conservato con avviso.
I risultati fuori da almeno uno dei limiti disponibili sono quindi sette:
sei con entrambi i limiti dichiarati e uno con il solo massimo.
