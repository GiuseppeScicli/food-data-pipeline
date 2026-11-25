# Semantica: si riescono a creare gruppi di alimenti per sapore?

## Risposta breve

**Sì, in parte.** Gli embedding delle descrizioni del sapore producono
**grandi famiglie di sapore coerenti e stabili** (salato/umami, lattico e
dolce, cereali e legumi, frutta, ortaggi). In profondità producono anche
**gruppi che attraversano le categorie merceologiche** seguendo il gusto (sapidi
e intensi, pesci grassi conservati, sapori terrosi e selvatici). I gruppi però
sono **sovrapposti** (silhouette ≤ 0,15), **moderatamente stabili** tra i metodi
(ARI 0,25–0,49) e in parte influenzati dal **tipo di alimento** e dalla
**forma del testo**, oltre che dal sapore.

L'esperimento dimostra che la strada funziona, ma con questi dati il sapore
emerge come un **continuum con alcune aree dense**, non come un insieme di
categorie nette.

## Le prove, una per una

| Domanda | Evidenza | Esito |
|---|---|---|
| Esistono grandi famiglie di sapore? | Prime divisioni: salato/umami, lattico/dolce, cereali e legumi, frutta, ortaggi; riconosciute da entrambi i metodi (salato Jaccard 0,77 a K = 4) | ✅ Sì |
| I gruppi seguono il gusto e non solo la categoria? | *Bovino* (bresaola, baccalà, salsa di soia, dado), *Acciuga* (pesci conservati), *Pecora* (funghi, tartufo, pecorino, selvaggina) | ✅ Sì, in diversi casi |
| I gruppi sono ben separati? | Silhouette 0,06–0,15; R² 0,26 a K = 20; similarità tra chiavi 0,51–0,96 (mediana 0,66) | ⚠️ No: distinguibili ma sovrapposti |
| Sono stabili rispetto al metodo? | ARI 0,25–0,49 (moderato), AMI 0,50–0,62 (buono) | ⚠️ In parte: stabili le famiglie grandi e alcuni gruppi piccoli, non la struttura fine |
| Esiste un numero "giusto" di gruppi? | Nessun salto netto negli indicatori, silhouette piatta | ❌ No |
| Il sapore si riduce a pochi assi? | PC1 = 9,9 %; 159 componenti per il 90 % | ❌ No: alta dimensionalità |

## Perché i gruppi non sono più netti

1. **Le descrizioni hanno tutte lo stesso schema** ("Al palato… In bocca… Al
   naso… Il finale…"). Il modello rappresenta anche la struttura del testo,
   comune a tutte le chiavi, e questo avvicina tutti i vettori.
2. **Il nome dell'alimento è nel testo.** Il modello sa che "salmone" è un
   pesce: parte della somiglianza viene dalla conoscenza generale del prodotto,
   non dalla descrizione del gusto. È uno dei motivi per cui carni e pesci si
   separano come categorie.
3. **Descrizioni condivise.** 29 chiavi hanno una descrizione identica a
   un'altra (per esempio sei pesci bianchi): per loro distingue solo il nome.
4. **Descrizioni scritte a mano.** La qualità dei vettori dipende dalla
   precisione e dalla coerenza del lessico usato.
5. **Il sapore è davvero un continuum.** Anche con dati perfetti, molti
   alimenti stanno "tra" due famiglie (i dolci con frutta, i formaggi freschi
   tra latticini e dolci).

## Che cosa dice l'esperimento, in positivo

- Un modello linguistico **locale, gratuito e senza invio di dati** è in grado
  di trasformare descrizioni sensoriali in una rappresentazione utilizzabile per
  confronti e raggruppamenti.
- I gruppi trasversali (*Bovino*, *Pecora*) mostrano un valore aggiunto
  rispetto alle categorie CREA: **associazioni di gusto** che una
  classificazione merceologica non vede. È la base per usi come suggerire
  sostituzioni o abbinamenti di sapore.
- La pipeline è completa e riproducibile: embedding nel database, controlli,
  confronti con ARI, AMI e silhouette.

## Come rendere i gruppi più netti (sviluppi)

1. **Togliere il nome dal testo**, o confrontare la versione con e senza nome,
   per misurare quanto la somiglianza dipende dal sapore descritto e quanto
   dalla conoscenza del prodotto.
2. **Rimuovere le formule fisse** ("Al palato", "In bocca"…) o usare il formato
   *instruct* del modello, chiedendo esplicitamente di rappresentare il sapore.
3. **Descrittori strutturati** (dolce, salato, amaro, acido, umami, intensità su
   scala) accanto al testo libero, per un confronto con una misura più
   controllata.
4. **Ridurre la dimensionalità** prima del clustering (159 componenti per il
   90 %) e provare linkage diversi (`average`).
5. **Confrontare i cluster semantici con quelli nutrizionali** (ARI/AMI sugli
   alimenti comuni): previsto dal progetto, non ancora eseguito. Direbbe se
   "sapore simile" implica "composizione simile".

## Messaggio per la slide finale della sezione

> "Con le sole descrizioni del gusto un modello linguistico ritrova le grandi
> famiglie di sapore e alcune associazioni che le categorie non vedono. Ma il
> sapore resta un continuum: i gruppi sono riconoscibili, non netti."

## Materiale per la presentazione

| Slide | Elemento | Percorso | Cosa evidenziare |
|---|---|---|---|
| La risposta | Tabella "Le prove, una per una" | Questo file | Le icone ✅ ⚠️ ❌ rendono la risposta immediata |
| Esempi di gruppi trasversali | Tre riquadri con le chiavi di *Bovino*, *Acciuga*, *Pecora* | Fogli `K=38`, `K=23`, `K=33` di `data/analysis/semantica/clustering_gerarchico/complete/fusioni_clustering/composizione_cluster_K2_K65_gerarchico.xlsx` | Il colpo d'occhio: alimenti diversi, stesso gusto |
| Perché non più netti | 5 motivi | Sezione omonima | Dimostra consapevolezza dei limiti del dato testuale |
| Sviluppi | Elenco | Sezione "Come rendere i gruppi più netti" | Chiusura propositiva |

---

[Indice della semantica](README.md) · Precedente: [Stabilità e qualità](04_stabilita_e_qualita.md)
