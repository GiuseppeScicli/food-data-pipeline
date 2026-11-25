# Risultati dell'esecuzione

Esecuzione del 25 novembre 2026 sul database operativo, in sola lettura: 433
alimenti, cinque vitamine standardizzate. I valori esatti sono in
`data/analysis/vitamine/pca/riepilogo.json` e `componenti.csv`.

## Distribuzioni e peso senza standardizzazione

| Vitamina | Media | Mediana | Massimo | Quota di varianza senza standardizzazione |
|---|---|---|---|---|
| Tiamina (mg) | 0,16 | 0,08 | 2,44 (germe di frumento) | < 0,01 % |
| Riboflavina (mg) | 0,19 | 0,11 | 3,30 (fegato di bovini) | < 0,01 % |
| Niacina (mg) | 2,28 | 1,00 | 29,6 (crusca di frumento) | < 0,01 % |
| Vitamina A RE (µg) | 271,9 | 8,0 | 18 000 (olio di fegato di merluzzo) | 99,97 % |
| Vitamina C (mg) | 10,2 | 0,0001 | 243 (guava) | 0,03 % |

Tutte le distribuzioni sono molto asimmetriche: la media è circa il doppio
della mediana per le vitamine B e 34 volte la mediana per la Vitamina A RE;
per la Vitamina C la mediana è una traccia, perché più di metà degli alimenti
ha 0 o tracce. Senza standardizzazione la PCA sarebbe solo la Vitamina A RE.

## Correlazioni

| | Tiamina | Riboflavina | Niacina | Vit. A RE | Vit. C |
|---|---|---|---|---|---|
| Tiamina | 1 | 0,24 | 0,41 | 0,04 | −0,12 |
| Riboflavina | | 1 | 0,42 | 0,66 | 0,02 |
| Niacina | | | 1 | 0,28 | −0,10 |
| Vitamina A RE | | | | 1 | 0,08 |
| Vitamina C | | | | | 1 |

La correlazione più alta (riboflavina e Vitamina A RE, 0,66) è dovuta
soprattutto ai fegati, che hanno valori altissimi di entrambe. La Vitamina C è
quasi scorrelata dalle altre.

## Varianza spiegata

| Componente | Autovalore | % spiegata | % cumulata |
|---|---|---|---|
| PC1 | 2,065 | 41,3 | 41,3 |
| PC2 | 1,219 | 24,4 | 65,7 |
| PC3 | 0,874 | 17,5 | 83,2 |
| PC4 | 0,538 | 10,8 | 93,9 |
| PC5 | 0,304 | 6,1 | 100,0 |

PC1 e PC2 hanno autovalore maggiore di 1 (criterio di Kaiser). Con cinque
variabili poco correlate la varianza è distribuita su più componenti che nelle
PCA di aminoacidi e minerali.

## Componenti

Correlazioni tra vitamine e componenti:

| Vitamina | PC1 | PC2 | PC3 |
|---|---|---|---|
| Tiamina | 0,50 | −0,60 | 0,45 |
| Riboflavina | 0,86 | 0,25 | −0,13 |
| Niacina | 0,73 | −0,33 | 0,17 |
| Vitamina A RE | 0,74 | 0,49 | −0,27 |
| Vitamina C | −0,06 | 0,67 | 0,74 |

### PC1: vitamine B e Vitamina A, cioè i fegati

Riboflavina, Vitamina A RE e niacina hanno correlazioni alte e positive, la
tiamina media, la Vitamina C nessuna. I punteggi sono dominati dai **fegati**:
bovini 12,1, suini 12,0, ovini 11,8, equini 10,0; le frattaglie hanno
punteggio medio 7,1, nessun'altra categoria supera 0,9. Seguono crusca di
frumento (5,9), germe di frumento, lievito di birra e olio di fegato di
merluzzo. PC1 misura quindi la ricchezza in vitamine B e A, ma la sua
direzione è fissata da pochi alimenti estremi ([Limiti](04_limiti_e_sviluppi.md)).

### PC2: vitamine C e A contro tiamina e niacina

PC2 oppone Vitamina C (+0,67) e Vitamina A RE (+0,49) a tiamina (−0,60) e
niacina (−0,33). Punteggi medi positivi per frattaglie (+2,16), verdure e
ortaggi (+0,81), frutta (+0,59) e oli e grassi (+0,47); negativi per carni
trasformate (−1,35), frutta secca (−0,85), cereali (−0,73) e carni fresche
(−0,65). Agli estremi: guava, peperoncini e olio di fegato di merluzzo da un
lato, germe e crusca di frumento e coscio di maiale dall'altro. È la
differenza tra alimenti vegetali freschi (vitamina C, carotenoidi) e alimenti
ricchi di vitamine B come cereali integrali e carne di maiale.

### PC3: vitamina C e tiamina contro Vitamina A

PC3 è guidata dalla Vitamina C (+0,74) e dalla tiamina (+0,45), contro la
Vitamina A RE (−0,27). Punteggi più alti per guava (6,3), peperoncini, ribes,
germe di frumento e peperoni gialli; più bassi per olio di fegato di merluzzo
e fegati. Per categoria: carni trasformate (+0,65) e verdure (+0,58) contro
oli e grassi (−0,82) e formaggi (−0,76).

## Biplot

I 10 gruppi più lontani dall'origine nel piano PC1–PC2 sono quasi tutti
singoli alimenti estremi: fegato di bovini, fegati di suini e ovini (un gruppo
solo), fegato di equini, germe di frumento, crusca di frumento, olio di fegato
di merluzzo, guava, lievito di birra, peperoncini piccanti e ribes. Il resto
degli alimenti forma una nuvola compatta vicino all'origine.

---

[Indice della PCA](README.md)
