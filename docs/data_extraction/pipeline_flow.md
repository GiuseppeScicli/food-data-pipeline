# Flusso della pipeline

## Sequenza principale

```mermaid
flowchart TD
    A[Avvio da main.py] --> B[Validazione opzioni]
    B --> C[Preparazione catalogo e HTML]
    C --> D{HTML disponibili?}
    D -- No, modalità rigorosa --> E[Salva riepilogo interrotto]
    E --> F[RuntimeError]
    D -- Sì o best effort --> G[Carica codici dal catalogo]
    G --> H[Applica eventuale limite]
    H --> I{Esecuzione completa online?}
    I -- Sì --> J[Confronta con ultimo snapshot]
    I -- No --> K[Registra motivo del confronto omesso]
    J --> L[Estrae anagrafiche e LanguaL]
    K --> L
    L --> M[Seleziona solo codici anagrafici validi]
    M --> N[Estrae composizioni in area temporanea]
    N --> O{Batch privo di errori?}
    O -- Sì --> P[Pubblica composizioni atomiche]
    O -- No --> Q[Scarta risultati parziali]
    P --> R[Approfondisce dati estratti modificati]
    Q --> S[Costruisce riepilogo]
    R --> S
    S --> T{Aggiornamento completo e pubblicabile?}
    T -- Sì --> U[Crea snapshot atomico]
    T -- No --> V[Registra motivo snapshot omesso]
    U --> W[Salva riepilogo finale]
    V --> W
```

## Fase 1: link e HTML

In modalità `aggiorna` la pagina indice CREA viene richiesta una volta. Il
catalogo online viene confrontato con il JSON locale e quest'ultimo viene
riscritto solo quando necessario. Se CREA non è raggiungibile, la funzione può
usare il catalogo locale valido come fallback.

In modalità `esistenti` non viene effettuata alcuna richiesta HTTP. Il catalogo
locale deve esistere, essere una lista non vuota, contenere URL validi e non
presentare duplicati di URL o codice.

Per ogni codice:

1. si cerca il file HTML nella cache;
2. si verificano tabella anagrafica, codice dichiarato e tabella composizione;
3. un file valido viene riutilizzato;
4. un file assente o non valido viene scaricato solo in modalità `aggiorna`;
5. la risposta viene validata prima di sostituire la cache.

## Fase 2: anagrafica e LanguaL

La pipeline passa esplicitamente i codici del catalogo corrente. I vecchi HTML
rimasti nella cache non possono quindi entrare accidentalmente nell'output.

L'anagrafica viene accettata soltanto se il codice dichiarato coincide con il
nome del file. Le anomalie LanguaL vengono registrate, ma non rendono invalida
l'intera anagrafica: il valore dell'alimento può essere un dizionario vuoto.

## Fase 3: composizione

Le composizioni vengono estratte esclusivamente per i codici che hanno superato
l'anagrafica. Ogni riga deve avere una classe nutrizionale supportata e nove
celle coerenti con le intestazioni attese.

I CSV vengono prima scritti in una directory temporanea sorella della
destinazione. Se anche un solo alimento fallisce, l'intero batch temporaneo
viene eliminato e la versione pubblicata precedente resta invariata.

## Confronto tra versioni

Il confronto è disponibile soltanto durante un aggiornamento online reale. È
omesso quando:

- si usa `--modalita-link esistenti`;
- il catalogo online non è disponibile e viene usata la cache;
- è impostato `--limite`.

Prima vengono confrontati link e hash HTML. Solo gli alimenti con HTML nuovo o
modificato richiedono il confronto semantico dei dati estratti.

## Creazione snapshot

Uno snapshot viene creato soltanto quando:

- la modalità è `aggiorna`;
- il catalogo online è disponibile;
- i dati sorgente sono cambiati;
- tutti gli HTML sono disponibili;
- tutte le anagrafiche sono valide;
- il batch delle composizioni è stato pubblicato;
- l'esecuzione non è limitata.

La copia viene preparata in una directory nascosta temporanea e resa visibile
con una rinomina finale. Il manifest registra identificativo, data, modalità,
hash del catalogo, codici e snapshot precedente.

## Gestione dei risultati parziali

Per impostazione predefinita un download incompleto interrompe la pipeline
prima delle estrazioni. Con `--consenti-risultati-parziali` l'elaborazione
prosegue, ma il riepilogo conserva l'incompletezza e lo snapshot non viene
creato. La pubblicazione atomica della composizione continua a richiedere che
tutti gli alimenti arrivati a quella fase siano validi.

