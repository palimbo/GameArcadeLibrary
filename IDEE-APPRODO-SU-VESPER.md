# Idee da fare per Approdo su Vesper

Le idee per far crescere [Approdo su Vesper](games/approdo-su-vesper/), nell'ordine in cui farle. Quando un'idea è fatta, si sposta in «Fatte» in fondo.

## In ordine

1. **Cristalli da spendere.** Nelle partite simulate si arriva all'era Maestra con circa 1.200 cristalli avanzati (più della metà dagli incarichi di ORA): serve qualcosa su cui spenderli, o incarichi che ne diano meno.

## Senza priorità

- Per ora niente: le idee senza priorità sono state fatte.

## Proposte nuove (dicembre 2026)

### A. Grafica

Il motore è WebGL scritto a mano.

Tutti i passi proposti sono fatti (vedi «Fatte»), compreso il ciclo giorno e notte del pianeta aperto.

### B. Vesper aperto: esplorazione, minerali e base

L'idea: si atterra su Vesper e il pianeta si gira liberamente; le missioni di oggi restano, come luoghi sulla mappa.

1. **Il pianeta.** Una mappa grande (circa 16 volte una zona di oggi), fatta di biomi che sfumano l'uno nell'altro: piane di cristallo, giungla di funghi, ghiacciai con le grotte, altopiano delle rovine, crateri vulcanici. Il terreno si carica a pezzi attorno all'astronauta, con montagne lontane sempre visibili. Ciclo giorno e notte: di notte più creature, e la giungla si accende.
2. **Le missioni restano.** Le cinque zone di oggi diventano siti segnati sulla bussola: ci si entra e si gioca la missione com'è ora (pezzi della navetta, piloni, drone, enigma, Madre dello Sciame). Fuori, nel mondo aperto, ci sono sciami vaganti, nidi da ripulire e piccoli incarichi di ORA («porta 10 di rame alla base», «ripara il faro della cresta»).
3. **Minerali.** Vene nella roccia e cristalli da estrarre con un raggio minerario (un secondo modo del blaster): ferrite, rame, quarzo di Vesper, ghiaccio (acqua), titanio raro, ambra dello sciame (dai nidi). Ogni bioma ha i suoi; le vene si riformano col tempo; lo zaino ha una capienza che si può ampliare.
4. **La base.** Il cuore è la navetta precipitata. Dal menu di costruzione si mettono oggetti su una griglia, con un'anteprima trasparente prima di posarli: pavimenti, muri, porte, lampioni, pannelli solari e generatore, deposito, raffineria (minerale grezzo → lingotti), banco di lavoro (sblocca nuovi oggetti), estrattore automatico da posare su una vena, serra (ossigeno e salute), torretta difensiva, radar che mostra le vene vicine, faro di teletrasporto per tornare in fretta, oggetti d'arredo.
5. **Perché costruire.** Gli oggetti costruiti aiutano anche nelle missioni (potenziamenti migliori, più granate, scudo); ogni tanto lo sciame attacca la base e le torrette la difendono; l'ossigeno (idea già in elenco) si ricarica alla base e alla serra.
6. **Punti e record.** I punti continuano a contare come oggi (nemici, cristalli, missioni) più quelli per minerali raccolti e oggetti costruiti, con un record per ogni difficoltà. Mondo e base si salvano da soli.
7. **Modelli in Blender.** Vene di minerale, raggio minerario, tutti i pezzi della base e i nuovi animali del mondo aperto si fanno in Blender con script in `tools/vesper-modelli/`, come gli altri.

Tutti i punti sono fatti (vedi «Fatte»).

Ordine seguito: dopo la grafica, il pianeta aperto con le missioni come siti (B1–B2), poi minerali (B3), poi la base con i primi oggetti (B4), infine attacchi alla base, ossigeno e teletrasporto (B5). 

### C. Altri pianeti

L'utente li vuole tutti, in questo ordine. Ognuno è un mondo nuovo con ambiente, pericoli, obiettivo e creature suoi; si raggiunge con la navetta dopo il pianeta precedente e si può scegliere anche dal menu iniziale.

1. **Nerea, il pianeta delle maree** (pull request 17). Isole su un mare luminoso: la marea sale e scende e copre i banchi di sabbia fra le isole; conchiglie giganti che si aprono solo con la bassa marea; granchi corazzati, anguille che saltano fuori dall'acqua e meduse elettriche; un leviatano delle maree come boss.
2. **Brontea, il pianeta delle tempeste** (pull request 17). Altopiani di metallo sotto fulmini continui: i punti dove sta per cadere un fulmine si illuminano, ci sono ripari da raggiungere e parafulmini da accendere; creature elettriche; un boss fatto di nuvole.
3. **Limora, il pianeta delle paludi** (pull request 19). Paludi di spore e gas velenosi: la maschera si consuma e va ricaricata; piante carnivore, rospi che sputano; un boss che vive nel fango.
4. **Zefira, il pianeta dei venti** (pull request 19). Isole che galleggiano nel cielo: bocche del vento che portano da un'isola all'altra, il vuoto sotto i piedi, raffiche che spingono verso il bordo, ancore del cielo da riaccendere; razze del cielo e soffioni; la Velàra, una manta gigante, come boss.

Da fare dopo, scelti dall'utente:

5. **Arenia, il deserto delle dune** (fatto). Dune che si spostano col vento, tempeste di sabbia che nascondono la strada, il caldo che si accumula di giorno e si smaltisce all'ombra; vermi che nuotano nella sabbia, scorpioni delle dune, specchi solari da dissotterrare; il Divoradune, un verme gigante, come boss; il campo con la tenda d'ombra e lo specchio solare.
6. **Ialina, il pianeta di cristallo** (fatto). Caverne e foreste di cristallo che rimandano i raggi: si spara ai cristalli per deviare la luce e aprire le porte; creature di vetro che si scheggiano.

### D. L'accampamento

L'utente ha scelto questo ordine (dicembre 2026).

1. **Nuove costruzioni su Vesper** (fatte, vedi «Fatte»). Batteria che tiene l'energia per la notte, stalla dove vivono i brucatori, officina che monta sulla navetta i pezzi recuperati, torretta a gelo, torretta laser, trappola elettrica; poi garage con un piccolo rover per girare il pianeta.
2. **Un accampamento su ogni pianeta** (fatto per Nerea, Brontea, Limora e Zefira, vedi «Fatte»; i pianeti nuovi avranno il loro quando arriveranno). Su Nerea, Brontea, Limora e Zefira si posa un campo con costruzioni adatte al posto: palafitte che restano asciutte con l'alta marea su Nerea, parafulmini che danno energia su Brontea, filtri dell'aria che ricaricano la maschera su Limora, ancore che tengono ferma la base al vento su Zefira. Ogni pianeta nuovo (dune, cristallo) avrà il suo.
3. **Una base che cresce** (fatta, vedi «Fatte»). Livelli per ogni oggetto (torretta II, generatore II), un secondo piano con scale e tetti, e un punteggio di comodità della base che dà dei bonus.
4. **Più arredo** (fatto, vedi «Fatte»). Trofei dei boss da appendere, tappeti, lampade, quadri dei pianeti e un'antenna per parlare con ORA.

### E. Le ere e i veicoli (proposte di dicembre 2026, ordine da scegliere)

1. **Le ere della base** (fatte, vedi «Fatte»). Cinque ere: Primordiale, Avamposto, Colonia, Città, Maestra. Si sale con dei requisiti (comodità, macchine, missioni fatte); ogni era alza il livello massimo delle macchine (fino al V), sblocca pezzi nuovi e cambia l'aspetto della base (dal metallo grezzo alle cupole luminose). Gli attacchi dello sciame crescono con l'era. Gli effetti delle macchine vanno in una tabella per livello.
2. **Il rover che migliora** (fatto, vedi «Fatte»). Al garage: motore, gomme da terreno, corazza, faro, torretta montata e il NOS, una barra che si ricarica guidando e dà una spinta forte (traversate e sciame investito). Le migliorie si legano alle ere.
3. **Il codice** (fatto, vedi «Fatte»). Il gioco in file separati sotto `src/`, uniti da uno script nell'unico `index.html`; le prove nel browser (scala, rover, campi, miglioramenti) salvate in uno script da lanciare prima di ogni pull request.
4. **Altro per il gioco.** Un diario della base che dice cosa si sblocca dopo (fatto, vedi «Fatte»); costi bilanciati con partite simulate (fatto, vedi «Fatte»); eventi sul pianeta aperto (fatti, vedi «Fatte»).

### F. La storia (proposte di dicembre 2026)

1. **Missioni secondarie legate alla storia** (fatte, vedi «Fatte»).
2. **Personaggi da incontrare** (fatti, vedi «Fatte»). Superstiti da salvare (l'equipaggio del Pellicano), che poi vivono alla base e affidano altre missioni.
3. **Motivi per tornare sui pianeti** (fatti, vedi «Fatte»). Dopo il boss si aprono una zona segreta e una versione più forte del boss.
4. **Un finale comune** (fatto, vedi «Fatte»).

## Fatte

- Il finale comune (F4), Astrea, il faro delle stelle: battuti i boss dei sette pianeti, il menu del viaggio apre «La rotta delle stelle». Le boe del Pellicano portavano tutte qui: sulla Piana delle Lenti c'è la scialuppa del Pellicano, col registro del capitano Dario Conti, e sette pozzi di luce, uno per pianeta, ognuno sorvegliato dagli echi delle creature del suo mondo; accesi tutti, si sale sulla Cima del Faro contro il Cuore del Faro: sette lenti che girano attorno al nucleo e sparano raggi che le colonne fermano, poi colonne di luce dal cielo, poi il nucleo che si stanca e si apre. Vinto, l'equipaggio della scialuppa (il capitano Dario, Livia, Irene e Nico) torna su Vesper e vive alla base con Mira, Bruno e Tea; epilogo «Tutti a casa», trofei per la bacheca, 150 cristalli e impresa *La rotta delle stelle*. Codice in `js/30d-faro.js` e in fondo a `js/09-zone.js`.
- Le zone segrete (F3), i motivi per tornare sui pianeti: battuto il boss di un pianeta, il menu del viaggio apre la sua zona segreta, fatta dalla tana del boss a un'ora più buia con due grotte accanto all'approdo (guardiani, cristalli, due segreti e una cassa) e poi il boss più forte: la Madre Antica, il Leviatano Abissale, il Nembo Nero, il Gorgo Antico, la Velàra della Tempesta, il Divoradune Nero e il Colosso d'Ombra. Guardiani e boss hanno 1,6 volte la salute e 1,3 volte i danni della difficoltà scelta, i boss vanno il 18% più svelti; la prima vittoria dà punti, 60 cristalli e un trofeo per la bacheca, e si torna su Vesper. Dalla navetta della zona segreta si può sempre ripartire. Imprese *Eco nel buio* e *Sette echi*. Tabella in fondo a `js/09-zone.js`.
- Il viaggio fra i pianeti: dopo Vesper la navetta del pianeta aperto, e quella della prima zona di ogni altro pianeta, apre il menu del viaggio («Navetta: viaggio»): si torna su Vesper, con la base, i superstiti e la bacheca, o si va su un pianeta già raggiunto. Finito Ialina il salvataggio non si cancella più: torna su Vesper con tutta la base. «Scegli il mondo» e «Vai su Nerea» tengono base, campi, missioni e trofei, e una nuova avventura chiede conferma prima di cancellarli. Le riserve danno punti solo la prima volta che si batte il boss di un pianeta. Sul telefono in verticale i minerali dello zaino non coprono più bussola e obiettivo.
- I superstiti del Pellicano (F2): Mira, Bruno e Tea da svegliare e scortare alla base, dove vivono e affidano una missione ciascuno (pull request 53).
- Missioni secondarie (F1): una alla volta, segnate in verde sulla bussola, sulla minimappa e sulla mappa grande, raccontate da ORA e scritte nel diario (J; sugli altri pianeti J apre solo le missioni secondarie). Su Vesper ogni missione principale ne apre una (la sonda perduta, le spore che curano, il relitto del Pellicano, le lanterne dei custodi; le uova della Madre con tutti e quattro i pezzi); su ogni altro pianeta, dopo il primo faro della prima zona, una boa del Pellicano. I passi sono di cinque tipi (raggiungi, caccia lo sciame, prendi o accendi, raccogli, resisti mentre ORA lavora) in una tabella in `js/19b-missioni-secondarie.js`. Ogni missione dà un premio che resta (mappa intera, salute, granata, lente dei segreti, corazza, scudo, danni, maschera, scatto, caldo più lento, salute che torna da sola), 25 cristalli, punti e un trofeo per la bacheca; imprese *Amico di ORA* e *Sulle tracce del Pellicano*.
- Ialina, il pianeta di cristallo (C6): la Foresta di Cristallo (pozzi di luce e prismi da girare sparando per portare il raggio agli occhi delle porte, la risonanza dei cristalli che fa scoppiare anelli di schegge dal terreno, ragni e falene di vetro che si scheggiano a ogni colpo e si spaccano nella luce), le Caverne di Luce (al buio con la torcia, con un punto aperto nel soffitto da cui cade la luce del sole che fa il raggio per due porte, e il cristallo puro in fondo) e il Cuore della Geode col Colosso di Cristallo; la foresta, con la navetta e il campo, resta all'aperto con archi di cristallo sopra i passaggi; campo con lanterna di cristallo e smorzatore; impresa *Cuore di luce*; modelli in Blender ([`tools/vesper-modelli/cristallo.py`](tools/vesper-modelli/cristallo.py)).
- Arenia, il deserto delle dune (C5): il Mare delle Dune (caldo e ombra, giorno e notte, tempeste di sabbia che spengono la bussola, dune molli che camminano col vento, tre specchi solari da dissotterrare, vermi delle sabbie e scorpioni delle dune) e la Conca delle Ossa col Divoradune; campo con tenda d'ombra e specchio solare; impresa *Signore delle dune*; modelli in Blender ([`tools/vesper-modelli/dune.py`](tools/vesper-modelli/dune.py)).
- Santuari sparse sul pianeta aperto: sull'altopiano delle rovine tre piccoli santuari, ognuno fra le sue colonne e con un enigma breve: una tavola che ORA decifra mentre lo sciame attacca, un braciere da accendere quando la luce che gira attorno alle quattro pietre è sul segno giusto, un anello da girare sul segno di un indovinello. Sono segnati sulla bussola e sulla minimappa; ognuno dà cristalli, titanio o ambra e un trofeo per la bacheca; impresa *Pellegrino delle rovine*.
- Rovine con enigmi: dopo le luci del cortile e lo sciame del santuario, tre iscrizioni nelle stanze laterali da decifrare (ORA le legge mentre l'astronauta resta vicino), quattro bracieri col segno del Sole, dell'Onda, della Luna e dell'Occhio da accendere nell'ordine delle iscrizioni (sparando nella coppa o a mano; un errore li spegne tutti e sveglia lo sciame), e il portale del santuario con tre anelli di segni girati da tre pedane, che si apre solo con i tre segni dell'ultima iscrizione. Portale e anelli modellati in Blender; impresa *Archeologo di Vesper* (portale aperto senza sbagliare un braciere).
- Riparare la navetta: i quattro pezzi recuperati si montano sulla navetta all'officina, e nel Cratere la navetta li porta tutti al loro posto. Dopo l'ultimo boss di ogni pianeta c'è la scena del decollo in 3D: l'astronauta sale a bordo, i motori si accendono sollevando la polvere, la navetta si alza sui getti, punta il muso al cielo e sparisce in un bagliore bianco prima del saluto (un tasto, un clic o un tocco la saltano).
- Astronauta, creature, oggetti e scenografia modellati in Blender (pull request 5, 6, 7 e 8).
- Animazioni vere fatte in Blender: camminata, corsa, scatto, salto, atterraggio, colpo e morte dell'astronauta, andature e attacchi delle creature e della Madre ([`tools/vesper-modelli/animazioni.py`](tools/vesper-modelli/animazioni.py)).
- Grafica, primi passi: ombre vere del sole, bagliore con alone, alte luci morbide e colore per zona, terreno con grana, sassolini, strati nella roccia, increspature nella sabbia e ombre nelle conche (solo con WebGL2; senza, il gioco si vede come prima).
- Grafica, secondi passi: piante e funghi che ondeggiano col vento, luci della scena che respirano, ghiaccio lucido sotto la torcia, crepe di lava nel Cratere, raggi di sole, nuvole, tempeste di sabbia sulla Piana, impronte nella sabbia, bruciature delle granate, luce di contorno sui personaggi.
- Pianeta aperto (B1, B2): Vesper intero con cinque biomi, montagne e valli, giorno e notte; le missioni sono luoghi sulla mappa, da fare in ordine.
- Minerali (B3): ferrite, rame, quarzo, ghiaccio, titanio e ambra, con raggio minerario, vene che si riformano e zaino con capienza; vene modellate in Blender.
- Base (B4, B5): quattordici oggetti modellati in Blender, posati con un'anteprima su una griglia, con energia, raffineria, estrattore, serra, torretta, radar e teletrasporto; ossigeno fuori dalla base e attacchi dello sciame; impresa *Colono di Vesper*.
- Incarichi di ORA (porta minerali, ripulisci un nido, ripara un faro guasto, costruisci), nidi che restano puliti, fari guasti sulle creste; impresa *Braccio destro di ORA*.
- Aiuti della base nelle missioni: serre (salute), deposito (granata), banco di lavoro (potenziamenti scontati), radar (segreti sulla bussola).
- Porte scorrevoli, branda per dormire fino al mattino, tavolo, casse e piante, modellati in Blender.
- Animali del pianeta aperto modellati e animati in Blender: brucatori in branco e lanterne del cielo.
- Ossigeno: fatto col pianeta aperto (cala fuori, si ricarica a navetta, fari accesi e serre).
- Il drone come aiutante: dopo le Grotte di Ghiaccio segue l'astronauta ovunque, scansiona i dintorni (segreti, pezzi, vene che servono) e spara allo sciame quando l'astronauta è nei guai.
- Nuove costruzioni su Vesper (D1): batteria, stalla con i brucatori, trappola elettrica, torretta a gelo, torretta laser, officina della navetta (monta i pezzi recuperati) e garage con il rover a sei ruote, tutti modellati in Blender.
- Accampamento su ogni pianeta (D2): nella prima zona di Nerea, Brontea, Limora e Zefira si costruisce un campo coi cristalli, con i pezzi base di Vesper e due costruzioni per pianeta (pompa delle maree e palafitta; parafulmine del campo e tettoia; distillatore di gas e filtro dell'aria; turbina del vento e ancora del vento), modellate in Blender.
- Una base che cresce (D3): livello II per torrette, generatori, pannelli, batterie, estrattore, raffineria, serra, deposito, trappola e per le macchine dei campi; solaio con la scala, dove si posano torrette (vedono più lontano), lampioni e arredo; comodità della casa, con tre gradini (salute massima, ossigeno che dura di più, salute che torna vicino all'arredo). Modelli del solaio, della scala e del distintivo in Blender.
- Eventi sul pianeta aperto (E4): ogni 4-6 minuti di giro ne arriva uno, segnato sulla bussola e sulla minimappa. Pioggia di meteoriti di notte (cerchi rossi a terra, impatti che fanno male anche allo sciame, frammenti con titanio e ambra), la carovana dei brucatori (sette migratori dorati attraversano la piana, lo sciame li caccia due volte, chi arriva paga cristalli e minerali), la capsula di ORA (cade dall'orbita, lo sciame ci arriva prima, si apre quando il posto è libero: cristalli, titanio, minerali, granate e salute).
- Più arredo (D4): tappeto (sopra ci va altro arredo), lampada, quadro dei pianeti (un pianeta in più per ogni pianeta raggiunto), bacheca dei trofei (le missioni di Vesper, gli eventi superati e i boss dei pianeti lasciati, ognuno vale 1 di comodità) e antenna di ORA (consigli sulla base e sul viaggio, e una volta al giorno una vena di titanio o d'ambra segnata sulla mappa), modellati in Blender. Un quarto gradino di comodità (40, dimora da maestro: 5 cristalli ogni mattina dopo la branda). Le ere Città e Maestra chiedevano cose impossibili su Vesper (cinque missioni, campi sugli altri pianeti): ora chiedono le quattro missioni di Vesper e sei trofei in bacheca.
- Diario della base (E4): si apre con J o dal menu BASE. Dice il prossimo passo (lo stesso consiglio dell'antenna di ORA) e cosa viene dopo: cosa sblocca il banco di lavoro, cosa manca per la prossima era e cosa portano le altre, le macchine che si possono già migliorare e quelle che aspettano un'era, le migliorie del rover pronte e quelle bloccate, la comodità con l'arredo che manca, i trofei da vincere e i pezzi mai costruiti. Le pagine, giorno per giorno, segnano una volta sola ogni traguardo: il primo pezzo di ogni tipo, le missioni, le ere, i gradini di comodità, i trofei, la prima macchina a ogni livello e le migliorie del rover.
- Costi bilanciati con partite simulate (E4): `tools/vesper-bilancia.mjs` fa giocare l'economia del pianeta aperto a un bot con le regole vere del gioco. Prima dei ritocchi l'era Maestra arrivava fra 90 e 250 minuti, a seconda di quante piogge di meteoriti capitavano, perché l'ambra dei nidi finisce; il titanio dalle vene non serviva mai e i cristalli avanzavano a centinaia. Ritocchi: la capsula di ORA dà anche 2 di ambra, di notte la pioggia di meteoriti esce una volta su due, i frammenti hanno 1 minerale raro (metà titanio e metà ambra), le ere costano più cristalli (15, 40, 90, 180) e titanio (6, 10, 15). Ora il bot arriva all'Avamposto in circa 20 minuti, alla Colonia in 37, alla Città in 62 e alla Maestra in 100, con poca differenza fra una partita e l'altra; un giocatore vero ci mette circa da una volta e mezza a due volte tanto. Il test `bilancia` tiene d'occhio questi tempi.
- Il rover che migliora (E2): officina del rover al garage con motore, gomme da terreno, corazza, fari, torretta sul tetto e NOS (Spazio o il pulsante NOS: spinta forte finché dura il serbatoio, che si riempie guidando); tre livelli per miglioria, il livello k chiede l'era k − 1.
- Le ere della base (E1): Primordiale, Avamposto, Colonia, Città e Maestra; si avanza dal menu BASE quando la base ha abbastanza macchine (e di livello abbastanza alto), comodità e missioni compiute, pagando cristalli e minerali. Ogni era alza il livello massimo delle macchine (III, IV, V), la Maestra dà salute e zaino in più; la torre della base accanto alla navetta cresce di un piano, la base cambia tinta e gli attacchi dello sciame si fanno più forti.
- Il codice come un progetto vero (E3): sorgenti divisi in 51 file sotto `src/approdo-su-vesper/`, uniti nell'unica pagina da `tools/vesper-unisci.mjs`; test automatici nel browser (`tools/vesper-test.mjs`) che partono su GitHub a ogni pull request; i livelli delle macchine in una tabella (pronta per i livelli oltre il II).
- Lotta con la Madre dello Sciame in quattro fasi: sacche luminose; cuore di cristallo con pilastri di cristallo che spuntano nell'arena (se ci carica contro resta stordita a lungo); sotto la sabbia, con la Madre che scava e sbuca sotto l'astronauta e la lava che si risveglia ed erutta; la furia, con il cuore incrinato sempre scoperto e la girandola di schegge. Barra della Madre con le fasi segnate.
