# Obiettivo e dati

## Obiettivo

Individuare gruppi di alimenti con una composizione macronutrizionale simile e
fornire gli strumenti per scegliere un numero di gruppi (K) ragionevole. La
scelta di K e l'interpretazione dei gruppi **non** sono automatiche: il modulo
produce la gerarchia completa e gli indicatori su cui basare la decisione.

## Unità statistiche

Le osservazioni sono gli alimenti dell'anagrafica **non cotti**
(`cottura_alimento.stato_cottura = false`), cioè i crudi e gli alimenti che non
sono la versione cotta di un crudo presente (vedi
[Stato di cottura degli alimenti](../../database/14_cottura_alimenti.md)).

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

## Variabili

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

## Tracce

Nel database una traccia è un valore numerico assente con `valore_testuale = 'tr'`:
il nutriente è presente ma sotto il limite di quantificazione. Le tracce valgono
**0,0001 g**.

Motivazione: la traccia non è un dato mancante (escludere l'alimento farebbe
perdere informazione vera) e non è uno zero (il nutriente è presente). Un valore
positivo molto piccolo rispetta entrambe le cose. Sulla scala dei dati (decine
di grammi) 0,0001 g è numericamente indistinguibile da zero, quindi la scelta
non influenza le distanze; avrebbe peso solo con dati standardizzati, che qui
non si usano. Il numero di tracce per nutriente è riportato nel riepilogo.

## Dati mancanti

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
alimento è escluso per dati mancanti (vedi [Risultati](04_risultati.md)), quindi il problema non si pone;
la regola resta per esecuzioni future su dati aggiornati.

---

[Indice del clustering gerarchico](README.md)
