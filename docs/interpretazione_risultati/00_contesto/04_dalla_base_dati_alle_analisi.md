# Dalla base dati alle analisi: perimetro e regole comuni

## Messaggio chiave

Ogni analisi legge il database **in sola lettura** e parte dagli stessi
**779 alimenti non cotti**. Poi applica una regola semplice e dichiarata:
**si usano solo gli alimenti che hanno tutte le variabili dell'analisi, senza
inventare valori**. Il prezzo di questa scelta è che ogni area lavora su un
sottoinsieme diverso. Il vantaggio è che nessun risultato poggia su dati stimati.
L'unica eccezione è la fibra nella PCA dei macronutrienti in grammi, imputata e
dichiarata.

## Il perimetro di ogni analisi

| Analisi | Unità statistiche | Variabili | Alimenti usati | Esclusi e motivo principale |
|---|---|---|---:|---|
| Macronutrienti, PCA in grammi | alimenti non cotti, bevande alcoliche **comprese** | proteine, lipidi, carboidrati disponibili, alcool, fibra (g/100 g) | 779 | nessuno; 24 valori di fibra imputati con la mediana di categoria |
| Macronutrienti, clustering in grammi | alimenti non cotti, bevande alcoliche escluse | proteine, lipidi, carboidrati disponibili | 766 | 13 bevande alcoliche (scelta di perimetro) |
| Macronutrienti standardizzati (PCA e clustering) | come sopra | come sopra, in z-score | 766 | come sopra |
| Aminoacidi essenziali | non cotti con **tutti e 9** gli essenziali, bevande alcoliche escluse | 9 aminoacidi (g/100 g di proteine), z-score | 142 | 587 senza aminoacidi, 37 con componenti mancanti |
| Vitamine | non cotti con le **5 vitamine scelte** | tiamina, riboflavina, niacina, vitamina A RE, vitamina C, z-score | 433 | 72 senza vitamine, 274 con almeno una delle 5 mancante |
| Minerali | non cotti con i **5 minerali scelti** | calcio, ferro, fosforo, potassio, sodio, z-score | 484 | 106 senza minerali, 189 con almeno uno dei 5 mancante |
| Semantica | chiavi con descrizione del sapore | embedding a 2560 dimensioni | 464 chiavi (899 alimenti) | 1 chiave senza descrizione ("Dolce verde") |

```mermaid
flowchart TD
    A[900 alimenti in anagrafica] --> B[779 non cotti]
    A -.-> X[121 cotti esclusi]
    B --> M1[PCA macro in grammi: 779]
    B --> M2[Clustering macro: 766<br/>senza bevande alcoliche]
    B --> V[Vitamine: 433]
    B --> N[Minerali: 484]
    B --> AA[Aminoacidi: 142]
    A --> S[Semantica: 464 chiavi<br/>899 alimenti]
```

## Regole comuni a tutte le analisi nutrizionali

| Regola | Scelta | Motivazione da dire in presentazione |
|---|---|---|
| Alimenti cotti | Esclusi (`cottura_alimento.stato_cottura = true`) | Un cotto è una trasformazione del crudo: tenerlo farebbe contare due volte lo stesso alimento (pseudo-replicazione) |
| Dati mancanti | Esclusione dell'alimento (analisi dei casi completi), nessuna imputazione | Il clustering misura la somiglianza: assegnare un alimento a un gruppo in base a un valore inventato è più rischioso che escluderlo |
| Tracce (`tr`) | Valore convenzionale 0,0001 | Non è un dato mancante (il nutriente c'è) e non è zero: un valore positivo trascurabile rispetta entrambe le cose |
| Scelta delle variabili nei micronutrienti | Le variabili con la **copertura più ampia**, per non ridurre troppo gli alimenti | Esempi: aggiungere la vitamina E farebbe scendere le vitamine da 433 a 136 alimenti; aggiungere magnesio, zinco e rame porterebbe i minerali a circa 207 |
| Lettura del database | Transazione di sola lettura | Le analisi non possono alterare i dati |
| Tracciabilità | Ogni esecuzione scrive `riepilogo.json` (parametri, conteggi, stato) ed `errori.json` (ogni esclusione con il motivo) | Ogni numero citato è riconducibile a un file |

## Una conseguenza da dichiarare: i campioni non sono casuali

I sottoinsiemi non sono estratti a caso: dipendono da quali alimenti il CREA ha
analizzato in modo completo.

- **Aminoacidi (142)**: soprattutto alimenti proteici (36 carni fresche, 19
  cereali, 14 legumi, 13 prodotti della pesca); frutta e verdura sono poco
  rappresentate.
- **Vitamine (433)**: molto ben coperte verdure (67) e frutta (56).
- **Minerali (484)**: mancano tutti i fast food e una parte di dolci, pesce e
  frutta.

I risultati di ogni area vanno quindi letti come "risultati sugli alimenti con
analisi completa di quei nutrienti", non sull'intera anagrafica. È un limite da
dire esplicitamente: rafforza la credibilità, non la indebolisce.

## Composizione dei 779 alimenti non cotti per categoria

Utile come slide di contesto o come appendice (fonte:
`data/analysis/macronutrienti/pca/punteggi.csv`).

| Categoria | Alimenti | Categoria | Alimenti |
|---|---:|---|---:|
| Verdure e ortaggi | 97 | Latte e yogurt | 26 |
| Frutta | 94 | Legumi | 24 |
| Prodotti della pesca | 81 | Oli e grassi | 22 |
| Cereali e derivati | 71 | Frattaglie | 21 |
| Carni fresche | 63 | Prodotti vari | 21 |
| Carni trasformate e conservate | 54 | Frutta secca a guscio e semi oleaginosi | 18 |
| Ricette italiane | 51 | Alimenti etnici | 17 |
| Formaggi e latticini | 47 | Bevande alcoliche | 13 |
| Dolci | 42 | Uova | 10 |
| | | Fast-food a base di carne | 7 |

## Materiale per la presentazione

| Slide proposta | Contenuto | Materiale | Note per la slide |
|---|---|---|---|
| "Quali alimenti entrano in ogni analisi" | Imbuto 900 → 779 → sottoinsiemi | Schema Mermaid qui sopra, oppure un grafico a imbuto/barre con i numeri della tabella del perimetro | È la slide che prepara il pubblico ai diversi *n* delle sezioni successive |
| "Regole comuni" | Cotti esclusi, casi completi, tracce, sola lettura | Tabella delle regole comuni | Quattro icone con una riga ciascuna |
| "Un campione non casuale" | Distorsioni per area | Sezione omonima | Può stare anche nella slide dei limiti finali |

---

[Indice dell'interpretazione](../README.md) · Precedente: [Il database](03_database.md) · Successivo: [Metodologia comune](05_metodologia_comune.md)
