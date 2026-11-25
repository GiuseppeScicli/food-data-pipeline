# Metodologia comune: PCA, clustering e verifica della stabilità

## Messaggio chiave

Tutte le aree seguono lo stesso schema in tre passi:

1. **PCA**, per *vedere* la struttura dei dati: quali variabili differenziano
   gli alimenti e come si dispongono le categorie;
2. **clustering con due metodi diversi**, per *formare* gruppi di alimenti
   simili;
3. **confronto tra i due metodi con ARI e AMI**, per capire se i gruppi sono
   **stabili**, cioè proprietà dei dati, o **frutto del caso**, cioè artefatti
   dell'algoritmo scelto.

Il terzo passo è il cuore metodologico del progetto: un gruppo che compare
qualunque sia il metodo è un risultato. Un gruppo che compare con un solo
metodo è un'ipotesi.

## 1. PCA (analisi delle componenti principali)

- Riassume molte variabili in poche **componenti**, combinazioni lineari
  ordinate per varianza spiegata.
- I **loadings** (o le correlazioni variabile–componente) dicono *che cosa*
  rappresenta ogni componente.
- Il **biplot** mostra insieme alimenti (punti) e variabili (frecce).
- È **descrittiva**: non forma gruppi e non sceglie variabili.

**Standardizzare o no?**

| Scelta | Quando | Effetto |
|---|---|---|
| Valori originali (grammi) | Variabili nella stessa unità, con una scala che ha un significato fisico: macronutrienti in g/100 g | Ogni variabile pesa in proporzione alla sua varianza, quindi dominano i nutrienti presenti in quantità maggiori |
| Z-score (media 0, varianza 1) | Unità diverse (mg e µg) o scale molto diverse: aminoacidi, vitamine, minerali, macronutrienti standardizzati | Ogni variabile pesa allo stesso modo; la PCA lavora sulla matrice di correlazione. **Criterio di Kaiser**: conta una componente con autovalore > 1 |

## 2. Clustering: due metodi con criteri diversi

| Metodo | Come forma i gruppi | Tendenza tipica |
|---|---|---|
| **Gerarchico, linkage completo** (`complete`) | Unisce due gruppi solo se *tutti* i loro elementi sono vicini (distanza massima) | Gruppi compatti; isola presto gli **alimenti estremi** e tiene a lungo un grande gruppo residuo |
| **Gerarchico, Ward** | Unisce i gruppi che fanno crescere meno la varianza interna | Gruppi **equilibrati**, divide subito la massa |
| **K-means** | Per ogni K cerca i centroidi che minimizzano la varianza interna (k-means++, 50 avvii, seme fisso 42) | Gruppi equilibrati; le partizioni a K diversi non sono annidate |

Coppie confrontate nelle varie aree:

- **macronutrienti** (grammi e standardizzati) e **semantica**: *k-means
  contro gerarchico complete*;
- **aminoacidi, vitamine, minerali**: *gerarchico complete contro gerarchico
  Ward*.

**Indicatori per scegliere K**, comuni a tutte le aree:

- varianza intracluster **W**, varianza tra cluster **B** e **R² = B/T**, cioè
  la quota di varianza spiegata dalla partizione. Come controllo di coerenza,
  a ogni fusione si verifica che T = W + B;
- **distanza di fusione** e suoi salti (gerarchico): un salto netto indica che
  si stanno unendo gruppi davvero diversi;
- **bilanciamento**: numerosità minima, massima, coefficiente di variazione;
- nella semantica anche la **silhouette** (coseno).

In nessuna area il progetto ha fissato un K "ottimale" in modo automatico: gli
indicatori orientano, la scelta resta interpretativa. In presentazione conviene
dirlo chiaramente.

## 3. Stabilità: ARI e AMI

Per ogni K da 2 a 65 si confrontano le due partizioni.

| Indice | Che cosa misura | Punto debole |
|---|---|---|
| **ARI** (Adjusted Rand Index) | Su tutte le coppie di alimenti: quante sono trattate allo stesso modo (insieme o separate) dai due metodi, corretto per il caso | Dominato dai **gruppi grandi**: se un metodo tiene unito un gruppo numeroso che l'altro divide, crolla |
| **AMI** (Adjusted Mutual Information) | Quanta informazione su una partizione dà l'altra, corretta per il caso | Meno sensibile ai gruppi grandi; resta alto se coincidono i gruppi piccoli e medi |
| Quota concordante | Percentuale di alimenti nello stesso gruppo dopo l'abbinamento ottimale dei cluster | **Non** corretta per il caso: con un gruppo enorme è alta anche quando le partizioni sono diverse |

Lettura convenzionale usata in tutto il progetto (non è una regola statistica):

| ARI o AMI | Lettura |
|---|---|
| ≥ 0,8 | forte |
| 0,5 – 0,8 | buono |
| 0,2 – 0,5 | moderato |
| < 0,2 | scarso |

**Come leggerli insieme**, la chiave che ricorre in tutte le sezioni:

- **ARI e AMI alti**: i due metodi trovano gli stessi gruppi, quindi la
  struttura è robusta.
- **AMI alto e ARI basso**: i gruppi piccoli e medi coincidono, ma un gruppo
  grande è diviso in modo diverso. È il caso tipico del linkage completo, che
  conserva a lungo un grande gruppo residuo.
- **Entrambi bassi**: i gruppi dipendono dal metodo e non vanno presentati come
  risultato.
- **Matrici K × K**: se una partizione di un metodo somiglia a una partizione
  dell'altro con un **K diverso**, i metodi trovano gli stessi gruppi ma li
  separano in ordine diverso. Succede spesso: il complete "spende" i primi
  cluster sugli alimenti estremi.
- **Coppie abbinate con Jaccard < 0,2**: mostrano *quali* gruppi non hanno
  corrispondenza nell'altro metodo.

## Materiale per la presentazione

| Slide proposta | Contenuto | Materiale | Note per la slide |
|---|---|---|---|
| "Il metodo in tre passi" | PCA → clustering con due metodi → ARI/AMI | Schema a tre blocchi (da disegnare) | Slide fondamentale: va prima di qualunque risultato |
| "Perché due metodi" | Gruppi stabili o frutto del caso | Tabella dei tre metodi e delle loro tendenze | Frase chiave: "un gruppo che sopravvive al cambio di metodo è un risultato" |
| "Come leggere ARI e AMI" | Definizioni e soglie | Tabella degli indici + tabella delle soglie | Anticipare il caso "AMI alto, ARI basso", che ricorre in tutte le aree |
| (facoltativa) "Standardizzare o no" | Grammi contro z-score | Tabella della sezione PCA | Prepara la doppia analisi dei macronutrienti |

Definizioni complete: [Metodo del confronto dei macronutrienti](../../analisi_macronutrienti/confronto_kmeans_gerarchico/02_metodo.md),
[Indicatori del clustering gerarchico](../../analisi_macronutrienti/clustering_gerarchico/03_indicatori.md).

---

[Indice dell'interpretazione](../README.md) · Precedente: [Dalla base dati alle analisi](04_dalla_base_dati_alle_analisi.md) · Successivo: [Macronutrienti](../01_macronutrienti/README.md)
