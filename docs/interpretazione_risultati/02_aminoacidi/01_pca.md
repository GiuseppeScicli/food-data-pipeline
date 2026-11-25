# Aminoacidi essenziali: PCA

## Obiettivo nel racconto

I macronutrienti dicono *quante* proteine ha un alimento. Gli aminoacidi
essenziali dicono **di che qualità** sono. I valori CREA sono espressi in g per
100 g di **proteine**, non di alimento: l'analisi confronta quindi il *profilo*
proteico, indipendentemente dalla quantità.

## Dati e scelta del perimetro

- **142 alimenti non cotti con tutti e 9 gli aminoacidi essenziali**: istidina,
  isoleucina, leucina, lisina, treonina, triptofano, valina, metionina +
  cistina (solforati), fenilalanina + tirosina (aromatici). Le due somme seguono
  la convenzione nutrizionale: cistina e tirosina possono sostituire in parte
  metionina e fenilalanina.
- Esclusi 587 alimenti senza aminoacidi e 37 con componenti mancanti. Esclusi
  anche le 13 bevande alcoliche: hanno le proteine in tracce, quindi il profilo
  "per 100 g di proteine" non è definito. In una prima versione dominavano da
  sole la PCA (72,9 % su PC1).
- Composizione: soprattutto **alimenti proteici** (carni fresche 36, cereali 19,
  legumi 14, pesce 13, formaggi 11, verdure 11, frutta secca 10…).
- **Z-score**: senza standardizzazione la lisina porterebbe il 28,5 % della
  varianza e il triptofano lo 0,5 %.

## Risultati

| Componente | Autovalore | % | Cumulata | Lettura |
|---|---:|---:|---:|---|
| PC1 | 3,31 | 36,8 % | 36,8 % | **Ricchezza in aminoacidi essenziali** (tutti positivi: isoleucina 0,89, leucina e treonina 0,75, lisina 0,70) |
| PC2 | 1,54 | 17,1 % | 53,9 % | **Lisina e istidina contro triptofano, aromatici e valina** |
| PC3 | 1,13 | 12,5 % | 66,4 % | **Solforati, aromatici e istidina** (dominata dalle banane) |

Tre componenti superano il criterio di Kaiser; PC4 (10,4 %) è appena sotto.

## Interpretazione

1. **PC1 è un asse di qualità proteica.** A destra uova (+2,55), latte e
   frattaglie (~+1,7), pesce (+1,26), carni (+0,8/+0,9): proteine "complete". A
   sinistra frutta (−3,63), verdure (−1,79), cereali (−1,63), frutta secca
   (−1,45). È coerente con la nutrizione: le proteine animali hanno profili più
   ricchi di essenziali.
2. **PC2 ritrova un classico della nutrizione: la lisina.** Carne e pesce,
   ricchi di lisina (+1,15, +0,97), si oppongono a cereali (−1,23), frutta secca
   (−1,17) e dolci (−1,68), in cui la lisina è l'**aminoacido limitante**. È la
   base scientifica della complementarità cereali + legumi. Che emerga da sola
   da un'analisi non supervisionata è un buon segnale di validità.
3. **Gli alimenti poco proteici distorcono gli estremi.** I punti più lontani
   sono pomodori (−6,8 su PC1), uva, pesche, asparagi. PC3 è quasi determinata da
   un solo alimento, le **banane** (punteggio 7,3, il secondo è 3,5). Con poche
   proteine, il profilo per 100 g di proteine è più incerto e più variabile.
4. **La varianza è distribuita** (66 % con tre componenti): le correlazioni tra
   aminoacidi sono moderate (massimo 0,69 tra isoleucina e leucina, e tra lisina
   e treonina). Metionina + cistina è quasi indipendente dagli altri.

## Messaggio per la slide

> "La PCA degli aminoacidi ritrova da sola due fatti della nutrizione: le
> proteine animali sono più ricche di essenziali, e i cereali sono poveri di
> lisina."

## Materiale per la presentazione

| Slide | Elemento | Percorso | Cosa evidenziare |
|---|---|---|---|
| Perimetro | Imbuto 779 → 142 e composizione per categoria | Sezione "Dati" (grafico a barre delle categorie) | Campione sbilanciato verso gli alimenti proteici |
| Varianza | Varianza spiegata | `data/analysis/aminoacidi/pca/grafici/varianza_spiegata.png` | Tre componenti oltre Kaiser |
| Significato delle componenti | Tabella delle correlazioni | Foglio `Correlazioni` di `data/analysis/aminoacidi/pca/loadings.xlsx` | Celle colorate: PC1 tutta positiva; PC2 lisina/istidina contro triptofano/aromatici |
| La mappa | Biplot PC1–PC2 | `data/analysis/aminoacidi/pca/grafici/biplot_pc1_pc2.png` | Nuvola animale a destra, cereali e frutta secca in basso a sinistra, vegetali poco proteici agli estremi |
| (demo) | Biplot 3D | `data/analysis/aminoacidi/pca/grafici/biplot_3d_pc1_pc2_pc3.html` | Le banane isolate su PC3 |

Fonte: [Risultati della PCA degli aminoacidi](../../analisi_aminoacidi/pca/03_risultati.md).

---

[Indice degli aminoacidi](README.md) · Successivo: [Clustering](02_clustering.md)
