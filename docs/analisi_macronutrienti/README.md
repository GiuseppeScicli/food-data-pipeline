# Clustering gerarchico sui macronutrienti

Questa analisi raggruppa gli alimenti dell'anagrafica CREA in base alla loro
composizione in tre macronutrienti (proteine, lipidi, carboidrati disponibili),
con un clustering gerarchico
agglomerativo. Il documento descrive le **scelte statistiche** con le loro
motivazioni e i loro limiti, come leggere gli **indicatori** prodotti e, in
fondo, l'**uso tecnico** del modulo.

Il modulo è in [`analisi/macro/clustering/gerarchico/`](../../analisi/macro/clustering/gerarchico/)
e riproduce, in modo indipendente, il procedimento del clustering gerarchico
sul profilo nutrizionale usato in precedenza in un altro progetto, con i dati
letti direttamente dal database.

## 1. Obiettivo

Individuare gruppi di alimenti con una composizione macronutrizionale simile e
fornire gli strumenti per scegliere un numero di gruppi (K) ragionevole. La
scelta di K e l'interpretazione dei gruppi **non** sono automatiche: il modulo
produce la gerarchia completa e gli indicatori su cui basare la decisione.

## 2. Dati

### 2.1 Unità statistiche

Le osservazioni sono gli alimenti dell'anagrafica **non cotti**
(`cottura_alimento.stato_cottura = false`), cioè i crudi e gli alimenti che non
sono la versione cotta di un crudo presente (vedi
[Stato di cottura degli alimenti](../database/14_cottura_alimenti.md)).

**Perché si escludono i cotti.** Un alimento cotto è una trasformazione del
corrispondente crudo: stessa matrice alimentare, composizione modificata da
perdita o assorbimento di acqua e grassi. Tenere entrambi introduce una
**pseudo-replicazione**: lo stesso alimento conta più volte (le patate crude
hanno cinque versioni cotte), i gruppi che contengono famiglie di cotti
risultano artificialmente più numerosi e compatti, e le fusioni iniziali
riflettono le varianti di cottura invece delle differenze tra alimenti.
Il crudo di riferimento resta incluso.

Se un alimento non ha la riga in `cottura_alimento` l'esecuzione si **blocca**:
non si può decidere se includerlo senza introdurre un'ipotesi non verificata.

**Esclusione per categoria: bevande alcoliche.** Sono esclusi anche gli alimenti
della categoria `Bevande alcoliche` (13 alimenti). Sono caratterizzati soprattutto
dall'alcool, una componente assente in tutti gli altri alimenti (tranne il babà
al rum), e non sono di interesse per i raggruppamenti cercati. Tenerli senza la
variabile alcool li collocherebbe, per lo più, tra gli alimenti ricchi d'acqua in
base a una composizione che non li descrive. L'esclusione è una **scelta di perimetro**, non
un problema dei dati: è conteggiata a parte nel riepilogo
(`numero_alimenti_esclusi_per_categoria`) e non compare in `errori.json`.
L'elenco delle categorie è un parametro (`CATEGORIE_ESCLUSE` in
`caricamento.py`); se una categoria indicata non esiste nell'anagrafica
l'esecuzione si blocca, così un nome scritto male non passa inosservato.

### 2.2 Variabili

| Variabile (nome nel database) | Unità |
|---|---|
| `Proteine (g)` | g per 100 g di parte edibile (azoto × 6,25) |
| `Lipidi (g)` | g per 100 g di parte edibile |
| `Carboidrati disponibili (g)` | g per 100 g di parte edibile |

I valori sono quelli **per 100 g** così come sono nel database.

**Variabili escluse.**

- **Alcool (g).** Una volta escluse le bevande alcoliche, è zero in tutti gli
  alimenti tranne il babà al rum (8 g): una variabile quasi costante non porta
  informazione sulla somiglianza e servirebbe solo a spostare quel dolce.
- **Fibra totale (g).** È esclusa per scelta. Ha un peso trascurabile nella
  distanza (circa l'1 % della varianza totale nella prima versione a cinque
  variabili) e la sua mancanza nel database escludeva 24 alimenti, quasi tutti
  prodotti industriali, introducendo una sottorappresentazione non casuale.
  Senza la fibra nessun alimento è escluso per dati mancanti.

**Conseguenza da tenere presente: l'effetto diluizione dell'acqua.** Le tre
variabili, insieme a fibra, acqua e ceneri, sommano a circa 100 g. Un alimento ricco
d'acqua (verdura, frutta, bevande analcoliche) ha tutti i valori bassi e si trova vicino
all'origine dello spazio, a prescindere da come i macronutrienti si ripartiscono
tra loro. Per esempio latte intero e latte in polvere hanno un profilo simile ma
sono lontani in grammi. I gruppi vanno quindi letti come gruppi di **contenuto**
(quantità per 100 g), non di **profilo** (proporzioni). Un'analisi sulle
proporzioni o sulla ripartizione dell'energia è una possibile estensione, non
inclusa.

### 2.3 Tracce

Nel database una traccia è un valore numerico assente con `valore_testuale = 'tr'`:
il nutriente è presente ma sotto il limite di quantificazione. Le tracce valgono
**0,0001 g**.

Motivazione: la traccia non è un dato mancante (escludere l'alimento farebbe
perdere informazione vera) e non è uno zero (il nutriente è presente). Un valore
positivo molto piccolo rispetta entrambe le cose. Sulla scala dei dati (decine
di grammi) 0,0001 g è numericamente indistinguibile da zero, quindi la scelta
non influenza le distanze; avrebbe peso solo con dati standardizzati, che qui
non si usano. Il numero di tracce per nutriente è riportato nel riepilogo.

### 2.4 Dati mancanti

Il clustering gerarchico richiede tutte le distanze tra coppie di alimenti,
quindi ogni alimento deve avere tutti e tre i valori. Si applica
l'**analisi dei casi completi** (esclusione per riga): un alimento è escluso se
anche un solo nutriente

- non ha la riga nel database (`riga_nutriente_assente`);
- ha la riga ma nessun valore numerico né tracce (`valore_mancante`);
- ha un valore non finito o negativo (`valore_non_finito`, `valore_negativo`).

Ogni esclusione è registrata in `errori.json` con codice, nome, nutriente,
motivo e valore originale.

**Perché non si imputa.** Imputare (per esempio con la media o con alimenti
simili) significherebbe inventare una composizione e collocare l'alimento in un
gruppo in base a un valore non misurato: per uno strumento che serve proprio a
misurare la somiglianza, il rischio è maggiore del beneficio.

**Limite.** L'esclusione è priva di distorsioni solo se i dati mancano in modo
indipendente dalla composizione. Se mancano soprattutto per un certo tipo di
alimento, quel tipo è sottorappresentato. Nell'esecuzione attuale nessun
alimento è escluso per dati mancanti (sezione 6), quindi il problema non si pone;
la regola resta per esecuzioni future su dati aggiornati.

## 3. Metodo

### 3.1 Nessuna standardizzazione

Le variabili **non** sono standardizzate.

Motivazioni:

- sono tutte nella stessa unità (grammi per 100 g), quindi le differenze sono
  direttamente confrontabili: 1 g di lipidi e 1 g di proteine sono la stessa
  quantità di massa;
- la standardizzazione (z-score) darebbe a ogni variabile lo stesso peso
  indipendentemente dalla quantità: una differenza di 10 g di proteine
  conterebbe più di una differenza di 10 g di carboidrati solo perché le
  proteine variano meno. Si perderebbe il significato fisico della distanza
  (grammi di differenza di composizione).

Conseguenza: il peso di ogni variabile nella distanza è proporzionale alla sua
varianza. Le variabili con valori più alti e più variabili (carboidrati e
lipidi) guidano i raggruppamenti; le proteine contano meno. La
`quota_varianza_totale` di ogni nutriente in `riepilogo.json` misura questo
peso (le quote sommano a 1).

### 3.2 Distanza euclidea

La dissimilarità tra due alimenti x e y è la distanza euclidea nello spazio
dei tre nutrienti:

d(x, y) = √( Σ_j (x_j − y_j)² )

espressa in grammi. È la distanza naturale per variabili quantitative nella
stessa unità ed è coerente con la scomposizione della varianza usata negli
indicatori (sezione 4).

### 3.3 Linkage completo (`complete`)

Il clustering parte da cluster di un solo alimento e a ogni passo unisce i due
cluster più vicini, fino ad averne uno solo (n − 1 fusioni). Con il linkage
completo la distanza tra due cluster è la **massima** distanza tra un alimento
del primo e uno del secondo: due cluster si uniscono solo quando *tutti* i loro
alimenti sono abbastanza vicini.

Proprietà rilevanti:

- produce cluster **compatti**, con diametro contenuto, ed evita l'effetto
  catena del linkage singolo (cluster allungati uniti da anelli intermedi);
- è **monotono**: le distanze di fusione non diminuiscono mai, quindi il
  dendrogramma non ha inversioni e tagliarlo a K cluster è sempre ben definito;
- è **sensibile ai valori estremi**: alimenti molto diversi da tutti gli altri
  restano isolati in piccoli cluster fino alle ultime fusioni. Nei grafici del
  bilanciamento questo si vede come un numero minimo di alimenti per cluster
  molto basso anche per K piccoli (sezione 6.3);
- a differenza del metodo di Ward, non minimizza la varianza intracluster:
  la curva della varianza è una conseguenza delle fusioni, non il criterio che
  le guida.

Il metodo è un parametro (`--metodo`); l'output di ogni metodo va in una
cartella separata.

## 4. Indicatori e come leggerli

Per ogni fusione, cioè per ogni K da n − 1 a 1, il CSV `fusioni_clustering.csv`
riporta la partizione risultante e i seguenti indicatori. I grafici li mostrano
per K da 1 a 65.

### 4.1 Distanza di fusione

È la distanza (in grammi) alla quale si uniscono i due cluster dell'iterazione,
cioè l'altezza del nodo nel dendrogramma. Insieme alla variazione assoluta e
percentuale rispetto alla fusione precedente indica **quanto erano diversi i
gruppi appena uniti**. Un salto netto tra K e K − 1 indica che si stanno unendo
gruppi chiaramente distinti: è un segnale per fermarsi a K.

### 4.2 Varianza intracluster, tra cluster e totale

Con n alimenti, cluster C_1..C_K, centroidi c_k e centroide globale c:

- varianza intracluster  W = (1/n) · Σ_k Σ_{i∈C_k} ‖x_i − c_k‖²
- varianza tra cluster   B = (1/n) · Σ_k |C_k| · ‖c_k − c‖²
- varianza totale        T = (1/n) · Σ_i ‖x_i − c‖²

W misura la dispersione **dentro** i gruppi (più è bassa, più i gruppi sono
omogenei); B la separazione **tra** i gruppi. La quota spiegata dalla
partizione è R² = B / T = 1 − W / T.

Unire due cluster a e b fa aumentare W di (|a|·|b| / (|a| + |b|)) · ‖c_a − c_b‖² / n,
una quantità mai negativa: **W cresce sempre al diminuire di K**. Il criterio del
**gomito** cerca il K oltre il quale una ulteriore fusione fa crescere W molto
più delle precedenti: le variazioni assolute e percentuali di W lo rendono
visibile. Alla prima fusione le variazioni percentuali valgono 0 per
convenzione, perché la varianza e la distanza precedenti sono zero.

### 4.3 Controllo di coerenza T = W + B

Per qualsiasi partizione vale l'identità T = W + B (scomposizione della devianza
totale). T non dipende dalla partizione, quindi a ogni fusione W + B deve dare
sempre lo stesso valore. Il modulo calcola T una volta e lo confronta con W + B
a ogni fusione, con una tolleranza relativa di 10⁻⁹. Se il controllo fallisce
l'esecuzione si interrompe e il riepilogo registra lo stato `fallito`: è il
segnale di un errore nella composizione dei cluster o nel calcolo dei centroidi.
Lo scarto massimo osservato è riportato nel riepilogo.

### 4.4 Bilanciamento

Per ogni partizione: numerosità di ogni cluster, media, deviazione standard,
minimo e massimo, coefficiente di variazione (deviazione standard / media) e
rapporto massimo/minimo. Un minimo pari a 1 segnala alimenti isolati (valori
estremi); un coefficiente di variazione alto indica un cluster molto grande
accanto a tanti piccoli.

### 4.5 Scelta di K

Non esiste un criterio unico e automatico. Si consiglia di considerare insieme:

1. i salti della distanza di fusione;
2. il gomito della varianza intracluster;
3. il bilanciamento (evitare partizioni con un solo cluster enorme o troppi
   cluster di un elemento, a meno che non siano davvero alimenti anomali);
4. l'interpretabilità dei gruppi, leggendo i nomi degli alimenti nel CSV e i
   colori nei dendrogrammi.

### 4.6 Numerazione e colori dei cluster

Passando da K − 1 a K cluster si divide un solo cluster. Il figlio più numeroso
conserva il numero (e il colore) del padre; l'altro prende il numero K. A parità
di numerosità prevale il figlio che contiene l'alimento con l'indice minore.
Così un cluster che non si divide conserva numero e colore in tutti i
dendrogrammi, e le colonne `composizione_cluster` e
`numero_osservazioni_per_cluster` del CSV seguono la stessa numerazione.

### 4.7 Lettura dall'alto: l'Excel delle divisioni

L'algoritmo procede dal basso (fusioni, da n cluster a 1), ma per capire i gruppi
conviene leggere il dendrogramma dall'alto: si parte da un solo cluster e a ogni
K **un cluster si divide in due**. È lo stesso evento della fusione da K a K − 1,
letto al contrario. Con la regola della sezione 4.6, passando da K − 1 a K:

- il cluster diviso, con numero j, conserva il numero j per il figlio più
  numeroso;
- l'altro figlio diventa il **nuovo cluster K**;
- tutti gli altri cluster restano identici, con lo stesso numero e lo stesso
  colore.

La distanza della divisione è l'altezza del nodo che si divide. La **riduzione di
W** misura quanto la divisione rende i gruppi più omogenei, cioè quanto scende la
varianza intracluster, e R² = B / T la quota di varianza spiegata dopo la
divisione.

Queste divisioni, da K = 2 a K = 16, sono raccolte in un file Excel di sola
visualizzazione (sezione 7.5), utile per seguire la storia di un cluster da un
foglio all'altro.

Le divisioni da 2 a 16 nell'esecuzione attuale:

| K | Cluster diviso (alimenti) | Resta nel cluster | Nuovo cluster K | Distanza | Riduzione di W | R² |
|---:|---|---:|---:|---:|---:|---:|
| 2 | 1 (766) | 650 | 116 | 144,57 | 464,28 | 0,444 |
| 3 | 1 (650) | 556 | 94 | 131,69 | 225,26 | 0,660 |
| 4 | 1 (556) | 554 | 2 | 94,78 | 14,07 | 0,673 |
| 5 | 3 (94) | 73 | 21 | 86,01 | 88,07 | 0,757 |
| 6 | 2 (116) | 97 | 19 | 67,37 | 11,37 | 0,768 |
| 7 | 1 (554) | 479 | 75 | 63,44 | 70,69 | 0,836 |
| 8 | 3 (73) | 50 | 23 | 61,78 | 16,58 | 0,852 |
| 9 | 7 (75) | 71 | 4 | 49,94 | 4,55 | 0,856 |
| 10 | 2 (97) | 82 | 15 | 49,20 | 9,84 | 0,865 |
| 11 | 1 (479) | 448 | 31 | 45,24 | 19,52 | 0,884 |
| 12 | 2 (82) | 70 | 12 | 41,74 | 7,44 | 0,891 |
| 13 | 1 (448) | 242 | 206 | 39,35 | 47,41 | 0,936 |
| 14 | 8 (23) | 16 | 7 | 38,20 | 3,47 | 0,940 |
| 15 | 7 (71) | 40 | 31 | 37,16 | 7,21 | 0,947 |
| 16 | 3 (50) | 48 | 2 | 36,92 | 1,77 | 0,948 |

Le riduzioni di W maggiori si hanno a K = 2, 3, 5, 7 e 13; tranne quella a K = 5,
riguardano tutte il grande cluster 1 (alimenti con valori bassi di tutti i
nutrienti). Alcune divisioni,
invece, staccano solo pochi alimenti estremi con un guadagno di omogeneità
piccolo: a K = 4 (2 alimenti), K = 9 (4) e K = 16 (2).

## 5. Limiti e possibili estensioni

- **Contenuto, non profilo**: i gruppi risentono dell'acqua (sezione 2.2).
- **Peso delle variabili**: senza standardizzazione le proteine incidono meno
  di carboidrati e lipidi (sezione 3.1).
- **Variabili ridotte**: fibra e alcool non partecipano; alimenti che differiscono
  soprattutto per la fibra (per esempio legumi secchi e cereali integrali rispetto
  ai raffinati) possono risultare più vicini di quanto lo siano davvero.
- **Valori puntuali**: si usa il valore medio CREA; la variabilità tra campioni
  (minimo e massimo) non è considerata.
- **Nessuna validazione della partizione**: correlazione cofenetica (quanto il
  dendrogramma conserva le distanze originali), indice di silhouette e stabilità
  rispetto a ricampionamenti non sono calcolati. Sono le estensioni più utili
  per confermare la scelta di K.
- **Sensibilità al metodo**: i risultati dipendono dal linkage; il confronto con
  `ward` o `average` si ottiene rilanciando con `--metodo`.

## 6. Risultati dell'esecuzione

Esecuzione del 23 novembre 2026 su `nutrizione_db`, metodo `complete`, tre
variabili, bevande alcoliche escluse. Output in
`data/analysis/macronutrienti/clustering_gerarchico/complete/` (ha sostituito la
prima esecuzione a cinque variabili).

### 6.1 Alimenti

| Voce | Numero |
|---|---:|
| Alimenti in anagrafica | 900 |
| Alimenti cotti esclusi | 121 |
| Alimenti non cotti | 779 |
| Esclusi per categoria (`Bevande alcoliche`) | 13 |
| Esclusi per dati mancanti | 0 |
| **Alimenti usati nel clustering** | **766** |

Nessun alimento è escluso per dati mancanti: proteine, lipidi e carboidrati
disponibili sono presenti per tutti i 766 alimenti. `errori.json` è vuoto.

### 6.2 Statistiche descrittive (766 alimenti, g per 100 g)

| Nutriente | Media | Dev. std. | Min | Max | Quota della varianza totale | Valori zero | Tracce |
|---|---:|---:|---:|---:|---:|---:|---:|
| Proteine | 11,17 | 10,01 | 0 | 86,5 | 9,6 % | 19 | 2 |
| Lipidi | 11,68 | 19,17 | 0 | 99,9 | 35,2 % | 17 | 23 |
| Carboidrati disponibili | 15,96 | 24,03 | 0 | 104,5 | 55,2 % | 119 | 13 |

Carboidrati e lipidi spiegano insieme il 90 % della varianza totale e quindi
guidano la gerarchia; le proteine ne spiegano il 10 %, come previsto dalla
scelta di non standardizzare (sezione 3.1). Il massimo dei carboidrati supera
100 g perché le tabelle CREA li esprimono in equivalenti di monosaccaridi.

### 6.3 Controllo di coerenza e indicatori

- Varianza totale T = 1045,48 g².
- Scomposizione T = W + B verificata a tutte le 765 fusioni; scarto massimo
  1,4 · 10⁻¹², cioè solo arrotondamento numerico.
- Prodotti il CSV delle fusioni (765 righe), i 3 grafici degli indicatori e 64
  dendrogrammi (K = 2..65).

Indicatori per K da 1 a 13 (R² = B / T; ΔW = aumento di W nella fusione che porta
a K cluster, cioè la riduzione di W passando da K a K + 1):

| K | Distanza di fusione | W | ΔW | R² | Min | Max | CV numerosità |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 144,57 | 1045,48 | 464,28 | 0,00 | 766 | 766 | 0,00 |
| 2 | 131,69 | 581,21 | 225,26 | 0,44 | 116 | 650 | 0,70 |
| 3 | 94,78 | 355,95 | 14,07 | 0,66 | 94 | 556 | 0,83 |
| 4 | 86,01 | 341,88 | 88,08 | 0,67 | 2 | 554 | 1,12 |
| 5 | 67,37 | 253,80 | 11,37 | 0,76 | 2 | 554 | 1,33 |
| 6 | 63,44 | 242,43 | 70,69 | 0,77 | 2 | 554 | 1,52 |
| 7 | 61,78 | 171,75 | 16,58 | 0,84 | 2 | 479 | 1,41 |
| 8 | 49,94 | 155,17 | 4,55 | 0,85 | 2 | 479 | 1,55 |
| 9 | 49,20 | 150,62 | 9,84 | 0,86 | 2 | 479 | 1,67 |
| 10 | 45,24 | 140,78 | 19,52 | 0,87 | 2 | 479 | 1,78 |
| 11 | 41,74 | 121,26 | 7,44 | 0,88 | 2 | 448 | 1,75 |
| 12 | 39,35 | 113,82 | 47,41 | 0,89 | 2 | 448 | 1,85 |
| 13 | 38,20 | 66,41 | 3,47 | 0,94 | 2 | 242 | 1,25 |

Medie dei cluster a K = 6 (g per 100 g, nella numerazione dei dendrogrammi):

| Cluster | Alimenti | Proteine | Lipidi | Carboidrati |
|---:|---:|---:|---:|---:|
| 1 | 554 | 10,0 | 5,9 | 7,8 |
| 2 | 97 | 10,2 | 9,0 | 63,3 |
| 3 | 73 | 24,0 | 37,7 | 1,9 |
| 4 | 2 | 83,3 | 2,1 | 2,8 |
| 5 | 21 | 0,2 | 97,4 | 0,1 |
| 6 | 19 | 4,7 | 1,1 | 84,6 |

Osservazioni descrittive, non una scelta di K:

- i guadagni più netti di omogeneità (ΔW alti) si hanno passando da 1 a 2 e da 2
  a 3 cluster, poi da 4 a 5, da 6 a 7 e da 12 a 13; tra questi passaggi la
  riduzione di W è piccola. In particolare il passaggio da 12 a 13 dimezza quasi
  il cluster più grande (da 448 a 242 alimenti) e porta R² da 0,89 a 0,94;
- a K = 6 i gruppi hanno una lettura immediata: alimenti con tutti i valori
  bassi, ricchi di carboidrati (circa 63 g), ricchi di proteine e grassi,
  grassi quasi puri (circa 97 g di lipidi), zuccheri quasi puri (circa 85 g di
  carboidrati) e un gruppo di 2 alimenti estremi;
- quel gruppo di 2, presente da K = 4, è formato dall'isolato proteico di soia e
  dallo stoccafisso secco (circa 83 g di proteine): il linkage completo li tiene
  separati da tutti gli altri;
- la partizione resta sbilanciata fino a K = 12: un solo cluster contiene più
  della metà degli alimenti (554 a K = 6, 448 a K = 12). Le sue medie sono basse
  per tutti i nutrienti: è l'effetto diluizione dell'acqua descritto nella
  sezione 2.2.

## 7. Uso tecnico

### 7.1 Esecuzione

Dalla radice del repository, con l'ambiente del progetto attivo e `DATABASE_URL`
configurata (la lettura avviene in una transazione di sola lettura):

```bash
python -m analisi.macro.clustering.gerarchico.clustering_gerarchico
python -m analisi.macro.clustering.gerarchico.clustering_gerarchico --metodo ward
python -m analisi.macro.clustering.gerarchico.clustering_gerarchico --cartella-output <cartella>
```

L'output predefinito è `data/analysis/macronutrienti/clustering_gerarchico/<metodo>/`,
esclusa da Git come tutta la cartella `data/`. Una nuova esecuzione sovrascrive i
file della stessa cartella.

### 7.2 Struttura del modulo

| File | Responsabilità |
|---|---|
| `caricamento.py` | Query in sola lettura, esclusione dei cotti, tracce, esclusioni con motivo. Restituisce `DatiMacronutrienti`. |
| `calcolo.py` | Linkage, varianze W/B/T e controllo di coerenza, numerosità, ricostruzione delle fusioni, numerazione dei cluster, nomi. |
| `grafici.py` | Grafici degli indicatori e dendrogrammi colorati. |
| `clustering_gerarchico.py` | Orchestrazione, scrittura di CSV e JSON, riga di comando. |
| `excel_cluster.py` | Excel di sola visualizzazione delle divisioni da K = 2 a 16 (sezione 7.5). |
| `palette.py` | Colori dei cluster, comuni a dendrogrammi ed Excel. |

Il calcolo (`esegui_clustering`) riceve i dati già caricati e non accede al
database: si può usare e testare con qualsiasi tabella alimenti × nutrienti.

### 7.3 File prodotti

| File | Contenuto |
|---|---|
| `fusioni_clustering.csv` | Una riga per fusione (n − 1 righe). |
| `errori.json` | Alimenti esclusi per dati, con conteggio per motivo e descrizione dei motivi. |
| `riepilogo.json` | `stato` (`completato`, `non_eseguito`, `fallito`) e `motivo`, parametri, conteggi (cotti, esclusi per categoria, esclusi per dati), statistiche descrittive per nutriente, varianza totale, scarto massimo della scomposizione, percorsi. Scritto anche in caso di errore. |
| `grafici/indicatori_distanze.png` | Distanza di fusione e sue variazioni, K = 1..65. |
| `grafici/indicatori_varianza.png` | Varianza intracluster e sue variazioni, K = 1..65. |
| `grafici/indicatori_bilanciamento.png` | Coefficiente di variazione, numerosità media, minima e massima. |
| `dendrogrammi/dendrogramma_{K}_cluster.png` | Dendrogramma colorato per K = 2..65, etichette = codici alimento. |

Colonne di `fusioni_clustering.csv`:

| Colonna | Significato |
|---|---|
| `iterazione`, `numero_cluster` | Numero della fusione e K dopo la fusione. |
| `id_cluster_sinistro`, `id_cluster_destro`, `id_nuovo_cluster` | Identificativi dei nodi nella matrice di linkage di SciPy (0..n − 1 foglie, poi n + iterazione − 1). |
| `cluster_sinistro`, `cluster_destro`, `nuovo_cluster` e `nomi_*` | Codici e nomi degli alimenti nei cluster uniti e nel nuovo cluster. |
| `distanza`, `variazione_assoluta_distanza`, `variazione_percentuale_distanza` | Sezione 4.1. |
| `varianza_intracluster`, `variazione_assoluta_varianza_intracluster`, `variazione_percentuale_varianza_intracluster`, `varianza_tra_cluster`, `varianza_totale` | Sezione 4.2. |
| `composizione_cluster`, `nomi_composizione_cluster` | Partizione completa (lista di liste) nella numerazione della sezione 4.6. |
| `numero_osservazioni_per_cluster` e indicatori `*_osservazioni_cluster` | Sezione 4.4. |
| `numero_osservazioni_nuovo_cluster` | Numerosità del cluster appena formato. |

Le colonne con liste sono salvate come testo nel formato delle liste Python; per
rileggerle da codice si usa `ast.literal_eval`.

### 7.5 Excel delle divisioni

```bash
python -m analisi.macro.clustering.gerarchico.excel_cluster
python -m analisi.macro.clustering.gerarchico.excel_cluster --k-min 2 --k-max 16 --metodo complete
```

Il file è
`data/analysis/macronutrienti/clustering_gerarchico/<metodo>/fusioni_clustering/composizione_cluster_K{min}_K{max}.xlsx`.
Serve **solo per la visualizzazione**: è generato dal codice, sovrascritto a ogni
esecuzione e non va modificato a mano. Il comando è separato dal clustering:
richiede pochi secondi perché ricalcola solo il linkage, non i dendrogrammi.

Fogli:

| Foglio | Contenuto |
|---|---|
| `Storia` | Una riga per K: cluster diviso e numerosità, cluster che resta e nuovo cluster K con le numerosità, distanza, W prima e dopo, riduzione di W, R². |
| `K=2` … `K=16` | In alto la frase della divisione (per esempio "il cluster 2 (116 alimenti) si divide nel cluster 2 (97) e nel nuovo cluster 6 (19) alla distanza 67,37"), W e R². A sinistra l'elenco degli alimenti ordinato per cluster: cluster, codice, nome, proteine, lipidi, carboidrati. A destra il riepilogo per cluster: numerosità, medie dei tre nutrienti, origine (`invariato`, cluster che resta dopo la divisione, nuovo cluster). |

Il numero di cluster è sempre su sfondo colorato con lo stesso colore dei
dendrogrammi.

Controlli eseguiti **prima** di scrivere il file (se uno fallisce non viene scritto
nulla):

- a ogni K ogni alimento sta in un solo cluster e i cluster sono K, non vuoti;
- tra K − 1 e K cambia un solo cluster; i cluster j e K ricompongono il cluster j
  di K − 1 e il numero j resta al figlio più numeroso;
- le composizioni coincidono con `fusioni_clustering.csv` della stessa cartella.
  Se non coincidono i dati sono cambiati dopo l'ultimo clustering e va rieseguito
  `clustering_gerarchico`. Se il CSV non esiste il file viene generato e la
  mancanza è segnalata.

### 7.4 Test

```bash
python -m pytest tests/analisi -q
```

| File | Marker | Cosa verifica |
|---|---|---|
| `test_calcolo_macronutrienti.py` | `unit` | Varianze su casi calcolati a mano, T = W + B e suo fallimento, numerosità, fusioni e numerazione dei cluster, nomi. |
| `test_caricamento_macronutrienti.py` | `integration` | Su SQLite in memoria: esclusione dei cotti e delle bevande alcoliche (contate a parte, non come errori), nutrienti non selezionati ignorati, tracce, motivi di esclusione, blocco per riga di cottura mancante, categoria inesistente o nutriente assente dal catalogo. |
| `test_clustering_macronutrienti.py` | `smoke` | Esecuzione completa su dati sintetici in una cartella temporanea, stati `non_eseguito` e `fallito`, riga di comando. |
| `test_excel_cluster.py` | `unit`, `smoke` | Storia delle divisioni su un caso calcolato a mano; rifiuto di storie incoerenti; Excel generato e coerente con il CSV (fogli, numerazione, colori, conteggi); CSV assente segnalato; CSV diverso blocca senza scrivere; riga di comando. |

Nessun test si collega a PostgreSQL: SQLite verifica le query, non il
comportamento specifico di PostgreSQL (per esempio la transazione di sola
lettura).
