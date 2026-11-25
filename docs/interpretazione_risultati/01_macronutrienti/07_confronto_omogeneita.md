# Grammi o standardizzato: quale versione dà cluster più omogenei dal punto di vista nutrizionale?

## La domanda

La versione in grammi e quella standardizzata lavorano sugli **stessi 766
alimenti** e sulle **stesse tre variabili**. Cambia solo il peso dei nutrienti:

- in grammi pesano in proporzione alla loro varianza (carboidrati 55 %, lipidi
  35 %, proteine 10 %);
- standardizzati pesano un terzo ciascuno.

Quale delle due produce gruppi più **omogenei dal punto di vista
nutrizionale**? Cioè gruppi i cui alimenti hanno un profilo di macronutrienti
simile e che corrispondono a famiglie di alimenti riconoscibili.

## Come è stato fatto il confronto

Tre criteri, tutti letti dai risultati già prodotti:

1. **Profilo dei cluster**: medie in grammi e dispersione (deviazione standard)
   dei nutrienti dentro ogni gruppo;
2. **Composizione**: categorie CREA prevalenti in ogni gruppo e numero di
   categorie diverse che contiene;
3. **Stabilità** (ARI/AMI), come criterio di supporto.

> **Nota di metodo.** R² e W **non** sono confrontabili tra le due versioni: in
> grammi sono espressi in g², standardizzati in unità di deviazione standard.
> Un R² più alto in una versione non significa gruppi migliori. Per questo il
> confronto usa le medie e le dispersioni **in grammi** di entrambe le
> partizioni, sulla stessa scala. Categorie e dispersioni sono state ottenute
> leggendo le partizioni salvate (`partizioni_kmeans.csv`,
> `fusioni_clustering.csv`) e la categoria di ogni alimento
> (`standardizzato/clustering_gerarchico/complete/valori_alimenti.csv`), senza
> ricalcolare nessun clustering. Il progetto non ha un indice numerico di
> omogeneità per categoria (per esempio la *purezza* dei cluster): il confronto
> è quindi **qualitativo e descrittivo**, e un indice di quel tipo è
> l'estensione naturale per renderlo quantitativo.

## 1. K-means: a parità di K

### K = 4: la differenza decisiva

| Grammi | n | P / L / C (g) | Dev. std. proteine | Categorie prevalenti |
|---|---:|---|---:|---|
| Misto: acquosi + proteici | **466** | 9,3 / 3,7 / 6,0 | **8,4** | verdure 95, frutta 78, **pesce 68, carni fresche 62** |
| Ricchi di carboidrati | 149 | 8,9 / 7,8 / 61,4 | 6,2 | cereali 69, dolci 33 |
| Grassi | 28 | 2,1 / 90,3 / 1,6 | 4,1 | oli 21 |
| Proteici e grassi | 123 | 22,9 / 28,7 / 2,1 | 11,6 | salumi 41, formaggi 40 |

| Standardizzato | n | P / L / C (g) | Dev. std. proteine | Categorie prevalenti |
|---|---:|---|---:|---|
| Acquosi | **303** | 3,3 / 3,3 / 9,5 | **3,2** | verdure 95, frutta 81, ricette 32, latte 22 |
| Proteici (magri e grassi) | 295 | 21,1 / 14,6 / 1,8 | 7,8 | pesce 74, carni fresche 62, salumi 53, formaggi 42 |
| Ricchi di carboidrati | 139 | 9,0 / 7,7 / 63,1 | 5,9 | cereali 67, dolci 29 |
| Grassi | 29 | 2,4 / 89,2 / 1,7 | 4,3 | oli 21 |

A K = 4 la versione in grammi mette **verdure e frutta nello stesso gruppo di
pesce e carni fresche**: il gruppo ha una deviazione standard delle proteine di
8,4 g attorno a una media di 9,3 g, cioè un gruppo senza un'identità proteica.
La versione standardizzata separa gli acquosi (proteine 3,3 ± 3,2 g) dai
proteici (21,1 g). **A K = 4 la versione standardizzata è nettamente più
omogenea.**

### K = 5: le due versioni convergono

| Famiglia | Grammi: n · P/L/C · dev. std. P | Standardizzato: n · P/L/C · dev. std. P |
|---|---|---|
| Acquosi | 280 · 3,0/2,5/10,2 · 3,0 | 290 · 3,0/3,2/9,6 · 2,7 |
| Proteici magri | 206 · 19,4/6,0/1,0 · **7,7** | 227 · 18,3/8,2/1,5 · **4,1** |
| Ricchi di carboidrati | 141 · 9,1/7,7/62,8 · 6,2 | 140 · 9,1/7,7/63,0 · 6,0 |
| Grassi | 28 · 2,1/90,3/1,6 · 4,1 | 29 · 2,4/89,2/1,7 · 4,3 |
| Proteici e grassi | 111 · 21,2/30,6/2,2 · **9,3** | 80 · 27,4/31,5/3,0 · **11,4** |

A K = 5 **entrambe le versioni trovano le stesse cinque famiglie**, con
numerosità e medie quasi uguali. Le differenze sono di confine:

- lo standardizzato ha **proteici magri più omogenei sulle proteine** (dev. std.
  4,1 g contro 7,7 g). In grammi in quel gruppo finiscono anche alimenti molto
  proteici e secchi, perché le proteine pesano poco e non bastano a
  distinguerli;
- in grammi il gruppo **proteici e grassi è un po' più compatto** (dev. std.
  delle proteine 9,3 g contro 11,4 g; dei lipidi 9,8 g contro 11,3 g),
  perché lo standardizzato vi lascia alcuni alimenti molto proteici
  (fino a K = 6, quando isola soia e stoccafisso).

Che due pesi così diversi portino alle **stesse cinque famiglie** è di per sé un
risultato: quelle famiglie non dipendono dalla scala, sono **robuste**.

### K = 6: la differenza si sposta sui casi limite

- **Grammi**: il sesto gruppo è una fascia di **carboidrati intermedi** (74
  alimenti, ~40 g di carboidrati, 10 categorie diverse: dolci, cereali, ricette,
  legumi). È una zona di passaggio, poco omogenea per tipo di alimento.
- **Standardizzato**: il sesto gruppo isola i 2 alimenti iperproteici e lascia
  intatte le cinque famiglie.

## 2. Gerarchico complete

| | Grammi | Standardizzato |
|---|---|---|
| Grande gruppo residuo a K = 5–6 | 554 alimenti (verdure, frutta, pesce, carni insieme) | 478 alimenti (verdure, frutta, pesce, carni insieme) |
| Proteici magri separati dal residuo | K = 13 | K = 11 |
| Gruppi "puri" a K = 6 | oli (21, una sola categoria), zuccheri e amidi (19) | oli (34), **legumi secchi (13)** |
| Gruppo proteici e grassi a K = 6 | 73 alimenti, P 24,0 ± 8,7, L 37,7 ± 14,1 | 95 alimenti, P 25,9 ± 6,4, L 27,7 ± 11,9 |

Il complete è poco adatto, in entrambe le versioni, a produrre famiglie
nutrizionali a K basso, perché conserva un grande gruppo misto. Lo
standardizzato però:

- separa prima i proteici magri (K = 11 contro 13);
- ha un gruppo proteici e grassi più compatto (dev. std. proteine 6,4 g contro
  8,7 g);
- trova i **legumi**, un gruppo nutrizionalmente sensato che in grammi resta
  confuso con i cereali.

La versione in grammi produce invece gruppi estremi più "puri" (oli al 100 %,
zuccheri), perché in grammi le quantità estreme dominano.

## 3. Stabilità

| | Grammi | Standardizzato |
|---|---|---|
| K = 2–4 | ARI 0,65–0,80 (forte/buono) | ARI 0,00–0,11 (scarso) |
| K = 11–18 | ARI 0,36–0,68 | ARI 0,59–0,72 |
| K = 20–65 | ARI medio 0,57 | ARI 0,45–0,56 |

La versione in grammi è più stabile a K basso perché la sua struttura grossolana
(carboidrati, grassi, resto) è vistosa. Ma è una struttura **meno informativa
dal punto di vista nutrizionale**: tiene insieme vegetali e proteici. La
stabilità dice se un gruppo è riproducibile, non se è nutrizionalmente sensato.

## Verdetto

| Criterio | Vince | Perché |
|---|---|---|
| Omogeneità a K basso (2–4) | **Standardizzato** | Separa subito animale e vegetale; in grammi verdure e pesce restano insieme fino a K = 4 (k-means) o 12 (complete) |
| Omogeneità a K = 5 | Pari, lieve vantaggio standardizzato | Stesse cinque famiglie; proteici magri più omogenei nello standardizzato, proteici-grassi più compatti in grammi |
| Famiglie nutrizionali nuove | **Standardizzato** | Legumi secchi (complete, K = 6) |
| Gruppi estremi "puri" | Grammi | Oli e zuccheri quasi puri |
| Stabilità a K basso | Grammi | ARI 0,80 contro 0,00 a K = 2 |
| Stabilità a K intermedio | Standardizzato | ARI fino a 0,72 a K = 15–18 |

**Conclusione.** La versione **standardizzata produce cluster più omogenei dal
punto di vista nutrizionale**, soprattutto con il k-means e con pochi cluster.
Rendendo le proteine un criterio con lo stesso peso degli altri, separa le
grandi famiglie nutrizionali (acquosi, proteici, amidacei, grassi) già a
K = 4, e con il complete fa emergere i legumi. La versione in grammi resta
preferibile per due scopi diversi: **dimostrare quali nutrienti contano in
quantità** (la PCA) e **individuare gli alimenti estremi**. La migliore
partizione nutrizionale dell'intera analisi è il **k-means standardizzato a
K = 4–5**.

Le due versioni sono complementari, non alternative. Che a K = 5 convergano
sulle stesse cinque famiglie è l'argomento più forte a favore della solidità di
quei gruppi.

## Messaggio per la slide

> "Standardizzare non cambia le famiglie nutrizionali (a K = 5 sono le stesse
> cinque), ma ci arriva prima e le rende più pulite: con quattro cluster separa
> già vegetali e proteici, mentre in grammi restano insieme."

## Materiale per la presentazione

| Slide | Elemento | Percorso | Cosa evidenziare |
|---|---|---|---|
| La domanda | Due righe: stessi dati, pesi diversi (55/35/10 % contro 33/33/33 %) | Sezione "La domanda" | Grafico a torta o barre dei pesi nelle due versioni |
| K = 4 a confronto | Le due tabelle a K = 4, affiancate | Sezione "K = 4" | Evidenziare in rosso il gruppo misto da 466 (pesce e carni insieme a verdure) e in verde la separazione 303/295 |
| K = 5: convergenza | Tabella delle cinque famiglie | Sezione "K = 5" | "Stesse famiglie con due pesi diversi = gruppi robusti" |
| Visivo 3D (demo o screenshot) | Grafici 3D del k-means, grammi e z, a K = 4 | `data/analysis/macronutrienti/clustering_kmeans/grafici/kmeans_3d_K2_K16.html` e `data/analysis/macronutrienti/standardizzato/clustering_kmeans/grafici/kmeans_3d_K2_K16.html` | Stessa vista, stesso K: in grammi il gruppo acquoso include i proteici |
| Il verdetto | Tabella "Verdetto" | Sezione "Verdetto" | Chiudere con la frase sulla complementarità |
| (backup) Dati di dettaglio | Fogli `K=4`, `K=5` dei due Excel k-means | `data/analysis/macronutrienti/clustering_kmeans/partizioni/composizione_cluster_K2_K65_kmeans.xlsx`, `data/analysis/macronutrienti/standardizzato/clustering_kmeans/partizioni/composizione_cluster_K2_K65_kmeans.xlsx` | Per domande del pubblico su singoli alimenti |

---

[Indice dei macronutrienti](README.md) · Precedente: [Stabilità standardizzata](06_stabilita_standardizzata.md)
