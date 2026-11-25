# Risultati dell'esecuzione

Esecuzione del 25 novembre 2026 sul database operativo, in sola lettura: 142
alimenti, nove variabili standardizzate, bevande alcoliche escluse. I valori
esatti sono in `data/analysis/aminoacidi/pca/riepilogo.json` e `componenti.csv`.

## Correlazioni

Le correlazioni più alte sono tra isoleucina e leucina (0,69), lisina e
treonina (0,69), isoleucina e lisina (0,60), isoleucina e treonina (0,59),
isoleucina e valina (0,54); istidina e lisina 0,47. Metionina + cistina è quasi
scorrelata da tutte le altre (al massimo 0,21), il triptofano è debolmente
legato agli altri e negativo con l'istidina (−0,15).

## Varianza spiegata

| Componente | Autovalore | % spiegata | % cumulata |
|---|---|---|---|
| PC1 | 3,308 | 36,8 | 36,8 |
| PC2 | 1,540 | 17,1 | 53,9 |
| PC3 | 1,125 | 12,5 | 66,4 |
| PC4 | 0,935 | 10,4 | 76,8 |
| PC5 | 0,750 | 8,3 | 85,1 |

Tre componenti hanno autovalore maggiore di 1 (criterio di Kaiser); PC4 è
appena sotto. Senza le bevande la varianza è distribuita su più componenti
che nella versione 1 (PC1 72,9 %): le correlazioni tra aminoacidi sono
moderate.

## Componenti

Correlazioni tra variabili e componenti:

| Variabile | PC1 | PC2 | PC3 |
|---|---|---|---|
| Istidina | 0,36 | 0,62 | 0,51 |
| Isoleucina | 0,89 | −0,06 | −0,17 |
| Leucina | 0,75 | −0,21 | −0,01 |
| Lisina | 0,70 | 0,57 | −0,18 |
| Treonina | 0,75 | 0,32 | −0,28 |
| Triptofano | 0,38 | −0,53 | −0,02 |
| Valina | 0,61 | −0,43 | −0,16 |
| Metionina + Cistina | 0,27 | 0,05 | 0,65 |
| Fenilalanina + Tirosina | 0,43 | −0,53 | 0,53 |

### PC1: ricchezza in aminoacidi essenziali

Tutte le correlazioni sono positive, alte per isoleucina, leucina, treonina e
lisina. A sinistra frutta (punteggio medio −3,63), verdure e ortaggi (−1,79),
cereali (−1,63) e frutta secca (−1,45); a destra uova (+2,55), latte e
frattaglie (circa +1,7), prodotti della pesca (+1,26) e carni (+0,8/+0,9). Gli
estremi negativi sono alimenti poco proteici: pomodori (−6,8), pesche, uva,
asparagi di bosco, arance; quelli positivi cervo, uova intere e latte intero
(circa +2,6). PC1 misura quanto le proteine dell'alimento sono ricche di
aminoacidi essenziali, ma la sua estensione negativa dipende da pochi
alimenti vegetali poco proteici ([Limiti](04_limiti_e_sviluppi.md)).

### PC2: lisina e istidina contro triptofano e aromatici

PC2 oppone istidina (+0,62) e lisina (+0,57) a triptofano (−0,53),
fenilalanina + tirosina (−0,53) e valina (−0,43). Punteggi medi positivi per
frutta (+1,32), carni fresche (+1,15), prodotti della pesca e carni
trasformate (+0,97); negativi per dolci (−1,68), uova (−1,32), cereali (−1,23),
frutta secca (−1,17) e latte (−1,14). È, come nella versione 1, la differenza
tra proteine della carne e del pesce, ricche di lisina, e proteine dei
cereali, in cui la lisina è limitante. Agli estremi: uva, petto di faraona,
cefalo, storione da un lato; macadamia, miglio, anacardi dall'altro.

### PC3: aminoacidi solforati, aromatici e istidina

PC3 è guidata da metionina + cistina (+0,65), fenilalanina + tirosina (+0,53) e
istidina (+0,51). È dominata da un solo alimento, le **banane** (punteggio
7,3, il secondo è l'uva con 3,5), che hanno i valori massimi di istidina (7,5),
fenilalanina + tirosina (17,5) e valori alti di metionina + cistina. Per
categoria: frutta (+2,33) contro verdure (−1,16) e legumi (−1,12), poveri di
aminoacidi solforati.

## Biplot

I 10 gruppi più lontani dall'origine nel piano PC1–PC2 sono quasi tutti frutta
e verdure poco proteiche: pomodori, uva, pesche, asparagi di bosco con arance,
peperoni, funghi porcini, cavolo cappuccio; seguono pinoli, cornetti, albume
con zucchine. Carni, pesce, uova e latticini formano la nuvola principale a
destra dell'origine, cereali e frutta secca in basso a sinistra.

## Confronto con la versione 1

Nella versione 1 (154 alimenti, 12 bevande alcoliche con sole tracce) PC1
spiegava il 72,9 % e separava le bevande da tutti gli altri alimenti. Senza le
bevande, PC2 conserva la stessa lettura (lisina della carne contro cereali),
mentre la nuova PC1 descrive la differenza reale tra profili ricchi e poveri di
aminoacidi essenziali.

---

[Indice della PCA](README.md)
