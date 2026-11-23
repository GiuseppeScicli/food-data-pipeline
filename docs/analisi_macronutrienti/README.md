# Clustering gerarchico sui macronutrienti

Questa analisi raggruppa gli alimenti dell'anagrafica CREA in base alla loro
composizione in cinque macronutrienti, con un clustering gerarchico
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

### 2.2 Variabili

| Variabile (nome nel database) | Unità |
|---|---|
| `Proteine (g)` | g per 100 g di parte edibile (azoto × 6,25) |
| `Lipidi (g)` | g per 100 g di parte edibile |
| `Carboidrati disponibili (g)` | g per 100 g di parte edibile |
| `Alcool (g)` | g per 100 g di parte edibile |
| `Fibra totale (g)` | g per 100 g di parte edibile |

I valori sono quelli **per 100 g** così come sono nel database. La fibra totale
non è compresa nei carboidrati disponibili, quindi le cinque variabili non si
sovrappongono.

**Conseguenza da tenere presente: l'effetto diluizione dell'acqua.** Le cinque
variabili, insieme ad acqua e ceneri, sommano a circa 100 g. Un alimento ricco
d'acqua (verdura, frutta, bevande) ha tutti i valori bassi e si trova vicino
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
quindi ogni alimento deve avere tutti e cinque i valori. Si applica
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
alimento, quel tipo è sottorappresentato. L'elenco degli esclusi (sezione 6)
permette di valutarlo.

## 3. Metodo

### 3.1 Nessuna standardizzazione

Le variabili **non** sono standardizzate.

Motivazioni:

- sono tutte nella stessa unità (grammi per 100 g), quindi le differenze sono
  direttamente confrontabili: 1 g di lipidi e 1 g di proteine sono la stessa
  quantità di massa;
- la standardizzazione (z-score) darebbe a ogni variabile lo stesso peso. Per
  l'alcool, nullo in quasi tutti gli alimenti e alto in pochissimi, questo
  vorrebbe dire valori standardizzati enormi per le bevande alcoliche, che
  finirebbero per dominare la gerarchia.

Conseguenza: il peso di ogni variabile nella distanza è proporzionale alla sua
varianza. Le variabili con valori più alti e più variabili (carboidrati e
lipidi) guidano i raggruppamenti; alcool e fibra contano poco. La
`quota_varianza_totale` di ogni nutriente in `riepilogo.json` misura questo
peso (le quote sommano a 1).

### 3.2 Distanza euclidea

La dissimilarità tra due alimenti x e y è la distanza euclidea nello spazio
dei cinque nutrienti:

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
- è **sensibile ai valori estremi**: un alimento molto diverso dagli altri (per
  esempio un olio, quasi 100 g di lipidi) resta isolato fino alle ultime
  fusioni. Nei grafici del bilanciamento questo si vede come un numero minimo di
  alimenti per cluster pari a 1 anche per K piccoli;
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

## 5. Limiti e possibili estensioni

- **Contenuto, non profilo**: i gruppi risentono dell'acqua (sezione 2.2).
- **Peso delle variabili**: senza standardizzazione alcool e fibra incidono poco
  (sezione 3.1).
- **Valori puntuali**: si usa il valore medio CREA; la variabilità tra campioni
  (minimo e massimo) non è considerata.
- **Nessuna validazione della partizione**: correlazione cofenetica (quanto il
  dendrogramma conserva le distanze originali), indice di silhouette e stabilità
  rispetto a ricampionamenti non sono calcolati. Sono le estensioni più utili
  per confermare la scelta di K.
- **Sensibilità al metodo**: i risultati dipendono dal linkage; il confronto con
  `ward` o `average` si ottiene rilanciando con `--metodo`.

## 6. Risultati dell'esecuzione

Esecuzione del 23 novembre 2026 su `nutrizione_db`, metodo `complete`, output in
`data/analysis/macronutrienti/clustering_gerarchico/complete/`.

### 6.1 Alimenti

| Voce | Numero |
|---|---:|
| Alimenti in anagrafica | 900 |
| Alimenti cotti esclusi | 121 |
| Alimenti non cotti | 779 |
| Esclusi per dati mancanti | 24 |
| **Alimenti usati nel clustering** | **755** |

Tutte le 24 esclusioni hanno lo stesso motivo: manca la riga di `Fibra totale (g)`
(`riga_nutriente_assente`); non ci sono valori vuoti, non finiti o negativi.

**Le esclusioni non sono casuali.** Riguardano quasi solo prodotti industriali o
trasformati: gelati confezionati, crostate e cannoli industriali, barrette e
wafer, creme di nocciole, minestre in scatola, minestrone liofilizzato, dado da
brodo, fecola, cacao, caffè, tè in foglie, yogurt di soia, vegetali misti
surgelati. Questi tipi di alimento sono quindi sottorappresentati nei gruppi
(sezione 2.4). L'elenco completo è in `errori.json`.

### 6.2 Statistiche descrittive (755 alimenti, g per 100 g)

| Nutriente | Media | Dev. std. | Min | Max | Quota della varianza totale | Valori zero | Tracce |
|---|---:|---:|---:|---:|---:|---:|---:|
| Proteine | 11,13 | 10,11 | 0 | 86,5 | 9,7 % | 19 | 14 |
| Lipidi | 11,44 | 19,28 | 0 | 99,9 | 35,4 % | 28 | 24 |
| Carboidrati disponibili | 15,25 | 23,55 | 0 | 104,5 | 52,8 % | 119 | 18 |
| Alcool | 0,33 | 2,76 | 0 | 35,0 | 0,7 % | 741 | 0 |
| Fibra totale | 1,97 | 3,76 | 0 | 42,4 | 1,3 % | 365 | 11 |

Carboidrati e lipidi spiegano insieme l'88 % della varianza totale e quindi
guidano la gerarchia; alcool e fibra insieme ne spiegano il 2 %, come previsto
dalla scelta di non standardizzare (sezione 3.1). L'alcool è zero in 741 alimenti
su 755. Il massimo dei carboidrati supera 100 g perché le tabelle CREA li
esprimono in equivalenti di monosaccaridi.

### 6.3 Controllo di coerenza e indicatori

- Varianza totale T = 1050,51 g².
- Scomposizione T = W + B verificata a tutte le 754 fusioni; scarto massimo
  1,8 · 10⁻¹², cioè solo arrotondamento numerico.
- Prodotti il CSV delle fusioni (754 righe), i 3 grafici degli indicatori e 64
  dendrogrammi (K = 2..65).

Indicatori per K da 1 a 12 (R² = B / T):

| K | Distanza di fusione | W | R² | Min | Max | CV numerosità |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 144,57 | 1050,51 | 0,00 | 755 | 755 | 0,00 |
| 2 | 131,69 | 743,17 | 0,29 | 59 | 696 | 0,84 |
| 3 | 107,20 | 497,32 | 0,53 | 53 | 643 | 1,10 |
| 4 | 86,01 | 483,30 | 0,54 | 2 | 641 | 1,39 |
| 5 | 79,19 | 435,84 | 0,59 | 2 | 641 | 1,63 |
| 6 | 62,89 | 254,84 | 0,76 | 2 | 511 | 1,41 |
| 7 | 62,81 | 217,19 | 0,79 | 2 | 511 | 1,54 |
| 8 | 62,29 | 210,08 | 0,80 | 2 | 506 | 1,67 |
| 9 | 53,04 | 201,96 | 0,81 | 2 | 506 | 1,80 |
| 10 | 49,20 | 143,85 | 0,86 | 2 | 419 | 1,56 |
| 11 | 47,44 | 136,77 | 0,87 | 2 | 419 | 1,66 |
| 12 | 44,45 | 131,93 | 0,87 | 2 | 419 | 1,76 |

Osservazioni descrittive, non una scelta di K:

- le riduzioni più marcate di W si hanno passando da 2 a 3 cluster, da 5 a 6,
  da 9 a 10 e da 14 a 15 (nel grafico la variazione di W riportata a K è quella
  della fusione che porta a K cluster: +181 a K = 5, +58 a K = 9, +49 a K = 14);
  tra questi punti e oltre K = 15 la curva è più piatta;
- da K = 4 compare un cluster di 2 soli alimenti, l'isolato proteico di soia e
  lo stoccafisso secco (circa 83 g di proteine): sono alimenti estremi che il
  linkage completo tiene separati;
- la partizione resta sbilanciata: anche con 10 o più cluster uno solo contiene
  più della metà degli alimenti (419 su 755 a K = 10). Le sue medie sono basse
  per tutti i nutrienti (proteine 10,2 g, lipidi 3,2 g, carboidrati 3,9 g): è
  l'effetto diluizione dell'acqua descritto nella sezione 2.2;
- a K = 10 le bevande alcoliche formano un cluster a sé (5 alimenti, alcool
  medio 28,9 g): l'alcool, pur pesando poco sulla varianza totale, separa gli
  alimenti in cui è molto alto.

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

Il calcolo (`esegui_clustering`) riceve i dati già caricati e non accede al
database: si può usare e testare con qualsiasi tabella alimenti × nutrienti.

### 7.3 File prodotti

| File | Contenuto |
|---|---|
| `fusioni_clustering.csv` | Una riga per fusione (n − 1 righe). |
| `errori.json` | Alimenti esclusi per dati, con conteggio per motivo e descrizione dei motivi. |
| `riepilogo.json` | `stato` (`completato`, `non_eseguito`, `fallito`) e `motivo`, parametri, conteggi, statistiche descrittive per nutriente, varianza totale, scarto massimo della scomposizione, percorsi. Scritto anche in caso di errore. |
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

### 7.4 Test

```bash
python -m pytest tests/analisi -q
```

| File | Marker | Cosa verifica |
|---|---|---|
| `test_calcolo_macronutrienti.py` | `unit` | Varianze su casi calcolati a mano, T = W + B e suo fallimento, numerosità, fusioni e numerazione dei cluster, nomi. |
| `test_caricamento_macronutrienti.py` | `integration` | Su SQLite in memoria: esclusione dei cotti, tracce, motivi di esclusione, blocco per riga di cottura mancante o nutriente assente dal catalogo. |
| `test_clustering_macronutrienti.py` | `smoke` | Esecuzione completa su dati sintetici in una cartella temporanea, stati `non_eseguito` e `fallito`, riga di comando. |

Nessun test si collega a PostgreSQL: SQLite verifica le query, non il
comportamento specifico di PostgreSQL (per esempio la transazione di sola
lettura).
