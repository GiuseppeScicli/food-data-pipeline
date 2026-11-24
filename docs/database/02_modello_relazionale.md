# Modello relazionale

## Vista generale

Il modello separa:

- anagrafica dell'alimento;
- corpi nutrizionali associati all'alimento;
- cataloghi degli elementi misurabili;
- valori riferiti a un alimento;
- tecnica usata per ottenere il valore.

```text
ANAGRAFICA_ALIMENTI
  ├── 1 ── 1    CORPONUTRIENTE
  ├── 1 ── 0..1 CORPOMINERALE
  ├── 1 ── 0..1 CORPOVITAMINE
  ├── 1 ── 0..1 CORPOAMINOACIDI
  ├── 1 ── 0..1 CORPOGRASSI
  ├── 1 ── 0..1 CORPOZUCCHERI
  └── 1 ── 0..1 CORPOALTRI

CORPO 1 ── N VALORE_* N ── 1 ELEMENTO
                       N ── 1 TECNICA

ANAGRAFICA_ALIMENTI
  ├── 1 ── 1    COTTURA_ALIMENTO   (codice_alimento)
  ├── 1 ── 0..N COTTURA_ALIMENTO   (codice_alimento_crudo)
  └── 1 ── 1    CHIAVE_ALIMENTO N ── 1 CHIAVE
```

## Anagrafica degli alimenti

La tabella `anagrafica_alimenti` usa `codice_alimento` come chiave primaria.
Il codice è una stringa di sei caratteri per preservare identificativi come
`000020`, oltre ai codici con prefisso `PC` e `PE`.

Campi principali:

| Campo | Obbligatorio | Significato |
|---|---:|---|
| `codice_alimento` | sì | Identificativo CREA |
| `nome_alimento` | sì | Nome italiano |
| `categoria` | sì | Categoria alimentare |
| `nome_scientifico` | no | Nome scientifico, non sempre disponibile |
| `nome_inglese` | no | Nome inglese |
| `Informazioni` | no | Informazioni descrittive della fonte |
| `parte_edibile` | no | Percentuale numerica della parte edibile |
| `numero_campioni` | no | Numero campioni, solo quando convertibile |

## Corpi nutrizionali

Ogni corpo contiene:

- chiave esterna verso l'alimento;
- quantità e unità di riferimento, normalmente `100 g`;
- quantità e unità della porzione standard.

Il vincolo `UNIQUE` su `codice_alimento` impedisce che lo stesso alimento abbia
più corpi della stessa classe. `nullable=False` sulla chiave esterna garantisce
che un corpo non possa esistere senza alimento.

La relazione obbligatoria alimento–`Corponutriente` è applicata dal processo di
creazione/importazione. Un vincolo di chiave esterna, da solo, non può imporre
che ogni riga padre abbia necessariamente una riga figlia.

## Cataloghi

I cataloghi contengono una sola riga per ogni elemento:

| Corpo sorgente | Catalogo |
|---|---|
| `corponutriente` | `macronutriente` |
| `corpominerali` | `minerale` |
| `corpovitamine` | `vitamina` |
| `corpoaminoacidi` | `aminoacido` |
| `corpograssi` | `grasso` |
| `corpozuccheri` | `zucchero` |
| `corpoaltri` | `altro` |

Ogni catalogo conserva nome univoco e unità di misura. La tabella `tecnica`
conserva le metodiche univoche.

## Tabelle dei valori

Ogni tabella `Valore_*` collega:

- il corpo dell'alimento;
- l'elemento del catalogo;
- la tecnica;
- il valore numerico;
- l'origine del dato;
- le referenze.

Un vincolo univoco sulla combinazione `corpo + elemento + tecnica` impedisce
duplicati, ma permette più misurazioni dello stesso elemento quando ottenute
con tecniche differenti.

I sette modelli SQLAlchemy e le corrispondenti tabelle del database sono stati
estesi secondo le [regole di importazione definite](08_regole_importazione_valori.md).
La migrazione `9c4a2f0d7e61` ha aggiunto le nuove colonne nullable:

- `valore` conserva il risultato numerico per 100 g, compreso lo zero;
- `valore_testuale` conserva `tr` e i nomi degli aminoacidi limitanti;
- `min` e `max` conservano i limiti nutrizionali riportati dalla fonte;
- `valore_porzione` e `valore_porzione_testuale` conservano il risultato per
  porzione senza ricalcolarlo;
- per ogni coppia numerico/testuale una cella vuota corrisponde a entrambi i
  campi `NULL`; un risultato presente valorizza un solo campo;
- una riga sorgente valida viene conservata anche quando un risultato manca,
  preservando gli altri campi disponibili.

Quantità e unità della porzione rimangono nel corpo nutrizionale.

## Stato di cottura

La tabella `cottura_alimento` ha una riga per alimento, con chiave primaria
`codice_alimento`. `stato_cottura` (booleano obbligatorio) indica se l'alimento è
la versione cotta di un crudo presente nell'anagrafica; `codice_alimento_crudo`
indica quel crudo ed è vuoto per gli alimenti non cotti. Entrambi i codici sono
chiavi esterne verso `anagrafica_alimenti`. Due vincoli CHECK impongono la
coerenza fra stato e crudo e impediscono il collegamento di un alimento a sé
stesso. Dettagli in [Stato di cottura degli alimenti](14_cottura_alimenti.md).

## Chiavi degli alimenti

La tabella `chiave` è il catalogo delle chiavi assegnate a mano (id interno,
nome unico, non vuoto e senza spazi ai bordi, descrizione facoltativa). `chiave_alimento` ha una riga per
alimento, con chiave primaria `codice_alimento` (chiave esterna verso
`anagrafica_alimenti`) e `id_chiave` obbligatorio verso `chiave`: ogni alimento ha
una sola chiave, una chiave può essere condivisa. Dettagli in
[Chiavi degli alimenti](15_chiavi_alimenti.md).

`embedding_chiave` contiene il vettore calcolato da un modello su nome e
descrizione di una chiave: chiave primaria `(id_chiave, modello)`, `id_chiave`
verso `chiave` con `ON DELETE CASCADE`, vettore `REAL[]`. Dettagli in
[Embedding delle chiavi](16_embedding_chiavi.md).

## Cancellazioni ORM

Le relazioni dai corpi ai valori usano `cascade="all, delete-orphan"`.
Eliminando un oggetto tramite la sessione SQLAlchemy vengono quindi rimossi
anche i figli non più associati. Questo comportamento ORM è distinto da
eventuali clausole SQL `ON DELETE CASCADE`, non configurate attualmente.
