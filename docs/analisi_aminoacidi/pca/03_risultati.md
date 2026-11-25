# Risultati dell'esecuzione

Esecuzione del 25 novembre 2026 sul database operativo, in sola lettura: 154
alimenti, nove variabili standardizzate. I valori esatti sono in
`data/analysis/aminoacidi/pca/riepilogo.json` e `componenti.csv`.

## Varianza spiegata

| Componente | Autovalore | % spiegata | % cumulata |
|---|---|---|---|
| PC1 | 6,564 | 72,9 | 72,9 |
| PC2 | 0,769 | 8,5 | 81,5 |
| PC3 | 0,532 | 5,9 | 87,4 |
| PC4 | 0,368 | 4,1 | 91,5 |

Solo PC1 ha autovalore maggiore di 1 (criterio di Kaiser).

## Componenti

Correlazioni tra variabili e componenti:

| Variabile | PC1 | PC2 | PC3 |
|---|---|---|---|
| Istidina | 0,75 | 0,44 | 0,37 |
| Isoleucina | 0,95 | 0,00 | −0,18 |
| Leucina | 0,92 | −0,10 | −0,10 |
| Lisina | 0,77 | 0,54 | −0,24 |
| Treonina | 0,92 | 0,14 | −0,16 |
| Triptofano | 0,81 | −0,37 | −0,09 |
| Valina | 0,89 | −0,22 | −0,13 |
| Metionina + Cistina | 0,78 | −0,10 | 0,48 |
| Fenilalanina + Tirosina | 0,87 | −0,25 | 0,14 |

### PC1: presenza del profilo aminoacidico

Tutte le variabili hanno correlazione positiva e alta. PC1 è soprattutto la
separazione tra le **12 bevande alcoliche** con sole tracce (punteggio medio
−7,98) e tutti gli altri alimenti (categorie tra −1 e +2,5). Non descrive la
qualità delle proteine ma la differenza tra "aminoacidi praticamente nulli" e
"profilo normale": vedi [Limiti](04_limiti_e_sviluppi.md).

### PC2: lisina e istidina contro triptofano e aromatici

PC2 oppone lisina (+0,54) e istidina (+0,44) a triptofano (−0,37),
fenilalanina + tirosina (−0,25) e valina (−0,22). Punteggi medi positivi per
carni fresche (+0,84), prodotti della pesca (+0,83) e carni trasformate (+0,77);
negativi per dolci (−1,39), cereali e derivati (−1,22), frutta secca (−1,01) e
uova (−0,98). È la differenza nota tra proteine animali, ricche di lisina, e
proteine dei cereali, in cui la lisina è l'aminoacido limitante.

### PC3: aminoacidi solforati e istidina contro lisina

PC3 è guidata da metionina + cistina (+0,48) e istidina (+0,37), contro lisina
(−0,24). La frutta ha il punteggio medio più alto (+2,09), i legumi il più basso
(−0,91): i legumi sono poveri di aminoacidi solforati e ricchi di lisina.

## Biplot

Il gruppo più lontano dall'origine nel piano PC1–PC2 è quello delle 12 bevande
alcoliche, sovrapposte in un unico punto. Seguono, tra gli altri, pomodori,
albume e uova intere, cefalo, pesche, petto di faraona, pappa reale e spinaci,
tuorlo e latte intero, cervo.

---

[Indice della PCA](README.md)
