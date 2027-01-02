# Idee per giochi da telefono, con i modelli 3D

Trentacinque giochi per la scheda Telefonino, trenta già fatti e cinque da fare: si giocano in verticale con una mano, in partite brevi o da lasciare e riprendere. Ognuno ha i suoi modelli 3D low-poly costruiti in Blender, in `modelli-3d/<id>/`: `costruisci.py` li rifà da zero (`python costruisci.py` con il modulo `bpy` di Blender 5.3, rendering Cycles), i `.glb` sono pronti per un gioco web, `modelli.png` e `scena.png` sono le anteprime.

Di quelli fatti resta qui la scheda di progetto con il link al gioco, e il gioco è fra i «Fatti» in [IDEE.md](IDEE.md). Già fatti: *Rimbalzello sul Lago*, *Polpo Ventosa*, *Svita e Smonta*, *Il Campanaro Matto*, *Rodeo dei Carrelli*, *Via la Tovaglia!*, *Etciù, Zenzero!*, *La Palla di Zia Berta*, *Il Dentista dei Draghi*, *Il Divano non Passa*, *Chiudi Quella Valigia!*, *Biscotti col Bungee*, *La Corda la Giri Tu*, *Coda di Mucca*, *Il Gran Crollo*, *Il Gatto in Grembo*, *Lecca Prima che Coli*, *L'Idrante Imbizzarrito*, *Tutti a Letto al Grand Hotel*, *Doccia Scozzese*, *Tieni l'Ombrello!*, *Balla sul Tronco*, *Sottile, per Favore!*, *Incarta e Rotola*, *La Coperta è Corta*, *Toc Toc, Sei Sveglio?*, *Prurito!*, *Sotto il Pollice*, *Tutto Cade sul Pancione* e *I Buchi non si Tappano*.

## Le cinque idee nuove

Anche questa volta ogni gioco ha al centro una regola che non abbiamo trovato altrove e qualcosa da scoprire dopo molte partite. In più, dalle cinque fatte prima abbiamo imparato tre cose: il finale dev'essere il momento più bello, non ci devono essere attese lunghe senza una mossa utile, e ripetere sempre la stessa mossa non deve bastare. Sono ancora tutte da fare, in ordine dalla più convincente; i numeri vengono da prototipi simulati e vanno ricontrollati sul gioco vero.

![Le cinque scene nuove e i modelli](modelli-3d/anteprima-7.jpg)

- **Chi Corre Dietro a Chi**: Tiri una freccia da una bestia all'altra e la prima s'innamora della seconda, che scappa: il gioco è decidere chi insegue chi e farli ricambiare un attimo prima che si prendano.
- **Cado Dopo**: Sei una capra che cammina nel vuoto senza cadere, accumula i metri che deve e li paga tutti in un colpo, sfondando i piani di un palazzo che si ricorda ogni buco.
- **L'Ora la Dico Io**: Sei l'orologio del porto e ognuno crede all'ora che segnavi quando ha alzato gli occhi: giri la lancetta, e uno fa colazione seduto accanto a chi sta già ballando.
- **Il Lupo Sbaglia il Passo**: Sei la pecora in testa e ogni cosa che fai diventa usanza per tutti, te compresa: chi non la conosce è un lupo travestito.
- **Ha Visto Te**: Annaffi una pianta verde davanti a un ospite venuto da lontano, e la sera lui annaffia tutto quello che è verde: tu fai tre gesti, lui ne trae le regole.

## Chi Corre Dietro a Chi

**Genere**: Coreografia di cotte: non muovi nessuno, decidi soltanto chi è innamorato di chi · **id**: `chi-corre-dietro-a-chi` · **prefisso**: `cotte` · **modelli**: [modelli-3d/chi-corre-dietro-a-chi](modelli-3d/chi-corre-dietro-a-chi/)

![Scena di Chi Corre Dietro a Chi](modelli-3d/chi-corre-dietro-a-chi/scena.png)

### Gancio
Nella piazza di notte ci sono cinque bestie ferme. Passi il dito dalla tartaruga alla lepre: la tartaruga s'innamora della lepre e le va dietro sospirando, la lepre se ne accorge e scappa. Passi il dito dalla lepre al gufo, e adesso corrono in tre. I cuori crescono. Poi, quando la lepre sta per essere raggiunta, tiri una freccia al contrario: si voltano, si riconoscono, e le luminarie della piazza si riaccendono.

Nella raccolta «Lucciole nel Bosco» guida uno stormo con una lanterna, «Pecore Testarde» dà mestieri, «Rubabandiera» è un inseguimento in cui corri tu; «Fili di Luce» collega punti fermi. Fra le trenta schede «Prurito!» muove la gente attirandone la mano: qui non si attira e non si schiva niente, e il comando è un legame che resta acceso. In nessuno si tocca **soltanto la relazione fra due personaggi**.

### Come si gioca (verticale, un pollice)
La piazza sta tutta in una schermata, vista dall'alto a tre quarti, con la fontana al centro. C'è **un gesto solo**.
- **Trascina da una bestia a un'altra**: la prima prende una cotta per la seconda. Parte la bestia più vicina al dito, entro 44 punti, e arriva a quella più vicina a dove lo alzi. Il filo rosa si vede sopra il dito, e le due bestie scelte si illuminano.
- **Mentre trascini il mondo rallenta a un terzo**, orologio della notte compreso: si riesce a prendere anche chi corre.
- Ognuno ha una cotta sola, e la nuova cancella la vecchia senza costi. Lasciare il filo nel vuoto non cambia niente.
- Un filo che farebbe nascere un **bacio** diventa oro mentre lo tieni, e accanto si legge quanto vale in quel momento.
- **In orizzontale** la piazza è la stessa, girata su un fianco, con le stesse distanze. **Tastiera**: i numeri da 1 a 7, prima chi ama e poi chi è amato.
- **Prima partita**: lezione di circa 30 secondi con tre cose: accendi una cotta, guarda crescere il cuore, fai ricambiare prima che si prendano.

### Le regole che contano
- **Chi ama insegue, chi è inseguito scappa**, a meno che non ami a sua volta chi lo insegue. Chi è innamorato corre un po' di traverso, per timidezza: da qui nascono curve, code e girotondi.
- **Il cuore cresce correndo.** Si porta sul petto un cuore da 1 a 9, che sale di uno ogni 45 passi fatti dietro a qualcuno. Star fermi non lo fa crescere, e cambiare cotta non lo fa calare.
- **Il bacio vale un cuore per l'altro.** Se due si amano e si toccano si baciano: 7 per 8 rende molto più di 2 per 2. Poi ballano un attimo, e i loro cuori tornano a 1. Chi guarda da vicino si commuove: +2 al suo cuore.
- **Il due di picche.** Se chi insegue raggiunge chi non lo ama, il suo cuore si dimezza, si spegne un pezzetto di luminaria e per dieci secondi gira al largo da quella bestia, con un filo grigio. Un broncio però piega anche le traiettorie, e si usa.
- **Ogni coppia si bacia una volta sola** per notte. In sette fanno 21 coppie, e un dischetto in basso segna quelle fatte. Bruciare una coppia con due cuori piccoli è uno spreco che si sente.
- **Un cuore a 9 trema** e dopo dieci secondi trabocca: torna a 1.
- **Le luminarie** attorno alla piazza calano piano e risalgono a ogni bacio, di più se vale tanto. Se si spengono tutte la notte finisce.
- **Ogni bestia ha un corpo, non una regola da leggere**: la lepre è la più svelta, la lumaca la più lenta e lascia una scia su cui si scivola, il gufo passa sopra la fontana, l'istrice fa girare largo chi gli passa accanto, la tartaruga si innamora in fretta (un cuore ogni 25 passi), il fenicottero bacia da lontano, il gatto corre dritto e non di traverso, l'orso commuove di più chi lo guarda (+3).

### Ciclo di una partita (2 minuti e 45)
Si comincia in cinque. Dopo 40 e dopo 80 secondi entra una bestia nuova, **scelta fra due** che aspettano sotto l'arco. Gli ultimi trenta secondi sono **l'ultimo ballo**: la banda attacca il valzer e le coppie già fatte possono baciarsi un'altra volta. Chi ha tenuto cuori grandi da parte ha la piazza piena di occasioni insieme. Un giocatore simulato tira una freccia ogni due secondi circa, e la piazza non resta mai ferma più di due. La pausa ferma tutto e la notte si riprende da lì.

### Punteggio
- Bacio: **5 punti per il cuore dell'uno per il cuore dell'altro**. Due cuori da 2 fanno 20, 6 per 6 fa 180, 9 per 9 fa 405.
- Con un prototipo senza grafica ma con le particolarità delle bestie (tranne la scia), a Normale si hanno circa 2.500 punti per uno scarso, 3.600 per un medio, 4.900 per un bravo, con 17-19 baci. L'ultimo ballo rende un quarto del totale in meno di un quinto del tempo. Trofei di partenza: 1.800, 3.400 e 4.700.
- Record in `cotte-best-<difficoltà>`.

### Difficoltà
- **Facile**: bestie più lente, luminarie che calano a poco più di metà, due di picche più leggero. Nel prototipo finiscono tutti.
- **Normale**: i valori scritti sopra. Finiscono circa nove partite su dieci, anche quelle dello scarso.
- **Difficile**: bestie più svelte di un decimo, luminarie che calano un decimo più in fretta, il due di picche spegne un quarto in più. Arrivano all'alba tre scarsi su quattro, otto medi su dieci e nove bravi su dieci.

Le strategie pigre a Normale: far ricambiare subito ogni coppia rende 1.700 punti e spegne la piazza una volta su due, tirare frecce a caso 1.100, mettere tutti in girotondo e raccogliere solo i cuori grandi 1.650 e non arriva mai all'alba. A Facile il girotondo è il primo trucco che si scopre: fa 3.100 punti, più di uno scarso e meno di un medio.

### Progressione e imprese
Resta salvato l'**Album delle Coppie**: otto bestie fanno 28 coppie, ognuna con una scenetta e una riga su come si sono conosciute («Lui le ha portato un'insalata. Lei la sta ancora finendo.»). Accanto, dodici **figure di ballo** da riconoscere, come il girotondo a tre, l'otto e la coda di sette. L'album si guarda e non dà vantaggi. Dopo tre notti si apre la notte del giorno, uguale per tutti e fuori dal record.

Imprese: «All'ultimo sospiro» (un bacio da almeno 300 punti), «Nessun broncio» (una notte intera senza due di picche, con almeno dieci baci), «E la luna?» (negli ultimi trenta secondi far innamorare qualcuno della luna riflessa nella fontana mentre tutti gli altri ballano).

### Perché diverte
Si tira un filo e parte una commedia. Nei primi dieci secondi la tartaruga insegue la lepre, e la sproporzione fa ridere. Poi si impara a tenerli sulle spine: ancora un giro, ancora un cuore, e se adesso lo prende è un disastro. Il bacio all'ultimo mezzo metro è insieme il punto più alto e il sospiro di sollievo.

### Perché è unico
Non comandi le creature e non comandi le cose: comandi la freccia fra due di loro. Poche frecce bastano a far nascere code, cerchi e scontri che nessuno ha disegnato. Il parente più vicino è un gioco da cortile in cui ognuno sceglie in segreto chi seguire. Esistono rompicapi in cui si legano o si avvicinano due innamorati, ma lì l'amore è il traguardo: qui è il motore, e chi è amato scappa.

### Che cosa resta da scoprire
- **Partita 1**: che chi è inseguito scappa, che i cuori crescono correndo e che il bacio si paga a cuori moltiplicati.
- **Partita 5**: le otto bestie. Una lepre dietro a una lumaca dura un secondo, una lumaca dietro a una lepre tutta la notte. Si capisce che conviene baciarsi in mezzo alla folla, perché chi guarda si commuove.
- **Partita 20**: si progettano figure. Le cotte fra sette bestie possono disporsi in **100 schemi diversi** (13 in cinque, 40 in sei), contati uno per uno: il girotondo, la coda che si allunga, due cerchi che si sfiorano. Nel prototipo il bravo ne attraversa tredici in una notte, lo scarso quasi nessuno. Si usa un broncio per far deviare chi insegue e si tengono da parte le coppie migliori.
- **Partita 50**: i baci a catena, dove chi si commuove arriva a 9 proprio mentre viene ricambiato; l'ultimo ballo preparato con sette cuori grandi; le ultime coppie dell'album. Cinque bestie su otto per cominciare, e poi due scelte su due, danno ogni notte una compagnia che si muove in modo suo: in cinquanta notti di prova, due qualunque avevano in comune circa una coppia baciata su sette.

### Direzione artistica 3D low-poly
Una piazza di paese in notte blu, lucida come dopo la pioggia, con le luminarie a fare da barra della vita. Tutto è freddo tranne fili, cuori e luci. Ogni bestia ha un corpo solo, a figura piena, in tre versi (di fronte, di lato, di schiena; il quarto si specchia) e due passi, più il broncio e un abbraccio; sospiri, sobbalzi e giravolte li fa il canvas. In tutto circa settanta sprite piccoli. Il fondo è un'immagine ferma e i fili sono linee, quindi pesa poco. Il cuore ha sempre la cifra, e il filo grigio è tratteggiato: si capisce anche senza distinguere i colori e a volume spento.

### Modelli 3D

- **Le otto bestie**: Alte da 0,7 a 1,2, forme tonde, testa grande. Tartaruga verde oliva #7E9B57 con guscio a spicchi; lepre crema #EBDCC3 con orecchie lunghe; fenicottero corallo chiaro #F2A48E su gambe sottili; lumaca lilla #A79BD0; gufo bruno #8C6A4F; gatto grigio #8F98A8; istrice ardesia #4D5668 con aculei chiari; orso cannella #A9693F. Ognuna con 2 passi per tre versi (fronte, fianco, schiena), una posa seduta di broncio e una d'abbraccio a mezza figura da accostare a qualunque altra.
- **Cuori, fili e luminarie**: Cuore gonfio rosa #FF5C93 in tre misure con spazio per la cifra, versione che trema con bordo chiaro, versione spezzata grigia. Punta di freccia rosa, oro e grigia (il filo lo disegna il canvas). Carta del due di picche. Festone di luminarie ad archi con dieci lampade, accese #FFB347 e spente #394566. Dischetto delle coppie. Scia di lumaca lucida.
- **La banda e gli arredi**: Banda di tre topolini con fisarmonica, tromba e grancassa su un palchetto, 2 pose (suona, valzer). Arco d'ingresso con due ombre che aspettano. Panchina, lampione spento e acceso, tavolino con due bicchieri, carretto dei lupini chiuso: tutti ai bordi, mai in mezzo alla corsa. Luna tonda con viso e luna riflessa nell'acqua.
- **La piazza**: Piano di selciato a ventaglio blu notte #16203A con riflessi #2B3B63, largo 3,4 e profondo 4,6, visto dall'alto a 55 gradi. Fontana tonda al centro, diametro 1, in pietra #6F7C99 con acqua turchese scura. Corona di facciate basse con persiane e qualche finestra accesa. Due immagini già pronte, una per verticale e una per orizzontale; variante dell'alba solo come velo di colore.

**Palette**: «Luminarie in blu notte», fredda e lucida con pochi accenti caldi: blu selciato #16203A, riflesso #2B3B63, pietra lunare #6F7C99, grigio lampada spenta #394566, ambra luminaria #FFB347, crema #EBDCC3, corallo #F2A48E, oliva #7E9B57, lilla #A79BD0. Il rosa acceso #FF5C93 è riservato alle cotte: fili e cuori.

## Cado Dopo

**Genere**: Discesa a debito: le cadute si rimandano camminando nel vuoto, poi si pagano tutte insieme · **id**: `cado-dopo` · **prefisso**: `cado` · **modelli**: [modelli-3d/cado-dopo](modelli-3d/cado-dopo/)

![Scena di Cado Dopo](modelli-3d/cado-dopo/scena.png)

### Gancio
La capra Ortensia cammina oltre il bordo del tetto e non cade. Sulla zampa le compare un cartellino: «mi devi 9 metri». Continua a passeggiare nel vuoto e il conto sale. Poi, in piedi sul pavimento di una cucina, tocchi lo schermo e paga tutto in una volta: sfonda quattro piani da ferma, pianoforte compreso. Arrivata in cantina riprende l'ascensore e ricomincia dal tetto. Il palazzo è lo stesso, e i buchi sono i suoi.

Nella raccolta «Trivella Matta», «Scavatore» e «Ciliegie e Mele» scendono scavando poco per volta, senza niente da mettere da parte; «Lancio Libero» e «Formazione in Volo» sono cadute libere; «Il Gomitolo» sfonda la carta quando è grosso, ma cade come tutti; «La Palla di Zia Berta» demolisce da fuori con un pendolo. Fra le trenta schede «Tutto Cade sul Pancione» cambia la direzione in cui si cade: qui la direzione è sempre quella, e si sceglie **quando**. In nessuno la caduta è una moneta che si accumula e si spende.

### Come si gioca (verticale, un pollice)
Il palazzo è visto in spaccato, largo quanto lo schermo: sette mattonelle per piano, più un passo di cornicione fuori da ogni lato. Si vedono circa sette piani alla volta e la vista scende con Ortensia, che resta nel terzo alto: quello che conta sta sempre sotto di lei, e il pollice sta più in basso ancora. I gesti sono due.
- **Trascina**, in qualunque punto: Ortensia cammina a destra o a sinistra, sul pavimento o nel vuoto, sempre alla stessa altezza.
- **Tocca**, in qualunque punto: paga. Cade dritta dov'è e rompe solai finché il conto basta.
- Alzare il dito dopo aver camminato non paga mai. È un tocco solo se il dito si è spostato meno di 11 punti.
- **Prima di pagare si vede tutto**: una linea scende dalla capra, attraversa i solai che si romperanno e finisce con la sua sagoma dove atterrerà, con il resto scritto accanto.
- **In orizzontale** il palazzo sta al centro con gli stessi piani, più bassi, e ai lati si vede la città; conto e corvo stanno a sinistra. **Tastiera**: frecce e Spazio.
- **Prima partita**: lezione di circa 25 secondi con tre cose: cammina nel vuoto e guarda salire il conto, tocca e sfonda due piani, paga il conto giusto.

### Le regole che contano
- **Il vuoto fa debito.** Ogni mattonella di vuoto su cui passi aggiunge tanti metri quanti sono i piani vuoti sotto, da 1 a 6. Il numero è scritto per terra, cioè nell'aria. Il cornicione fuori dal palazzo vale sempre 2. Il conto arriva al massimo a 30.
- **Un vuoto si conta una volta sola.** Le orme restano sospese e quella mattonella non dà più niente finché non cadi: avanti e indietro non serve.
- **I solai costano.** Legno 2 o 3 metri, cotto 4, marmo 6: si riconoscono dal colore e dallo spessore, e il numero è scritto sul bordo. Il vuoto che si attraversa cadendo è gratis.
- **Il resto resta.** Se avanzano 3 metri, Ortensia si ferma e ne deve ancora 3: fanno parte del prossimo conto.
- **Quello che cade con te ti aiuta.** Se sfondi la mattonella di un pianoforte, il pianoforte viene giù e aggiunge 6 metri; l'armadio 4, la stufa 3. Una colonna con due mobili pesanti è un invito.
- **Il palazzo si ricorda.** Si scende tre volte nello stesso palazzo, e quello che hai rotto resta rotto: i tuoi pozzi diventano il vuoto che ti fa credito la volta dopo. Ma le colonne già sfondate non danno più punti, e quelle buone finiscono. Fra una discesa e l'altra quattro inquilini arrabbiati mettono sul buco una **lastra di ferro** da 8 metri.
- **Il corvo esattore** scende lungo la facciata con la borsa. A Normale arriva in 14 secondi, e il suo percorso si vede. Quando tocca Ortensia, il conto si paga **lì dove si trova**. Camminare da un muro all'altro prende meno di tre secondi: quello che il corvo toglie è il tempo di pensarci. Dopo ogni caduta ricomincia dall'alto.
- **Nessun piano è una trappola.** Se il conto non basta nemmeno per un solaio, toccare fa solo un saltello. Se arriva il corvo, la differenza la mette lui: si scende di un piano, senza punti.
- **Chi dorme non si sveglia.** In qualche letto c'è un inquilino. Cadergli addosso toglie una delle cinque campanelle della portinaia, e la linea di caduta diventa rossa prima. Finite le campanelle, la portinaia accompagna Ortensia all'uscita.
- Dalla seconda discesa arrivano due cose che piegano le regole: il **letto a molle** vuoto (il resto si paga all'insù, passando dai buchi già fatti) e la **vasca** (rotta, bagna le tre mattonelle sotto, che costano un metro in meno).

### Ciclo di una partita (circa 3-4 minuti)
Un palazzo di **venti piani**, ogni partita diverso: attico, appartamenti, albergo, uffici, cantine. **Tre discese**, da sette o otto cadute l'una. La prima è un palazzo quasi intero, e ogni buco è un investimento. La seconda passa accanto ai pozzi della prima. La terza è il finale: il palazzo è un colabrodo, i conti salgono in due passi e i punti valgono il triplo, ma le colonne intere sono quelle che hai saputo risparmiare. Alla fine lo spaccato intero resta a schermo, con tutte le cadute disegnate. La partita si riprende da dove Ortensia ha appoggiato gli zoccoli.

### Punteggio
- Una caduta vale **2 punti per i metri spesi a rompere solai, per il numero di solai rotti**. Un cotto solo: 8. Tre cotti: 72. Sei solai da 24 metri: 288.
- Ogni mobile trascinato giù: +20, se i solai rotti sono almeno due.
- **Conto esatto** (resto zero, con almeno due solai): metà punti in più, e Ortensia atterra in posa.
- Seconda discesa: tutto per due. Terza: tutto per tre.
- Un prototipo senza grafica, con solai, mobili, resto, lastre e tre discese ma senza dormienti, letti e vasche, dà circa 1.600 punti allo scarso, 2.200 al medio e 3.350 al bravo; la terza discesa ne vale circa metà. Trofei di partenza, da rifare col gioco vero: 1.200, 2.400 e 3.500.
- Record in `cado-best-<difficoltà>`.

### Difficoltà
- **Facile**: corvo in 18 secondi, linea di caduta completa, sette campanelle, pochi dormienti.
- **Normale**: corvo in 14 secondi, cinque campanelle, linea precisa per i primi tre solai; oltre, i costi sono scritti e la somma la fai tu.
- **Difficile**: corvo in 10 secondi, quattro campanelle, meno buchi all'inizio, la linea mostra solo dove colpisce il primo solaio. Il rosso dei dormienti resta a tutte le difficoltà.

Nel prototipo le ricette fisse non rendono: pagare al primo vuoto fa 10 punti in tutto, camminare e cadere a caso 700. Caricare sempre il conto più alto possibile ne fa 860, meno della metà del medio, perché consuma le colonne buone e si ritrova la terza discesa senza niente da rompere. Chi pianifica due cadute avanti supera di circa metà chi guarda solo quella presente.

### Progressione e imprese
Resta salvato il **Registro dei Danni**, 30 righe scritte dalla portinaia: cinque zone, otto mobili, sette cadute speciali, sei inquilini, quattro cose che stanno sotto la cantina. Ogni riga che manca ha un indizio. Gli inquilini visti tornano con il loro nome e la loro reazione, mai con un vantaggio. Dopo tre partite si apre il palazzo del giorno, uguale per tutti, fuori dal record.

Imprese: «Pago in contanti» (cinque conti esatti nella stessa partita), «Trasloco rapido» (tre mobili pesanti giù nella stessa caduta), «Sogni d'oro» (finire le tre discese senza svegliare nessuno, con almeno quindici cadute).

### Perché diverte
Nei primi dieci secondi succede una cosa proibita, camminare nel vuoto, e una liberatoria, crollare attraverso un palazzo. Poi si comincia a contare: quattro metri per il cotto, due già in tasca, il pianoforte sotto ne regala sei. La caduta preparata bene dura un secondo e mezzo ed è tutta merito tuo. E quando torni sul tetto, il palazzo porta la tua firma da cima a fondo.

### Perché è unico
La gag del personaggio dei cartoni che non cade finché non guarda giù la conoscono tutti. Qui diventa una moneta: si guadagna passeggiando, si conserva, si spende dove conviene, e il resto si tiene. Ci sono giochi di discesa in cui si cade sparando o saltando, e rompicapi in cui l'altezza di un salto si conserva per il rimbalzo dopo; lì però la caduta avviene sempre subito. Qui si decide quando, e ogni buco fatto oggi è il credito della prossima volta.

### Che cosa resta da scoprire
- **Partita 1**: che il vuoto si paga dopo, che i vuoti profondi contano di più, che i mobili aiutano e che i buchi restano.
- **Partita 5**: il conto esatto, il resto tenuto apposta, letto a molle e vasca. Si smette di caricare al massimo e si comincia a scegliere la colonna.
- **Partita 20**: si scava per dopo. Un pozzo profondo accanto a tre colonne intere è un tesoro per la terza discesa, una colonna sfondata subito no. Risparmiare rende l'ultima discesa più ricca e le prime due più povere: quanto, lo decidi palazzo per palazzo. Il corvo diventa un aiuto: lo si aspetta nel punto giusto.
- **Partita 50**: le sette cadute speciali del registro, come salire di tre piani sul letto a molle per ricaricare sui propri buchi e riscendere accanto; la caduta unica dal tetto alla cantina; e quello che c'è sotto, dove si arriva solo alla terza discesa con almeno 20 metri di resto. In cinquanta palazzi di prova la partenza non è mai stata due volte la stessa.

### Direzione artistica 3D low-poly
Una casa di bambola verticale in pieno sole, polvere di calce nell'aria. Ogni stanza è un fondo di carta da parati con pochi mobili davanti. I solai sono mattonelle singole in due stati, intero e rotto, e i calcinacci sono sei schegge riusate e mosse dal canvas. Ortensia ha sette pose, lo schiacciamento lo fa il canvas. I pezzi fermi del palazzo si preparano una volta per piano e si rifanno solo dove si rompe qualcosa: a ogni fotogramma si ridisegnano capra, corvo e cose che cadono. Conto, orme e costi sono cifre grandi e si leggono senza audio.

### Modelli 3D

- **Ortensia e il corvo esattore**: Capra di profilo alta 1, corpo a cassetta bianco calce #F7F1E6, muso e zampe color biscotto #C9996B, corna corte ardesia #4B5560, foulard verde bottiglia #1F6B57. Sette pose: passo A e passo B, passo nel vuoto con la zampa che tasta, sguardo al cartellino, caduta a uovo, atterraggio seduta con le stelline, atterraggio in posa. Cartellino di carta con spago, bianco, da riempire con le cifre del canvas. Corvo nero inchiostro #2A2D34 alto 0,7 con borsa da esattore e occhialini, 2 pose (scende, presenta il conto). Orma sospesa di zoccolo.
- **Solai e mobili**: Mattonella di solaio larga 1 e spessa secondo il costo: legno #C98F4E (0,15), cotto #C4583C (0,25), marmo #E9E6DE con vene grigie (0,35), lastra di ferro grigia #6E7680 con bulloni e un biglietto di protesta (0,2), ognuna intera e spezzata, più la versione bagnata tinta dal canvas. Sei schegge di calcinaccio. Mobili alti da 0,5 a 1, una posa sola: pianoforte verticale verde bottiglia, armadio senape #E0A526, stufa di ghisa, letto a molle teso e compresso, vasca con i piedini piena e rotta, lampadario, acquario, credenza coi piatti.
- **Inquilini e portinaia**: Portinaia tonda con grembiule a quadretti celesti e cinque campanelle appese a un asse, 2 pose (ascolta, indica l'uscita). Sei dormienti a letto, un solo corpo sotto la coperta e sei teste (bigodini, berretto da notte, cane, neonato, baffi, gemelli), 2 facce (dorme, apre un occhio). Il letto occupato ha la coperta rosso mattone #B8432F, mai usata altrove.
- **Il palazzo in spaccato**: Moduli di stanza larghi 7 e alti 2, solo parete di fondo, in cinque zone: attico con cielo, appartamenti con carta a fiori celeste #A9D3DC, albergo a righe senape, uffici verde salvia #A8BFA0, cantine di mattoni in ombra. Cornicioni e facciata bianca con finestre per i lati, gabbia dell'ascensore per risalire. Caveau in fondo con porta tonda e pile di cartellini, e sotto una grotta con un laghetto. Striscia di città bassa e cielo #8FD0EA, versione larga per l'orizzontale.

**Palette**: «Calce e carta da parati», luminosa, polverosa e mediterranea: bianco calce #F7F1E6, cielo #8FD0EA, celeste parati #A9D3DC, cotto #C4583C, legno #C98F4E, senape #E0A526, verde bottiglia #1F6B57, salvia #A8BFA0, marmo #E9E6DE, ferro #6E7680, inchiostro #2A2D34. Il rosso mattone #B8432F è riservato a chi dorme e alla linea di caduta pericolosa.

## L'Ora la Dico Io

**Genere**: Sei l'orologio della torre: ognuno vive all'ora dell'ultima volta che ti ha guardato · **id**: `l-ora-la-dico-io` · **prefisso**: `quadrante` · **modelli**: [modelli-3d/l-ora-la-dico-io](modelli-3d/l-ora-la-dico-io/)

![Scena di L'Ora la Dico Io](modelli-3d/l-ora-la-dico-io/scena.png)

### Gancio
È l'alba, il sole spunta sul porto e Berto esce di casa. Alza gli occhi alla torre per vedere che ore sono. Tu sei la torre: giri la lancetta di un'ora indietro, su Notte. Berto sbadiglia, si rimette il pigiama e si stende sulla prima panchina. Un minuto dopo passa Ines, a cui avevi detto che è l'ora del ballo, e si mette a ballargli intorno. Nessuno dei due ha torto: hanno guardato l'orologio.

Nella raccolta «Ore e Minuti» insegna a leggere le lancette; «La Casa di Cent'Anni» fa passare i decenni sulla stessa casa. Fra le idee «L'Orologio Fermo» è un giallo in cui si ricostruisce la giornata di un paese, e «L'Orologiaio» ripara meccanismi. Fra le trenta schede «Sotto il Pollice» fa scorrere il tempo solo dove si tocca: qui il tempo vero non si sposta di un secondo, il sole tira dritto, e cambia soltanto **l'ora che ciascuno crede che sia**. In nessuno si governa la gente mostrandole un'ora falsa.

### Come si gioca (verticale, un pollice)
Si guarda il porto dall'alto, da dietro il quadrante. Il quadrante sta in basso, grande, dove arriva il pollice, e il paese sta tutto sopra, in una schermata. C'è **un gesto solo**.
- **Trascina la lancetta in tondo.** Scatta su otto ore, ognuna con il suo disegno: Colazione, Lavoro, Pranzo, Siesta, Gelato, Passeggio, Ballo, Notte. Un solino sul bordo segna l'ora vera.
- **Chi sta per alzare gli occhi si vede tre secondi prima**: un raggio sottile lo unisce alla torre e si accorcia. Quando arriva in fondo, quella persona prende l'ora che segni in quel momento e se la porta via, scritta nell'orologino che ha sul petto.
- **Mentre giri la lancetta si vede che cosa succederà**: una linea tratteggiata parte da chi sta per guardare e arriva dove andrebbe con quell'ora, e accanto si legge quanto vale l'incontro. Se il raggio è rosso, a quell'ora non ci crederebbe.
- Se non fai niente vale lo stesso: chi guarda prende l'ora che c'è.
- **Un tocco su una persona** mostra le sue abitudini già scoperte. Non ferma il tempo e non cambia niente.
- **In orizzontale** il quadrante sta a sinistra e il porto a destra. **Tastiera**: frecce a sinistra e a destra.
- **Prima partita**: lezione di circa 30 secondi con tre cose: dai a Berto un'ora sbagliata, guarda dove va, fallo incontrare con qualcuno che ne ha un'altra.

### Le regole che contano
- **Ognuno ha la sua ora.** Da quando ti ha guardato, il suo orologino va avanti alla velocità di tutti, mezzo minuto per ogni ora, finché non ti guarda di nuovo.
- **A ogni ora si fa una cosa, in un posto.** Colazione al forno, lavoro in bottega, pranzo in trattoria, siesta e notte sulle panchine all'ombra, gelato al chiosco, passeggio sul molo, ballo in piazzetta. Ma ogni abitante ha **fino a tre abitudini strane**: c'è chi pranza sul molo, chi fa la siesta al forno. Sono quelle che rendono possibili gli incontri.
- **L'incontro impossibile.** Quando due persone stanno nello stesso posto a due ore diverse nasce una scena, e vale per lo **scarto** fra le loro ore, da 1 a 4. Chi fa colazione accanto a chi balla è uno scarto di 2, chi pranza accanto a chi balla è uno scarto di 4.
- **La prima volta vale quattro volte di più.** Ogni coppia di ore è una scena: in tutto sono 28. Una scena già vista oggi rende un quarto. E le stesse due persone, nello stesso posto, contano di nuovo solo con uno scarto più grande.
- **Si crede a due ore di salto, non di più.** Se l'ora che mostri è più lontana di così dalla sua, la persona scuote la testa, resta alla sua e costa un punto di **fiducia**. Per portare qualcuno lontano ci vogliono più sguardi.
- **Il sole ti smentisce.** Chi vive a tre ore o più dal sole vero consuma un punto di fiducia ogni mezzo minuto che ci resta. Due avanti e due indietro, invece, non costano niente: ed è già uno scarto di 4.
- **Chi si è conosciuto cambia.** Dopo un incontro con scarto 3 o 4 i due si scambiano un'abitudine, e da quel momento uno dei due va a pranzo dove andava l'altro. Le tue coincidenze cambiano la mappa.
- **Finita la fiducia** arriva l'orologiaio, rimette a posto la lancetta e la giornata si chiude prima, senza fotografia.

### Ciclo di una partita (4 minuti)
Una giornata, otto ore da mezzo minuto. All'alba ci sono quattro persone, entro il primo minuto e mezzo sono sette, prese da dodici e sempre con abitudini diverse. Gli sguardi sono una settantina: uno ogni tre secondi circa, mai due insieme e mai più di quattro secondi senza. Non accelerano. Alle due di notte il fotografo chiama tutti in piazzetta per **la foto dell'ora sbagliata**, ognuno vestito per l'ora che crede: è il finale, e si prepara da almeno un minuto prima, perché conta quante ore diverse ci sono nella foto. Si può lasciare in qualunque momento: la giornata si ferma e riprende da lì.

### Punteggio
- Scena nuova: **20 punti per lo scarto, per lo scarto**: 20, 80, 180, 320. Scena già vista oggi: 5, 20, 45, 80.
- Foto finale: **40 punti per il numero di ore diverse, per sé stesso**. Cinque ore fanno 1.000, tutte e sette 1.960.
- Con un prototipo senza grafica, a Normale si hanno circa 2.000 punti per chi comincia, 3.200 per uno scarso che guarda le anteprime, 3.900 per un medio, 4.300 per un bravo. La foto vale un quarto del totale in un colpo solo. Trofei di partenza: 1.500, 3.000 e 4.300.
- Record in `quadrante-best-<difficoltà>`.

### Difficoltà
- **Facile**: 18 punti di fiducia, sei persone, sguardi un po' più radi, anteprima completa. Nel prototipo finiscono tutti, anche chi comincia.
- **Normale**: 12 punti di fiducia, sette persone. Chi comincia finisce una volta su cinque, lo scarso sei su dieci, medio e bravo nove su dieci.
- **Difficile**: 8 punti di fiducia, sguardi più fitti, e l'anteprima mostra dove va la persona ma non quanto vale l'incontro. Il medio finisce una volta su due.

Le strategie pigre: segnare sempre l'ora giusta fa 170 punti e una giornata noiosissima, lasciare la lancetta ferma 360 e finisce prima, sempre notte 900, lancetta a caso 1.050. La ricetta sensata, mezzo paese due ore avanti e mezzo due ore indietro, ne fa 2.650: meno di uno scarso che varia, perché le scene si ripetono e nella foto restano due ore sole.

### Progressione e imprese
Il record riparte sempre da un paese che non ti conosce. Resta salvato l'**Almanacco delle Ore Sbagliate**, 46 pagine: le 28 scene, ognuna con il suo disegno e una riga («Lui inzuppava il biscotto, lei faceva il casquè»), i dodici abitanti con quello che hai capito di loro, e sei fatti, come il paese intero che dorme a mezzogiorno. Ricordarsi le abitudini degli abitanti aiuta a leggere, ma ogni giornata le abitudini strane si rimescolano. C'è anche **Il Porto di Sempre**, senza record, dove le abitudini scambiate restano da un giorno all'altro. La giornata del giorno è uguale per tutti e fuori dal record.

Imprese: «Buonanotte, è mezzogiorno» (tre persone in pigiama con il sole a picco), «Sette orologi, sette ore» (la foto finale con tutte ore diverse), «Parola di torre» (una giornata intera senza che nessuno scuota la testa, con almeno venti incontri).

### Perché diverte
Fai un giro di lancetta e qualcuno, in pieno sole, si infila il pigiama. Fa ridere subito, e un secondo dopo pensi: e se adesso gli mandassi accanto quello della colazione? Il piacere è vedere un paese intero convinto di avere ragione, sette persone e sette ore, e sapere che l'unico a sapere l'ora vera sei tu.

### Perché è unico
Di solito nei giochi con gli orari si imparano quelli degli altri e ci si adatta, oppure si rallenta e si riavvolge il tempo. Qui il tempo non si tocca: si tocca quello che la gente ne crede, e ognuno porta in giro la sua ora personale, presa in un istante preciso. La trovata di spostare un orologio per ingannare qualcuno si è già vista in qualche racconto; farne l'unico comando, su un paese intero e per tutta la partita, per quanto ne so no.

### Che cosa resta da scoprire
- **Partita 1**: che ognuno resta alla sua ora, che un'ora troppo lontana non la credono, e che gli incontri valgono per lo scarto.
- **Partita 5**: due avanti e due indietro, il trucco che non costa niente. Poi ci si accorge che le scene si ripetono, e si comincia a cercare quelle che mancano.
- **Partita 20**: si usa la mappa che cambia. Far conoscere apposta due persone perché si scambino il posto del pranzo, e avere così due incontri in più nel pomeriggio. Si accompagna qualcuno a quattro ore dal sole in due sguardi, si prende la scena, e lo si riporta indietro prima che costi troppo.
- **Partita 50**: la giornata costruita all'indietro dalla foto. Cinque ore diverse vengono gratis, la sesta e la settima si pagano in fiducia, e quindi bisogna esserci arrivati con qualcosa da spendere. Ventotto scene in sette luoghi, sette abitanti su dodici e tre abitudini strane a testa: in cinquanta giornate di prova, due qualunque avevano in comune circa un incontro su dieci.

### Direzione artistica 3D low-poly
Un porticciolo da cartolina in una luce che cambia per davvero: rosa all'alba, bianca a mezzogiorno, arancio la sera, blu la notte. La luce è quella del sole, mai quella della lancetta, così si vede sempre chi è fuori ora. Il porto è un'immagine ferma con quattro veli di colore. Gli abitanti sono un corpo solo con dodici teste e due passi; l'ora che credono si legge dal **costume**, che è un pezzo da sovrapporre: tovagliolo, cappello da lavoro, pigiama, cono gelato, fiore all'occhiello. Sul petto c'è anche il disegno dell'ora, quindi non servono né i colori né l'audio. In tutto una sessantina di sprite piccoli; raggi, linee tratteggiate e lancetta li disegna il canvas.

### Modelli 3D

- **Il quadrante**: Grande disco d'avorio smaltato #FFF8E6, diametro 3, visto da dietro e leggermente dal basso, con ghiera d'ottone #B98A2F e otto spicchi in rilievo, ognuno con il suo disegno (tazza, martello, piatto, cappello sugli occhi, cono, scarpe, nota, luna). Lancetta unica separata, a forma di mano con l'indice teso, lunga 1,2. Solino di ottone che corre sul bordo per l'ora vera. Due ingranaggi lenti ai lati. Mezzo busto dell'orologiaio con lente e cacciavite per la fine anticipata.
- **Gli abitanti**: Un corpo solo a pedina alto 1, con giacca da tingere, in tre versi (fronte, fianco, schiena) e 2 passi, più sdraiato e mentre balla. Dodici teste: Berto coi baffi, Ines con la treccia, il sagrestano, la maestra, il pescatore, la gelataia, due gemelli, il postino, la nonna, il dottore, il gatto del porto con il gilet. Tre facce da sovrapporre (guarda in su, convinto, scuote la testa). Orologino sul petto con spazio per il disegno dell'ora.
- **I costumi delle ore**: Otto pezzi da sovrapporre al corpo, larghi da 0,3 a 0,8: tovagliolo e biscotto (Colazione), cappello e attrezzi (Lavoro), piatto di spaghetti fumante (Pranzo), cappello di paglia sugli occhi (Siesta), cono a due gusti (Gelato), bastone e fiore all'occhiello (Passeggio), scarpe lucide e coriandoli (Ballo), pigiama a righe viola #7A6BB5 con berretto (Notte). Più sei oggetti da posare nei luoghi: brioche, sedia, cuscino, giornale, grammofono, lampada.
- **Il porto**: Piccola baia vista dall'alto a 50 gradi, larga 3,6 e profonda 4, con sette luoghi ben distinti e distanziati: forno con insegna, botteghe, trattoria con tre tavoli, panchine sotto i pini, chiosco dei gelati limone #F0CB45, molo di legno con due barche rosse #C8463C, piazzetta con pedana. Case rosa intonaco #E8A598 con persiane #2E6E62 e tetti ardesia #56616B, acqua verde #4FB3A9. Una sola immagine per orientamento, con i posti dove si fermano le persone già liberi. Lenza di panni, lampioni accesi e spenti.

**Palette**: «Cartolina dal porto», limpida e un po' stinta dal sale: acqua #4FB3A9, rosa intonaco #E8A598, sabbia #F1DDB4, persiana #2E6E62, limone #F0CB45, rosso barca #C8463C, ardesia #56616B. L'avorio #FFF8E6 e l'ottone #B98A2F sono riservati all'orologio e ai raggi degli sguardi, il viola pigiama #7A6BB5 a chi crede che sia notte.

## Il Lupo Sbaglia il Passo

**Genere**: Inventare usanze: i tuoi gesti diventano legge per tutto il gregge, e smascherano chi non la conosce · **id**: `il-lupo-sbaglia-il-passo` · **prefisso**: `usanze` · **modelli**: [modelli-3d/il-lupo-sbaglia-il-passo](modelli-3d/il-lupo-sbaglia-il-passo/)

![Scena di Il Lupo Sbaglia il Passo](modelli-3d/il-lupo-sbaglia-il-passo/scena.png)

### Gancio
Sei la pecora in testa, e il gregge fa quello che fai tu. Passando accanto a un fiore fai un saltello? Da oggi davanti ai fiori si saltella. Ma nel gregge ci sono lupi con addosso una pelle di pecora, e le usanze non le conoscono: chi passa davanti al fiore e tira dritto ha i denti lunghi.

Nella raccolta «Pecore Testarde» dà mestieri a pecore che camminano dritte; «Il Coro degli Animali» fa ripetere una sequenza data dal gioco; «La Virgola del Re» fa obbedire il paese a un testo; «Impronte nella Neve», «Il Falsario» e «Delitto a Villa Glicine» cercano il bugiardo fra indizi già scritti. Fra le trenta schede «Toc Toc, Sei Sveglio?» inventa una lingua segreta fra due: qui il gesto è pubblico, obbligatorio e non vuol dire niente, ed è proprio questo che smaschera. In nessuno **le regole della partita le scrivi tu camminando, e poi ti tocca rispettarle**.

### Come si gioca (verticale, un pollice)
Il gregge cammina da solo lungo il sentiero verso chi guarda: tu sei davanti, in basso, e sette pecore ti seguono in fila verso l'alto dello schermo. Le cose sul ciglio entrano dal basso: passano prima accanto a te, poi davanti alle altre, una alla volta, un secondo circa fra l'una e l'altra. Chi sta per passare è sempre in vista. **Il passo non accelera mai.**
- **Scorri in su, in giù o di lato**, dovunque: saltello, inchino, giravolta. Accanto a te è disegnata la prossima cosa in arrivo, con la zona in cui il gesto conta, larga circa un secondo e mezzo.
- **Non fare niente** è una quarta scelta, e vale anche lei come usanza.
- **Tocca una bestia della fila** per accusarla. La più vicina al dito si illumina finché non lo alzi, e si può ancora scivolare via.
- Il tocco non fa mai un gesto e lo scorrimento non accusa mai: non si confondono.
- **In orizzontale** il gregge cammina verso destra e la fila si vede tutta. **Tastiera**: frecce per i gesti, da 1 a 7 per accusare.
- **Prima partita**: lezione di circa 30 secondi con tre cose: fai un gesto davanti a un fiore, guarda il gregge rifarlo, tocca chi non lo fa.

### Le regole che contano
- **La prima volta crea, le altre obbligano.** Davanti a una cosa mai vista il tuo gesto diventa l'usanza. Dalla volta dopo, se non la rispetti per distrazione, il gregge si scandalizza e perdi un punto di **fiducia** su dieci. I cartelli delle usanze in vigore restano a margine: non è una prova di memoria.
- **I lupi imparano guardando.** Dopo aver visto un'usanza due volte, la sanno.
- **Le usanze diventano famose.** Alla terza volta che la rispetti, un'usanza prende la cornice d'ottone: vale il triplo nel punteggio, ma ormai la conoscono tutti, **anche i lupi che arriveranno**. Le tue leggi più preziose sono quelle che non prendono più nessuno.
- **Cambiare idea è una riforma.** Scorri tenendo il dito giù un attimo alla fine, e davanti a una cosa nota il gesto diverso diventa la legge nuova. Costa un punto di fiducia e la cornice d'ottone, ma entra in vigore subito e **nessun lupo la conosce**. Chi scorre e basta, e sbaglia, non riforma niente.
- **Le novità finiscono.** In un viaggio si incontrano solo **quattro cose** delle sei possibili: due nel primo tratto, la terza nel secondo, la quarta nel terzo. Negli ultimi due tratti non c'è più niente di nuovo da inventare: o rinunci a una legge famosa, o i lupi passano.
- **Ogni lupo sbaglia a modo suo.** Il **pigro** non fa niente. Lo **zelante** fa un gesto, ma quello sbagliato, e saltella anche dove non si fa nulla. Il **copione** rifà quello che vede davanti a sé, quindi lo fa **troppo presto**. Anche le pecore hanno carattere: la **sorda** fa il gesto giusto ma **troppo tardi**. Presto è un lupo, tardi è una nonna.
- **Quanti sono si sa.** Al cancello di ogni tratto c'è scritto quanti lupi si sono infilati. Chi sono, no.
- **Accusare.** Se è un lupo, la pelle vola via e lui scappa per i prati in mutande. Se è una pecora si offende, lascia il gregge e costa un punto di fiducia. Se alla staccionata restano lupi nella fila costano un punto l'uno, due al massimo, e proseguono con te.

### Ciclo di una partita (circa 4 minuti)
Cinque tratti di sentiero da 45 secondi: prato, torrente, bosco, pietraia, paese. I lupi nuovi sono 2, 3, 3, 4 e 5, e ai cancelli pecore fresche riempiono i posti vuoti. Nei primi tre tratti la rete la tendono le cose nuove; nella pietraia bisogna scegliere la prima legge da sacrificare. L'ultimo tratto è la **processione**: il gregge entra in paese, le cose sono quasi il doppio che nel prato, con cinque lupi che conoscono già tutto quello che è famoso. Si salva a ogni staccionata; lasciando a metà si riprende dall'ultima.

### Punteggio
- Lupo scoperto: **10 punti per le usanze in vigore**. Una famosa conta tre, quindi si va da 1 a 12: 10 punti all'inizio, fino a 120 alla fine.
- **Retata**: il secondo lupo tradito dal passaggio della stessa cosa vale doppio, il terzo triplo e così via. Una legge nuova con quattro lupi in fila è il colpo grosso.
- Staccionata: 10 punti per ogni usanza inventata fin lì.
- Con un prototipo senza grafica, a Normale si hanno circa 1.550 punti per uno scarso, 2.100 per un medio, 2.650 per un bravo. L'ultimo tratto vale da un quarto a più di un terzo del totale. Trofei di partenza: 1.000, 2.000 e 2.700.
- Record in `usanze-best-<difficoltà>`.

### Difficoltà
- **Facile**: 1, 2, 3, 3 e 4 lupi, tredici punti di fiducia, cose un po' più rade, e chi sta vicino a un lupo che sbaglia si gira a guardarlo per due secondi. Nel prototipo finiscono otto scarsi su dieci e tutti gli altri.
- **Normale**: i valori scritti sopra; il vicino si gira per un secondo. Finiscono uno scarso su quattro, nove medi su dieci e tutti i bravi.
- **Difficile**: otto punti di fiducia, e nessuno si gira. Con otto punti nel prototipo finiscono sei medi su dieci, quasi tutti i bravi e pochissimi scarsi.

**Scegliere conta più che essere svelti.** Lo stesso bravo che non riforma mai si ferma a 1.350 punti, metà di quello che fa chi riforma una volta al momento giusto; chi riforma appena può ne fa 1.450 e arriva in fondo una volta su due. Un medio che sa quando cambiare legge batte un bravo che non cambia mai. Non fare mai un gesto rende 700 punti, accusare a caso 800.

### Progressione e imprese
Il record riparte sempre da un gregge senza usanze. Resta salvato il **Libro delle Usanze**: le quattro possibilità per ognuna delle sei cose (24 pagine), ognuna con la storia inventata di come sarebbe nata, e i ritratti di dodici lupi con la scusa che hanno trovato («Ero lana anch'io, da giovane»). C'è anche il **Gregge di Casa**, senza record, che porta avanti le stesse usanze da una partita all'altra. Il sentiero del giorno è uguale per tutti e fuori dal record.

Imprese: «Retata» (tre lupi smascherati dal passaggio della stessa cosa), «Davanti alla campana, niente» (scoprire due lupi con un'usanza che consiste nel non fare nulla), «Legge di ferro» (arrivare in fondo al paese con quattro usanze famose, senza aver mai sbagliato né riformato).

### Perché diverte
Vedere sette pecore che fanno la giravolta davanti a un sasso perché l'hai fatta tu per sbaglio fa ridere subito. Un secondo dopo ti accorgi che al prossimo sasso la devi fare anche tu. Ogni usanza è una rete per i lupi e una catena al tuo piede, e il sospetto cresce insieme alla ridicolaggine della processione.

### Perché è unico
Di solito le regole le fa il gioco e il giocatore le impara; qui le fai tu, e chi le deve imparare è il nemico. Il parente più vicino è un gioco di carte in cui si puniscono regole mai spiegate; i giochi in cui un infiltrato si tradisce non sapendo una parola si fanno in tanti attorno a un tavolo; quelli di sequenze chiedono di ripetere quello che ha scelto il computer. Qui la regola è assurda, è tua, e la sua unica utilità è che gli altri non la sanno.

### Che cosa resta da scoprire
- **Partita 1**: che ti copiano, che sei obbligata anche tu, e che chi sbaglia è un lupo.
- **Partita 5**: i tre modi di sbagliare, e la nonna sorda che non è un lupo. Arriva la prima usanza famosa che non prende più nessuno, e con lei la prima riforma.
- **Partita 20**: si decide **quando**. Appena passato il cancello i lupi sono tutti in fila e la retata è grossa; qualche cosa più in là, però, un'altra legge è diventata famosa e ogni lupo vale di più. Nel prototipo aspettare rende un decimo in più, ma se aspetti troppo il tratto finisce. Si sceglie quale legge sacrificare: quella che si incontra più spesso è la rete migliore e anche la più preziosa.
- **Partita 50**: si progettano sistemi interi. Quindici gruppi di quattro cose e quattro possibilità per ognuna fanno **3.840 viaggi di leggi diverse**, e non sono equivalenti: troppi «niente» lasciano in pace i pigri, due cose che arrivano spesso vicine con lo stesso gesto nascondono i copioni, con gesti diversi li tradiscono. E c'è la leggenda della legge di ferro, da portare in paese intera.

### Direzione artistica 3D low-poly
Un alpeggio nella nebbia dell'alba: pochi colori, lana chiara su prati spenti, sagome di larici che si perdono. Le cose del ciglio sono le sole macchie di colore. Il gregge è un corpo solo in nove varianti di testa e di lana: saltello, inchino e giravolta li fa il canvas muovendo, piegando e specchiando lo sprite, con una posa in più per ciascuno. Il lupo è la stessa pecora con una coda che spunta solo mentre sbaglia. La nebbia è una striscia già pronta che scorre, non un effetto calcolato. Ogni gesto ha anche un segno disegnato (arco, V, ricciolo), quindi il campanaccio è solo un di più.

### Modelli 3D

- **Il gregge**: Pecora alta 1, lana a grumi sfaccettati bianco nebbia #ECE8DD, muso e zampe grigio tortora #6B6560, vista di tre quarti da davanti e da un fianco. Quattro pose: passo A, passo B, saltello raccolto, inchino; più una vista da dietro per la giravolta. La capofila ha campanaccio d'ottone #C99A3A e fiocco. Nove teste intercambiabili: ricciolo, occhiali, cuffia (la sorda, con cornetto acustico), corna piccole, frangia, macchia nera, agnello, naso lungo, cappello di paglia. Una posa offesa, di spalle.
- **I lupi**: Stessa sagoma della pecora con tre dettagli da sovrapporre mentre sbagliano: coda ardesia #4A5563, zampa con le unghie, mezzo sorriso coi denti. Lupo svelato: magro, alto 1,2, grigio ardesia, mutande a pois, 2 pose (scoperto, in fuga). Pelle di pecora che vola, in 2 stati. Dodici ritratti nel libro ottenuti da tre musi e quattro accessori.
- **Le cose del ciglio**: Sei oggetti alti da 0,5 a 1,2, saturi e diversi anche di sagoma: genziana azzurra #2F63C9, sasso con muschio #8BAA5A, pozza a specchio, campana su paletto #C99A3A, spaventapasseri con giacca ruggine #A8482E, fungo rosso #C7372F. Cartelli di larice con i quattro segni (arco, V, ricciolo, trattino), versione semplice e con cornice d'ottone. Cancello con la lavagna dei lupi.
- **Il sentiero nella nebbia**: Cinque fondi a moduli ripetibili, larghi 3,6: prato grigio verde #93A58F, torrente con passerella, bosco di larici in silhouette #55645F, pietraia, strada di paese con fontana e bandierine. Staccionata di legno #8A7460. Una striscia di nebbia #CBD3D2 semitrasparente da far scorrere. Chiesetta e piazza per l'arrivo. Versione di lato per l'orizzontale.

**Palette**: «Alpeggio nella nebbia», smorzata e fredda, con pochi colori accesi e piccoli: nebbia #CBD3D2, lana #ECE8DD, prato spento #93A58F, larice lontano #55645F, tortora #6B6560, legno #8A7460, ruggine #A8482E, genziana #2F63C9, rosso fungo #C7372F. L'ardesia #4A5563 è riservata ai lupi e l'ottone #C99A3A alle usanze.

## Ha Visto Te

**Genere**: Insegnare con l'esempio a un ospite che generalizza: rompicapo di malintesi utili · **id**: `ha-visto-te` · **prefisso**: `ummo` · **modelli**: [modelli-3d/ha-visto-te](modelli-3d/ha-visto-te/)

![Scena di Ha Visto Te](modelli-3d/ha-visto-te/scena.png)

### Gancio
Nel salotto di zia Ottavia è atterrato Ummo, mezzo uovo e mezzo sofà, educatissimo. Ti guarda annaffiare il ficus, che è verde, e si illumina: ha capito. La sera annaffia il cactus. Annaffia la poltrona verde. Annaffia la zia, che ha la vestaglia verde. Non sbaglia, generalizza. Tu hai tre gesti al giorno, lui ne ha quanti ne vuole.

Nella raccolta «Bravo, Bit!» premia e rimprovera mosse fatte a caso, qui non ci sono premi e conta quale somiglianza si legge in un esempio; «Il Premio Sbagliato» fa scrivere i punteggi a un robot; «La Domanda Giusta» e «Confine di Decisione» sono esercizi con figure astratte. Fra le idee «Lo Specchio Storto» prepara esempi per riconoscere le mele e «Preso in Parola» lavora sulle richieste a parole. Fra le trenta schede «Toc Toc, Sei Sveglio?» costruisce una lingua fra due: qui non si comunica niente, si fa, e l'altro imita a modo suo. In nessuno **il malinteso è l'attrezzo più potente**.

### Come si gioca (verticale, un pollice)
Il salotto è una griglia di **sedici posti**, quattro per quattro. In basso c'è la mensola con gli attrezzi, tre il primo giorno e cinque dal quarto. Non c'è orologio.
- **Trascina un attrezzo su una cosa** e fai il gesto. L'attrezzo resta disegnato sopra il dito. Si può anche toccare l'attrezzo e poi la cosa.
- **Prima di alzare il dito si vede già che cosa capirebbe**: sopra la testa di Ummo compare la regola, come figurine («annaffiare ciò che è verde»), e nel salotto si accendono tutte le cose a cui la applicherebbe stasera. Se non ti piace, riporti l'attrezzo sulla mensola.
- **Tocca Ummo**: chiude gli occhi per il gesto dopo, che così lo fai tu e basta.
- **Tocca un'idea** e le metti il berretto da notte: per quella sera dorme. Una sola per sera, e il giorno dopo si risveglia.
- I gesti sono tre al massimo, non per forza. Quando vuoi tocchi **la finestra della sera** e Ummo fa il suo giro.
- **In orizzontale** la griglia sta al centro, attrezzi a sinistra, Ummo e le sue idee a destra. **Tastiera**: frecce, Invio, da 1 a 5 per gli attrezzi.
- **Prima partita**: lezione di circa 35 secondi con tre cose: fai un gesto, guarda la regola che nasce e Ummo che la mette subito in pratica, dai un secondo esempio e guardala cambiare. Il berretto da notte si presenta da solo la prima volta che un'idea vecchia farebbe danni.

### Le regole che contano
- **Ogni cosa ha tre tratti che si vedono**: il colore (blu, giallo, rosso, verde), la forma (tonda, lunga, quadrata), la pelle (morbida, dura, pelosa). Sono trentasei tipi in tutto.
- **Ogni cosa ha una voglia**, in una nuvoletta: sete, freddo, sgonfia, sbiadita, impolverata. Qualcuna ne ha due. Quando non ha più voglie è contenta e va sulla mensola in alto, liberando il posto.
- **Cinque attrezzi.** Ognuno leva una voglia e **cambia un tratto**, sempre allo stesso modo: l'annaffiatoio leva la sete e fa diventare **blu**; la coperta leva il freddo e fa diventare **morbido**; la pompa leva lo sgonfio e fa diventare **tondo**; il pennello leva lo sbiadito e fa diventare **giallo**; la cera leva la polvere e fa diventare **duro**. La cosa trattata cambia davvero aspetto.
- **Un esempio solo**: Ummo bada al tratto che gli sta a cuore. Ogni Ummo ha il suo, colore, forma o pelle, e si vede dagli occhiali che porta.
- **Due esempi dello stesso attrezzo**: bada a **quello che le due cose hanno in comune**. Una zucca gialla e un cuscino rosso sono tondi tutti e due, e l'idea diventa «tondo». Se in comune hanno due tratti, valgono tutti e due insieme. Se non hanno niente, conta solo l'ultimo. Di ogni attrezzo ricorda gli ultimi due esempi, che restano in vista.
- **La sera Ummo applica tutte le idee, una per attrezzo, nell'ordine in cui le hai rinfrescate.** È qui che nascono le catene: annaffia chi è verde, tutti diventano blu, e poi copre chi è blu. Le idee **restano** anche il giorno dopo, finché non le cambi.
- **I malintesi.** Un gesto fatto a chi non ne aveva voglia cambia lo stesso il tratto, e zia Ottavia perde un punto di pazienza su ottanta. Anche la zia e il gatto occupano due posti: toccati senza voglia ne costano tre. Finita la pazienza, Ummo torna a casa prima.
- **Si vede prima come va a finire.** Accanto a ogni idea c'è quanti ne farà contenti e quanti no, contando anche i cambi fatti dalle idee precedenti. È esattamente quello che succederà.

### Ciclo di una partita (circa 4-5 minuti, a turni)
Sei giorni da tre gesti. Ogni mattina arrivano due gruppi di tre o quattro cose, e **quelle dello stesso gruppo hanno quasi sempre un tratto in comune** («oggi chi ha sete è peloso») più qualche eccezione: la prima domanda del giorno è che cosa li unisce. La sera dura da 4 a 8 secondi, una cosa per volta ma svelta, e un tocco la accelera. Il sesto è il **giorno dei saluti**: arrivano quattro gruppi, molte cose hanno due voglie, e la sera Ummo fa **il giro due volte**, con tutte le idee costruite nei giorni prima. Nulla scorre da solo: si lascia in qualunque momento.

### Punteggio
- Cosa accontentata da te: 5.
- Cose accontentate da Ummo **con la stessa idea nello stesso giro**: 4, 32, 108, 256, 500, 864 punti per una, due, tre, quattro, cinque, sei. Una buona idea vale molto più di tante piccole.
- Con un prototipo senza grafica, zia e gatto compresi e occhi chiusi esclusi, a Normale si hanno circa 1.850 punti per chi guarda soltanto le cose che si accendono adesso e non le catene, 3.700 per un medio che legge il conto accanto alle idee, 4.900 per un bravo che prepara due gesti insieme. L'ultima sera vale due o tre volte le altre. Trofei di partenza: 1.300, 3.200 e 4.800.
- Record in `ummo-best-<difficoltà>`.

### Difficoltà
- **Facile**: tre attrezzi fino al terzo giorno e quattro dopo, pazienza 110, conteggio completo delle catene. Con questa pazienza finiscono la settimana nove su dieci.
- **Normale**: i valori scritti sopra. Finiscono circa otto medi su dieci; i bravi rischiano di più e finiscono sette volte su dieci.
- **Difficile**: pazienza 60, più eccezioni nei gruppi; si accendono le cose che ogni idea toccherebbe adesso, ma le catene fra un'idea e l'altra le calcoli tu. Finiscono sei medi su dieci.

Fare gesti a caso rende circa 650 punti e fa finire la pazienza quasi sempre. Accontentare ogni volta una cosa qualunque, senza pensare a Ummo, ne rende 700; usare sempre l'attrezzo più richiesto sulla prima cosa che capita, 360.

### Progressione e imprese
Il record riparte sempre da un Ummo che non sa niente. Resta salvato il **Quaderno dei Malintesi**, 36 pagine: una per tipo di cosa, con la scena più buffa in cui è finita. In più quattordici catene da scoprire, con un titolo e un indizio («Come si fa un sole?»: pompa e poi pennello). Gli Ummo ospitati mandano cartoline e lasciano un oggetto sulla credenza, da guardare. Dopo tre partite si apre la settimana del giorno, fuori dal record.

Imprese: «Basta un esempio» (sei cose contente con una sola idea nata da un esempio solo), «Tutti a posto» (salotto vuoto alla fine di una sera, zia e gatto a parte), «Scusi, zia» (accontentare la zia con un malinteso: una voglia sua risolta da un'idea nata per qualcos'altro).

### Perché diverte
Il primo malinteso arriva al primo gesto ed è logico, quindi fa ridere davvero. Poi si passa dal correggerlo allo sfruttarlo. Il piacere più grande è la sera: hai fatto tre cose piccole, e guardi qualcun altro rimettere a posto mezza casa credendo di imitarti. E anche quando va male, si vede benissimo il perché.

### Perché è unico
Insegni soltanto con l'esempio, a qualcuno che decide da sé che cosa c'era di importante. Ci sono giochi da tavolo in cui si indovina una regola guardando esempi, e giochi con una grande creatura che osserva il giocatore e va premiata o punita; lì però il malinteso è un difetto da correggere. Qui la regola la fai nascere tu scegliendo **quali due cose mostrare**, la vedi scritta, e il mondo cambia tratti mentre la regola viene applicata. È programmazione vera, senza una riga da scrivere.

### Che cosa resta da scoprire
- **Partita 1**: che Ummo allarga, che il secondo esempio cambia l'idea, e che le idee restano anche domani.
- **Partita 5**: i tre caratteri di Ummo. Con quello che bada alla forma, lo stesso gesto fa nascere un'altra idea. Si impara a scegliere i due esempi per quello che hanno in comune, non per la voglia che hanno, e a mettere a dormire l'idea giusta.
- **Partita 20**: le catene. Ogni attrezzo fabbrica il tratto che serve a un altro. L'ordine in cui le idee vengono eseguite, 120 con cinque attrezzi, decide se funziona. Per ogni attrezzo le idee possibili sono **79**, fra un tratto, due e tre. Si sciupa un gesto per rinfrescare un'idea e metterla in fondo alla fila.
- **Partita 50**: la settimana progettata dal primo giorno per il doppio giro: idee che al primo passaggio preparano e al secondo raccolgono; le quattordici catene del quaderno; la sera in cui il salotto resta vuoto. In cinquanta settimane di prova, su trecento sere, le idee in testa a Ummo e il loro ordine non si sono quasi mai ripetuti.

### Direzione artistica 3D low-poly
Un salotto anni Settanta visto dall'alto a tre quarti, arancio e avocado, moquette e legno laccato, tutto tondo agli angoli. Le cose sono diciotto sagome, sei per forma, rese in grigio chiaro e **colorate dal canvas** una volta sola. La pelle è uno strato sopra (lucido, lana, pelo). Ogni sagoma ha anche la versione gonfia, per la pompa: trentasei sprite piccoli coprono tutto. I colori hanno anche un segno sulla cosa (goccia, sole, cuore, foglia), così si gioca senza distinguerli. Ummo ha cinque pose e cammina con un saltello del canvas.

### Modelli 3D

- **Ummo**: Corpo a uovo imbottito alto 1,3, velluto viola malva #8E5C9E con bottoni da divano, quattro zampette tornite di legno, un occhio solo enorme, due braccia molli. Cinque pose: guarda, capisce (pancia illuminata crema), porta un attrezzo, fiero, saluta con la valigetta. Occhi chiusi come ritaglio. Tre occhiali da sovrapporre: a spicchi colorati (colore), a triangolo e cerchio (forma), di pelo (pelle). Berrettino da notte da mettere alle idee.
- **Le cose del salotto**: Diciotto sagome in grigio chiaro #D9D9D9 da tingere, alte da 0,5 a 0,9. Tonde: zucca, cuscino, mappamondo, teiera, pouf, gomitolo. Lunghe: ficus, lampada a stelo, salsicciotto paraspifferi, ombrello, chitarra, orologio a pendolo. Quadrate: radio, televisore a valvole, valigia, libro, tostapane, poltroncina. Ognuna normale e gonfia come un palloncino. Tre strati di pelle (riflesso lucido, maglia, pelo). Due occhietti e tre bocche da sovrapporre.
- **Attrezzi, zia e gatto**: Cinque attrezzi larghi 0,7: annaffiatoio blu #2F7FB8, coperta a quadri, pompa da bicicletta, pennello con barattolo giallo #F2C230, scatola di cera. Ognuno con la sua nuvoletta di voglia. Zia Ottavia seduta con vestaglia e bigodini, un corpo solo da tingere e quattro teste (serena, perplessa, offesa, commossa). Gatto lungo steso, 2 pose. Cartellini delle idee con due caselle per gli esempi.
- **Il salotto**: Pavimento di moquette arancio bruciato #C8612B a cerchi larghi, largo 4 e profondo 4, con sedici tondini crema come posti. Parete con pannelli di legno #7A4A2B e carta a onde senape #D79A2B. Mensola dei contenti in alto, credenza laccata avocado #7C8B3A per i ricordi, mensola degli attrezzi in basso. Finestra in tre luci: mattina, sera, notte con l'astronave parcheggiata. Versione larga per l'orizzontale.

**Palette**: «Salotto del '74», satura, calda e vellutata: arancio moquette #C8612B, senape #D79A2B, avocado #7C8B3A, legno laccato #7A4A2B, crema #F4E3C1, bruno televisore #3D2A20. I quattro colori-tratto sono blu #2F7FB8, giallo #F2C230, rosso #D93A32 e verde #3F9B57. Il malva #8E5C9E è riservato a Ummo e alle sue idee.

## Le seste cinque, già diventate giochi

Questa volta la richiesta era qualcosa di unico, in cui venga voglia di passare del tempo. Quindi niente mestieri buffi con i clienti in fila e novanta secondi: ogni gioco ha al centro una regola mai vista e qualcosa da scoprire anche dopo molte partite. Anche queste cinque sono giochi della raccolta. Restano le schede di progetto, con le regole aggiornate a come funzionano davvero, e i modelli 3D.

![Le seste cinque scene e i modelli](modelli-3d/anteprima-6.jpg)

- ✅ **Prurito!** ([fatto](games/prurito/)): Non sei una persona, sei un prurito: dove ti fermi arriva una mano, e se quella mano regge una torta arriva la torta.
- ✅ **Tutto Cade sul Pancione** ([fatto](games/tutto-cade-sul-pancione/)): In un cielo senza sotto tutto cade verso l'animale più pesante, e tu lanci biscotti agli altri per decidere da che parte cadrà il mondo.
- ✅ **Sotto il Pollice** ([fatto](games/sotto-il-pollice/)): Su un davanzale immobile il tempo passa soltanto dove tieni premuto il dito, che però ti nasconde quello che sta succedendo.
- ✅ **Toc Toc, Sei Sveglio?** ([fatto](games/toc-toc-sei-sveglio/)): Sei un pulcino chiuso nell'uovo e avvisi il fratello nell'uovo accanto con colpetti che significano solo quello che decidete voi due, mentre un serpente ascolta e prova a capirli.
- ✅ **I Buchi non si Tappano** ([fatto](games/i-buchi-non-si-tappano/)): Su questa nave un buco è un oggetto: lo stacchi dallo scafo col dito e devi per forza metterlo da qualche altra parte, dove prima ti farà un regalo e poi ti presenterà il conto.

## Prurito!

**✅ È diventato un gioco:** [games/prurito](games/prurito/) (scheda Telefonino della Sala Giochi).

**Genere**: Commedia a catena: sei un prurito, e muovi la gente impettita facendola grattare · **id**: `prurito` · **prefisso**: `prurito` · **modelli**: [modelli-3d/prurito](modelli-3d/prurito/)

![Scena di Prurito!](modelli-3d/prurito/scena.png)

### Gancio
Non sei una persona: sei un prurito. Vivi sulla pelle di gente impettita, durante cerimonie dove è vietato muoversi. Non puoi toccare niente, ma dove ti fermi arriva una mano. Se quella mano regge una tromba, arriva la tromba. Il generale si gratta il fianco, la brocca finisce addosso alla contessa, la contessa starnutisce e la sua torta parte verso il vescovo. Tu, intanto, sei già sul naso di un altro.

Nella raccolta «Domatore di Pulci» è un salto a carica fra tamburi; ne «Il Fantasma Timido» possiedi oggetti di casa per mandare via gli scocciatori; «Il Gran Crollo» dispone una fila di tessere e la fa cadere; «Notte dei Fuochi» fa scoppiare razzi a catena; «Coda di Mucca» schiaccia mosche. In «Buonanotte, Bosco» e «I Calzini Spaiati» grattare e solleticare sono coccole. Fra le venticinque schede «Etciù, Zenzero!» usa lo starnuto per volare e «Il Gatto in Grembo» allunga un braccio, ma tuo. In nessuno **comandi un corpo soltanto dandogli prurito**, e nessuno ha per attrezzo quello che ti dà la caccia.

### Come si gioca (verticale, un pollice)
Sei invitati in fila, spalla contro spalla, visti di fronte e grandi: lo schermo ne mostra tre alla volta e segue il prurito, o la catena quando lui è fermo al sicuro, mentre una striscia in alto li mostra tutti e sei con quello che hanno in mano. C'è **un gesto solo**.
- **Trascina** in qualunque punto dello schermo e il prurito corre di altrettanto sui corpi, da uno all'altro. Il dito può stare sempre in basso: non copre mai niente.
- **Fermati su un punto solleticoso** e un cerchietto si riempie in otto decimi di secondo. Ognuno ne ha tre, segnati da una fossetta: **fianco sinistro**, **fianco destro**, **naso**. La fossetta tira un poco il prurito quando ci passa vicino, così non serve la mira. Tutto il resto della pelle è un posto dove riposare: lì non succede niente.
- **Scappa** prima che la mano arrivi. Il braccio parte appena il cerchietto è pieno e a Normale ci mette otto decimi; la sua strada è tratteggiata, ed è proprio quella che farà. Ci si salva da qualunque parte; se lo slancio finisce su un'altra fossetta della stessa persona, o di chi ha le mani vuote, quella per un attimo non chiama nessuna mano.
- **Dove va l'oggetto**: fianco destro, addosso al vicino di destra; fianco sinistro, al vicino di sinistra; naso, in faccia a lui stesso, che poi reagisce come chiunque altro: di solito l'oggetto prosegue **dalla parte dove sta guardando**, se è sporco finisce **alle sue spalle**. Chi ha le mani vuote si gratta e basta.
- **In orizzontale** si vedono tutti e sei e la striscia non serve; i due versi danno gli stessi punti. **Tastiera**: frecce per correre da un punto all'altro.
- **Prima partita**: lezione di circa 20 secondi (al massimo 40, per chi sbaglia sempre) con tre cose: fermati su un naso, scappa, fai arrivare una torta al vicino.

### Le regole che contano
Chi viene colpito reagisce sempre allo stesso modo, secondo **che cosa** l'ha colpito. Le famiglie sono quattro, e il colore dell'oggetto le dice da lontano.
- **Bagnato** (brocca, calice, vaso di fiori): starnutisce **in avanti**, e il colpo prosegue nello stesso verso.
- **Sporco** (torta, calamaio, budino): si arrabbia e se la prende con quello **dietro**: il colpo torna indietro.
- **Spavento** (tromba, petardo): salta, e il colpo **scavalca** il vicino e arriva a quello dopo.
- **Solletico** (ventaglio, piumino): ride a gomiti larghi e colpisce **da tutte e due le parti**; l'oggetto vola nel verso in cui correva la catena, dall'altra parte arriva solo la gomitata.

Chi è colpito lancia l'oggetto che aveva in mano e si tiene quello che gli è arrivato, poi si gira offeso verso chi l'ha colpito. Gli oggetti quindi non si moltiplicano e non spariscono, se non quando escono dai capi della fila: chi comincia una catena resta a mani vuote, e dopo ogni catena la fila è una situazione nuova. La catena si ferma su chi ha le mani vuote, su chi in quella catena ha già reagito e ai capi della fila. Niente è a caso: guardando la striscia si può prevedere tutto. A Facile il gioco disegna l'intera catena, già quando ci si avvicina, a Normale i primi due passaggi, a Difficile solo il primo.

**L'incrocio.** Chi ha appena reagito resta **scosso** per un secondo, con le stelline attorno alla testa. Se in quel momento lo raggiunge l'oggetto di una catena **diversa**, dalla parte opposta alla prima, le due si allacciano: lui reagisce di nuovo, e da lì in poi **i passaggi si contano insieme**. Tre di qua e tre di là, e il prossimo è il settimo. Una catena può allacciarsi una volta sola. Mentre una catena corre si può già farne partire un'altra, quindi conta sapere *dove* passerà e *quando*. Non viene insegnato: a un giocatore medio simulato succede per caso una o due volte a partita, il gioco ferma l'immagine per un attimo, e da allora lo si cerca. È la bravura che non finisce mai.

**Per un pelo**: scappare nell'ultimo decimo di secondo fa partire la catena come se avesse già un passaggio alle spalle. Non regala punti da solo: serve a chi ha preparato una catena lunga.

**Essere grattati** rimpicciolisce il prurito: a Normale alla quarta volta sparisce. A ogni atto nuovo ricresce di una misura, cioè recupera una vita.

### Ciclo di una partita (circa 3 minuti e 20)
Tre atti di una stessa cerimonia, da 60 secondi l'uno: arrivano gli ospiti, il discorso, la fotografia. A ogni atto cambiano posto e oggetti; quattro invitati su sei hanno le mani piene (cinque all'incoronazione). Quando le mani vuote sono troppe, o non resta nessuna catena da due, un valletto porta un oggetto: a chi e che cosa lo dice prima, e a nessun altro lo dà. Arriva anche quando per tre secondi e mezzo non si gratta nessuno. Le catene durano da mezzo secondo a sei o sette. Alla fine esce il giornale: la prima pagina racconta la catena più lunga, con i nomi e gli oggetti veri e la foto della fila com'è rimasta. La pausa conserva tutto.

Le cerimonie sono cinque, a sorte e mai due volte di fila la stessa: ritratto di famiglia, asta, concerto, parata, incoronazione. Ognuna ha una regola sua, scritta sempre in alto: al ritratto chi si sporca viene rimesso in posa, scambiandolo col vicino che guarda; all'asta chi si gratta il fianco dalla parte del banco **compra** il pezzo esposto, che entra in scena; al concerto lo spavento colpisce due persone, la seconda e la terza; alla parata quello che esce da un capo della fila rientra dall'altro; all'incoronazione c'è un re: i suoi vicini si inchinano e i colpi li scavalcano, e se il re viene colpito la corona parte insieme al suo oggetto e incorona chi se la prende addosso. La prima cerimonia di chi comincia è sempre il ritratto, le altre si aprono una alla volta, e nelle prime tre partite gli oggetti sono di due e poi di tre famiglie sole, con una catena da quattro pronta all'inizio di ogni atto e cinque mani piene nella prima.

### Punteggio
- I passaggi di una catena valgono 5, 5, 15, 50 e 100 punti, e 200 ciascuno dal sesto in poi: una catena da quattro fa 75, una da sei 375, un incrocio può andare molto oltre. L'oggetto in faccia a sé stessi vale 5 e non conta come passaggio.
- La stessa persona colpita dallo stesso oggetto nello stesso atto vale il 40% la seconda volta e niente dalla terza: non fa più ridere.
- Atto senza farsi grattare, con almeno cinque catene da due o più: +100.
- Con il bot del gioco vero, a Normale uno scarso fa circa 1.000 punti, un medio 2.650, un bravo 5.150, uno che cerca sempre l'incrocio 7.600, con 35-100 grattate a partita. Chi sceglie solo la catena migliore subito, senza pensare alla mossa dopo, si ferma a 4.150. Trofei: 900, 2.600 e 4.500.
- La cerimonia conta: a chi gioca bene parata e asta rendono di più, concerto e incoronazione meno, con 1.400-1.700 punti fra la più ricca e la più avara. I trofei sono uguali per tutte.
- Record in `prurito-best-<difficoltà>`.

### Difficoltà
- **Facile**: cinque vite, mano più lenta di un quarto di secondo, catena disegnata per intero. Nella simulazione finiscono quasi tutti.
- **Normale**: i valori scritti sopra. Finiscono più di quattro scarsi su cinque e quasi tutti gli altri.
- **Difficile**: tre vite, mano un poco più svelta, due invitati coi guanti lunghi, che grattano più largo: bisogna scappare più lontano. Lo scarso finisce due volte su cinque, il medio quasi quattro su cinque, il bravo sempre.

Grattare sempre lo stesso fianco della stessa persona rende meno di un ventesimo di un giocatore medio, e non si arriva quasi mai in fondo; grattare solo nasi da un decimo a poco più di un quarto; un oggetto a caso, scappando bene, poco meno della metà. Chi non si ferma mai non fa punti.

### Progressione e imprese
Resta salvato il **Giornale dei Fattacci**, 42 caselle: dieci oggetti per tre punti del corpo, più dodici catene speciali di cui si leggono solo un titolo misterioso («Il vescovo ha vinto l'asta?») e un indizio. C'è poi **La Stagione**, un percorso di dieci cerimonie da due atti con punteggio a parte, in cui gli ospiti ricordano: chi si è preso la torta torna con l'impermeabile, e il bagnato e lo sporco gli scivolano addosso; chi è stato incolpato si mette lontano dal rivale; chi all'asta ha comprato la giraffa se la porta dietro per sempre: non ha fossette e non tiene niente, ma rilancia quello che le arriva. Nella partita da record gli ospiti vengono sempre dallo stesso mazzo e non ricordano niente. La Stagione si lascia e si riprende fra una cerimonia e l'altra. C'è anche la **cerimonia del giorno**, uguale per tutti: si può rifare a memoria, quindi ha un punteggio suo e non vale per record e imprese.

Imprese: «Chi è stato?» (una cerimonia intera senza farsi grattare, con almeno quindici catene da due o più), «Tutti quanti» (una catena da almeno otto passaggi che tocca tutti e sei gli invitati), «Viva il re!» (far incoronare il paggetto con una catena da almeno quattro passaggi).

### Perché diverte
Nei primi dieci secondi ti fermi sul naso di una guardia e lei si suona la tromba in faccia. Poi capisci che la mano non è una minaccia, è il tuo telecomando: la chiami apposta, la guardi arrivare e te ne vai all'ultimo. La risata viene dal contrasto fra la solennità della scena e quello che combini, e la soddisfazione dal vedere una catena da cinque andare proprio come l'avevi pensata.

### Perché è unico
Quello che ti dà la caccia è l'unico strumento che hai, e gli arti li muovi senza toccarli mai. Esistono giochi con corpi goffi, dove però gli arti si comandano uno per uno, e giochi in cui un insetto cerca di non farsi schiacciare, dove la mano è solo un pericolo. Qui la mano la vuoi, e sotto la farsa c'è un piccolo sistema esatto: quattro reazioni che si leggono in anticipo, come una partita a scacchi giocata con le torte.

### Che cosa resta da scoprire
- **Partita 1**: che la mano porta l'oggetto con sé, e due o tre reazioni.
- **Partita 5**: tutte e quattro le famiglie, la prima catena preparata guardando la striscia in alto, e il primo incrocio, avvenuto per sbaglio.
- **Partita 20**: si gioca su due mosse. Dopo una catena gli oggetti sono passati di mano, quindi una piccola prepara una grande. Contato su millecinquecento file a sorte, una catena da quattro c'è subito in 26 file su cento, ma dopo una grattata di preparazione in 58, e quella da cinque passa da 4 a 16. Si manda il piumino al centro perché da lì colpisca due lati, si usa lo sporco come sponda per tornare su chi non ha ancora reagito, si scavalca con la tromba chi ha le mani vuote, si colpisce qualcuno solo per farlo voltare. Quattro famiglie su quattro mani piene in sei posti fanno 3.840 file di partenza, per cinque cerimonie con regole loro.
- **Partita 50**: gli incroci voluti, con la seconda catena fatta partire mentre la prima corre ancora; le dodici catene speciali del giornale, che vogliono una persona precisa in un momento preciso; e La Stagione, dove alla decima cerimonia la lista degli invitati, i rancori e gli animali comprati all'asta raccontano una storia che è successa solo a te.

### Direzione artistica 3D low-poly
Un gala rococò color cipria e pistacchio, simmetrico e serissimo: più la scena è composta, più il disastro fa ridere. Il prurito è l'unica cosa rossa sullo schermo. Gli invitati sono **pupazzi a pezzi**: testa, busto, braccio, avambraccio, gambe, ruotati dal canvas attorno alle giunture come marionette, quindi nessuna sequenza di pose; cambiano solo tre facce, e la testa si specchia per guardare dall'altra parte. Gli schizzi e le macchie sono piccoli sprite che restano addosso fino alla fine dell'atto; le stelline di chi è scosso le disegna il canvas. Tutto si capisce a volume spento: ogni reazione ha il suo gesto e il suo colore.

### Modelli 3D

- **Il prurito e i corpi**: Prurito: batuffolo a stella rosso #E5262B grande 0,35, con occhi furbi, in 4 misure e 3 facce (corre, aspetta, spaventato). Corpo base da marionetta alto 3, tagliato in pezzi con le giunture tonde: testa, busto, braccio, avambraccio con mano, gambe unite; la mano ha 2 pose (regge, gratta) ed è comune a tutti, tinta dal canvas. Fossette dei punti solleticosi, braccio tratteggiato e stelline di chi è scosso sono disegnati dal canvas.
- **Gli invitati**: Dieci vestiti sul corpo base, ognuno con testa di tre quarti specchiabile in 3 facce (impettito, colpito, furioso o ridente): generale con medaglie e baffi #5D6B8A, contessa in rosa cipria #EBC1C0 con parrucca alta, vescovo lilla #B9A3CF, soprano verde menta, marchese magro in oro #C9A24A, sposa avorio, direttrice d'orchestra in nero prugna #43304A, guardia con colbacco, bambino paggetto alto 2, zia con il cagnolino nella borsa. Più la giraffa del marchese, collo separato lungo 3, e un impermeabile da sovrapporre, per La Stagione. Colori sempre chiari, così il rosso del prurito si vede.
- **Gli oggetti da mano**: Dieci oggetti alti da 0,6 a 1, colore per famiglia. Bagnato, azzurro #4FA9D8: brocca, calice, vaso di fiori. Sporco, marrone cacao #7B4A32: torta a due piani, calamaio, budino tremolante. Spavento, giallo #F3C22F: tromba, petardo con miccia. Solletico, fucsia chiaro #E77FC0: ventaglio di piume, piumino. Per ogni famiglia uno schizzo da lasciare addosso (gocce, macchia, stelline, piume). Corona, paletta d'asta e vassoio del valletto a parte.
- **La sala e le cerimonie**: Un salone unico a fascia orizzontale ripetibile: parete pistacchio #CFE0C6 con pannelli e stucchi avorio, zoccolo cipria, pavimento a rombi pallidi, poco contrasto e niente rosso. Cinque pezzi grandi che cambiano la cerimonia: cornice da ritratto con macchina fotografica a soffietto, banco del banditore, pedana con leggii, arco di bandierine, trono con baldacchino. Valletto di spalle in 2 pose. Prima pagina del giornale su carta #F4EBDA con cornice per la foto.

**Palette**: «Gala in rococò», chiara, incipriata e compassata: pistacchio #CFE0C6, rosa cipria #EBC1C0, avorio stucco #F8F1E4, lilla #B9A3CF, azzurro polvere #5D6B8A, oro spento #C9A24A, prugna #43304A, carta di giornale #F4EBDA. Le famiglie degli oggetti hanno azzurro acqua #4FA9D8, cacao #7B4A32, giallo squillo #F3C22F e fucsia chiaro #E77FC0. Il rosso #E5262B è riservato al prurito.

## Tutto Cade sul Pancione

**✅ È diventato un gioco:** [games/tutto-cade-sul-pancione](games/tutto-cade-sul-pancione/) (scheda Telefonino della Sala Giochi).

**Genere**: Volo e vertigine: il «giù» è l'animale più pesante, e cambia quando dai da mangiare a un altro · **id**: `tutto-cade-sul-pancione` · **prefisso**: `pancione` · **modelli**: [modelli-3d/tutto-cade-sul-pancione](modelli-3d/tutto-cade-sul-pancione/)

![Scena di Tutto Cade sul Pancione](modelli-3d/tutto-cade-sul-pancione/scena.png)

### Gancio
Nel cielo della Gran Merenda non c'è un sotto. Tutto quello che non è attaccato, tu, le ghiande, l'acqua, le sedie, cade verso l'animale più pesante. Adesso è l'orsa, e il giù è l'orsa. Ma tu sei un ghiro con le guance piene di biscotti: ne lanci due al tricheco, la sua pancia raggiunge quella dell'orsa, e il mondo intero si stacca e comincia a cadere dall'altra parte, te compreso.

Nella raccolta «Fionda Cosmica» lancia una sonda che pianeti fissi fanno curvare, «Raggio Traente» e «Allunaggio» hanno un peso costante da contrastare col motore, «Fusione Cosmica» fa cadere e fondere pianeti in un recipiente, «Calamita Matta» attira palline verso il dito. «Buca Golosa» e «Pesce Vorace» fanno crescere te mangiando gli altri. Fra le venticinque schede «Tieni l'Ombrello!» plana e scende sempre in basso, «Etciù, Zenzero!» vola a rinculo in un vicolo, «Il Gatto in Grembo» ha solo una pancia. In nessuno **dar da mangiare a qualcuno cambia la direzione in cui cade il mondo**.

### Come si gioca (verticale, un pollice)
Il cielo sta tutto in una schermata, senza telecamera che si muove, e occupa i due terzi alti: cinque animali su cuscini di nuvola lungo i bordi, la **tana** in un ceppo che gira lenta al centro. Ogni animale porta scritto sulla pancia il suo **peso**, e la pancia è grande davvero quanto il numero. Una scia di stelline punta sempre verso chi è il giù (a Difficile no), e accanto all'animale col cuscino acceso c'è scritto quanti biscotti gli mancano per prendersi il posto. I gesti sono due.
- **Trascina: guidi il ghiro.** In qualunque punto dello schermo: lui plana da quella parte con la coda, di quanto si sposta il dito. Il pollice resta comodo nel terzo basso, dove non c'è mai un animale.
- **Tocca: lanci un biscotto**, +1 di peso a chi lo riceve. Arriva in un quarto di secondo e si può lanciare anche cadendo. Se tocchi un animale va a lui. Se tocchi altrove va all'animale con il **cuscino acceso**, il più vicino a diventare il giù, tenendo conto anche di dove stai guidando: così non serve mai allungare il pollice fino in alto.
- Un tocco è un tocco finché il dito si sposta meno di 11 punti e, su un animale o da seduti, si alza entro 45 centesimi di secondo. Cadendo, nel vuoto, entro un quarto di secondo, e se il dito ha continuato a spostarsi per più di un decimo bastano 3 punti: è una piccola correzione. Tutto il resto è guida.
- **In orizzontale** è lo stesso cielo girato su un fianco, con le stesse distanze. **Tastiera**: frecce per planare, Spazio per il cuscino acceso, tasti da 1 a 5 per scegliere, a posto fisso (1 e 2 in alto, 3 in mezzo, 4 e 5 in basso); mentre si lancia le frecce riposano sei decimi, come il dito. I due versi, e dito e tasti, danno quasi gli stessi punti.
- **Prima partita**: lezione di meno di mezzo minuto con tre cose: guida la caduta, tocca il tricheco e guarda il mondo ribaltarsi, passa dalla tana. Chi dà il biscotto all'orsa, che è già il giù, se lo vede rifiutare e legge perché.

### Le regole che contano
- **Il giù è una classifica**, e conta solo il primo. **A parità vince chi ha appena mangiato**: basta quindi raggiungere il primo, non superarlo. Quando al cuscino acceso basta un solo biscotto per prendersi il giù, una scia tratteggiata punta già verso di lui: mostra proprio dove cadrai se glielo dai. **Chi smette di essere il giù fa un ruttino**, perde fino a 3 pesi ed è sazio fino al ribaltamento dopo: fare la spola fra due non funziona.
- **Il cielo fermo.** Se invece due restano primi alla pari perché qualcuno ha digerito, il giù non c'è: tutto resta sospeso, non piove più niente e tu nuoti piano. Un biscotto a uno dei due rimette in moto il mondo; da solo riparte quando uno dei due digerisce ancora.
- **Quello che cade si ammucchia, e poi si perde.** Ghiande e ricci che arrivano su una pancia ci restano appoggiati. Dopo 2 secondi una ghianda diventa **dorata** e vale dieci volte tanto; dopo 9 (7 con la pioggia) tutto il mucchio scivola via per sempre, e un cerchio attorno alla pancia dice quanto manca. Lì non si possono prendere: solo al volo. Ma se il giù cambia prima, **tutto il mucchio si stacca insieme** ed è una valanga che attraversa il cielo. Ribaltare spesso dà poche ghiande alla volta; aspettare ne dà quindici in fila, con i ricci in mezzo, e aspettare troppo non dà niente. È la scelta che si fa ogni pochi secondi, e la si vede crescere sulla pancia.
- **Si digerisce.** Un animale da 9 perde un punto ogni 7 secondi; **chi pesa di più digerisce più in fretta**, e sopra 12 ancora di più: a 18 ci mette poco più di un quarto, così due animali ingrassati per sbaglio non si tengono il giù per mezza notte. Mentre gli arriva un biscotto la digestione aspetta: se ne manca uno, ne basta uno. Sotto 7 non si scende, il giù si ferma a 10, e oltre 20 non si sale. Chi ha appena mangiato ricomincia il conto da capo, così il giù non scappa mai subito dopo un biscotto. Quando sta per cambiare da solo, quattro punte bianche lo dicono almeno un secondo prima.
- **Il moltiplicatore.** Parte da 1 e **ogni ribaltamento che provochi mentre sei in aria lo alza di uno, fino a 5**; lo starnuto dell'elefantina conta solo se il giù cambia davvero. Vale quello che hai quando entri nella tana. Chi è stato il giù per ultimo ha un'impronta sul cuscino. Atterrare su una pancia lo dimezza; restare più di due secondi a cielo fermo, o essere tu il giù, lo fa calare. Il gioco è tutto qui: non toccare mai terra, spostando la terra.
- **Il peso del ghiro** è il numero di ghiande che porta. Se ne porti più dell'animale più pesante, **il giù sei tu**: ti cadono addosso tutte le ghiande del cielo, e anche tutti i ricci. In quel momento una scia di stelline porta alla tana, che prende da un po' più lontano, così non si resta a girarle attorno. Passare dalla tana scarica le ghiande e segna i punti. Scaricarne **otto o più in una volta** ridà una vita.
- **I ricci di castagna** cadono anche loro verso il giù, quindi si sa da che parte vanno: una corona di punte bianche col bordo scuro e un disco rosso dietro al riccio viola, disegnati sopra a tutto: si leggono su ogni cielo e anche senza distinguere i colori. Un riccio addosso toglie una vita su cinque e fa cadere metà delle ghiande in tasca, che restano lì intorno e si possono riprendere. Posato su una pancia sei al riparo. Al primo riccio di tutti un cartello lo dice prima che faccia male, e quando un mucchio si stacca i ricci partono per ultimi. Sedie, tazze, teiere e ombrelloni passano e basta.
- **I biscotti**: otto al massimo; tornano da soli, uno ogni mezzo secondo quando sei posato e uno ogni due secondi scarsi in volo. Se ne trovano anche in cielo, e la tana ne regala due.

### Ciclo di una partita (circa 3 minuti)
Una notte dura 165 secondi, con la luna che attraversa il cielo e fa da orologio. Non ci sono ondate: piove di continuo, di più negli ultimi venti secondi, e il ritmo lo decidi tu ribaltando. I ricci passano a poco a poco da uno su trenta a uno su quindici. A Normale un medio o un bravo ribaltano il mondo una sessantina di volte, cioè ogni due o tre secondi, e uno scarso la metà. Si cade a 132 punti al secondo: da una pancia all'altra ci vogliono due o tre secondi, abbastanza per decidere. All'alba la tana viene a prenderti e conta anche le ghiande che hai in tasca, così non si perde niente per il momento in cui finisce. La notte si può sospendere quando si vuole: al ritorno tutto resta fermo finché non appoggi il dito.

Le prime otto notti presentano una cosa per volta, con meno animali e meno pioggia. Nelle prime tre, una volta per notte, i cartelli accompagnano una fila in volo fino al ×3 e alla tana, col cuscino acceso sull'animale che dicono, col tempo rallentato e senza punti in regalo. Dalla nona ogni notte pesca **cinque animali su sette** (quattro a Facile) e un cielo su quattro.
- **Orsa**: a 13 si addormenta per 10 secondi, non digerisce e non mangia: finché russa il suo mucchio non scivola. Si sveglia a 10.
- **Oca**: a 11 fa un uovo e torna di colpo a 7. L'uovo, preso al volo, vale come due ghiande dorate.
- **Tricheco**: quando è il giù beve le gocce, +1 ogni due.
- **Colibrì**: +2 a biscotto, ma digerisce in meno di due secondi: un giù lampo.
- **Cammello**: tiene i biscotti nella gobba e ingrassa ogni tre, tutti insieme.
- **Pitone**: ogni 13 secondi ruba due pesi al più grosso, annunciato tre secondi prima da una linguetta.
- **Elefantina**: a 12 starnutisce, scende a 10 e per un secondo e mezzo tutto cade **via** da lei, mucchio compreso.

I cieli: calmo, pioggia (gocce che cadono anche loro), vento di traverso, stelle cadenti (ogni tanto tre ghiande in fila).

### Punteggio
- Ghianda consegnata: 5 punti, 50 se è dorata, per il moltiplicatore che hai quando entri nella tana.
- Uovo dell'oca: 100 per il moltiplicatore, con un tetto a 400.
- Notte finita: 50 per ogni vita rimasta.
- Con il bot del gioco vero, a Normale uno scarso fa circa 4.400 punti, un medio 5.700 e un bravo 8.700; a Difficile 4.300, 5.200 e 7.800. Chi fa soltanto quello che dicono i consigli arriva a circa 6.000. Trofei: 3.500, 6.500 e 9.000.
- La notte che capita conta, e più si gioca bene più si sente: per un bravo la media va da 5.600 a 12.400. Il cielo calmo rende circa il 10% in meno degli altri, la compagnia sposta da un 15% in meno a un quarto in più. I trofei sono uguali per tutte.
- Record in `pancione-best-<difficoltà>`.

### Difficoltà
- **Facile**: quattro animali, caduta lenta, digestione di 9 secondi e mezzo, un riccio su cinquanta che diventa uno su trenta, sei vite. Coi bot finiscono tutti.
- **Normale**: i valori scritti sopra, cinque vite. Coi bot finiscono quasi tutti.
- **Difficile**: caduta svelta, digestione di 6 secondi, un riccio su ventiquattro che diventa uno su dodici, quattro vite, niente scia di stelline. Lo scarso, che rischia poco, arriva in fondo nove volte su dieci, il medio e il bravo otto su dieci.

Le strategie pigre non rendono: chi non lancia mai biscotti fa 200-300 punti, perché a cielo fermo non piove, e chi li tira sempre allo stesso altrettanti; chi li tira a raffica da 1.800 a 2.900. Chi sceglie bene a chi lanciarli ma non guida mai ne fa da 1.500 a 1.800, e quasi 5.000 a Facile, dove i ricci sono pochi. Fare la spola fra due animali, anche con la mano di un bravo, rende da 300 a 2.200. Chi ribalta appena può fa meno della metà di chi aspetta che le ghiande diventino dorate.

### Progressione e imprese
Resta salvato il **Diario del cielo**, 26 pagine: due per ognuno dei sette animali, i quattro cieli e otto fatti che nascono da un incrocio. In più 28 foto dell'alba, una per ogni animale sotto ogni cielo. Gli animali ricordano chi li ha nutriti: dopo 30 biscotti vengono a trovarti nella tana, che si può visitare, e dopo 150 e 450 ti lasciano un regalo. Sono cose da guardare, quindi il record resta giusto. Dopo tre notti si apre la notte del giorno, uguale per tutti: non vale per record, trofei e imprese e non fa avanzare il conto delle notti.

Imprese: «Mai a terra» (dieci ribaltamenti provocati di fila in volo, senza toccare una pancia), «Il giù sono io» (restare il più pesante per cinque secondi senza farsi pungere e poi consegnare almeno 25 ghiande in una volta), «E se cadesse la luna?» (la luna pesa 18: nella stessa notte portare due animali a 20).

### Perché diverte
Il primo ribaltamento arriva dopo un tocco e fa effetto ogni volta: si staccano le cose una dopo l'altra, la pioggia va di traverso, e tu ci navighi in mezzo. Poi si comincia a cadere apposta. Vedi arrivare la pancia dell'orsa con il suo mucchio d'oro, tocchi il colibrì all'ultimo mezzo secondo, la caduta si piega di lato senza fermarsi e quindici ghiande ti corrono dietro. Dopo cinque o sei di queste non stai più cadendo: stai volando.

### Perché è unico
La gravità non è una direzione e non è un pulsante: è una gara fra pance, e basta un biscotto perché vinca un'altra. Ci sono giochi dove ogni pianetino tira chi gli sta vicino e giochi che capovolgono il peso con un tasto: lì la gravità è data. Qui la sposti nutrendo qualcuno, e il tuo stesso bottino può farti diventare il centro del mondo.

### Che cosa resta da scoprire
- **Partita 1**: che il giù si sposta, che si può farlo in volo, e che portare troppe ghiande ti trasforma in un pianeta.
- **Partita 5**: i caratteri di cinque animali e i mucchi. Si smette di nutrire a caso e si tiene un secondo sempre a un biscotto dal primo, pronto come una molla, mentre il mucchio cresce.
- **Partita 20**: il terzo animale. Per far salire il moltiplicatore bisogna averne pronto un altro oltre a quello da cui si viene, e prepararlo mentre si cade. E poi gli incroci: addormentare l'orsa per ammucchiarle addosso una valanga e svuotarla appena si sveglia; usare il colibrì per saltelli brevissimi; far piovere sul tricheco; aspettare che sia il pitone a cambiare il giù; far starnutire l'elefantina per lanciarle via il mucchio da tutte le parti. Sette animali presi a cinque fanno 21 compagnie, per quattro cieli: 84 notti diverse, prima ancora di mescolare i posti.
- **Partita 50**: il cielo fermato apposta, aspettando la digestione giusta, per scegliere la rotta con calma prima che il moltiplicatore cali; il giro di cinque pance senza atterrare con il moltiplicatore a 5; il mucchio lasciato crescere fino all'ottavo secondo; e le ultime pagine del diario, fra cui quella della luna.

### Direzione artistica 3D low-poly
Un luna park appeso nel buio color prugna: lucine di festa, nuvole imbottite come cuscini, pance di feltro lucido. Fondo quasi piatto e scuro, tutto quello che si prende è caldo, tutto quello che punge è viola freddo. Il ghiro è un solo corpo ruotato dal canvas, più la coda. Gli animali hanno una posa sola: la pancia è uno sprite separato che il canvas ingrandisce col peso, fino a 20, la faccia un ritaglio che cambia. Il ribaltamento è mosso solo dalle cose che cadono, una trentina al massimo, senza ruotare lo sfondo: così non pesa e non fa girare la testa.

### Modelli 3D

- **Il ghiro**: Ghiro tondo alto 0,9, pelo grigio perla #C9C3CF, pancia crema #FFF0DA, orecchie a cucchiaio rosa #F4A9B8, occhioni neri, zaino a forma di foglia. Quattro pose: planata a braccia aperte vista di tre quarti dall'alto (ruotata dal canvas), palla chiusa, seduto che si pulisce il muso, tondo gonfio quando è lui il giù. Coda a pennacchio separata, lunga 0,8, in 2 pose. Tre misure di guance come ritagli sovrapponibili.
- **I sette animali**: Ognuno alto circa 1,6, seduto su un cuscino, corpo in una posa sola, pancia separata quasi sferica con il posto per il numero, 4 facce (fame, sazio, dorme, sorpresa). Orsa bruna #9A5F3C con cuffia da notte; oca bianca #FFF8EC col fiocco giallo; tricheco azzurro ardesia #6E8FB5 con baffi e zanne; colibrì smeraldo #21B58A minuscolo su un cuscino enorme; cammello sabbia #E0B071 con la gobba come secondo sprite; pitone verde lime #9CCB3B arrotolato a ciambella; elefantina rosa confetto #EE8FB0 con proboscide alzata in una posa a parte.
- **Cose che cadono**: Ghianda lucente oro #FFC247 con cappuccio marrone e alone; biscotto tondo #E2A25F con tre gocce di cioccolato; riccio di castagna viola gelido #7F5BD6 con spine appuntite chiare, inconfondibile; goccia celeste #8FE0F2; uovo d'oca grande perlato; sedia pieghevole, ombrellone a righe, teiera e tazza come cose buffe che cadono senza effetto. Alte da 0,3 a 0,7, una posa ciascuna, ruotate dal canvas.
- **Cielo, cuscini e tana**: Cuscini di nuvola lilla #B59AD8 trapuntati con bottone centrale, larghi 1,8, uno sprite solo tinto in tre toni più la versione accesa con il bordo di lucine; piccola impronta di ghiro da sovrapporre al cuscino lasciato per ultimo. Tana in un ceppo volante alto 1,4 con finestra accesa #FFD98A, porticina, radici penzoloni e una corda di lucine. Luna con la faccia assonnata, color burro #FFE9B0, in 3 espressioni. Fondo prugna #2C1840 sfumato verso #4A2560 con pochi festoni di lampadine agli angoli, due versioni per verticale e orizzontale.

**Palette**: «Luna park nel buio», scura, gonfia e caramellosa: prugna notte #2C1840, melanzana #4A2560, lilla cuscino #B59AD8, oro ghianda #FFC247, burro di luna #FFE9B0, biscotto #E2A25F, rosa confetto #EE8FB0, smeraldo #21B58A, celeste goccia #8FE0F2, crema #FFF0DA. Il viola gelido #7F5BD6 con punte bianche è riservato ai ricci.

## Sotto il Pollice

**✅ È diventato un gioco:** [games/sotto-il-pollice](games/sotto-il-pollice/) (scheda Telefonino della Sala Giochi).

**Genere**: Alchimia del tempo: il mondo è fermo, e invecchia solo quello che copri col dito · **id**: `sotto-il-pollice` · **prefisso**: `pollice` · **modelli**: [modelli-3d/sotto-il-pollice](modelli-3d/sotto-il-pollice/)

![Scena di Sotto il Pollice](modelli-3d/sotto-il-pollice/scena.png)

### Gancio
Un davanzale di pietra con uova, semi, bruchi, ghiaccio e candele, immobile come una fotografia. Dove tieni premuto, il tempo corre: un secondo vale una settimana. Però il dito copre proprio la cosa che sta cambiando, e dal bordo vedi solo spuntare una piuma, una foglia, un filo di fumo. Alzi il pollice e scopri che cosa è successo. Se copri due cose insieme, quelle due si incontrano: il bruco mangia il germoglio, la falena si innamora della candela, il topo va a stare nella quercia cava e la mattina dopo c'è un gufo.

Nella raccolta il più vicino è «La Soffitta della Zia», dove i giocattoli si muovono quando non li guardi: lì però si porta ogni giocattolo al suo posto in notti fisse, qui il dito **spende tempo** e fa nascere cose che prima non c'erano. «Lo Stagno in Equilibrio» chiede di prevedere chi cresce in una catena alimentare già scritta, «La Casa di Cent'Anni» fa saltare epoche intere a tutta la casa, «Generazioni» incrocia bestioline per copiare un modello, «Il Mio Cucciolo» e «Orto di Nonna» vanno a tempo reale. Fra le idee «Un Seme per Uno» è per i più piccoli e non ha regole da combinare, «Il Bonsai» e «Il Giardino in Bottiglia» crescono in giorni veri. Le venticinque schede precedenti sono tutte contro il tempo: qui il tempo è fermo finché non lo muovi tu.

### Come si gioca (verticale, un pollice)
Il davanzale ha **dodici posti**, tre per quattro file, distanti un centinaio di punti. In basso, separato da una cornice di legno, c'è il **cassetto** con quattro cose fra cui scegliere. I gesti sono due e si distinguono da *dove* cominciano, mai da quanto durano.
- **Dito sul davanzale: passa il tempo.** Si apre un disco d'ombra di 56 punti di raggio, opaco e sempre uguale, anche con il mouse. Finché premi, quello che ha il centro sotto il disco invecchia. I piattini coperti si accendono, quindi si sa sempre che cosa si sta coprendo.
- **Una cosa sola invecchia, due vicine si incontrano.** Dito su un posto: ne copri una. Dito fra due posti: ne copri due. Tre non ci stanno mai.
- **Dito nel cassetto: posi.** Trascini una cosa del cassetto su un posto libero. Non costa tempo, e nel cassetto ne arriva subito un'altra. Quello che è sul davanzale non si sposta più: scegliere bene i vicini è metà del gioco. L'ultima cosa posata si può riprendere finché non si preme. Se i piattini sono pieni, chi ha un anello solo cede il posto, ma costa un secondo di sabbia. Il piattino scelto è quello più vicino al punto a metà fra il dito e la cosa: va bene sia mirando con l'uno sia con l'altra.
- **Leggere il bordo.** Il dito nasconde apposta, ma il bordo alto del disco, dove il pollice non arriva, parla: a ogni cambiamento dà uno scatto e lascia uscire un pezzetto della cosa nuova (piuma, petalo, ala, fumo). Contando gli scatti si sa a che punto si è. Gli incontri già scoperti mostrano sulle spalle del disco la figurina esatta di quello che nascerà.
- **In orizzontale** il davanzale è di quattro posti per tre file, il cassetto sta a destra e la finestra diventa una striscia a sinistra. **Tastiera**: frecce per spostare il disco di mezzo posto, Spazio per premere, da 1 a 4 per posare. I due versi, e dito e tasti, danno gli stessi punti.
- **Prima partita**: lezione di circa 30 secondi con tre cose: tieni premuto su un uovo, tieni premuto fra un bruco e un germoglio, posa dal cassetto. Lì la sabbia non scende.

### Le regole che contano
- **La clessidra** ha 55 secondi e scende solo mentre il tempo passa sotto il dito. Pensare è gratis, e si può lasciare il gioco in qualunque istante: si ritrova identico.
- **Le età.** Ogni cosa ha una vita sua, da 1 a 3 secondi per passaggio: seme, germoglio, fiore, fiore secco, e di nuovo seme; uovo, pulcino, gallina che fa altre uova nei posti liberi; ghiaccio, pozza, niente; latte, formaggio, e poi arriva un topo; ghianda, alberello, quercia, quercia cava.
- **Gli incontri** richiedono 0,9 secondi e vincono sempre sull'età. Danno sempre lo stesso risultato: niente fortuna. Se due cose non hanno niente da dirsi, invecchiano tutte e due.
- **Gli anelli.** Ogni piattino ha intorno i suoi anelli, come un tronco tagliato. Ogni cosa parte con uno. **Quello che nasce da un incontro prende la somma degli anelli dei due**, fino a dieci; se uno dei due resta quello che era, si tiene i suoi. Un'ape con cinque anelli che visita un fiore da uno resta un'ape da cinque, e lascia un vasetto di miele da sei. Invecchiare da soli non ne aggiunge, e le uova e i funghi nati da soli ne hanno uno solo.
- **Chi nasce somiglia ai vicini.** È la regola che fa nascere situazioni sempre nuove. Quando una cosa cambia, prende il **segno** di quello che ha accanto, e lo passa ai figli. Il segno è uno solo per creatura, una tinta e un piccolo alone, e fa quello che fa la cosa da cui viene.
  - **Tiepido** (vicino a candela, cenere, lucciola): lui e i vicini invecchiano nella metà del tempo, mai in meno di 0,7 secondi; candele e mozziconi non si consumano più in fretta. Una gallina tiepida fa uova tiepide, che si schiudono al volo. Ma si perdono anche al volo.
  - **Dolce** (vicino a fiore, ape, miele): i suoi incontri durano un terzo di meno.
  - **Bagnato** (vicino a pozza, stagno, rana): semi e ghiande accanto saltano un'età, e le pozze vicine non si asciugano.
  - Se i vicini sono diversi vince il tiepido, poi il dolce.
- **Che cosa si perde**: tenendo troppo, una pozza si asciuga, una falena vola via, una candela finisce, e i loro anelli con loro; un fiore si secca e non vale più. Prima il bordo del disco diventa rosso, e niente si perde se il disco non gli sta sopra da almeno un secondo intero: vale anche quando ci si arriva scivolando e dopo uno scatto. Fra gli altri cambiamenti passano almeno sei decimi. Il cartello dice chi sta per perdersi.

### Ciclo di una partita (da 3 a 6 minuti)
Quattro cose sono già sul davanzale, le altre si scelgono dal cassetto, che non finisce mai: quello che finisce è il tempo. In tutto si fanno una cinquantina di pressioni e si posano una ventina di cose, e fra l'una e l'altra si guarda e si pensa. Il cassetto pesca da un mazzetto di quattordici cose che si rimescola quando è finito (tre ghiaccio; due semi, due uova, due bruchi e due candele; una pietra, un latte e una ghianda), quindi quello che manca prima o poi arriva; e non si hanno mai davanti tre cose uguali. Ogni mattina ha **un tempo**, scelto a caso fra quattro: *sole* (la fila di sinistra è tiepida), *pioggia* (ogni dieci secondi di clessidra piove su un posto annunciato da una goccia: se è libero resta una pozza, se c'è qualcuno che ha sete beve), *nebbia* (tutto quello che nasce nasce bagnato), *gelo* (le pozze non si asciugano, le uova vogliono qualcosa di tiepido accanto). Le prime otto mattine insegnano una cosa per volta: gli incontri, i tre segni, i quattro tempi. Per chi non sa dove andare ci sono tre **desideri** per mattina, uno alla volta e sempre raggiungibili («il gufo», «la pietra col muschio»), e se ci si ferma a lungo una manina indica una mossa, dice che cosa manca e, quando non resta niente da guadagnare, consiglia di chiudere. Il terzo desiderio, dalla quinta mattina, cerca fra le cose che mancano nell'erbario; finiti i desideri, il biglietto dice a quanti anelli puntare. La partita finisce quando la clessidra è vuota o quando il giocatore chiude la finestra col pulsante «Fine», che chiede conferma. Se la clessidra finisce durante un incontro, l'incontro si completa lo stesso: non si perde mai niente per un istante, perché fuori dal dito il mondo è fermo.

### Punteggio
- Alla fine ogni essere vivo sul davanzale vale **10 punti per i suoi anelli al quadrato**: 1 anello 10, 2 anelli 40, 4 anelli 160, 7 anelli 490, fino a 10 anelli.
- Ogni specie viva diversa **con almeno tre anelli**: +20. Una cosa appena posata non ha ancora una storia da raccontare.
- Desideri esauditi: +20, +40, +80.
- Quindi dodici cose qualunque valgono pochissimo, una storia lunga vale moltissimo.
- Con il bot del gioco vero, a Normale chi preme a caso fa circa 230 punti, chi fa sempre il primo incontro che vede 110, uno scarso 450, un medio 900, chi progetta 1.400; a Difficile uno scarso 380, un medio 690, chi progetta 1.100. Chi fa soltanto quello che dice la manina arriva a 900-1.000. Trofei: 400, 1.000 e 1.100.
- La mattina che capita non conta quasi, e il tempo che fa conta poco: solo il gelo rende un po' meno a chi gioca bene. I trofei sono uguali per tutte.
- Le cose che non sono creature valgono zero, e lo dicono: accanto agli anelli hanno un cartellino grigio con lo 0.
- Record in `pollice-best-<difficoltà>`; una mattina chiusa prima di usare un terzo della sabbia non vale.

### Difficoltà
- **Facile**: 60 secondi, il disco mostra la figurina anche degli incontri non ancora scoperti.
- **Normale**: 55 secondi, figurina solo per quelli scoperti.
- **Difficile**: 45 secondi, due cose golose già in tavola (un topo e una gallina), tre cose nel cassetto invece di quattro e niente avviso rosso prima di perdere una cosa.

Non si può perdere prima della fine: a tutte le difficoltà chi comincia arriva in fondo con un davanzale suo. Cambia quanto è lunga la storia che riesce a raccontare. Riempire i posti e chiudere la finestra, o tenere il dito sempre sullo stesso posto, vale da 20 a 40 punti.

### Progressione e imprese
Resta salvato l'**erbario**: 46 cose e 26 incontri, con le sagome vuote, e su ogni pagina tre posticini per i segni con cui quella creatura è nata, che insieme fanno cento varianti. Chi manca ha un indizio. Dà informazioni e nessun punto. C'è poi il **davanzale di casa**, senza clessidra e senza record, dove dopo ogni mattina si può portare una creatura con il suo segno: resta lì, e gli animali conservati si guardano, dormono e vanno a trovarsi secondo le stesse regole. Dopo quattro mattine si apre quella del giorno, uguale per tutti e sempre a Normale, con un punteggio suo: non vale per record e imprese.

Imprese: «Tre generazioni» (una gallina figlia di una gallina figlia di una gallina), «Inquilino notturno» (un gufo nella quercia cava), «Otto anelli» (una creatura con almeno otto anelli: a dieci, il massimo, i giocatori simulati non arrivavano quasi mai).

### Perché diverte
È un «cucù» continuo. Nei primi dieci secondi premi su un uovo, senti tremare il bordo, alzi e c'è un pulcino arrabbiato. Poi arriva la tentazione vera: ancora mezzo secondo, o alzo adesso? E anche l'errore è materia prima: un fiore lasciato troppo diventa secco, il secco bruciato fa cenere, e la cenere accanto a un uovo è l'inizio della cosa più bella del davanzale. Funziona tutto a volume spento.

### Perché è unico
Il difetto di tutti i telefoni, il dito che copre lo schermo, qui è il motore del gioco: nascondi e fai crescere con lo stesso gesto. I parenti sono i giochi dove si trascina un'icona sull'altra per vedere che cosa ne esce: lì la risposta è sempre pronta e la stessa. Qui contano dove hai posato le cose, in che età erano, quanto hai tenuto e chi c'era accanto, e il tempo è l'unica moneta.

### Che cosa resta da scoprire
- **Partita 1**: le età di otto o nove cose e tre o quattro incontri evidenti (acqua e seme, bruco e germoglio, fiore e fiore). Coi giocatori simulati una partita fa vedere da 27 a 30 cose diverse su 46.
- **Partita 5**: gli incontri a due passaggi. Due pozze fanno uno stagno, lo stagno girini e rane; pietra e pozza fanno il muschio, mela marcia il fungo, e muschio e fungo uno gnomo. Si capisce che gli anelli si sommano, e ci si accorge che il pulcino nato vicino alla candela è diverso dall'altro. Coi giocatori simulati le cose viste arrivano a 36-40.
- **Partita 20**: si progetta dal cassetto. L'ape è una moltiplicatrice: più anelli ha, più ne lascia a ogni vasetto di miele, e due vasetti in due querce cave fanno due orsi da sei o sette anelli. Una rana bagnata in mezzo a quattro ghiande le fa diventare un bosco. Ma il tiepido vicino allo stagno lo asciuga, e allora si decide chi sta con chi prima di posare. Una cosa al centro ha quattro vicini, all'angolo due.
- **Partita 50**: le sei cose rare, che vogliono più incontri in fila: fenice, draghetto, gran gufo, rana principessa, uovo d'oro e la festa degli gnomi con le lucciole, ognuna con i suoi segni da trovare. Non sono rare allo stesso modo: a un giocatore medio simulato l'uovo d'oro nasce in quattro mattine su cinque e il draghetto in due su tre, la fenice e il gran gufo in una su sei, la festa e la rana principessa una o due volte su cento: quelle vanno cercate apposta, e il terzo desiderio le propone a chi non le ha ancora. Quattro tempi per migliaia di ordini del cassetto fanno sì che la stessa catena vada costruita ogni volta in un posto diverso.

### Direzione artistica 3D low-poly
Un davanzale di pietra visto dall'alto a tre quarti, luce verde e fresca del mattino, foglie fuori fuoco dietro il vetro. Tutto è nitido e un poco da soprammobile. Le cose sono 46 sprite piccoli, una posa ciascuna: il movimento è del canvas (respiro, sobbalzo, ali, fiamme, occhi che si chiudono e guardano, una scossa quando si scopre), e anche i segni, che sono una tinta e un alone preparati una volta sola. Il disco d'ombra è un cerchio di velluto scuro con il bordo d'ottone; i pezzetti che spuntano sono otto sprite riusati (piuma, foglia, petalo, ala, fumo, goccia, baffo, scintilla). Nessuna animazione a pose multiple, nessuna superficie grande ridisegnata: a mondo fermo si ridisegna solo il disco.

### Modelli 3D

- **Il disco, la clessidra e il cassetto**: Disco d'ombra visto dall'alto, diametro 1,2, velluto verde nerastro #16241F con bordo d'ottone #C8A24B largo 0,05; il bordo rosso d'avviso lo tinge il canvas. Clessidra d'ottone alta 1 con vetro #DDEFE6 e sabbia #E9C97A, sprite unico con la sabbia disegnata dal canvas. Cassetto di noce #6E4A33 largo 3,4 con quattro scomparti foderati di carta #E8DCC2 e pomello tondo. Piattino di terracotta #C67B52, diametro 0,8, con lo spazio per gli anelli disegnati attorno. Otto pezzetti da bordo: piuma #F4EDE0, foglia #6FAF5B, petalo #F28CA6, ala #B9A6E0, fumo grigio, goccia #7CC8E0, baffo, scintilla #FFD75E. Tre piccoli aloni di segno: fiammella ambra, cuoricino rosa, gocciolina azzurra.
- **Piante e cose**: Oggetti alti da 0,3 a 1, una posa ciascuno, forme a pochi piani. Seme, germoglio, fiore a cinque petali rosa #F28CA6, fiore secco ocra #B08A4E; ghianda, alberello, quercia tonda verde #4E8C4A, quercia cava con il buco scuro; mela rossa #D94B3D, mela marcia, fungo dal cappello arancio #E07B39; pietra #A9ADA3, pietra col muschio #7FB35A; cubo di ghiaccio #CDEFF5, pozza #7CC8E0, stagno con ninfea; candela intera color miele #F0D28A, mozzicone, mucchietto di cenere; bottiglia di latte, formaggio giallo #F2C14E con i buchi; vasetto di miele #E8A02C; bozzolo bianco e bozzolo d'oro.
- **Creature**: Tutte sedute sul piattino, alte da 0,4 a 1, testa grande e occhi neri semplici, una posa ciascuna. Uovo, uovo d'oro, pulcino giallo #FFD75E spettinato, gallina bianca #F6F1E4 con cresta #D94B3D, gallina tonda sazia; bruco verde #8CC152, bruco grasso, falena grigia #B8B2A7, farfalla turchese #3BB3B8; girino, rana #5BAA57, rana con coroncina; ape, topo grigio #9C968F, gufo bruno #8A6243, gran gufo con ciuffi, orsetto miele #B9783F col naso nel vasetto; lucciola, gnomo col cappello di fungo, tavolata di gnomi con lanterna; draghetto smeraldo #2FA37C nel guscio, fenice piccola arancio e oro #F2703D.
- **Davanzale e finestra**: Lastra di pietra chiara #D8D6C8 con venature #BDBBAA e bordo smussato, vista dall'alto a tre quarti, larga 4 e profonda 5, liscia e poco contrastata; versione larga per l'orizzontale. Cornice di finestra verde salvia #8FA98B con vetro a quattro riquadri. Dietro il vetro quattro strisce di sfondo piccole e sfocate, una per tempo: sole, pioggia, nebbia, gelo. Tenda di lino corta su un lato. Davanzale di casa: la stessa lastra con un vaso di gerani, un gomitolo e un nido vuoto.

**Palette**: «Mattino sul davanzale», fresca, minerale e verde, con pochi colori accesi e piccoli: pietra #D8D6C8, venatura #BDBBAA, salvia #8FA98B, foglia #6FAF5B, acqua #7CC8E0, terracotta #C67B52, noce #6E4A33, rosa petalo #F28CA6, giallo pulcino #FFD75E, verde nerastro del disco #16241F. L'ottone #C8A24B è riservato al tempo: bordo del disco, clessidra e anelli.

## Toc Toc, Sei Sveglio?

**✅ È diventato un gioco:** [games/toc-toc-sei-sveglio](games/toc-toc-sei-sveglio/) (scheda Telefonino della Sala Giochi).

**Genere**: Cooperazione al buio: due pulcini in due uova inventano una lingua a colpetti, e un serpente cerca di impararla · **id**: `toc-toc-sei-sveglio` · **prefisso**: `toctoc` · **modelli**: [modelli-3d/toc-toc-sei-sveglio](modelli-3d/toc-toc-sei-sveglio/)

![Scena di Toc Toc, Sei Sveglio?](modelli-3d/toc-toc-sei-sveglio/scena.png)

### Gancio
Sei dentro un uovo. Accanto ce n'è un altro, e dentro c'è qualcuno. Sul tuo guscio passano ombre che lui non può vedere, e sul suo ombre che non vedi tu. Non avete parole: avete becco, ala, zampa e schiena. Che cosa vogliono dire lo decidete voi due, stanotte. Ma ai piedi dell'albero c'è un serpente che ascolta, e la vostra lingua la sta imparando anche lui.

Nella raccolta «Telegrafista» usa il Morse, un codice già fissato; «Messaggi Cifrati» decifra testi; «Bravo, Bit!» premia le mosse di un robot, quindi insegni e basta; «Il Cane del Capitano» impara parole umane dentro un racconto; ne «La Banda dei Barattoli» l'orsetto ripete ritmi senza significato; «Il Mio Cucciolo» ha un uovo, ma è un animaletto da curare. «L'Interprete» è un racconto con due lingue inventate già scritte, da tradurre. Nelle venticinque schede già scritte nessuno parla con nessuno. Qui **il significato dei comandi non esiste finché non lo costruisci**, ti viene risposto nella stessa lingua, e la lingua deve restare un segreto.

### Come si gioca (verticale, un pollice)
Vedi il tuo uovo da dentro, grande, con il guscio color ambra acceso dalla luna; in alto, in piccolo, l'uovo del fratello in trasparenza, con la sua nuvoletta dei pensieri. In basso ci sei tu, di schiena, con **quattro zone** larghe da toccare: becco (*toc*), ala (*fru*), zampa (*grat*), schiena (*tum*). Conta solo quale tocchi, mai quanto a lungo.
- **Un messaggio sono sempre due colpi.** Al secondo parte da solo. Quattro colpi per due fanno sedici parole possibili.
- **Quando l'ombra passa dalla tua parte, parli tu.** L'ombra dice due cose: **chi** (falco, mamma, gatto, pioggia, luna) e **dove** (a sinistra, sopra, a destra). Batti due colpi. Nella nuvoletta del fratello appare quello che ha capito, prima che lo faccia: è esattamente quello che farà.
- **Se ha capito male, ribatti** una volta: tiene il pezzo che aveva indovinato e ripensa l'altro. Il cartello dice perché ha sbagliato e se conviene ripetere, cambiare un colpo o lasciar perdere.
- **Quando l'ombra passa dalla sua parte, parla lui.** Vedi i due colpi come cerchi sul guscio, e tocchi la risposta su una tavoletta con le righe dei *chi* e le colonne dei *dove*.
- **In orizzontale** la tavoletta sta al centro, l'uovo del fratello in alto a destra e le quattro zone sotto di lui; il ramo del serpente è sempre a sinistra. I due versi danno gli stessi punti. **Tastiera**: A, S, D, F per i colpi, frecce e Spazio per la tavoletta.
- **Prima partita**: la lezione sono le prime quattro ombre, da mezzo minuto a un minuto: batti due colpi per il falco e ribatti quando capisce male, ripeti la parola, inventane una seconda, rispondi al primo messaggio suo. Non va avanti finché non ci si è provato, e non accetta la stessa parola per due cose. La notte poi continua, più corta (14 ombre) e di prova, senza record. Il serpente lo presenta la civetta più tardi, quando arriva.

Non serve l'udito: ogni colpo è un cerchio di forma diversa (tondo, a ventaglio, a graffi, largo) e i due colpi restano scritti sul guscio.

### Le regole che contano
- **Il fratello impara davvero.** Tiene il conto di quali colpi, e in quale posto, sono andati con quali *chi* e quali *dove*, e ricorda le parole intere. Se sei coerente capisce presto, se cambi idea si confonde. Il ciuffo dice quanto è sicuro: dritto, storto, floscio.
- **La scoperta che cambia tutto**: si può inventare una parola per ogni cosa, oppure usare un colpo per *chi* e l'altro per *dove*. Nel secondo caso il fratello capisce **cose che non gli hai mai detto**. Il gioco non lo spiega: lo premia.
- **Il serpente ascolta.** Arriva alla quinta ombra. Impara esattamente come il fratello, ma **sente solo due colpi su quattro**, estratti ogni notte: quelli che non sente gli arrivano come una macchia grigia. Una nuvoletta verde sul fondo del guscio mostra, già mentre tocca a te, che cosa capirebbe lui. Se indovina, sale di una tacca; se voi vi capite e lui no, scende. Alla terza salita dà una testata, apre una crepa e scivola giù. Un orecchio verde segna i colpi che sente, un occhio verde le parole che sa. Quando non sente nessun colpo tira a indovinare: meno cose gli suonano così, più ci prende. La testata arriva solo se ripeti una parola che aveva già l'occhio verde, e il cartello avvisa prima: se la cambi, per quella volta resta spiazzato.
- **Quindi una lingua è buona se il fratello la capisce e il serpente no.** Troppo ordinata, e la impara anche lui; tutta segreta, e i colpi non bastano. Si può anche ingannarlo: una parola che per lui somiglia a un'altra lo fa scendere.
- **Parla la vostra lingua.** Quando tocca a lui, il fratello sceglie i colpi che lui stesso capirebbe. Di solito dice cose già dette fra voi. Quando però ha capito bene tutti e due i pezzi, **li incastra da solo** e dice una cosa nuova: la casella sulla tavoletta è vuota, ma il suo *chi* e il suo *dove* sono scritti in quelle accanto. Se gli hai insegnato parole imprudenti, le griderà.
- **I pericoli e le cose innocue.** Falco e gatto sono pericoli: capirli male fino in fondo apre una **crepa** nel guscio. Mamma, pioggia e luna no: si perde solo l'intesa e ci si resta male. La prima volta di una cosa non apre mai crepe, se si prova a dirla; lasciar passare un pericolo in silenzio sì, tranne il primo, che è perdonato. A Normale alla quarta crepa la notte finisce. Quindi anche questo si progetta: ai pericoli si danno le parole più chiare, sulle cose innocue si può rischiare.
- La tavoletta si può guardare sempre, e ogni casella mostra l'ultima parola usata per lei: la memoria non è una prova, la lingua sì.

### Ciclo di una partita (circa 3 minuti)
Una notte di **24 ombre**: coi giocatori simulati dura da due minuti e mezzo, per chi è svelto, a quattro e mezzo per chi ci pensa su. Si comincia con due *chi*, il terzo arriva alla settima ombra e il quarto alla tredicesima, ognuno annunciato dalla civetta di guardia. Le prime ombre le vedi tu, poi ci si alterna. Il tempo per rispondere si vede dall'ombra che attraversa il guscio e da una riga chiara, accanto ai riquadri, che si accorcia: a Normale 12 secondi all'inizio, 9 alla fine, a passi regolari. Si può lasciare in qualunque momento e ritrovarsi lì. All'alba bisogna **uscire insieme**: il fratello batte la parola che nella vostra lingua è venuta meglio, tu rispondi come vuoi, e i gusci si rompono. Non è una prova che si possa fallire: è il saluto.

L'ordine delle ombre, il carattere del fratello e l'orecchio del serpente cambiano a ogni covata. I due colpi che il serpente sente si vedono già dall'inizio, disegnati sul ramo, e il carattere si vede in faccia: la lingua si può progettare prima ancora della prima ombra.

### Punteggio
I valori sono quelli di Normale; a Facile sono un po' più bassi, a Difficile un po' più alti.
- Ombra capita al primo messaggio: 50. Con il ribattuto: 25.
- Intesa: 10 punti in più per ogni ombra capita di fila, fino a 50.
- **Al volo**: capire una combinazione mai detta prima, tu o lui, +60.
- **In segreto**: quello che uno dei due dice viene capito dall'altro al primo messaggio, e non dal serpente, +60.
- Col poeta, una parola con due colpi uguali: +20.
- Alba: 300, più 120 per ogni crepa non aperta.
- Con il bot del gioco vero, a Normale chi progetta la lingua attorno al carattere e all'orecchio del serpente fa circa 4.150 punti, il bravo con una lingua ordinata qualunque 3.900, il medio 3.400, lo scarso 2.700, chi inventa una parola a caso per ogni cosa e la ricorda fra 1.400 e 2.450. Trofei a 1.500, 3.000 e 3.800.
- Record in `toctoc-best-<difficoltà>`.

### Difficoltà
- **Facile**: tre *chi*, cinque crepe, serpente che sente un colpo solo, arriva all'undicesima ombra e dà la testata alla quarta salita; 14 secondi per ombra all'inizio, 11 alla fine. Coi giocatori simulati arrivano all'alba quasi tutti quelli coerenti.
- **Normale**: quattro *chi*, quattro crepe. Chi progetta bene arriva all'alba quasi sempre, come il bravo che ignora il serpente; lo scarso nove volte su dieci.
- **Difficile**: **cinque** *chi* con quattro colpi soltanto, quindi la lingua ordinata non basta più e bisogna inventare un'eccezione. Il quinto *chi* arriva alla diciannovesima ombra. Tre crepe, quattro ribattute in tutta la notte, 10 secondi per ombra all'inizio e 7,5 alla fine. Il bravo arriva all'alba quasi sempre, il medio nove volte su dieci, lo scarso sette.

Battere sempre gli stessi due colpi e rispondere a caso non porta quasi mai all'alba e dà un centinaio di punti; battere a caso fa vedere l'alba al massimo una volta su dodici, con 140-220 punti, 265-355 se si ribatte. Chi batte a caso ma legge bene la tavoletta quando parla il fratello fa 370-460 punti; se in più ribatte ogni volta arriva a 900-1.400, e prende il bronzo una volta su cinque a Facile e a Difficile, due su cinque a Normale: leggere e ribattere sono già metà del gioco.

### Progressione e imprese
Ogni covata riparte da un fratello e da un serpente che non sanno niente, quindi il record è sempre giusto: resta solo la bravura nel fare lingue. Restano salvati l'**albero dei nati**, dove ogni fratello ha il suo dizionario da rileggere e ogni tanto chiacchiera con gli altri nella sua lingua, e il quaderno delle lingue. Alcuni nati, visti chiacchierare a lungo, mescolano due dizionari. Dopo la terza notte si apre la **notte del cuculo**, senza record: due uova ti rispondono, e uno dei due è un impostore, da accusare dopo averli messi alla prova. Dopo la quinta la **notte del dialetto**, anche questa senza record. C'è la notte del giorno, uguale per tutti, con un punteggio suo.

Imprese: «Guscio intatto» (un'alba senza crepe), «Mai detto prima» (otto combinazioni nuove capite al volo in una notte), «Parole al vento» (cinque messaggi di fila capiti fra voi e non dal serpente).

### Perché diverte
All'inizio è panico comico: batti a caso e nella nuvoletta lui saluta il falco. Alla quinta ombra batti due colpi, lui pensa proprio la cosa giusta, e senti che ti ha capito. Poi arriva il momento più bello: ti manda una combinazione che nessuno dei due aveva mai usato, e tu sai che cosa vuol dire. E subito dopo quello più cattivo: anche la nuvoletta verde ha pensato la cosa giusta. È tenero senza essere facile, perché quando sbaglia lo sai: la colpa è della lingua, e la lingua l'hai fatta tu.

### Perché è unico
Di solito un gioco insegna i suoi comandi a te. Qui i comandi sono vuoti e li riempi insieme a qualcuno che impara e ti risponde, mentre un terzo cerca di imparare di nascosto. L'idea viene dalla natura: gli embrioni di gabbiano reale vibrano nell'uovo e i fratelli accanto si accorgono del pericolo. Ci sono giochi da tavolo con indizi contati o da intercettare, ma lì le parole hanno un senso già scritto e servono più persone. Qui il secondo è un personaggio, e ci si può affezionare.

### Che cosa resta da scoprire
- **Partita 1**: che lui impara, che essere coerenti serve, e che qualcun altro sta ascoltando.
- **Partita 5**: che un colpo può dire *chi* e l'altro *dove*. Le combinazioni capite al volo passano da una o due a sei o più per notte, un paio delle quali le inventa lui, e il serpente comincia a salire più in fretta: la soluzione comoda è diventata il problema nuovo.
- **Partita 20**: si progetta prima delle ombre. I colpi che il serpente non sente si tengono per il *dove* o per i *chi* che escono più spesso; si cambia una parola quando lui è all'ultima tacca, così resta spiazzato, sapendo che il fratello potrebbe chiedere un ribattuto; si lascia che il serpente impari una cosa sbagliata. Le orecchie possibili sono sei, e i cinque caratteri del fratello chiedono cose diverse: il **chiacchierone** dà più peso al primo colpo, quindi lì va messo il *chi*, che ha più possibilità; il **sognatore** si sveglia al secondo, e l'ordine giusto è quello opposto; il **fifone** a ogni *tum* pensa a un pericolo, quindi *tum* va dato al falco o al gatto; il **testardo** resta affezionato al primo significato, e cambiare parola con lui costa; il **poeta** premia con venti punti le parole con due colpi uguali. Nel gioco vero progettarla rende circa 400 punti in più di una lingua ordinata qualunque a Normale, 550 a Difficile. Nel prototipo, provando novanta lingue ordinate su ognuna delle trenta notti possibili, a vincere erano state diciotto lingue diverse.
- **Partita 50**: a Difficile, la firma per il quinto *chi* che non tradisca niente; la notte del cuculo, in cui bisogna trovare una parola che il cuculo non usa mai; le notti col dialetto, dove il fratello arriva con sei parole sue e sei tu a impararle; e un albero con decine di lingue diverse.

### Direzione artistica 3D low-poly
Tutto è ambra, controluce e silenzio: l'interno di un uovo al lume di luna, quasi un colore solo, con ombre morbide che scivolano sul guscio. I protagonisti sono due sagome piumate con occhi lucidi; il serpente è solo un'ombra verdastra che sale lungo un ramo. È il gioco più leggero dei cinque: poche sagome, un guscio in quattro stati di crepa, un pulcino in quattro colpi. Le ombre sono sprite scuri già sfocati, non filtri; falco e gatto hanno in più un contorno a punte, così il pericolo si riconosce anche senza colore. Alla fine, per la prima volta, si vedono i colori.

### Modelli 3D

- **I due pulcini**: Pulcino protagonista di schiena, alto 1,2, piume umide color cannella #A8622E con ciuffo, 5 pose: fermo, becco in avanti, ala aperta, zampa alzata, schiena contro il guscio. Fratello visto di fronte rannicchiato, alto 0,8, piume miele #E3A653, 6 espressioni (sicuro, dubbioso, confuso, spaventato, felice, dorme) e ciuffo separato in 3 posizioni. Cinque accessori di carattere da sovrapporre: guscetto in testa (fifone), occhiaie e palpebre basse (sognatore), sopracciglia folte (testardo), becco aperto (chiacchierone), piumino arricciato sul petto (poeta). Entrambi fuori dall'uovo in una posa abbracciata per l'alba.
- **Uova e gusci**: Interno d'uovo visto da dentro, ellisse alta 6 e larga 4,4, superficie liscia traslucida da ambra #F0A24A al centro a bruno #7A3A14 ai bordi, con vene sottili; quattro stati di crepa come ritagli chiari sovrapponibili. Versione larga per l'orizzontale. Uovo del fratello visto da fuori in trasparenza, alto 1,6, con macchioline. Uovo del cuculo, appena più verde #B9A24A. Mezzi gusci rotti per il finale.
- **Il serpente, le ombre e la tavoletta**: Serpente ascoltatore: sagoma verde oliva scurissima #3E4A1E arrotolata a un ramo con cinque tacche (a Normale e Difficile se ne usano quattro), 3 pose (ascolta con la testa piegata, sale, scivola giù) e occhio socchiuso color lume, più nuvoletta dei pensieri dello stesso verde. Sagome scure #3B1A0C dai bordi già sfumati, larghe da 1 a 2, una posa ciascuna e specchiabili: falco in volo e gatto con la coda alta, tutti e due con un contorno a punte; mamma con le ali aperte, tre gocce di pioggia oblique, falce di luna, civetta di guardia. Le stesse cinque come figurine nitide color avorio per la tavoletta, un pezzo di corteccia larga 3 con cinque righe e tre colonne. Quattro forme di colpo (cerchio, ventaglio, tre graffi, onda larga) sono disegnate dal canvas.
- **Il nido e l'albero dei nati**: Nido di rametti #8C6B4A con muschio e piume, largo 2,4, visto di notte appena accennato e all'alba in piena luce, con cielo pesca #FFC9A0 e celeste #BFE3EA: l'unica immagine colorata del gioco. Albero dei nati: tronco ampio con dodici rami a mensola e pagine per i rami successivi, foglie color salvia. Uccellini cresciuti, un corpo solo in 6 tinte e 2 pose (zitto, canta).

**Palette**: «Dentro l'ambra», quasi monocroma, calda e in controluce: ambra #F0A24A, miele #E3A653, cannella #A8622E, bruno guscio #7A3A14, ombra #3B1A0C, lume di luna #FFE3B3, avorio #FFF6E3, crepa chiara #FFF1CF. Il celeste #BFE3EA e il pesca #FFC9A0 sono riservati all'alba; i verdi, oliva scuro #3E4A1E e cuculo #B9A24A, a chi ascolta di nascosto.

## I Buchi non si Tappano

**✅ È diventato un gioco:** [games/i-buchi-non-si-tappano](games/i-buchi-non-si-tappano/) (scheda Telefonino della Sala Giochi).

**Genere**: Viaggio per mare in una nave bucata, dove i buchi non si riparano: si staccano e si mettono altrove · **id**: `i-buchi-non-si-tappano` · **prefisso**: `navebuca` · **modelli**: [modelli-3d/i-buchi-non-si-tappano](modelli-3d/i-buchi-non-si-tappano/)

![Scena di I Buchi non si Tappano](modelli-3d/i-buchi-non-si-tappano/scena.png)

### Gancio
Su questa nave un buco è un oggetto. Lo prendi col dito, lo stacchi dallo scafo e l'acqua smette di entrare: ma adesso ce l'hai in mano, e da qualche parte deve pur stare. Messo nella botte, i marinai cantano e pompano il doppio, finché la botte è vuota e tengono il muso. Messo nella tasca della capitana, piovono monete. Messo nella nuvola nera, niente burrasca e scende un raggio di sole. Messo nel formaggio non fa danni, perché il formaggio ne ha già.

Nella raccolta «Buca Golosa» è una buca che mangia la città, «Tubi e Topi» e «Idraulico Lampo» riparano o posano tubi contro l'acqua, «Castelli e Cannoni» chiude le brecce con pezzi di muro, «Vetta Ghiacciata» rompe e scavalca il ghiaccio, «Il Secchiello delle Forme» muove la forma e lascia fermo il buco. Fra le idee «Un Buco nella Tovaglia» è un rompicapo di pieghe. Fra le venticinque schede «La Coperta è Corta» divide una coperta sola fra tanti: lì manca qualcosa, qui ce n'è uno di troppo. In tutti il buco è un posto o un danno da chiudere; **nessuno lo prende in mano e lo mette altrove**.

### Come si gioca (verticale, un pollice)
La nave è vista in spaccato, dalle vele alla chiglia, ferma al centro dello schermo mentre mare e nuvole le passano accanto. C'è **un gesto solo**.
- **Prendi un buco e portalo dove vuoi.** Si aggancia da vicino, fino a 38 punti, e resta disegnato **sopra** il dito, mai sotto: nei tragitti lunghi verso l'alto corre più del dito, così dalla stiva alla nuvola il pollice fa poca strada. Vale il posto dove arriva il buco e, se lì non c'è niente, quello dove sta il dito. Finché è in mano non fa niente, e per un secondo e mezzo il mondo rallenta a un terzo: c'è il tempo di guardarsi intorno. Dopo quattro secondi però il buco fa il solletico e torna da dov'era venuto: non si può navigare tenendolo in mano.
- **Oppure tocca** il buco e poi il posto: scelto così resiste sei secondi. Un tocco un po' strisciato vale lo stesso, e se il posto non lo può prendere il buco resta in mano e si legge perché.
- **I posti buoni si accendono**, e accanto al buco c'è scritto che cosa succederà lasciandolo lì e per quanti secondi. La prima volta in assoluto che un posto si svuota ci sono cinque secondi di grazia, e il primo conto di chi passa è per finta.
- **Lascia**: il buco si attacca al posto acceso e **ci resta**. Se lo lasci nel vuoto torna da dov'era. Se lo lasci in un posto dov'è già un buco piccolo, i due diventano **uno grande**: occupa un posto solo, regala il doppio e dura la metà, con le stesse bandierine. Nello scafo i buchi non si uniscono.
- **In orizzontale** la nave è più larga e più bassa, con gli stessi posti; il cielo è una striscia sopra. **Tastiera**: frecce per scegliere, Spazio per prendere e lasciare. I due versi danno gli stessi punti, e coi tasti si fanno quelli del dito.
- **Prima partita**: lezione di circa 25 secondi: stacca il buco dallo scafo, mettilo nella botte, spostalo quando è vuota, apri due posti insieme. Poi i cartelli accompagnano una festa per viaggio, nei primi tre. Rifarla dopo non tocca il viaggio lasciato a metà.

### Le regole che contano
- **L'acqua**: a Normale ogni buco nello scafo ne fa entrare 1,7 punti al secondo, un poco di più a ogni tratto di mare e quasi il doppio durante la burrasca. Nel primo tratto entra a sei decimi. La pompa ne toglie 0,8, il doppio quando i marinai cantano. A 100 la nave affonda. Il livello si vede salire nella stiva, contro una riga rossa.
- **I buchi stanno dove li metti.** Nessuno scivola via da solo. Quello che cambia è il posto. Ognuno ha qualcosa dentro, e il buco lo lascia uscire: **finché esce è un regalo, quando è finito è un peso**. Una bandierina dice che il posto è pieno, un anello attorno al buco quanto resta. Da pieno un posto dura da 11 secondi (la botola) a 26 (la botte).
- **Un posto lasciato in pace si riempie.** Un'etichetta conta i secondi che mancano. Tolto il buco, quello che c'era dentro torna alla stessa velocità con cui era uscito, un decimo più svelto a Facile e un decimo più lento a Difficile, e chi è libero quando si arriva a un'isola si riempie del tutto. Il gioco è il giro: chi svuotare adesso, chi lasciar riposare, chi tenere pieno per la prossima festa.
- **Il conto è del posto, non del buco.** Un buco grande in una botte vuota pesa quanto uno piccolo: quando i buchi sono troppi, si uniscono e si liberano posti.
- **La festa a bordo.** Ogni posto aperto **quando era pieno** mette una bandierina, e ogni secondo si fanno punti per le bandierine moltiplicate per se stesse. Aprire tre posti in un colpo è uno spettacolo e rende, ma mezzo minuto dopo arrivano tre conti insieme.
- **Il porto in vista.** Quando mancano 17 secondi alla fine, tutti i posti tornano pieni, anche quelli col buco: il viaggio finisce quasi sempre con la festa più grossa.
- **Un buco è una porta.** Quello che esce da un posto entra in quello vicino: sette coppie di posti si parlano (il cannone spara polpette o monete, la vela soffia nell'organetto, i pesci sotto la botola imparano il canto) e danno una bandierina in più. Quattro terzetti sono solo da vedere.
- **Fuori bordo** passa qualcuno, due o tre volte per tratto (nel primo di solito solo la mongolfiera), e lo si vede arrivare da lontano. Dargli un buco lo toglie dalla nave per davvero, e vale 25 punti, 60 alla mongolfiera. Quando a bordo non c'è più posto per i buchi, una mongolfiera in più passa a prenderne uno. Chi resta senza presenta il conto: burrasca, starnuto, casse rubate, un buco grande nello scafo. Per quattro di loro c'è un rimedio a bordo che non costa buchi: la vela per la nuvola, la zuppa per la balena, il cannone per i pirati, l'organetto per lo scoglio.
- **Il mare** accetta sempre, e dopo 25 secondi **restituisce tutto, più uno**, con un gorgo che conta alla rovescia. In porto ogni buco rimasto nel mare costa 25 punti.
- **I buchi nuovi** li fa il picchio clandestino, che prima di beccare si ferma tre secondi sul punto scelto, e qualche volta uno scoglio. Il cannone aperto lo fa scappare; se però non resta niente da fare e c'è un posto pieno che aspetta, una volta per tratto torna coi tappi nelle orecchie e becca lo stesso.

### Ciclo di una partita (poco più di 3 minuti)
Un viaggio sono **quattro tratti di mare** da 36, 40, 44 e 50 secondi, l'ultimo di notte. A Normale si parte con tre buchi e il picchio ne fa 4, 6, 8 e 9 per tratto. Fra un tratto e l'altro il viaggio si ferma davanti a due isole: **lasci un buco su una delle due**, per sempre, e la nave va di là; senza buchi a bordo basta toccarla. Sotto ognuna è disegnato chi si incontrerà, i posti liberi si riempiono, e di solito sale a bordo un posto nuovo. Il viaggio si può lasciare a metà e riprendere dallo stesso punto.

I posti a bordo sono, oltre al formaggio che c'è sempre e tiene tre buchi, sette: botte, tasca della capitana, pentolone, cannone, botola, vela e organetto. Si parte con tre. Fuori bordo sono cinque, mongolfiera postale, nuvola nera, balena, pirati e scoglio, più il mare e uno che non è scritto da nessuna parte. I primi quattro viaggi li presentano una o due cose per volta, dal quinto può capitare tutto.

### Punteggio
- **Festa**: una bandierina fa 1 punto al secondo, due 4, tre 9, cinque 25. L'organetto ne vale due. È quasi tutto il punteggio.
- Tasca della capitana: 5 punti al secondo, e 3 in meno quando è vuota.
- Buco dato a chi passa: 25, alla mongolfiera 60. Ogni tratto finito: 50. Ogni cassa salva in porto: 15, e si parte con 10.
- Con i bot del gioco vero, scarso, medio e bravo fanno circa 2.650, 2.950 e 3.600 punti a Facile, 2.450, 3.000 e 3.400 a Normale, 2.400, 2.700 e 3.200 a Difficile. Chi fa solo le mosse mostrate sullo schermo arriva intorno a 3.100; chi conosce la mossa consigliata in ogni momento, fra 3.500 e 4.000. Una regola fissa sui posti pieni rende circa 2.650 a Facile e molto meno a Difficile. Trofei: 2.000, 3.100 e 3.500. Quanto i bot somiglino a persone vere non è mai stato misurato.
- Il viaggio che capita conta: per un bravo la media va da circa 2.400 a 3.650 a Difficile e da 2.900 a 4.150 a Facile. Conta soprattutto quanti posti salgono a bordo: con sei si fa dal 13 al 24% in più, con quattro dal 17 al 28% in meno. I trofei sono uguali per tutti.
- Record in `navebuca-best-<difficoltà>`.

### Difficoltà
- **Facile**: due buchi alla partenza, da 3 a 6 beccate per tratto (una in più nel secondo viaggio, che altrimenti ha troppi momenti vuoti), acqua a poco più di metà, posti che si riempiono un po' più in fretta. Coi bot arrivano in porto tutti.
- **Normale**: i valori scritti sopra. Arrivano in porto più di nove volte su dieci, il principiante otto.
- **Difficile**: da 5 a 11 beccate per tratto, acqua più svelta di un quarto, pompa e posti un po' più lenti, e il formaggio tiene due buchi. Il principiante arriva in porto sette volte su dieci, il medio otto, il bravo più di nove.

Stare fermi non porta al secondo tratto, o appena. Mettere ogni buco nel primo posto libero rende circa 500 punti, unirli sempre o buttarli sempre in mare ancora meno. Metterli a caso ne rende 1.300 a Facile, 550 a Normale e 400 a Difficile.

### Progressione e imprese
Resta salvato il **Quaderno di bordo**, 24 pagine che la gallina di bordo scrive due per viaggio: i cinque che passano, sette coppie, quattro rimedi, quattro terzetti, tre cose fatte con un buco grande e quella che non è scritta. Ognuna che manca ha un indizio. Resta salvata anche **la carta del mare**: le sei isole ricordano i buchi che ci hai lasciato, e dopo 1, 5 e 12 cambiano. Quella del campanile si fa un coro in fa e alla fine cambia nome. Sono cose da guardare, non vantaggi. Dopo due viaggi c'è il viaggio del giorno, uguale per tutti: non vale per record, trofei e imprese.

Imprese: «Porto asciutto» (arrivare in porto con almeno otto buchi a bordo, i grandi valgono due, e la stiva asciutta), «Pace armata» (dare un buco ai pirati due volte nello stesso viaggio senza mai usare il cannone), «Lascia passare una stella» (nell'ultimo tratto, di notte, bucare il cielo vuoto con almeno sei bandierine aperte).

### Perché diverte
Il primo tocco è già una risata: tiri via il buco, l'acqua smette, e resti lì con un buco in mano. Ogni soluzione è un guaio nuovo messo in un posto più comodo, e la comodità ha un fondo che si vede. Si tengono pieni tre o quattro posti, si aprono tutti insieme e si fa festa, sapendo che il conto arriva. E si guarda volentieri: tutto quello che cola, canta, cade o si affaccia da un buco si vede, anche a volume spento.

### Perché è unico
L'assenza si conserva. Un buco non si ripara e non si perde, passa da una cosa a un'altra, ed è insieme il danno e l'unico attrezzo che hai. Ci sono giochi in cui sei tu la voragine che inghiotte e cresce, e rompicapi con il buco portatile dei vecchi cartoni, usato come porta per arrivare all'uscita. Qui i buchi sono tanti, aumentano, e il gioco è trovare a ognuno un posto dove stia bene.

### Che cosa resta da scoprire
- **Partita 1**: botte, tasca, organetto e vela, e la prima volta che un regalo finisce e arriva il conto.
- **Partita 5**: tutti i sette posti e chiunque può passare. Si capisce che i posti riposano, che due buchi uniti ne liberano uno, e che conviene aprirli insieme quando sono pieni.
- **Partita 20**: si prepara la festa. Si tengono i buchi nel formaggio mentre i posti si riempiono, poi se ne aprono quattro o cinque insieme. Si scelgono le rotte guardando chi si incontra e quale posto sale, e si tiene pieno il rimedio giusto invece di dare via un buco.
- **Partita 50**: i terzetti, come vela più pentolone più cannone, che fa grandinare polpette fino all'orizzonte; i buchi grandi dati alla mongolfiera, alla balena e allo scoglio; e il posto della stella. La carta del mare, a quel punto, è diventata solo tua.

### Direzione artistica 3D low-poly
Un giocattolo di latta e legno laccato su un mare verde bottiglia, con la nave aperta come una casa di bambola. Ogni ponte ha una luce diversa, così i posti si riconoscono da lontano. Il buco è un disco nero con il bordo del materiale che ha bucato: un solo sprite nero e sei bordi. Ogni posto ha due stati, pieno e vuoto, e il livello di quello che resta è disegnato dal canvas, sempre nello stesso modo: un anello attorno al buco che si consuma, e che torna a chiudersi quando il posto riposa. I marinai sono tre, con due pose e la faccia che cambia; le conseguenze (acqua, monete, note, raggi) le disegna il canvas con poche particelle. La nave non si ridisegna: è un'immagine sola con sopra i pezzi che cambiano.

### Modelli 3D

- **La nave in spaccato**: Nave panciuta di profilo, larga 3,4 e alta 4,2 con l'albero, scafo rosso lacca #C43A31 con fascia avorio, interno in legno miele #D9A05B, aperta davanti su tre livelli: coperta, sottocoperta, stiva, ognuno con la sua luce. Riga rossa del livello massimo dipinta nella stiva. Pezzi separati: vela avorio #F5EBD3 gonfia e floscia, catena dell'àncora, pompa a leva in 2 pose, fila di bandierine per il contatore della festa. Versione più larga e bassa per l'orizzontale.
- **I buchi e i posti di bordo**: Buco: disco nero #15100E un poco schiacciato, piccolo (0,35) e grande (0,6), con sei bordi intercambiabili (legno, stoffa, metallo, nuvola, acqua, formaggio). Posti, un oggetto ciascuno negli stati pieno e vuoto: forma di formaggio #F4C542 in tre stati, botte cerchiata, cassa del carico, amaca a righe tesa e strappata, cannone d'ottone tozzo, pentolone di rame, organetto rosso e verde acqua, cappello del capitano appeso, giacca con tascone gonfio e floscio. Alti da 0,5 a 0,9.
- **Equipaggio e chi passa**: Capitana tonda con giacca blu #234E70 e tascone, 3 pose (comanda, stupita, conta le monete). Tre marinai alti 0,9 uguali di corpo e diversi di berretto, 2 pose (pompa, canta) più una dormiente e una faccia imbronciata. Picchio clandestino rosso e nero con fagottino, 2 pose. Due topi, gallina di bordo. Fuori: balena raffreddata grigio azzurra #7FA7B5 larga 2,6 con sciarpa, 2 facce; nave pirata piccola con capitano dal cappello enorme; mongolfiera postale; gabbiano che porta le lettere.
- **Mare, cielo e isole**: Tre strisce di onde a piani netti verde vetro #1F8A7D, #156A63 e #0E4A4A che scorrono in orizzontale, sprite ripetibili. Nuvola nera imbronciata e nuvola rosa contenta, larghe 1,4, ciascuna anche nella versione bucata col raggio. Scoglio con faccia da dormiglione, gorgo visto di tre quarti. Sei isole piccole larghe 1,6: campanile, vulcanetto coi panni stesi, mulino, faro storto, mercato, porto con lanterne. Luna sottile. Carta del mare in pergamena #EAD9B0 con cornice.

**Palette**: «Latta sul mare verde», laccata, da giocattolo antico: verde vetro #1F8A7D, verde abisso #0E4A4A, rosso lacca #C43A31, avorio vela #F5EBD3, legno miele #D9A05B, blu giacca #234E70, giallo formaggio #F4C542, rame #B8693D, grigio balena #7FA7B5, pergamena #EAD9B0. Il nero #15100E è riservato ai buchi: nient'altro sullo schermo è altrettanto nero.

## Le quinte cinque, già diventate giochi

Anche queste cinque sono giochi della raccolta. Restano le schede di progetto, con le regole aggiornate a come funzionano davvero, e i modelli 3D.

![Le quinte cinque scene e i modelli](modelli-3d/anteprima-5.jpg)

- ✅ **Sottile, per Favore!** ([fatto](games/sottile-per-favore/)): Fai andare la lama avanti e indietro col pollice: se passi svelto viene un velo, se aspetti viene una bistecca, e ogni cliente ha i suoi gusti.
- ✅ **La Coperta è Corta** ([fatto](games/la-coperta-e-corta/)): Trascini una coperta troppo piccola su un lettone pieno di gente che si gira, decidendo ogni momento chi può restare al freddo ancora un po'.
- ✅ **Balla sul Tronco** ([fatto](games/balla-sul-tronco/)): Fai girare il tronco in un verso o nell'altro finché chi ci sta sopra con te sbraccia, balla e fa splash.
- ✅ **Tieni l'Ombrello!** ([fatto](games/tieni-l-ombrello/)): Tieni premuto per planare con l'ombrello, lascia per cadere in picchiata, e riaprilo prima che la velocità lo rovesci.
- ✅ **Incarta e Rotola** ([fatto](games/incarta-e-rotola/)): Fai rotolare una scatola appiccicosa sui ritagli di carta: ogni lato nudo che si appoggia si prende il suo pezzo, e i ritagli sono contati.

## Sottile, per Favore!

**✅ È diventato un gioco:** [games/sottile-per-favore](games/sottile-per-favore/) (scheda Telefonino della Sala Giochi).

**Genere**: Ritmo e tempismo: un'affettatrice a mano, un salame che scende sempre e clienti pignoli · **id**: `sottile-per-favore` · **prefisso**: `finefetta` · **modelli**: [modelli-3d/sottile-per-favore](modelli-3d/sottile-per-favore/)

![Scena di Sottile, per Favore!](modelli-3d/sottile-per-favore/scena.png)

### Gancio
La vecchia affettatrice rossa della salumeria Orsolina ha un difetto: il salame scende da solo e non si ferma mai. Tu fai andare la lama di qua e di là col pollice. Passi svelto e la fetta è un velo che plana sulla carta, aspetti e viene giù un mattone con un tonfo. «Sottile, per favore», dice la contessa. «Fammi una soletta da scarpone», dice il muratore. E sotto il banco il cane Etto spera che tu sbagli.

Nella raccolta «Affettafrutta» taglia al volo frutta lanciata, con fendenti liberi: qui il taglio è sempre lo stesso e il gioco sta nel **tempo fra un taglio e l'altro**. «Boscaiolo» tocca a destra o a sinistra per schivare i rami, «Il Fabbro» batte a ritmo su un ferro caldo, «Fermati in Tempo» chiede un solo arresto per volta. «Pizze a Fette» insegna le frazioni, «Il Metro del Falegname» misura senza fretta, «Pizzeria Svelta» e «Sushi Girevole» sono gestione di ordini. Fra le idee e le venti schede già scritte nessuna affetta qualcosa. Qui ogni taglio finisce una fetta e nello stesso istante comincia quella dopo, quindi il ritmo lo scrive il giocatore.

### Come si gioca (verticale, un pollice)
L'affettatrice sta nei due terzi alti. Il salame scende in verticale dalla tramoggia, la lama è orizzontale al centro e la fetta che si sta formando sporge sotto la lama, di profilo e ingrandita. Il pollice lavora nel terzo basso, sul marmo vuoto: non copre mai la fetta. C'è **un gesto solo**.
- **Tagliare**: scorri di lato, in un verso o nell'altro. La lama passa e la fetta cade. Bastano 12 punti di dito, e il taglio vale da quell'istante, senza ritardi. Se non alzi il dito, ogni cambio di verso deciso è un altro taglio; riportare il pollice al centro piano non taglia, e continuare nello stesso verso non taglia due volte. «Deciso» si misura sul colpo di prima, uguale nei due versi dello schermo: chi taglia sempre nello stesso verso può tornare indietro con calma, e chi ha la mano lenta taglia lo stesso. Se un ritorno troppo svelto taglia, o se il dito va troppo piano per tagliare, il cartello lo dice. Il gesto naturale è un va e vieni.
- **Leggere lo spessore**: accanto alla fetta che cresce c'è una **fascia colorata**, ferma, disegnata alla stessa scala. Se tagli mentre il bordo basso del salame è dentro la fascia, la fetta è buona. È tutta lì la regola: quello che si vede è quello che conta.
- **Leggere l'ordine**: sulla carta sono disegnate le sagome delle fette chieste, nell'ordine. Si vede sempre anche quella dopo, perché la fascia cambia posto appena tagli.
- La consegna è automatica quando l'ordine è completo: niente pulsanti.
- **In orizzontale** la macchina occupa il centro a tutta altezza, il cliente sta a sinistra e il pollice lavora a destra; della bottega resta una striscia.
- **Tastiera**: frecce sinistra e destra tagliano, Spazio anche; la tolleranza ai bordi della fascia è un po' minore che col dito, perché un tasto non sbaglia mai il gesto.
- **Prima partita**: lezione di circa 30 secondi con tre cose: quattro veli, una bistecca, due spaghi.

### Le regole che contano
Il salame scende di 9,5 unità al secondo all'inizio del turno e di 12,5 alla fine, a Normale; la crescita è regolare, cliente dopo cliente. Un'unità vale circa 5 punti di schermo, quindi la fascia più stretta è alta una ventina di punti.
- **Velo**: da 3,5 a 7,5 unità, cioè circa mezzo secondo di attesa.
- **Fetta giusta**: da 9 a 13,5, circa un secondo.
- **Bistecca**: da 17 a 22,5, circa due secondi.
- A 28 unità il pezzo si stacca da solo e fa tonfo: è una fetta sbagliata. Stare fermi quindi non conviene.
- **Fetta sbagliata**: se è troppo sottile la prende il ventilatore e finisce in faccia al cliente; se è troppo grossa sfonda la carta e la mangia Etto. La scena dice da che parte si è sbagliato. L'ordine non avanza e la stessa sagoma resta da fare.
- **Spago**: dal quarto cliente, nel salame si vede scendere un giro di spago con largo anticipo. Quando finirebbe dentro la fetta chiesta, la fascia diventa **a righe** e la regola è una sola: **taglia appena lo spago è passato**. Lo scarto va al cane e vale un premio, poi torna la sagoma che c'era. Tagliare prima che passi è un ritaglio: non è uno sbaglio e non vale niente, e lo spago resta lì, più vicino. Tagliare oltre la fascia a righe è una fetta sbagliata.

Tre fette sbagliate nello stesso ordine e il cliente se ne va offeso: un **reclamo**. Al terzo reclamo Orsolina abbassa la saracinesca.

### Ciclo di una partita (circa due minuti)
Un turno di **12 clienti**: sei fette ai primi tre, otto ai quattro dopo, nove agli ultimi cinque. Fra un cliente e l'altro passano 1,2 secondi: il salume nuovo entra già in discesa, e la sua prima fascia è già disegnata. Non c'è un tempo che scade, perché il ritmo lo dà il salame: un turno completo dura circa 120-130 secondi a Normale, 145-155 a Facile e 85-90 a Difficile.

Otto clienti possibili, ognuno con un disegno di fette da riconoscere: la **contessa** (tutti veli), il **muratore** (giuste e bistecche), le **gemelle** (velo e bistecca alternati), il **bambino** (sempre più grandi, poi daccapo), il **farmacista** (tutte giuste), la **nonna** (tre uguali e una diversa), il **turista** (mescolato), il **vigile** (coppie). Quattro salumi cambiano passo in modo visibile: salame normale, mortadella larga e lenta (−12%), speck piccolo e svelto (+12%), coppa normale ma che può avere due spaghi. Clienti, disegni e salumi si mescolano a ogni partita.

### Punteggio
- Fetta buona: 20 punti. Nel terzo centrale della fascia: 35.
- **Ventaglio**: ogni quattro fette buone di fila si aprono a ventaglio sulla carta: +60, poi 20 in più per volta fino a 120. Una fetta sbagliata lo azzera, e anche la pausa a metà di una fetta; il cambio di cliente e gli spaghi no.
- Spago tolto: +60.
- Cliente servito: 100. Senza una fetta sbagliata: altri 100. Se era pignolo (solo a Difficile): altri 100.
- Con il bot del gioco vero, a Normale un giocatore scarso fa circa 5.800 punti, uno medio 7.300 e uno bravo 8.000. Trofei: 4.000, 6.500 e 7.500.
- Record in `finefetta-best-<difficoltà>`.

### Difficoltà
- **Facile**: discesa da 8 a 9,5 unità al secondo, fasce più larghe del 15%, quattro sbagli per ordine e quattro reclami, spaghi dal sesto cliente.
- **Normale**: i valori scritti sopra. Chi è alle prime armi finisce il turno più di otto volte su dieci.
- **Difficile**: discesa da 10,5 a 15,5, fasce più strette del 22%, spaghi dal secondo cliente. Si adatta a chi gioca: ogni cliente servito senza sbagli rende il salame più svelto (fino a 19) e la fascia un po' più stretta, e arrivano i **clienti pignoli**, che sopportano due sbagli invece di tre e valgono 100 punti in più; ogni reclamo fa rallentare. Così chi è alle prime armi serve circa sette clienti e finisce il turno una volta su sette, un giocatore medio una volta su due, uno bravo quasi nove volte su dieci.

Le strategie pigre non rendono: chi scorre a raffica, a ritmo fisso, a caso o sta fermo serve in media meno di un cliente a tutte le difficoltà.

### Progressione e imprese
I clienti serviti in totale aprono quattro posti: Salumeria Orsolina, Mercato coperto (20 clienti), Sagra del salame (55), Vagone ristorante (110, dove il vagone dondola attorno ma macchina e fascia restano ferme). I punti sono uguali in tutti. C'è il turno del giorno, uguale per tutti. Si sbloccano quattro volani estetici: smalto rosso, ottone (10 clienti), margherita (35), pizza (80).

Imprese: «Ci si legge il giornale» (dodici veli di fila nel terzo centrale, anche con altre fette in mezzo), «Niente per Etto» (un turno intero senza una fetta troppo grossa), «Di spago buono» (sei spaghi di fila tolti al primo colpo).

### Perché diverte
Il va e vieni prende il pollice in due secondi, e ogni passata lascia qualcosa: una fetta che si arriccia, vola, si posa. La sorpresa viene dopo: la parte difficile non è correre, è **aspettare**. Dopo sei veli la mano vuole andare, e proprio lì il muratore chiede una bistecca. Gli sbagli sono sempre più buffi dei successi, ma il ventaglio che si apre fa venire voglia di non sbagliare. A volume spento bastano il bordo del salame e la fascia.

### Direzione artistica 3D low-poly
Bottega degli anni Cinquanta vista di fronte: marmo bianco, smalto rosso, ottone, luce piena di mezzogiorno. La macchina è l'unica cosa lucida e satura, il fondo resta chiaro e poco contrastato. Il salume che scende è uno sprite lungo tagliato dal canvas alla quota della lama, quindi serve una sola immagine per tipo; la fetta in formazione e la fascia sono disegnate alla stessa scala. Il mucchio sulla carta usa sempre gli stessi sprite di fetta, al massimo nove. Nessun effetto a tutto schermo.

### Modelli 3D

- **Affettatrice e mani di Orsolina**: Macchina a gravità larga 2,6 e alta 3, smalto rosso #C62828 con filetti crema #FFF3DC, base di ghisa #3A3F45, tramoggia verticale aperta davanti. Lama tonda d'acciaio #D5DDE2 di diametro 1,7, separata, in 4 fotogrammi di riflesso (gira nel canvas). Carrello come sprite a parte che scorre di lato. Volano a cinque razze di diametro 1,2 in 4 versioni estetiche (rosso, ottone #C9983F, margherita, pizza). Mano di Orsolina con guanto bianco sulla manopola, 2 pose (ferma, spinta). Righello d'ottone accanto alla fetta; la fascia colorata, piena o a righe, la disegna il canvas.
- **Salumi, fette e carta**: Quattro salumi lunghi da far scendere, un solo sprite verticale ciascuno, alto 4: salame bordeaux #9E2B3A con grasso #F4D9CF, largo 0,9; mortadella rosa #F2A7A0 con pistacchi #8DB255, larga 1,4; speck #B5483F con bordo scuro #5A2A22, largo 0,7 e squadrato; coppa marmorizzata, larga 0,8. Giro di spago #E8D3A0 come anello separato. Fette di profilo in 3 spessori per tipo e fette viste dall'alto in 2 pose (piana, arricciata), fetta in volo in 2 pose, scarto con lo spago. Carta oleata #F7EED8 aperta, sfondata e pacchetto chiuso con spago.
- **Clienti ed Etto il cane**: Otto clienti a mezzo busto alti 1,3, un corpo e 3 facce sovrapponibili ciascuno (attesa, felice, offeso con la fetta in faccia): contessa con collo di pelliccia lilla, muratore col cappello di carta, gemelle con un solo cappotto a quadri, bambino che spunta dal banco, farmacista in camice, nonna col fazzoletto, turista col cappello di paglia, vigile col fischietto. Etto: bastardino tozzo lungo 1,1, pelo miele #C98B4A con macchia bianca e orecchio piegato, 4 pose (spera, salta, mastica, pancia all'aria). Orsolina a mezzo busto, robusta, chignon grigio e grembiule, 3 pose (applauso, braccia conserte, saracinesca).
- **Bottega e altri tre posti**: Fondali quasi piatti con metà alta libera. Salumeria: banco di marmo #F3F1EC con vene grigie #D5D3CE, piastrelle bianche con una fila rossa, ganci con pochi salumi in ombra, ventilatore da soffitto. Mercato coperto: arcate di ferro verde bottiglia e luce dall'alto. Sagra: tendone a righe, festoni, balle di paglia. Vagone ristorante: finestrini con campagna che scorre lenta, lampade d'ottone. Il piano di marmo in primo piano, dove lavora il pollice, è comune a tutti e quattro. Saracinesca per il finale.

**Palette**: «Mezzogiorno in bottega», smalto lucido anni Cinquanta: rosso smalto #C62828, crema #FFF3DC, marmo #F3F1EC, venatura #D5D3CE, rosa mortadella #F2A7A0, bordeaux salame #9E2B3A, verde bottiglia #1F4D3A, ottone #C9983F, acciaio #D5DDE2, ghisa #3A3F45. Il giallo senape #F5B700 è riservato alla fascia dello spessore.

## La Coperta è Corta

**✅ È diventato un gioco:** [games/la-coperta-e-corta](games/la-coperta-e-corta/) (scheda Telefonino della Sala Giochi).

**Genere**: Equilibrio buffo e scelte lampo: una coperta sola per tutto il lettone · **id**: `la-coperta-e-corta` · **prefisso**: `copertacorta` · **modelli**: [modelli-3d/la-coperta-e-corta](modelli-3d/la-coperta-e-corta/)

![Scena di La Coperta è Corta](modelli-3d/la-coperta-e-corta/scena.png)

### Gancio
In baita la stufa si è spenta. Nel lettone dormono il nonno lunghissimo, la zia coi bigodini, la bambina, il papà e il cane, e la coperta è una sola. La tiri su e spuntano i piedi, la tiri a destra e la zia resta fuori. Ogni pezzo scoperto diventa lilla, poi azzurro, poi trema, e quando non ne può più qualcuno si sveglia e starnutisce. Devi arrivare all'alba prima che accendano la luce.

Nella raccolta «Piatti Roteanti» è il più vicino per le cose che peggiorano tutte insieme, ma lì si aiuta un palo alla volta e aiutarne uno non toglie niente agli altri: qui ogni spostamento **scopre qualcuno**. «Tutti a Letto al Grand Hotel» lancia gli ospiti con l'onda di un tappeto, «Battaglia di Cuscini» è una lotta sul lettone, «Il Gatto in Grembo» allunga un braccio senza svegliare un gatto. «Stendi il Bucato» appende i panni, «Teatro d'Ombre» copre sagome da fermo e senza fretta. Fra le idee «La Corsa dei Letti» è una gara di spinta. Nessun gioco fa spostare una superficie troppo piccola sopra corpi che si muovono.

### Come si gioca (verticale, un pollice)
Il lettone è visto dall'alto e occupa quasi tutta la larghezza, con i cuscini in alto e la pediera in basso. **Un gesto solo: trascinare la coperta.**
- **Prendere e tirare**: appoggi il dito in un punto qualunque e trascini. La coperta si sposta di quanto si sposta il dito, dritta, senza girare. Vale anche se il dito è fuori dalla coperta, quindi il pollice può restare in basso e un tocco non è mai a vuoto.
- **Girarla**: ai quattro angoli c'è una **nappa** grande, con una zona di presa larga una cinquantina di punti. Se prendi una nappa la coperta la segue e intanto gira, come una coperta vera tirata per un angolo, fino a 35 gradi. Quando passa vicino allo zero si raddrizza da sola. Solo le nappe fanno girare: non succede mai per sbaglio.
- **Il dito non nasconde niente**: sta sopra la coperta o sul bordo basso del letto, e quello che conta è ciò che resta fuori.
- **Leggere il freddo**: di ogni dormiente contano due parti, **spalle** e **piedi**, disegnate grandi. Coperta vuol dire che il centro di quella parte è sotto la stoffa: un puntino bianco lo segna, e sparisce sotto la coperta proprio in quel momento. Il colore dice quanto freddo ha: rosa, lilla, azzurro. Da due terzi in su la parte trema.
- **In orizzontale** il letto sta di traverso, con i cuscini a sinistra: le misure sono le stesse, la stanza diventa una striscia ai lati e il pollice può trascinare da qualunque punto.
- **Tastiera**: frecce (o WASD) per spostare, Q ed E per girare. Coi giocatori simulati rende più o meno come il dito, un po' meno in mano a chi è bravo.
- **Prima partita**: lezione di circa mezzo minuto, fino a un minuto per chi sbaglia, in quattro parti: coprire un piede, girare la coperta da una nappa per coprire il nonno intero, spostarsi quando qualcuno cambia posa, fare a turno fra due che hanno freddo.

### Le regole che contano
- **Il freddo** va da 0 a 100: scoperti sale di 8 al secondo all'inizio della notte e di 11,8 verso l'alba, coperti scende di 28. Un piede caldo dimenticato resiste da otto a dodici secondi. Appena coperta una parte smette di gelare, ma il calduccio arriva in pieno solo dopo 1,2 secondi, e per riscaldarla del tutto ce ne vogliono più di quattro: passare di corsa sopra tutti, o inseguire sempre chi ha più freddo, non basta.
- **La coperta** copre poco più di un terzo del letto (2,2 x 1,8 su 3 x 3,6), quindi non c'è una posizione buona per tutti: conta l'ordine in cui si fanno i torti.
- **Le pose cambiano**: ogni 6 secondi circa qualcuno si gira. Lo dice **1,2 secondi prima**: borbotta e una sagoma tratteggiata mostra esattamente dove finiranno spalle e piedi. Le pose sono tre: disteso, rannicchiato (spalle e piedi vicini, comodissimo) e di traverso, coi piedi in casa del vicino.
- **I caratteri** si vedono dal corpo: il nonno è lunghissimo e quando è disteso non ci sta mai tutto, ma ha i calzettoni (freddo più lento del 20%); il cane è corto e freddoloso (+25%); la bambina è corta; papà e zia sono di misura normale e distesi ci stanno appena.
- **Lo strattone**: due volte per notte qualcuno tira la coperta dalla sua parte. Un secondo e mezzo prima un lembo si alza e una freccia di pieghe mostra dove arriverà; la coperta si sposta proprio di quel tanto. Non si può impedire, si può prevedere e correggere.
- **I sogni infreddoliti**: quando per un paio di secondi non serve fare niente, sul lenzuolo si posa un sogno (pecora, dolce, barca, osso), vicino alla coperta. Tenerlo coperto per 0,8 secondi vale punti; dopo 5 secondi svanisce. Così i momenti senza una mossa utile, che nelle prime simulazioni arrivavano a dodici secondi, non superano i cinque.

Quando una parte arriva a 100 il dormiente si sveglia offeso, starnutisce e si riaddormenta con quella parte a 30: è una **svegliata**. Per un secondo e mezzo dopo non se ne può svegliare un altro. Alla quinta accendono la luce e la notte finisce.

### Ciclo di una partita (90 secondi)
Una notte, con la finestra che passa dal blu all'alba e fa da orologio. Si comincia in **tre**, già un po' infreddoliti, così c'è subito qualcosa da coprire: al secondo 15 si infila nel letto il quarto, al secondo 40 il cane. Ognuno arriva da un lato del letto con 3 secondi di preavviso e il posto già segnato. Chi c'è, in che ordine, quali pose e quali strattoni cambiano a ogni partita. Un controllore gioca ogni notte prima di darla: scarta quelle che non si possono finire senza svegliate e quelle che si passerebbero senza guardare. All'inizio basta uno spostamento ogni tanto, alla fine si muove la coperta quasi di continuo: la difficoltà sale un gradino alla volta. Se si arriva all'alba, la foto finale mostra il letto com'è finito.

### Punteggio
Valori a Facile / Normale / Difficile, dove sono diversi.
- Ogni secondo, 8 / 10 / 12 punti per ogni dormiente con spalle e piedi tutti e due coperti.
- **In extremis**: una parte che ha superato 80 e viene riscaldata fino a tornare rosa (sotto 20) senza svegliare nessuno: +40. Coprirla per un attimo non basta, così non conviene lasciarla gelare apposta.
- **Tutti al caldo**: nessuna parte oltre 60 per 5 secondi di fila: +50 / +80 / +100, e il conto riparte.
- Ospite nuovo accolto sotto la coperta entro 3 secondi dall'arrivo: +60.
- Sogno infreddolito coperto: +50.
- Alba: 200 / 300 / 400, più 100 / 200 / 250 per ogni svegliata non usata.
- Coi giocatori simulati, scarso, medio e bravo fanno a Facile circa 1.750, 2.050 e 2.500 punti, a Normale 1.750, 2.800 e 3.350, a Difficile 1.500, 2.450 e 3.850. Trofei: 1.600, 2.800 e 3.800. Quanto somiglino a persone vere non è mai stato misurato: vanno ricontrollati giocando.
- Record in `copertacorta-best-<difficoltà>`.

### Difficoltà
- **Facile**: coperta più grande del 10%, freddo da 7,8 a 11 al secondo e riscaldamento a 24, pose ogni 7 secondi, quattro nel letto, 6 svegliate.
- **Normale**: i valori scritti sopra, 5 svegliate.
- **Difficile**: coperta più piccola dell'8%, freddo da 8,45 a 12,45 al secondo, pose ogni 5 secondi, 5 svegliate.

Nella simulazione un giocatore scarso arriva all'alba tre volte su quattro a Facile, una su cinque a Normale e quasi mai a Difficile; uno medio quasi sempre a Facile, tre volte su quattro a Normale e quasi due su cinque a Difficile; uno bravo quasi sempre a Facile e a Normale e più di quattro su cinque a Difficile. Con riflessi e decisioni 1,4 volte più lenti lo scarso scende a una su tre a Facile e quasi a zero altrove, il medio a due su cinque a Normale e una su cinque a Difficile. Stare fermi fa accendere la luce in media fra i 18 e i 31 secondi, andare su e giù a tempo attorno ai 30, e spostare la coperta a caso non arriva mai all'alba.

### Progressione e imprese
Le notti danno lune: due per un'alba, una se la luce si accende dopo almeno 45 secondi. Le lune aprono quattro letti: Baita, Tenda da campeggio (5 lune), Cuccetta della nave (14: a ogni onda, annunciata prima, la coperta scivola piano di lato), Castello con baldacchino (28: spiffero da una finestra, e il lato vicino si raffredda di più, segnato sul lenzuolo). I punti sono uguali in tutti. C'è la notte del giorno, uguale per tutti, con un punteggio suo: si può rifare a memoria, quindi non vale per record, trofei e imprese. Si sbloccano quattro coperte estetiche: a rombi (20 sogni coperti), a quadri (40 volte tutti al caldo), a pecore (15 salvataggi in extremis), a spicchi d'agrume (6 albe).

Imprese: «Sogni d'oro» (un'alba senza svegliate), «Per un piede» (un'alba con tre salvataggi in extremis e al massimo due svegliate: senza questa condizione la prendeva soprattutto chi giocava male), «Tutti sotto» (quattro dormienti coperti da capo a piedi per due secondi di fila: con cinque non ci si riesce, la coperta è corta davvero; a Facile, dove in tutto sono quattro, l'occasione capita di rado).

### Perché diverte
È un proverbio che tutti hanno vissuto, e si capisce in un secondo. Poi si scopre che è un gioco di decisioni: il nonno può aspettare, il cane no, e se la zia si rannicchia si libera mezzo letto. Il momento migliore è trovare l'angolo storto che salva due piedi lontani con la stessa punta di stoffa. Ogni errore si vede arrivare, colore dopo colore, e la foto dell'alba è ogni volta un disastro diverso. Funziona tutto a volume spento.

### Direzione artistica 3D low-poly
Notte di montagna vista dall'alto: tutto è blu e quieto, tranne la coperta patchwork e i corpi rosa. Una lama di luce tiepida entra dalla porta. La coperta è uno sprite rigido ruotato e spostato dal canvas, con un'ombra e i soli bordi mossi da poche curve: niente stoffa simulata né grandi superfici ricalcolate. Il tremolio è un piccolo spostamento, il colore del freddo una tinta su spalle e piedi, che sono sprite separati. La finestra cambia colore con una dissolvenza.

### Modelli 3D

- **Coperta e lettone**: Coperta patchwork vista dall'alto, 2,2 x 1,8, spessa 0,08 con bordi bombati e una nappa grossa zafferano a ognuno dei quattro angoli, rombi corallo #E8604C, zafferano #F2B33D, crema #FBEBD0 e petrolio #1F7A83; 4 fantasie estetiche con la stessa forma. Lembo alzato per lo strattone come pezzetto separato. Lettone di larice #8A5A3B largo 3 e lungo 3,6 con testiera scolpita a cuori, pediera bassa, lenzuolo azzurro notte #3C5A94 liscio e senza motivi, cinque cuscini panna.
- **I dormienti**: Cinque dormienti visti dall'alto, ognuno in 3 pose di tronco (disteso, rannicchiato, di traverso) da specchiare, più testa separata con 3 facce (dorme, brivido, sveglio e offeso); spalle e piedi sono sprite a parte da tingere. Nonno lungo 2,6, baffi bianchi, berretto da notte e calzettoni verdi #5E8C61. Zia coi bigodini #F08A9B, 2,1. Papà tondo in pigiama a righe, 2. Bambina con le trecce in un pigiamone col cappuccio a orecchie, 1,4. Cane bassotto peloso color nocciola #B9804E, 1,2, con copertina arrotolata in bocca all'arrivo. Sono tutti vestiti, con pigiami o camicie da notte accollati e a maniche lunghe, di colori diversi. Pelle rosa #F6B9A6; il freddo tinge maniche, mani, viso e piedi e va verso lilla #A99BE0 e azzurro #5FB4F0.
- **Disturbi e segnali**: Mano che afferra il lembo in 2 pose (prende, tira), starnuto a fumetto in 2 fotogrammi, bolla di sogno con quattro disegnini (pecora, dolce, barca, osso), lampada da comodino spenta e accesa, stufa di ghisa spenta con un ghiacciolo, sveglia a campanelle. Sagoma tratteggiata della posa futura, bordini, pieghe a freccia e brividi li disegna il canvas.
- **Baita e altri tre letti**: Cornici attorno al letto viste dall'alto, basse e scure. Baita: assi di legno, tappetino, pantofole spaiate, finestra con neve in 2 stati di luce (notte, alba). Tenda da campeggio: telo arancio, zaini, lanterna, materasso gonfiabile. Cuccetta della nave: pareti panna con rivetti, oblò con l'onda in 3 posizioni. Castello: pietra, tende di velluto prugna ai quattro angoli, finestra a sesto acuto con lo spiffero. Ogni posto cambia solo cornice, testiera e lenzuolo.

**Palette**: «Notte in baita», blu profondo con una sola isola di colori caldi: blu notte #16264D, blu lenzuolo #3C5A94, azzurro neve #CFE3F7, legno di larice #8A5A3B, corallo #E8604C, zafferano #F2B33D, crema #FBEBD0, petrolio #1F7A83, rosa pelle #F6B9A6, alba pesca #FFC49B. Il lilla #A99BE0 e l'azzurro gelo #5FB4F0 sono riservati al freddo.

## Balla sul Tronco

**✅ È diventato un gioco:** [games/balla-sul-tronco](games/balla-sul-tronco/) (scheda Telefonino della Sala Giochi).

**Genere**: Duello di equilibrio e finte: due avversari in piedi sullo stesso tronco che gira nell'acqua · **id**: `balla-sul-tronco` · **prefisso**: `ballatronco` · **modelli**: [modelli-3d/balla-sul-tronco](modelli-3d/balla-sul-tronco/)

![Scena di Balla sul Tronco](modelli-3d/balla-sul-tronco/scena.png)

### Gancio
Finale della sagra del fiume. Due avversari in piedi sullo stesso tronco che galleggia, e chi cade in acqua ha perso. Il boscaiolo Berengario, baffoni e mutandoni rossi, sfida un castoro, due gemelli in un cappotto solo e un'orsa in tutù. Il tronco gira sotto i piedi di tutti e due: tu lo lanci, lo inverti, lo rilanci, finché l'altro parte con le braccia a mulinello.

Nella raccolta «Braccio di Ferro» e «Tiro alla Fune» sono duelli di forza a ritmo; qui non c'è una forza da vincere, conta **cambiare velocità quando l'altro non guarda**. «Funambolo» corregge la propria inclinazione con un'asta, senza avversari. «Trottole in Arena» e «Autoscontri» spingono fuori per urto, «Clown del Circo» salta da una palla all'altra, «Boscaiolo» usa il tronco per tagliarlo, «Rana in Fuga» ci salta sopra. Fra le idee, «Il Palio delle Botti» è una corsa di spinta. Nessun gioco ha una superficie condivisa che i due avversari fanno girare sotto i piedi dell'altro.

### Come si gioca (verticale, un pollice)
Il tronco attraversa lo schermo da sinistra a destra, a due terzi d'altezza, visto da davanti e un po' dall'alto: Berengario a sinistra, l'avversario a destra, rivolti verso di noi. Il pollice lavora sotto, sull'acqua. Due gesti, che sono lo stesso nei due versi:
- **Scorri in su**: il tronco gira verso il fondo, come una pagina. I piedi dell'altro scappano indietro e lui pende **verso di noi**.
- **Scorri in giù**: il tronco gira verso di noi, e lui pende **verso il fondo**.
- Ogni scorrimento vale una **spinta** e cambia la velocità di uno scatto, da 3 in un verso a 3 nell'altro. Corto o lungo è uguale, bastano 15 punti (14 in orizzontale), in qualunque punto dello schermo, e per ridarne un'altra non serve alzare il dito: tornare indietro non conta mai, e ripartendo la spinta è nuova; dopo una sosta il dito vale in tutti e due i versi, come appena appoggiato. Tenere fermo il dito non fa niente, e prima del gong le spinte non contano. Se nessuno spinge, il tronco perde uno scatto ogni 1,2 secondi.
- **In orizzontale** il tronco è più lungo e sta al centro a piena larghezza, con i due personaggi alti metà schermo; si scorre in qualunque punto, la riva è una striscia.
- **Tastiera**: freccia su e freccia giù (o W e S), una pressione una spinta.
- **Prima partita**: lezione di circa 20 secondi (40 per chi sbaglia molto) in quattro parti: spingere, spingere ancora dalla parte dove l'altro pende, aspettare il saluto, andare dietro alla sua mossa.

### Le regole che contano
- **L'inclinazione è tutto.** Va da 0 a 100 nei due versi e non c'è una barra: è il corpo stesso, in cinque pose (verso il fondo si torce anche di lato, perché di fronte la schiena all'indietro non si vede), con l'ombra sull'acqua che esce dal tronco. A 100 si cade. Col tempo ci si raddrizza, piano: 5 al secondo.
- **Conta se guarda.** L'avversario alterna occhi bassi sul tronco e saluti al pubblico. Se guarda i piedi una spinta gli dà 6 di inclinazione e fa inciampare Berengario; se saluta 26. Quando saluta ha la testa alta e la mano in aria: si vede da lontano.
- **Due colpi e si riprende.** Alla seconda spinta presa mentre saluta, abbassa gli occhi di scatto. Un saluto solo quindi lo porta a pendere forte ma non lo butta giù: bisogna tenerlo storto fino all'occasione dopo.
- **Spingi dove già pende.** Due spinte nello stesso verso si sommano, due opposte si annullano. Ma il tronco ha solo tre scatti per verso: chi va sempre in su si ritrova al massimo e una spinta in più fa inciampare lui. Quindi si lavora di posizione: prima si porta il tronco da una parte, poi si affonda.
- **Il fiato.** Tre bottoni d'ottone sui mutandoni: ogni spinta ne spegne uno, e se ne riaccende uno al secondo circa. Scorrere senza fiato non spinge, e Berengario inciampa dalla parte dove già pende (28 a Facile, 23 a Normale, 8 a Difficile). Così la raffica butta giù chi la fa.
- **Le sue mosse.** Anche lui spinge, di solito dalla parte dove tu già pendi. Un secondo prima smette di salutare, piega le ginocchia, il braccio indica il verso e sul tronco si accende una freccia. **Vagli dietro**: scorri nello stesso verso prima che spinga e le gambe tengono il passo (6 di inclinazione a Facile, 15 a Normale, 38 a Difficile, e non consuma fiato). Altrimenti ne prendi 40, 57 o 68. I valori cambiano un po' da un avversario all'altro e crescono col posto in tabellone. Subito dopo la sua spinta saluta sempre il pubblico, credendo di averti buttato giù: è il momento buono.
- **Niente attese.** Fra un saluto e una mossa passa al massimo un secondo o poco più: non resta mai fermo a lungo.
- **Il tronco si consuma.** Dopo 15 secondi di ripresa la corteccia si stacca, il tronco dimagrisce a vista e ogni spinta conta l'8% in più per ogni secondo che passa, per tutti e due: nessuna ripresa resta in stallo.

### Ciclo di una partita (circa 2 minuti)
Quattro avversari, scelti e ordinati ogni volta fra sei; ognuno va buttato in acqua **due volte**. Una ripresa dura di solito 5-25 secondi e la risalita 2, durante i quali si vede già chi arriva dopo e il suo cartello. Il primo è sempre postino, fornaia o gemelli. Berengario può cadere tre volte (due a Difficile); alla successiva il fiume se lo porta via e la partita finisce.

Ogni avversario ha un vizio che si legge:
- **Castoro**: spinge due volte di fila nello stesso verso, e prima alza la coda due volte; vanno seguite tutte e due, anche con due scorrimenti alla prima freccia.
- **Gemelli nel cappotto**: litigano spesso, quindi si distraggono di più, ma spingono più di frequente.
- **Orsa in tutù**: pesante, le tue spinte contano il 15% in meno, ma si raddrizza lentissima.
- **Fornaia**: spinge sempre nel verso opposto alla volta prima.
- **Postino**: ogni 6 secondi (5 a Difficile) guarda l'orologio: distrazione lunga, a orario fisso.
- **Nonna campionessa**: saluta poco e per poco tempo; quasi solo le sue mosse aprono un varco.

### Punteggio
- Avversario in acqua: 200 punti, più 15 per ogni secondo sotto i 20, fino a +225.
- **Vai con lui**: mossa seguita nel verso giusto: +30, finché il tronco non si consuma.
- **Con la sua spinta**: buttarlo giù entro 2 secondi da una sua mossa seguita, anche subito: +100.
- Avversario battuto (due tuffi): 300.
- Fine torneo: +250 per ogni caduta non usata.
- Col bot del gioco vero, a Normale un giocatore scarso fa circa 5.300 punti, uno medio 5.800 e uno bravo 5.850. Trofei: 4.200, 5.500 e 5.900.
- Record in `ballatronco-best-<difficoltà>`.

### Difficoltà
- **Facile**: le mosse si annunciano almeno 1,15 secondi prima e fanno pendere di 40; saluti più lunghi; si perde alla quarta caduta.
- **Normale**: annuncio di un secondo, mosse da 57; si perde alla quarta caduta.
- **Difficile**: annuncio di 0,85 secondi, mosse da 68 che fanno barcollare anche se seguite, saluti brevi e quasi solo dopo le sue mosse; si perde alla terza caduta, ma inciampare costa meno.

Col bot del gioco vero un giocatore medio finisce il torneo sempre a Facile e a Normale, in un minuto e mezzo abbondante, e sei volte su dieci a Difficile; uno scarso lo finisce sempre a Facile, più di nove volte su dieci a Normale e una su otto a Difficile, battendo di solito due avversari. Chi scorre sempre in su, o alterna su e giù a raffica, a Facile e a Normale non batte quasi nessuno; chi sta fermo perde sempre.

### Progressione e imprese
Gli avversari battuti aprono quattro acque: Sagra d'autunno, Segheria (8), Laghetto ghiacciato (20: tronco con una macchia di ghiaccio che gira; chi ce l'ha sotto i piedi pende di più, tu e lui), Notte delle lanterne (40). I punti sono uguali in tutte. C'è il torneo del giorno: acqua, avversari e tempi uguali per tutti (il verso delle spinte dipende da dove pende Berengario). Ci sono quattro mutandoni estetici: rossi, a righe (4 avversari battuti), a stelle (14), dorati (30).

Imprese: «Asciutto come un biscotto» (un torneo intero senza cadere e seguendo tutte le loro spinte), «Prego, dopo di lei» (sei tuffi con la loro spinta nello stesso torneo), «Su, giù, splash» (vincere una ripresa in meno di 5 secondi).

### Perché diverte
Il gesto è quello che il pollice fa tutto il giorno, ma qui muove qualcosa che pesa. Nei primi dieci secondi si spinge e l'altro balla, e fa già ridere. Poi si capisce che è un gioco di pazienza: lo si guarda negli occhi, lo si tiene storto, si porta il tronco dove serve, e quando saluta di nuovo il pubblico un colpo e splash. Anche perdere è una scenetta. A volume spento bastano corpi, sguardi e bottoni.

### Direzione artistica 3D low-poly
Fiume d'autunno nel tardo pomeriggio, luce radente dorata, abeti scuri e larici gialli. Acqua liscia color tè, il colore più quieto della scena, così ombre e tuffi si leggono. Ogni personaggio ha poche pose intere e il canvas aggiunge passo, dondolio e piccole rotazioni. Il tronco è uno sprite con la corteccia fatta di strisce che scorrono: il giro è un ciclo di 8 fotogrammi, con una freccia di vernice bianca che dice il verso. Spruzzi in 3 fotogrammi, nessun riflesso calcolato.

### Modelli 3D

- **Berengario**: Boscaiolo massiccio alto 1,8, testa grande un terzo, baffoni ramati #B5522B, berretto di lana verde, mutandoni interi rossi #C8372D con tre bottoni d'ottone sul petto (accesi e spenti li disegna il canvas), piedi nudi enormi. 8 pose viste di fronte da 40 gradi dall'alto: passo A, passo B, pende verso di noi, pende molto verso di noi con le braccia a mulinello, pende verso il fondo, pende molto verso il fondo, tuffo, trionfo. I mutandoni a righe, a stelle e dorati sono ritinte della stessa forma.
- **Sei avversari**: Tutti alti 1,3-2,2, sagome molto diverse, 8 pose ciascuno: occhi sui piedi, saluta il pubblico, ginocchia piegate col braccio che indica il fondo, ginocchia piegate col braccio che indica verso di noi, pende verso di noi, pende verso il fondo, mulinello, tuffo. Castoro #7A4A2B con coda piatta e fascia da atleta. Gemelli uno sull'altro in un cappotto cammello #C79A5B con quattro mani. Orsa bruna #5B3A29 in tutù lilla. Fornaia con cuffia bianca e grembiule infarinato. Postino blu con borsa e orologio da polso. Nonna piccola con medaglia, calze a righe e pantofole.
- **Tronco, acqua e oggetti**: Tronco lungo 4,5 e spesso 0,9, corteccia bruna #6B4630 a scaglie, estremità con anelli chiari #E3BE86, freccia di vernice bianca, muschio #7C9A3E: 8 fotogrammi di giro. Versione sottile da 0,6 con legno scortecciato #D9A867, 8 fotogrammi; le due si sfumano. Schizzo di tuffo in 3 fotogrammi, cerchi nell'acqua, pezzi di corteccia, papera curiosa in 2 pose, due boe, cartello di legno col ritratto dell'avversario, medaglia di legno.
- **Riva e quattro acque**: Fondali a tre strati bassi con acqua libera nella metà inferiore. Sagra d'autunno: abeti #2F5D46, larici #E0A02F, palco con bandierine, pubblico in due strisce di sagome (ferme, braccia alzate). Segheria: ruota ad acqua, cataste, tetto di scandole. Laghetto ghiacciato: neve, canne, lastre di ghiaccio e macchia azzurra per il tronco. Notte delle lanterne: abeti blu, file di lampioncini di carta, luna. Barchetta del giudice col gong come elemento comune.

**Palette**: «Sagra del fiume», autunno dorato e legnoso: acqua di tè #4E7F78, acqua in ombra #2C4F4E, abete #2F5D46, larice #E0A02F, foglia ruggine #B8502A, corteccia #6B4630, legno chiaro #E3BE86, cielo miele #FBE3B0, rosso mutandoni #C8372D, inchiostro bosco #1E2A26. Il bianco #FFFFFF è riservato alla freccia sul tronco e agli spruzzi.

## Tieni l'Ombrello!

**✅ È diventato un gioco:** [games/tieni-l-ombrello](games/tieni-l-ombrello/) (scheda Telefonino della Sala Giochi).

**Genere**: Discesa con vento: tuffi e planate fra i balconi, con un ombrello che si rovescia se lo apri troppo tardi · **id**: `tieni-l-ombrello` · **prefisso**: `tieniombr` · **modelli**: [modelli-3d/tieni-l-ombrello](modelli-3d/tieni-l-ombrello/)

![Scena di Tieni l'Ombrello!](modelli-3d/tieni-l-ombrello/scena.png)

### Gancio
Borgo Appeso è un paese costruito in verticale: trentacinque piani di balconi, tende e camini, e nessun ascensore. Ogni mattina Ermengarda, postina in pensione, va in piazza nel modo più pratico: si butta giù dal terrazzo con l'ombrello. Chiuso, scende come un'incudine. Aperto, plana come una foglia. Aperto quando va troppo forte, si rovescia a tulipano, e lei precipita agitando la borsetta.

Nella raccolta «Lancio Libero» apre un paracadute una volta sola, il più tardi possibile: qui si apre e si chiude di continuo, fra un balcone e l'altro. «Uomo Cannone» usa l'ombrello solo per frenare dopo un tiro, «Formichine» e «Pecore Testarde» lo assegnano come mestiere in un rompicapo. «Mongolfiere al Vento» cambia quota per cercare correnti, «Formazione in Volo» riunisce paracadutisti, «Aquilone nel Vento» corre e lascia filo. «Etciù, Zenzero!» sale a colpi di rinculo puntati; qui si scende e non si mira niente. «Rodeo dei Carrelli» prende al volo una lista in discesa sterzando, ma non ha un modo sicuro e uno veloce fra cui scegliere. Fra le idee, «Il Vento in Tasca» raccoglie folate in un gioco di piattaforme.

### Come si gioca (verticale, un pollice)
Ermengarda sta sempre a un quarto dall'alto, così si vede bene che cosa arriva da sotto. **Un gesto solo: tenere e spostare.**
- **Tieni premuto**: l'ombrello si apre e lei plana a 80 punti al secondo. Mentre tieni, sposta il dito di lato e lei va da quella parte, 1,8 volte più del dito. Conta lo spostamento, non il punto toccato: il pollice può stare nella fascia più bassa, o in un angolo, dove copre solo quello che arriverà dopo più di un secondo.
- **Lascia**: l'ombrello si chiude e lei cade dritta, sempre più svelta, fino a 350 punti al secondo. **Da chiuso non si sterza**: prima ci si mette in colonna, poi ci si butta.
- **Il rischio si vede**: dopo poco più di sei decimi di caduta il manico comincia a tremare e l'ombrello diventa arancio. Finché è arancio puoi ancora aprire; quando diventa rosso è tardi. Da una planata al rosso passa **circa un secondo**, sempre lo stesso, anche lasciando mentre l'aria calda porta su. Il colore è accompagnato da un anello che si chiude, per chi distingue male arancio e rosso.
- **Tulipano**: se apri sul rosso l'ombrello si rovescia. Per 1,2 secondi non risponde e lei cade alla massima velocità; poi torna a posto da solo, e se stai tenendo premuto si apre. Nessuna mossa segreta per raddrizzarlo.
- **In orizzontale** la facciata resta larga uguale, al centro, con le case lontane ai lati; la scala scende a sei decimi ed Ermengarda sta a un quinto dall'alto, così sotto di lei si vede la stessa altezza che in verticale. La colonnina a sinistra confronta la discesa con l'orologio, e i due versi danno gli stessi punti.
- **Tastiera**: Spazio tiene aperto, frecce sinistra e destra spostano.
- **Prima partita**: lezione di quattro cose, circa un minuto al massimo anche per chi sbaglia tutto: aprire e spostarsi, tuffarsi e riaprire sull'arancio (prima rallentato, poi a velocità vera), scansare un ostacolo, prendere l'aria calda di un camino.

### Che cosa c'è lungo la discesa
In verticale tutto entra nello schermo almeno 1,3 secondi prima, anche alla massima velocità.
- **Ostacoli**: fili del bucato, vasi sporgenti, piccioni in fila, tende, camini, lancette. Toccarne uno è una **botta**: un capitombolo di mezzo secondo e poi un attimo di tregua.
- **Varchi**: la facciata è divisa in cinque colonne e fra gli ostacoli ce n'è sempre una libera, spesso proprio lunga un secondo di caduta. È lì che ci si tuffa.
- **Cose da prendere**: cinque per discesa fra brioche, giornali, lettere e gerani, offerte dai vicini affacciati. Si prendono passando vicino, aperti o chiusi. Stanno quasi sempre su un lato, quindi costano tempo.
- **Camini**: soffiano una colonna d'aria calda disegnata a ricciolini. Con l'ombrello aperto riportano su di un piano e mezzo, una volta sola per camino: servono a riprendere una cosa mancata, ma costano un paio di secondi. Con l'ombrello chiuso ci si passa attraverso.
- **Vento**: fra due vicoli i panni stesi si piegano da una parte, e mentre è aperto l'ombrello viene spinto piano da quella parte. Il pollice basta a tenerlo.

### Ciclo di una partita (circa 95 secondi)
**Tre discese** in tre quartieri, mescolati ogni volta, con pezzi di facciata combinati in modo sempre diverso: un bot percorre ogni discesa prima che cominci e garantisce che ci sia una strada senza botte. In basso la piazza ha un orologio: il mercato apre dopo **40 secondi** a Normale. Planando sempre ci vogliono circa 47 secondi, qualcuno in più prendendo l'aria dei camini, quindi bisogna tuffarsi (a Facile, dove i secondi sono 45, basta un tuffo o due); una discesa fatta bene ne dura 26-30, una prudente 35. Chi arriva tardi trova la piazza piena: niente premio di arrivo. Fra una picchiata e l'altra passano due o tre secondi, quindi c'è sempre una colonna da scegliere.

Gli ultimi tre piani sono liberi da ostacoli e si atterra: la **panchina** accanto all'amico Sagramoro è larga come l'ombrello, il resto della piazza va bene lo stesso, la fontana fa ridere. Atterrare da chiusi vuol dire tendone del fruttivendolo: una botta. Alla **quarta botta** Ermengarda torna a casa in taxi e la partita finisce. Fra una discesa e l'altra passano due secondi: il cesto di un vicino la tira di nuovo su.

### Punteggio
- **Picchiata**: ogni tuffo partito da una planata tranquilla e riaperto sull'arancio vale 30 punti; nell'ultimo quarto dell'arancio, 120. Tuffi buoni di fila: +10 per volta fino a +30. Una botta o un tulipano azzera la serie; planare in mezzo no. Un tuffo riaperto prima dell'arancio non vale punti e non rompe niente.
- Cosa presa: 50. Tutte e cinque quelle della discesa: +150.
- Arrivo in orario: 200, più 5 per ogni secondo d'anticipo.
- Atterraggio sulla panchina: 150; in piazza 60; nella fontana 30; nel tendone niente.
- Discesa senza botte: +150.
- Con il bot del gioco vero, a Normale un giocatore scarso fa circa 4.900 punti, uno medio 5.700 e uno bravo 7.000. Trofei a 3.000, 5.300 e 6.600.
- Record in `tieniombr-best-<difficoltà>`.

### Difficoltà
- **Facile**: caduta più dolce (1,3 secondi al rosso), meno ostacoli, 45 secondi per discesa, si torna a casa alla sesta botta.
- **Normale**: i valori scritti sopra, quarta botta.
- **Difficile**: 0,85 secondi al rosso, più ostacoli, vento più forte, 36 secondi, terza botta. La prima discesa ha meno ostacoli, poi si stringe un poco per volta.

Coi giocatori simulati uno medio finisce le tre discese quasi sempre a Facile e a Normale e sei volte su dieci a Difficile; uno scarso sempre a Facile, più di otto su dieci a Normale e una su sei a Difficile; uno bravo a Difficile perde una volta su dieci. Chi plana quasi sempre, scansando tutto, arriva in fondo ma in ritardo, e fa circa 1.700 punti; non spostarsi mai o toccare a raffica finisce in taxi quasi sempre alla prima discesa, e chi non preme mai resta sul terrazzo.

### Progressione e imprese
I piani scesi in totale aprono quattro quartieri: Balconi in fiore, Panni al vento (200 piani), Tetti e camini (500), Torre dell'orologio (1.000, con le lancette da evitare che si muovono a scatti regolari). Finché i quartieri aperti sono meno di tre, le discese ripetono quelli che ci sono con pezzi diversi. I punti sono uguali in tutti, anche se Tetti e camini ne rende un po' di più a chi si fa riportare su dall'aria calda. C'è la discesa del giorno, uguale per tutti. Si sbloccano quattro ombrelli estetici: magenta, a spicchi d'arancia (100 piani), coccinella (350), di pizzo (750).

Imprese: «Neanche una piega» (tre discese senza botte né tulipani), «Tutto d'un fiato» (cinque picchiate di fila sull'ultimo arancio), «Posto riservato» (tre panchine nella stessa partita).

### Perché diverte
Un dito che sale e scende dà due piaceri opposti: lo stomaco che si svuota nel tuffo e lo strappo morbido dell'ombrello che si gonfia. Il rischio lo sceglie sempre il giocatore, un decimo alla volta. Presto si comincia a leggere la facciata come uno spartito: mi sposto, mi butto, apro, brioche. E quando si sbaglia, una signora a testa in giù con l'ombrello a tulipano fa ridere lo stesso. A volume spento parla il colore dell'ombrello.

### Direzione artistica 3D low-poly
Prima mattina: cielo albicocca che sfuma nel lilla, facciate color sorbetto quasi senza contrasto, ombre lunghe e azzurre. L'ombrello magenta è la macchia più viva dello schermo. Le facciate sono moduli da un piano che si ripetono e si specchiano; gli ostacoli hanno un contorno scuro, le cose da prendere uno chiaro. Il cielo è una sfumatura preparata una volta sola e il canvas sposta soltanto sprite: niente di grande viene ridisegnato da capo.

### Modelli 3D

- **Ermengarda e l'ombrello**: Signora tonda alta 1,2, testa un terzo del corpo, cappottino ottanio #1E6F78, cappellino con piuma, borsetta gialla #F4C430, scarponcini. 7 pose: plana dritta, plana sporta (da specchiare), picchiata a braccia strette, tulipano con gambe all'aria, capitombolo, atterrata composta, nella fontana. Ombrello separato largo 1,6 a otto spicchi magenta #D6246E, 4 stati: chiuso, mezzo aperto, aperto, a tulipano. Il tremolio, l'anello e la tinta arancio o rossa li mette il canvas. Tre fantasie in più ritingendo gli spicchi.
- **Cose da prendere e vicini**: Brioche dorata, giornale arrotolato, lettera con ceralacca, geranio in vasetto, larghi 0,35, con contorno chiaro. Quattro vicini a mezzo busto affacciati al davanzale, 2 pose ciascuno (offre, esulta): signora coi bigodini, barbiere col pennello, bambino col cannocchiale, violinista. Sagramoro: vecchietto magro seduto sulla panchina, bastone e cappello di paglia, 3 pose (aspetta, applaude, si ripara). Cesto di vimini con corda per risalire.
- **Ostacoli e aria**: Filo del bucato lungo 1,8 con tre gruppi di panni (lenzuolo, calzini, mutandoni), ognuno dritto e piegato dal vento. Vaso sporgente su mensola di ferro in 2 grandezze. Tre piccioni in fila #8E93B8, fermi e in volo. Comignolo di mattoni largo 0,6 con cappuccio di latta; i ricciolini d'aria calda li disegna il canvas. Tenda a righe che fa da tettoia, tendone del fruttivendolo dritto e sfondato, lancetta d'orologio lunga 2,2 per la Torre.
- **Facciate, piazza e cielo**: Moduli di facciata larghi 4 e alti 1,2, tre per quartiere: finestra con persiane, balcone, muro liscio. Balconi in fiore: intonaco rosa cipria #F7C9C0 e ringhiere con gerani. Panni al vento: vicolo giallo burro #FBE6A9. Tetti e camini: tegole #D9805F e abbaini. Torre dell'orologio: pietra lilla con quadrante. Piazza in fondo: selciato chiaro, panchina verde, fontana a conchiglia, bancarella, orologio su palo. Profilo del paese lontano in una sola tinta lilla.

**Palette**: «Alba a Borgo Appeso», sorbetto leggero e arioso: albicocca #FFCFA3, rosa cipria #F7C9C0, lilla cielo #CDB9EA, giallo burro #FBE6A9, tegola #D9805F, azzurro ombra #8FA9D6, ottanio #1E6F78, magenta ombrello #D6246E, borsetta #F4C430, inchiostro viola #3A2C52. L'arancio #FF8A1F e il rosso #E3262E sono riservati all'ombrello che sta per rovesciarsi.

## Incarta e Rotola

**✅ È diventato un gioco:** [games/incarta-e-rotola](games/incarta-e-rotola/) (scheda Telefonino della Sala Giochi).

**Genere**: Rompicapo rotolante: fai capriolare la scatola sui ritagli finché è incartata da tutti i lati · **id**: `incarta-e-rotola` · **prefisso**: `incarotola` · **modelli**: [modelli-3d/incarta-e-rotola](modelli-3d/incarta-e-rotola/)

![Scena di Incarta e Rotola](modelli-3d/incarta-e-rotola/scena.png)

### Gancio
Alla bottega di Calogera il nastro adesivo è finito, ma la colla no: è finita tutta sulle scatole. Basta farle rotolare sui ritagli stesi sul bancone, e ogni lato nudo che si appoggia si prende il suo pezzo di carta. Sei lati, ritagli contati, una macchia di marmellata nel posto peggiore, e dentro la scatola qualcosa che a ogni capriola protesta. Il corriere sta già suonando il campanello.

Nella raccolta «Casse in Cantina» spinge casse che non si ribaltano mai, «Saltacubi» fa saltare un personaggio sui cubi, «Biglia Pazza» guida una pallina, «Pennello Svelto» colora i lati di una griglia. «Origami» piega un foglio piatto, «Il Divano non Passa» gira mobili su per le scale, «Chiudi Quella Valigia!» tira una cerniera a tempo. Nelle venti schede e fra le idee nessuna incarta niente. Il solido che si ribalta su una griglia è una meccanica nota nel genere, ma nella raccolta nessuno chiede di ragionare su **quale faccia finisce sotto**; tema, carta, marmellata e anteprima sono nuovi.

### Come si gioca (verticale, un pollice)
Il bancone sta nei due terzi alti, visto dall'alto a tre quarti, con caselle larghe almeno 56 punti. Il pollice lavora sotto o dove preferisce: **un gesto solo**.
- **Rotolare**: scorri in una delle quattro direzioni, ovunque sullo schermo. La scatola si ribalta di una casella con un tonfo. Uno scorrimento solo fa una capriola sola, anche se è lungo o calmo; se tieni il dito giù e continui a trascinare per più di mezzo secondo, ogni 44 punti rotola di un'altra. Una svolta netta cambia direzione, riportare indietro il dito non è un comando a meno che non sia uno scatto, e uno scorrimento troppo di traverso non fa niente e lo dice. Un pollice appoggiato non blocca l'altro.
- **L'anteprima**: sulle caselle accanto alla scatola un cartellino mostra **la faccia che si appoggerà lì**: cartone nudo oppure la carta che ha già. Sta in un angolo della casella, così non nasconde il ritaglio. È sempre esatta, e toglie la fatica di tenere a mente i lati nascosti.
- **Annullare**: un pulsante grande in basso torna indietro di una capriola, quante volte si vuole, e restituisce il nastro usato. Tenendolo premuto torna indietro di continuo.
- **In orizzontale** il bancone sta a sinistra a tutta altezza; a destra la gente, il nastro, il pulsante e la scatola aperta a croce con tutti e sei i lati (in verticale sta sotto il bancone).
- **Tastiera**: frecce, Z per annullare, H per l'orma a Normale.
- **Prima partita**: lezione da 25 a 50 secondi, di più per chi ci pensa con calma, con tre cose: rotolare su un ritaglio, leggere il cartellino, la marmellata e l'annulla. Chi fa le mosse giuste non viene mai interrotto.

### Le regole che contano
- **Lato nudo su un ritaglio**: lo prende. Un lato già incartato ci passa sopra senza fare niente: il ritaglio resta lì.
- **I ritagli sono quanti i lati nudi**, quindi servono tutti, ognuno con una faccia diversa. Ogni ritaglio ha la sua fantasia: si vede quale faccia l'ha preso.
- **Marmellata**: un lato incartato che ci si appoggia perde la carta, che **torna sulla sua casella**; un lato nudo ci passa sopra e basta. I lati che la scatola aveva già all'inizio non si staccano. Si perde strada, ma non si resta chiusi: al peggio si annulla.
- **Barattoli**: caselle occupate. Contro un barattolo o il bordo la scatola sobbalza e non si muove, e non costa niente.
- **Il nastro**: ogni capriola ne srotola un pezzo. Ce n'è per la soluzione più corta **più otto capriole**. Quando finisce, la scatola non rotola più: si annulla e si prova un'altra strada.
- **Il fiocco**: quando i lati sono tutti incartati si accende la casella col fiocco, che c'era fin dall'inizio. Ci si rotola sopra e il pacco è consegnato.

### Ciclo di una partita (da due a cinque minuti)
**Quattro pacchi** prima che parta il corriere, che a Normale aspetta 255 secondi per tutti e quattro. È fermo mentre il cliente scarta e per i primi secondi davanti a un bancone nuovo, finché non si fa la prima capriola. I pacchi crescono in modo regolare (qui i valori di Normale):
1. bancone di 4 x 4, tre lati già incartati, soluzione di 7-9 capriole;
2. 4 x 5, due lati già fatti, un po' di marmellata, 9-12 capriole;
3. 5 x 5, un lato già fatto, barattoli, 12-15 capriole;
4. 5 x 5, scatola tutta nuda, 14-18 capriole.

I banconi si preparano al momento e sono sempre nuovi. Il gioco cerca la soluzione più corta e scarta quelli troppo facili o troppo lunghi: in una prova veloce più di nove banconi a caso su dieci avevano una soluzione, e per trovarne uno della lunghezza giusta bastavano due o tre tentativi. La ricerca dura meno di un millesimo di secondo sul primo bancone e circa 50 sull'ultimo (150 nel caso peggiore, su un computer): su un telefono va più piano, quindi ogni bancone si prepara a pezzetti mentre si gioca quello prima. Il pacco dopo si vede già in fila. Alla consegna il cliente scarta tutto in un secondo e si scopre che cosa c'era dentro: papera, trombone, cactus, dentiera a molla.

Un tocco salta la scenetta. Se il corriere parte, i pacchi consegnati contano lo stesso e quello a metà vale i lati incartati. Passati tutti e quattro, si vince.

### Punteggio
- Lato incartato: 30 punti, contati alla consegna (o alla partenza del corriere), così marmellata e annulla non li moltiplicano.
- Pacco consegnato: 200, 300, 400 e 500 punti, dal primo al quarto.
- **Nastro avanzato**: 25 per ogni capriola avanzata, fino a 200. Con la soluzione più corta c'è anche **A regola d'arte**: +150. Conta il percorso finale, quindi annullare non toglie premi. Ogni capriola indicata da un'orma e rimasta nella strada finale, anche fatta a orma sparita, toglie invece 25 punti di nastro avanzato, e quel pacco non è a regola d'arte: chi segue solo le orme si ferma attorno al bronzo.
- Corriere: 5 punti per ogni secondo rimasto, solo se i pacchi sono partiti tutti.
- Coi giocatori simulati, che pensano da due a cinque secondi a scelta, scarso, medio e bravo fanno a Facile circa 2.650, 3.250 e 3.900 punti, a Normale 1.850, 2.950 e 3.650, a Difficile 1.600, 2.450 e 3.700. Trofei: 1.500, 2.500 e 3.500. Quanto ci mette una persona a pensare resta una stima mai misurata: vanno ricontrollati giocando.
- Record in `incarotola-best-<difficoltà>`.

### Difficoltà
- **Facile**: corriere a 270 secondi, dodici capriole di scorta, niente marmellata nei primi due pacchi. Dopo 12 secondi senza un nuovo lato incartato un'orma indica la capriola giusta, calcolata dalla posizione in cui si è.
- **Normale**: i valori scritti sopra, con otto capriole di scorta. L'orma si può chiedere toccando Calogera: costa 10 secondi di corriere e, a seguirla, un po' di punti: è scritto sul pulsante, e la prima volta un cartello dice il prezzo intero prima di farla pagare.
- **Difficile**: corriere a 320 secondi perché ci si pensa di più (le strade sono solo un po' più lunghe, 54 capriole in tutto invece di 50), sette capriole di scorta, barattoli dal secondo pacco, soluzioni fino a 22 capriole e, nell'ultimo pacco, la carta d'oro deve stare **in su** quando si arriva al fiocco: lo mostra il disegno sul fiocco, e la soluzione più corta ne tiene conto. Il primo pacco resta alla portata di chi comincia.

Nella simulazione tutti e quattro i pacchi li consegnano lo scarso, il medio e il bravo quasi sempre a Facile; nel 44, 94 e 99% dei casi a Normale; nel 12, 55 e 87% a Difficile. Con pensieri 1,4 volte più lenti lo scarso scende a una partita su due a Facile e quasi a zero altrove, il medio a due su tre a Normale e a due su cinque a Difficile. Scorrere a caso finisce il nastro in pochi secondi, quasi mai con un pacco pronto; stare fermi fa partire il corriere.

### Progressione e imprese
I pacchi consegnati aprono quattro banconi: Bottega, Mercatino (10 pacchi: tappetini girevoli che, quando ci si ferma sopra, girano la scatola di un quarto, con la freccia disegnata), Ufficio postale (28: nastri che portano avanti di una casella, sempre nello stesso verso, senza ribaltarla), Soffitta dei giocattoli (55: tutti e due). L'anteprima e la ricerca della soluzione tengono conto anche di tappetini e nastri. I punti sono uguali in tutti. C'è la consegna del giorno, uguale per tutti, con un punteggio suo: si può rifare a memoria, quindi non vale per record, trofei e imprese. Le sorprese scartate riempiono una mensola di sedici oggetti.

Imprese: «A regola d'arte» (tutti e quattro i pacchi, almeno tre con la soluzione più corta e senza orme), «Senza ripensamenti» (tutti i pacchi a Difficile senza mai annullare), «Mani pulite» (tutti i pacchi a Normale o Difficile senza perdere un foglio nella marmellata, e almeno due a regola d'arte).

### Perché diverte
Il ribaltone dà gusto da solo: tonfo, carta che si incolla, scatola sempre più bella. Dopo tre mosse nasce il dubbio: questo lato è già fatto, da dove devo arrivare perché si appoggi quell'altro? Il cartellino toglie la parte noiosa e lascia quella bella. Non si resta mai bloccati, perché si annulla quanto si vuole, ma il corriere tiene viva la mano. E in fondo c'è sempre una sorpresa. Il gioco si capisce tutto a volume spento.

### Direzione artistica 3D low-poly
Carta, cartone e colori pieni da grafica stampata: bancone kraft chiaro, ombre corte, fantasie geometriche grandi. La scatola la disegna il canvas come un cubo vero, tre facce per volta con la trama della carta sopra, quindi bastano una trama di cartone e sei di carta, e nessuna sequenza di ribaltamento da disegnare. Si ridisegna solo la zona attorno alla scatola; il bancone è un'immagine preparata a inizio pacco. Calogera e i clienti stanno in una fascia alta, fuori dal rompicapo.

### Modelli 3D

- **Scatola, carte e fiocco**: Scatola cubica di cartone kraft #C99A62 con spigoli smussati e linguette: per il canvas servono una trama di cartone nudo e sei carte quadrate rese in Blender con piccole pieghe e luce morbida: righe cobalto #1F4FD8, pallini vermiglio #EF3E2D, stelle menta #3CCFA3, foglie verde pino, quadri rosa #FF8FB8, oro #E9B320. Ritaglio steso sul bancone, spesso, con un angolo sollevato, uno per fantasia. Fiocco vermiglio largo 1 in 3 stati (spento, acceso, annodato sul pacco). Pacco finito visto da tre quarti.
- **Ostacoli del bancone**: Macchia di marmellata viola #7A2E6B lucida, larga una casella, con cucchiaino, in 2 forme. Barattoli che occupano una casella: colla con pennello, matite, spago, forbici in un bicchiere, alti 0,9 perché non nascondano la casella dietro. Tappetino girevole tondo con freccia. Nastro trasportatore di una casella in 2 fotogrammi. Rocchetto di nastro che si svuota in 4 stati, per il contatore.
- **Calogera, clienti e sorprese**: Calogera: magra, alta 1,9, capelli grigi raccolti con una matita, occhiali tondi, grembiule cobalto, 4 pose a mezzo busto (guarda, indica, esulta, mani nei capelli). Corriere col campanello e berretto menta, 3 pose (aspetta, suona, parte). Sei clienti a mezzo busto con 2 facce (attesa, meraviglia): marinaio, sposa, bambino, professore, cuoco, signora col pappagallo. Sedici sorprese piccole di una posa sola: papera, trombone, cactus, dentiera a molla, gnomo, teiera, pattini, lampada, palla di neve, ukulele e altre sei.
- **Quattro banconi**: Piani visti a tre quarti con casella di lato 1 appena incisa, tinta unica e bordo spesso. Bottega: kraft chiaro #EBD3A9 con metro da sarta lungo il bordo, dietro una parete di rotoli di carta. Mercatino: assi bianche e tenda a righe. Ufficio postale: linoleum grigio azzurro, timbri e caselle della posta. Soffitta: tavolo di legno rosato, giocattoli in ombra e un abbaino. Mensola delle sorprese con sedici posti e fila dei pacchi in attesa su un carrellino.

**Palette**: «Carta e cartone», grafica stampata, piatta e squillante: kraft #C99A62, kraft chiaro #EBD3A9, bianco carta #FFFBF2, cobalto #1F4FD8, vermiglio #EF3E2D, menta #3CCFA3, rosa confetto #FF8FB8, oro #E9B320, verde pino #1D6B4F, inchiostro tipografico #1B1B2F. Il viola marmellata #7A2E6B è riservato alla macchia che toglie la carta.

## Le quarte cinque, già diventate giochi

Anche queste cinque sono giochi della raccolta. Restano le schede di progetto, con le regole aggiornate a come funzionano davvero, e i modelli 3D.

![Le cinque scene e i modelli](modelli-3d/anteprima-4.jpg)

- ✅ **Lecca Prima che Coli** ([fatto](games/lecca-prima-che-coli/)): Giri il cono e lecchi le gocce prima che arrivino alla mano, senza far cadere la torre di palline.
- ✅ **L'Idrante Imbizzarrito** ([fatto](games/idrante-imbizzarrito/)): Agguanti una manichetta impazzita, miri il getto e la molli prima che ti scappi di mano.
- ✅ **Tutti a Letto al Grand Hotel** ([fatto](games/tutti-a-letto-grand-hotel/)): Dai una scrollata al tappeto del corridoio e l'onda fa volare ogni ospite addormentato nel suo letto.
- ✅ **Doccia Scozzese** ([fatto](games/doccia-scozzese/)): Giri la manopola della doccia sapendo che l'acqua calda arriverà soltanto fra due secondi.
- ✅ **Il Gatto in Grembo** ([fatto](games/il-gatto-in-grembo/)): Hai il gatto che dorme sulle ginocchia: allunghi un braccio lunghissimo e prendi tutto senza svegliarlo.

## Lecca Prima che Coli

**✅ È diventato un gioco:** [games/lecca-prima-che-coli](games/lecca-prima-che-coli/) (scheda Telefonino della Sala Giochi).

**Genere**: Riflessi e gestione lampo: un gelato gigante che si scioglie da tutte le parti · **id**: `lecca-prima-che-coli` · **prefisso**: `leccacono` · **modelli**: [modelli-3d/lecca-prima-che-coli](modelli-3d/lecca-prima-che-coli/)

![Scena di Lecca Prima che Coli](modelli-3d/lecca-prima-che-coli/scena.png)

### Gancio
Ferragosto, quaranta gradi, tre palline in bilico su un cono solo. Le gocce scendono da tutte le parti e tu hai una lingua sola: giri il cono col dito, lecchi la goccia un attimo prima che tocchi la mano e intanto tieni dritta la torre. Se lecchi sempre dallo stesso lato il pistacchio s'inclina, scivola e finisce in testa al bassotto Ottavio, che è lì apposta.

Nella raccolta «Corsa al Gelato» è una battaglia di cibo in piazza e il cono è solo il traguardo. «Piatti Roteanti» fa correre da un palo all'altro, ma lì l'intervento non rovina niente: qui ogni leccata sposta il peso. «Torta a Piani» e «Palazzo in Bilico» impilano dall'alto, «Il Topiario» toglie materia per copiare una sagoma. Fra le idee, «Goccioloni» è un gioco di ritmo con le perdite del soffitto. Nessun gioco ha un oggetto da girare e consumare mentre si scioglie.

### Come si gioca (verticale, un pollice)
Il cono sta nei due terzi alti. La mano che lo regge è a tre quarti dello schermo e il pollice lavora sotto, sulla ringhiera: non copre mai una goccia. Il gesto può partire da qualunque punto; dopo 13 punti di movimento il gioco guarda solo se va più di lato o più in su. Per cambiare gesto non serve alzare il dito: basta una svolta netta.
- **Girare**: scorri a destra o a sinistra. Il cono ha 8 spicchi e gira di uno ogni 56 punti di dito; quando lasci si ferma sullo spicchio più vicino. Anche uno scorrimento corto gira almeno di uno spicchio.
- **Leccare**: scorri verso l'alto, corto o lungo è uguale. La lingua sale lungo lo spicchio davanti e raccoglie tutte le gocce che ci sono sopra; vicino alla mano, dove il cono è stretto, prende anche quelle degli spicchi accanto.
- **Vedere dietro**: in alto un anellino mostra il cono visto da sopra, con gli 8 spicchi, le gocce, il lato al sole e un pallino che dice da che parte pende la torre. Una goccia nascosta ormai vicina alla mano fa tremare il cono e mostra una freccia arancio dalla sua parte, 1,8 secondi prima. Nella lezione la freccia c'è da subito.
- **In orizzontale** il cono sta al centro a sinistra, a tutta altezza e con la mano tagliata dal bordo; il pollice lavora a destra. Le gocce ci mettono gli stessi secondi, il lungomare resta una striscia dietro.
- **Tastiera**: frecce sinistra e destra girano di uno spicchio, freccia su (o Spazio) lecca.

### Le tre regole che contano
- **Il sole sta sempre in alto a destra.** I tre spicchi rivolti al sole colano il doppio degli altri al Lungomare e al Luna park; negli altri posti cambia. Girando il cono si decide quale lato si scioglie.
- **La torre pende.** Ogni leccata toglie gelato da un lato e sposta la torre di 10 verso il lato opposto; a 60 la pallina in cima cade. Non c'è una barra: l'inclinazione disegnata è proprio quel numero, e da due terzi della soglia (40 a Normale) in poi Ottavio si mette sotto a bocca aperta, dal lato giusto. Finita una pallina, l'inclinazione si dimezza.
- **Il freddo.** Una leccata senza gocce serve a raddrizzare la torre, ma vale 25 di freddo su 100, che cala di 8 al secondo. A 100 il cervello si congela e la lingua resta ferma per 1,5 secondi. La faccia riflessa negli occhiali del sole passa da rosa a blu. Così leccare a raffica non rende.

Le gocce rallentano per 0,8 secondi sull'orlo della cialda: se intanto ne arriva un'altra sullo stesso spicchio si uniscono, fino a tre, valgono di più, corrono il 35% più svelte e sulla mano fanno due macchie. Spesso una seconda goccia segue la prima dallo stesso punto, proprio in tempo per unirsi.

### I gusti
Ogni gusto si comporta sempre nello stesso modo; i numeri sono i secondi dalla pallina alla mano.
- **Limone**: 3,2, il più svelto.
- **Crema**: 5, lenta, ma ogni leccata sposta la torre di 13.
- **Pistacchio**: 4, il gusto normale.
- **Stracciatella**: 4, con scaglie che valgono 15 punti.
- **Fragola**: 4, cola quasi sempre a coppie sullo stesso spicchio.
- **Granita di menta**: 4,5, dà freddo doppio.

### Ciclo di una partita (circa 2 minuti)
Tre coni nello stesso posto. A Normale ogni cono ha 3 palline da 20 bocconi, cioè 35-40 secondi: consuma un boccone ogni leccata e anche ogni goccia che cola. Finite le palline si dà il morso alla cialda, che si porta via anche le gocce rimaste, e il cono dopo entra mentre si mastica, in un secondo. Coi bot una partita intera dura circa 150 secondi a Facile, 110 a Normale e 95 a Difficile.

Le gocce nascono ogni 1,1 secondi all'inizio e ogni 0,7 alla fine del terzo cono, con una discesa regolare, e mai dove una mano umana non farebbe in tempo ad arrivare. Una **nuvola** toglie il sole per 4 secondi, una **vespa** si posa su uno spicchio per 3 secondi (ronza a vista per un secondo e mezzo prima): leccarla gonfia la lingua per 1,5 secondi, girare il cono di due spicchi la manda via. Gusti, nuvole e vespe cambiano a ogni partita.

Ogni goccia sulla mano è una **macchia**; una goccia doppia o tripla e una pallina caduta ne valgono due. Alla sesta macchia la mano è così appiccicosa che il cono resta incollato e il gabbiano se lo porta via: fine.

### Punteggio
- Goccia leccata: 20 punti. Goccia doppia 80, tripla 180. Scaglia +15.
- **All'ultimo**: goccia presa nell'ultimo mezzo secondo, +15.
- **Giro pulito**: 15 gocce di fila senza macchie, +100; ogni altro giro pulito di fila vale 50 in più, fino a 250.
- Pallina finita: 100. Cono finito: 250. Gocce prese col morso finale: 20 l'una.
- Cono finito con la torre mai in allarme e senza cadute: +150. Cono senza macchie: +200.
- Pallina caduta: niente premio della pallina; Ottavio dà 10 punti di consolazione.
- Una partita discreta a Normale vale circa 5.000-7.500 punti, misurati con il bot; chi lecca senza girare o a caso resta sotto i 1.100. Trofei a 4.000, 6.800 e 7.800.
- Record in `leccacono-best-<difficoltà>`.

### Difficoltà
- **Facile**: gocce ogni 1,8-1,3 secondi e più lente del 20%, palline da 17 bocconi, torre che cade a 80, niente vespe, 8 macchie.
- **Normale**: i valori scritti sopra, 6 macchie.
- **Difficile**: gocce ogni 0,9-0,5 secondi, torre che cade a 50, coni da 4 palline più piccole (16 bocconi l'una), vespe a coppie, 4 macchie.

### Progressione e imprese
Le palline finite in totale aprono quattro posti: Lungomare, Luna park (9 palline: il sole passa da destra a sinistra a metà cono), Rifugio in montagna (24: sole più debole, ma il vento spinge piano la torre, senza mai farla cadere da solo) e Festa di notte (45: a sciogliere è il faro della pista, solo due spicchi ma il triplo). I punti sono uguali in tutti. C'è anche il cono del giorno, con posto, gusti, nuvole e vespe uguali per tutti. Si raccolgono quattro ombrellini di carta per Ottavio (4, 15, 32 e 60 palline), solo estetici.

Imprese del gioco: «Buon appetito, Ottavio» (una pallina in testa al bassotto), «Tre in una» (una goccia tripla presa nell'ultimo mezzo secondo), «Mano da pianista» (tre coni senza una macchia). Rimaste fuori: «Dritta come un fuso» (un cono senza mai superare 25 di inclinazione), «Cervello d'acciaio» (una partita senza mai congelarsi).

### Perché diverte
Si capisce senza una parola e mette subito fretta. Poi arriva il dubbio: la goccia più urgente è dal lato già scavato, e leccarla storta la torre. Aspettare che due gocce si uniscano rende il doppio che prenderle una alla volta, ma poi corrono e sporcano di più. Chi gira sempre nello stesso verso senza guardare non arriva in fondo. A volume spento bastano gocce, inclinazione e bassotto.

### Direzione artistica 3D low-poly
Cono enorme in primo piano, largo metà schermo, davanti a un mare liscio e chiaro: tutto lo sfondo sta sotto il 30% di contrasto. Luce forte da destra in alto, ombre color lavanda. Il cono è un solo sprite per rotazione; le palline sono sfere irregolari sovrapposte e l'inclinazione la fa il canvas spostandole. Scavi, colature e gocce sono disegnati nel canvas sopra gli sprite, con un lucido bianco. La lingua è un nastro del canvas con la sola punta renderizzata.

### Modelli 3D

- **Cono, palline e lingua**: Cono di cialda alto 2,4 e largo 1,3 all'orlo, a tronco di piramide con 16 facce, waffle inciso color biscotto #E3A857 con solchi #B87A33, tovagliolino bianco a punta: 2 rotazioni (0 e 22,5 gradi, bastano perché il disegno si ripete ogni 45) e versione morsa. Palline larghe 1,5, sfere schiacciate con gonna irregolare, un solo sprite grande per gusto: limone #FFF07A, crema #FFE2A8, pistacchio #A9D47F, stracciatella #FFF9EC con scaglie #5A3A2E, fragola #FF8FA8, granita di menta #7FE0C8 a cristalli; più uno sprite di pallina spiaccicata da tingere. Punta della lingua rosa corallo #FF6B7A larga 0,5 in 3 pose (dritta, arricciata, gonfia). Mano abbronzata #D99A6C chiusa a pugno, pulita e appiccicosa. Ombrellino, ciliegia, cialdina.
- **Ottavio e i disturbatori**: Bassotto Ottavio, lungo 1,6 e alto 0,6, corpo a salsiccia caramello #A85B2E, orecchie lunghe #7A3D1E, collare turchese. 5 pose: seduto che guarda in su, a bocca aperta, in salto, con la pallina in testa, beato che si lecca. Vespa tonda 0,35 a righe gialle #FFC21A e inchiostro #34304A con occhiali da sole, 2 pose d'ala. Gabbiano bianco 0,9 con becco arancio #FF8A3D, 3 pose (appostato, in volo, col cono nel becco). Gelataio al chiosco: mezzo busto, baffi, bustina bianca, giacca a righe, pose normale e applauso.
- **Sole, nuvola e segnali**: Sole low-poly a 20 facce giallo #FFD84A con raggi a cono e occhiali da sole blu grandi in cui si riflette la faccia del giocatore, in 3 stati (rosa, freddo, congelato con ghiaccioli). Nuvola soffice in 2 blocchi #FFFDF8 che passa davanti al sole. Stellina, scaglia di cioccolato, schizzo di goccia in 3 fotogrammi da tingere. Anellino con gli 8 spicchi e gocce sono disegnati nel canvas.
- **Lungomare e altri tre posti**: Fondali a tre strati bassi con almeno metà cielo o mare liscio. Lungomare: ringhiera bianca in primo piano, cabine a righe corallo e panna, ombrelloni aperti visti da lontano, chiosco turchese a tettuccio smerlato, molo di pali. Luna park: ruota panoramica e tendoni confetto. Rifugio: monti celesti, larici, panca di legno. Festa di notte: mare blu #2E3F8F, file di lampadine, faro da pista che fa da sole. La ringhiera, larga quanto lo schermo, è il posto del pollice in tutti e quattro.

**Palette**: «Ferragosto alle tre», pastello abbagliante e zuccherata: mare acquamarina #5FD3D0, cielo pesca #FFD9BF, panna #FFF9EC, corallo #FF6B7A, fragola #FF8FA8, pistacchio #A9D47F, limone #FFF07A, menta #7FE0C8, cialda #E3A857, caramello #A85B2E, ombra lavanda #A79AD6, inchiostro #34304A. L'arancio #FF8A3D è riservato alle gocce ormai vicine alla mano.

## L'Idrante Imbizzarrito

**✅ È diventato un gioco:** [games/idrante-imbizzarrito](games/idrante-imbizzarrito/) (scheda Telefonino della Sala Giochi).

**Genere**: Azione e mira: afferri una manichetta che si dimena e spegni i guai della piazza · **id**: `idrante-imbizzarrito` · **prefisso**: `imbizzarrito` · **modelli**: [modelli-3d/idrante-imbizzarrito](modelli-3d/idrante-imbizzarrito/)

![Scena di L'Idrante Imbizzarrito](modelli-3d/idrante-imbizzarrito/scena.png)

### Gancio
I pompieri di Borgo Fumetto sono a pranzo e hanno lasciato l'idrante aperto. La manichetta si è alzata come un cobra e balla in mezzo alla sagra. Tu l'agguanti con due guantoni, spegni la griglia del parroco, riempi la fontana, e intanto i guanti scivolano centimetro dopo centimetro verso la bocca. Se arrivano in fondo, il tubo schizza via e la parrucca della contessa atterra sulla statua.

Nella raccolta «Fuoco nel Bosco» spegne incendi da un elicottero, con i rifornimenti da pianificare e nessun getto da reggere. «Idraulico Lampo», «Tubi e Topi» e «Posta Pneumatica» usano i tubi come percorsi. «Etciù, Zenzero!» sfrutta il rinculo per volare: qui il rinculo consuma la presa mentre si mira. «Tiro a Segno» e «Tiro ai Barattoli» sparano un colpo alla volta. Nessun gioco fa agguantare qualcosa che si dimena né dirigere un getto continuo che arriva in ritardo.

### Come si gioca (verticale, un pollice)
La piazza sta nei due terzi alti, su tre file (vicina, media, lontana). La manichetta sbuca dal basso con la bocca a due terzi dello schermo e il pollice lavora nel terzo basso, sul selciato vuoto. Un gesto solo: **tenere e trascinare**.
- **Agguantare**: appoggi il dito. I guanti saltano sulla bocca del tubo ovunque sia: se premi vicino alla bocca (entro 46 punti, quando ha intorno il cerchio bianco, cioè da 0,7 secondi dopo la mollata) la presa è **al volo**, immediata; altrimenti ci mettono 0,35 secondi. Non si può mancare.
- **Mirare**: trascini e il punto d'arrivo dell'acqua si sposta nella stessa direzione, 1,6 volte più del dito (2 in orizzontale): di lato cambia direzione, in su va più lontano. Riparte da dov'era, quindi conta lo spostamento e non il punto toccato. Un anello d'ombra a terra mostra dove l'acqua sta cadendo davvero, 0,4 secondi dopo il gesto; un mirino più leggero mostra subito dove arriverà.
- **Mollare**: alzi il dito. La manichetta torna a ballare e i guanti si riposano.
- **In orizzontale** la piazza si allarga a sinistra e occupa quattro quinti, il tubo sbuca in basso al centro e il pollice sta a destra; case e campanile restano una striscia in alto. Lì chi passa copre le cose per meno tempo, quindi la presa scivola del 7% in più: coi bot i due versi valgono uguale.
- **Tastiera**: Spazio tenuto agguanta, frecce (o WASD) mirano.

### La presa, cioè il rischio
Non c'è una barra: la distanza fra i guanti e la bocca d'ottone **è** la presa, e il tubo lì ha tre tacche, verde, gialla e rossa. A presa piena sono 100 unità. Il getto vicino ne consuma 20 al secondo, quello medio 26, quello lontano 32; quindi si regge da 3 a 5 secondi. Quando si molla se ne recuperano 70 al secondo, e una presa al volo ne regala altre 20.
- **Mollata pulita**: si lascia prima che finisca. Per 2 secondi il tubo balla in alto e l'acqua ricade vicino all'idrante, senza danni. Poi comincia a frustare le file vicine: bagna chi passa, ma non spegne e non riempie niente.
- **Scappata**: i guanti arrivano alla bocca. Il tubo frusta tutta la piazza per 2 secondi, bagna chi trova e costa un reclamo, uno solo anche se inzuppa qualcuno.

Toccare a raffica non serve, perché fra guanti, pressione e volo l'acqua arriva a terra quasi un secondo dopo il tocco; tenere sempre premuto finisce in una scappata; restare fermi fa bruciare le griglie. Non c'è sorte nella fisica, e un bot può provare migliaia di turni.

### Che cosa chiede la piazza
Le richieste compaiono con un fumetto disegnato e hanno un tempo che si vede sull'oggetto stesso.
- **Griglia che fuma**: 0,9 secondi d'acqua. Il fumo passa da bianco a nero in 9 secondi, poi va a fuoco: un reclamo. È l'unica richiesta che costa qualcosa se scade.
- **Aiuola secca**: 0,6 secondi, sboccia subito. Sono sempre tre in fila, da bagnare con una passata.
- **Fontana vuota**: 2,5 secondi, anche in più volte: il livello resta.
- **Giostrina ferma**: 1,2 secondi sul bordo e gira da sola.
- **Gatto sul campanile**: il getto lontano gli fa da ascensore. Vanno tenuti 1,5 secondi filati, altrimenti risale.
- **Da non bagnare**: contessa con la parrucca, gelataio, sposi in posa. Attraversano la piazza a passo costante, con un contorno bianco. Dopo 0,2 secondi di getto si voltano; dopo 0,85 è un reclamo, così chi li vede voltarsi fa in tempo ad alzare il dito. Nella Notte dei falò vale anche per i due falò.

### Ciclo di una partita (100 secondi)
Il pranzo dei pompieri si vede in un angolo: antipasto, primo, secondo, dolce, 25 secondi l'uno. Le richieste sono 1-2 insieme all'antipasto e salgono di poco a ogni portata fino a 3-4, mentre i passanti vanno da uno a tre (a Facile sempre uno), a orari fissi e mai due nella stessa fila. Chi è svelto non resta senza lavoro: con una sola richiesta in piazza le altre arrivano prima, sempre nello stesso ordine e fino a pochi secondi dalla fine. Posizioni e ordine cambiano a ogni partita; la prima richiesta arriva entro un secondo ed è sempre una griglia vicina.

Al **quarto reclamo** (quinto a Facile, terzo a Difficile) il sindaco chiude l'acqua e la partita finisce. Al caffè la pressione cala, i pompieri tornano e trovano la piazza com'è ridotta: è la foto finale, con ogni parrucca dove è caduta.

### Punteggio
- Griglia 120 punti, aiuola 40, fontana 200, giostrina 120, gatto 250.
- **In tempo**: richiesta esaudita nella prima metà del suo tempo, +50%.
- **Passata**: due o più richieste con la stessa presa, +100 alla seconda, poi 50 in più ogni volta.
- **Al volo**: +20. **Per un pelo**: mollare in zona rossa (sotto 15) senza scappata, +30. Tutti e due solo se la presa ha esaudito qualcosa.
- Reclamo: −200, mai sotto zero, e la serie di passate si azzera.
- Fine pranzo: +300 per ogni reclamo non ricevuto.
- Una partita discreta a Normale vale circa 4.500-7.000 punti, misurati con il bot; chi tiene sempre premuto, tocca a raffica o spazza senza guardare quasi sempre finisce a zero. Trofei a 3.500, 5.500 e 6.000.
- Record in `imbizzarrito-best-<difficoltà>`.

### Difficoltà
- **Facile**: consumo della presa −30%, un passante per volta, griglie da 12 secondi, 5 reclami.
- **Normale**: i valori scritti sopra, 4 reclami.
- **Difficile**: consumo +20%, passanti che si fermano a chiacchierare, griglie da 7 secondi, colpi di pressione annunciati dall'idrante che si gonfia un secondo e mezzo prima, 3 reclami.

### Progressione e imprese
Le richieste esaudite in totale aprono quattro piazze: Sagra della salsiccia, Mercato (25: tendoni che fermano il getto e lo fanno colare ai lati), Matrimonio (70: tanti passanti e poche griglie), Notte dei falò (130). I punti sono uguali in tutte. C'è anche la piazza del giorno, uguale per tutti. Si sbloccano bocche d'ottone diverse, solo estetiche: cobra, papera, drago, trombone (15, 50, 100 e 180 richieste).

Imprese del gioco: «Pollice verde» (tre aiuole con la stessa presa), «Domatore» (cinque prese al volo di fila), «Pranzo tranquillo» (un pranzo intero a Difficile senza reclami). Rimaste fuori: «Ascensore per gatti» (tre gatti in una partita), «Aria nuova» (la prima parrucca sulla statua).

### Perché diverte
Agguantare un serpente impazzito dà un brivido immediato, e puntare il getto dà potenza. Poi viene l'avidità: la fontana è quasi piena, i guanti sono sul rosso, ancora mezzo secondo. L'acqua fa cose divertenti a tutto quello che tocca, anche quando si sbaglia. A volume spento si guardano i guanti, il fumo e i contorni.

### Direzione artistica 3D low-poly
Piazza di mattoni vista da davanti e dall'alto a 50 gradi, luce ambrata di ottobre, ombre color prugna. Il selciato è liscio e poco contrastato perché si leggano l'anello d'ombra e l'acqua, che è il colore più chiaro della scena. Il tubo è una curva del canvas con uno sprite di anello ripetuto; getto, spruzzi, fumo e bagnato a terra sono disegnati. Le persone hanno 2 pose e il passo lo fa il canvas con un dondolio.

### Modelli 3D

- **Manichetta, guanti e idrante**: Bocca d'ottone #D8A032 a tronco di cono lunga 0,8 con labbro spesso, due occhietti a bottone e sopracciglia: 5 inclinazioni da specchiare e 2 espressioni (dispettosa, domata). Segmento di tubo tela panna #EADFC8 con riga rossa, 0,3 x 0,35, da ripetere nella curva. Tratto finale con tre tacche verde #5C8F4A, gialla #E8B53A e rossa. Coppia di guantoni da pompiere cuoio #8A4B2A con polsino giallo, 2 pose (stretti, che scivolano). Idrante tozzo alto 1,2 vermiglio #D8402B con cappello a cupola e due bocchettoni, normale e gonfio. Quattro bocche estetiche: cobra, papera, drago, trombone.
- **Gente della sagra**: Figure a birillo alte 1,1 con testa grande, 2 pose ciascuna (cammina, zuppo coi vestiti incollati). Contessa: abito prugna #6E3B5E, parrucca a torre argento #D9D3CC come sprite separato. Gelataio: carretto a mano e divisa a righe verdi. Sposi in un blocco solo, bianco e carbone. Parroco tondo in tonaca vicino alla griglia: agitato e benedicente. Sindaco con fascia tricolore: applaude, chiude la valvola. Tavolata dei tre pompieri col tovagliolo, larga 2, in 4 varianti di portata. Gatto grigio #7E7C86: aggrappato, seduto sul getto, a terra che si scrolla.
- **Richieste da esaudire**: Oggetti alti 0,8-1,5, ognuno in 2-3 stati. Griglia a mezzo bidone con salsicce: che fuma, in fiamme, spenta con vapore. Aiuola in cassetta di mattoni: secca #B58A55 e fiorita con tulipani arancio e viola. Fontana ottagonale di pietra #C9B79C con vasca vuota e piena, il livello lo disegna il canvas. Giostrina a tre cavallini con tettuccio a spicchi, base e tettuccio separati per farla girare. Statua del fondatore a cavallo di un'oca, base per le parrucche. Fumetti con icona per ogni richiesta.
- **Quattro piazze**: Selciato di mattoni #B8623F a spina larga con almeno il 70% libero, cornice di case ocra #D99A4E con persiane verde bottiglia #2F5D46 alta un quinto dello schermo, campanile a sinistra con cornicione per il gatto. Sagra: festoni di foglie, balle di paglia, banco delle salsicce. Mercato: tre tendoni a righe da mettere in campo. Matrimonio: arco di fiori, sedie. Notte dei falò: stesso selciato virato a prugna, lanterne e braci. Fondale e terreno sono due immagini separate.

**Palette**: «Mezzogiorno di sagra», autunnale, terrosa e calda: mattone #B8623F, ocra #D99A4E, vermiglio #D8402B, ottone #D8A032, senape #E8B53A, verde bottiglia #2F5D46, verde vite #5C8F4A, prugna #6E3B5E, pietra #C9B79C, tela #EADFC8, cuoio #8A4B2A, carbone #2C2326. L'azzurro ghiaccio #BFEFFF è riservato all'acqua; il contorno bianco segna solo chi non va bagnato.

## Tutti a Letto al Grand Hotel

**✅ È diventato un gioco:** [games/tutti-a-letto-grand-hotel](games/tutti-a-letto-grand-hotel/) (scheda Telefonino della Sala Giochi).

**Genere**: Rompicapo d'azione: scrolli il tappeto e un'onda lancia gli ospiti addormentati nelle loro stanze · **id**: `tutti-a-letto-grand-hotel` · **prefisso**: `tappetone` · **modelli**: [modelli-3d/tutti-a-letto-grand-hotel](modelli-3d/tutti-a-letto-grand-hotel/)

![Scena di Tutti a Letto al Grand Hotel](modelli-3d/tutti-a-letto-grand-hotel/scena.png)

### Gancio
Dopo il veglione gli ospiti del Grand Hotel Sbadiglio si sono addormentati tutti sul tappeto rosso del corridoio. Il facchino Ambrogio non ha voglia di portarli in braccio: prende un capo del tappeto e dà una scrollata. L'onda corre lungo il corridoio, passa sotto la contessa e la lancia, sempre russando, dalla porta della sua stanza. Se esageri finisce appesa al lampadario.

Nella raccolta «Via la Tovaglia!» sfila un tessuto con uno strappo e tutto deve restare fermo: qui la stoffa resta e trasporta un'onda che deve far volare. «Lanterne sul Fiume» spinge lanterne con piccole onde, piano e senza lanci. «Il Gran Crollo» propaga una caduta lungo una fila disegnata. «L'Ascensorista» lavora in un albergo ma ordina le fermate. «Domatore di Pulci» carica il salto di un personaggio solo. Fra le idee, «La Corsa dei Letti» è una gara. Nessun gioco ha onde che si consumano o si sommano.

### Come si gioca (verticale, un pollice)
Il corridoio sale verso l'alto dello schermo. Il bordo del tappeto è a tre quarti, nelle mani di Ambrogio, e il pollice lavora sotto. Un gesto solo.
- **Scrollare**: scorri verso l'alto e lascia. Mentre il dito sale, il bordo del tappeto si alza davvero e si ferma su una di tre tacche dorate: si accendono a circa 20, 60 e 120 punti di dito, più ravvicinate se si parte molto in alto. Onda **bassa, media, alta** (1, 2, 3). Quando lasci, l'onda parte. Va bene sia il colpo secco sia il gesto lento: conta solo quanto è alto. Tornando in fondo prima di lasciare si annulla.
- **Vedere prima**: a tappeto alzato, sul primo ospite che l'onda incontrerà appare una piccola freccia: verde per la sua stanza, bianca per avanti, indietro o una stanza d'altri vuota, rossa per lampadario, scale o stanza occupata. A Facile compare su tutti quelli che l'onda sposta.
- **Due onde**: l'onda alta va più svelta (3,2 file al secondo) di quella media (2,4) e di quella bassa (1,7). Se una ne raggiunge un'altra si sommano, fino a 4. Finito l'ultimo ospite l'onda corre via più del doppio più svelta, così non si aspetta.
- **In orizzontale** il corridoio corre da sinistra a destra, Ambrogio sta a sinistra e il pollice in basso a destra; si scorre ancora verso l'alto. File, tempi e corsa del dito sono gli stessi, con le porte sopra e sotto: coi bot i due versi valgono uguale.
- **Tastiera**: 1, 2 e 3 per le tre altezze, oppure freccia su (o Spazio) tenuta, che sale di una tacca ogni 0,3 secondi; vale l'ultimo tasto premuto, e freccia giù annulla.
- **Prima partita**: una lezione in cinque parti, senza punti: un leggero, una media, un pesante da riportare indietro, una leggera da mandare avanti, e tre con un'onda sola.

### La regola dell'onda
Il tappeto ha 6 file, e accanto a ogni fila c'è una porta con un simbolo e un colore. Ogni ospite ha lo stesso simbolo sul pigiama e un peso che si vede dalla stazza: **leggero 1, medio 2, pesante 3**. Quando l'onda gli arriva sotto:
- **onda uguale al peso**: vola nella porta accanto. Se è la sua, è a letto; se è di un altro torna sul tappeto, ed è un guaio (con l'urlo) solo se dentro dorme già qualcuno;
- **onda più alta di 1**: salta alla prima fila libera dopo e continua a dormire; dall'ultima fila finisce giù per le scale;
- **onda più bassa di 1**: gli scivola sotto e lo lascia una fila più indietro; sulla prima fila resta dov'è;
- **più alta di 2 o più**: lampadario;
- **più bassa di 2**: passa sotto senza muoverlo.

Ogni ospite che un'onda sposta o lancia le toglie 1 di altezza. Un'onda alta può quindi mandare a letto un pesante, poi un medio, poi un leggero: il colpo perfetto. Niente è a sorte, e ogni piano è controllato da un risolutore che trova una strada senza guai coi tempi di una persona, e almeno un colpo doppio. Chi ha passato la sua porta e con un'onda semplice non ci può tornare dopo un attimo si rigira da solo e rotola verso casa: ogni sbaglio si rimedia.

### Perché bisogna sbrigarsi
Gli ospiti **si girano nel sonno**: ogni 6 secondi uno borbotta, mostra per 1,2 secondi da che parte sta per rotolare e cambia fila. Può rovinare un colpo o prepararlo, se si aspetta, ma non cambia mai l'esito di un'onda già partita. Se nessuna scrollata serve a niente qualcuno si gira prima, così non ci sono tempi morti. A Normale e Difficile chi supera l'ultima fila rotola giù per le scale: un guaio, annunciato 3,4 secondi prima. Intanto dall'ascensore, in fondo, ne arrivano altri, con la fila d'arrivo segnata sul tappeto: finché ce ne sono, sul tappeto restano da due a cinque ospiti, quindi c'è sempre qualcosa da fare. Un'onda che non sposta nessuno, anche se si è sommata a un'altra, torna indietro e ribalta Ambrogio per un secondo: scrollare a raffica non conviene.

### Ciclo di una partita (da poco più di un minuto a due minuti)
Quattro **piani** da 28 secondi: velluto rosso, verde palma, blu notte, attico dorato. Gli ospiti sono 5, 5, 6 e 6, mai due volte lo stesso nello stesso piano. Chi finisce prima aggiunge al piano dopo i secondi avanzati, fino a 10. L'ascensore porta su Ambrogio in un secondo e mezzo, e intanto si vede già il corridoio nuovo.

Lampadario, stanza occupata e scale sono **guai** e accendono una delle cinque spie del portiere di notte; un piano finito in tempo ne spegne una, se almeno metà degli ospiti è a letto. Chi resta sul tappeto a tempo scaduto è un guaio, due se sono in tre o più; chi è ancora in ascensore non conta. Alla quinta spia si accendono tutte le luci, si svegliano tutti e la partita finisce.

### Punteggio
- Ospite nel suo letto: 100 punti; pesante 150.
- **Stessa onda**: due ospiti a letto con un'onda sola ×3 a testa, tre ×5.
- **Onda sommata** che manda a letto qualcuno: +100.
- Piano finito in tempo: 200, più 10 per ogni secondo rimasto e +150 se è senza guai. Vale solo se almeno metà degli ospiti è a letto.
- Una partita discreta a Normale vale circa 4.000-6.000 punti, misurati con il bot; chi scrolla a caso, sempre uguale o a raffica resta di solito sotto i 700. Trofei a 2.500, 5.000 e 6.000.
- Record in `tappetone-best-<difficoltà>`.

### Difficoltà
- **Facile**: piani da 32 secondi, 19 ospiti in tutto, solo leggeri e medi nei primi due piani, frecce su tutti, uno si gira ogni 9 secondi, niente cadute dalle scale nel sonno, 7 spie.
- **Normale**: i valori scritti sopra, 5 spie.
- **Difficile**: 24 ospiti, si girano ogni 4 secondi, fino a 5 insieme, un carrello delle colazioni che abbassa di 1 le onde che lo toccano, piani da 24 secondi, 4 spie.

### Progressione e imprese
Gli ospiti messi a letto riempiono il registro dell'albergo e aprono quattro ali: Corridoio, Terme (30: tappeto di spugna, onde tutte più lente), Transatlantico (80: ogni 10 secondi il rollio fa scivolare tutti di una fila, con l'orizzonte che avvisa), Castello (150: ogni 10 secondi due stanze si scambiano l'insegna, dopo aver lampeggiato; se intanto qualcuno va a letto in una delle due, lo scambio salta). I punti sono uguali in tutte. C'è anche la notte del giorno, con gli stessi ospiti e le stesse stanze per tutti. Ambrogio cambia berretto, solo estetica: tamburello, turbante, marinaio, elmo (0, 15, 50 e 110 ospiti a letto).

Imprese del gioco: «Tre in un'onda» (tre a letto con una sola onda), «Onda su onda» (un ospite a letto con due onde sommate), «Silenzio di velluto» (quattro piani senza guai). Rimaste fuori: «Buonanotte, eccellenza» (il primo ospite sul lampadario), «Mani in tasca» (approfittare di uno che si gira da solo per metterlo a letto con la scrollata dopo).

### Perché diverte
Scrollare un tappeto è un piacere anche a vuoto, e l'effetto arriva dopo, con quell'attimo di fiato sospeso. Nei primi dieci secondi si lancia una contessa a letto; al terzo piano ci si accorge che un'onda sola può sistemarne tre. Gli sbagli sono da comiche e si spiegano da soli, perché l'ospite finisce proprio dove l'ha mandato quell'altezza. A volume spento parlano tacche, frecce e simboli.

### Direzione artistica 3D low-poly
Corridoio art déco visto dall'alto a 55 gradi, in prospettiva leggera: la fila più lontana resta almeno al 75% della più vicina, così si leggono i simboli. Luce ambrata dalle applique, pareti scure e quasi piatte, tappeto rosso come zona più viva. Il tappeto è un'immagine tagliata a strisce orizzontali che il canvas alza e schiarisce al passaggio dell'onda, con l'ombra sotto. Ogni ospite ha 5 sprite (disteso, di schiena, in volo, appeso e, per il risveglio generale, furioso in piedi); la rotazione in aria e il respiro li fa il canvas. A letto si vede dalla porta aperta solo il piumone che si gonfia.

### Modelli 3D

- **Ambrogio il facchino**: Magro e lungo, alto 1,5, visto da dietro a tre quarti dall'alto. Giacca corta verde petrolio #1F5E63 con bottoni oro, tamburello in testa, baffetti #3B2430, borse sotto gli occhi. 5 pose: regge il bordo in basso, braccia a metà, braccia in alto (le tre tacche usano le ultime due con uno spostamento), ribaltato a gambe all'aria, dito sulle labbra soddisfatto. Mani guantate bianche che stringono il bordo dorato del tappeto. Tre berretti estetici separati.
- **Sei ospiti addormentati**: Tutti a occhi chiusi, 3 pose ciascuno: disteso sul tappeto, in volo a stella, appeso. Leggeri (0,7): bambino in marinara celeste, ballerina sottile col tutù rosa cipria #E8B7B0. Medi (1 x 0,6): contessa in abito malva #9A6BA8 con diadema, cuoco col cappello alto. Pesanti (1,4 x 1): baritono in frac teso sulla pancia, generale tondo con medaglie e giacca bordeaux #7A1F35. Le stazze si devono riconoscere anche in nero: stretto, medio, a botte. Il simbolo della stanza (luna, stella, quadri, foglia, corona, goccia) sta su un distintivo tondo disegnato dal canvas.
- **Porte, letti e oggetti**: Porta a due pannelli alta 1,6 in noce #4A2A2C con cornice a ventaglio oro #D9AE55, 3 stati: chiusa, aperta con luce calda, occupata con piumone gonfio che si intravede. Targa tonda per simbolo e colore. Lampadario a gocce largo 1,4, normale e piegato dal peso. Carrello delle colazioni con cloche, vaso con palma, armatura per il Castello, salvagente per il Transatlantico. Quadro del portiere con cinque spie, spente e accese. Porta dell'ascensore a freccia, aperta e chiusa.
- **Corridoi e tappeti**: Quattro tappeti larghi 3,2 con bordo oro e motivo a ventagli molto tenue, in immagini piatte da deformare: rosso velluto #A3263A, verde palma #2F6B57, blu notte #27386E, oro spento #B08A45. Pareti laterali in strisce ripetibili con applique a conchiglia e boiserie scura, pavimento a scacchi appena visibile. Fondo con ascensore, orologio e pianerottolo delle scale. Varianti: piastrelle e vapore per le Terme, oblò per il Transatlantico, pietra e stendardi per il Castello.

**Palette**: «Dopo il veglione», notturna, vellutata e art déco: rosso velluto #A3263A, bordeaux #7A1F35, noce #4A2A2C, verde petrolio #1F5E63, blu notte #27386E, malva #9A6BA8, rosa cipria #E8B7B0, avorio #F6E9D2, ambra applique #F2B866, nero caffè #21161B. L'oro #D9AE55 è riservato alle tacche, ai simboli e alla cresta dell'onda; il verde menta #8FE3B5 compare solo nella freccia «è la sua stanza».

## Doccia Scozzese

**✅ È diventato un gioco:** [games/doccia-scozzese](games/doccia-scozzese/) (scheda Telefonino della Sala Giochi).

**Genere**: Tempismo e anticipo: una manopola sola e tubi pieni di ritardo · **id**: `doccia-scozzese` · **prefisso**: `docciascoz` · **modelli**: [modelli-3d/doccia-scozzese](modelli-3d/doccia-scozzese/)

![Scena di Doccia Scozzese](modelli-3d/doccia-scozzese/scena.png)

### Gancio
Pensione Tubi Storti, ore sette, una doccia sola e la fila in accappatoio. Il cliente grida «più calda!», tu giri la manopola, non succede niente, giri ancora... e due secondi dopo arriva la lava. L'acqua che esce adesso è quella che hai deciso prima: impari a guardare dentro i tubi di vetro, dove i tratti rossi e blu viaggiano piano verso la testa del malcapitato.

Nella raccolta «Il Fabbro», «Il Frantoio» e «Il Soffiatore di Vetro» hanno una temperatura da tenere, ma come passaggio di un mestiere e con effetto immediato. «La Temperatura Giusta» parla di modelli linguistici, «Radio Notturna» cerca una frequenza che risponde subito, «Il Passo Giusto» regola due valori e poi guarda. «Tubi e Topi» e «Idraulico Lampo» usano condotti da percorrere o costruire. «Il Campanaro Matto» è il più vicino per l'anticipo, ma lì si dà uno strappo a tempo su note scritte: qui si regola di continuo un flusso già in viaggio.

### Come si gioca (verticale, un pollice)
In alto il cliente sotto il soffione, al centro il tubo di vetro che scende a serpentina, in basso la grande manopola d'ottone. Un gesto solo.
- **Girare**: trascini a destra per scaldare e a sinistra per raffreddare, in qualunque punto dello schermo. Conta lo spostamento, non il punto toccato, e la manopola resta dove la lasci: 240 punti di dito vanno da 0 a 100 gradi «di pensione». Per i gradi si guarda il primo tratto di tubo, che esce sopra la manopola e non sotto il dito. Chi preferisce può girare il dito attorno alla manopola: il giro si riconosce dopo un po' di strada e allora si restituisce tutto l'arco già fatto; in basso, dove girare e trascinare vanno in versi opposti, un tratto corto vale come trascinamento.
- **Leggere il tubo**: l'acqua viaggia a velocità costante e ci mette **2,2 secondi** dalla manopola al soffione. Il colore va dal blu al rosso passando per il panna, e in più cambia la trama: fiocchi per il freddo, niente per il tiepido, bollicine per il caldo.
- **Leggere il cliente**: accanto alla sua testa c'è un termometro corto con una fascia verde (quello che vuole) e una goccia (quello che riceve). Quando la goccia è nella fascia lui è beato, e la faccia lo dice prima del termometro.
- **In orizzontale** il cliente sta a sinistra, il tubo corre in alto da destra a sinistra e la manopola occupa l'angolo destro; il muro di piastrelle è una sola tinta.
- **Tastiera**: frecce sinistra e destra, più svelte se tenute. Col mouse va anche la rotella.
- **Prima partita**: una lezione in quattro parti, senza punti e a velocità vera: girare e aspettare, una voglia nuova, la lavatrice, una voglia senza aiuto.

### Il ritardo è leale
Tutto ciò che cambia si vede arrivare prima, con più di 3 secondi di anticipo: il tempo del tubo più 1,1-1,5 secondi, secondo la difficoltà. Un errore è quindi sempre una lettura mancata, mai sfortuna: ogni partita è provata prima da una mano simulata, che deve finirla senza un urlo.
- **Nuova voglia**: la prossima fascia compare a righe accanto al termometro e un cerchio si chiude sulla manopola. Quando è chiuso è il momento di girare; poi una tacca viaggia nel tubo insieme all'acqua nuova, e quando arriva la fascia si sposta. Chi ha fretta rovina la fine della voglia di prima. Il primo cliente la cambia solo dopo che la prima acqua è arrivata, così c'è il tempo di fare la prima girata.
- **Lavatrice della vicina**: a metà tubo c'è una valvola. La lavatrice lampeggia e poi, per circa 3 secondi, l'acqua che passa di lì perde 28 gradi (34 a Facile, 25 a Difficile). Un secondo cerchio dice quando tornare com'era. Si compensa mandando in anticipo un tratto più caldo, e quel tratto si vede incontrare quello gelido e diventare giusto.
- **Caldaia che rutta**: la valvola aggiunge gli stessi gradi per lo stesso tempo; la caldaia prima gonfia le guance.
- **Tubo lungo**: dal quarto cliente a Normale, e dal terzo a Difficile, fra un cliente e l'altro il tubo si allunga di 0,2-0,3 secondi alla volta, fino a 2,8 e a 3,4. È disegnato: il tubo è davvero più lungo. Anche gli avvisi si allungano della stessa misura.

### Ciclo di una partita (da un minuto e mezzo a due minuti)
**Sei clienti** su otto possibili, in ordine sempre diverso. Mentre la goccia è nella fascia la **schiuma** sale di 8 al secondo, e a 100 il cliente esce cantando: con buona mano ci vogliono 13-15 secondi. Fuori dalla fascia la schiuma si ferma; se la goccia è lontana dal bordo più di 25 gradi (18 a Difficile) per un secondo intero arriva un **urlo**, poi ci sono 2 secondi di tregua. Dopo 30-36 secondi il cliente se ne va comunque, insaponato a metà, e vale come un urlo.

Il cambio dura 1,5 secondi e non è una pausa: il cliente dopo tiene in mano un cartello con la sua fascia, quindi conviene riempire il tubo per lui mentre quello prima si asciuga. Al **quarto urlo** la padrona chiude il rubinetto generale e la partita finisce. Passati tutti e sei, si finisce bene se almeno quattro sono puliti.

### I clienti
Ognuno ha una fascia, larga 18 gradi a Normale, e un modo di cambiare idea.
- **Pinguino**: comincia fredda, poi va da fredda a tiepida.
- **Cuoca**: comincia calda, sopra i 70, e la cambia di colpo.
- **Cantante**: cambia a ogni strofa, ogni 3 secondi circa, caldo e freddo alternati.
- **Vichingo**: vuole la doccia scozzese vera, da un estremo all'altro, ma con fascia larga 26.
- **Nonna**: tiepida, stretta 14, e quando c'è lei la vicina fa più spesso il bucato.
- **Pecora**: la fascia si sposta piano verso il freddo mentre la lana si gonfia; ogni tanto si scrolla e la rivuole calda.
- **Robot di latta**: due fasce a gradino, con conto alla rovescia sul petto.
- **Sub**: a metà strada, un po' fredda, e ogni tanto chiude gli occhi: il termometro si appanna per 2 secondi e resta solo il tubo da leggere.

### Punteggio
- Ogni secondo nella fascia: 15 punti; nei 6 gradi centrali 25.
- **Beatitudine**: 5 secondi filati nella fascia ×2, 10 secondi ×3; si azzera uscendo.
- **Cambio pulito**: nuova voglia raggiunta senza uscire dalla fascia per più di mezzo secondo, +80. Il premio arriva un secondo e mezzo dopo, o subito se il cliente esce prima.
- **Compensata**: lavatrice, caldaia o braciere passati senza uscire dalla fascia per più di mezzo secondo, +120. Conta anche il ritorno: si guarda fino a un secondo e mezzo dopo la fine.
- Cliente pulito: 200, più 10 per ogni secondo sotto i 24.
- **Pronta all'arrivo**: goccia già nella fascia quando il cliente entra, +100.
- Coi bot una partita discreta a Normale vale da 4.500 a 6.700 punti, secondo quanto è pronto il giocatore simulato; una ottima 8.400. Trofei a 3.200, 5.500 e 8.000.
- Record in `docciascoz-best-<difficoltà>`.

### Difficoltà
- **Facile**: ritardo di 1,6 secondi senza anse, fasce larghe 26, di solito un solo disturbo per cliente, 6 urli.
- **Normale**: i valori scritti sopra, 4 urli.
- **Difficile**: ritardo da 2,6 a 3,4 secondi, fasce larghe 13, lavatrice e caldaia anche insieme, 3 urli che arrivano già a 18 gradi dalla fascia: ignorare la lavatrice o la caldaia di solito fa urlare.

Tenere la manopola ferma a metà va bene soltanto per la nonna, e solo finché la vicina non fa il bucato: coi bot non arriva mai al bronzo.

### Progressione e imprese
I clienti puliti aprono quattro bagni: Pensione, Palestra (10 clienti: due docce sullo stesso tubo, da accontentare con la zona in cui le fasce si toccano; fuori di lì se ne accontenta uno solo e vale meno di un terzo), Nave (25: il tubo ha una spirale e l'acqua rallenta in salita, a vista, ma il tempo in tutto è lo stesso), Terme romane (45: un braciere al posto della caldaia, che scalda di meno e dura il doppio). I punti sono uguali in tutti. Si sbloccano manopole estetiche: timone, ciambella, girasole, volante. C'è anche la mattina del giorno, uguale per tutti.

Imprese: «Bucato? Quale bucato?» (tre guasti compensati nella stessa partita), «Acqua in bocca» (sei clienti puliti senza un urlo), «Tutta la strofa» (la cantante pulita senza lasciarla mai fuori dalla fascia più di mezzo secondo).

### Perché diverte
È una scenetta che tutti hanno vissuto, e il primo errore fa ridere perché è colpa della fretta. Poi scatta qualcosa: si smette di guardare la faccia e si guarda il tubo, e si comincia a mandare acqua a qualcuno che non è ancora arrivato. Far incontrare a metà strada un tratto bollente e uno gelido, e vedere uscire un tiepido perfetto, è una piccola magia. Brividi, vapore e canto si leggono tutti a volume spento.

### Direzione artistica 3D low-poly
Bagno d'epoca visto di fronte, piastrelle verde giada e rosa cipria, luce morbida e vapore: allegro ma ordinato, con il tubo di vetro come unica cosa satura. Il cliente è un mezzo busto da dietro la tenda, grande un terzo dello schermo, con corpo unico e facce separate. Acqua nel tubo, getto, schiuma, vapore e termometro sono disegnati nel canvas; il tubo è fatto di tre pezzi ripetuti. La manopola è uno sprite solo che ruota.

### Modelli 3D

- **Otto clienti con la cuffia**: Mezzi busti alti 1,2, spalle nude o pelose e cuffia da doccia a pallini. Un corpo per ciascuno e 4 facce sovrapponibili: gelata, beata, bollente, che urla. Pinguino inchiostro e panna col becco #F2A03D. Cuoca robusta con guance rosse. Cantante lirica con ciglia lunghe e braccio alzato. Vichingo con barba arancio #D9743A e cuffia con le corna. Nonna minuta con bigodini. Pecora lana #F4EFE3, in 2 volumi (normale, gonfia). Robot di latta #A9B8BD con quadrante sul petto. Sub con maschera e boccaglio. Versione in accappatoio per la fila: una sagoma comune e testa cambiata, più il cartello.
- **Manopola e tubi**: Manopola d'ottone #C9983F larga 2,2 a cinque razze arrotondate con pomello di ceramica e freccia, vista di fronte. Tubo di vetro con raccordi d'ottone in 3 pezzi modulari larghi 0,5: dritto, curva a 90 gradi, valvola con volantino. Il vetro è uno sprite semitrasparente con riflesso, da mettere sopra l'acqua disegnata. Soffione a girasole largo 1. Quattro manopole estetiche: timone, ciambella, girasole, volante.
- **Caldaia, lavatrice e padrona**: Caldaia a pancia tonda alta 1,6, smalto carta da zucchero #6F93A8 con sportello come bocca e due manometri come occhi: tranquilla, guance gonfie, che rutta vapore. Per le Terme un braciere, fatto apposta per il gioco. Lavatrice della vicina che spunta da una finestrella nel muro, bianca con oblò: ferma, lampeggiante, che balla. Padrona signora Tubina: alta e stretta, grembiule a fiori, chiave inglese; pose braccia conserte, che chiude il rubinetto, applauso. Paperella, saponetta, spugna, asciugamano arrotolato.
- **Quattro bagni**: Muri quasi piatti, in due tinte vicine. Pensione: piastrelle verde giada #9CCDB4 con fascia rosa #EDB9B4, vasca a zampe di leone, tenda crema su anello, scaldasalviette. Palestra: piastrelle lilla, armadietti, due soffioni. Nave: lamiera panna con rivetti, oblò, tubo a spirale. Terme romane: marmo, mosaico con delfini, colonnine. Ogni bagno ha pavimento e tenda separati e, di lato, il corridoio con la fila in accappatoio.

**Palette**: «Pensione Tubi Storti», retrò, lattea e vaporosa: verde giada #9CCDB4, verde piastrella scuro #4F8F7B, rosa cipria #EDB9B4, crema smalto #FAF3E3, carta da zucchero #6F93A8, ottone #C9983F, lilla #C5B5DC, legno di pino #C99B6B, inchiostro verde #24403C. Il blu gelo #2E7BD6 e il rosso bollore #E5402F sono riservati all'acqua; il verde vivo #37C46B alla fascia da centrare.

## Il Gatto in Grembo

**✅ È diventato un gioco:** [games/il-gatto-in-grembo](games/il-gatto-in-grembo/) (scheda Telefonino della Sala Giochi).

**Genere**: Mano leggera: allunghi un braccio di gomma per tutta la stanza senza svegliare il gatto · **id**: `il-gatto-in-grembo` · **prefisso**: `gattogrembo` · **modelli**: [modelli-3d/il-gatto-in-grembo](modelli-3d/il-gatto-in-grembo/)

![Scena di Il Gatto in Grembo](modelli-3d/il-gatto-in-grembo/scena.png)

### Gancio
Il gatto Budino si è finalmente addormentato sulle tue ginocchia, quindi non puoi più alzarti. Ma il bollitore fischia, il telefono squilla, il telecomando è sul tappeto e fuori piove sul bucato. Dalla poltrona allunghi un braccio di gomma lungo quanto la stanza, fra vasi e campanelli, mentre un orecchio peloso si gira piano verso di te.

Nella raccolta «Gatto Ladro» e «Il Fantasma Timido» muovono un personaggio furtivo fra sguardi e guardie. «La Soffitta della Zia» ferma i giocattoli guardandoli. «Il Collo del Brontosauro» allunga un collo per mangiare e «Serpentone» cresce mangiando, senza ritirarsi. «Il Dentista dei Draghi» fa scappare la mano davanti a un segnale. Fra le idee, «Tip Tap sul Pianerottolo» ha un vicino che dorme, ma è un gioco di ritmo. Nessun gioco lascia seduti a raggiungere tutta la stanza, con la velocità del dito che diventa rumore.

### Come si gioca (verticale, un pollice)
La stanza si vede dall'alto a tre quarti. Poltrona e Budino stanno in basso, a tre quarti dello schermo, e la stanza riempie i due terzi sopra. La mano parte dalla poltrona e copia il dito; il pollice può lavorare ovunque, perché conta lo spostamento e non il punto toccato, e così non la copre.
- **Allungare**: trascini e la mano va dove vai tu, 0,8 punti per ogni punto di dito: un po' meno del dito, così si riesce ad andare piano. La manica la segue lungo la strada fatta. Se la mano ripassa sulla manica, il giro in più si riavvolge da solo; a fine manica si torna indietro lungo il braccio.
- **Prendere**: la mano afferra da sola l'oggetto della lista quando gli arriva sopra. Il resto della stanza non si prende per sbaglio.
- **Tirare a sé**: con l'oggetto in mano basta trascinare verso il basso, come per tirare una corda, anche a più riprese. Il braccio torna per la strada dell'andata e l'oggetto finisce sul tavolino.
- **Fermarsi**: alzi il dito. La mano resta dov'è e l'altra accarezza Budino (solo il telefono, col suo filo, torna indietro): è l'unico modo di calmarlo e viene naturale.
- **In orizzontale** la poltrona sta a sinistra e la stanza si apre a destra per quattro quinti; si tira a sé trascinando verso sinistra. Le pareti restano un bordo sottile.
- **Tastiera**: frecce a colpetti (tenute premute accelerano), con Maiuscolo per andare pianissimo; Spazio tira a sé.

### Il rumore, cioè il rischio
Attorno alla mano c'è un cerchio che si allarga con la velocità. Un secondo cerchio tratteggiato è la **soglia** di Budino in quel momento: finché il primo sta dentro il secondo si è silenziosi. Se esce diventa rosso e il gatto si sveglia un poco alla volta, tanto più in fretta quanto più si esagera. Il risveglio va da 0 a 100 e si legge dal gatto: occhi chiusi, una fessura, mezzo aperti, spalancati. Accarezzandolo cala di 20 al secondo.

La soglia segue il sonno. Ogni cambio è annunciato per 0,8 secondi a Normale:
- **Respira**: soglia normale, 74 punti della stanza al secondo.
- **Sogna**: le zampe corrono; per 2,6 secondi la soglia sale a 160 e si può volare.
- **Orecchio dritto**: l'orecchio si gira prima, poi per 1,6 secondi la soglia scende a 16. Meglio fermarsi.

Sogni e orecchi si alternano in ordine sempre diverso ma mai due orecchi di fila, nemmeno dopo un risveglio. Le regole sono tutte misurabili, quindi un bot può giocare migliaia di serate.

### La stanza
- **Vaso, pila di libri, pianta**: se la mano li sfiora dondolano per un secondo e fanno 30 di risveglio; al centro, o di corsa, cadono e ne fanno 60. Hanno un'ombra larga che segna dove cominciano a dondolare. Al ritorno, con l'oggetto in mano, gli ostacoli non contano.
- **Campanello, giradischi e pentole**: basta entrare nel loro bordo a onde, anche pianissimo, 40. Conta il puntino disegnato al centro della mano, non le dita.
- **Topo a molla**: gira su un percorso fisso segnato dalle orme; davanti alla manica stesa o alla mano ferma torna indietro. Toccarlo fa 25.
- **Lunghezza del braccio**: 1,6 volte la strada più lunga fra quelle delle due faccende in vista. La manica si assottiglia e cambia righe quando sta per finire, così un giro inutile si paga.
- **Oggetti delicati**: la tazza di tè trabocca oltre la soglia normale anche se il gatto sogna; il gomitolo rotola via se si tira a scatti; il telefono ha il filo e torna indietro da solo se lo si lascia.

### Ciclo di una partita (circa 2 minuti)
Una **serata** è di 120 secondi con una lista di faccende disegnate, due visibili alla volta, da 12-16 secondi l'una per chi è bravo: si sceglie quale fare prima. Alcune hanno fretta: il bollitore fischia sempre più forte e dopo 14 secondi abbassa la soglia di un quarto finché non lo si spegne; lo stesso fa il telefono. I primi oggetti sono vicini e liberi, poi si allontanano e fra loro e la poltrona ci sono più ostacoli, uno in più ogni due faccende. Disposizione, lista e sonno cambiano a ogni partita, e nessuna cosa da prendere resta nascosta dietro a un mobile o a un ostacolo.

A 100 Budino si sveglia: si stiracchia, dà una zampata alla manica, il braccio torna indietro di colpo e l'oggetto cade a metà strada. Dopo 2 secondi si riaddormenta. Al **terzo risveglio** se ne va offeso su un'altra poltrona e la serata finisce. Allo scadere, con 6 secondi in più per chi ha già un oggetto in mano, arriva la **coperta**: 15 secondi per prenderla e metterla su Budino, senza rischio di perdere quello già fatto.

### Punteggio
- Faccenda finita: 150 punti, 200 se l'oggetto è delicato, 250 se è molto lontano. La tazza che trabocca e il gomitolo che scappa perdono il premio di delicati.
- **Passi di velluto**: risveglio mai sopra 30 durante la faccenda e niente urti, +100.
- **Nel sogno**: ogni 100 punti di strada utile fatti oltre la soglia normale mentre sogna, +10.
- **Statua**: mano ferma entro mezzo secondo dall'orecchio dritto, +40; di fila vale 20 in più ogni volta, fino a 100. La mano dev'essere stata in cammino; al massimo due per faccenda. I punti si segnano subito; un risveglio azzera solo la fila.
- Faccenda urgente chiusa prima che disturbi: +60.
- Oggetto della stanza rovesciato: −80.
- Coperta: 300, più 100 per ogni risveglio non usato (non più delle faccende finite) e 10 per ogni secondo avanzato, se c'è almeno una faccenda.
- Una partita discreta a Normale vale circa 2.300-3.000 punti, misurati con il bot. Trofei a 2.400, 3.200 e 3.600.
- Record in `gattogrembo-best-<difficoltà>`.

Andare sempre pianissimo, senza mai fermarsi sull'orecchio, fa finire quattro o cinque faccende a Normale e vale circa 800 punti; correre sempre sveglia il gatto in pochi secondi. Coi bot chi gioca così così ne finisce sette o otto, chi è bravo una decina.

### Difficoltà
- **Facile**: soglie +30%, orecchio annunciato per 1,2 secondi, manica lunga il doppio della strada, 4 risvegli.
- **Normale**: i valori scritti sopra, 3 risvegli.
- **Difficile**: soglie −25%, annuncio di 0,5 secondi, finti orecchi (se ne muove la punta soltanto), due topi a molla, 2 risvegli.

### Progressione e imprese
Le faccende finite aprono quattro stanze: Salotto, Cucina (6 faccende: piastrelle, le pentole tintinnano), Veranda sotto la pioggia (16: i tuoni coprono ogni rumore per un secondo, e il lampo li annuncia, ma prima del tuono Budino sente come sempre), Baita col camino (30). C'è anche la serata del giorno, con stanza, lista e sonni uguali per tutti; i posti, dopo i primi due, dipendono anche dall'ordine delle faccende. Si collezionano cuscini e collari per Budino, solo estetici.

Imprese del gioco: «Fusa» (una serata senza risvegli, con almeno sette faccende), «Corri nel sogno» (una faccenda muovendo la mano solo mentre Budino sogna), «Tutto a portata di mano» (nove faccende in una serata). Rimaste fuori: «Tuono amico» (prendere il campanello durante un tuono), «Non ero io» (il primo vaso rotto).

### Perché diverte
Chi ha avuto un gatto addosso ride subito, gli altri capiscono in un attimo. È un gioco in cui il pollice impara a essere leggero: si va svelti, si vede l'orecchio, ci si blocca col telefono in mano. La lista mette fretta, il gatto chiede calma, e i sogni sono l'attimo di libertà in cui si recupera tutto. Suoni non ne servono: il rumore qui si vede.

### Direzione artistica 3D low-poly
Sera di pioggia: finestre blu, una lampada ambrata vicino alla poltrona e il resto in penombra morbida, con pavimento e tappeto poco contrastati. Gli oggetti della lista hanno un filo di luce sul bordo. Manica e cerchi del rumore sono disegnati nel canvas lungo il percorso; mano e polsino sono sprite ruotati. Budino è il punto più caldo dello schermo, sempre ben visibile sotto la stanza, e respira con una deformazione dello sprite.

### Modelli 3D

- **Budino e la poltrona**: Gatto rosso #E08A3C tondissimo, a ciambella, largo 1,2, con righe #B9622A, pancia crema e naso rosa. 8 sprite: dorme, sogna con le zampe tese, orecchio dritto, occhi a fessura, occhi mezzi aperti, sveglio che si stiracchia, offeso di spalle, beato sotto la coperta. Orecchio separato da ruotare. Poltrona bassa larga 2,2 verde muschio #5E7A4C a fiori, braccioli tondi, vista dall'alto a tre quarti; gambe in pigiama a righe e pantofole a forma di coniglio. Mano sinistra che accarezza, sprite a parte.
- **Braccio e oggetti della lista**: Mano destra paffuta 0,5, carnagione #E2B08C, vista dall'alto in 3 pose (aperta, che stringe, dito sulle labbra) con polsino di maglia #C8553D e panna; la manica a righe è disegnata dal canvas. Dodici oggetti da 0,4-0,7, uno sprite ciascuno: tazza fumante, bollitore smaltato, telecomando, telefono a disco bordeaux, scatola di biscotti, occhiali, gomitolo, libro, ombrello, ciotola, lettera, coperta a quadri piegata. Il bollitore ha anche la versione che fischia. Icone della lista ricavate dagli stessi sprite.
- **Ostacoli rumorosi**: Oggetti visti dall'alto a tre quarti, 2 stati (in piedi, caduto o rotto), il dondolio lo fa il canvas. Vaso alto di ceramica turchese spento #4F8C8A, pila di cinque libri storti, pianta con foglie larghe in vaso di coccio, campanello da portineria in ottone #C79A45, giradischi a valigetta con braccetto, pentole impilate. Topo a molla grigio lavanda con chiave sulla schiena, 2 pose. Tavolino tondo accanto alla poltrona dove si accumulano le cose prese.
- **Quattro stanze di sera**: Stanze a scatola senza parete frontale, pavimento libero almeno al 65%. Salotto: parquet noce #7A5238, tappeto ovale ocra, libreria e finestra con gocce sul fondo, lampada a stelo con cono di luce. Cucina: piastrelle salvia, credenza, fornelli. Veranda: vetrate, bucato steso, lampo in lontananza. Baita: assi grezze, camino acceso, sci alla parete. Mobili bassi fissi inclusi nel fondale, mobili da girare come sprite separati: divanetto, tavolo da tè, pouf, attaccapanni.

**Palette**: «Sera di pioggia in poltrona», raccolta, in penombra e lanosa: blu finestra #2D4262, ardesia #475872, noce #7A5238, muschio #5E7A4C, ocra tappeto #C28F3E, ambra lampada #F4C67A, crema lana #F1E3C6, mattone maglia #C8553D, arancio gatto #E08A3C, turchese spento #4F8C8A, lavanda grigia #9C93AE, ombra #231F2B. Il rosso #FF4D4D è riservato al cerchio del rumore che esce dalla soglia.

## Le terze cinque, già diventate giochi

*Chiudi Quella Valigia!*, *La Corda la Giri Tu*, *Biscotti col Bungee*, *Coda di Mucca* e *Il Gran Crollo*: ormai sono tutte e cinque giochi della raccolta.

![Le terze cinque scene e i modelli](modelli-3d/anteprima-3.jpg)

- ✅ **Chiudi Quella Valigia!** ([fatto](games/chiudi-quella-valigia/)): Tiri la cerniera di una valigia che scoppia e ricacci dentro calzini e salami prima che s'incastri.
- ✅ **La Corda la Giri Tu** ([fatto](games/la-corda-la-giri-tu/)): Giri la corda col pollice e la fai passare sotto le zampe proprio mentre tutti sono in aria.
- ✅ **Biscotti col Bungee** ([fatto](games/biscotti-col-bungee/)): Fai saltare biscotti spericolati nella tazza e li tiri su quando sono inzuppati al punto giusto.
- ✅ **Coda di Mucca** ([fatto](games/coda-di-mucca/)): Sei la coda di una mucca nervosa: la fai schioccare per scacciare le mosche senza colpire il fattore.
- ✅ **Il Gran Crollo** ([fatto](games/il-gran-crollo/)): Disegni col dito una fila di tessere in piedi sui tavoli della biblioteca, poi la fai cadere tutta.

## Chiudi Quella Valigia!

**✅ È diventato un gioco:** [games/chiudi-quella-valigia](games/chiudi-quella-valigia/) (scheda Telefonino della Sala Giochi).

**Genere**: Forza e riflessi: cerniera da tirare su una valigia strapiena · **id**: `chiudi-quella-valigia` · **modelli**: [modelli-3d/chiudi-quella-valigia](modelli-3d/chiudi-quella-valigia/)

![Scena di Chiudi Quella Valigia!](modelli-3d/chiudi-quella-valigia/scena.png)

### Gancio
Il taxi suona sotto casa e la famiglia Strabordi ha messo in valigia tutto, salame compreso. Tu tiri il laccio della cerniera, dente dopo dente, mentre dalla fessura spuntano maniche, ciabatte e un'anatra di gomma. Se tiri con la stoffa in mezzo s'incastra; se insisti dove la pancia è gonfia, la valigia ESPLODE e le mutande a cuori finiscono sul lampadario.

Nella raccolta «Parole in Valigia» usa la valigia per imparare l'inglese e «Il Divano non Passa» fa passare un mobile rigido in un corridoio. «Martella la Talpa» si ferma al toccare ciò che spunta: qui quel tocco interrompe il lavoro vero, cioè tirare senza superare la tenuta della stoffa. «Tratto Unico» e «Il Sarto» seguono una linea senza forze contrarie. Nessun gioco ha una cerniera né qualcosa di gonfio da chiudere.

### Come si gioca (verticale, un pollice)
La valigia sta nei due terzi alti dello schermo, il **laccio** della cerniera pende nel terzo basso. Che cosa fa il dito dipende da dove parte.
- **Tirare** (parte dal terzo basso): scorri verso il basso e il cursore corre lungo il bordo della valigia, qualunque curva faccia. Risalire col dito appoggiato non fa niente: si può andare su e giù come con una corda, senza staccare. Un colpo pieno di 180 punti chiude 180 punti di cerniera.
- **Ricacciare** (tocco nei due terzi alti): un tocco sulla roba che spunta la rispinge dentro. L'area è larga almeno 56 punti. Il dito però ha lasciato il laccio, e dopo 1,5 secondi senza tirare la cerniera comincia a riaprirsi piano, di 30 punti al secondo.
- **Liberare** (solo se è incastrata): uno scorrimento verso l'alto dal terzo basso fa tornare indietro il cursore di 40 punti e scioglie l'inceppo. Una freccia lampeggia sul laccio.
- **In orizzontale** la valigia occupa i due terzi di sinistra a tutta altezza e il laccio pende nel terzo destro; la stanza resta una fascia dietro la valigia.
- **Tastiera**: freccia giù tenuta tira a colpi (con Maiuscolo più piano), freccia sinistra o destra ricaccia la roba che spunta da quel lato, freccia su libera.

### La tensione, cioè il rischio
Ogni tratto di bordo ha una velocità che la stoffa sopporta: **piatto** 600 punti al secondo, **gonfio** 300, **angolo** 200. Finché resti sotto non succede niente; sopra, la tensione sale in proporzione all'eccesso, e quando rallenti scende di 40 al secondo. A 100 la valigia esplode. Si legge senza numeri: le cuciture passano da crema ad ambra a rosso, la pancia si gonfia e trema. I tratti gonfi si vedono già da prima. Non c'è sorte: con le stesse mosse succede sempre la stessa cosa, quindi un bot può giocare migliaia di valigie.

### Che cosa spunta
Ogni oggetto fa capolino almeno 1,2 secondi prima di arrivare a metà dei denti, sempre davanti al cursore.
- **Calzino e ciabatta**: un tocco.
- **Manica**: due tocchi, perché torna fuori una volta.
- **Anatra di gomma**: ricacciata, rispunta 120 punti più avanti, dove un rigonfiamento si sposta con lei.
- **Salame**: lungo; il primo tocco lo spinge a metà e alza la tensione di 15, quindi va fatto con la cerniera calma.
- **Muso del cane**: non si tocca. Annusa, ti guarda e rientra da solo dopo 1,2 secondi; se tiri intanto, abbaia e la tensione sale di 30.

### Ciclo di una partita (circa 2 minuti)
Il taxi aspetta 120 secondi e ci sono **6 bagagli**, da 12-20 secondi l'uno: beauty, trolley, baule della nonna, zaino da campeggio, custodia del contrabbasso, borsone col cane. Il bagaglio dopo scivola sul letto mentre quello chiuso vola via dalla finestra, in mezzo secondo. Chi finisce i sei bagagli continua con valigie sempre più piene finché dura il taxi.

L'esplosione costa 5 secondi, sparge per la stanza proprio gli oggetti ricacciati e fa ripartire il cursore da metà, non da zero. Alla **terza esplosione** la famiglia rinuncia e parte in pigiama: fine partita.

### Punteggio
- Cerniera chiusa: 1 punto ogni 5 punti di percorso (circa 200 a bagaglio), contata una volta sola anche se si riapre.
- Bagaglio chiuso: +200.
- **Zip!**: 300 punti di cerniera senza fermarsi, +100; ogni altro Zip nello stesso bagaglio +50 in più.
- Oggetto ricacciato all'ultimo, con i denti a meno di 50 punti: +40; altrimenti +15.
- Bagaglio senza inceppi: +150. Bagaglio senza che la tensione superi 50: +100.
- Tempo del taxi avanzato dopo il sesto bagaglio: si gioca, non si converte.
- Una partita discreta a Normale vale circa 3.500-4.500 punti, da confermare con il bot.
- Record in `strabordi-best-<difficoltà>`.

### Difficoltà
- **Facile**: velocità sopportate +25%, preavviso di 1,8 secondi, un oggetto per volta, 4 esplosioni, la cerniera non si riapre.
- **Normale**: i valori scritti sopra, fino a due oggetti insieme.
- **Difficile**: velocità sopportate −15%, preavviso di 0,9 secondi, fino a tre oggetti insieme, tratti gonfi che si spostano, 2 esplosioni.

### Progressione e imprese
Le valigie chiuse in totale aprono quattro partenze: Mare (sabbia e pinne), Montagna (scarponi, molti tratti gonfi), Matrimonio (il vestito non si può sgualcire: niente inceppi), Capodanno a casa degli zii (panettoni e cane). Ogni partenza regala adesivi da viaggio da attaccare sulla valigia, solo estetici.

Imprese possibili: «Tutta d'un fiato» (un bagaglio chiuso con una sola tirata), «Buono, bello» (il borsone chiuso senza che il cane abbai), «Nemmeno un calzino» (sei bagagli senza inceppi), «Biancheria sul lampadario» (la prima esplosione), «Il taxi può aspettare» (otto bagagli in una partita a Difficile).

### Perché diverte
La cerniera che corre è un gesto che dà piacere da sola, e sotto c'è un dilemma continuo: tiro ancora o mollo per quel calzino? Tirare forte rende, ma si vede la stoffa arrossire. L'esplosione è la parte più buffa e costa poco, così si riparte subito. A volume spento parlano le cuciture, il tremolio e la nonna seduta sul baule.

### Direzione artistica 3D low-poly
Valigia vista dall'alto a 60° sul letto, grande quanto la larghezza dello schermo; attorno solo un bordo di coperta e, in alto, una fascia bassa di camera con lampadario e finestra. Luce di prima mattina dalla finestra a destra, ombre verde acqua. I denti della cerniera, le cuciture e la fessura li disegna il canvas lungo una curva; il gonfiore è una deformazione dello sprite, con due soli stati renderizzati per bagaglio (chiuso e aperto). Gli oggetti che spuntano sono gli stessi sprite interi, tagliati dal bordo.

### Modelli 3D

- **Famiglia Strabordi**: Tre mezzi busti alti 0,9 dietro il letto, corpo a campana e testa tonda grande. Nonna Fernanda: larga quanto alta, crocchia grigia #C9CED1, vestaglia corallo #F2705A a pois crema, occhiali tondi; pose: tranquilla, seduta sul bagaglio a braccia conserte, mani sulla testa, saluta col fazzoletto. Papà: magro e lungo, camicia hawaiana turchese #2BB5AE con fiori gialli, cappello di paglia #E8C66B; pose: guarda l'orologio, si dispera, pollice in su. Bambina: codini castani #6B4433, salopette gialla #FFC94D, maschera da sub in fronte; pose: tranquilla, ride, si copre gli occhi. Tassista alla finestra: baffi e berretto blu #2F4C7A, due pose (aspetta, suona).
- **Bagagli**: Sei bagagli visti dall'alto, ognuno chiuso e aperto col coperchio alzato, angoli arrotondati e bordo spesso crema #FFF6E5 dove corre la cerniera. Beauty: 1,2 x 0,9, rosa confetto #F7A8B8. Trolley: 1,6 x 2,2, corallo #F2705A con ruote e tre nervature. Baule: 2,2 x 1,6, cuoio #A8643C con angolari ottone #D9A441. Zaino: a goccia, 1,5 x 2,3, verde bosco #3F8F6B con cinghie gialle. Custodia di contrabbasso: a otto, 1,5 x 3, blu notte #2F4C7A. Borsone del cane: ovale 2 x 1,4, turchese #2BB5AE con reti d'aria e zampette stampate. Cursore ottone con anello e laccio rosso annodato, sprite separato.
- **Roba che spunta**: Dodici oggetti da 0,3-0,7 unità, sagome inconfondibili, un solo sprite ciascuno da ruotare nel canvas: calzino a righe corallo e crema, ciabatta blu, manica di camicia turchese col polsino, costume giallo, anatra di gomma #FFC94D col becco arancio #F58B3C, salame bordeaux #8E3B46 con rete e spago, mutande crema a cuori corallo, phon rosa, orsetto #B9825A, cappello da sole, spazzolone, racchetta. Cane bassotto #9A5B34: muso che annusa, muso che abbaia, testa fuori con la lingua, intero che salta via con un calzino in bocca.
- **Camera da letto e partenze**: Letto con coperta trapuntata verde acqua #A9DDD3 a rombi, larga più dello schermo e poco contrastata. Fascia di fondo alta 1: carta da parati crema con righe menta, finestra col taxi giallo, comò. Lampadario a tre bracci, anche con le mutande appese. Quattro varianti con pochi oggetti: pinne e secchiello, scarponi e sci, abito da sposa sulla gruccia, panettone e festoni. Nuvola di scoppio in 4 fotogrammi e sei adesivi da viaggio.

**Palette**: «Partenza delle sette», fresca, chiara e vacanziera: verde acqua #A9DDD3, turchese #2BB5AE, corallo #F2705A, giallo sole #FFC94D, rosa confetto #F7A8B8, crema #FFF6E5, blu tassista #2F4C7A, cuoio #A8643C, ottone #D9A441, verde bosco #3F8F6B, inchiostro #2B3440. Il rosso vivo #E02D3C è riservato alle cuciture che stanno per cedere.

## La Corda la Giri Tu

**✅ È diventato un gioco:** [games/la-corda-la-giri-tu](games/la-corda-la-giri-tu/) (scheda Telefonino della Sala Giochi).

**Genere**: Ritmo al contrario: giri la corda per animali che saltano a modo loro · **id**: `la-corda-la-giri-tu` · **modelli**: [modelli-3d/la-corda-la-giri-tu](modelli-3d/la-corda-la-giri-tu/)

![Scena di La Corda la Giri Tu](modelli-3d/la-corda-la-giri-tu/scena.png)

### Gancio
In cortile tutti sanno saltare, ma nessuno sa farlo a tempo. La rana resta su un'eternità, la papera fa saltini minuscoli, l'ippopotamo si carica e poi fa tremare le pozzanghere. Sono loro a decidere quando; tu tieni un capo della corda e devi farla passare nell'istante in cui sono in aria tutti. Se sbagli, la fila cade come un domino e si ritrova annodata in un fiocco.

Nella raccolta il gesto in tondo c'è in «L'Organetto di Barberia», dove si tiene una velocità regolare: qui bisogna cambiarla di continuo, fermare la corda in alto e buttarla giù. «Il Campanaro Matto» e gli altri giochi di ritmo seguono note già scritte, «Domatore di Pulci» fa caricare il salto al giocatore, «Tiro alla Fune» è una gara di forza. Nessun gioco ha la corda per saltare.

### Come si gioca (verticale, un pollice)
Il cortile con la fila sta nella metà alta, il cerchio del pollice in quella bassa.
- **Girare**: muovi il dito in tondo in un punto qualsiasi della metà bassa. Conta solo l'angolo, non quanto è bello il cerchio: il centro si aggiusta da solo sotto il dito e basta un raggio di 24 punti. La corda sta sempre all'altezza del dito, senza ritardo: in cima è in alto, in fondo è a terra. Vanno bene il cerchio nei due versi e anche il su e giù; per un nuovo passaggio il dito deve tornare in cima.
- **Tenere in alto**: fermi il dito e la corda resta dov'è. È la mossa più importante: aspetti e poi dai la sferzata.
- **La fetta di terra**: attorno al pollice un anello leggero segna in giallo i 40 gradi in cui la corda striscia a terra. Lo stesso arco è disegnato nel cortile, quindi si può guardare soltanto la fila.
- **Doppio giro**: sotto un salto lungo, segnato da un'ombra bordata d'oro, si può passare due volte.
- **Dito alzato**: la corda si ferma dov'è; se è a terra, si appoggia dopo mezzo secondo e chi ci atterra sopra inciampa.
- **In orizzontale** la fila si allarga a sinistra e l'anello sta a destra, sotto il pollice; il palazzo di fondo si abbassa a una striscia.
- **Tastiera**: freccia giù tenuta fa girare, lasciata ferma la corda; Maiuscolo raddoppia la velocità.

### Come saltano
Ogni animale si accuccia sempre nello stesso modo prima di staccare, e sotto di lui un'ombra si restringe finché è in aria. Accucciata e volo, in secondi:
- **Rana**: 0,5 e 1,1. Alta e comoda, è quella dei doppi giri.
- **Papera**: 0,25 e 0,45, tre volte di fila; il salto buono è quello col becco aperto.
- **Coniglio**: 0,3 e 0,7, ma ogni tanto drizza le orecchie e parte in ritardo.
- **Capra**: 0,35 e 0,8, e ricade scalciando.
- **Ippopotamo**: 0,9 e 0,55; atterrando scuote tutti e dà un segnale chiaro per il giro dopo.
- **Tartaruga**: 0,6 e 0,6, si chiude nel guscio in volo.

I salti di gruppo si costruiscono partendo da una **finestra comune garantita**: il gioco fissa l'istante, poi fa partire ognuno in tempo per esserci. Quindi c'è sempre una soluzione, e un bot può misurare le soglie. Fra un salto di gruppo e l'altro c'è qualche **saltello a vuoto** di uno solo, da non seguire: gli altri restano coi piedi per terra e non si accucciano.

### Ciclo di una partita (60-120 secondi)
Si comincia con la rana da sola, un salto ogni 1,8 secondi: due giri e si è capito tutto. Ogni 8 giri buoni entra un altro animale, fino a quattro insieme; poi uno esce e ne entra uno diverso. L'intervallo scende piano fino a 1,1 secondi.

Se la corda passa mentre uno è a terra c'è un **groviglio**; se tutti saltano e la corda non passa è solo un salto sprecato, che azzera la serie, ma tre sprecati di fila contano come un groviglio perché la fila si annoia e se ne va a merenda. Dopo un groviglio la fila si rialza in un secondo. Al **terzo groviglio** la partita finisce, con il fiocco in primo piano. Dopo 120 secondi la mamma chiama per cena: gli ultimi cinque salti valgono doppio e si chiude.

### Punteggio
- Giro buono: 10 punti per ogni animale in aria.
- Serie: ×2 dopo 8 giri di fila, ×3 dopo 16, ×4 dopo 28; un salto sprecato o un groviglio la azzera.
- **Al volo**: corda passata entro 60 millisecondi dal centro della finestra, +10 per la serie.
- Doppio giro: il secondo passaggio vale tre volte il primo.
- Arrivo alla cena: +300, più 150 per ogni groviglio non fatto.
- Una partita discreta a Normale vale circa 2.500-3.500 punti, da confermare con il bot.
- Record in `saltacorda-best-<difficoltà>`.

### Difficoltà
- **Facile**: finestra comune di 420 millisecondi, al massimo 3 animali, niente saltelli a vuoto, 4 grovigli.
- **Normale**: 320 millisecondi, fino a 4 animali, un saltello a vuoto ogni 5 salti.
- **Difficile**: 240 millisecondi, fino a 5 animali, saltelli a vuoto frequenti, intervallo minimo di 0,9 secondi, 2 grovigli.

### Progressione e imprese
I giri totali aprono quattro cortili: Casa di ringhiera, Scuola (campanella e gessi), Spiaggia (sulla sabbia le ombre sono più nette), Tetto di sera con le lucine. Si sbloccano corde diverse, solo estetiche: a strisce, di lana, di salsicce, di bandierine.

Imprese possibili: «Tutti su» (cinque animali in aria nello stesso giro), «Doppia sotto la rana» (tre doppi giri in una partita), «Non ci casco» (dieci saltelli a vuoto ignorati di fila), «Terremoto» (un giro buono subito dopo l'atterraggio dell'ippopotamo), «È pronto!» (arriva a cena senza grovigli).

### Perché diverte
Rovescia un gioco che tutti conoscono: non salti, ti arrangi con saltatori impossibili. Il gesto è rilassato e di colpo diventa un aspetta, aspetta, ORA. Leggere tre animali insieme è un piccolo rompicapo risolto col corpo, e ogni nodo finale è diverso. Il tempo si legge da accucciate e ombre, non dalla musica.

### Direzione artistica 3D low-poly
Cortile visto di fronte con la telecamera appena rialzata, dopo un temporale: asfalto lilla lucido, pozzanghere che riflettono, colori da caramella. La corda è una curva spessa disegnata nel canvas in due passate, dietro e davanti alla fila, con una scia chiara quando è veloce. Ogni animale ha 4 sprite soltanto (fermo, accucciato, in aria, gambe all'aria); respiro, schiacciamento e rotazione li fa il canvas. Il nodo finale è un fiocco disegnato sopra gli sprite caduti.

### Modelli 3D

- **Bettolina e il paletto**: La bambina che regge la corda: alta 1,3, impermeabile giallo limone #FFE14A con cappuccio abbassato, stivali di gomma rossi #EF476F, caschetto blu notte #2B2D5B, guance rosa. Braccio destro separato, con perno alla spalla, ruotato dal canvas. Corpo in 4 pose: attenta, esulta, si copre la bocca, annodata nel fiocco. All'altro capo un paletto a righe bianche e viola #8E6BD8 alto 1,2 con un secchio per cappello e due occhi disegnati col gesso, in due pose (dritto, storto).
- **Saltatori**: Sei animali tondi a tre quarti, teste grandi, ognuno in 4 pose (fermo, accucciato, in aria, gambe all'aria). Rana 0,7, verde lime #8FD14F, pancia crema, zampe lunghissime in volo. Papera 0,6, bianca #FFFDF5, becco arancio #FF9A3C aperto in volo. Coniglio 0,8, celeste #9FD8F5, orecchie che seguono il salto. Capra 1, bianco sporco #EFE6DA, corna corte viola, barbetta. Ippopotamo 1,4 x 1,5, lilla #B79CED, piedini minuscoli, occhi strizzati in volo. Tartaruga 0,7, guscio turchese #3EC6C0 a spicchi, in volo solo il guscio con due occhi.
- **Oggetti e segnali**: Ombra tonda neutra e ombra bordata d'oro #FFC83D, spruzzo di pozzanghera in 3 fotogrammi, nuvoletta di polvere, stelline. Quattro teste di corda: manopole di legno, gomitoli, salsicce, bandierine. Merendine per lo sfondo: fetta di pane e marmellata, borraccia, cartelle di scuola colorate. Gessi e disegni di campana sull'asfalto, come piani sottili.
- **Quattro cortili**: Fondali bassi e poco contrastati con il terreno separato. Casa di ringhiera: facciata rosa antico #F3B6C4, ballatoi, panni stesi, pozzanghere. Scuola: muro celeste, finestre alte, orologio, aiuola. Spiaggia: cabine a righe, mare verde menta, sabbia chiara. Tetto di sera: comignoli, antenne, lucine a sfera, cielo pervinca. Ogni terreno ha una striscia chiara dove salta la fila e l'arco giallo della fetta di terra. Finestra con la mamma che chiama, due pose.

**Palette**: «Dopo il temporale», umida e da caramella: asfalto lilla #8C86B5, cielo pervinca #A9B8F0, rosa antico #F3B6C4, giallo limone #FFE14A, rosso stivale #EF476F, verde lime #8FD14F, celeste #9FD8F5, turchese #3EC6C0, viola #8E6BD8, lilla #B79CED, bianco #FFFDF5, blu notte #2B2D5B. L'oro #FFC83D è riservato alla fetta di terra e ai doppi giri.

## Biscotti col Bungee

**✅ È diventato un gioco:** [games/biscotti-col-bungee](games/biscotti-col-bungee/) (scheda Telefonino della Sala Giochi).

**Genere**: Tempismo con l'elastico: tuffi di biscotti nel cappuccino · **id**: `biscotti-col-bungee` · **modelli**: [modelli-3d/biscotti-col-bungee](modelli-3d/biscotti-col-bungee/)

![Scena di Biscotti col Bungee](modelli-3d/biscotti-col-bungee/scena.png)

### Gancio
Sulla mensola del bar una fila di biscotti con gli occhialini e l'imbracatura aspetta il suo turno: si buttano a testa in giù verso il cappuccino, legati a un elastico. L'inzuppo perfetto arriva alla cintura. Troppo corto e il biscotto resta asciutto e deluso, troppo lungo e picchia sul fondo, troppo a lungo e si ammolla, si stacca dalle gambe e affonda facendo ciao.

Nella raccolta «Riccio Goloso» taglia corde per far cadere una caramella: qui la corda non si taglia, si blocca e si tiene. «Gara di Tuffi» giudica le acrobazie, «Lancio Libero» è un paracadute con bersaglio a terra, «Pendolo Matto» e «Il Ragno Tessitore» dondolano per avanzare. «Il Pasticcere» e «Il Fornaio del Borgo» i dolci li preparano. Nessun gioco ha un salto con l'elastico né un inzuppo.

### Come si gioca (verticale, un pollice)
Un solo comando, in qualunque punto del terzo basso dello schermo: **premere e lasciare**, due volte. La caduta si vede tutta sopra il dito.
- **Premi**: il biscotto salta e la corda scorre libera.
- **Lascia**: la corda si blocca, l'elastico si tende e il biscotto scende ancora un po' prima di fermarsi. Quanto, dipende dalla velocità e dal peso: bisogna lasciare in anticipo.
- **Premi di nuovo e tieni**, quando è nella tazza: resta giù a inzupparsi. Se non premi entro 0,4 secondi l'elastico lo riporta su così com'è.
- **Lascia**: schizza fuori e finisce in bocca al cliente.
- **Prima del salto** si può aspettare: le tazze scorrono sul bancone e bisogna partire quando quella giusta è sotto. Un riflesso sulla mensola mostra dove cadrà il biscotto.
- **In orizzontale** la vista si stringe sulla tazza, la mensola è più bassa e la caduta più corta ma più lenta, così i tempi restano uguali; il bancone occupa la larghezza e i clienti stanno a destra.
- **Tastiera**: Spazio, premuto e lasciato allo stesso modo.

### Le due letture
**La profondità**: il punto più basso è l'altezza a cui lasci meno l'allungo dell'elastico, che cresce con la velocità e con la radice del peso. È sempre calcolabile, quindi un bot sa fare centro e le soglie si misurano. Sulla corda una perlina mostra dove si fermerebbe il biscotto se lasciassi adesso.
**L'ammollo**: dentro la tazza il colore sale lungo il biscotto, da chiaro a caramello a bruno. A caramello è perfetto; poi compaiono le crepe, poi le briciole, poi si rompe. Ogni biscotto ha i suoi tempi, sempre gli stessi.
- **Savoiardo**: leggero, si allunga poco, perfetto a 0,6 secondi e rotto a 1,3.
- **Frollino**: il campione di prova, 0,9 e 2.
- **Cantuccio**: cade come un sasso e allunga molto, 1,6 e 3,2.
- **Wafer**: a strati, ne perde uno ogni 0,5 secondi dopo il punto giusto.
- **Pan di zenzero**: ha paura e si aggrappa alla mensola; salta 0,3 secondi dopo la pressione, sempre.
- **Occhio di bue**: raro, con la marmellata; va inzuppato due volte, una per metà.

### Ciclo di una partita (circa 2 minuti)
Una colazione è fatta di **14 biscotti**, da 6-9 secondi l'uno; il successivo è già sul bordo mentre il cliente mastica. Ogni due o tre tuffi cambia qualcosa, e si vede prima: tazza che si svuota, panna montata che frena la caduta, cioccolata densa che ammolla in metà tempo, bicchiere di latte stretto, carrellino che passa, cucchiaino che gira e va evitato aspettando.

Il biscotto asciutto torna in fila una volta sola, offeso. Un biscotto che affonda va sul fondo della tazza accanto a una piccola lapide di zolletta: al **terzo affogato** il barista chiude la colazione. Anche il colpo sul fondo costa: mezzo biscotto e un cliente schizzato.

### Punteggio
- Profondità, sulla cintura disegnata sul biscotto: *Alla cintura* 100, *Quasi* 60, *Piedi bagnati* 20, asciutto 0.
- Ammollo: *Caramello* 100, prima 40, con le crepe 70, con le briciole 30.
- **Tuffo perfetto** (cintura e caramello insieme): +100 e un cuore; ogni perfetto di fila aggiunge altri 50, fino a +300.
- **Al limite**: tirato su con le crepe, a meno di 0,2 secondi dalla rottura, +120.
- Seconda metà dell'occhio di bue: vale doppio.
- Tuffo entro 2 secondi dal turno: +20.
- Una partita discreta a Normale vale circa 2.800-3.600 punti, da confermare con il bot.
- Record in `biscbungee-best-<difficoltà>`.

### Difficoltà
- **Facile**: perlina sempre visibile, cintura larga un terzo del biscotto, ammollo più lento del 30%, tazze quasi ferme, 4 affogati.
- **Normale**: perlina visibile solo nel primo salto di ogni tipo di biscotto, cintura larga un quarto, una novità per volta.
- **Difficile**: niente perlina, cintura larga un sesto, tazze mobili, due novità insieme, 2 affogati.

### Progressione e imprese
I tuffi perfetti aprono quattro colazioni: Bar all'angolo, Tè della zia, Rifugio in montagna (cioccolata), Colazione in treno (la tazza oscilla a ritmo regolare). Ogni biscotto riempie la sua figurina nell'album dei temerari con altezza, peso e frase d'addio.

Imprese possibili: «Fino alla cintura» (cinque profondità giuste di fila), «Ultima briciola» (tre «Al limite» in una partita), «Coraggio, zenzero» (un tuffo perfetto col pan di zenzero), «Metà e metà» (occhio di bue inzuppato bene da entrambe le parti), «Nessuno resta sul fondo» (14 biscotti senza affogati a Difficile).

### Perché diverte
Il salto dura tre secondi e tiene col fiato sospeso: la corda si tende, il biscotto sfiora la schiuma, PLUF. Poi c'è la tentazione di lasciarlo giù ancora mezzo secondo. Con un dito solo si fanno due scelte diverse, una di mira e una di coraggio. Sbagliare fa ridere sempre, e senza audio bastano il colore, le crepe e la faccia del biscotto.

### Direzione artistica 3D low-poly
Bancone di bar visto di lato, all'altezza della tazza, con la telecamera che scende insieme al biscotto e si ferma sul bordo. Luce bassa e ambrata da sinistra, vapore chiaro, fondo sfocato e scuro perché la tazza sia la cosa più luminosa. La tazza ha il davanti tagliato: si vede il caffellatte in sezione e il biscotto dentro. Corda, colore dell'ammollo, crepe e briciole li disegna il canvas: ogni biscotto ha solo 4 sprite.

### Modelli 3D

- **Biscotti temerari**: Sei biscotti alti 0,8-1,1 con occhialini tondi da aviatore ottone #D8A24A, imbracatura rossa #C8323C, braccine e gambe a fil di ferro crema. Ognuno in 4 pose: pronto sul bordo, in tuffo a testa in giù, felice, molle che si piega. Savoiardo: ovale lungo #F0C987 con zucchero. Frollino: tondo spesso, bordo ondulato #D99A54. Cantuccio: fetta storta #B87333 con mandorle #F5E3C3. Wafer: mattoncino a cinque strati alterni #E8B873 e #5A2E1C. Pan di zenzero: omino #A65E2E con bottoni di glassa, occhi spalancati. Occhio di bue: doppio disco #E9BE80 con marmellata #C8323C al centro.
- **Tazze e pericoli**: Cinque contenitori con parete anteriore separata e trasparente, larghi 1,3-1,8: tazza da cappuccino crema #FBEFD9 con filo rosso, tazza da tè verde salvia #7E9B76 con fiorellini, bicchiere di latte alto e stretto, tazzona di cioccolata bruna #6B3A24, tazza da treno smaltata col manico. Schiuma con cuore di cacao, ciuffo di panna in tre altezze, cucchiaino d'acciaio #C9C3BA, carrellino di ottone, zolletta-lapide. Schizzo in 4 fotogrammi e ricciolo di vapore.
- **Clienti e barista**: Quattro clienti a mezzo busto di 1,2 a lato della tazza, testa grande, tre pose ciascuno: bocca chiusa, bocca aperta enorme, soddisfatto. Signora col colletto di pelliccia finta e cappellino verde #3F5B4C; vigile notturno assonnato in blu #34435E; ragazzina con lo zaino e i capelli rossi #B5522B; nonno coi baffi che si sporcano di schiuma. Barista Medardo: alto, gilet bordeaux #7A2233, papillon, strofinaccio in spalla; pose: lucida un bicchiere, applaude, si toglie il cappello per gli affogati.
- **Bar e colazioni**: Mensola in noce #4A2A1C con bordo ottone e sei posti in fila, asta snodata a cui è legato l'elastico, zuccheriera, vetrina dei dolci. Bancone di marmo caldo #E6D3B8. Quattro fondali scuri e sfumati: bar con macchina del caffè cromata e lampade a globo #FFC46B; salotto col servizio da tè; rifugio con stube e finestra innevata; vagone ristorante con tendine. In orizzontale restano una fascia dietro il bancone.

**Palette**: «Bar delle sette», calda, scura e profumata: espresso #2A1712, noce #4A2A1C, cioccolata #6B3A24, caramello #B87333, biscotto #E8B873, crema #FBEFD9, marmo #E6D3B8, ottone #D8A24A, luce ambra #FFC46B, bordeaux #7A2233, verde bottiglia #3F5B4C, rosso marmellata #C8323C. Il rosso segna l'imbracatura e la cintura da raggiungere; il bianco pieno #FFFFFF è riservato alle crepe.

## Coda di Mucca

**✅ È diventato un gioco:** [games/coda-di-mucca](games/coda-di-mucca/) (scheda Telefonino della Sala Giochi).

**Genere**: Azione e fisica della frusta: schiocchi la coda e scacci le mosche · **id**: `coda-di-mucca` · **modelli**: [modelli-3d/coda-di-mucca](modelli-3d/coda-di-mucca/)

![Scena di Coda di Mucca](modelli-3d/coda-di-mucca/scena.png)

### Gancio
Quaranta gradi all'ombra e Marchesa, mucca da concorso, vuole solo ruminare in pace. Tu sei la sua coda. Muovi l'attaccatura col pollice e il ciuffo in fondo arriva un attimo dopo, molto più veloce: se inverti il gesto al momento giusto SCHIOCCA e spazza via tre mosche in fila. Se sbagli finisce in faccia al fattore, che stava mungendo.

Nella raccolta «Martella la Talpa» chiede di toccare il bersaglio dove spunta e «Affettafrutta» taglia dove passa il dito: qui dito e colpo sono in punti e tempi diversi. «La Palla di Zia Berta» fa crescere piano un pendolo con spinte a tempo; qui si inverte di scatto e si colpiscono bersagli vivi. «Il Collo del Brontosauro» allunga un collo senza inerzia. La frusta di «Il Galoppo d'Oro» è solo un pulsante per accelerare. Nessun gioco ha una coda da far schioccare.

### Come si gioca (verticale, un pollice)
Marchesa si vede da dietro, grande, nella parte centrale; la coda sta su dritta come una frusta e le mosche volano nella metà alta. Il pollice lavora nel terzo basso, sulla paglia.
- **Muovere la coda**: tieni e trascina a destra o a sinistra. L'attaccatura segue il dito e si piega fino a 70 gradi per parte; il resto è una catena di 11 segmenti che ritarda e accelera verso la punta. Contano gli spostamenti, non il punto toccato: si comincia dove si vuole.
- **Schiocco**: inverti di colpo la direzione mentre il ciuffo è ancora in viaggio. Lampo bianco, punta larga il doppio per un ottavo di secondo e tutto ciò che è lì vicino vola via.
- **Fino in fondo**: portando il dito tutto da una parte, con la rincorsa, la coda sbatte sul fianco e manda via le mosche posate da quel lato.
- **Coda ferma**: dito fermo o alzato, la coda si calma in mezzo secondo e non colpisce nessuno. È la mossa di sicurezza quando il fattore si alza o passa una farfalla.
- **Fiato**: i colpi a vuoto stancano la coda; sfinita, si affloscia per due secondi. Serve a non premiare chi si dimena.
- **In orizzontale** la groppa sta in basso al centro; fattore e secchio a sinistra, il pollice a destra. La coda ha le stesse misure che in verticale, così il punteggio è lo stesso nei due versi.
- **Tastiera**: frecce sinistra e destra muovono l'attaccatura; passare dall'una all'altra fa schioccare.

### Che cosa può colpire
Una scia sottile fa vedere dove sta passando il ciuffo. Sotto una certa velocità la punta scansa soltanto le mosche, sopra le manda via. La fisica è a passi fissi e uguale su ogni telefono, così un bot può provare migliaia di mungiture.
- **Mosca pigra**: si avvicina in un secondo e mezzo, si mette in fila con le altre, poi si posa su una macchia del mantello e resta. Se la coda passa mentre sta ancora arrivando, la vede e la scansa.
- **Tafano**: torna una volta, dallo stesso lato.
- **Zanzare**: nuvola di cinque, per le file lunghe.
- **Mosca d'oro**: vola via solo con uno schiocco; passa sempre in cerchio, quindi si può anticipare, e non si posa.
- **Da non toccare**: il cappello del fattore e il gatto quando si alzano, i giurati alla Fiera, le farfalle nel Prato, le lucciole di notte. Quando uno di questi entra nel raggio della coda ha un contorno chiaro per almeno 1 secondo prima.

### Ciclo di una partita (circa 2 minuti)
Quattro **secchi** da riempire, 27 secondi l'uno. Il fattore Firmino munge da solo; ogni mosca posata per più di 1,5 secondi fa scendere la **pazienza** di Marchesa, a Normale 15 punti al secondo su 100 (due o più insieme, 30). Quando mancano meno di due secondi un cartello avvisa. La pazienza si legge dalla barra, dalle orecchie e dagli occhi, e risale di 4 a ogni mosca scacciata in volo.

A zero Marchesa dà un **calcio al secchio**: il secchio si svuota a metà e la pazienza torna a 60. Anche tre colpi a chi non va toccato fanno rovesciare il secchio. Al **terzo secchio rovesciato** (a Normale) Firmino se ne va zuppo e la partita finisce. Un gruppo nuovo arriva circa ogni secondo e mezzo a Normale, disposto lungo l'arco della coda: le attese senza niente da colpire durano di solito meno di un secondo. La prima partita comincia con una lezione breve: una mosca, due in fila, la mosca d'oro col rallentatore e una seconda mosca d'oro a velocità vera.

### Punteggio
- Mosca 20 punti, tafano 20 e altri 20 quando torna (40 subito con lo schiocco), zanzara 10, mosca d'oro 150. Insetto posato 10, fuori dalla fila.
- **Fila**: più insetti nello stesso colpo moltiplicano la somma, ×2 con due, ×3 con tre, fino a ×5.
- Schiocco a segno: +30, e altri 10 per ogni schiocco a segno consecutivo, fino a +100. Uno schiocco a vuoto azzera la serie ma non toglie niente; la azzerano anche un colpo a chi ha il contorno bianco e la coda sfinita.
- Secchio pieno: 200, più la pazienza rimasta (fino a 100).
- Secchio pieno senza colpire nessuno col contorno bianco: +100. Secchio rovesciato e poi salvato: 50.
- Colpo a chi ha il contorno bianco: −100 (e il cappello vola). Secchio rovesciato: −200.
- Una partita discreta a Normale vale circa 8.400 punti, misurati con il bot. Trofei a 6.500, 9.500 e 13.000.
- Record in `codamucca-best-<difficoltà>`.

### Difficoltà
- **Facile**: la pazienza cala di 8 al secondo, schiocco più tollerante, ciuffo largo 22 punti, Firmino si alza solo dal secondo secchio, 4 secchi rovesciati.
- **Normale**: i valori scritti sopra, ciuffo largo 16, Firmino si alza ogni tanto a cambiare posizione.
- **Difficile**: 18 al secondo, ciuffo largo 12, mosche più fitte e tafani a coppie, si alzano Firmino e il gatto, 2 secchi rovesciati.

### Progressione e imprese
I litri di latte aprono quattro posti: Stalla, Prato con le farfalle (da lasciare stare), Fiera del bestiame con la giuria in prima fila, Notte di lucciole, che si spengono se colpite. Le regole dei punti non cambiano, ma nel Prato e di notte se ne fanno in genere da un quinto a due quinti in meno. Marchesa colleziona campanacci e fiocchi per la coda, solo estetici.

Imprese del gioco: «Cinque in un colpo» (una nuvola di zanzare intera), «Domatrice di fruste» (dieci schiocchi a segno di fila), «Giù il cappello» (la prima cappellata). Rimaste fuori: «Coccarda blu» (la fiera senza sporcare un giurato), «Chiaro di lucciola» (la notte senza colpirne una).

### Perché diverte
Il ritardo fra dito e ciuffo si capisce subito ed è un piacere anche senza bersagli, come far schioccare un canovaccio. Poi si impara ad anticipare, e la seconda partita va già meglio della prima. C'è sempre la tentazione di aspettare la quarta mosca in fila mentre Marchesa perde la calma. A volume spento bastano il lampo, le stelline e l'occhiata offesa della mucca.

### Direzione artistica 3D low-poly
Groppa di Marchesa vista da dietro con la telecamera poco rialzata, larga quasi quanto lo schermo e poco contrastata; il cielo cobalto dietro fa risaltare insetti e coda. Luce gialla di primo pomeriggio quasi a piombo, ombre corte terra bruciata. La coda è fatta di uno sprite di segmento e uno di ciuffo, ripetuti e ruotati nel canvas; scia, lampo e contorni sono disegnati. Il corpo è diviso in pochi pezzi mossi separatamente, senza animazioni a fotogrammi.

### Modelli 3D

- **Marchesa la mucca**: Vista da dietro a tre quarti alti, corpo a botte largo 2,4 e alto 1,8, mantello panna #FFF3D6 con macchie ruggine #A8481E a poligoni grandi (i punti dove si posano le mosche), mammella rosa #F2A08F, zoccoli #5B3420, campanaccio ottone #D99A1C con nastro azzurro. Pezzi separati: corpo, zampa posteriore (a terra e che scalcia), due orecchie, testa girata all'indietro in 5 espressioni (rumina, infastidita, furiosa, offesa, beata). Segmento di coda ruggine lungo 0,25 e ciuffo a pennello #5B3420 lungo 0,5, morbido e schiacciato dallo schiocco.
- **Fattore, secchio e gatto**: Firmino: tondo, 1,1 da seduto su uno sgabello a tre gambe, salopette denim #2D5DA8, camicia a quadri rossa e panna, baffoni paglia, cappello di paglia #E9B93A separato che può volare. Pose: munge (2 fotogrammi), si ripara, colpito, zuppo di latte, pollice in su. Secchio di zinco #A9B4BA in 3 livelli di latte e rovesciato con pozza. Gatto rosso #E07B2A: seduto che aspetta uno spruzzo, scappa.
- **Insetti e giuria**: Insetti ingranditi e buffi, 0,2-0,35, due pose d'ala ciascuno: mosca blu notte #1F2A4D con occhi rossi enormi, tafano a righe #6B4A2A con le sopracciglia, zanzara sottile con le gambe lunghe, mosca d'oro #FFD23F con coroncina, farfalla bianca, lucciola con pancia luminosa #E8FF7A. Versione stordita con la spirale negli occhi per mosca e tafano. Tre giurati a mezzo busto col taccuino: signora col cappello a tesa larga, professore col monocolo, sindaco con la fascia; pose tranquillo e schizzato.
- **Stalla, prato, fiera, notte**: Quattro fondali a strati bassi, con almeno il 60% di cielo o parete liscia. Stalla: assi #8A5128 con lame di luce e balle di fieno. Prato: colline dorate, staccionata, un albero solo, cielo cobalto #1E6FD0. Fiera: tendone panna e rosso, bandierine, coccarde. Notte: colline blu, luna, erba alta. Primo piano di paglia #F3CE63 sotto la mucca, comune a tutti. Coccarde, quattro campanacci e quattro fiocchi da coda.

**Palette**: «Controra», abbagliante e secca, da primo pomeriggio d'agosto: cielo cobalto #1E6FD0, azzurro caldo #7DB9F0, grano #F3CE63, paglia #E9B93A, panna #FFF3D6, ruggine #A8481E, terra bruciata #5B3420, legno #8A5128, denim #2D5DA8, rosa mammella #F2A08F, zinco #A9B4BA, blu mosca #1F2A4D. Il giallo oro #FFD23F è riservato alla mosca d'oro; il contorno bianco segna solo ciò che non va colpito.

## Il Gran Crollo

**✅ È diventato un gioco:** [games/il-gran-crollo](games/il-gran-crollo/) (scheda Telefonino della Sala Giochi).

**Genere**: Costruzione rapida: file di tessere tracciate col dito e fatte cadere · **id**: `il-gran-crollo` · **modelli**: [modelli-3d/il-gran-crollo](modelli-3d/il-gran-crollo/)

![Scena di Il Gran Crollo](modelli-3d/il-gran-crollo/scena.png)

### Gancio
Di giorno Medusa Silenzi, bibliotecaria severissima, zittisce anche le mosche. Di notte tira fuori dal cassetto le sue tessere di legno e fa una fila lunghissima fra libri, lampade verdi e mappamondi. Tu disegni il percorso col dito e le tessere si alzano in piedi una dopo l'altra. Poi un soffio alla prima e tic, tic, tic, la curva, il ponte di dizionari, e in fondo il gong, nel posto dove non si può fare rumore.

Nella raccolta «Domino» è il gioco da tavolo a punti, senza tessere in piedi. «Notte dei Fuochi» ha una reazione a catena, ma si sceglie solo dove sparare il razzo. «Sabbia Magica» disegna rampe, «Tratto Unico» e «Il Tosaerba» coprono un tracciato già dato. In IDEE.md «La Biblioteca che si Sposta» è un labirinto di scaffali. Nessuno fa costruire la fila, né usa la velocità del dito come distanza fra i pezzi.

### Come si gioca (verticale, un pollice)
Il tavolo visto dall'alto occupa quasi tutto lo schermo; il terzo basso resta libero da bersagli ed è lo spazio del pollice.
- **Tracciare**: trascina da qualunque punto. La mano di Medusa si muove insieme al dito ma parte dall'ultima tessera, quindi il pollice non copre mai la fila. Piano le tessere vengono **fitte** (14 punti), a velocità normale **giuste** (22), veloce **rade** (30). Più lontane di così non si mettono.
- **Fare un bivio**: trascina da una tessera già posata, di lato: il tratto nuovo parte da lì. Chi trascina lungo la fila invece la allunga. Oppure tocca la tessera, anche tenendo premuto, e poi trascina da dove vuoi: il tocco vale lasciando il dito entro 8 punti.
- **Annulla**: pulsante in basso a sinistra, ritira l'ultimo tratto e restituisce le tessere.
- **Soffia!**: pulsante grande in basso a destra; fa partire il crollo. Allo scadere del tempo parte da solo.
- **Durante il crollo** un tocco in qualunque punto è un **colpetto**. Dato quando l'onda passa su una tessera d'oro la fa brillare e vale punti; se la fila si è fermata, la fa ripartire con 30 di spinta. A vuoto, anche a colpetti finiti, azzera la serie d'oro e indolenzisce la mano per 0,6 secondi: così i tocchi a raffica non servono. I colpetti che fanno ripartire sono contati, quelli sull'oro no.
- **In orizzontale** il tavolo è lo stesso, girato di un quarto: partenza a sinistra e gong a destra. I pulsanti passano sul bordo destro, uno sopra l'altro. I conti sono identici, così il punteggio è lo stesso nei due versi.
- **Tastiera**: frecce per muovere la mano, 1-2-3 per la distanza, Invio per il bivio, Backspace per annullare, Spazio per soffiare e per il colpetto.

### La spinta, cioè il rischio
L'onda parte con **100 di spinta** (a Normale) e la fila la consuma: una tessera giusta toglie 7, una rada toglie 12 ma copre più strada, una fitta ne restituisce 3 ma mangia le scorte. Una curva stretta (oltre 30 gradi fra due tessere) toglie 5, uno scalino di libri 8, il tappetino di feltro 1 in più per tessera, l'inizio di un ramo 10. A zero la fila si ferma. Un **filo colorato** sotto le tessere mostra già mentre costruisci la spinta che resterà, da verde ad ambra a rosso. Niente sorte: il conto è esatto e un bot può cercare percorsi e misurare le soglie. Le tessere sono poche apposta: una fila tutta fitta non arriva, una tutta rada si ferma.

### Bersagli e fastidi
- **Campanella**: suona al passaggio.
- **Mappamondo**: gira e dà 25 di spinta.
- **Grammofono**: allunga la musica; vale di più se è toccato dopo la campanella.
- **Ponte di dizionari**: passaggio obbligato e stretto. Il suo tavolo, il terzo, è il più lungo e parte con il 15% di spinta in più.
- **Gong**: la meta; chiude la sala. Suona se una tessera gli cade dentro il cerchio, o se cadendo arriva a toccarlo.
- **Topo di biblioteca**: percorre sempre lo stesso giro, segnato dalle orme. Se la fila taglia il giro, al suo passaggio il crollo comincia lì. Bisogna girarci attorno, finire prima o farlo passare sotto il ponte.

### Ciclo di una partita (da poco più di un minuto a due minuti e mezzo)
**Cinque tavoli**. Per ognuno ci sono 22 secondi per costruire, misurati dalla lampada che si abbassa, poi circa 4 secondi di crollo (8 al massimo) con le tessere d'oro da colpire, poi si passa subito al tavolo dopo: le tessere cadute scivolano da sole nel cassetto. Chi è svelto soffia prima e tiene i secondi per il punteggio.

I tavoli aggiungono una cosa per volta: curve, tessere d'oro, ponte, topo, due file che devono suonare insieme. Se il gong non suona, Medusa perde uno dei **3 timbri** e si prosegue; finiti i timbri arriva l'alba, il direttore apre la porta e la partita si chiude.

### Punteggio
- Tessera caduta: 5 punti.
- Campanella 80, mappamondo 100, grammofono 120 (200 dopo la campanella).
- Gong: 250, a Difficile 350. Al quinto tavolo metà per ogni fila che arriva: 125 (175).
- Tessera d'oro presa a tempo, entro 120 millisecondi (150 a Facile, 90 a Difficile): 60; ogni altra di fila 20 in più, fino a 140.
- **Ultimo soffio**: gong raggiunto con meno di 10 di spinta, +150.
- Tessera non usata: 4. Secondo avanzato: 5, se si soffia prima della fine del tempo. Contano solo se il gong suona.
- Due file che arrivano al gong a meno di 0,3 secondi: +300.
- Tavolo senza colpetti di ripartenza: +100.
- Una partita discreta a Normale vale circa 3.500-4.000 punti, misurati con il bot. Trofei a 3.200, 4.000 e 4.600.
- Record in `grancrollo-best-<difficoltà>`.

### Difficoltà
- **Facile**: 30 secondi e fino a 70 tessere per tavolo (sono contate sulla strada da fare), 130 di spinta, 3 colpetti di ripartenza, niente topo, 4 timbri.
- **Normale**: 22 secondi, fino a 55 tessere, 100 di spinta, un colpetto di ripartenza, 3 timbri.
- **Difficile**: 16 secondi, fino a 45 tessere, 95 di spinta, nessun colpetto di ripartenza, filo colorato visibile solo sulle ultime cinque tessere, più feltro, 2 timbri. Il topo c'è al quarto tavolo, come a Normale.

Ogni tavolo pescato viene controllato dal bot prima di essere proposto: con le tessere date deve esserci almeno un percorso che arriva al gong con un margine del 15%.

### Progressione e imprese
I gong suonati aprono quattro sale: Sala di lettura, Sala delle mappe (3 gong: carte stese, un mappamondo in più dal terzo tavolo), Osservatorio (8: tavolo tondo e telescopio), Archivio (15: passaggi stretti fra le scatole). C'è anche la notte del giorno, con gli stessi tavoli per tutti. Si sbloccano serie di tessere, solo estetiche: legno, avorio finto, dorsi di libro, tasti di pianoforte.

Imprese del gioco: «Mille tessere» (mille cadute in totale), «Fiato corto» (gong con meno di 5 di spinta), «A quattro mani» (due file insieme sul gong). Rimaste fuori: «Silenzio!» (il primo gong), «Il topo ringrazia» (il topo passa sotto il ponte e non tocca niente).

### Perché diverte
Si costruisce con un gesto solo e poi arriva la ricompensa lunga: vedere cadere tutto è bello anche quando va storto. La velocità del dito è insieme fretta, risparmio e pericolo, e mentre tutto crolla c'è ancora da colpire l'oro a tempo. L'onda si segue con gli occhi, il filo e le stelline dicono il resto: l'audio è solo un regalo.

### Direzione artistica 3D low-poly
Tavolo visto dall'alto a 70°, quasi in pianta, così i percorsi si leggono; ai bordi, libri e lampade incorniciano senza invadere. È notte: buio verde attorno e pozze di luce calda sotto le lampade, con la luna dalla vetrata. Le tessere non sono sprite: il canvas disegna piccoli prismi con tre facce, ombra e angolo di caduta, quindi vanno in ogni direzione e costano zero nella pagina. Gli sprite servono per bersagli, arredi, mano e Medusa, che commenta da un angolo in alto.

### Modelli 3D

- **Medusa Silenzi, la bibliotecaria**: Alta 1,7 e sottile come un segnalibro, chioma nera #1C1A22 in riccioli a serpentina raccolti da una matita, occhiali a mezzaluna ottone #C9973F, abito verde bottiglia #1F5B45 abbottonato, colletto avorio #F4E9CF, pantofole a forma di gatto. Mezzo busto in 6 pose: dito sulle labbra, concentrata con la lingua fuori, soffia sulla tessera, si tappa le orecchie felice, esulta in silenzio a braccia alzate, disperata. Mano separata vista dall'alto con la manica verde: posa la tessera e aperta. Direttore in pigiama a righe con la lanterna, due pose, per la fine partita.
- **Bersagli**: Oggetti visti dall'alto a 70°, 0,5-1 unità, due stati ciascuno (fermo e attivo) e bordo chiaro. Gong: disco ottone #D9A94A di 1 in cornice di mogano, col batacchio alzato e colpito. Campanella da banco lucida. Mappamondo di 0,8, mari petrolio #2F7F86 e terre ocra #C98F3E, con la sfera separata da ruotare. Grammofono con tromba a petalo bordeaux #8C2F39. Tessera d'oro come segnaposto brillante #FFD466. Timbro della biblioteca, intero e consumato.
- **Ostacoli e topo**: Ponte fatto di due pile di dizionari bordeaux e petrolio con un'asse sopra, scalino di tre libri, tappetino di feltro verde scuro #1B4A3A, pile di volumi in tre altezze, calamaio, tazza di camomilla, scatola d'archivio in cartone #A98558, telescopio in ottone. Topo di biblioteca: 0,4, grigio caldo #A79C93, occhialini, un segnalibro rosso come sciarpa; cammina in 4 direzioni con 2 fotogrammi, sorpreso, addormentato su un libro. Orme come piccoli segni chiari.
- **Tavoli e sale di notte**: Piani di tavolo in mogano #5A2A22 con intarsio chiaro sul bordo: rettangolare, lungo, tondo, stretto fra le scatole, ognuno con la superficie liscia e poco disegnata. Lampade da studio con cappello di vetro verde #2FA36B e stelo d'ottone, accese in tre intensità come orologio. Contorno tagliato dal bordo dello schermo: sedie, scaffali #2B1512, scala a pioli, vetrata con luna, carte geografiche. Pozza di luce calda #FFE3A1 come strato sfumato del canvas.

**Palette**: «Lampada verde», notturna, raccolta e lucida: notte #0E1F1B, verde bottiglia #1F5B45, vetro verde #2FA36B, feltro #1B4A3A, mogano #5A2A22, scaffale #2B1512, ottone #D9A94A, avorio #F4E9CF, luce calda #FFE3A1, bordeaux #8C2F39, petrolio #2F7F86, nero inchiostro #1C1A22. Il giallo brillante #FFD466 è riservato alle tessere d'oro; il filo di spinta va da #5FD08A ad ambra #F2A33A a rosso #E5483F.

## Le seconde cinque, già diventate giochi

*Via la Tovaglia!*, *La Palla di Zia Berta*, *Etciù, Zenzero!*, *Il Dentista dei Draghi* e *Il Divano non Passa*: ormai sono tutte e cinque giochi della raccolta.

![Le seconde cinque scene e i modelli](modelli-3d/anteprima-2.jpg)

- ✅ **Via la Tovaglia!** ([fatto](games/via-la-tovaglia/)): Con uno scatto del pollice sfili la tovaglia da una tavola già apparecchiata, senza far cadere niente.
- ✅ **La Palla di Zia Berta** ([fatto](games/la-palla-di-zia-berta/)): Fai dondolare a tempo la palla d'acciaio di una gru per buttare giù vecchi edifici, senza toccare le cose da salvare.
- ✅ **Il Dentista dei Draghi** ([fatto](games/dentista-dei-draghi/)): Strofini i denti a un drago gigante e togli la mano un attimo prima che starnutisca fuoco o richiuda la bocca.
- ✅ **Il Divano non Passa** ([fatto](games/il-divano-non-passa/)): Afferri un mobile enorme per un punto e lo trascini, facendolo ruotare, attraverso pianerottoli strettissimi.
- ✅ **Etciù, Zenzero!** ([fatto](games/etciu-zenzero/)): Un elefantino raffreddato risale il bazar delle spezie a forza di starnuti: punti la proboscide e lui vola dalla parte opposta.

## Via la Tovaglia!

**✅ È diventato un gioco:** [games/via-la-tovaglia](games/via-la-tovaglia/) (scheda Telefonino della Sala Giochi).

**Genere**: Abilità e fisica buffa: lo strappo secco · **id**: `via-la-tovaglia` · **modelli**: [modelli-3d/via-la-tovaglia](modelli-3d/via-la-tovaglia/)

![Scena di Via la Tovaglia!](modelli-3d/via-la-tovaglia/scena.png)

### Gancio
Pranzo di nozze in giardino. Fosco, ex illusionista e ora tuttofare del ristorante, deve cambiare le tovaglie mentre le tavole sono già apparecchiate. Uno strappo del pollice, mezzo secondo al rallentatore, e brocche, zuppiere, candelabri e torta decidono se restare in piedi. Se va bene, inchino e applauso; se va male, il branzino finisce in testa allo zio della sposa.

Nella raccolta «Trattoria di Corsa» ha le tovaglie solo come sfondo di un gestionale, «Piatti Roteanti» chiede di correre a rilanciare piatti che rallentano, e lo «strappo» di «Braccio di Ferro» e «Tiro alla Fune» è una mossa dentro una gara di forza. Nessun gioco ha lo strappo della tovaglia, né oggetti che restano fermi per inerzia: qui non si tiene in moto nulla, si toglie il terreno da sotto.

### Come si gioca (verticale, un pollice)
Lo schermo è diviso in due: la tavola con gli oggetti sta nei due terzi alti, il **lembo** della tovaglia pende nel terzo basso, dove arriva il pollice. Che cosa fa il dito dipende solo da dove parte.
- **Strappo** (parte dal lembo): scorri di scatto verso il basso. Contano la velocità e la linea dritta, misurate sui primi 90 punti del gesto: basta uno scatto corto. Uno strappo lento trascina gli oggetti, uno storto li fa ruotare. Se il dito si muove piano per meno di 20 punti la tovaglia si tende soltanto, e lasciando non succede niente: non si strappa per sbaglio.
- **Sistemare** (parte da un oggetto, prima dello strappo): trascinalo di poco, al massimo 2 spostamenti per tavola. Serve per toglierlo da una piega o per metterlo nella **fascia d'oro** sul bordo, dove vale doppio ma cade più facilmente. L'oggetto si solleva 50 punti sopra il dito, così si vede dove si posa.
- **Salvataggio** (dopo lo strappo): per un secondo e mezzo gli oggetti instabili barcollano. Un tocco su quello che pende lo raddrizza, ma i salvataggi sono 2. L'area da toccare è larga almeno 56 punti e un arco rosso mostra da che parte sta cadendo.
- **In orizzontale** la tavola diventa lunga e occupa tutta la larghezza, con il lembo lungo tutto il bordo basso. Il gesto è lo stesso, perché 90 punti bastano. Dietro c'è solo una striscia di giardino alta un quinto dello schermo.
- **Tastiera**: frecce per scegliere e spostare un oggetto; Spazio tenuto premuto fa correre un cursore e si rilascia nella zona verde; dopo lo strappo le frecce scelgono l'oggetto e Spazio lo raddrizza.

### Come si comportano gli oggetti
Non serve una fisica completa. La tovaglia resta sotto un oggetto per un tempo pari alla stoffa da sfilare divisa per la velocità; in quel tempo l'attrito lo trascina di ½ × attrito × gravità × tempo². Ogni oggetto ha base, altezza e attrito: lo spostamento e la deviazione del gesto diventano un angolo iniziale, che poi oscilla e si smorza oppure supera il limite e cade. Un oggetto che cade può urtare il vicino.
- **Piatto** e **zuppiera**: bassi e tranquilli. La zuppiera però schizza.
- **Calice** e **bottiglia**: alti e nervosi.
- **Candelabro**: pesante, ma se cade spegne la festa (−100).
- **Torta a tre strati**: ogni strato oscilla per conto suo.
- **Piramide di bicchieri**: vale molto, e un solo salvataggio la tiene tutta.
- **Gatto addormentato**: non cade mai, ma se lo strappo è storto si sveglia e passeggia fra i calici durante i brividi.

### Ciclo di una partita (circa 2 minuti)
Una partita è fatta di **8 tavole**, da 10-15 secondi l'una. Per ogni tavola ci sono fino a 8 secondi per guardare e sistemare, con la candela dello sposo che si accorcia come orologio, ma si può strappare anche subito: chi lo fa entro 3 secondi prende il premio «Senza pensarci». Poi strappo, brividi e conto. L'inchino dura meno di un secondo, si salta con un tocco, e intanto la tavola dopo sta già entrando.

Ogni tavola porta una novità: tovaglia bagnata che attrita di più, piega cucita che frena da un lato, doppia tovaglia da togliere con due strappi, tavola con una gamba corta, raffica di vento annunciata dai nastri. Con **3 disastri** (metà degli oggetti a terra) Fosco viene spedito a lavare i piatti e la partita finisce.

### Punteggio
- Oggetto in piedi: 50 punti; calice o bottiglia 80; candelabro 100; torta 200; piramide di bicchieri 250.
- Oggetto nella fascia d'oro: ×2.
- Strappo: *Secco!* +150, *Buono* +50, *Moscio* 0.
- Tavola intatta: +300, più 100 per ogni tavola intatta di fila (fino a +500).
- Salvataggio non usato: +40.
- «Senza pensarci» (strappo entro 3 secondi): +100.
- Gatto ancora addormentato: +150.
- Oggetto rotto: non vale niente e va sul conto dei danni, che compare a fine partita in piatti e in lire.
- Record in `tovaglia-best-<difficoltà>`.

### Difficoltà
- **Facile**: strappo *Secco* da 900 punti al secondo, deviazione tollerata 25°, 3 salvataggi, 4-5 oggetti, niente tovaglie bagnate.
- **Normale**: da 1200 punti al secondo, deviazione 16°, 2 salvataggi, 5-7 oggetti, una novità per tavola.
- **Difficile**: da 1500 punti al secondo, deviazione 10°, 1 salvataggio, 7-9 oggetti, due novità insieme e gatto quasi sempre presente.

Le velocità si misurano in punti del canvas, non in pixel del telefono, quindi lo stesso gesto vale su ogni schermo.

### Progressione e imprese
Le stelle guadagnate aprono quattro ricevimenti: Nozze in giardino, Battesimo sul lago (vento), Cena del sindaco (candelabri e cristalli), Pranzo di Natale in veranda (tovaglie doppie e panettone). Si collezionano le fantasie delle tovaglie: quadretti, limoni, pizzo, righe. Sono solo estetiche.

Imprese possibili: «Nemmeno una goccia» (zuppiera ferma, senza schizzi), «Sonni tranquilli» (tre tavole col gatto senza svegliarlo), «Sul filo» (4 oggetti salvi nella fascia d'oro), «Mani in tasca» (tavola intatta senza salvataggi a Difficile), «Branzino volante» (il branzino in testa allo zio).

### Perché diverte
Il gesto dura un decimo di secondo e ha un esito enorme: silenzio, tremolio, applauso o disastro. Prima c'è una scelta piccola ma vera, cioè quanto rischiare con la fascia d'oro; dopo c'è un secondo e mezzo di panico in cui si può ancora fare qualcosa. Anche perdere fa ridere, e la tavola dopo arriva subito. A volume spento si capisce tutto dagli archi rossi, dalle oscillazioni e dagli invitati che si coprono gli occhi.

### Direzione artistica 3D low-poly
Vista a tre quarti dall'alto a 30°, con la tavola che riempie la larghezza. Luce fresca di fine mattina dall'alto a sinistra, filtrata dal glicine, con ombre lilla morbide sotto ogni oggetto: l'ombra che si stacca è il primo segnale che qualcosa pende. Gli oggetti sono renderizzati dritti e ruotati nel canvas attorno al bordo della base; solo quelli con un liquido o una fiamma hanno le pose inclinate. La tovaglia è una striscia di 6 fotogrammi (tesa, tirata, arricciata, a mezz'aria, via, a terra) in tinta neutra, con la fantasia messa sopra dal gioco. Flat shading, colori pieni, bordi chiari sugli oggetti per staccarli dalla stoffa.

### Modelli 3D

- **Fosco, l'ex illusionista**: Omino alto 1,8 unità e magro, testa grande a uovo (un quarto dell'altezza), carnagione #F0C6A0, naso a cuneo, baffi neri a punta larghi quanto la faccia #2F2A3A, capelli lisci con la riga. Gilet prugna #7B4B94 con 4 bottoni oro #E9C46A, camicia bianca #FBF7F0 con le maniche rimboccate, farfallino menta #6CC5A1, pantaloni #4A4458, grembiule corto lilla #CDB4DB, un mazzo di carte che spunta dalla tasca. Braccia separate dal corpo. Pose: pronto (mani sul lembo, ginocchia piegate), strappo (corpo all'indietro di 35°, braccia tese, baffi al vento), attesa (spalle alzate e un occhio chiuso), inchino con la tovaglia sul braccio, mani nei capelli, lavapiatti sconsolato con i guanti gialli #F6D55C (fine partita).
- **Stoviglie e portate**: Grandi e leggibili, da 0,3 a 1 unità, 12-16 lati. Piatto #FBF7F0 con filo celeste #8EC5E8, diametro 0,7. Calice alto 0,7 con stelo sottile, vetro #DDF1F5 e vino #B5446E. Bottiglia 0,9 verde #4F8F6B con etichetta crema. Brocca panciuta celeste #8EC5E8. Zuppiera 0,8 × 0,5 con coperchio a pomello, rosa #F4B6C2, e minestra #F2A65A. Candelabro a tre bracci oro #E9C46A alto 1 con fiamme a goccia. Torta a tre strati (0,8, 0,6 e 0,4) panna #FFF3E6, fragole #E4576B e sposini in cima, con gli strati separati. Piramide di 6 bicchieri. Vassoio d'argento #D5DCE4 con branzino azzurro #7FA9C2 e limone. Pose: tutti dritti; brocca, calice, zuppiera e candelabro anche inclinati di 15° e 30° col liquido o la fiamma che si sposta; versione rotta in 4-5 cocci e una macchia piatta per ogni bevanda.
- **Invitati e gatto**: Cinque invitati a mezzo busto dietro la tavola, corpo a campana di 0,9 e testa tonda: sposa con velo bianco #FBF7F0 e coroncina di glicine; sposo in celeste #8EC5E8; zio rotondo e calvo in giacca pesca #F6A98B con tovagliolo al collo; nonna con cappellino menta #6CC5A1; bambina con le trecce e l'abito giallo #F6D55C. Pose di ciascuno: tranquillo, si copre gli occhi, applaude (due fotogrammi). Lo zio anche col branzino in testa. Gatto grigio perla #B8B4C4 con pancia bianca, lungo 0,8: acciambellato (respiro in 6 fotogrammi), occhio aperto, cammina (6 fotogrammi), si stiracchia.
- **Tavole e giardino delle nozze**: Tavolo tondo di 3 unità e tavolo lungo di 5 × 2 in legno chiaro #E3C9A8, con il piano separato dalle gambe e la fascia d'oro #E9C46A segnata sul bordo. Tovaglia come superficie suddivisa con pieghe, in 6 fasi di strappo, neutra #FBF7F0 con ombre lilla #CDB4DB; variante bagnata più scura e piega cucita in rilievo. Giardino: prato #A8D98A, pergola bianca con grappoli di glicine a coni rovesciati #B497D6, sedie bianche, lucine a sfera, nastri che si alzano per annunciare il vento, tavolo dei regali. Varianti di fondale: riva di lago azzurro #9BD3E0, salone con specchi e tende, veranda con neve e abete. Il fondale resta basso e poco contrastato.

**Palette**: «Mattina di glicine», pastello, fresca e luminosa: panna #FBF7F0, glicine #B497D6, lilla ombra #CDB4DB, prugna #7B4B94, menta #6CC5A1, prato #A8D98A, celeste #8EC5E8, pesca #F6A98B, rosa #F4B6C2, oro #E9C46A, vino #B5446E, inchiostro #2F2A3A. Il rosso fragola #E4576B è riservato agli archi di pericolo e alle fragole.

## La Palla di Zia Berta

**Genere**: Demolizione a pendolo · **id**: `la-palla-di-zia-berta` · **modelli**: [modelli-3d/la-palla-di-zia-berta](modelli-3d/la-palla-di-zia-berta/)

![Scena di La Palla di Zia Berta](modelli-3d/la-palla-di-zia-berta/scena.png)

### Gancio
Zia Berta ha ereditato una ditta di demolizioni e guida la gru in vestaglia a fiori. Il pollice fa dondolare la palla d'acciaio: un'oscillazione, due, tre, sempre più larga, e poi SBAM contro capannoni, silos e insegne pericolanti. In mezzo però ci sono cose che il cliente rivuole intere: una cuccia, un pianoforte, il nano da giardino del sindaco.

Nella raccolta «Palazzo in Bilico» usa una gru, ma per impilare piani con un tocco a tempo; «Pendolo Matto» e «Il Ragno Tessitore» fanno dondolare il personaggio da un appiglio all'altro; «La Funivia» chiede di non far dondolare; «Mostro in Città» demolisce a pugni arrampicandosi. Qui si fa il contrario di tutti: si pompa l'oscillazione, la si accumula e la si scarica su un edificio che cede a pezzi.

### Come si gioca (verticale, un pollice)
Il braccio della gru sta in alto, l'edificio al centro e a destra, e in basso c'è una fascia alta 130 punti con il cruscotto: il pollice lavora lì e non copre né la palla né i muri.
- **Dondola** (gesto principale): trascina a destra e a sinistra nella fascia, e il carrello sul braccio segue il dito. A tempo con la palla prende slancio, fuori tempo la smorza. Un'oscillazione completa dura circa 1,8 secondi; 3 spinte buone bastano per il colpo pieno. Una freccia sul cruscotto si illumina dal lato giusto quando conviene spingere.
- **Scegli il piano**: tocca un punto dell'edificio e il cavo si allunga o si accorcia fino a quell'altezza in mezzo secondo. È un tocco sopra la fascia, quindi non si confonde col trascinamento.
- **Sgancia**: pulsante rosso largo 72 punti sul lato della fascia. La palla parte lungo la sua traiettoria e rotola davvero. C'è **un solo sgancio per cantiere**; dopo 3 secondi ne arriva una di riserva più piccola, che dondola già.
- La palla lascia un arco tratteggiato che mostra dove passerà la prossima oscillazione. La parte rossa vicino alla cabina avverte che si sta esagerando: se la palla torna sulla gru, la cabina fa un giro su se stessa, e per fermarla prima si trascina dal lato opposto.
- **In orizzontale** gru a sinistra ed edificio largo a destra riempiono tutto il quadro; la fascia di comando scende a 80 punti, semitrasparente sul terreno, e il trascinamento vale su tutta la larghezza.
- **Tastiera**: frecce destra e sinistra per il carrello, su e giù per il piano, Spazio per sganciare.

### Come cede l'edificio
L'edificio è una griglia di blocchi, al massimo 8 × 10. Ogni blocco ha resistenza e appoggi: il colpo toglie resistenza in base all'energia della palla e ne passa una parte ai vicini. Chi resta senza appoggi trema mezzo secondo, poi cade e danneggia ciò che ha sotto. Le regole sono poche e uguali per tutti.
- **Mattone**: si crepa al primo colpo, cede al secondo.
- **Vetro**: va giù con niente e fa punti in serie.
- **Trave d'acciaio**: resiste, ma se cede si porta dietro tutto il piano.
- **Serbatoio**: si buca e il getto d'acqua spinge i blocchi vicini.
- **Insegna**: appesa a due bulloni, cade come una mannaia.
- **Da salvare**: cuccia col bassotto, pianoforte, nano, statua. Hanno un contorno turchese che lampeggia quando un blocco sta per cadergli sopra. Il cane, se c'è pericolo, scappa sempre in tempo e la cuccia resta schiacciata.

### Ciclo di una partita (circa 2 minuti e mezzo)
Cinque cantieri da **25 secondi**, con una percentuale da abbattere scritta sul cartello. Raggiunta la quota il tempo continua, e si può scegliere: toccare «Fatto!» per incassare i secondi avanzati o insistere per il 100%, rischiando il pianoforte. Il passaggio al cantiere dopo dura un secondo e mezzo, con la polvere che fa da tendina, e la palla comincia già in movimento.

I cantieri sono montati da moduli in ordine casuale. Dal terzo arriva una complicazione: vento che spinge la palla, un condominio abitato accanto da non sfiorare, piccioni che si posano su un muro pericolante e lo fanno crollare. Se la quota non è raggiunta si perde una delle **3 patenti** di Berta; finite quelle, fine partita.

### Punteggio
- Blocco abbattuto: 10 punti; vetro 5; trave 40; insegna o serbatoio 100.
- Crollo a catena: da 5 blocchi insieme in su, ×2; da 10, ×3; da 20, ×5.
- Quota raggiunta: +200; ogni punto percentuale in più +10; 100% +500.
- Oggetto salvato: +150; tutti salvi: +200. Oggetto rotto: −150, e il cliente si fa sentire con un fumetto.
- Secondo avanzato con «Fatto!»: +20.
- Colpo dello sgancio: ×2 sui blocchi che butta giù.
- Palla sulla gru: −50.
- Record in `zberta-best-<difficoltà>`.

### Difficoltà
- **Facile**: quota 50% (nel gioco 25% e 40% nei primi due cantieri), un oggetto da salvare, arco della palla mostrato per intero, freccia del ritmo sempre accesa.
- **Normale**: quota 65%, due oggetti, arco a metà, vento dal terzo cantiere.
- **Difficile**: quota 80% (nel gioco dall'85 al 95%), tre oggetti messi sotto i muri, solo il primo tratto dell'arco, travi d'acciaio e condominio accanto.

### Progressione e imprese
Con i metri cubi abbattuti si aprono quattro zone: Periferia, Vecchio porto, Luna park dismesso e Fabbrica di gelati (coni di cemento e fragole giganti). Si collezionano le palle: liscia, a pois, gomitolo di lana che rimbalza, zucca di ghisa, disco a specchi. Ognuna cambia peso o rimbalzo di poco. Berta cambia vestaglia.

Imprese possibili: «Un colpo solo» (quota raggiunta con una palla), «Musica intatta» (100% col pianoforte salvo), «Effetto piccione» (un piccione fa crollare l'ultimo muro), «Giro di giostra» (la gru fa due giri), «Venti in un botto» (crollo a catena da 20).

### Perché diverte
Prendere il ritmo del pendolo è piacevole già da solo, prima di colpire qualcosa. Poi arriva la ricompensa grossa: polvere, crepe, un capannone che resta su per un pelo e viene giù mezzo secondo dopo. La scelta fra smettere e insistere torna ogni 25 secondi, e l'errore classico, la palla che torna sulla gru, fa ridere. Senza audio parlano le crepe, il tremolio prima del crollo, il cartello con la percentuale e la freccia del ritmo.

### Direzione artistica 3D low-poly
Vista di lato, quasi ortogonale, con la telecamera appena rialzata di 10° per vedere lo spessore dei blocchi. Luce dura di primo pomeriggio da destra, polvere color ocra e ombre petrolio nette. I blocchi sono renderizzati uno per uno in tre stati e montati dal gioco; palla, catena e braccio sono pezzi separati ruotati nel canvas. Lo sfondo è una sagoma piatta e chiara a due strati, così le crepe si leggono. Al colpo forte la scena trema di 4 punti, disattivabile da chi ha chiesto meno movimento.

### Modelli 3D

- **Zia Berta e la gru**: Berta: robusta, alta 1,5 e larga 1, vestaglia corallo spento #E07A5F a fiori crema #F4F1DE, casco giallo #F2B705 sopra tre bigodini rosa #E8A0BF, occhialoni, stivali di gomma verde petrolio #2A6F77. Pose a mezzo busto in cabina: guida, si sporge in attesa, esulta a pugni alzati, si aggrappa al casco (gru che gira), mani in faccia (oggetto rotto). Gru: cabina cubica di 2 unità giallo cantiere #F2B705 con finestrone, base cingolata #3B4048 larga 3 con 5 ruote per lato, braccio a traliccio lungo 8 con carrello scorrevole, separati in base, cabina, braccio e carrello. Cabina in 8 direzioni per la giravolta.
- **Palle, catena e detriti**: Palla principale: sfera da 80 facce, diametro 1,2, acciaio #6B7280 con ammaccature e riflesso #C4CBD4, occhiello in cima. Varianti con la stessa sagoma: pois crema su rosso, gomitolo #E8A0BF con filo che sporge, zucca di ghisa #C8602B, disco a specchi a faccette #DDE6EA, riserva piccola da 0,8. Rotazione in 12 fotogrammi per quando rotola. Catena: una maglia ovale #3B4048 da ripetere. Detriti: 6 cocci per materiale, tre nuvole di polvere ocra #E3C08B in 6 fotogrammi, scheggia di vetro, getto d'acqua #5FB3BF, scintille.
- **Blocchi da abbattere e oggetti da salvare**: Blocchi di 1 × 1 × 1 in tre stati (intero, crepato, spezzato in due): mattone #B5533C con fughe #D9A184, cemento #A7A9A4 con ferri sporgenti, vetro #9FD3D6 con telaio, legno #A9784A, lamiera ondulata ruggine #C8602B, trave a doppia T #4B5563 lunga 3. Pezzi speciali: serbatoio a botte alto 2 con gambe, ciminiera di 4 sezioni a righe, insegna luminosa con una freccia e due bulloni, silo a cupola. Da salvare, circa 1 unità e bordo turchese #2EC4C6: cuccia #7FA650 col bassotto (affacciato, che scappa), pianoforte verticale #5A3A2E, nano da giardino con cappello #D64545, statua del sindaco #D9D4C5. Ognuno anche in versione schiacciata.
- **Cantieri e fondali**: Terreno a lastre sabbia #D9B777 con erbacce, solchi e coni arancio, spesso 1; recinzione di assi, cartello con lo spazio per la percentuale, camioncino del cliente, condominio abitato di 3 piani crema con panni e una signora alla finestra (tranquilla, arrabbiata). Piccioni #8A8F98 in posa ferma e in volo in 4 fotogrammi. Fondali a due strati in sagoma chiara: periferia con tralicci, porto con gru e navi, luna park con ruota storta, fabbrica di gelati con un cono di cemento gigante. Cielo a tre bande da #BFE0DC a #F6E3B4.

**Palette**: «Polvere di cantiere», secca e assolata: giallo cantiere #F2B705, ocra #D9B777, polvere #E3C08B, mattone #B5533C, ruggine #C8602B, cemento #A7A9A4, acciaio #6B7280, petrolio #2A6F77, cielo #BFE0DC, crema #F4F1DE, vestaglia #E07A5F, asfalto #3B4048. Il turchese acceso #2EC4C6 è riservato alle cose da salvare.

## Il Dentista dei Draghi

**✅ È diventato un gioco:** [games/dentista-dei-draghi](games/dentista-dei-draghi/) (scheda Telefonino della Sala Giochi).

**Genere**: Pulizia tattile con rischio · **id**: `dentista-dei-draghi` · **modelli**: [modelli-3d/dentista-dei-draghi](modelli-3d/dentista-dei-draghi/)

![Scena di Il Dentista dei Draghi](modelli-3d/dentista-dei-draghi/scena.png)

### Gancio
Il paziente è un drago grande come una chiesa, sdraiato a bocca aperta. La dottoressa Molaretti è alta come uno dei suoi canini e ha uno spazzolone, una pinza e molto coraggio. Strofini il tartaro, sfili un elmo incastrato fra due molari e intanto guardi le narici: se fumano, togli subito la mano.

Nella raccolta i draghi sono nemici, eroi di piattaforme o cuccioli («Bolle di Drago», «Il Mazzo del Viandante», «Il Mio Cucciolo»). «Il Mio Cucciolo» e «Bolle e Pinne» hanno una passata di spugna, ma come cura tranquilla e senza rischio. «Bassa Marea» ha il pericolo di restare troppo a lungo, muovendo però un personaggio su una spiaggia; «La Soffitta della Zia» è un rompicapo sullo sguardo. Nessun gioco fa lavorare col dito dentro qualcosa che può chiudersi.

### Come si gioca (verticale, un pollice)
La bocca riempie i due terzi dello schermo. La punta dello strumento sta **70 punti sopra il dito**, e la fascia più bassa è occupata dal mento del drago, senza niente da leggere: anche per i denti di sotto il pollice resta fuori dalla scena. Lo strumento cambia da solo.
- **Strofina** (gesto principale): tieni il dito e muovilo avanti e indietro su un dente. Il tartaro viene via dove passa lo spazzolone, il dente brilla quando è pulito al 90%.
- **Alza il dito**: la mano esce dalla bocca all'istante. È l'unico modo di salvarsi ed è un movimento che viene naturale.
- **Sfila**: se il dito parte da un oggetto incastrato entra in azione la pinza. Si tira nella direzione della freccia, con forza costante: gli strattoni irritano il drago. Finché si tira la pinza resta agganciata, quindi non si strofina per errore.
- **Coccola il muso**: con la mano fuori, tocca il naso, sopra la bocca. Ogni carezza abbassa l'irritazione e accorcia il capriccio, così anche l'attesa è gioco.
- **In orizzontale** la bocca si allarga a tutto lo schermo, con il muso tagliato in alto e la fila dei denti più lunga. Lo strumento sta in diagonale, 60 punti in alto e verso il centro, e l'ordine dei pazienti va in una colonna stretta.
- **Tastiera**: frecce per muovere lo strumento, Spazio tenuto premuto per lavorare e rilasciato per uscire, C per la carezza.

### Leggere il drago
Ogni reazione ha un segnale visivo tutto suo, che dura da 0,6 a 1,4 secondi secondo la difficoltà. Compare lontano dal dito, nella metà alta, e in più il bordo dello schermo prende il colore del pericolo.
- **Starnuto di fuoco**: le narici fumano e diventano arancioni.
- **Morso**: la palpebra trema e la mandibola si alza di poco.
- **Solletico**: la lingua si arriccia; non fa male ma sposta la mano e sporca un dente vicino.
- **Sbadiglio**: la bocca si spalanca per 3 secondi, tutto sicuro e punti doppi. È il momento per i denti in fondo.
- **Finta** (solo a Normale e Difficile): fuma una narice sola. Chi se ne accorge continua a lavorare e prende un premio.

### Ciclo di una partita (circa 2 minuti)
Tre pazienti da 40 secondi, scelti fra sei umori: Verdone assonnato, Violetta nervosa, Nonno Tizzone col dente d'oro, Glauco che soffre il solletico, e così via. Ognuno ha 6-8 denti da pulire e 1-2 oggetti da sfilare. Finiti i denti prima del tempo, si apre il **dente del giudizio** in fondo alla gola: vale molto e scompare a ogni chiusura della bocca. Il paziente dopo entra spingendo via il precedente, in un secondo.

Chi non toglie la mano esce affumicato o viene sputato fuori, mai ferito. Al **terzo guaio** la visita finisce. A fine paziente il drago sorride e abbaglia lo studio.

### Punteggio
- Dente lucidato: 100 punti; dente in fondo 150; dente del giudizio 400.
- **Tutto d'un fiato** (dente finito senza alzare il dito): ×2.
- **Filo di fumo**: uscire negli ultimi 0,25 secondi del segnale vale +75 e fa salire di 1 il moltiplicatore, fino a ×5. Una scottatura lo riporta a ×1.
- Finta riconosciuta: +60.
- Oggetto sfilato: 200 punti; senza strattoni +100. Finisce sulla mensola dei ricordi.
- Durante lo sbadiglio: ×2 su tutto.
- Bocca intera pulita: +500, più 10 per ogni secondo rimasto.
- Record in `dentdrago-best-<difficoltà>`.

### Difficoltà
- **Facile**: segnali da 1,4 secondi, solo starnuto e sbadiglio per il primo paziente, 6 denti, nessuna finta.
- **Normale**: segnali da 1 secondo, tutte le reazioni, una finta ogni tanto, 7 denti.
- **Difficile**: segnali da 0,6 secondi, finte frequenti, due reazioni di fila, tartaro che ricresce sui denti lasciati a metà e, come ultimo paziente, un drago a due teste che si passano lo sbadiglio.

### Progressione e imprese
I pazienti contenti lasciano gemme, con cui si comprano spazzoloni: a setole morbide (irrita meno), doppio (più largo), da camino (veloce, ma fa solletico). La mensola raccoglie i 20 oggetti trovati fra i denti, e ogni drago ha la foto col sorriso prima e dopo.

Imprese possibili: «Sorriso smagliante» (tre bocche intere), «A un pelo dal baffo» (cinque uscite sul filo di fumo di fila), «Cavaliere servito» (sfila un'armatura completa in una partita), «Non ci casco» (tre finte riconosciute), «Tutto d'un fiato» (un'intera arcata senza alzare il dito).

### Perché diverte
Mette insieme due piaceri che si tirano in direzioni opposte: pulire fino all'ultimo angolo e scappare in tempo. Il moltiplicatore premia chi resta un attimo di troppo, quindi ogni secondo è una piccola scommessa fatta con un dito che già sta sul vetro. I draghi si imparano come persone. A volume spento funziona intero, perché ogni avviso è una faccia.

### Direzione artistica 3D low-poly
Il muso è visto di fronte, leggermente dal basso, e riempie il quadro: lo studio-caverna si vede solo negli angoli, scuro e fuori dal centro. Luce verdazzurra dai cristalli alle spalle e una lampada da dentista calda che illumina i denti, il punto più chiaro della scena. Mascella, mandibola, lingua, palpebre e narici sono pezzi separati mossi dal gioco. Ogni dente ha due versioni sovrapposte, lucida e col tartaro, e il dito cancella la seconda con una maschera. Il segnale di pericolo cambia sempre anche forma, non solo colore: fumo, tremolio, ricciolo.

### Modelli 3D

- **Dottoressa Molaretti e strumenti**: Minuscola e tonda, alta 1 unità con testa grande 0,45, carnagione #C98F6B, casco da minatore ottone #D4A24C con lampadina, occhiali tondi, treccia bianca #EDE7DA, camice acquamarina #6FD6C6 con tasche, stivali #3A2E5C. Pose: al lavoro aggrappata al manico, spaventata coi capelli dritti, affumicata (tutta #2B2533 tranne gli occhi), sputata in volo a stella, trionfante sul canino. Strumenti lunghi 3 unità, renderizzati in 5 inclinazioni: spazzolone con manico #D4A24C e setole #F7F3E8, spazzolone doppio, scopino da camino, pinza a becco d'acciaio #B9C4CE aperta e chiusa, guanto per la carezza, schiuma a grappoli di sfere #E9FFFB.
- **Tre draghi a pezzi**: Musi larghi 10 unità visti di fronte, in pezzi separati: cranio con muso, mandibola (aperta, socchiusa, chiusa), lingua #E8638C in 3 pose (piatta, arricciata, spinge), palpebre in 3 aperture, narici normali e accese #FF7A2F, gola #5B1F3F. Verdone: squame verde giada #3FA67A, ventre #BFE3A0, corna corte, palpebre pesanti. Violetta: viola #7A4FBF e magenta #C64FA8, muso stretto, creste a ventaglio, occhi grandi gialli #F5D547. Nonno Tizzone: rosso cupo #A83246, barba di muschio #8FB58A, sopracciglia folte, un dente d'oro. Espressioni: assonnato, irritato, sbadiglio, sorriso finale. Seconda testa di Violetta specchiata per il drago a due teste.
- **Denti, tartaro e oggetti incastrati**: Tre denti: canino a cono curvo alto 1,8, incisivo a scalpello 1,2, molare a quattro cuspidi 1,4 × 1,2. Ognuno in versione lucida avorio #FFF8E1 con riflesso, versione coperta di tartaro verdastro #9A9B4E a scaglie, versione dorata #F2C14E. Dente del giudizio con piccolo gufo addormentato sopra. Oggetti da 0,8 a 1,6 unità, con la freccia di uscita aggiunta dal gioco: elmo #8FA3B5, scudo tondo con stemma a pera, ruota di carro #8A5A3C, stivale, alberello con radici, campana da mucca #D4A24C, ombrello, corazza e guanto di ferro. Pose: incastrato (metà nascosto), libero, sulla mensola.
- **Studio nella caverna**: Cornice di roccia #241B3A a grandi facce attorno al muso, grappoli di cristalli acquamarina #4FD1C5 e ametista #9B6BDF che fanno luce, poltrona di pietra con poggiatesta, lampada da dentista su braccio snodato in ottone, catino grande come una piscina, diplomi storti, mensola dei ricordi, scala a pioli. Effetti: fumo dalle narici in 6 fotogrammi, fiammata in 8 (#FFE08A, #FF7A2F, #C93A3A), vapore, luccichio a stella del dente pulito, lampo del sorriso finale. Sala d'attesa per il menu, con tre draghi seduti che leggono il giornale.

**Palette**: «Caverna di cristallo», notturna e gemmata: roccia #241B3A, viola notte #3A2E5C, acquamarina #4FD1C5, ametista #9B6BDF, giada #3FA67A, magenta #C64FA8, rosso cupo #A83246, lingua #E8638C, ottone #D4A24C, avorio #FFF8E1, tartaro #9A9B4E, giallo occhi #F5D547. L'arancio brace #FF7A2F è riservato al pericolo di fuoco.

## Il Divano non Passa

**✅ È diventato un gioco:** [games/il-divano-non-passa](games/il-divano-non-passa/) (scheda Telefonino della Sala Giochi).

**Genere**: Rompicapo tattile di trasloco · **id**: `il-divano-non-passa` · **modelli**: [modelli-3d/il-divano-non-passa](modelli-3d/il-divano-non-passa/)

![Scena di Il Divano non Passa](modelli-3d/il-divano-non-passa/scena.png)

### Gancio
Quinto piano senza ascensore, un divano rosso enorme e una tromba delle scale strettissima. Lo afferri in un punto e tiri: il resto gli va dietro, ruota, striscia sul muro e si incastra. Gino e Lungone sudano, i vicini si affacciano, e tu cerchi l'angolo magico che lo fa passare.

Nella raccolta i più vicini sono «Ingorgo» (auto che vanno solo avanti e indietro in corsia), «Casse in Cantina» (casse spinte su una griglia), «Trattore in Retromarcia» (si guida un veicolo col rimorchio) e «Tangram» o «Puzzle a Incastro» (si riempie una sagoma). Nessuno ha un corpo rigido che ruota liberamente attorno al punto afferrato e deve attraversare un passaggio stretto.

### Come si gioca (verticale, un pollice)
Vista dall'alto: si entra dal basso e si esce in alto. Il segreto è che il dito **non deve stare sul mobile**.
- **Tocca il mobile**: scegli dove afferrarlo. Lì compare la mano di Gino. Preso per uno spigolo il mobile ruota, preso al centro scorre dritto. Si può cambiare presa quando si vuole.
- **Trascina** in qualunque punto dello schermo (gesto principale): la presa segue il movimento del dito, come su un tappetino. Si lavora comodi nella parte bassa e l'angolo critico resta sempre in vista. Alzando il dito il mobile si ferma dov'è, e si riprende da un altro punto. Un tocco è un tocco solo se dura meno di 0,2 secondi e non si sposta, quindi non si confonde col trascinamento.
- **In piedi / Coricato**: pulsante largo in basso a destra. Il mobile cambia pianta in mezzo secondo: il divano da 2,2 × 0,9 metri diventa 0,9 × 0,9, ma in piedi traballa e cade se lo si muove di scatto. Se lo spazio non basta il pulsante è spento.
- Dove il mobile tocca il muro si vedono la polvere d'intonaco e un segno chiaro; quanto manca al passaggio lo dice una tacca che passa da rossa a verde.
- **In orizzontale** la pianta ruota di 90°: si entra da sinistra e si esce a destra, così il pianerottolo riempie tutto lo schermo senza bande laterali.
- **Tastiera**: Tab cambia la presa fra sei punti, frecce per tirare, Spazio per mettere in piedi.

### Mobili e fastidi
- **Divano a due posti**: quello su cui si impara.
- **Divano a elle**: gira gli angoli solo in un verso.
- **Pianoforte a coda**: ha le rotelle e scivola con inerzia, va frenato.
- **Materasso**: si piega se spinto forte contro il muro, poi torna dritto di colpo.
- **Armadio**: l'anta si apre a tradimento e si richiude contro uno stipite.
- **Lampada da terra**: lunghissima e leggera, passa solo di punta.
- Sul percorso: vasi e ombrelliere da non rompere, tappeto che frena, porta di un vicino che si apre e regala spazio per pochi secondi, gatto che dorme nel mezzo e si sposta se ci si ferma vicino.

### Ciclo di una partita (2-3 minuti)
Cinque pianerottoli, da 20-35 secondi l'uno, un mobile diverso a ogni piano. Fra un piano e l'altro passa un secondo, con la scala che scorre. Sul terzo e sul quinto c'è una **scorciatoia** facoltativa, per esempio la cucina della signora Pina: più stretta, piena di soprammobili, ma dà un premio.

La **pazienza del padrone di casa** è l'orologio di tutta la partita: scende da sola, un po' di più a ogni vaso rotto, e risale a ogni piano finito. Se per 12 secondi il mobile non fa progressi, un vicino si affaccia e indica con il dito il punto da afferrare: aiuta, e quel piano perde solo il premio «Senza consigli». Finita la pazienza, il divano resta sulle scale e la partita si chiude con la foto dell'incastro.

I pianerottoli sono montati da moduli provati in anticipo con un programma che cerca il percorso: ogni combinazione di mobile e passaggio ha di sicuro una soluzione.

### Punteggio
- Piano completato: 300 punti.
- Tempo: 10 punti per ogni secondo di anticipo sul tempo di riferimento, fino a +200.
- Intonaco: +200 senza un graffio, meno 10 per ogni tratto graffiato (non scende sotto zero).
- Soprammobile intero: +40; rotto: 0 e un po' di pazienza in meno.
- Passaggio al millimetro (meno di 5 centimetri di gioco ai due lati): +100.
- Scorciatoia: +250.
- «Senza consigli»: +100.
- Consegna al quinto piano: +1000, più 5 per ogni punto di pazienza rimasto.
- Record in `divano-best-<difficoltà>`.

### Difficoltà
- **Facile**: 35 centimetri di gioco nei passaggi, divano, materasso e lampada, un soprammobile per piano, tacca del passaggio sempre visibile.
- **Normale**: 20 centimetri, tutti i mobili, porte dei vicini, scorciatoie.
- **Difficile**: 10 centimetri, pianoforte e divano a elle più spesso, porte che si chiudono, gatto nel mezzo, niente tacca.

### Progressione e imprese
Le mance aprono quattro palazzi: Casa di ringhiera, Condominio anni Settanta, Torre medievale (scala a chiocciola) e Faro (tutto tondo). Ogni consegna riempie una stanza dell'appartamento nel menu, che si arreda da solo partita dopo partita. Si sblocca anche un trasloco del giorno, uguale per tutta la giornata.

Imprese possibili: «Come nuovo» (cinque piani senza un graffio), «Permesso, signora Pina» (tutte le scorciatoie di una partita), «Pianissimo» (il pianoforte senza urti), «Il gatto dorme ancora», «Al millimetro» (tre passaggi al millimetro sullo stesso piano).

### Perché diverte
Si capisce in un secondo, perché tutti hanno litigato con un divano in un corridoio. Il piacere è fisico: lo struscio, il centimetro che manca, la rotazione che all'improvviso funziona e il mobile che scivola fuori. È un rompicapo che si pensa con la mano, senza mosse contate, e la foto dell'incastro finale fa venir voglia di riprovare. Senza audio bastano la polvere, i segni sul muro e le facce dei due traslocatori.

### Direzione artistica 3D low-poly
Vista dall'alto con telecamera quasi a piombo (80°), quanto basta per vedere un filo di fronte dei mobili e l'altezza dei muri, tagliati a un metro. Luce calda da lampadina sul pianerottolo e ombre corte color oliva. Il pavimento a graniglia è chiaro e tranquillo, i mobili sono l'unica cosa satura. Ogni mobile è un solo sprite per posa, ruotato dal gioco, con l'ombra a parte; la collisione usa un poligono semplice uguale alla sagoma. I due traslocatori sono pezzi separati, messi ai lati opposti del mobile.

### Modelli 3D

- **Gino e Lungone, i traslocatori**: Visti dall'alto a 80°, con testa, spalle e braccia ben leggibili. Gino: basso e largo, 1 unità di spalle, berretto senape #D9A21B, tuta ottanio #1F5F66, guanti crema. Lungone: alto e stretto, spalle 0,7, zucchetto mattone #B4452F, stessa tuta con le maniche corte, baffoni. Carnagioni #E8B48C e #8C5A3C. Pose per entrambi: tira all'indietro, spinge, cammina (4 fotogrammi), incastrato con le gambe in aria, si asciuga la fronte, esulta. Mano aperta separata da mettere sul punto di presa. Versione a figura intera di fronte per il menu, seduti sul divano a metà scala.
- **Mobili da far passare**: In unità da un metro, ognuno coricato e in piedi, con l'ombra separata. Divano a due posti 2,2 × 0,9 rosso pomodoro #D13B2E, cuscini #E8604C e piedini in legno. Divano a elle 2,4 × 1,8 profondo 0,9, stesso rosso, trapuntato. Pianoforte a coda 1,5 × 2 nero caldo #2A2320 con tastiera avorio e tre rotelle. Materasso 2 × 1,4 a righe celeste #A9C7CF e crema, dritto e piegato a 30° e 60°. Armadio 1,8 × 0,7 noce #7A4B2A con anta separata a specchio. Lampada da terra lunga 2 con stelo ottone e paralume arancio #E98A2B. Rilievi marcati (cuciture, pomelli) perché si riconoscano dall'alto.
- **Soprammobili, vicini e gatto**: Oggetti di 0,3-0,5 unità, interi e rotti: vaso ceramica #2F7F86 con felce, ombrelliera con tre ombrelli, bottiglie del latte, statuetta di airone, triciclo, quadretto che si storta. Vicini affacciati alla porta, visti dall'alto e di tre quarti: signora Pina (bigodini, grembiule a margherite), professore con pipa spenta, bambino col pallone, ognuno in posa curiosa, indica col dito, arrabbiata. Gatto rosso #D9772B lungo 0,6: dorme arrotolato, si stira, cammina in 6 fotogrammi. Zerbini di quattro colori.
- **Pianerottoli modulari**: Moduli su griglia da un metro con muri tagliati ad altezza 1: corridoio dritto, gomito, strettoia con pilastro, atrio, ballatoio con ringhiera, scala a gradini #CFC4AE, scala a chiocciola a spicchi, cucina con tavolo e fornelli. Pavimento a graniglia crema #EFE6D2 con scaglie mattone e verdi; pareti pistacchio #B9C99A con zoccolo oliva #6E7B4A e bordo superiore chiaro #F7F1E3 per leggere il limite; porte color noce con targhetta, che si aprono come pezzo separato; tappeto a rombi. Varianti: ringhiera e piastrelle esagonali, pietra grigia per la torre, muri curvi bianchi e blu per il faro. Segni di graffio e nuvolette d'intonaco.

**Palette**: «Condominio anni Settanta», domestica e calda: rosso divano #D13B2E, senape #D9A21B, arancio paralume #E98A2B, pistacchio #B9C99A, oliva #6E7B4A, ottanio #1F5F66, noce #7A4B2A, graniglia #EFE6D2, intonaco #F7F1E3, celeste spento #A9C7CF, mattone #B4452F, nero caldo #2A2320. Il rosso pieno appare solo sui mobili da spostare.

## Etciù, Zenzero!

**✅ È diventato un gioco:** [games/etciu-zenzero](games/etciu-zenzero/) (scheda Telefonino della Sala Giochi).

**Genere**: Volo a rinculo: ogni starnuto è una spinta · **id**: `etciu-zenzero` · **modelli**: [modelli-3d/etciu-zenzero](modelli-3d/etciu-zenzero/)

![Scena di Etciù, Zenzero!](modelli-3d/etciu-zenzero/scena.png)

### Gancio
Zenzero è un elefantino raffreddato che si è addormentato in fondo al bazar delle spezie. Un sacco di pepe si rovescia, e la nuvola comincia a salire. Lui non sa volare, però quando starnutisce parte come un razzo, all'indietro. Deve risalire tende, balconi e pile di cesti fino al terrazzo della nonna, che ha il brodo caldo: tu scegli da che parte soffia la proboscide, e lui finisce dalla parte opposta.

Nella raccolta il movimento a rinculo non c'è. «Su per il Fagiolo» sale con rimbalzi automatici spostandosi solo di lato, «Polpo Ventosa» è una scalata a tocchi alternati, «Uomo Cannone» e «Fionda Cosmica» sono un tiro solo verso un bersaglio, «Aggancio Orbitale» ha spinta e inerzia ma con un motore, senza peso e senza salita. «Il Mercante di Spezie» ha in comune solo l'ambiente ed è un gioco di commercio.

### Come si gioca (verticale, un pollice)
C'è **un gesto solo**, e vale in qualunque punto dello schermo: il pollice può restare sempre in basso, lontano da Zenzero.
- **Appoggia e trascina**: la proboscide punta nella direzione del trascinamento. Verso il basso si vola in su, verso destra si va a sinistra. Una linea di puntini mostra il primo tratto del volo.
- **Tieni**: Zenzero inspira e si gonfia; le guance sono l'indicatore di forza. Il pieno arriva in 0,9 secondi.
- **Lascia**: ETCIÙ, e si parte. Riportando il dito al punto di partenza si annulla.
- **Troppa attesa**: dopo 1,6 secondi il naso lampeggia e lo starnuto parte da solo, storto fino a 35°.
- **In volo** restano **2 starnuti**, segnati da due fazzoletti annodati alla coda. Si ricaricano toccando terra o annusando un barattolo di pepe rosa. Mentre si mira a mezz'aria il tempo rallenta a un terzo, per non più di un secondo.
- **In orizzontale** il cortile del bazar si ingrandisce fino a 450 punti di larghezza e la telecamera guarda più avanti nella direzione della salita. Le due colonne laterali non sono sfondo vuoto: a sinistra l'altezza e la distanza del pepe, a destra starnuti e fazzoletti.
- **Tastiera**: frecce per puntare la proboscide, Spazio tenuto premuto e rilasciato.

### Lo starnuto fa due lavori
Mentre ti spinge via, soffia su quello che ha davanti. Il colpo bello è quello che fa le due cose insieme.
- **Tenda sgonfia**: soffiata si gonfia e per 4 secondi diventa un trampolino.
- **Girandola**: gira e fa salire la piattaforma collegata.
- **Pila di cesti**: crolla e apre un passaggio, spesso con frutta candita dentro.
- **Mucchio di spezia**: curcuma, paprica o indaco esplodono in una nuvola colorata; attraversarla dà un effetto breve. Gialla: starnuto più forte. Rossa: terzo starnuto. Blu: caduta lenta.
- **Scimmietta ladra**: ruba un fazzoletto; una soffiata glielo fa mollare.
- **Mercante addormentato**: se lo soffi via il turbante si sveglia e tira un cuscino, che però è anche un ottimo appoggio.

### Ciclo di una partita (1-3 minuti)
La prima corte è alta 60 metri e si sale in circa 40 secondi; poi ne comincia un'altra più stretta, più ventosa e più ricca, montata da pezzi in ordine sempre diverso. La **nuvola di pepe** sale dal basso senza fermarsi mai e accelera: a ogni corte raggiunta rallenta per 5 secondi, il tempo di un respiro.

Se il pepe raggiunge Zenzero gli parte una raffica di starnuti che lo spara in alto di 8 metri, tutto impolverato, e si perde uno dei **3 fazzoletti**. Durante la raffica il dito la può indirizzare, quindi non si resta a guardare. Finiti i fazzoletti, la nonna cala una corda e la partita finisce con il conto dei metri.

### Punteggio
- Altezza: 10 punti per metro.
- Frutta candita: 25 punti; di fila senza toccare terra 25, 50, 75, fino a 200.
- **Doppio lavoro** (uno starnuto che ti sposta e attiva qualcosa): 50 punti × il moltiplicatore, che sale di 1 ogni volta fino a ×6 e torna a ×1 se si tocca terra due volte senza farne un altro.
- **A pieni polmoni**: starnuto lasciato fra 0,9 e 1,1 secondi, +30 e spinta del 10% in più.
- Corte completata: +500, più 100 per ogni fazzoletto rimasto.
- Sfiorare la nuvola e uscirne: +100.
- Record in `etciu-best-<difficoltà>`.

### Difficoltà
- **Facile**: 3 starnuti in volo, il pepe sale a 0,9 metri al secondo, puntini lunghi, starnuto automatico dopo 2,2 secondi, 4 fazzoletti.
- **Normale**: 2 starnuti, 1,2 metri al secondo, puntini a metà, 1,6 secondi.
- **Difficile**: 2 starnuti, 1,6 metri al secondo e accelera, puntini corti, 1,2 secondi, 2 fazzoletti, vento fra i tetti e scimmiette a coppie.

### Progressione e imprese
Le corti si aprono con i metri totali: Corte dei cesti, Corte dei tintori (stoffe stese e vasche), Corte delle lampade, Tetti sotto le stelle. La frutta candita compra sciarpe e berretti e fa conoscere tre compagni di viaggio, che siedono sulla schiena: il topolino (indica la frutta), l'upupa (caduta un po' più lenta) e la tartaruga (più peso, rimbalzi più bassi ma vento quasi nullo).

Imprese possibili: «Salute!» (dieci starnuti a pieni polmoni di fila), «Piedi per aria» (30 metri senza toccare terra), «Due piccioni» (moltiplicatore a ×6), «Arcobaleno di spezie» (i tre effetti attivi insieme), «Brodo caldo» (arriva dalla nonna con tutti i fazzoletti).

### Perché diverte
Il comando si capisce al primo starnuto e si affina per settimane, perché ogni volta c'è da decidere due cose: dove voglio andare e che cosa ho alle spalle. Volare gonfi come palloncini, rimbalzare su una tenda e passare in una nuvola di curcuma è già una festa per gli occhi. Il pepe che sale mette fretta senza cattiveria. Guance, naso rosso e fazzoletti sulla coda dicono tutto anche a volume spento.

### Direzione artistica 3D low-poly
Vista di fronte su una corte alta e stretta, con la telecamera appena rialzata: le piattaforme mostrano un filo di piano e si distinguono dal fondo. Notte indaco e centinaia di lampade di vetro colorato; la luce viene da sotto le tende e scalda la pancia di Zenzero. Il fondo resta scuro e poco contrastato, mentre ciò su cui si può atterrare ha sempre un bordo zafferano chiaro. Zenzero è renderizzato in 5 gonfiori con la proboscide separata, che ruota nel canvas; il volo usa 8 inclinazioni. Le nuvole di spezia sono grappoli di sfere sfaccettate, colorate dal gioco partendo da una sola serie di fotogrammi.

### Modelli 3D

- **Zenzero l'elefantino**: Tondo come una teiera, 1,2 unità di altezza e 1,3 di larghezza, testa grande quasi quanto il corpo. Pelle grigio-azzurra #8FA8C8, pancia più chiara #C3D2E4, interno orecchie rosa #F2A7B5, naso rosso acceso in punta #F0523D, unghie crema. Sciarpa di lana zafferano #F6A821 a 3 segmenti e due fazzoletti a quadretti annodati alla coda. Proboscide separata in due pose (rilassata, puntata), con il perno alla base. Pose: seduto che tira su col naso, 5 gradi di gonfiore (guance e corpo da 1 a 1,4), starnuto con occhi strizzati e orecchie all'indietro, volo in 8 inclinazioni, atterraggio schiacciato, stordito con le orecchie sugli occhi, impolverato di pepe, felice con la tazza di brodo.
- **Cose da soffiare**: Tenda a strisce larga 2,4 (magenta #D6336C e crema #FFF0D9, oppure turchese #1FA6A0 e crema) sgonfia, gonfia e in due fasi intermedie. Girandola a 6 pale di carta di diametro 1 con piattaforma di legno e corda. Cesto di vimini #C68B4E da 0,7, pila di 3 e pezzi sparsi. Mucchio di spezia a cono da 0,8 su piatto d'ottone: curcuma #F9C22E, paprica #E4461F, indaco #3F51B5. Barattolo di pepe rosa #F28AA5. Frutta candita da 0,35, lucida e chiara: arancia a spicchio, ciliegia, dattero, stella di cedro. Nuvola di starnuto in 6 fotogrammi e nuvola di spezia in 8, neutre da colorare. Fronte della nuvola di pepe: striscia ripetibile di grumi #4A3B45 con puntini #8C7A80.
- **Abitanti del bazar**: Corpi semplici a campana, teste tonde. Nonna elefante: 1,8 unità, scialle prugna #7A2E65, occhialini, mestolo e pentola; pose: affacciata, saluta, cala la corda, abbraccio. Scimmietta ladra: 0,6, pelo nocciola #9C6238, gilet turchese; appesa, corre col fazzoletto, sorpresa. Mercante tondo con turbante zafferano largo quanto le spalle: dorme sul tappeto (respiro), si sveglia, tira il cuscino. Tessitrice al balcone con rocchetti. Compagni di viaggio da 0,3: topolino, upupa con cresta arancio, tartaruga; ognuno seduto e in volo con le zampe aperte. Nessun volto caricaturale: espressioni buffe ma gentili, visi di colori diversi.
- **Corti del bazar**: Moduli larghi 9 unità e alti 8, con pareti ad archi terracotta scuro #6B2D3C e nicchie indaco. Pezzi di appoggio con bordo chiaro #FFD98A: balcone in legno traforato, mensola di vasi, cassa, tappeto teso fra due corde, tettoia di canne, cupoletta. Lampade di vetro sfaccettato pendenti in quattro colori, spente e accese; corde con stoffe tinte; vasche dei tintori viste di lato; scale a pioli decorative più scure. Terrazzo della nonna con pentola fumante, cuscini e tappeto. Tetti con cupole blu e luna a falce. Sfondo a due strati: finestre lontane accese e cielo #1B1464 con stelle.

**Palette**: «Notte di spezie», satura e festosa: indaco cielo #1B1464, blu lampada #3F51B5, prugna #7A2E65, terracotta scuro #6B2D3C, magenta #D6336C, zafferano #F6A821, curcuma #F9C22E, paprica #E4461F, turchese #1FA6A0, crema #FFF0D9, vimini #C68B4E, Zenzero #8FA8C8. Il bordo #FFD98A segna sempre dove si può atterrare.

## Le prime cinque, già diventate giochi

![Le prime cinque scene e i modelli](modelli-3d/anteprima.jpg)

## Rimbalzello sul Lago

**✅ È diventato un gioco:** [games/rimbalzello-sul-lago](games/rimbalzello-sul-lago/) (scheda Telefonino della Sala Giochi).

**Genere**: Arcade di fisica e tempismo (lancio e rimbalzi) · **id**: `rimbalzello-sul-lago` · **modelli**: [modelli-3d/rimbalzello-sul-lago](modelli-3d/rimbalzello-sul-lago/)

![Scena di Rimbalzello sul Lago](modelli-3d/rimbalzello-sul-lago/scena.png)

### Gancio
Al tramonto, dal pontile di legno, lanci un sasso piatto sul lago. Lo scorrimento decide forza e angolo; poi, a ogni contatto con l'acqua, un tocco nell'attimo giusto allunga il rimbalzo. Una serie di «Perfetto!» fa salire il moltiplicatore e spruzzare l'acqua sempre più in alto. Basta un tocco sbagliato e il sasso fa *plop*.

Non ci sono doppioni nella raccolta: c'è «Sassolini Zen», che però è un gioco di strategia a mucchietti, e nessun gioco di lancio sull'acqua.

### Come si gioca (verticale, una mano)
- **Lancio**: scorri dal basso verso l'alto partendo dal sasso sul pontile. La lunghezza dello scorrimento dà la forza, l'inclinazione l'angolo (una traiettoria tratteggiata mostra solo il primo tratto).
- **Rimbalzi**: dove il sasso toccherà l'acqua compare un cerchio che si stringe. Tocca in qualsiasi punto dello schermo quando il cerchio coincide con l'anello: *Perfetto* (±60 ms), *Buono* (±140 ms), oltre è *Plop*.
- **Effetto**: uno scorrimento laterale durante il volo dà un po' di curva al sasso, per evitare un'anatra o centrare una ninfea.
- La telecamera segue il sasso verso l'alto dello schermo (il lago «sale»), così il pollice resta in basso e non copre nulla.

### Ciclo di una partita (60-90 s)
Una partita è fatta di **3 lanci**, da 20-30 secondi l'uno. Dopo ogni lancio si vedono i metri e i rimbalzi, poi si riparte subito dal pontile. Il punteggio della partita è la somma dei tre lanci, così un tiro andato male non rovina tutto.

### Oggetti sul lago
- **Ninfea**: se il sasso ci rimbalza sopra prende una spinta (+30% di velocità), e il tocco dopo vale doppio.
- **Anello d'acqua** (cerchio di schiuma): attraversarlo in volo dà +50 punti; tre di fila danno un **sasso dorato** per il lancio dopo.
- **Anatra**: se la colpisci il sasso si ferma (l'anatra starnazza ed è salva, niente di cattivo). Al terzo lancio arriva la famiglia di anatre in fila.
- **Barchetta di carta**: va scavalcata con un rimbalzo alto, e un *Perfetto* subito prima la fa ondeggiare senza affondarla (+100).
- **Pesce saltatore**: esce dall'acqua all'improvviso; se lo sfiori ottieni il bonus «Ciao pesce».

### Punteggio
- Ogni rimbalzo vale 10 punti × il moltiplicatore.
- Il moltiplicatore sale di 1 a ogni *Perfetto* (fino a ×8), resta uguale con un *Buono* e torna a ×1 dopo una ninfea mancata.
- Distanza: 1 punto per metro.
- Fine lancio: bonus «Fino alla riva» (+500) se il sasso arriva alla sponda opposta e ci scivola sopra.
- Record in `rimbalzello-best-<difficoltà>`.

### Difficoltà
- **Facile**: finestra *Perfetto* ±90 ms, il cerchio si stringe lentamente, poche anatre, traiettoria lunga.
- **Normale**: ±60 ms, vento leggero indicato da una bandierina sul pontile.
- **Difficile**: ±40 ms. Il vento cambia a ogni lancio, le onde spostano il punto di contatto (il cerchio si muove) e le anatre nuotano.

### Progressione e imprese
Cinque laghi si sbloccano con la distanza totale: Stagno del mulino, Lago alpino (acqua più «dura», rimbalzi rapidi), Fiordo con la nebbia, Laguna con le gondole di carta e Lago di lava finto (luce arancione e anatre di gomma). I sassi si collezionano: liscio, a cuore, a stella e dorato, ognuno con un piccolo vantaggio (il sasso a cuore perdona un *Plop*).

Imprese possibili: «Dieci perfetti di fila», «Fino alla riva», «Amico delle anatre» (un lancio con 3 anatre scavalcate), «30 rimbalzi in un lancio», «Ninfea-ninfea-ninfea».

### Perché diverte
Chiede due abilità in un gesto solo, prima la mira e poi il ritmo, e dà un riscontro fortissimo: ogni *Perfetto* ha uno schizzo più alto, una nota più acuta e una vibrazione breve. Un lancio dura venti secondi, quindi «ancora uno» è sempre a portata di pollice.

### Direzione artistica 3D low-poly
Le scene sono modellate in Blender con poligoni sfaccettati a flat shading e senza texture, solo colori pieni per faccia, poi renderizzate in sprite e strisce di sfondo per il canvas 360×640. La telecamera è dietro il pontile, leggermente dall'alto (circa 35°), con l'orizzonte al 30% dall'alto. Luce calda radente da sinistra (sole basso #FFC93C) e ombre lunghe viola #6C4AB6. L'acqua è un piano suddiviso con un modificatore Displace a onde lente, e il riflesso del sole è una striscia di triangoli #FFF4E0.

### Modelli 3D

- **Sasso piatto (4 varianti)**: Ellissoide schiacciato di 1 × 0,7 × 0,18 unità, 24 facce, con bordo smussato (Bevel con 1 segmento). Varianti: liscio grigio #8C8C99 con una venatura chiara #C9C9D3, a cuore (pianta a cuore) corallo #FF6F59, a stella (5 punte arrotondate) turchese #2EC4B6, dorato #FFC93C con riflesso #FFF4E0. Pose: in mano a riposo (inclinato di 10°), in volo con rotazione sul proprio asse (8 fotogrammi), all'impatto con l'acqua inclinato di 20° e uno schizzo sotto.
- **Anatra e barchetta di carta**: Anatra: corpo a goccia di 1 × 0,6 × 0,6, testa a sfera di 0,35 su un collo corto, becco a cuneo arancio #FF9F1C, piume bianche #FFF4E0, testa verde salvia #7BC67E, occhi a punto #2B2D42. Pose: galleggia (oscillazione di ±5° in 16 fotogrammi), starnazza con le ali aperte a 60° quando viene colpita, si tuffa con la coda in su. Barchetta: origami a 12 facce, lunga 1,2 e alta 0,5, carta #FFF4E0 con le pieghe in ombra #E8D8BC e una bandierina corallo #FF6F59. Pose: dondola, si inclina di 15° quando il sasso le passa sopra.
- **Ninfea, anello d'acqua e pesce**: Ninfea: disco verde salvia #7BC67E di diametro 1,4 con uno spicchio tagliato e un fiore a 6 petali rosa #FFB5C2 con il centro #FFC93C; si abbassa di 0,1 e rimbalza quando viene toccata. Anello: toro di 1,2 di diametro e sezione 0,08, schiuma #FFF4E0 semitrasparente, che pulsa in scala da 1 a 1,1. Pesce saltatore: fuso di 0,8 a 8 facce, dorso #1F3A5F e ventre #2EC4B6, coda a V; arco di salto in 12 fotogrammi.
- **Ambiente del lago**: Pontile: 6 assi di legno #B07A4A di 0,3 × 3, con 4 pali più scuri #7A5230 e una corda arrotolata. Riva con ciuffi di canne (coni sottili #7BC67E e #4E8F55), colline a 3 strati (sfumature #6C4AB6, #8E6CC9 e #B49BE0, in silhouette dietro), qualche pino conico #1F3A5F. Acqua: piano 40 × 80 suddiviso, da #2EC4B6 vicino a #1F3A5F lontano. Cielo: gradiente a bande #FFC93C → #FF6F59 → #6C4AB6 e sole a 12 lati #FFF4E0. Variante lava: acqua #FF6F59/#FFC93C e colline #2B2D42.

**Palette**: Palette comune «Tramonto low-poly»: crema #FFF4E0, corallo #FF6F59, giallo sole #FFC93C, verde salvia #7BC67E, turchese #2EC4B6, blu notte #1F3A5F, viola tramonto #6C4AB6, legno #B07A4A, grigio pietra #8C8C99, ombra #2B2D42. Per questo gioco: acqua #2EC4B6 che sfuma in #1F3A5F al largo, cielo da #FFC93C a #FF6F59 a #6C4AB6, sasso #8C8C99, accenti «Perfetto!» in #FFF4E0.

## Polpo Ventosa

**✅ È diventato un gioco:** [games/polpo-ventosa](games/polpo-ventosa/) (scheda Telefonino della Sala Giochi).

**Genere**: Scalata verticale a ritmo con fisica gommosa · **id**: `polpo-ventosa` · **modelli**: [modelli-3d/polpo-ventosa](modelli-3d/polpo-ventosa/)

![Scena di Polpo Ventosa](modelli-3d/polpo-ventosa/scena.png)

### Gancio
Otto, un polpo rosa-corallo, è scappato dalla vasca dell'acquario civico e vuole vedere il mare dal tetto. Sale sul vetro, poi sulle piastrelle, poi sui mattoni, una ventosa alla volta: sinistra, destra, sinistra, destra. Il corpo molle dondola e si allunga, e se sbagli il ritmo perde la presa e scivola giù con un *squish* comico.

Rispetto a «Scalagrattacieli», che è un'arrampicata di posizione fra le finestre, qui conta il **ritmo alternato** e la **fisica a molla**: ogni presa è una piccola scommessa sull'oscillazione del corpo.

### Come si gioca (verticale, un pollice)
- **Tocco a sinistra / a destra** (metà dello schermo): il tentacolo di quel lato si attacca un gradino più in alto e il polpo sale. Bisogna alternare: due tocchi di fila dallo stesso lato fanno perdere la presa a metà, e il polpo scivola giù di 2 gradini.
- **Tieni premuto**: il tentacolo si allunga, e quando lo lasci il polpo fa un **balzo** di 3 gradini, utile per saltare un ostacolo. Più tieni premuto, più il corpo ondeggia, e se esageri il tentacolo «schiocca» e il polpo resta appeso a uno solo.
- **Inchiostro**: lo scorrimento verso il basso spruzza una nuvola d'inchiostro che ferma per 2 secondi la spugna del custode o un gabbiano (una carica ogni 150 cm).
- Gli ostacoli si annunciano con un'ombra mezzo secondo prima, così c'è sempre tempo di reagire.

### Ciclo di una partita (1-2 minuti)
Si sale finché c'è **fiato**: una barra d'acqua sulla pelle che cala col tempo e si ricarica con le gocce, gli spruzzi degli ugelli presi di proposito e le pozzanghere sui davanzali. Tre scivolate gravi, o la barra vuota, e Otto si siede sconsolato sul pavimento: game over. Ogni 5 metri cambia zona.

### Ostacoli e raccolte
- **Spugna del custode** su un'asta: scorre in orizzontale; se ti tocca, scivoli.
- **Getto d'acqua**: spinge il polpo di lato ma gli ricarica il fiato, quindi è un rischio che conviene correre.
- **Cartello «Vietato toccare»**: occupa una colonna, bisogna aggirarlo col balzo.
- **Gabbiano** (sul tetto): si tuffa in picchiata seguendo un'ombra.
- **Conchiglie** (100 punti), **stelle marine** (500) e **perla** (5.000, rara, sul lato rischioso).

### Punteggio
- 10 punti per centimetro salito (l'altezza si vede su un righello laterale con la tacca del record).
- Bonus **Ritmo**: dopo 20 prese alternate senza errori il moltiplicatore passa a ×2, e dopo 50 a ×3.
- Conchiglie, stelle e perle si sommano al punteggio.
- Record in `polpo-best-<difficoltà>`.

### Difficoltà
- **Facile**: il fiato cala piano, due tocchi dallo stesso lato fanno solo traballare (1 avviso prima di scivolare), pochi ostacoli.
- **Normale**: le regole viste sopra, con la spugna e i getti a ritmo fisso.
- **Difficile**: le pareti oscillano (vento sul tetto), gli ostacoli si combinano, la scivolata fa perdere 4 gradini e il fiato cala del doppio sotto il sole del tetto.

### Progressione e imprese
Cinque zone: vetro dell'acquario, piastrelle dei bagni, mattoni della facciata, grondaia e tetto con l'antenna, cielo con i gabbiani fino alla banderuola. Con le conchiglie si sbloccano le pelli: a pois, a righe, fluorescente al buio, mimetica a piastrelle, polpo dorato.

Imprese possibili: «Vista mare» (raggiungere il tetto), «Cinquanta a tempo» (50 prese alternate senza errori), «Perla rara», «Inchiostro di precisione» (fermare 3 gabbiani), «Senza scivolare» (5 metri senza errori).

### Perché diverte
Il ritmo sinistra-destra si capisce in tre secondi e porta in uno stato di «flusso», mentre la fisica gommosa rende ogni balzo imprevedibile quel tanto che basta. Le cadute sono buffe, mai punitive: il polpo si spalma sul vetro e fa una faccia offesa. Il righello con la tacca del record fa dire sempre «ancora un metro».

### Direzione artistica 3D low-poly
Il polpo è modellato e riggato in Blender (armatura con catene di 4 ossa per tentacolo e shape key per schiacciarsi e allungarsi), poi renderizzato in sprite con 8 pose per lato. Pareti modulari alte 640 px che si ripetono in verticale. Camera frontale ortografica, luce morbida dall'alto a destra e un rim light turchese sul polpo per staccarlo dallo sfondo. Facce piatte, colori pieni, occhi molto grandi con due riflessi bianchi.

### Modelli 3D

- **Otto il polpo**: Testa-mantello a goccia rovesciata, larga 1 e alta 1,3 (circa 60% dell'altezza totale), 32 facce, corallo #FF6F59 con le macchioline #E0503C. Otto tentacoli conici lunghi 1,1 (base 0,18, punta 0,04), con due anelli di ventose #FFB5A0 sul lato interno; per il gioco ne servono 2 «attivi» davanti, gli altri 6 dietro in ombra #C9503C. Occhi: sfere di 0,28 bianche #FFF4E0 con pupille #2B2D42 e 2 riflessi. Pose: presa alternata sx/dx (corpo inclinato di ±15°, il tentacolo attivo allungato del 140%), balzo (corpo stirato in verticale al 130%, tentacoli raccolti), scivolata (spalmato al 70% in altezza, occhi a X), sbuffo d'inchiostro (guance gonfie), seduto offeso.
- **Ostacoli**: Spugna del custode: parallelepipedo morbido di 0,8 × 0,5 × 0,3 giallo sole #FFC93C, con i fori a esagono #E0A82C, su un'asta di metallo #8C8C99 lunga 2; posa: scorre e strizza con una goccia. Ugello: cilindro di 0,3 con la flangia #8C8C99 e il getto fatto da 5 coni d'acqua #2EC4B6 al 60%. Cartello «Vietato toccare»: rettangolo di 0,9 × 0,6 crema #FFF4E0 con il bordo corallo #FF6F59 e una mano barrata #2B2D42. Gabbiano: corpo a fuso di 0,9 bianco #FFF4E0, ali #8C8C99 con le punte #2B2D42 e becco #FFC93C; pose: planata, picchiata con le ali a freccia, scappa via spennacchiato.
- **Oggetti da raccogliere**: Conchiglia a ventaglio di 0,3 con 7 coste, crema #FFF4E0 sfumata corallo #FFB5A0. Stella marina a 5 punte arrotondate, spessa 0,08, giallo sole #FFC93C con i puntini #FF9F1C. Perla: sfera a 20 facce di 0,2 #FFF4E0 con un riflesso rosa #FFB5C2, dentro una conchiglia aperta viola #6C4AB6. Goccia di fiato: goccia low-poly di 0,25, turchese #2EC4B6. Tutti ruotano lentamente sul proprio asse (24 fotogrammi).
- **Pareti modulari**: Moduli di 9 × 16 unità che si ripetono in verticale: 1) vetro dell'acquario #2EC4B6 al 40% con le bolle e le alghe #7BC67E dietro, cornice #1F3A5F; 2) piastrelle quadrate 1 × 1 #FFF4E0 con le fughe #C9C9D3 e qualche piastrella decorata turchese; 3) mattoni 1 × 0,5 #B07A4A e #9A6A40 con un davanzale e un vaso di gerani #FF6F59; 4) grondaia #8C8C99 con le tegole #FF6F59; 5) tetto con l'antenna, la banderuola a pesce e il cielo al tramonto #FFC93C → #6C4AB6.

**Palette**: Palette comune «Tramonto low-poly» (crema #FFF4E0, corallo #FF6F59, giallo sole #FFC93C, verde salvia #7BC67E, turchese #2EC4B6, blu notte #1F3A5F, viola tramonto #6C4AB6, legno #B07A4A, grigio pietra #8C8C99, ombra #2B2D42). Per questo gioco: polpo corallo #FF6F59 con le ventose #FFB5A0, vetro dell'acquario #2EC4B6 al 40%, piastrelle #FFF4E0 con le fughe #C9C9D3, ostacoli giallo sole #FFC93C per farli leggere subito.

## Svita e Smonta

**✅ È diventato un gioco:** [games/svita-e-smonta](games/svita-e-smonta/) (scheda Telefonino della Sala Giochi).

**Genere**: Puzzle di ordinamento tattile · **id**: `svita-e-smonta` · **modelli**: [modelli-3d/svita-e-smonta](modelli-3d/svita-e-smonta/)

![Scena di Svita e Smonta](modelli-3d/svita-e-smonta/scena.png)

### Gancio
Sul banco del falegname arrivano giocattoli di legno da smontare: una casetta per uccelli, un orologio a cucù, un trenino, un mulino. Sono fatti di assi colorate tenute insieme da viti dalla testa colorata. Tocchi una vite: gira con un *cric-cric*, vola nella scatoletta di latta del suo colore e, quando un'asse non ha più viti, cade giù dondolando. Le scatolette però hanno solo tre posti e il cassetto di riserva è piccolo: se sviti nell'ordine sbagliato ti blocchi.

Non ci sono doppioni: la raccolta ha puzzle di ingranaggi, casse e frittelle, ma nessun gioco di smontaggio per colori.

### Come si gioca (verticale, un pollice)
- **Tocco su una vite**: la vite si svita (0,4 s) e vola nella scatoletta del suo colore, se ce n'è una aperta in fondo allo schermo, altrimenti nel **cassetto di riserva** (5 posti).
- Una vite **coperta** da un'asse sopra non si può toccare: è in grigio, e si libera quando l'asse cade.
- **Scorrimento orizzontale** sull'oggetto: lo fa girare di 90° per vedere le viti nascoste sui fianchi e sul retro.
- Quando una scatoletta è piena (3 viti) si chiude con un *clac* e ne arriva una nuova, di un colore indicato in anticipo dalla piccola coda a destra. Le viti del cassetto del colore giusto ci saltano dentro da sole.
- **Aiuti** (si guadagnano con le stelle): «+1 posto» nel cassetto, «Martelletto» per far cadere un'asse a scelta.

### Ciclo di una partita (2-3 minuti)
Una partita è una **corsa contro l'orologio da comodino**: 3 minuti per smontare più giocattoli possibile, uno dopo l'altro. Se il cassetto si riempie e nessuna vite può andare da nessuna parte, il giocattolo è «incastrato»: perdi 20 secondi e passi al successivo. Quando scade il tempo, il banco mostra il mucchio di assi e il punteggio.

### Punteggio
- 10 punti per ogni vite e 50 per ogni scatoletta chiusa.
- 300 punti per un giocattolo smontato del tutto, +200 se non hai mai usato il cassetto (**stella**).
- **Serie**: viti tolte di seguito entro 1 secondo l'una dall'altra danno un moltiplicatore crescente (×1,5, ×2, ×3), con il *cric* che sale di tono.
- Record in `svita-best-<difficoltà>`.

### Difficoltà
- **Facile**: 4 colori, la coda mostra le prossime 3 scatolette, cassetto da 6 posti, giocattoli con 12-18 viti, 3:30 di tempo.
- **Normale**: 5 colori, coda di 2, cassetto da 5, 18-28 viti, 3:00.
- **Difficile**: 6 colori, coda di 1, cassetto da 4, 28-40 viti; ci sono **viti arrugginite** che chiedono due tocchi e **assi incernierate** che ruotando coprono altre viti.

### Progressione e imprese
I giocattoli arrivano in ordine crescente di intrico: casetta per uccelli, sgabello, trenino, orologio a cucù, mulino a vento, barca a vela, giostrina, castello. Ogni giocattolo smontato va sulla mensola della «collezione», e con le stelle si sbloccano i cacciaviti (a croce, d'oro, elettrico con il ronzio) che cambiano soltanto suono ed effetti.

Imprese possibili: «Mai il cassetto» (3 giocattoli di fila senza usarlo), «Mani veloci» (serie da 10), «Il cucù canta» (smontare l'orologio, che a fine smontaggio fa cucù), «Otto in tre minuti».

### Perché diverte
Ogni tocco dà un premio immediato: il suono della vite, l'asse che casca e rimbalza sul banco, la scatoletta che si chiude. Sotto c'è un piccolo ragionamento: quale vite libera più spazio, e quale conviene lasciare per dopo. È rilassante quanto basta, ma l'orologio aggiunge quel pizzico di fretta che fa venire voglia di rifarlo meglio.

### Direzione artistica 3D low-poly
I giocattoli sono modellati in Blender come assi separate e nominate (una mesh per asse, con le viti come istanze), così si possono esportare le posizioni delle viti in un JSON e renderizzare ogni asse in sprite da 4 angolazioni (le 4 rotazioni di 90°). Camera isometrica leggermente dall'alto (30°), luce da lampada da banco calda da sinistra, ombre morbide. Legno con le venature fatte di 2-3 strisce di facce più scure, viti metalliche con la testa smaltata lucida (un riflesso bianco).

### Modelli 3D

- **Vite colorata**: Testa a cupola schiacciata di diametro 0,4 e altezza 0,12, 16 lati, smaltata in sei colori (#FF6F59, #FFC93C, #7BC67E, #2EC4B6, #6C4AB6, #FFB5C2) con l'impronta incisa diversa per colore (croce, taglio, stella, esagono, quadro, cuore) in #2B2D42. Gambo filettato di 0,1 × 0,5 grigio #8C8C99, con 5 spire a spigolo vivo. Pose: avvitata (solo la testa a filo), mezza svitata (ruotata di 180° e sollevata di 0,2), in volo (inclinata di 30° con la scia), arrugginita (testa con macchie #B5651D).
- **Giocattoli di legno da smontare**: Casetta per uccelli: base 2 × 2, pareti di 4 assi (#E8C99A, #FFC93C, #7BC67E, #2EC4B6), tetto a due falde corallo #FF6F59, foro tondo e posatoio; 14 viti. Trenino: locomotiva di 3 × 1,2 con caldaia cilindrica blu notte #1F3A5F, cabina #FF6F59, 4 ruote #FFC93C e 2 vagoni; 22 viti. Orologio a cucù: casetta alta 2,5 con il tetto a foglie #7BC67E, quadrante #FFF4E0, pendoli a pigna #B07A4A, uccellino che esce alla fine; 30 viti. Mulino: torre ottagonale #FFF4E0 con 4 pale a griglia #B07A4A e il tetto conico viola #6C4AB6; 34 viti. Ogni asse ha spessore 0,15 e bordi smussati, ed è un oggetto separato. Pose delle assi: fissata, che dondola appesa a una vite sola (rotazione di ±20°), in caduta con un rimbalzo sul banco.
- **Scatolette di latta e cassetto di riserva**: Scatoletta: cilindro basso di diametro 0,9 e altezza 0,5, 12 lati, laccato nel colore delle viti, con un bordo arrotolato argento #C9C9D3 e 3 incavi visibili per le viti; coperchio a cerniera che si chiude con un'animazione di 6 fotogrammi e un rimbalzo. Cassetto di riserva: vassoio di legno #B07A4A di 4 × 0,8 con 5 scomparti e la maniglia d'ottone #FFC93C; gli scomparti pieni si illuminano in corallo #FF6F59 quando restano 1 o 0 posti.
- **Banco da falegname**: Piano di lavoro 9 × 6 in legno #B07A4A con le assi visibili, morsa laterale #8C8C99, segni d'usura #9A6A40 e trucioli a riccio #E8C99A sparsi. Accessori: cacciavite a croce (manico a goccia corallo #FF6F59, lunghezza 1,8), lampada da banco snodata turchese #2EC4B6 con il cono di luce calda #FFC93C al 20%, orologio da comodino tondo crema #FFF4E0 con le lancette #2B2D42 (timer), mensola sullo sfondo per i giocattoli finiti.

**Palette**: Palette comune «Tramonto low-poly» (crema #FFF4E0, corallo #FF6F59, giallo sole #FFC93C, verde salvia #7BC67E, turchese #2EC4B6, blu notte #1F3A5F, viola tramonto #6C4AB6, legno #B07A4A, grigio pietra #8C8C99, ombra #2B2D42). Per questo gioco i sei colori delle viti sono #FF6F59, #FFC93C, #7BC67E, #2EC4B6, #6C4AB6 e #FFB5C2, scelti diversi anche per forma della testa (croce, taglio, stella, esagono, quadro, cuore) per chi distingue male i colori. Assi in legno chiaro #E8C99A e banco #B07A4A.

## Il Campanaro Matto

**✅ È diventato un gioco:** [games/campanaro-matto](games/campanaro-matto/) (scheda Telefonino della Sala Giochi).

**Genere**: Musica e ritmo con anticipo · **id**: `campanaro-matto` · **modelli**: [modelli-3d/campanaro-matto](modelli-3d/campanaro-matto/)

![Scena di Il Campanaro Matto](modelli-3d/campanaro-matto/scena.png)

### Gancio
Sei Fra' Tobia, il campanaro tondo e un po' sbadato di un borgo in collina. Quattro corde, quattro campane, e in piazza la gente balla sulla tua musica. Il guaio è che le campane sono **lente**: suonano un po' dopo che hai tirato la corda (la campanella dopo un quarto di battito, il campanone dopo un battito intero). Bisogna tirare **in anticipo** e sentire il ritmo invece di inseguirlo. E i piccioni si posano sulle campane e le fanno stonare.

La raccolta ha già giochi di ritmo (tamburi, chitarra, DJ, carillon), ma in tutti si colpisce la nota quando arriva. Qui il cuore del gioco è il **ritardo diverso per ogni strumento**, che cambia del tutto la sensazione.

### Come si gioca (verticale, un pollice)
- Lo schermo mostra il campanile in sezione: le campane in alto, le quattro corde che scendono fino al pollice. Sopra ogni corda scendono le «note» (piccole campanelle d'ombra), e ognuna ha **due segni**: quello pieno dove la campana deve suonare e un segno tratteggiato più in basso, la **tacca del tiro**, dove devi tirare. All'inizio la tacca si vede bene, nei livelli alti sfuma.
- **Scorri verso il basso** su una corda per tirarla: il campanaro ci si appende e viene tirato su. Uno scorrimento lungo dà una nota **forte** (le note accentate, con il bordo dorato, la vogliono).
- **Tocco su un piccione**: vola via, ma intanto perdi il tempo di un tocco. Se lo lasci lì, la campana suona stonata (vale metà).
- **Corda doppia**: due note insieme si prendono con uno scorrimento in diagonale che tira due corde vicine.

### Ciclo di una partita (60-90 s)
Ogni brano è una melodia originale da 60-90 secondi. In basso c'è la **piazza**: con una buona serie arrivano ballerini, si accendono i festoni e alla fine parte la festa (un matrimonio con i coriandoli o la sagra con i fuochi). Troppi errori di fila fanno chiudere le finestre all'oste, e al terzo «basta!» il brano si interrompe.

### Punteggio
- *Perfetto* 100, *Buono* 50, *Stonato* 25 (campana col piccione), *Mancato* 0.
- Le note accentate prese forti valgono ×2.
- Ogni 10 *Perfetto* di fila il moltiplicatore sale di 1, fino a ×4.
- Una stella per brano se superi il 90%; il «Rintocco perfetto» è il brano senza errori.
- Record in `campanaro-best-<difficoltà>`.

### Difficoltà
- **Facile**: due campane sole (le più rapide), la tacca del tiro sempre ben visibile, finestra *Perfetto* ±80 ms, pochi piccioni.
- **Normale**: quattro campane, la tacca sfuma a metà brano, ±60 ms.
- **Difficile**: quattro campane e la tacca sparisce dopo le prime battute, ±45 ms; corde doppie frequenti, i piccioni arrivano a stormi e nel brano «Tempesta» il vento sposta le corde.

### Progressione e imprese
Sei brani da sbloccare con le stelle: Mattutino, Mercato del sabato, Sagra della castagna, Matrimonio in piazza, Tempesta sul borgo, Notte di San Lorenzo. Ogni brano aggiunge decorazioni alla piazza, che resta come una piccola collezione. Si sbloccano anche le campane speciali (di vetro, a forma di zucca) che cambiano solo il timbro.

Imprese possibili: «Rintocco perfetto», «Il campanone non perdona» (20 note di campanone *Perfetto*), «Niente piccioni» (scacciarli tutti senza perdere una nota), «Viva gli sposi» (finire il Matrimonio con la piazza piena), «Ad orecchio» (una stella in Difficile).

### Perché diverte
I primi dieci secondi sono strani e buffi, poi il cervello «scatta» e si sente di essere diventati più bravi: una soddisfazione rara nei giochi di ritmo. Il campanaro che vola appeso alla corda, la piazza che reagisce e i piccioni dispettosi danno a ogni partita un'aria da piccola commedia.

### Direzione artistica 3D low-poly
Scene costruite in Blender: il campanile in **sezione verticale** (si vedono le campane, i travi, le corde e il campanaro dentro) e la piazza vista dall'alto per la fascia in basso. Il campanaro è riggato con poche ossa e ha un'animazione elastica (squash & stretch con shape key). Luce del tardo pomeriggio che entra dalle bifore, polvere in sospensione come puntini #FFF4E0. Rendering in sprite, con le campane in 6 fotogrammi d'oscillazione ciascuna.

### Modelli 3D

- **Fra' Tobia, il campanaro**: Corpo a uovo di 1 × 1,2, saio marrone #8B5A3C con il cordone in vita crema #FFF4E0, cappuccio abbassato, testa tonda di 0,6 pelle #F2C7A0 con chierica e guance rosse #FF6F59, piedi a sandalo. Proporzioni da pupazzo: testa grande quasi metà del corpo, braccia corte. Pose: pronto con le mani sulla corda; tirata (si appende, corpo stirato verticalmente al 125%); sollevato dalla corda di ritorno (gambe all'aria, schiacciato all'85%); scaccia il piccione agitando il braccio; esultanza con le braccia al cielo; sconsolato con la mano sulla fronte.
- **Quattro campane di bronzo**: Profilo classico a tulipano ricavato con Screw da una curva, 24 lati. Misure: campanella alta 0,6, mezzana 0,9, grande 1,2, campanone 1,6. Bronzo #C98A3A con un bordo più chiaro #FFC93C, interno scuro #5A3A1A, batacchio a goccia #8C8C99, giogo di legno #B07A4A su perni. Una fascia colorata alla base indica la corda: corallo #FF6F59, giallo #FFC93C, turchese #2EC4B6 e viola #6C4AB6. Pose: ferma, oscillazione a ±35° in 6 fotogrammi, stonata (inclinata con un piccione sopra e le onde sonore storte).
- **Piccione**: Corpo a goccia di 0,5 grigio-viola #8C8C99 con il collo iridescente #7BC67E/#6C4AB6, ali a 3 facce per lato più scure #6E6E80, zampe e becco corallo #FF6F59, occhio arancio #FF9F1C. Pose: atterraggio con le ali aperte, appollaiato che tuba (testa avanti e indietro), frullo di decollo con le ali a V e una piuma #C9C9D3 che cade, offeso col petto in fuori.
- **Campanile in sezione e piazza del borgo**: Campanile: torre alta 16 e larga 9 in pietra #D8C8B0 con i conci a facce irregolari e l'ombra #8C8C99, 2 bifore ad arco con il cielo #FFC93C → #FF6F59, travi #B07A4A, corde di canapa #E8C99A con le maniglie colorate. Piazza (fascia in basso, vista dall'alto a 60°): case pastello a 2-3 piani (#FFB5C2, #FFC93C, #7BC67E, #FFF4E0) con tetti #FF6F59, fontana tonda #8C8C99, festoni di bandierine triangolari, ballerini a forma di pedina (cilindro più sfera di 0,4, nei colori della palette) che saltellano a tempo, finestra dell'oste con le persiane verdi #4E8F55 che si chiudono.

**Palette**: Palette comune «Tramonto low-poly» (crema #FFF4E0, corallo #FF6F59, giallo sole #FFC93C, verde salvia #7BC67E, turchese #2EC4B6, blu notte #1F3A5F, viola tramonto #6C4AB6, legno #B07A4A, grigio pietra #8C8C99, ombra #2B2D42). Per questo gioco: bronzo delle campane #C98A3A con i riflessi #FFC93C, pietra del campanile #D8C8B0 con l'ombra #8C8C99, corde in canapa #E8C99A con le maniglie colorate (corallo, giallo, turchese, viola) che corrispondono alle quattro campane.

## Rodeo dei Carrelli

**✅ È diventato un gioco:** [games/rodeo-dei-carrelli](games/rodeo-dei-carrelli/) (scheda Telefonino della Sala Giochi).

**Genere**: Corsa in discesa con lista della spesa · **id**: `rodeo-dei-carrelli` · **modelli**: [modelli-3d/rodeo-dei-carrelli](modelli-3d/rodeo-dei-carrelli/)

![Scena di Rodeo dei Carrelli](modelli-3d/rodeo-dei-carrelli/scena.png)

### Gancio
Ogni sabato a Borgo Sghembo si fa una gara proibita: si scende per le vie del mercato in piedi su un carrello della spesa. La strada scende da sola e tu ti pieghi per sterzare, mentre dalle bancarelle volano angurie, baguette e forme di formaggio da prendere al volo. Vince chi arriva al gong in fondo con la **lista della spesa più completa**: quello che non è in lista appesantisce il carrello e lo rallenta.

La raccolta ha discese in bob e in canoa, ma nessuna corsa di raccolta a lista: qui conta più **che cosa** prendi, e in che ordine, che la sola velocità.

### Come si gioca (verticale, un pollice)
- La strada scende verso **l'alto** dello schermo (il carrello sta nel terzo basso) e si vede bene che cosa arriva.
- **Tieni il dito e spostalo** a destra o a sinistra: il pilota si piega e il carrello sterza. Più ti pieghi, più la curva è stretta, ma oltre il segno rosso il carrello va su due ruote: per 1 secondo prendi i prodotti a mezz'aria (bonus), poi si ribalta se non raddrizzi.
- **Scorri verso l'alto**: saltello per scavalcare tombini, gradini e cassette.
- **Doppio tocco**: freno a mano con derapata per le curve a gomito (scintille e fumo).
- I prodotti **lanciati** dai banchi fanno un arco con l'ombra a terra che indica dove atterrano: ci si mette sotto e li si prende.

### Ciclo di una partita (60-90 s)
Prima della partenza compare la **lista**: 5 prodotti (per esempio 2 angurie, 1 baguette, 1 forma di formaggio, 6 uova). Poi parte la discesa a percorso infinito, a blocchi, con il gong a una distanza fissa (90 secondi a ritmo medio). I prodotti fuori lista si possono prendere, valgono pochi punti ma pesano. Le **uova** si rompono negli urti. Arrivati al gong si vede lo scontrino con il conto della spesa.

Il ribaltone non ferma la partita: la spesa vola per strada (se ne recupera qualcosa raccogliendola), si riparte da fermi e si perdono 3 secondi.

### Punteggio
- Prodotto in lista: 100 punti; lista completa al gong: +1000.
- Prodotto fuori lista: 20 punti, ma −2% di velocità.
- Presa su due ruote: ×2 su quel prodotto.
- Tempo: 10 punti per ogni decimo di secondo di anticipo sul tempo di riferimento.
- Uova intere: 30 l'una; frittata (uova rotte): −50 e una macchia gialla sullo scontrino.
- Vigile superato senza toccarlo: +50 (se lo tocchi, fischio e 2 secondi di stop).
- Record in `rodeo-best-<difficoltà>`.

### Difficoltà
- **Facile**: lista da 3 prodotti, strada larga, il ribaltone scatta tardi, le ombre dei lanci compaiono presto.
- **Normale**: lista da 5 prodotti, curve a gomito, vigili, uova in lista una volta su due.
- **Difficile**: lista da 7 prodotti, alcuni solo su un lato della via (bisogna scegliere), lastricato bagnato che fa scivolare, piccioni che si alzano davanti, tempo di riferimento stretto.

### Progressione e imprese
Tre itinerari si sbloccano con le monete: Via del Mercato (larga), Porto (moli, casse di pesce, gabbiani che rubano la baguette) e Scalinata del Duomo (gradoni da saltare a raffica). Si comprano carrelli diversi: da bambini (agile ma piccolo), da ingrosso (lento, contiene tanto), con la ruota storta (tira a destra, dà più monete), d'oro. In più cappelli e sciarpe per il pilota.

Imprese possibili: «Spesa perfetta» (lista completa senza niente fuori lista), «Anguria acrobatica» (anguria presa su due ruote), «Neanche un uovo rotto», «Il vigile non mi ha visto», «Scalinata senza ribaltoni».

### Perché diverte
Unisce l'adrenalina della discesa a una piccola scelta continua: la via veloce o la bancarella giusta? Le prese al volo in bilico su due ruote danno grande soddisfazione, e i ribaltoni con angurie e pagnotte che rotolano per strada fanno ridere, non arrabbiare. La lista nuova a ogni discesa rende ogni partita diversa.

### Direzione artistica 3D low-poly
Via modulare costruita in Blender a blocchi da 9 × 16 unità (rettilineo, curva, gomito, scalinata, incrocio) con le case colorate ai lati e le bancarelle con i tendoni a strisce. Camera dall'alto a 55°, inclinata in avanti, quasi «a volo di piccione». Luce di mattina tersa, ombre corte e nette verso destra. Il carrello e il pilota sono renderizzati in 5 inclinazioni (da −2 a +2) più il salto e il ribaltone. Tutto a flat shading, con colori saturi e un contorno scuro sottile (Solidify con normali invertite) per la leggibilità sul telefono.

### Modelli 3D

- **Carrello con il pilota**: Carrello: cesto a tronco di piramide di 1 × 1,4 × 0,8 fatto di una griglia di barre (wireframe del cubo) grigio metallo #C9C9D3, maniglia corallo #FF6F59, 4 ruotine nere #2B2D42 con il mozzo #FFC93C, sedile dei bambini ribaltabile. Pilota in piedi sul telaio posteriore, alto 1,6: casco a scodella giallo sole #FFC93C, occhialoni turchesi #2EC4B6, sciarpa lunga corallo #FF6F59 che sventola (3 segmenti), maglia a righe blu notte #1F3A5F e crema #FFF4E0. Pose: dritto, piegato a sinistra e a destra (−20° e −40°, +20° e +40°), su due ruote (carrello inclinato di 25°, braccio teso per prendere), salto (ginocchia raccolte, ruote staccate di 0,4), ribaltone (carrello di lato, pilota a stella).
- **Prodotti da raccogliere**: Grandi e riconoscibili (circa 0,5-0,7 unità), con un contorno scuro: anguria ovale a 12 facce con le strisce #4E8F55/#7BC67E (spaccata mostra la polpa #FF6F59 e i semi #2B2D42); baguette a fuso di 0,9 #D89A50 con 3 tagli #F2D2A0; forma di formaggio a cilindro schiacciato #FFC93C con la crosta #E0A82C e uno spicchio mancante; ananas a uovo #FFC93C a rombi con il ciuffo #7BC67E; cartone di 6 uova #FFF4E0 nella vaschetta #C9B8A0 (posa «rotte» con il tuorlo #FFC93C). Pose: in volo che ruota, appena preso (scala da 1,2 a 1 con un rimbalzo), sparso a terra dopo il ribaltone.
- **Ostacoli e personaggi di strada**: Tombino: disco di 0,8 #8C8C99 con una griglia a croce #6E6E80, leggermente rialzato. Gradino: blocco di pietra #C9B8A0 alto 0,25 su tutta la larghezza. Cassetta di frutta: legno #B07A4A di 0,7 × 0,5 con le arance #FF9F1C. Vigile: omino a pedina alto 1,5, divisa blu notte #1F3A5F, casco bianco #FFF4E0, guanti bianchi, fischietto #FFC93C; pose: braccio teso «alt», fischia gonfiando le guance, salta di lato spaventato. Piccioni (come quelli del borgo: #8C8C99, collo #6C4AB6/#7BC67E) che si alzano in volo a stormo.
- **Via del mercato modulare**: Blocchi di 9 × 16 unità: lastricato a pietre irregolari #C9B8A0 con le fughe #8C8C99 e il marciapiede #D8C8B0; case a 2-4 piani ai lati, con le facciate #FFB5C2, #FFC93C, #7BC67E, #FFF4E0 e #2EC4B6, tetti a coppi #FF6F59, persiane verdi #4E8F55 e panni stesi. Bancarelle: banco di legno #B07A4A con il tendone a strisce (corallo #FF6F59 e crema #FFF4E0, oppure turchese #2EC4B6 e crema) e il venditore che lancia, con il braccio in 3 pose. Moduli: rettilineo, curva a S, gomito a 90°, scalinata del duomo (gradoni #D8C8B0), molo del porto (assi #B07A4A, acqua #2EC4B6), arrivo con lo striscione a scacchi e il gong d'ottone #FFC93C.

**Palette**: Palette comune «Tramonto low-poly» (crema #FFF4E0, corallo #FF6F59, giallo sole #FFC93C, verde salvia #7BC67E, turchese #2EC4B6, blu notte #1F3A5F, viola tramonto #6C4AB6, legno #B07A4A, grigio pietra #8C8C99, ombra #2B2D42). Per questo gioco: lastricato #C9B8A0 con le fughe #8C8C99, tendoni a strisce corallo/crema e turchese/crema, carrello metallico #C9C9D3 con il manico rosso #FF6F59; i prodotti hanno colori saturi propri (anguria #4E8F55/#FF6F59, formaggio #FFC93C, baguette #D89A50) per leggersi a colpo d'occhio.
