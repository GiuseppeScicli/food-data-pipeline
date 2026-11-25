# Minerali: PCA

## Obiettivo nel racconto

Descrivere come variano insieme cinque minerali e quali famiglie di alimenti si
distinguono: formaggi ricchi di calcio, frattaglie e legumi ricchi di ferro,
salumi ricchi di sodio.

## Dati e scelta delle variabili

- Copertura sui 673 alimenti non cotti con dati minerali: calcio 646, ferro
  630, fosforo 610, potassio e sodio 547. Seguono zinco 292, magnesio 276, rame
  274, selenio 177.
- Scelti i **cinque minerali con copertura sufficiente**: calcio, ferro,
  fosforo, potassio, sodio (mg/100 g). Aggiungere magnesio, zinco e rame
  porterebbe il campione a circa **207 alimenti**, sbilanciato verso quelli
  analizzati in modo più completo.
- **484 alimenti** non cotti con tutti e cinque. Esclusi 106 senza minerali e
  189 con almeno uno mancante (soprattutto sodio e potassio, che spesso mancano
  insieme). Nessuna imputazione e nessuna categoria esclusa.
- **Z-score**.

## Risultati

Correlazioni moderate: fosforo–calcio 0,56, fosforo–potassio 0,44,
ferro–potassio 0,41; il sodio è quasi indipendente da tutti.

| Componente | Autovalore | % | Cumulata | Lettura |
|---|---:|---:|---:|---|
| PC1 | 2,01 | 40,3 % | 40,3 % | **Contenuto minerale complessivo** (fosforo 0,87, potassio 0,70, ferro e calcio ~0,58) |
| PC2 | 1,16 | 23,2 % | 63,5 % | **Calcio contro ferro e potassio**: latticini contro legumi e frattaglie |
| PC3 | 0,96 | 19,2 % | 82,7 % | **Sodio** (0,88): prodotti salati |

Mediane dei punteggi per categoria (estratto):

| Categoria | PC1 | PC2 | PC3 |
|---|---:|---:|---:|
| Oli e grassi | −1,66 | 0,12 | −0,30 |
| Frutta | −1,11 | −0,11 | −0,22 |
| Verdure e ortaggi | −0,81 | −0,18 | −0,22 |
| Legumi | 0,66 | −0,96 | −0,16 |
| Frattaglie | 0,63 | −1,30 | −0,31 |
| Carni trasformate e conservate | 0,47 | 0,32 | **2,01** |
| Formaggi e latticini | 1,28 | **2,53** | −0,92 |

## Interpretazione

1. **Tre assi, tre storie nutrizionali.** PC1 misura *quanti* minerali ha un
   alimento: a sinistra oli, bevande, frutta e verdura fresche; a destra
   prodotti concentrati come latte in polvere, crusca, soia secca, tè, formaggi
   stagionati. PC2 distingue *quale* minerale prevale: il calcio dei latticini
   contro il ferro e il potassio di legumi, frutta secca e frattaglie. PC3 è il
   **sale**.
2. **Le categorie si separano bene nelle mediane.** I formaggi hanno la mediana
   più alta su PC2 (2,53), le carni trasformate su PC3 (2,01), legumi e
   frattaglie la più bassa su PC2. È la PCA più "leggibile per categoria" tra i
   micronutrienti.
3. **Il sodio racconta la lavorazione, non l'alimento.** PC3 premia salsa di
   soia, minestrone liofilizzato (oltre 5 600 mg) e prosciutti crudi: separa i
   prodotti salati dall'industria più che gruppi naturali.
4. **PC3 va considerata anche se è appena sotto Kaiser** (0,96), perché
   rappresenta da sola il sodio, poco correlato con gli altri minerali.
5. Distribuzioni con **code lunghe** (sodio: mediana 60 mg, massimo 5 720 mg):
   la nuvola principale è compatta, e pochi alimenti allungano gli assi.

## Messaggio per la slide

> "I minerali raccontano tre storie: quanto un alimento è concentrato, se è una
> fonte di calcio o di ferro, e quanto sale contiene."

## Materiale per la presentazione

| Slide | Elemento | Percorso | Cosa evidenziare |
|---|---|---|---|
| Perché questi 5 minerali | Tabella della copertura | Sezione "Dati" | Il crollo a ~207 aggiungendo magnesio, zinco e rame |
| Componenti | Correlazioni | Foglio `Correlazioni` di `data/analysis/minerali/pca/loadings.xlsx` | Tre componenti, tre significati |
| La mappa | Biplot PC1–PC2 | `data/analysis/minerali/pca/grafici/biplot_pc1_pc2.png` | Formaggi in alto (calcio), milza, legumi e tè in basso (ferro) |
| Categorie | Tabella delle mediane per categoria (meglio come heatmap) | Sezione "Risultati"; tutte le categorie in `data/analysis/minerali/pca/punteggi.csv` | Formaggi su PC2, salumi su PC3 |
| Varianza | Varianza spiegata | `data/analysis/minerali/pca/grafici/varianza_spiegata.png` | PC3 al limite di Kaiser |
| (demo) | Biplot 3D | `data/analysis/minerali/pca/grafici/biplot_3d_pc1_pc2_pc3.html` | PC3 = sodio |

Fonte: [Risultati della PCA dei minerali](../../analisi_minerali/pca/03_risultati.md).

---

[Indice dei minerali](README.md) · Successivo: [Clustering](02_clustering.md)
