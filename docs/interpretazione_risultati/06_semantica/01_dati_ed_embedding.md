# Semantica: dati ed embedding

## La domanda dell'esperimento

**È possibile raggruppare gli alimenti per sapore** partendo da descrizioni
testuali del gusto, trasformate in vettori numerici da un modello linguistico?

A differenza delle analisi nutrizionali, qui l'oggetto non è una misura di
laboratorio ma un **testo**: l'esperimento verifica se la rappresentazione
semantica di quel testo contiene abbastanza struttura da far emergere famiglie
di sapore.

## Dati: le chiavi di sapore

- Ogni alimento ha una **chiave** assegnata a mano, che raggruppa alimenti
  affini: per esempio `Farro` per farro crudo e cotto. In tutto 465 chiavi per
  900 alimenti.
- A ogni chiave è associata una **descrizione del sapore** scritta a mano,
  lunga da 86 a 265 caratteri (media 186), con uno schema fisso: *"Al palato… In
  bocca… Al naso… Il finale…"*.
- **464 chiavi con descrizione** (899 alimenti). Una sola esclusa, "Dolce
  verde", perché senza descrizione: non viene "embeddata" con il solo nome,
  perché il suo vettore non sarebbe confrontabile con gli altri.
- **435 descrizioni distinte su 464**: alcune chiavi condividono la stessa
  descrizione (per esempio sei pesci bianchi: corvina, mormora, occhiata,
  pagello, razza, sarago) e si distinguono solo per il nome.
- L'unità statistica è la **chiave**, non l'alimento: ogni chiave conta una
  volta, sia che abbia 1 alimento sia che ne abbia 17.

## Dal testo al vettore: l'embedding

| Scelta | Valore | Motivazione |
|---|---|---|
| Testo inviato | `Alimento: {nome}. Sapore: {descrizione}` | Separa nome e descrizione e dà al nome un peso riconoscibile, visto che l'inizio delle descrizioni è quasi sempre identico |
| Modello | `qwen3-embedding:4b`, in locale con Ollama | Nessun costo né quota, i testi non escono dal computer, buona resa sull'italiano |
| Dimensioni | 2560 | Proprie del modello |
| Normalizzazione | Norma 1 (L2) | Il prodotto scalare coincide con la similarità coseno |
| Controlli | Un vettore per testo, dimensioni uguali, nessun NaN né vettore nullo | Errori bloccanti |
| Riuso | Impronta SHA-256 di testo + modello + versione | Si ricalcola solo ciò che cambia |
| Persistenza | Tabella `embedding_chiave` nel database (464 righe, ~5,8 MB), identica al file parquet | Il database è la fonte delle analisi successive |

## Una prima indicazione: le similarità sono concentrate

Le 107 416 coppie di chiavi hanno similarità coseno tra **0,505 e 0,959**,
con **mediana 0,664** e deviazione standard **0,054**. Tutte le chiavi sono
"abbastanza simili" a tutte le altre. Il motivo più probabile è che le
descrizioni condividono lo stesso schema e molte parole ("al palato", "in
bocca", "il finale"): il modello coglie anche la **forma** del testo, non solo
il sapore descritto.

È il dato da tenere a mente per tutta la sezione: con distanze così ravvicinate
i gruppi potranno essere **distinguibili ma sovrapposti**.

## Messaggio per la slide

> "465 descrizioni del sapore, scritte a mano, trasformate in vettori a 2560
> dimensioni da un modello linguistico locale: il sapore diventa una posizione
> nello spazio."

## Materiale per la presentazione

| Slide | Elemento | Percorso | Cosa evidenziare |
|---|---|---|---|
| L'idea | Schema testo → modello → vettore → similarità | Da disegnare, con un esempio reale di descrizione preso dal foglio `descrizioni` di `data/chiavi/chiavi_alimenti_descrizioni.xlsx` (es. la chiave `Cicoria`) | Mostrare lo schema "Al palato… In bocca…" |
| Scelte tecniche | Tabella "Dal testo al vettore" ridotta a 4 righe | Questo file | Modello locale e privacy: un buon punto per un profilo tecnico |
| Distribuzione delle similarità | Numeri chiave: 0,505 – 0,664 – 0,959 | Sezione "Similarità concentrate" | Un istogramma non è tra gli output del progetto: usare i tre numeri come KPI |

Fonti: [Embedding: obiettivo e dati](../../analisi_semantica/embedding/01_obiettivo_e_dati.md),
[metodo](../../analisi_semantica/embedding/02_metodo.md),
[tabella nel database](../../database/16_embedding_chiavi.md).

---

[Indice della semantica](README.md) · Successivo: [PCA degli embedding](02_pca.md)
