  // ---------- the side missions: small stories that open as ORA's main story goes on ----------
  // Five on Vesper (each main mission opens one, the fifth comes when all four pieces are aboard) and one on each of
  // the other planets (the boss of the planet before opens it: they follow the buoys left by the crew of the Pellicano,
  // the other ship that fell on Vesper). They are played one at a time, in their zone (z): the open planet, or the first
  // zone of a planet. Each has steps (t):
  //   vai      reach a place (at, radius r)
  //   caccia   the swarm waits there: it wakes when you come near (foes), the step ends when it is gone
  //   prendi   take or switch on a thing (act: the label); with guard, its keepers wake first and must go
  //   raccogli walk over the things scattered at the places in at (each with its own keepers, guard)
  //   resisti  stay near while ORA works, T seconds, with the swarm coming in waves (wave, every few seconds)
  // at is [x, z] (a crystal spot of the zone: always a place you can walk to) or "ship". The reward (bon) stays for
  // the whole game: see qB() in the stats of the player. Each mission also gives crystals, points and a trophy.
  // Kept in OW.sq[id] = { s: step, got: bits of the things taken, t: seconds held, done }.
  const QUESTS = [
    { id: "sonda", z: OWI, need: [0], name: "La sonda perduta", tro: "la sonda ritrovata", m: "crate", col: [0.55, 0.85, 1],
      intro: ["Ho una notizia: prima dello schianto avevo lanciato una sonda per mappare Vesper. Il suo segnale è debolissimo, ma c'è: viene dalla piana.", "Se recuperiamo la sua memoria, avremo la mappa di tutto il pianeta. Te l'ho segnata sulla bussola, in verde."],
      steps: [
        { t: "vai", at: [62, 37], r: 9, obj: "Trova la sonda di ORA", say: ["Eccola, mezza sepolta nella sabbia. E guarda chi le ha fatto la tana intorno…"] },
        { t: "caccia", at: [62, 37], foes: { swarm: 5, spit: 1 }, obj: "Scaccia lo sciame dalla sonda", say: ["Via libera. La sonda è ammaccata, ma la memoria è intatta."] },
        { t: "prendi", at: [62, 37], act: "Prendi la memoria della sonda", obj: "Prendi la memoria della sonda", say: ["Presa! Portala alla navetta: la collego io."] },
        { t: "vai", at: "ship", r: 9, obj: "Porta la memoria alla navetta" },
      ],
      done: "Memoria collegata: ora la mappa di Vesper è tutta scoperta, montagne, valli e segreti compresi.", bon: { map: 1 }, give: "la mappa intera di Vesper" },
    { id: "spore", z: OWI, need: [1], name: "Le spore che curano", tro: "il siero di spore", m: "orb", col: [0.75, 1, 0.45],
      intro: ["Nella giungla ho visto dei funghi che fanno sacche di spore luminose. Dai miei dati, quelle spore riparano i tessuti.", "Portamene quattro sacche e ti preparo un siero: il tuo corpo diventerà più resistente. Attento, lo sciame ci tiene tanto quanto me."],
      steps: [
        { t: "raccogli", at: [[-123, -2], [-141, -23], [-149, 22], [-144, 88]], guard: { swarm: 2 }, obj: "Raccogli le sacche di spore", say: ["Quattro sacche! Torna alla navetta: il siero va preparato con calma, e l'odore attirerà lo sciame."] },
        { t: "resisti", at: "ship", r: 10, T: 25, wave: { swarm: 2, spit: 1 }, every: 8, obj: "Difendi la navetta mentre ORA prepara il siero", say: [] },
      ],
      done: "Siero pronto e iniettato. Non ti pizzica, vero? Da oggi reggi qualche colpo in più.", bon: { hp: 20 }, give: "+20 di salute massima" },
    { id: "pellicano", z: OWI, need: [2], name: "Il relitto del Pellicano", tro: "la scatola nera del Pellicano", m: "beacon", col: [1, 0.7, 0.4],
      intro: ["Aspetta… un segnale di soccorso dai ghiacciai. Non è mio: è di un'altra navetta, il Pellicano. Non sapevo che fosse caduto anche lui.", "Andiamo a vedere. Se c'è qualcuno, ha bisogno di noi."],
      steps: [
        { t: "vai", at: [-12, -142], r: 9, obj: "Raggiungi il relitto del Pellicano", say: ["Nessuno a bordo… La scatola nera però è accesa. Resta vicino: la scarico, ci vuole un po'.", "Il segnale si sente fino ai nidi: arriveranno."] },
        { t: "resisti", at: [-12, -142], r: 9, T: 30, wave: { swarm: 2, fly: 1 }, every: 8, obj: "Resta vicino: ORA scarica la scatola nera", say: ["Scaricata. Dal registro: l'equipaggio si è salvato su una scialuppa ed è ripartito. Ma nel decollo ha perso una capsula, più a est.", "Andiamo a prenderla, prima dello sciame."] },
        { t: "caccia", at: [53, -157], foes: { armor: 1, swarm: 3 }, obj: "Libera il posto della capsula", say: [] },
        { t: "prendi", at: [53, -157], act: "Apri la capsula del Pellicano", obj: "Apri la capsula del Pellicano" },
      ],
      done: "Nella capsula c'è una cintura da granate del Pellicano, e un messaggio: «Seguiamo la rotta delle stelle. Lasceremo una boa su ogni pianeta.» Se le troviamo, li ritroviamo.", bon: { gren: 1 }, give: "una granata in più" },
    { id: "custodi", z: OWI, need: [3], name: "Le lanterne dei custodi", tro: "la lente dei custodi", m: "brazier", col: [1, 0.75, 0.35],
      intro: ["Nelle rovine ho tradotto un'ultima riga: «Tre lanterne vegliano la lente dei custodi. Accendile, e la cripta si aprirà.»", "Le lanterne sono sull'altopiano delle rovine. Le guardiane, temo, sono ancora sveglie."],
      steps: [
        { t: "prendi", at: [140, 27], guard: { swarm: 3, spit: 1 }, act: "Accendi la lanterna", obj: "Accendi la prima lanterna", say: ["Una! La seconda è più a ovest."] },
        { t: "prendi", at: [122, 76], guard: { swarm: 2, spit: 2 }, act: "Accendi la lanterna", obj: "Accendi la seconda lanterna", say: ["Due. L'ultima è verso il centro dell'altopiano."] },
        { t: "prendi", at: [88, 64], guard: { armor: 1, swarm: 2 }, act: "Accendi la lanterna", obj: "Accendi la terza lanterna", say: ["Tre lanterne accese! Senti il terreno? La cripta si sta aprendo, qui vicino. Difendila finché non è aperta."] },
        { t: "resisti", at: [103, 39], r: 9, T: 22, wave: { swarm: 3 }, every: 7, obj: "Difendi la cripta mentre si apre", say: [] },
      ],
      done: "Nella cripta c'era la lente dei custodi: chi la porta vede quello che è nascosto. Nelle missioni la bussola ti mostrerà i segreti.", bon: { lens: 1 }, give: "i segreti delle zone sulla bussola" },
    { id: "uova", z: OWI, need: [0, 1, 2, 3], name: "Le uova della Madre", tro: "le covate distrutte", m: "orb", col: [1, 0.45, 0.6],
      intro: ["Brutte notizie. Lo sciame sa che stiamo per ripartire: la Madre ha deposto tre covate attorno al cratere.", "Se si schiudono, laggiù sarà un inferno. Distruggiamole prima di andare a prendere la navetta."],
      steps: [
        { t: "caccia", at: [128, -57], foes: { nest: 1, swarm: 3 }, obj: "Distruggi la prima covata", say: ["Una covata in meno. La prossima è più a est."] },
        { t: "caccia", at: [156, -69], foes: { nest: 1, swarm: 2, spit: 1 }, obj: "Distruggi la seconda covata", say: ["Due! L'ultima è a sud del cratere, dietro le rocce."] },
        { t: "caccia", at: [101, -132], foes: { nest: 1, armor: 1, swarm: 2 }, obj: "Distruggi l'ultima covata", say: [] },
      ],
      done: "Niente più covate. Fra i gusci ho trovato placche di chitina dura come il titanio: le ho cucite sulla tua tuta.", bon: { arm: 0.15 }, give: "il 15% di danni in meno" },
    // the survivors of the Pellicano: three of its crew stayed on Vesper, asleep in their pods (see 19c-superstiti.js).
    // ORA finds each pod (needQ: the side missions that must be done first); woken up, the survivor walks with you to
    // the base (scorta) and lives there. Then each one gives a mission of their own when you talk to them (who).
    { id: "mira", z: OWI, needQ: ["pellicano"], crew: true, pod: [-91, 102], name: "La capsula nella giungla", tro: "Mira in salvo", m: "pod", col: [0.6, 1, 0.7],
      lock: "si apre con «Il relitto del Pellicano»",
      intro: ["Ho riletto la scatola nera del Pellicano. La scialuppa aveva quattro posti, ma l'equipaggio era di sette: gli altri tre si sono chiusi in capsule di ibernazione e le hanno sganciate su Vesper, per aspettare i soccorsi.", "Una capsula trasmette ancora, dalla giungla. Se dentro c'è qualcuno, andiamo a svegliarlo: te l'ho segnata sulla bussola."],
      steps: [
        { t: "vai", at: [-91, 102], r: 10, obj: "Trova la capsula nella giungla", say: ["Eccola! Il vetro è appannato, ma dentro qualcuno respira. E lo sciame se n'è accorto prima di noi."] },
        { t: "caccia", at: [-91, 102], foes: { swarm: 4, spit: 1 }, obj: "Scaccia lo sciame dalla capsula", say: ["Via libera. Resta vicino: la sveglio piano, il risveglio dall'ibernazione non si fa di fretta."] },
        { t: "resisti", at: [-91, 102], r: 9, T: 22, wave: { swarm: 2 }, every: 8, obj: "Resta vicino: ORA sveglia chi dorme nella capsula", say: ["Mira: «…Dove sono? Siete venuti a prenderci?»", "Sono ORA, e questo è il mio pilota. Gli altri sono partiti con la scialuppa, ma noi abbiamo una base qui vicino. Ti portiamo al sicuro."] },
        { t: "scorta", who: "mira", at: [-91, 102], to: "ship", r: 9, wave: { swarm: 2 }, every: 11, obj: "Accompagna Mira alla base" },
      ],
      done: "Mira Solari, il medico del Pellicano, è alla base. Dice che le altre due capsule sono cadute più lontano: le cercheremo.", bon: {}, give: "Mira vive alla base: parlale e ti cura" },
    { id: "giardino", z: OWI, needQ: ["mira"], crew: true, who: "mira", name: "Il giardino di Mira", tro: "i bulbi di Mira", m: "orb", col: [0.55, 1, 0.65],
      lock: "Mira te ne parlerà quando sarà alla base",
      intro: ["Mira: «Grazie di avermi tirata fuori. Ora tocca a me: alla base serve un'infermeria vera.»", "Mira: «Nella giungla crescono dei bulbi che fanno luce: con tre bulbi preparo unguenti per mesi. Me li porti? Lo sciame ci dorme accanto, stai attento.»"],
      steps: [
        { t: "raccogli", at: [[-87, 2], [-136, -13], [-146, 28]], guard: { swarm: 2, spit: 1 }, obj: "Raccogli i bulbi di luce", say: ["Tre bulbi. Portali a Mira, alla base."] },
        { t: "vai", at: "crew:mira", r: 4, obj: "Porta i bulbi a Mira" },
      ],
      done: "Mira: «Perfetti. Con questi unguenti le ferite si chiudono prima, e reggi qualche colpo in più.»", bon: { hp: 15 }, give: "+15 di salute massima" },
    { id: "bruno", z: OWI, need: [2], needQ: ["mira"], crew: true, pod: [17, -93], name: "La capsula nel ghiaccio", tro: "Bruno in salvo", m: "pod", col: [1, 0.75, 0.45],
      lock: "si apre quando Mira è alla base",
      intro: ["Il secondo segnale! È la capsula di Bruno Ferri, l'ingegnere del Pellicano: Mira dice che è caduta sul bordo dei ghiacciai.", "Il ghiaccio l'ha imprigionata. Liberala, e io la scaldo."],
      steps: [
        { t: "vai", at: [17, -93], r: 10, obj: "Trova la capsula nel ghiaccio", say: ["Eccola, chiusa in un blocco di ghiaccio. E le guardiane dello sciame ci fanno la ronda."] },
        { t: "prendi", at: [17, -93], guard: { armor: 1, swarm: 2 }, act: "Libera la capsula dal ghiaccio", obj: "Libera la capsula dal ghiaccio", say: ["Ghiaccio rotto. Ora la scaldo: resta vicino, il calore attirerà lo sciame."] },
        { t: "resisti", at: [17, -93], r: 9, T: 20, wave: { swarm: 2, fly: 1 }, every: 8, obj: "Resta vicino: ORA scalda la capsula", say: ["Bruno: «Brr! Quanto ho dormito? Lascia stare, dimmelo alla base, davanti a qualcosa di caldo.»"] },
        { t: "scorta", who: "bruno", at: [17, -93], to: "ship", r: 9, wave: { swarm: 2, fly: 1 }, every: 11, obj: "Accompagna Bruno alla base" },
      ],
      done: "Bruno Ferri, l'ingegnere del Pellicano, è alla base. Manca solo la terza capsula: Bruno dice che era quella della pilota.", bon: {}, give: "Bruno vive alla base: parlagli e ti ricarica granate e scudo" },
    { id: "reattore", z: OWI, needQ: ["bruno"], crew: true, who: "bruno", name: "Il cuore del Pellicano", tro: "il reattore del Pellicano", m: "orb", col: [1, 0.8, 0.4],
      lock: "Bruno te ne parlerà quando sarà alla base",
      intro: ["Bruno: «Il reattore del Pellicano si è spaccato nello schianto, ma le sue barre sono ancora cariche: le sento ronzare fino a qui.»", "Bruno: «Portamele, e lo rimonto qui alla base. Se lo sciame viene a curiosare mentre lavoro, tu tienilo lontano.»"],
      steps: [
        { t: "raccogli", at: [[72, -140], [54, -132], [-31, -117]], guard: { swarm: 2, fly: 1 }, obj: "Raccogli le barre del reattore", say: ["Tre barre. Portale a Bruno: il rimontaggio farà un bel baccano."] },
        { t: "resisti", at: "crew:bruno", r: 9, T: 25, wave: { swarm: 2, spit: 1 }, every: 8, obj: "Difendi Bruno mentre rimonta il reattore", say: [] },
      ],
      done: "Bruno: «Il cuore del Pellicano batte ancora! Ne ho preso un pezzetto per il tuo scudo: d'ora in poi regge di più.»", bon: { sh: 20 }, give: "+20 di scudo" },
    { id: "tea", z: OWI, need: [3], needQ: ["bruno"], crew: true, pod: [71, 88], name: "La capsula fra le rovine", tro: "Tea in salvo", m: "pod", col: [0.6, 0.8, 1],
      lock: "si apre con la missione delle Rovine, quando Bruno è alla base",
      intro: ["L'ultima capsula! È quella di Tea Valli, la pilota del Pellicano: trasmette dall'altopiano delle rovine.", "Bruno dice che Tea sa dove voleva andare la scialuppa. Andiamo a svegliarla."],
      steps: [
        { t: "vai", at: [71, 88], r: 10, obj: "Trova la capsula fra le rovine", say: ["Eccola, incastrata fra due colonne. Le guardiane delle rovine non la mollano."] },
        { t: "caccia", at: [71, 88], foes: { armor: 1, swarm: 3, spit: 1 }, obj: "Scaccia le guardiane dalla capsula", say: ["Via libera. La sveglio: resta vicino."] },
        { t: "resisti", at: [71, 88], r: 9, T: 20, wave: { swarm: 3 }, every: 7, obj: "Resta vicino: ORA sveglia Tea", say: ["Tea: «La scialuppa… sono partiti? Bene. Allora c'è ancora una rotta da seguire.»"] },
        { t: "scorta", who: "tea", at: [71, 88], to: "ship", r: 9, wave: { swarm: 2, spit: 1 }, every: 11, obj: "Accompagna Tea alla base" },
      ],
      done: "Tea Valli, la pilota del Pellicano, è alla base. L'equipaggio rimasto su Vesper è tutto in salvo.", bon: {}, give: "Tea vive alla base" },
    { id: "radio", z: OWI, needQ: ["tea"], crew: true, who: "tea", name: "La voce della scialuppa", tro: "la radio della scialuppa", m: "orb", col: [0.65, 0.8, 1],
      lock: "Tea te ne parlerà quando sarà alla base",
      intro: ["Tea: «La scialuppa ha una radio che arriva lontano. Se costruiamo un'antenna abbastanza alta, posso chiamarli.»", "Tea: «Nella piana ci sono i pezzi del mio vecchio radiofaro: portali sulla collina a sud-est della base, e io li chiamo da lì.»"],
      steps: [
        { t: "raccogli", at: [[-4, 90], [47, 53], [76, 13]], guard: { swarm: 2, spit: 1 }, obj: "Raccogli i pezzi del radiofaro", say: ["Tutti e tre. Ora sulla collina: monta l'antenna e resta vicino mentre Tea chiama."] },
        { t: "resisti", at: [47, -38], r: 9, T: 30, wave: { swarm: 2, fly: 1 }, every: 7, obj: "Difendi l'antenna mentre Tea chiama la scialuppa", say: ["Tea: «…Scialuppa del Pellicano, mi sentite? …Sì! Sono vivi! Hanno seguito la rotta delle stelle e lasciano una boa su ogni pianeta.»"] },
      ],
      done: "Tea: «Quando partirai, segui le loro boe: noi teniamo d'occhio la base, e restiamo in ascolto alla radio. E tieni questa: è la cintura di scorta della scialuppa.»", bon: { gren: 1 }, give: "una granata in più" },
    // the buoys of the Pellicano: the first zone of each planet, from the first beacon on
    { id: "nerea", z: 6, name: "La boa delle maree", tro: "la boa di Nerea", m: "beacon", col: [0.5, 0.95, 1], buoy: true,
      intro: ["Senti questo bip? È una boa del Pellicano! Ma il segnale è a pezzi… anzi, la boa è a pezzi: la marea l'ha sparsa sulle isole.", "Raccogli i tre pezzi e la rimontiamo. Fallo prima di tornare alla navetta: dopo, ce ne andiamo."],
      steps: [
        { t: "raccogli", at: [[-34, 12], [32, 6], [-30, -46]], guard: { crab: 2 }, obj: "Raccogli i pezzi della boa", say: ["Ci sono tutti. Montali sullo scoglio in mezzo all'isola e resta vicino: la riaccendo."] },
        { t: "resisti", at: [-6, -18], r: 9, T: 20, wave: { crab: 1, jelly: 1 }, every: 7, obj: "Difendi la boa mentre si riaccende", say: [] },
      ],
      done: "Registro del Pellicano, Nerea: «La marea ci ha quasi presi. Il guscio delle chele regge bene: ne abbiamo fatto uno scudo.» Ne hanno lasciato uno anche per noi!", bon: { sh: 25 }, give: "+25 di scudo" },
    { id: "brontea", z: 8, name: "La boa nella tempesta", tro: "la boa di Brontea", m: "beacon", col: [0.72, 0.66, 1], buoy: true,
      intro: ["Un'altra boa del Pellicano, qui fra i fulmini! È scarica, e le creature elettriche se ne stanno nutrendo.", "Raggiungila, cacciale e ricaricala prima di tornare alla navetta."],
      steps: [
        { t: "vai", at: [-40, 14], r: 10, obj: "Raggiungi la boa del Pellicano", say: ["Eccola. E loro sono già qui."] },
        { t: "caccia", at: [-40, 14], foes: { spark: 4, beetle: 1 }, obj: "Scaccia le creature elettriche", say: ["Bene. Ora resta vicino: la ricarico con la tua tuta, ci vuole un momento."] },
        { t: "resisti", at: [-40, 14], r: 9, T: 20, wave: { spark: 2 }, every: 6, obj: "Resta vicino mentre la boa si ricarica", say: [] },
      ],
      done: "Registro del Pellicano, Brontea: «Abbiamo avvolto una bobina coi fulmini di qui: i blaster sparano più forte.» E ce n'è una di scorta, per te.", bon: { dmg: 0.15 }, give: "il 15% di danni in più col blaster" },
    { id: "limora", z: 10, name: "La boa nel fango", tro: "la boa di Limora", m: "beacon", col: [0.72, 0.88, 0.38], buoy: true,
      intro: ["La boa del Pellicano è qui sotto, affondata nel fango. Per tirarla su mi servono i suoi tre galleggianti: li sento sparsi nella palude.", "Prendili, poi ripeschiamo la boa. Prima di tornare alla navetta, mi raccomando."],
      steps: [
        { t: "raccogli", at: [[-30, 18], [32, -26], [-34, -22]], guard: { toad: 2 }, obj: "Raccogli i galleggianti della boa", say: ["Tre galleggianti. La boa è a est, vicino alla riva: tirala su."] },
        { t: "prendi", at: [30, 24], guard: { toad: 2, plant: 1 }, act: "Ripesca la boa dal fango", obj: "Ripesca la boa del Pellicano" },
      ],
      done: "Registro del Pellicano, Limora: «Qui l'aria è veleno. Abbiamo rifatto i filtri con le spore secche: durano il doppio.» Ne hanno lasciato uno nella boa.", bon: { o2: 0.5 }, give: "la maschera dura metà in più" },
    { id: "zefira", z: 12, name: "La boa del vento", tro: "la boa di Zefira", m: "beacon", col: [0.6, 0.85, 1], buoy: true,
      intro: ["C'è una boa del Pellicano su un'isola a sud-ovest! Le razze del cielo ci volano intorno come se fosse loro.", "Raggiungila e riaccendila prima di tornare alla navetta."],
      steps: [
        { t: "vai", at: [-31, -24], r: 10, obj: "Raggiungi l'isola della boa", say: ["Eccole che arrivano!"] },
        { t: "caccia", at: [-31, -24], foes: { ray: 3 }, obj: "Scaccia le razze del cielo", say: [] },
        { t: "prendi", at: [-31, -24], act: "Riaccendi la boa", obj: "Riaccendi la boa del Pellicano" },
      ],
      done: "Registro del Pellicano, Zefira: «Il vento qui insegna a scattare. Abbiamo alleggerito i propulsori delle tute.» E ci hanno lasciato il kit.", bon: { dodge: 0.35 }, give: "lo scatto si ricarica più in fretta" },
    { id: "arenia", z: 14, name: "La boa sepolta", tro: "la boa di Arenia", m: "beacon", col: [1, 0.75, 0.42], buoy: true,
      intro: ["Le dune hanno sepolto la boa del Pellicano: spuntano solo tre antenne, lontane fra loro. Dissotterrale e la boa si riaccende.", "Gli scorpioni ci hanno fatto la tana. Fallo prima di tornare alla navetta."],
      steps: [
        { t: "raccogli", at: [[-30, 20], [30, 24], [-34, -26]], guard: { scorp: 2 }, obj: "Dissotterra le antenne della boa", say: ["Tre antenne. Ora la boa si accende: è a sud-est. Resta vicino finché trasmette."] },
        { t: "resisti", at: [32, -28], r: 9, T: 20, wave: { scorp: 2 }, every: 7, obj: "Difendi la boa mentre trasmette", say: [] },
      ],
      done: "Registro del Pellicano, Arenia: «Il sole qui brucia le tute. Abbiamo tessuto un velo coi fili degli specchi: il caldo sale più piano.» Indossalo.", bon: { hot: 0.4 }, give: "il caldo sale più piano" },
    { id: "ialina", z: 16, name: "L'ultima boa", tro: "la boa di Ialina", m: "beacon", col: [0.8, 0.65, 1], buoy: true,
      intro: ["L'ultima boa del Pellicano! È nella sala dei cristalli a ovest, oltre la prima porta di luce.", "Raggiungila: voglio leggere il registro prima di tornare alla navetta."],
      steps: [
        { t: "vai", at: [-45, 19], r: 7, obj: "Raggiungi la sala della boa", say: ["Eccola. Resta vicino: il registro è lungo, e il vetro qui intorno si sta muovendo."] },
        { t: "resisti", at: [-45, 19], r: 7, T: 20, wave: { gspider: 1, gmoth: 1 }, every: 7, obj: "Difendi la boa mentre ORA legge il registro", say: ["Letto. Prendi il cuore della boa: è un regalo."] },
        { t: "prendi", at: [-45, 19], act: "Prendi il cuore della boa", obj: "Prendi il cuore della boa" },
      ],
      done: "Registro del Pellicano, Ialina: «Questo cristallo ripara chi lo porta. Noi andiamo oltre: chi trova questa boa, ci segua.» Un giorno li raggiungeremo.", bon: { regen: 2 }, give: "la salute torna piano quando non ti colpiscono" },
  ];
  const QI = {}; for (const q of QUESTS) QI[q.id] = q;
  const QOBJ = { on: false, x: 0, z: 0, label: "", step: "" };
  const QRT = { id: null, s: -1, armed: 0, wt: 0, introT: 6 }; // what is not saved: the keepers woken, the next wave
  const qSt = (q) => (OW.sq || {})[q.id];
  const qDone = (q) => !!(qSt(q) && qSt(q).done);
  const qOpen = (q) => (q.need || []).every((k) => OW.done.includes(k)) && (q.needQ || []).every((k) => qDone(QI[k]));
  // the bonus of every mission done (k: hp, gren, sh, dmg, arm, o2, hot, dodge, regen, lens)
  function qB(k) { let n = arB(k); if (OW.sq) for (const q of QUESTS) if (q.bon[k] && OW.sq[q.id] && OW.sq[q.id].done) n += q.bon[k]; return n; } // with the gifts of the Arena of the Echoes (30e)
  // the mission that can be played here and now: the one already begun, or else the first one open and not done
  // (the missions of the survivors wait until you talk to them)
  function qCur() {
    for (const q of QUESTS) if (q.z === ZI && qSt(q) && !qDone(q)) return q;
    for (const q of QUESTS) if (q.z === ZI && !q.who && qOpen(q) && !qDone(q)) return q;
    return null;
  }
  // a place: the ship, or the spot given (moved to the nearest walkable ground if needed)
  function qAt(a) {
    if (a === "ship") return [Z.ship[0], Z.ship[1]];
    if (typeof a === "string") { const c = crewOf(a.slice(5)); return [c.hx, c.hz]; } // "crew:<id>": where that survivor lives
    if (walkAt(a[0], a[1]) >= 1.5) return a;
    for (let r = 2; r <= 14; r += 2) for (let k = 0; k < 12; k++) { const x = a[0] + Math.cos(k / 12 * TAU) * r, z = a[1] + Math.sin(k / 12 * TAU) * r; if (walkAt(x, z) >= 1.5) return [x, z]; }
    return a;
  }
  const qTok = (q, s, k = 0) => q.id + ":" + s + ":" + k;
  // the keepers: around (x, z), on walkable ground, awake at once; they carry the mark tok
  function qSpawn(x, z, foes, tok) {
    for (const type in foes) for (let i = 0; i < foes[type]; i++) {
      let sx = x, sz = z;
      for (let k = 0; k < 30; k++) { const a = R() * TAU, r = fr(type === "nest" ? 0 : 4, type === "nest" ? 2 : 9), px = x + Math.cos(a) * r, pz = z + Math.sin(a) * r; if (Math.abs(px) < HALF - 4 && Math.abs(pz) < HALF - 4 && walkAt(px, pz) >= 1.5 && freeAt(px, pz, 1)) { sx = px; sz = pz; break; } }
      const e = spawnEnemy(type, sx, sz, null); if (!e) continue;
      e.sq = tok; if (type !== "nest" && type !== "plant") { e.st = "chase"; e.rise = 1; }
    }
  }
  const qAlive = (tok) => EN.some((e) => e.on && !e.dead && e.sq === tok);
  const qNear = (a, r) => { const p = qAt(a); return Math.hypot(P.x - p[0], P.z - p[1]) < r; };
  function qBegin(q) {
    OW.sq = OW.sq || {}; OW.sq[q.id] = { s: 0, got: 0, t: 0 };
    for (const m of q.intro) say(m);
    logDiary("q:" + q.id, `Missione secondaria: ${q.name}. ${q.intro[0]}`);
    SND.rare(); zoneSave({});
  }
  function qNext(q) {
    const st = qSt(q), s = q.steps[st.s];
    for (const m of s.say || []) say(m);
    st.s++; st.got = 0; st.t = 0; QRT.armed = 0; QRT.wt = 0;
    if (st.s >= q.steps.length) qFinish(q); else { SND.beacon(); zoneSave({}); }
  }
  function qFinish(q) {
    const st = qSt(q); st.done = true;
    cur += 25; addScore(1000, P.x, P.y + 2.2, P.z); SND.piece();
    say(`Missione compiuta: ${q.name}! ${q.done}`, true); say(`Ricompensa: ${q.give}, e 25 cristalli ◆.`);
    logDiary("qd:" + q.id, `Missione secondaria compiuta: ${q.name}. ${q.done}`);
    if (q.bon.map && Z.open && MAP.fog) { MAP.fog.fill(1); const fg = MAP.fogC.getContext("2d"); fg.fillStyle = "#fff"; fg.fillRect(0, 0, MAP.fogN, MAP.fogN); MAP.dirty = true; mapSave(); }
    if (q.bon.hp) P.hp = maxHp(); if (q.bon.gren) P.gren = grenMax(); if (q.bon.sh) P.sh = shMax();
    addTrophy("q:" + q.id);
    if (QUESTS.filter((k) => k.z === OWI && !k.crew).every(qDone)) feat("cercatore");
    if (["mira", "bruno", "tea"].every((k) => qDone(QI[k]))) feat("equipaggio");
    if (q.pod) crewHome(q.id);
    if (q.buoy) crewRadio(q.id);
    if (QUESTS.filter((k) => k.buoy).every(qDone)) feat("pellicano");
    zoneSave({});
  }
  function updateQuests(dt) {
    if (P.dead || LIFT.on) return;
    updateCrew(dt);
    const q = qCur(); if (!q) { QOBJ.on = false; return; }
    if (QRT.id !== q.id) { QRT.id = q.id; QRT.s = -1; QRT.introT = 6; }
    let st = qSt(q);
    if (!st) {
      // the mission opens a little after you arrive (on a planet, once the first beacon is lit), when ORA is free to talk
      if (!Z.open && stepI < 1) return;
      if (Z.open && EV.k) return;
      QRT.introT -= dt; if (QRT.introT > 0 || msgQ.length > 1) return;
      qBegin(q); st = qSt(q);
    }
    const s = q.steps[st.s]; if (!s) return;
    if (QRT.s !== st.s) { QRT.s = st.s; QRT.armed = 0; QRT.wt = 0; }
    const tok = qTok(q, st.s);
    if (s.t === "vai") { if (qNear(s.at, s.r || 6)) qNext(q); }
    else if (s.t === "caccia") {
      if (!QRT.armed && qNear(s.at, 26)) { const p = qAt(s.at); qSpawn(p[0], p[1], s.foes, tok); QRT.armed = 1; SND.rare(); }
      else if (QRT.armed && !qAlive(tok)) qNext(q);
    } else if (s.t === "prendi") {
      if (s.guard && !QRT.armed && qNear(s.at, 22)) { const p = qAt(s.at); qSpawn(p[0], p[1], s.guard, tok); QRT.armed = 1; }
    } else if (s.t === "raccogli") {
      s.at.forEach((a, k) => {
        if (st.got & (1 << k)) return;
        const p = qAt(a), d = Math.hypot(P.x - p[0], P.z - p[1]);
        if (s.guard && !(QRT.armed & (1 << k)) && d < 22) { qSpawn(p[0], p[1], s.guard, qTok(q, st.s, k)); QRT.armed |= 1 << k; }
        if (d < 1.8) {
          st.got |= 1 << k; SND.piece(); const y = heightAt(p[0], p[1]); burst(p[0], y + 1, p[1], 30, 4, 1, 0.4, q.col, 1, -1); addScore(150, p[0], y + 2, p[1]);
          const n = s.at.filter((_, j) => st.got & (1 << j)).length;
          if (n < s.at.length) { say(`${n} su ${s.at.length}.`, true); zoneSave({}); } else qNext(q);
        }
      });
    } else if (s.t === "resisti") {
      if (qNear(s.at, s.r || 9)) {
        st.t += dt;
        if ((QRT.wt -= dt) <= 0) { QRT.wt = s.every || 8; if (EN.filter((e) => e.on && !e.dead && e.sq === tok).length < 6) { const p = qAt(s.at), a = R() * TAU; qSpawn(p[0] + Math.cos(a) * 12, p[1] + Math.sin(a) * 12, s.wave, tok); } }
        if (st.t >= s.T) { for (const e of EN) if (e.on && !e.dead && e.sq === tok) { e.st = "flee"; e.t = 0; e.fled = true; } qNext(q); }
      } else if (st.t > 0) sayOnce("qfar" + q.id + st.s, "Torna vicino! Se ti allontani mi fermo.");
    } else if (s.t === "scorta") {
      // the survivor walks behind you (see updateCrew); the swarm comes to her now and then, while she is on the way
      const c = crewOf(s.who), p = qAt(s.to);
      if (Math.hypot(c.x - p[0], c.z - p[1]) < s.r) { qNext(q); return; }
      if ((QRT.wt -= dt) <= 0) {
        QRT.wt = s.every || 11;
        if (!c.inRov && EN.filter((e) => e.on && !e.dead && e.sq === tok).length < 5) { const a = R() * TAU; qSpawn(c.x + Math.cos(a) * 13, c.z + Math.sin(a) * 13, s.wave, tok); }
      }
    }
  }
  // the label of the step now, with how far along it is
  function qLabel(q) {
    const st = qSt(q); if (!st) return ""; const s = q.steps[st.s]; if (!s) return "";
    if (s.t === "raccogli") return `${s.obj} (${s.at.filter((_, j) => st.got & (1 << j)).length}/${s.at.length})`;
    if (s.t === "resisti") return `${s.obj} (${Math.min(100, Math.round(st.t / s.T * 100))}%)`;
    return s.obj;
  }
  // where the compass points: the place of the step (for the things to collect, the nearest one still there)
  function questTarget(o) {
    const q = qCur(), st = q && qSt(q), s = st && q.steps[st.s]; o.on = false; if (!s) return o;
    if (s.t === "raccogli") { let bd = 1e9; s.at.forEach((a, k) => { if (st.got & (1 << k)) return; const p = qAt(a), d = Math.hypot(p[0] - P.x, p[1] - P.z); if (d < bd) { bd = d; o.x = p[0]; o.z = p[1]; } }); }
    else if (s.t === "scorta") { const c = crewOf(s.who), p = c.wait ? [c.x, c.z] : qAt(s.to); o.x = p[0]; o.z = p[1]; } // the base, or her if she was left behind
    else { const p = qAt(s.at); o.x = p[0]; o.z = p[1]; }
    o.on = true; o.step = qLabel(q); o.label = q.name + ": " + o.step; return o;
  }
  // the thing to take or switch on, for interact()
  function questActs(test) {
    const q = qCur(), st = q && qSt(q), s = st && q.steps[st.s];
    if (s && s.t === "prendi") { const p = qAt(s.at); test(p[0], p[1], "quest", q); }
  }
  function questLabel(q) { const s = q.steps[qSt(q).s]; return qAlive(qTok(q, qSt(q).s)) ? s.act + ": prima via le creature" : s.act; }
  function questAct(q) {
    const st = qSt(q), s = q.steps[st.s]; if (!s || s.t !== "prendi") return;
    if (qAlive(qTok(q, st.s))) { say("Prima libera il posto: le guardiane sono ancora qui intorno.", true); return; }
    const p = qAt(s.at), y = heightAt(p[0], p[1]); burst(p[0], y + 1.2, p[1], 40, 4, 1, 0.4, q.col, 1, -1); light(p[0], y + 2, p[1], 10, q.col[0] * 1.5, q.col[1] * 1.5, q.col[2] * 1.5);
    if (q.m === "brazier") st["lit" + st.s] = 1;
    qNext(q);
  }
  // in the world: the thing of the step, a column of light over it, a ring on the ground where to hold, the lit lanterns
  function drawQuests(t) {
    const q = qCur(), st = q && qSt(q);
    if (q && q.m === "brazier" && st) for (let k = 0; k < q.steps.length; k++) if (st["lit" + k]) { const p = qAt(q.steps[k].at), y = heightAt(p[0], p[1]); draw(ME.brazier, at(p[0], y, p[1])); const m = at(p[0], y + Math.sin(t * 9) * 0.04, p[1], t * 2, 1); draw(ME.flame, m, 1.4, 0.8, 0.3, 1, 1.4); light(p[0], y + 1.6, p[1], 8, 1.4, 0.8, 0.35); }
    if (q && q.pod && st) drawPod(q, st, t);
    const s = st && q.steps[st.s]; if (!s) return;
    const [r, g, b] = q.col, col = (x, z, big) => { const y = heightAt(x, z), m = at(x, y, z); mS(m, big ? 0.6 : 0.4, big ? 7 : 4, big ? 0.6 : 0.4); draw(ME.beam, m, r, g, b, 0.22 + Math.sin(t * 3) * 0.06, 0, 0, 2); };
    if (s.t === "raccogli") { s.at.forEach((a, k) => { if (st.got & (1 << k)) return; const p = qAt(a), y = heightAt(p[0], p[1]); const m = at(p[0], y + 0.9 + Math.sin(t * 2 + k) * 0.15, p[1], t, 0.55); draw(ME.orb, m, r, g, b, 1, 1.2); light(p[0], y + 1.2, p[1], 6, r, g, b); col(p[0], p[1]); }); return; }
    if (s.t === "scorta") { const c = crewOf(s.who); if (!c.inRov) col(c.x, c.z); return; }
    if (s.at === "ship" && s.t === "vai") return;
    const p = qAt(s.at), y = heightAt(p[0], p[1]);
    if (s.t === "vai" && typeof s.at === "string") { col(p[0], p[1]); return; }
    if (s.t === "resisti") {
      const m = at(p[0], y + 0.12, p[1], t * 0.3); mS(m, s.r || 9, 1, s.r || 9); draw(ME.ring, m, r, g, b, 0.35 + Math.sin(t * 4) * 0.1, 0, 0, 2);
      if (typeof s.at === "string") return;
    }
    if (q.m === "pod") { col(p[0], p[1], true); return; }
    if (q.m === "brazier") { draw(ME.brazier, at(p[0], y, p[1]), 0.8, 0.8, 0.8); col(p[0], p[1], true); return; }
    if (q.m === "orb") { if (s.t === "caccia") return; draw(ME.orb, at(p[0], y + 1, p[1], t, 0.7), r, g, b, 1, 1.2); col(p[0], p[1], true); return; }
    if (q.m === "beacon") draw(ME.beacon, at(p[0], y, p[1], 0.6), r * 0.9, g * 0.9, b * 0.9, 1, 0.25 + Math.sin(t * 5) * 0.15);
    else draw(ME.crate, at(p[0], y - 0.15, p[1], 0.7, 1.1), r, g, b, 1, 0.2 + Math.sin(t * 3) * 0.15);
    light(p[0], y + 2, p[1], 7, r, g, b); col(p[0], p[1], true);
  }
  // for the diary: every mission, with where it stands
  function questLines() {
    const now = PLANETS.indexOf(planetOf(ZI));
    return QUESTS.map((q) => {
      const st = qSt(q), here = q.z === ZI, plI = PLANETS.indexOf(planetOf(q.z)), pl = PLANETS[plI].name, gone = plI < now;
      if (st && st.done) return { ok: true, txt: `<b>${q.name}</b> (${pl}): compiuta. Ricompensa: ${q.give}.` };
      if (st && here) return { ok: false, now: true, txt: `<b>${q.name}</b> (${pl}): ${qLabel(q)}.` };
      if (st) return { ok: false, txt: `<b>${q.name}</b> (${pl}): rimasta a metà${gone ? ", e ormai sei ripartito" : ""}.` };
      if (gone) return { ok: false, txt: `<b>???</b> (${pl}): non trovata prima di ripartire.` };
      if (q.crew) return { ok: false, txt: !qOpen(q) ? `<b>???</b> (Vesper): ${q.lock}.` : q.who ? `<b>${q.name}</b> (Vesper): parla con ${CREW[q.who].name}, alla base.` : `<b>${q.name}</b> (Vesper): ${here ? "ORA te ne parlerà fra poco" : "ORA te ne parlerà sul pianeta aperto"}.` };
      if (q.z === OWI) return { ok: false, txt: qOpen(q) ? `<b>${q.name}</b> (Vesper): ${here ? "ORA te ne parlerà fra poco" : "ORA te ne parlerà sul pianeta aperto"}.` : `<b>???</b> (Vesper): si apre con ${q.need.length > 1 ? "le quattro missioni di Vesper" : "la missione " + ZONES[q.need[0]].name}.` };
      if (here || planetOf(q.z) === planetOf(ZI)) return { ok: false, txt: `<b>${q.name}</b> (${pl}): ORA te ne parlerà dopo il primo faro di ${ZONES[q.z].name}.` };
      return { ok: false, txt: `<b>???</b> (${pl}): una boa del Pellicano, da cercare quando arrivi su ${pl}.` };
    });
  }
  const questHTML = (h = true) => `${h ? "<h3>MISSIONI SECONDARIE</h3>" : ""}<ul class="diary">${questLines().map((l) => `<li class="${l.ok ? "ok" : ""}">${l.ok ? "✓" : l.now ? "❖" : "→"} ${l.txt}</li>`).join("")}</ul>`;
  // on the other planets the diary of the base stays on Vesper: J opens only the side missions
  function questMenu() {
    showOverlay(`<h2>MISSIONI SECONDARIE</h2><p class="muted">${planetOf(ZI).name} · ${QUESTS.filter(qDone).length} su ${QUESTS.length} compiute</p>${questHTML(false)}<div class="row"><button class="start" data-close>TORNA ALL'AVVENTURA</button></div>`);
  }
