# Risultati dell'esecuzione

Esecuzione del 25 novembre 2026, 484 alimenti.

## Correlazioni tra i minerali

| | Ca | Fe | P | K | Na |
|---|---|---|---|---|---|
| Calcio | 1 | 0,00 | 0,56 | 0,09 | 0,10 |
| Ferro | 0,00 | 1 | 0,36 | 0,41 | −0,02 |
| Fosforo | 0,56 | 0,36 | 1 | 0,44 | 0,15 |
| Potassio | 0,09 | 0,41 | 0,44 | 1 | 0,13 |
| Sodio | 0,10 | −0,02 | 0,15 | 0,13 | 1 |

Le correlazioni sono moderate: il fosforo è legato sia al calcio sia a ferro e
potassio; il sodio è quasi indipendente dagli altri. Per questo la varianza è
distribuita su più componenti che nei macronutrienti.

## Varianza spiegata

| Componente | Autovalore | % | % cumulata |
|---|---|---|---|
| PC1 | 2,01 | 40,3 | 40,3 |
| PC2 | 1,16 | 23,2 | 63,5 |
| PC3 | 0,96 | 19,2 | 82,7 |
| PC4 | 0,56 | 11,2 | 93,9 |
| PC5 | 0,31 | 6,1 | 100,0 |

Due componenti hanno autovalore maggiore di 1; PC3 è appena sotto (0,96) e
conviene considerarla, perché rappresenta il sodio.

## Componenti (correlazione minerale–componente)

| | Ca | Fe | P | K | Na |
|---|---|---|---|---|---|
| PC1 | 0,58 | 0,59 | 0,87 | 0,70 | 0,27 |
| PC2 | 0,66 | −0,62 | 0,19 | −0,40 | 0,37 |
| PC3 | −0,35 | −0,04 | −0,17 | 0,20 | 0,88 |

- **PC1: contenuto minerale complessivo.** Tutte le correlazioni sono positive,
  soprattutto fosforo e potassio. A sinistra gli alimenti quasi privi di
  minerali (oli, bevande alcoliche, poi frutta e verdura fresche), a destra i
  prodotti concentrati (latte in polvere, crusca e germe di frumento, soia
  secca, tè in foglie, formaggi stagionati).
- **PC2: calcio contro ferro e potassio.** In alto i latticini (formaggi
  stagionati come Pecorino, Grana, Parmigiano, Emmenthal; latte in polvere),
  in basso gli alimenti ricchi di ferro e potassio (milza di bovini, tè in
  foglie, legumi, frutta secca, frattaglie).
- **PC3: sodio.** Valori alti per salsa di soia e minestrone liofilizzato
  (oltre 5 600 mg) e per i prosciutti crudi; la categoria "Carni trasformate e
  conservate" ha la mediana di PC3 più alta (2,0).

## Lettura del biplot

Il grafico è in `data/analysis/minerali/pca/grafici/biplot_pc1_pc2.png`
(cartella esclusa da Git: si ottiene eseguendo il modulo).

- Le frecce di fosforo e potassio sono le più allineate a PC1; calcio e ferro
  puntano in direzioni opposte lungo PC2.
- La nuvola principale è compatta a sinistra dell'origine: la distribuzione
  dei minerali è asimmetrica, con pochi alimenti molto ricchi che allungano gli
  assi verso destra.
- Gruppi etichettati (i più lontani dall'origine): Milza di bovini, Latte di
  vacca in polvere scremato e intero, Tè in foglie, Crusca di frumento,
  Pecorino siciliano (+2 vicini), Emmenthal (+1), Germe di frumento, Soia secca
  (+1), Caciocavallo.

## Mediane per categoria (PC1, PC2, PC3)

| Categoria | PC1 | PC2 | PC3 |
|---|---|---|---|
| Bevande alcoliche | −1,67 | 0,14 | −0,30 |
| Oli e grassi | −1,66 | 0,12 | −0,30 |
| Frutta | −1,11 | −0,11 | −0,22 |
| Verdure e ortaggi | −0,81 | −0,18 | −0,22 |
| Carni trasformate e conservate | 0,47 | 0,32 | 2,01 |
| Frattaglie | 0,63 | −1,30 | −0,31 |
| Legumi | 0,66 | −0,96 | −0,16 |
| Frutta secca a guscio e semi oleaginosi | 0,98 | −0,72 | −0,35 |
| Formaggi e latticini | 1,28 | 2,53 | −0,92 |

I valori di tutte le categorie si ricavano da `punteggi.csv`.

---

[Indice della PCA](README.md)
