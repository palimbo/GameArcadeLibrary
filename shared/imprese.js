// Imprese della Sala Giochi: il terzo livello dei traguardi.
//   Livello 1 · i trofei di punteggio (bronzo, argento, oro) in shared/trofei.js, per tutti i giochi
//   Livello 2 · traguardi di progresso ("arriva al livello 5"): scelti di non farli, li coprono già i livelli 1 e 3
//   Livello 3 · le imprese: due o tre prodezze caratteristiche di ogni gioco, una per una
// Un gioco segnala un'impresa con  window.dispatchEvent(new CustomEvent("sala:impresa", { detail: "id" }))
// e shared/iniziali.js la salva (localStorage "sala-imprese"), fa comparire l'avviso e la elenca nei menu.
// Ogni gioco ha le sue: verifica.mjs avvisa se a uno mancano.
(() => {
  "use strict";
  // record key prefix of the game (as in trofei.js) → its feats
  const LIST = {
    "lavavetri-best-": [   // il-lavavetri
      { id: "gatto", name: "Chi va là?", desc: "copri di schiuma l'ospite invisibile che cammina sui vetri" },
      { id: "asciutti", name: "Tutti asciutti", desc: "finisci le sei facciate senza nemmeno un reclamo" },
      { id: "riflesso", name: "Colpo di sole", desc: "fai scappare due piccioni con un solo riflesso del sole" },
    ],
    "credenza-best-": [   // la-credenza-della-nonna
      { id: "occhio", name: "Occhio di lince", desc: "capisci una mania con almeno cinque cose ancora da sistemare" },
      { id: "zitta", name: "Nemmeno un mah", desc: "riempi una credenza senza far storcere il naso alla nonna" },
      { id: "tutte", name: "Nipote dell’anno", desc: "capisci le manie di tutte e otto le credenze" },
    ],
    "sidecar-best-": [   // il-sidecar
      { id: "volo", name: "Su due ruote", desc: "tieni una ruota in aria per quasi due secondi senza ribaltarti" },
      { id: "podio", name: "Spumante sul podio", desc: "arriva in paese fra i primi tre" },
      { id: "intero", name: "Neanche un graffio", desc: "finisci la gara senza mai ribaltarti e senza nessun urto" },
    ],
    "fiera-best-": [   // il-mercante-in-fiera
      { id: "volpe", name: "Più volpe della zia", desc: "strappa una carta vincente a un parente che l’aveva sbirciata" },
      { id: "fumo", name: "Fumo negli occhi", desc: "vendi per almeno 30 lire una carta che non vince niente" },
      { id: "tris", name: "Piatto ricco", desc: "finisci una serata con tutte e tre le carte vincenti in mano" },
    ],
    "semi-best-": [   // semi-al-vento
      { id: "muro", name: "Il muro d’alberi", desc: "ferma una tempesta di sabbia con gli alberi del tuo prato" },
      { id: "sorgente", name: "Acqua nuova", desc: "fai nascere una sorgente da un prato lungo e cresciuto" },
      { id: "prato", name: "Più verde che sabbia", desc: "arriva a un tramonto con almeno il 60% del deserto rinverdito" },
    ],
    "telegramma-best-": [   // il-telegramma
      { id: "perfetti", name: "Nemmeno una di troppo", desc: "spedisci cinque telegrammi perfetti di fila" },
      { id: "reclami", name: "Zero reclami", desc: "arriva alla fine della giornata senza nemmeno un reclamo" },
      { id: "occhio", name: "Occhio d’ufficio", desc: "arriva alla fine della giornata senza chiedere riletture" },
    ],
    "vigna-best-": [   // il-vignaiolo
      { id: "stelle", name: "Cinque stelle", desc: "vendemmia un vino da cinque stelle" },
      { id: "rete", name: "Venga pure la grandine", desc: "fai grandinare su tre filari tutti coperti dalla rete" },
      { id: "riserva", name: "La riserva del nonno", desc: "vendi un vino da almeno quattro stelle dopo tre anni di cantina" },
    ],
    "cacio-best-": [   // dentro-il-formaggio
      { id: "trappola", name: "Gatto al formaggio", desc: "blocca un gatto facendogli cadere addosso il soffitto" },
      { id: "intera", name: "Quasi intera", desc: "esci da una forma lasciando almeno l’86% del formaggio" },
      { id: "cinque", name: "Cinque senza un graffio", desc: "finisci le prime cinque forme senza perdere un topolino" },
    ],
    "pozzo-best-": [   // la-voce-nel-pozzo
      { id: "due", name: "Due domande bastano", desc: "risolvi una notte da quattro parole con due domande al massimo" },
      { id: "candele", name: "Tre candele accese", desc: "arriva all’alba del settimo giorno senza perdere nemmeno una candela" },
      { id: "buio", name: "Al buio", desc: "arriva all’alba del settimo giorno senza mai usare il lume" },
    ],
    "soliragno-best-": [   // il-solitario-del-ragno
      { id: "filo", name: "Tutto d’un filo", desc: "completa una scala prima di chiedere carte nuove" },
      { id: "vuote", name: "Tre colonne vuote", desc: "tieni tre colonne vuote nello stesso momento, prima della settima scala" },
      { id: "pulita", name: "Senza ripensamenti", desc: "finisci la ragnatela senza annullare mosse e senza chiedere consigli" },
    ],
    "mulino-best-": [   // il-mulino-sul-torrente
      { id: "piena", name: "La piena in tasca", desc: "supera un temporale senza che la gora trabocchi, e finiscilo con la gora piena almeno al 90%" },
      { id: "verde", name: "Tutte al loro passo", desc: "tieni le tre macchine nel verde insieme per venti secondi" },
      { id: "paese", name: "Il paese è cresciuto", desc: "porta il mulino al grado 8, quando diventa il mulino della città" },
    ],
    "granchi-best-": [   // la-zuffa-dei-granchi
      { id: "ribalta", name: "Spalle al mare", desc: "dal bordo dello scoglio, butta l’altro in acqua con una presa" },
      { id: "onda", name: "Ci pensa il mare", desc: "resisti all’onda che porta via l’altro granchio" },
      { id: "imbattuto", name: "Signoria dello scoglio", desc: "vinci tutte e cinque le zuffe senza perdere riprese, a Normale o Difficile" },
    ],
    "faraone-best-": [   // il-gioco-del-faraone
      { id: "tre", name: "Alla corte del faraone", desc: "vinci tutte e tre le sere della stessa partita" },
      { id: "netta", name: "Nessuno in porto", desc: "vinci una sera prima che l’avversario porti fuori una pedina" },
      { id: "acqua", name: "Più forte dell’acqua", desc: "vinci una sera dopo essere finiti nell’acqua almeno due volte" },
    ],
    "fermo-best-": [   // l-orologio-fermo
      { id: "orologiaio", name: "Testa da orologiaio", desc: "chiudi tutte e tre le mattine senza errori e senza consigli" },
      { id: "svelto", name: "Prima del rintocco", desc: "ricostruisci una mattina in meno di due minuti, a Normale o a Difficile" },
      { id: "motivi", name: "Otto buone ragioni", desc: "scopri almeno un motivo di tutti e otto i paesani, anche in partite diverse" },
    ],
    "tandem-best-": [   // il-tandem
      { id: "intere", name: "Nemmeno una crepa", desc: "consegna tutte e dodici le uova di una tappa intere" },
      { id: "intesa", name: "Due paia di gambe", desc: "fate quaranta spinte giuste di fila" },
      { id: "mazzo", name: "Il mazzo completo", desc: "raccogli tutti i fiori di una tappa" },
    ],
    "volta-best-": [   // un-mattone-alla-volta
      { id: "progetto", name: "Come da progetto", desc: "finisci tutti e sei gli archi senza una pietra più del progetto" },
      { id: "scorciatoia", name: "La scorciatoia", desc: "chiudi un arco con meno pietre del progetto" },
      { id: "pulito", name: "Mani d’oro", desc: "porta l’acqua in paese senza pietre crepate e senza aiuti" },
    ],
    "contrade-best-": [   // il-domino-delle-contrade
      { id: "piena", name: "Valle senza buchi", desc: "riempi tutte le ventiquattro caselle della valle" },
      { id: "canto", name: "Una terra da cantare", desc: "fai una terra sola che vale almeno 40 punti" },
      { id: "ultimi", name: "Gli ultimi saranno i primi", desc: "vinci pur avendo scelto per ultimo almeno sei volte" },
    ],
    "socio-best-": [   // briscola-chiamata
      { id: "muto", name: "Socio muto", desc: "vinci da socio tenendo nascosta la carta chiamata fino alle ultime due prese" },
      { id: "fiuto", name: "Fiuto da bar", desc: "punta il dito sul socio giusto entro la terza presa" },
      { id: "solo", name: "Uno contro quattro", desc: "chiama una carta che hai già in mano e vinci da solo" },
    ],
    "vete-best-": [   // il-veterinario-di-campagna
      { id: "clinico", name: "Occhio clinico", desc: "sei diagnosi giuste al primo colpo nello stesso giro" },
      { id: "velluto", name: "Mano di velluto", desc: "finisci un giro senza spaventare nessun animale" },
      { id: "cuori", name: "Due cuori", desc: "scopri che un animale aspetta i piccoli" },
    ],
    "sega-best-": [   // la-sega-a-due-mani
      { id: "orologio", name: "Come un orologio", desc: "quindici passaggi perfetti di fila sullo stesso tronco" },
      { id: "sei", name: "Campioni della festa", desc: "vinci la gara su tutti e sei i tronchi" },
      { id: "molla", name: "Mani leggere", desc: "molla in tempo quando il ciocco cede, su tutti e sei i tronchi" },
    ],
    "navebuca-best-": [   // i-buchi-non-si-tappano
      { id: "portoasciutto", name: "Porto asciutto", desc: "arriva in porto con almeno otto buchi a bordo (quelli grandi valgono due) e la stiva asciutta" },
      { id: "pacearmata", name: "Pace armata", desc: "dai un buco ai pirati due volte nello stesso viaggio, senza mai usare il cannone" },
      { id: "stella", name: "Lascia passare una stella", desc: "nell'ultimo tratto, di notte, buca il cielo vuoto con almeno sei bandierine aperte" },
    ],
    "pancione-best-": [   // tutto-cade-sul-pancione
      { id: "maiaterra", name: "Mai a terra", desc: "ribalta il mondo dieci volte di fila in volo, senza mai toccare una pancia" },
      { id: "giusonoio", name: "Il giù sono io", desc: "resta il più pesante per cinque secondi senza farti pungere, poi porta alla tana almeno 25 ghiande in una volta" },
      { id: "luna", name: "E se cadesse la luna?", desc: "nella stessa notte fai arrivare due animali a 20: la luna pesa 18" },
    ],
    "cocci-best-": [   // cocci-d-oro
      { id: "perfetto", name: "Mano d’oro", desc: "ripara un oggetto senza tentativi a vuoto, senza gocce e con l’oro al momento giusto" },
      { id: "pulita", name: "Nemmeno una goccia", desc: "ripara cinque oggetti in una partita senza far cadere una goccia di lacca" },
      { id: "mensola", name: "La mensola è piena", desc: "ripara tutti e dodici gli oggetti" },
    ],
    "machia-best-": [   // machiavelli-al-bar
      { id: "raffica", name: "Sei in un colpo", desc: "cala sei o più carte in un turno solo" },
      { id: "architetto", name: "Giù tutto e rifatto", desc: "in un turno valido cambia almeno quattro combinazioni che erano già sul tavolo" },
      { id: "sorpresa", name: "Chiusura a sorpresa", desc: "chiudi la mano calando almeno quattro carte nell’ultimo turno" },
    ],
    "doppie-best-": [   // il-paese-delle-doppie
      { id: "filo", name: "Nemmeno una di troppo", desc: "sistema un quadro da sei mosse o più col minimo di mosse, senza errori né aiuti" },
      { id: "lampo", name: "Detto fatto", desc: "sistema un quadro da sei mosse o più in meno di mezzo minuto" },
      { id: "pulito", name: "Gomma mai usata", desc: "finisci tutti e dieci i quadri senza parole inventate e senza aiuti" },
    ],
    "pupi-best-": [   // il-torneo-dei-pupi
      { id: "parate", name: "Scudo di famiglia", desc: "para dodici colpi in un atto solo, e vincilo" },
      { id: "fila", name: "Testa ben avvitata", desc: "vinci tre duelli di fila senza perdere nemmeno un atto" },
      { id: "cavaliere", name: "Un filo per il Cavaliere", desc: "batti il Cavaliere Senza Fili" },
    ],
    "restauro-best-": [   // il-restauratore
      { id: "leggera", name: "Mano leggera", desc: "finisci un quadro senza consumare quasi niente del colore vero" },
      { id: "zia", name: "Una zia di troppo", desc: "pulisci il pranzo sotto la pergola senza toccare la zia Elvira" },
      { id: "sotto", name: "Due quadri in uno", desc: "nell'ultima tela, scopri che cosa aveva coperto il maestro" },
    ],
    "pollice-best-": [   // sotto-il-pollice
      { id: "inquilino-notturno", name: "Inquilino notturno", desc: "fai nascere un gufo: qualcuno coi baffi deve affittare la quercia cava" },
      { id: "tre-generazioni", name: "Tre generazioni", desc: "una gallina nata dall'uovo di una gallina nata dall'uovo di una gallina" },
      { id: "otto-anelli", name: "Otto anelli", desc: "fai nascere una creatura con almeno otto anelli" },
    ],
    "pontemeta-best-": [   // il-ponte-a-meta
      { id: "asciutti", name: "Nemmeno uno schizzo", desc: "da soli, supera tutti e dieci i fiumi senza un solo tuffo" },
      { id: "risparmio", name: "Metà prezzo", desc: "da soli, fai passare la banda spendendo al massimo metà dei soldi" },
      { id: "braccetto", name: "A braccetto", desc: "in due, tenete in piedi tutti e cinque i ponti" },
    ],
    "tredicesimo-best-": [   // l-ascensore-del-tredicesimo
      { id: "terrazza", name: "Il piano che non c'è", desc: "arriva al tredicesimo piano" },
      { id: "netto", name: "Nemmeno un dubbio", desc: "arriva al tredicesimo piano senza sbagliare mai" },
      { id: "quaderno", name: "Il quaderno delle stranezze", desc: "riconosci venticinque stranezze diverse, anche in più notti" },
    ],
    "ventotasca-best-": [   // il-vento-in-tasca
      { id: "rosa", name: "La rosa dei venti", desc: "riporta a casa tutti e otto i venti nella stessa partita" },
      { id: "soffioni", name: "Soffia soffione", desc: "raccogli tutti e ventiquattro i soffioni in una partita" },
      { id: "poppa", name: "Col vento in poppa", desc: "dal terzo vento in poi, riportane uno in 35 secondi e senza cadere" },
    ],
    "assediato-best-": [   // il-re-assediato
      { id: "volpe", name: "Passo di volpe", desc: "porta il re al bordo senza perdere una guardia, su un tavoliere medio o grande" },
      { id: "due", name: "Due in un colpo", desc: "prendi due pedine con la stessa mossa contro un ospite" },
      { id: "disgelo", name: "Il disgelo", desc: "batti tutti e sei gli ospiti della locanda nella stessa partita" },
    ],
    "muretto-best-": [   // il-muretto-a-secco
      { id: "scaglie", name: "Senza riempire", desc: "dal terzo tratto in poi, finiscine uno con quattro scaglie al massimo" },
      { id: "inquilini", name: "Casa per tutti", desc: "trova posto a tutti e sette gli inquilini nella stessa partita" },
      { id: "olivo", name: "Fino all'olivo", desc: "finisci tutti gli otto tratti e cammina lungo il muro" },
    ],
    "vaporiera-best-": [   // la-vaporiera
      { id: "centimetro", name: "Al centimetro", desc: "ferma la cabina a meno di mezzo metro dal cartello della stazione" },
      { id: "silenziosa", name: "Neanche uno sbuffo", desc: "dalla seconda corsa in poi, arrivane in fondo a una senza mai far sfogare la valvola" },
      { id: "valico", name: "Il berretto di Nedo", desc: "porta il treno a Borgo Alto sotto la neve" },
    ],
    "laguna-best-": [   // nebbia-in-laguna
      { id: "incrocio", name: "Tre righe, un punto", desc: "traccia tre righe che si incrociano proprio dove sei tu" },
      { id: "silenzio", name: "Acqua in bocca", desc: "dalla seconda notte in poi, finiscine una senza mai suonare il corno" },
      { id: "nessuno", name: "Posta per Nessuno", desc: "consegna la lettera all'isola che sulla carta non c'è" },
    ],
    "rubabandiera-best-": [   // rubabandiera
      { id: "finta", name: "Ci siete cascati", desc: "in un solo incontro fai toccare a vuoto tre avversari con le tue finte" },
      { id: "cappotto", name: "Cappotto", desc: "vinci un incontro 5 a 0" },
      { id: "torneo", name: "Campioni del paese", desc: "batti tutte e sei le strade del torneo" },
    ],
    "prurito-best-": [   // prurito
      { id: "tutti-quanti", name: "Tutti quanti", desc: "una sola catena, da almeno otto passaggi, che tocca tutti e sei gli invitati" },
      { id: "viva-il-re", name: "Viva il re!", desc: "all'Incoronazione, fai finire la corona in testa al paggetto con una catena da almeno quattro passaggi" },
      { id: "chi-e-stato", name: "Chi è stato?", desc: "una cerimonia intera senza farti grattare, con almeno quindici catene da due o più" },
    ],
    "toctoc-best-": [   // toc-toc-sei-sveglio
      { id: "guscio-intatto", name: "Guscio intatto", desc: "arriva all'alba senza nemmeno una crepa" },
      { id: "mai-detto-prima", name: "Mai detto prima", desc: "otto parole capite al volo nella stessa notte: riesce meglio a Normale e a Difficile" },
      { id: "parole-al-vento", name: "Parole al vento", desc: "cinque messaggi di fila capiti fra voi due e non dal serpente" },
    ],
    "facciafai-best-": [   // che-faccia-fai
      { id: "etciu", name: "Etciù!", desc: "strofina il naso del faccione finché non starnutisce" },
      { id: "maivista", name: "Faccia mai vista", desc: "inventa una smorfia che non ha ancora un nome" },
      { id: "ottofacce", name: "Otto facce", desc: "nel gioco libero fai scoprire all'amico otto facce diverse" },
    ],
    "ruotebuf-best-": [   // ruote-buffe
      { id: "olio", name: "Liscio come l'olio", desc: "nel gioco libero trova la strada dove due ruote quadrate non sobbalzano" },
      { id: "inventore", name: "Ruota mai vista", desc: "viaggia con due ruote diverse disegnate da te" },
      { id: "ridono", name: "Tutti ridono", desc: "fai il solletico a tutti e sei i passeggeri in un solo viaggio" },
    ],
    "interpr-best-": [   // l-interprete
      { id: "sette-accordi", name: "Sette accordi su sette", desc: "in un giorno di mercato a Difficile, fai reggere tutti gli accordi" },
      { id: "diploma-di-ponte", name: "Diploma di ponte", desc: "supera tutte e 28 le prove della Scuola di ponte" },
      { id: "la-pagina-bianca", name: "La pagina bianca", desc: "nell'anno del ponte, leggi a tutti la pagina di tua madre" },
    ],
    "copertacorta-best-": [   // la-coperta-e-corta
      { id: "sogni-d-oro", name: "Sogni d'oro", desc: "arriva all'alba senza nemmeno una svegliata" },
      { id: "per-un-piede", name: "Per un piede", desc: "arriva all'alba con tre salvataggi in extremis e al massimo due svegliate" },
      { id: "tutti-sotto", name: "Tutti sotto", desc: "quattro dormienti coperti dalle spalle ai piedi per due secondi di fila: riesce meglio a Normale e a Difficile" },
    ],
    "bandabar-best-": [   // la-banda-dei-barattoli
      { id: "gesti", name: "Cinque modi di suonare", desc: "batti, strofina, scuoti, pizzica e soffia" },
      { id: "capogiro", name: "Orso col capogiro", desc: "suona una raffica così veloce da far girare la testa a Gnocco" },
      { id: "canzone", name: "Canzone in barattolo", desc: "nel gioco libero registra una canzone e riascoltala" },
    ],
    "calzini-best-": [   // i-calzini-spaiati
      { id: "lince", name: "Occhio di lince", desc: "finisci una cesta senza scambiare nessun calzino e senza aiuti" },
      { id: "solletico", name: "Solletico al gatto", desc: "fatti ridare dal gatto il calzino che si è preso" },
      { id: "sarto", name: "Piccolo sarto", desc: "nel gioco libero fai ballare tre volte un calzino disegnato da te" },
    ],
    "codina-best-": [   // di-chi-e-la-coda
      { id: "solletico", name: "Mano di piuma", desc: "in una passeggiata trova il punto preferito di quattro animali" },
      { id: "scambio", name: "Che coda hai?", desc: "nel gioco libero scambia la coda a tre animali insieme" },
      { id: "scodinzola", name: "Tutti scodinzolano", desc: "nella foto di spalle fai muovere almeno nove code" },
    ],
    "incarotola-best-": [   // incarta-e-rotola
      { id: "a-regola-d-arte", name: "A regola d'arte", desc: "consegna tutti e quattro i pacchi, almeno tre con la strada più corta e senza orme" },
      { id: "senza-ripensamenti", name: "Senza ripensamenti", desc: "consegna tutti i pacchi a Difficile senza mai annullare" },
      { id: "mani-pulite", name: "Mani pulite", desc: "a Normale o Difficile, consegna tutti i pacchi senza perdere un foglio nella marmellata e con almeno due a regola d'arte" },
    ],
    "nanna-best-": [   // buonanotte-bosco
      { id: "piano", name: "Piano piano", desc: "abbassa una luce con un dito solo, senza fermarti, in cinque secondi o più" },
      { id: "coro", name: "Coro di ronfi", desc: "quando dormono tutti, senti russare le cinque tane" },
      { id: "lucine", name: "Buio nel bosco", desc: "nel bosco sveglio spegni tutte le lucine di una pagina" },
    ],
    "pozze-best-": [   // pozzanghere
      { id: "altissimo", name: "Fin sopra le nuvole", desc: "tieni premuto fino in fondo e fai il salto più alto" },
      { id: "arcobaleno", name: "Arcobaleno intero", desc: "torna a casa con tutti e sei i colori" },
      { id: "concerto", name: "Concerto bagnato", desc: "nel gioco libero fai dodici salti di fila sulle pozze musicali" },
    ],
    "finefetta-best-": [   // sottile-per-favore
      { id: "giornale", name: "Ci si legge il giornale", desc: "taglia 12 veli perfetti di fila, anche con altre fette in mezzo" },
      { id: "etto", name: "Niente per Etto", desc: "finisci un turno senza nemmeno una fetta troppo grossa" },
      { id: "spago", name: "Di spago buono", desc: "togli 6 spaghi di fila al primo colpo" },
    ],
    "bagnetto-best-": [   // il-bagnetto
      { id: "cresta", name: "Cresta da re", desc: "ammucchia la schiuma fin sopra la testa" },
      { id: "bolle", name: "Scoppiabolle", desc: "scoppia venti bolle in un bagnetto solo" },
      { id: "prato", name: "Tutti al sole", desc: "scopri la sorpresa di otto animali diversi" },
    ],
    "trenoconta-best-": [   // il-trenino-conta
      { id: "fischio", name: "In partenza!", desc: "fai partire il treno al primo fischio in quattro stazioni di fila" },
      { id: "lucciole", name: "Sveglia, lucciole", desc: "in una galleria con almeno cinque cose, accendile tutte tu" },
      { id: "paese", name: "Il paese si riempie", desc: "porta sei cose diverse nel paese dei binari (anche in giorni diversi)" },
    ],
    "ballatronco-best-": [   // balla-sul-tronco
      { id: "asciutto", name: "Asciutto come un biscotto", desc: "vinci un torneo senza cadere e seguendo tutte le loro spinte" },
      { id: "dopo", name: "Prego, dopo di lei", desc: "sei tuffi con la loro spinta nello stesso torneo" },
      { id: "splash", name: "Su, giù, splash", desc: "butta giù un avversario in meno di 5 secondi" },
    ],
    "sismomaestra-best-": [   // il-sismografo-della-maestra
      { id: "tre-cerchi-un-punto", name: "Tre cerchi, un punto", desc: "nella settimana, metti la puntina a non più di 2 km dall'epicentro vero, senza aiuti e senza rileggere" },
      { id: "il-rullo-storto", name: "Il rullo storto", desc: "a Difficile, metti da parte la stazione col rullo storto prima di tracciare il suo cerchio, e poi segna l'epicentro" },
      { id: "diploma-del-sismografo", name: "Il diploma del sismografo", desc: "supera tutte e 39 le prove della scuola" },
    ],
    "chiavolta-best-": [   // la-chiave-di-volta
      { id: "nemmeno-un-sasso-di-troppo", name: "Nemmeno un sasso di troppo", desc: "nel cantiere, a Normale o a Difficile, al primo colpo costruisci un arco che tiene con buon margine e con la spesa più bassa possibile" },
      { id: "tutti-in-piedi", name: "Tutti in piedi", desc: "finisci un cantiere a Normale o a Difficile con ogni lavoro riuscito e nemmeno un crollo" },
      { id: "come-pende-la-catena", name: "Come pende la catena", desc: "nella valle libera, togli il legno a una catenaria senza carichi, spessa al massimo un cinquantesimo della luce, e falla restare su" },
    ],
    "tieniombr-best-": [   // tieni-l-ombrello
      { id: "piega", name: "Neanche una piega", desc: "tre discese senza botte né tulipani" },
      { id: "fiato", name: "Tutto d'un fiato", desc: "riapri nell'ultimo quarto dell'arancio in cinque picchiate di fila" },
      { id: "riservato", name: "Posto riservato", desc: "atterra tre volte sulla panchina nella stessa partita" },
    ],
    "officinaparole-best-": [   // l-officina-delle-parole
      { id: "famiglia", name: "Tutta la famiglia", desc: "trova tutte le parole di una radice e completa un ramo dell'albero, anche in partite diverse" },
      { id: "diploma", name: "Il diploma sopra la morsa", desc: "supera tutte e 48 le prove della Scuola dei pezzi" },
      { id: "occhio", name: "Mai cascato", desc: "finisci una giornata rispondendo bene a tutti i falsi amici" },
    ],
    "piselliconv-best-": [   // i-piselli-del-convento
      { id: "un-reincrocio-e-basta", name: "Un reincrocio e basta", desc: "nella stagione, scopri che cosa porta la 1 con una semina sola, incrociandola con una pianta che mostra le forme recessive, e di' «sicuro» a ragione" },
      { id: "parola-di-registro", name: "Parola di registro", desc: "finisci una stagione a Normale o a Difficile con almeno tre richieste in cui hai detto «sicuro», e nessuna sbagliata" },
      { id: "diploma-dell-orto", name: "Il diploma dell'orto", desc: "supera tutte e 40 le prove della scuola dell'orto" },
    ],
    "docciascoz-best-": [   // doccia-scozzese
      { id: "bucato", name: "Bucato? Quale bucato?", desc: "compensa tre guasti nella stessa partita" },
      { id: "acquainbocca", name: "Acqua in bocca", desc: "lava tutti e sei i clienti senza un urlo" },
      { id: "strofa", name: "Tutta la strofa", desc: "lava la cantante senza lasciarla mai fuori dalla fascia più di mezzo secondo (è in fila circa tre volte su quattro)" },
    ],
    "gocciatorna-best-": [   // la-goccia-che-torna
      { id: "salto-secco", name: "Salto secco", desc: "nel giro libero, a Normale o Difficile, accontenta una richiesta passando da ghiaccio a vapore senza diventare acqua" },
      { id: "appuntamento", name: "Appuntamento fra sessant'anni", desc: "nella storia, entra nel ghiacciaio nel 1929 ed esci dal ghiaccio davanti ad Ada nel 1990" },
      { id: "nessuna-sete", name: "Nessuno ha più sete", desc: "a Difficile, accontenta tutte e sette le richieste di un giro" },
    ],
    "meteopaese-best-": [   // la-meteorologa-del-paese
      { id: "atlante-in-tasca", name: "L'atlante in tasca", desc: "riconosci tutti e dieci i generi di nuvole, anche in partite diverse" },
      { id: "settanta-e-settanta", name: "Settanta e settanta", desc: "finisci le quattro feste a Normale o a Difficile con la mano tarata e almeno 8 numeri lontani dal 50 di 20 punti o più" },
      { id: "diploma-di-nuvole", name: "Diploma di nuvole", desc: "supera tutte e 40 le prove della Scuola delle nuvole" },
    ],
    "tappetone-best-": [   // tutti-a-letto-grand-hotel
      { id: "tris", name: "Tre in un'onda", desc: "manda a letto tre ospiti con una sola onda" },
      { id: "ondasuonda", name: "Onda su onda", desc: "manda a letto un ospite con due onde sommate" },
      { id: "velluto", name: "Silenzio di velluto", desc: "finisci tutti e quattro i piani senza guai" },
    ],
    "giropiatti-best-": [   // il-giro-dei-piatti
      { id: "a-coperchio-chiuso", name: "A coperchio chiuso", desc: "a Normale o Difficile, porta a casa un piatto col primo indizio e basta, senza aiuti" },
      { id: "tavola-lunga", name: "La tavola lunga", desc: "in un solo giro, riconosci i piatti di almeno nove regioni diverse" },
      { id: "pace-a-tavola", name: "Pace a tavola", desc: "in «Da noi si fa così», metti d'accordo tutti e dodici i piatti" },
    ],
    "canebordo-best-": [   // il-cane-del-capitano
      { id: "i-piedi-mai", name: "I piedi mai", desc: "in una notte di guardia a Difficile, risolvi al primo colpo e con le prove annusate un caso con la giacca prestata" },
      { id: "naso-diplomato", name: "Naso diplomato", desc: "supera tutte e 32 le prove della Scuola di fiuto" },
      { id: "tengo-dritta", name: "Tengo dritta la nave", desc: "nella cuccia dei ricordi, capisci con certezza che cosa vuol dire il tuo nome" },
    ],
    "imbizzarrito-best-": [   // idrante-imbizzarrito
      { id: "fiori", name: "Pollice verde", desc: "fai fiorire tre aiuole con la stessa presa" },
      { id: "domatore", name: "Domatore", desc: "agguanta il tubo al volo cinque volte di fila" },
      { id: "tranquillo", name: "Pranzo tranquillo", desc: "finisci un pranzo a Difficile senza reclami" },
    ],
    "smarriti-best-": [   // l-ufficio-oggetti-smarriti
      { id: "guanti-appaiati", name: "Guanti appaiati", desc: "nell'Anno allo sportello, fai tornare a casa insieme il guanto destro e il sinistro" },
      { id: "giornata-muta", name: "Giornata muta", desc: "in una settimana a Normale o Difficile, chiudi una giornata da almeno due visite tutte giuste senza fare nemmeno una domanda" },
      { id: "ultimo-scaffale", name: "L'ultimo scaffale", desc: "risolvi il caso 32 al primo colpo e senza aiuti" },
    ],
    "veroquasi-best-": [   // vero-falso-o-quasi
      { id: "non-ci-casco-piu", name: "Non ci casco più", desc: "in una visita, controlla bene una meraviglia che la volta prima avevi sbagliato" },
      { id: "parola-di-troppo", name: "La parola di troppo", desc: "finisci una visita con almeno tre quasi e stacca sempre la tessera giusta" },
      { id: "a-mani-vuote", name: "A mani vuote", desc: "finisci una visita a Normale o Difficile senza lente e senza custode, con almeno nove risposte giuste" },
    ],
    "leccacono-best-": [   // lecca-prima-che-coli
      { id: "ottavio", name: "Buon appetito, Ottavio", desc: "fai cadere una pallina in testa al bassotto" },
      { id: "tripla", name: "Tre in una", desc: "prendi una goccia tripla nell'ultimo mezzo secondo" },
      { id: "pianista", name: "Mano da pianista", desc: "finisci tre coni senza una macchia" },
    ],
    "miramare-best-": [   // la-pensione-miramare
      { id: "finestra-delle-tre", name: "La finestra delle tre", desc: "nella Stagione porta fino in fondo la storia della lampada accesa e del treno di notte" },
      { id: "notte-perfetta", name: "Notte perfetta", desc: "in una settimana a Normale o Difficile, chiudi una notte con almeno tre incontri e tutti gli ospiti sereni" },
      { id: "tutta-la-casa", name: "Tutta la casa", desc: "risolvi senza aiuti l'ultimo foglio del quadro delle chiavi" },
    ],
    "occhioecroce-best-": [   // a-occhio-e-croce
      { id: "ago-fermo", name: "L'ago non si muove", desc: "alla fiera, dai tre stime giuste di fila con tre strumenti diversi" },
      { id: "occhio-per-tutto", name: "Occhio per tutto", desc: "in una sola fiera dai una stima giusta con sei strumenti diversi" },
      { id: "senza-appigli", name: "Tutto di testa tua", desc: "finisci una fiera a Normale o Difficile senza aprire appigli, con almeno otto stime buone" },
    ],
    "arenaestate-best-": [   // l-arena-d-estate
      { id: "sette-anni", name: "Sette anni", desc: "nell'Ultima estate fai tornare a parlarsi Cesira e Gualtiero, fino in fondo" },
      { id: "nessuno-zitto", name: "Nessuno zitto", desc: "in una settimana a Normale o Difficile, chiudi una sera in cui ogni spettatore ha parlato con qualcuno" },
      { id: "tutto-esaurito", name: "Tutto esaurito", desc: "risolvi senza aiuti le quattro serate dell'ultimo capitolo del quaderno" },
    ],
    "gattogrembo-best-": [   // il-gatto-in-grembo
      { id: "fusa", name: "Fusa", desc: "chiudi una serata con almeno sette faccende senza svegliare mai Budino" },
      { id: "sogno", name: "Corri nel sogno", desc: "finisci una faccenda muovendo la mano solo mentre Budino sogna" },
      { id: "nove", name: "Tutto a portata di mano", desc: "finisci nove faccende in una serata" },
    ],
    "centanni-best-": [   // la-casa-di-cent-anni
      { id: "da-un-secolo-all-altro", name: "Da un secolo all'altro", desc: "esaudisci un desiderio del 2020 grazie a qualcosa che hai fatto nel 1920" },
      { id: "sera-senza-sospiri", name: "Sera senza sospiri", desc: "in una sera a Normale o Difficile esaudisci tutti i desideri di tutte e quattro le case" },
      { id: "due-verita", name: "Due verità", desc: "trova tutti e due i finali di cinque storie" },
    ],
    "lineatempo-best-": [   // la-linea-del-tempo
      { id: "filo-intero", name: "Bucato steso", desc: "arriva in fondo a un filo lungo con almeno una molletta rimasta" },
      { id: "per-un-soffio", name: "Per un soffio", desc: "senza indizi, appendi la cartolina giusta fra due vicine distanti meno di 25 anni (a Normale o Difficile)" },
      { id: "cento-cartoline", name: "Cento cartoline", desc: "raccogli cento cartoline diverse nel cassetto" },
    ],
    "assemblea-best-": [   // l-assemblea-di-condominio
      { id: "basta-l-ordine", name: "Basta l'ordine", desc: "in un anno a Normale o Difficile raggiungi due obiettivi senza favori e senza aiuti" },
      { id: "cinque-su-cinque", name: "Cinque su cinque", desc: "raggiungi tutti e cinque gli obiettivi di un anno a Normale o Difficile" },
      { id: "verbali-immacolati", name: "Verbali immacolati", desc: "prendi tre stelle in tutti i cinque verbali di uno stesso capitolo del libro" },
    ],
    "stagno-best-": [   // lo-stagno-in-equilibrio
      { id: "fin-laggiu", name: "Fin laggiù", desc: "in un anno a Difficile prevedi senza sbagli e senza aiuti una catena che arriva ad almeno quattro fili di distanza" },
      { id: "occhio-lungo", name: "Occhio lungo", desc: "finisci un anno a Normale o Difficile senza una previsione sbagliata e senza aiuti" },
      { id: "porta-aperta", name: "Uno stagno che si regge", desc: "nel tuo stagno tieni almeno dodici abitanti in equilibrio per otto stagioni di fila" },
    ],
    "grancrollo-best-": [   // il-gran-crollo
      { id: "mille", name: "Mille tessere", desc: "fai cadere mille tessere in tutto, contando tutte le partite" },
      { id: "fiato", name: "Fiato corto", desc: "fai suonare il gong con meno di 5 di spinta rimasta" },
      { id: "quattro", name: "A quattro mani", desc: "fai arrivare due file sul gong nello stesso istante" },
    ],
    "spazzaneve-best-": [   // lo-spazzaneve
      { id: "fresca-di-lama", name: "Fresca di lama", desc: "in una stagione a Normale o Difficile fai passare qualcuno su una strada pulita da due minuti al massimo" },
      { id: "paese-sveglio", name: "Il paese è sveglio", desc: "in una stagione a Normale o Difficile arriva alle 7 con almeno l'85% delle strade aperte" },
      { id: "nessuno-a-piedi", name: "Nessuno a piedi", desc: "finisci una stagione a Normale o Difficile con tutte le richieste servite e senza aiuti" },
    ],
    "piastrelle-best-": [   // il-piastrellista
      { id: "tre-forme-un-punto", name: "Tre forme, un punto", desc: "chiudi un giro d'angolo con almeno tre forme diverse al primo colpo, senza aiuti e senza togliere pezzi" },
      { id: "nemmeno-un-ritaglio", name: "Nemmeno un ritaglio", desc: "finisci una settimana a Normale o Difficile con il massimo di «poco spreco» in tutti e sette i lavori" },
      { id: "pavimento-firmato", name: "Pavimento firmato", desc: "nel pavimento libero inventa un modulo senza buchi con almeno quattro forme e tre colori, poi guardalo in una stanza" },
    ],
    "codamucca-best-": [   // coda-di-mucca
      { id: "cinque", name: "Cinque in un colpo", desc: "scaccia una nuvola di zanzare intera con un colpo solo" },
      { id: "fruste", name: "Domatrice di fruste", desc: "fai dieci schiocchi a segno di fila" },
      { id: "cappello", name: "Giù il cappello", desc: "fai volare il cappello di Firmino" },
    ],
    "scavo-best-": [   // lo-scavo
      { id: "dal-basso-in-alto", name: "Dal basso in alto", desc: "in una campagna a Difficile metti in ordine un campo di almeno sette unità senza errori e senza aiuti" },
      { id: "mano-ferma", name: "Mano ferma", desc: "in una campagna a Normale o Difficile ricalca il bordo di un taglio senza mai uscire dalla linea e senza aiuti" },
      { id: "vetrina-piena", name: "La vetrina piena", desc: "porta al museo trenta reperti diversi" },
    ],
    "pneumatica-best-": [   // posta-pneumatica
      { id: "tutto-al-contrario", name: "Tutto al contrario", desc: "con una sola spinta fai arrivare tutte le capsule, almeno due, e nessuna alla persona giusta" },
      { id: "cinque-soffi", name: "Cinque soffi, cinque consegne", desc: "in un turno a Normale o Difficile consegna cinque palazzi di fila alla prima spinta e senza aiuti" },
      { id: "trenta-finestre", name: "Trenta finestre", desc: "accendi trenta finestre nel palazzo" },
    ],
    "saltacorda-best-": [   // la-corda-la-giri-tu
      { id: "cena", name: "È pronto!", desc: "arriva alla fine della cena senza consumare nemmeno un groviglio" },
      { id: "doppia", name: "Doppia sotto la rana", desc: "fai tre doppi giri in una partita, sotto le ombre d'oro" },
      { id: "finta", name: "Non ci casco", desc: "lascia perdere sei saltelli a vuoto di fila, a Normale o Difficile" },
    ],
    "rovescio-best-": [   // il-film-al-rovescio
      { id: "buona-la-prima", name: "Buona la prima!", desc: "finisci una giornata a Normale o Difficile senza inceppare mai la pellicola e senza aiuti" },
      { id: "due-montaggi", name: "Due montaggi, un film", desc: "in cineteca monta lo stesso film in due ordini diversi, tutti e due giusti" },
      { id: "ventiquattro-al-secondo", name: "Ventiquattro al secondo", desc: "guarda fino in fondo ventiquattro film diversi della cineteca" },
    ],
    "virgola-best-": [   // la-virgola-del-re
      { id: "due-paesi", name: "Due paesi, una frase", desc: "a Normale o a Difficile scrivi al primo colpo e senza aiuti tutti i cartelli doppi di una giornata" },
      { id: "staffetta-lampo", name: "Staffetta lampo", desc: "a Normale o a Difficile spedisci i tre cartelli della staffetta in tempo, al primo colpo e senza aiuti" },
      { id: "archivio-storto", name: "L'archivio storto", desc: "raccogli venti ordinanze andate storte diverse: sbagliando s'impara, e si ride" },
    ],
    "biscbungee-best-": [   // biscotti-col-bungee
      { id: "zenzero", name: "Coraggio, zenzero", desc: "fai un tuffo perfetto col pan di zenzero, che esita prima di saltare" },
      { id: "cintura", name: "Fino alla cintura", desc: "azzecca la profondità cinque volte di fila" },
      { id: "briciola", name: "Ultima briciola", desc: "fai tre «Al limite» in una partita, alla cintura o quasi" },
    ],
    "capotreno-best-": [   // il-capotreno-dei-verbi
      { id: "andata-e-ritorno", name: "Andata e ritorno", desc: "in un turno a Normale riscrivi tutti e due i racconti al primo fischio e senza aiuti" },
      { id: "coincidenza-perfetta", name: "Coincidenza perfetta", desc: "in un turno a Difficile prendi tutte e due le coincidenze dei «se» al primo fischio e senza aiuti" },
      { id: "museo-dei-pasticci", name: "Il museo dei pasticci", desc: "combina sei pasticci diversi in stazione: sbagliando s'impara" },
    ],
    "scalpellino-best-": [   // lo-scalpellino-di-roma
      { id: "mano-ferma", name: "Mano ferma", desc: "in una giornata a Normale o Difficile finisci tre scritte giuste con la mano almeno al 90% e centrate alla perfezione" },
      { id: "neanche-una-scheggia", name: "Neanche una scheggia", desc: "chiudi una giornata a Normale o Difficile con dieci ordini giusti al primo colpo e il marmo di scorta intatto" },
      { id: "quindici-segni", name: "Quindici segni", desc: "nella Lastra libera incidi il numero più lungo che si possa scrivere con la regola di scuola" },
    ],
    "strabordi-best-": [   // chiudi-quella-valigia
      { id: "unfiato", name: "Tutta d'un fiato", desc: "chiudi un bagaglio, dopo il beauty, senza mai fermarti più di un secondo" },
      { id: "calzino", name: "Nemmeno un calzino", desc: "chiudi sei bagagli in una partita senza incastrare mai la cerniera" },
      { id: "lampadario", name: "Biancheria sul lampadario", desc: "fai scoppiare una valigia" },
    ],
    "boccone-best-": [   // il-viaggio-di-un-boccone
      { id: "a-testa-in-giu", name: "Anche a testa in giù", desc: "in un pasto a Normale o Difficile porta tutti i bocconi allo stomaco senza un errore, in qualunque posizione sia Andrea" },
      { id: "nemmeno-una-briciola", name: "Nemmeno una briciola", desc: "in un pasto a Normale o Difficile fai arrivare al corpo almeno il 95% di zuccheri, proteine e grassi" },
      { id: "gran-galateo", name: "Gran galateo", desc: "a Difficile e senza aiuti finisci il crasso senza errori: quasi tutta la fibra ai batteri, l'aria solo quando non c'è nessuno, il bagno al momento giusto" },
    ],
    "leve-best-": [   // leve-e-carrucole
      { id: "con-un-dito", name: "Con un dito", desc: "nel Banco libero alza almeno 300 kg con 50 N o meno, senza contrappeso" },
      { id: "giusto-giusto", name: "Giusto giusto", desc: "in una partita a Normale o Difficile finisci sette lavori al primo colpo, senza aiuti e con la macchina più semplice che basta (l'altalena non conta)" },
      { id: "nemmeno-un-tonfo", name: "Nemmeno un tonfo", desc: "in una partita a Normale o Difficile finisci tutti e dieci i lavori al primo colpo" },
    ],
    "falegname-best-": [   // il-metro-del-falegname
      { id: "taglia-una", name: "Misura due, taglia una", desc: "in una partita a Normale o Difficile finisci cinque lavori di fila al primo colpo, precisi, senza aiuti e senza sprecare legno" },
      { id: "nemmeno-un-asse", name: "Nemmeno un'asse di troppo", desc: "a Difficile costruisci la libreria al primo colpo prendendo in magazzino il minor numero possibile di assi" },
      { id: "mobile-mio", name: "Il mobile l'ho fatto io", desc: "nel Banco libero costruisci un mobile di almeno otto pezzi con tre ripiani, e che non balli niente" },
    ],
    "baita-best-": [   // la-baita-al-buio
      { id: "nemmeno-un-filo", name: "Nemmeno un filo sprecato", desc: "in una partita a Normale o Difficile finisci cinque lavori al primo colpo, senza aiuti e senza usare un filo in più del necessario" },
      { id: "naso-fino", name: "Naso fino", desc: "in una partita a Difficile trova al primo colpo e senza aiuti tutti e due i guasti della notte" },
      { id: "baita-in-festa", name: "La baita in festa", desc: "nel Banco libero tieni accese insieme sei lampadine piccole, tutte a luce piena e senza corto circuito" },
    ],
    "gomitolo-best-": [   // il-gomitolo
      { id: "trapezista", name: "Trapezista", desc: "aggancia il filo tre volte di fila senza mai toccare terra" },
      { id: "bottoniera", name: "La bottoniera", desc: "trova tutti e tre i bottoni in sei livelli dello stesso viaggio" },
      { id: "gomitolo-intero", name: "Tutto d'un filo", desc: "finisci quattro livelli di fila, nello stesso viaggio, portando a casa tutta la lana" },
    ],
    "pianeti-best-": [   // pianeti-in-cortile
      { id: "passo-esatto", name: "Al passo giusto", desc: "in una partita a Normale o Difficile pianta al primo colpo e senza aiuti un pianeta oltre il cancello (da Giove in poi) proprio al passo esatto" },
      { id: "sottosopra", name: "Sottosopra", desc: "in una partita a Difficile risolvi al primo colpo e senza aiuti due prove viste dall'emisfero sud" },
      { id: "compleanno-nettuno", name: "Il compleanno di Nettuno", desc: "in «Fallo girare» aspetta che Nettuno finisca un giro intero attorno al Sole: 165 anni" },
    ],
    "valigia-best-": [   // parole-in-valigia
      { id: "orecchio", name: "Orecchio fino", desc: "in un viaggio a Normale o Difficile dai dieci risposte di fila al primo colpo, senza aiuti" },
      { id: "falsi-amici", name: "Falsi amici, veri amici", desc: "capisci al primo colpo e senza aiuti sei falsi amici diversi (library, factory, parents…), anche in più viaggi" },
      { id: "brindisi", name: "Alla salute!", desc: "al caffè ordina «a toast» e guarda che cosa succede" },
    ],
    "resto-best-": [   // il-resto-giusto
      { id: "mano-leggera", name: "Mano leggera", desc: "in una giornata a Normale o Difficile rendi tutti i resti al primo colpo e col minor numero di pezzi possibile" },
      { id: "tondo-tondo", name: "Fa cifra tonda", desc: "in una giornata a Normale o Difficile, per due volte, chiedi gli spiccioli giusti e rendi il resto con un pezzo solo" },
      { id: "ci-si-arrangia", name: "Ci si arrangia", desc: "a Normale o Difficile, quando i pezzi più comodi sono finiti, rendi al primo colpo e senza aiuti il resto col minor numero di pezzi possibile, almeno due in più di quelli che basterebbero a cassetto pieno" },
    ],
    "divano-best-": [   // il-divano-non-passa
      { id: "comenuovo", name: "Come nuovo", desc: "finisci tre piani senza un graffio nella stessa partita" },
      { id: "permesso", name: "Permesso, signora Pina", desc: "prendi tutte e due le scorciatoie in una partita (a Normale o Difficile)" },
      { id: "pianissimo", name: "Pianissimo", desc: "porta il pianoforte fino in cima al piano con al massimo due urti (a Normale o Difficile)" },
    ],
    "erborista-best-": [   // la-bilancia-dell-erborista
      { id: "tre-a-mente", name: "Tre a mente", desc: "in una giornata a Normale o Difficile di' al primo colpo il peso di tre ordini da almeno tre passi, senza toccare niente" },
      { id: "anche-l-altra", name: "Già che ci siamo", desc: "in un ordine con due bilance scopri il peso di tutte e due le erbe prima di aprire il sacchetto" },
      { id: "passi-contati", name: "Passi contati", desc: "servi tutti e dieci i clienti col minor numero di passi, senza aiuti e senza tentativi, a Normale o Difficile" },
    ],
    "scopone-best-": [   // scopone-scientifico
      { id: "scopa-d-oro", name: "Scopa d'oro", desc: "fai tu una scopa che porta a casa il settebello" },
      { id: "tre-scope", name: "Pavimento lucido", desc: "fai tu tre scope nella stessa smazzata" },
      { id: "quattro-su-quattro", name: "Quattro su quattro", desc: "con il compagno prendi carte, denari, settebello e primiera nella stessa smazzata" },
    ],
    "bottegamaschere-best-": [   // la-bottega-delle-maschere
      { id: "orecchio", name: "Orecchio fino", desc: "a Difficile, accontenta un cliente in tutto quello che ha detto e lasciato capire, senza chiedere pareri" },
      { id: "conpoco", name: "Con poco", desc: "da Normale in su, consegna una maschera da almeno 90 su 100 con un colore solo e un ornamento al massimo" },
      { id: "fila", name: "Tutti in fila", desc: "nella bottega libera, porta in piazza insieme almeno quattro maschere della parete" },
    ],
    "chiudiscatola-best-": [   // chiudi-la-scatola
      { id: "chiusa", name: "Toc!", desc: "chiudi una scatola" },
      { id: "mano-ferma", name: "Mano ferma", desc: "chiudi una scatola con almeno quattro scelte, tutte giuste" },
      { id: "dodici", name: "La dozzina", desc: "chiudi una scatola da dodici sportelli, a Difficile" },
    ],
    "dentdrago-best-": [   // dentista-dei-draghi
      { id: "sorriso", name: "Sorriso smagliante", desc: "pulisci la bocca intera a tutti e tre i pazienti di una partita" },
      { id: "baffo", name: "A un pelo dal baffo", desc: "esci sul filo di fumo cinque volte di fila" },
      { id: "finte", name: "Non ci casco", desc: "riconosci tre finte in una partita, continuando a strofinare (a Normale o Difficile)" },
    ],
    "burraco-best-": [   // burraco
      { id: "al-volo", name: "Al volo", desc: "prendi tu il pozzetto al volo, calando tutte le carte senza scartare" },
      { id: "pulito", name: "Mani pulite", desc: "porti tu un gioco a burraco pulito, senza matte" },
      { id: "a-secco", name: "Restano a secco", desc: "chiudi tu la smazzata prima che gli avversari prendano il pozzetto" },
    ],
    "iltelaio-best-": [   // il-telaio
      { id: "primo", name: "Al primo colpo", desc: "a Normale o a Difficile, consegna un tessuto perfetto senza disfare niente e senza aiuti (le riparazioni non contano)" },
      { id: "gallina", name: "Zampa di gallina", desc: "fai nascere il pied-de-poule sul telaio libero" },
      { id: "quaderno", name: "Mezzo quaderno", desc: "raccogli 9 motivi su 18 nel quaderno" },
    ],
    "cinemacarta-best-": [   // il-cinema-di-carta
      { id: "mano", name: "Tutto a mano", desc: "consegna un corto da almeno 85 su 100 senza usare ritagli" },
      { id: "prima", name: "Buona la prima", desc: "nella stessa stagione, tre corti da almeno 90 su 100 alla prima proiezione" },
      { id: "lungo", name: "Lungometraggio", desc: "proietta un blocchetto libero con almeno 12 fogli tutti diversi" },
    ],
    "zberta-best-": [   // la-palla-di-zia-berta
      { id: "musica", name: "Musica intatta", desc: "butta giù il 100% di un cantiere col pianoforte ancora intero" },
      { id: "giostra", name: "Giro di giostra", desc: "fai fare alla gru due giri completi, con la palla che le torna addosso a tutta velocità" },
      { id: "venti", name: "Venti in un botto", desc: "fai un crollo a catena da 20 blocchi" },
    ],
    "diariostrappato-best-": [   // il-diario-strappato
      { id: "primo", name: "Cucito e basta", desc: "in una serata, rilega un diario medio o lungo al primo colpo, senza aiuti e senza fili rossi" },
      { id: "bugie", name: "Bugie ben raccontate", desc: "leggi con «Rileggi» cinque versioni che non tornano in una sola serata" },
      { id: "sola", name: "Abelarda può dormire", desc: "finisci la serata senza chiedere aiuti e senza farti rilegare un diario" },
    ],
    "formicaio-best-": [   // il-formicaio
      { id: "asciutto", name: "Al riparo dalla pioggia", desc: "passa un temporale con le porte aperte e almeno cinque camere, senza che se ne allaghi nessuna" },
      { id: "vetrina", name: "Tesori del giardino", desc: "trova quattro cose sepolte in una sola annata" },
      { id: "volo", name: "Un cielo di ali", desc: "fai partire almeno dodici alate la sera del volo" },
    ],
    "radiopaese-best-": [   // pronto-radio-paese
      { id: "tutti", name: "Cinque su cinque", desc: "porta a buon fine tutte e cinque le storie di una settimana" },
      { id: "memoria", name: "Orecchio di paese", desc: "ricorda tutti i dettagli che servono in una settimana, almeno due" },
      { id: "acqua", name: "Acqua in bocca", desc: "rispetta per una settimana intera chi vuole la diretta e chi no, almeno sei volte" },
    ],
    "rigattiere-best-": [   // il-rigattiere
      { id: "storie", name: "Quattro storie, una settimana", desc: "a Normale o Difficile, porta a termine tutte e quattro le storie della settimana" },
      { id: "mani", name: "Mani d'oro", desc: "fai sedici restauri perfetti in una stagione, senza togliere patina" },
      { id: "sincero", name: "Pane al pane", desc: "in una stagione vendi tre imitazioni dicendo che lo sono, senza mai una bugia" },
    ],
    "etciu-best-": [   // etciu-zenzero
      { id: "piedi-per-aria", name: "Piedi per aria", desc: "sali di 30 metri senza toccare terra (rimbalzare sulle tende gonfie è permesso)" },
      { id: "due-piccioni", name: "Due piccioni", desc: "porta il moltiplicatore del doppio lavoro a ×6" },
      { id: "brodo-caldo", name: "Brodo caldo", desc: "arriva dalla nonna con tutti i cuori" },
    ],
    "falsario-best-": [   // il-falsario
      { id: "occhio", name: "Occhio clinico", desc: "a Normale o Difficile, una perizia perfetta quando un solo foglio è vero" },
      { id: "filo", name: "Il bandolo della matassa", desc: "nomina il falsario al primo colpo dopo aver risolto almeno quattro casi" },
      { id: "solo", name: "Senza chiedere a Ersilia", desc: "risolvi tutti e cinque i casi e trova il falsario senza usare nessun consiglio" },
    ],
    "corriera-best-": [   // la-corriera-delle-sei
      { id: "cima", name: "Tutti al capolinea", desc: "porta fino in fondo tutte e cinque le storie di una settimana" },
      { id: "velluto", name: "Guida di velluto", desc: "una settimana intera di fermate dolci, frenando sempre tu" },
      { id: "memoria", name: "Memoria da autista", desc: "ricorda tutti i dettagli che servono in una settimana, almeno tre" },
    ],
    "identikit-best-": [   // l-identikit
      { id: "ritratto", name: "Ritratto parlante", desc: "a Normale o Difficile, un disegno senza neanche un errore e la persona giusta al primo colpo" },
      { id: "orecchio", name: "Orecchio fino", desc: "capisci gli inghippi di tutti i testimoni con una domanda avanzata, e riconosci la persona al primo colpo" },
      { id: "archivio", name: "Archivio chiuso", desc: "trova la persona giusta in tutti e cinque i casi di una partita" },
    ],
    "tovaglia-best-": [   // via-la-tovaglia
      { id: "filo", name: "Sul filo dell'oro", desc: "salva 4 oggetti nella fascia d'oro in una sola tavola (a Normale o Difficile)" },
      { id: "sonni", name: "Sonni tranquilli", desc: "tre tavole col gatto senza svegliarlo, nella stessa partita" },
      { id: "branzino", name: "Branzino volante", desc: "fai finire il branzino in testa allo zio" },
    ],
    "fantasma-best-": [   // il-fantasma-timido
      { id: "domino", name: "Effetto domino", desc: "cinque catene di trucchi in una notte sola" },
      { id: "sospiro", name: "Nemmeno un sospiro", desc: "manda via due scocciatori nella stessa notte, a Normale o Difficile, senza farti vedere e senza svegliare nessuno" },
      { id: "casa", name: "Casa libera", desc: "manda via tutti gli scocciatori di una partita" },
    ],
    "colorafatt-best-": [   // colora-la-fattoria
      { id: "viva", name: "È vivo!", desc: "finisci un disegno e guardalo staccarsi dal foglio" },
      { id: "amici", name: "Otto amici in fattoria", desc: "manda a vivere nella fattoria otto disegni diversi" },
      { id: "occhio", name: "Occhio di talpa", desc: "finisci tre pagine del fattore di fila senza nemmeno una sciacquata" },
    ],
    "fumetto-best-": [   // fumetto-in-quattro-vignette
      { id: "primabuona", name: "Buona la prima", desc: "a Normale o Difficile, tutte e sei le strisce giuste alla prima consegna e senza aiuti" },
      { id: "taccuino", name: "Taccuino pieno", desc: "scopri tutte le 25 regole del quartiere" },
      { id: "album", name: "Autore da edicola", desc: "metti cinque strisce nell'album" },
    ],
    "secchiello-best-": [   // il-secchiello-delle-forme
      { id: "fila", name: "Otto di fila", desc: "infila otto forme di fila al primo tentativo" },
      { id: "solletico", name: "Il solletico", desc: "tocca tutti i pezzi di una costruzione finita" },
      { id: "costruttore", name: "Piccolo costruttore", desc: "fai sei costruzioni diverse (anche in giorni diversi)" },
    ],
    "lanterne-best-": [   // lanterne-sul-fiume
      { id: "mano", name: "Per mano", desc: "accendi un posto con due lanterne che si sono unite sull'acqua" },
      { id: "carezza", name: "Una carezza all'acqua", desc: "porta a destinazione tre biglietti di fila con non più di un'onda ciascuno" },
      { id: "paese", name: "Nessuna finestra buia", desc: "accendi tutto il paese in una serata a Normale o Difficile" },
    ],
    "pentagramma-best-": [   // note-sul-pentagramma
      { id: "filo", name: "Tutto d'un filo", desc: "suona un brano intero a tempo senza sbagliare una nota" },
      { id: "equilibrio", name: "In equilibrio", desc: "dopo che il carillon si è fermato, riparti e chiudi una frase intera" },
      { id: "diploma", name: "Diploma di carillon", desc: "finisci le dieci tappe del corso con almeno l'80% di note giuste" },
    ],
    "fette-best-": [   // pizze-a-fette
      { id: "unico", name: "Un taglio per tutti", desc: "servi giusta al primo colpo una fila di almeno tre clienti con frazioni diverse, tagliando una pizza una volta sola" },
      { id: "pulito", name: "Nemmeno una briciola", desc: "chiudi un giro con almeno due pizze senza avanzi e senza errori" },
      { id: "serata", name: "Comande perfette", desc: "finisci una serata intera senza errori e senza lampadina, a Normale o Difficile" },
    ],
    "cuscini-best-": [   // battaglia-di-cuscini
      { id: "volo", name: "Preso al volo", desc: "butta giù dal letto qualcuno colpendolo mentre è in aria" },
      { id: "bilico", name: "In punta di piedi", desc: "salvati dal bordo del letto e vinci quel round" },
      { id: "nonna", name: "Ai miei tempi…", desc: "batti Nonna Iole senza mai cadere, a Normale o Difficile" },
    ],
    "tressette-best-": [   // tressette
      { id: "cappotto", name: "Cappotto", desc: "in una mano prendete tutte e dieci le prese" },
      { id: "napoletana", name: "Napoletana in tasca", desc: "in una mano fai presa tu con asso, due e tre dello stesso seme" },
      { id: "asso-ultima", name: "Asso all'ultima", desc: "fai tu l'ultima presa della mano con dentro un asso degli avversari" },
    ],
    "braccio-best-": [   // braccio-di-ferro
      { id: "ribaltone", name: "Per un soffio", desc: "vinci un incontro del torneo dopo essere arrivato a un soffio dal cuscino avversario" },
      { id: "muro", name: "Muro di gomma", desc: "para quattro strappi in un solo incontro del torneo, e vincilo" },
      { id: "sagra", name: "La sagra è tua", desc: "batti tutti e sette gli avversari a Normale o Difficile" },
    ],
    "rodeo-best-": [   // rodeo-dei-carrelli
      { id: "spesa", name: "Spesa perfetta", desc: "lista completa al gong, niente fuori lista e nessun uovo rotto" },
      { id: "anguria", name: "Anguria acrobatica", desc: "prendi un'anguria su due ruote" },
      { id: "vigile", name: "Il vigile non mi ha visto", desc: "arriva al gong dopo almeno 2 vigili, senza toccarne nessuno" },
    ],
    "organetto-best-": [   // organetto-di-barberia
      { id: "velluto", name: "Mano di velluto", desc: "una giornata intera a Normale o Difficile senza strappi e col passo giusto nove volte su dieci" },
      { id: "registri", name: "Tutti i registri", desc: "tira al momento giusto tutti i registri di una giornata, a Normale o Difficile" },
      { id: "autore", name: "Rotolo d'autore", desc: "porta al giardino un rotolo forato da te e raccogli almeno metà dei soldi della piazza" },
    ],
    "cucu-best-": [   // cucu
      { id: "matto", name: "Passa il Matto", desc: "dai il Matto a un vicino e chiudi la mano senza perdere noci" },
      { id: "intere", name: "Noci intere", desc: "vinci un tavolo senza perdere nemmeno una noce" },
      { id: "padrone", name: "Padrone dell'osteria", desc: "vinci due tavoli nella stessa serata, a Normale o Difficile" },
    ],
    "banda-best-": [   // la-banda-del-paese
      { id: "occhio", name: "Occhio al maestro", desc: "rispondi a tutti i gesti di una festa, a Normale o Difficile" },
      { id: "paese", name: "Tutto il paese in piazza", desc: "arriva in fondo alla festa con almeno 180 persone al seguito" },
      { id: "fila", name: "Senza una stecca", desc: "suona 60 note di fila" },
    ],
    "campanaro-best-": [   // campanaro-matto
      { id: "rintocco", name: "Rintocco perfetto", desc: "finisci un brano senza una nota mancata e senza un tiro fuori tempo" },
      { id: "campanone", name: "Il campanone non perdona", desc: "fai 20 Perfetto col campanone in un brano (a Normale o Difficile)" },
      { id: "piccioni", name: "Niente piccioni", desc: "finisci un brano con almeno 3 piccioni, scacciandoli tutti, senza una campana stonata né una nota mancata" },
    ],
    "impronte-best-": [   // impronte-nella-neve
      { id: "segugio", name: "Fiuto da segugio", desc: "risolvi un caso senza aiuti e senza accuse sbagliate" },
      { id: "gambero", name: "Il passo del gambero", desc: "smaschera chi ha camminato all'indietro" },
      { id: "tre", name: "Tre su tre", desc: "risolvi tutti e tre i casi di una serata" },
    ],
    "soffitta-best-": [   // la-soffitta-della-zia
      { id: "mezza", name: "Mezza candela", desc: "dalla sesta notte in poi, a Normale o Difficile, finisci una notte senza aiuti, senza ricominciare e con mezza candela" },
      { id: "scatola", name: "La scatola di Nino", desc: "trova tutti e otto i ricordi nascosti, anche in più partite" },
      { id: "stella", name: "Stella!", desc: "arriva in fondo alle otto notti in una partita sola" },
    ],
    "burattini-best-": [   // il-teatrino-dei-burattini
      { id: "platea", name: "Ride tutta la platea", desc: "fai ridere tutti e sei i bambini nella stessa scena" },
      { id: "incantati", name: "Nessuno si distrae", desc: "a Difficile, arriva alla fine di uno spettacolo senza nemmeno un bambino distratto" },
      { id: "finali", name: "Tutti i finali", desc: "trova tutti e cinque i finali di una storia" },
    ],
    "campanile-best-": [   // che-campanile-e
      { id: "cinque", name: "Occhio di falco", desc: "riconosci 5 monumenti di fila senza nemmeno un indizio" },
      { id: "regioni", name: "Venti regioni", desc: "nell'album, almeno una cartolina per ogni regione d'Italia" },
      { id: "viaggio", name: "Viaggio perfetto", desc: "indovina tutte e quattordici le tappe dello stesso viaggio" },
    ],
    "proverbi-best-": [   // quiz-dei-proverbi
      { id: "dieci", name: "Dieci di fila", desc: "rispondi bene a 10 domande di seguito nella stessa partita" },
      { id: "piazza", name: "La prova della piazza", desc: "indovina tutte e tre le domande della prova finale" },
      { id: "italia", name: "Giro d'Italia", desc: "raccogli nel quaderno proverbi di 12 regioni diverse" },
    ],
    "apicolt-best-": [   // l-apicoltore
      { id: "inverno", name: "Tutte a primavera", desc: "supera l'inverno con almeno tre famiglie, senza perderne nessuna in tutto l'anno" },
      { id: "tutti", name: "La dispensa completa", desc: "raccogli in un solo anno tutti e nove i mieli" },
      { id: "sciame", name: "Una casa per lo sciame", desc: "recupera uno sciame dalla quercia" },
    ],
    "svita-best-": [   // svita-e-smonta
      { id: "mai-cassetto", name: "Mai il cassetto", desc: "smonta 3 giocattoli di fila senza usare il cassetto" },
      { id: "mani-veloci", name: "Mani veloci", desc: "fai una serie da 10 viti" },
      { id: "cucu", name: "Il cucù canta", desc: "smonta l'orologio a cucù" },
    ],
    "lettfaro-best-": [   // lettere-dal-faro
      { id: "memoria", name: "Memoria da guardiano", desc: "ricorda tutti e sette i dettagli in un solo carteggio" },
      { id: "carta", name: "Dello spessore giusto", desc: "chiedi al nonno da dove arriva la carta sotto il tavolo" },
      { id: "finali", name: "La scatola piena", desc: "leggi tutti e sette i finali" },
    ],
    "cruciv-best-": [   // il-cruciverba
      { id: "matita", name: "Tutto a matita", desc: "finisci uno schema senza nessun aiuto" },
      { id: "caldo", name: "Caffè ancora caldo", desc: "finisci uno schema entro 4 minuti senza svelare parole intere" },
      { id: "raccoglitore", name: "Raccoglitore pieno", desc: "finisci tutti e dieci gli schemi di una difficoltà" },
    ],
    "polpoventosa-best-": [   // polpo-ventosa
      { id: "vistamare", name: "Vista mare", desc: "arriva al colmo del tetto, a 20 m" },
      { id: "cinquanta", name: "Cinquanta a tempo", desc: "50 prese alternate senza errori, fino al ritmo ×3" },
      { id: "perlarara", name: "Perla rara", desc: "raccogli una perla" },
    ],
    "frantoio-best-": [   // il-frantoio
      { id: "extra", name: "Tutto extravergine", desc: "una giornata con almeno cinque partite, tutte extravergine e nessun contadino arrabbiato" },
      { id: "pazienza", name: "Nessuno se ne va", desc: "arriva alla festa senza che nessun contadino se ne vada arrabbiato in tutta la stagione" },
      { id: "festa", name: "Festa a Difficile", desc: "arriva alla festa dell'olio nuovo a Difficile" },
    ],
    "fornaio-best-": [   // fornaio-del-borgo
      { id: "perfetto", name: "Notte perfetta", desc: "una notte con almeno tre ordini e tutto il pane «perfetto» (qualità 90% o più)" },
      { id: "puntuale", name: "Puntuale come il gallo", desc: "tutti gli ordini in orario per tre notti di fila" },
      { id: "panettone", name: "Il primo panettone", desc: "sforna il primo panettone senza bruciarlo" },
    ],
    "versi-best-": [   // versi-della-fattoria
      { id: "tutti", name: "Amico di tutti", desc: "trova almeno una volta tutti i 14 animali (anche in partite diverse)" },
      { id: "perfetto", name: "Orecchio fino", desc: "trova i 15 animali di un giro senza mai toccare quello sbagliato" },
      { id: "esploratore", name: "Piccolo esploratore", desc: "in una visita a «Esplora» scopri il fienile, il pozzo, il trattore, la nuvola, il sole e i fiori" },
    ],
    "tram-best-": [   // il-tranviere
      { id: "centimetro", name: "Al centimetro", desc: "una linea intera con tre stelle a ogni fermata" },
      { id: "velluto", name: "Guida di velluto", desc: "una linea senza nessun passeggero caduto e con il comfort sempre sopra il 70%" },
      { id: "nottambulo", name: "Notte puntuale", desc: "la linea notturna con tutte le fermate in orario" },
    ],
    "morra-best-": [   // morra-a-carte
      { id: "torneo", name: "Re della fiera", desc: "vinci il torneo battendo tutti e sei gli sfidanti" },
      { id: "cappotto", name: "Nove a zero", desc: "vinci una manche con almeno 9 prese senza lasciarne nessuna all'avversario" },
      { id: "specchio", name: "Il Furbo allo specchio", desc: "batti Ottavio il Furbo dopo aver usato lo Specchio nella sfida" },
    ],
    "rimbalzello-best-": [   // rimbalzello-sul-lago
      { id: "dieciperfetti", name: "Dieci perfetti", desc: "10 «Perfetto!» di fila nello stesso lancio" },
      { id: "riva", name: "Fino alla riva", desc: "fai arrivare il sasso sulla sponda opposta" },
      { id: "amicoanatre", name: "Amico delle anatre", desc: "scavalca 3 anatre nello stesso lancio" },
    ],
    "buche-best-": [   // nove-buche
      { id: "rana-doppia", name: "Rana golosa", desc: "centra la bocca della rana due volte nello stesso turno" },
      { id: "sei-in-buca", name: "Sei su sei", desc: "metti in buca (o nella rana) tutti e sei i dischi di un turno" },
      { id: "maestro", name: "Maestro d'osteria", desc: "finisci una partita a Difficile con almeno 500 punti" },
    ],
    "dita-best-": [   // dita-veloci
      { id: "perfetta", name: "Neanche una sbavatura", desc: "supera una tappa con il 100% di precisione" },
      { id: "fulmine", name: "Dita di fulmine", desc: "supera le 40 parole al minuto nella prova libera" },
      { id: "capolinea", name: "Capolinea Palermo", desc: "supera tutte le 18 tappe del viaggio" },
    ],
    "pedine-best-": [   // corsa-delle-pedine
      { id: "intatto", name: "Pedine intoccabili", desc: "vinci senza farti mangiare nessuna pedina" },
      { id: "tris", name: "Toc toc toc", desc: "mangia 3 pedine avversarie in una partita" },
      { id: "maestro", name: "Re del salotto", desc: "vinci a Difficile" },
    ],
    "rime-best-": [   // rime-baciate
      { id: "primo-colpo", name: "Al primo colpo", desc: "completa una filastrocca tutta giusta, senza errori né rime senza senso" },
      { id: "quaderno", name: "Quaderno di rime", desc: "raccogli 20 filastrocche diverse nel quaderno" },
      { id: "penna-oro", name: "Penna d'oro", desc: "a Difficile, scrivi tutta una filastrocca senza errori" },
    ],
    "postino-best-": [   // anagramma-del-postino
      { id: "tutti", name: "Cartolina completa", desc: "trova tutti gli anagrammi di una cartolina speciale" },
      { id: "dieci", name: "Postino infallibile", desc: "consegna 10 buste di fila senza sbagli e senza mandarne nel sacco" },
      { id: "senza", name: "A memoria", desc: "finisci un giro senza usare aiuti e senza perdere buste" },
    ],
    "nuvole-best-": [   // puzzle-di-nuvole
      { id: "limpido", name: "Cielo limpido", desc: "completa un cielo senza tentativi a vuoto" },
      { id: "figure10", name: "Occhio di nuvola", desc: "scopri 10 figure diverse nelle nuvole" },
      { id: "luna", name: "Notte di luna", desc: "ricomponi il cielo della notte, l'ultimo della giornata" },
    ],
    "vetraio-best-": [   // il-vetraio
      { id: "due-ore", name: "Il sole gira", desc: "con la stessa vetrata, accontenta due richieste di luce a ore diverse della giornata" },
      { id: "mescolanza", name: "Alchimista del colore", desc: "crea una luce viola o verde sovrapponendo due vetri" },
      { id: "galleria", name: "Mostra in bottega", desc: "metti 5 vetrate nella galleria" },
    ],
    "bandv-best-": [   // bandiere-al-vento
      { id: "serie15", name: "Mano sicura", desc: "indovina 15 bandiere di fila" },
      { id: "giro", name: "Giro del mondo", desc: "completa il Giro completo, tutte e cinque le tappe" },
      { id: "album100", name: "Collezionista", desc: "metti 100 bandiere nell'album" },
    ],
    "oremin-best-": [   // ore-e-minuti
      { id: "serie", name: "Dieci di fila", desc: "rispondi giusto a 10 domande di fila" },
      { id: "lancette", name: "Mani da orologiaio", desc: "metti 5 ore trascinando le lancette senza sbagliarne nessuna" },
      { id: "tempo", name: "Il tempo vola", desc: "supera la tappa «Quanto tempo passa?»" },
    ],
    "pastic-best-": [   // il-pasticcere
      { id: "tre-stelle", name: "Capolavoro", desc: "fai una torta da tre stelle piene" },
      { id: "vetrina", name: "Vetrina piena", desc: "metti 5 torte in vetrina" },
      { id: "candeline", name: "Tanti auguri", desc: "consegna una torta di compleanno con il numero giusto di candeline, soffiate" },
    ],
    "ladroq-best-": [   // ladro-di-quadri
      { id: "senza-aiuti", name: "Fiuto da segugio", desc: "risolvi un caso intero senza usare aiuti" },
      { id: "falso-lampo", name: "Occhio da falsario", desc: "smaschera un falso trovando tutti i dettagli sbagliati in meno di 60 secondi, senza aiuti" },
      { id: "rondine", name: "La Rondine in gabbia", desc: "smaschera il ladro gentiluomo nell'ultimo caso" },
    ],
    "farnot-best-": [   // faro-di-notte
      { id: "serie", name: "Rotta tranquilla", desc: "ormeggia 10 barche di fila senza farne aspettare nessuna" },
      { id: "nebbia", name: "Luci nella nebbia", desc: "finisci una notte con la nebbia (a Normale o Difficile)" },
      { id: "osteria", name: "L'osteria è accesa", desc: "fai crescere il villaggio fino all'osteria del porto" },
    ],
    "cifra-best-": [   // messaggi-cifrati
      { id: "lampo", name: "Colpo di disco", desc: "decifra il biglietto di Cesare in meno di 30 secondi" },
      { id: "occhio", name: "Occhio di lince", desc: "finisci il capitolo dei simboli senza suggerimenti" },
      { id: "storia", name: "Talpa smascherata", desc: "completa tutti e sette i capitoli della storia" },
    ],
    "tremez-best-": [   // treno-di-mezzanotte
      { id: "senza-aiuti", name: "Occhio di civetta", desc: "arriva all'alba senza usare nessun aiuto" },
      { id: "tutti-i-segreti", name: "Tasche piene", desc: "trova tutti e 7 gli oggetti segreti in un solo viaggio" },
      { id: "anticipo", name: "In perfetto orario", desc: "raggiungi la locomotiva con almeno 20 minuti di anticipo a Difficile" },
    ],
    "vesp-best-": [   // approdo-su-vesper
      { id: "intatto", name: "Atterraggio pulito", desc: "finisci la Piana dei Cristalli senza subire danni" },
      { id: "segreti", name: "Occhio da esploratore", desc: "trova tutti i segreti di una zona" },
      { id: "madre", name: "Fine dello sciame", desc: "sconfiggi la Madre dello Sciame" },
      { id: "archeologo", name: "Archeologo di Vesper", desc: "apri il portale del santuario nelle Rovine Antiche senza sbagliare un braciere" },
      { id: "pellegrino", name: "Pellegrino delle rovine", desc: "risolvi i tre santuari sparsi sull'altopiano delle rovine, sul pianeta aperto di Vesper" },
      { id: "colono", name: "Colono di Vesper", desc: "costruisci dieci oggetti della base sul pianeta aperto, pavimenti esclusi" },
      { id: "tuttofare", name: "Braccio destro di ORA", desc: "completa cinque incarichi di ORA sul pianeta aperto" },
      { id: "cercatore", name: "Amico di ORA", desc: "completa le cinque missioni secondarie di Vesper" },
      { id: "equipaggio", name: "Nessuno resta indietro", desc: "porta alla base i tre superstiti del Pellicano, sul pianeta aperto di Vesper" },
      { id: "pellicano", name: "Sulle tracce del Pellicano", desc: "ritrova le boe del Pellicano su tutti e sei gli altri pianeti" },
      { id: "leviatano", name: "Domatore di maree", desc: "sconfiggi il Leviatano delle Maree su Nerea" }, { id: "nembo", name: "Cielo sereno", desc: "sconfiggi il Nembo su Brontea" }, { id: "gorgo", name: "Aria pulita", desc: "sconfiggi il Gorgo su Limora" }, { id: "velara", name: "Padrone dei venti", desc: "sconfiggi la Velàra su Zefira" }, { id: "divoradune", name: "Signore delle dune", desc: "sconfiggi il Divoradune su Arenia" }, { id: "colosso", name: "Cuore di luce", desc: "sconfiggi il Colosso di Cristallo su Ialina" },
      { id: "eco", name: "Eco nel buio", desc: "sconfiggi il boss più forte di una zona segreta, che si apre dal viaggio dopo il boss di un pianeta" },
      { id: "echi", name: "Sette echi", desc: "vinci tutte e sette le zone segrete, una per pianeta" },
      { id: "gladiatore", name: "Gladiatore delle eco", desc: "supera il round 10 nell'Arena delle Eco, che si apre dal viaggio dopo la Madre dello Sciame" },
      { id: "faro", name: "La rotta delle stelle", desc: "su Astrea, alla fine della rotta, ferma il Cuore del Faro e riporta a casa la scialuppa del Pellicano" },
    ],
    "nebu-best-": [   // oltre-la-nebulosa
      { id: "intatto", name: "Ghiaccio intatto", desc: "batti il Custode del Gelo, il primo guardiano, senza essere colpito" },
      { id: "oltre", name: "Oltre la Nebulosa", desc: "supera tutti e cinque i settori" },
      { id: "sfioro8", name: "Sul filo", desc: "porta il moltiplicatore di sfioro a ×8" },
    ],
    "goban-best-": [   // go-pietre-e-territori
      { id: "dieci-catture", name: "Mani svelte", desc: "cattura 10 pietre in una partita" },
      { id: "vittoria-difficile", name: "Il maestro s'inchina", desc: "vinci una partita a Difficile" },
      { id: "margine-venti", name: "Territorio sconfinato", desc: "vinci con almeno 20 punti di margine" },
    ],
    "catena-best-": [   // catena-di-parole
      { id: "catena10", name: "Catena d'oro", desc: "scrivi 10 parole di fila senza perdere un cuore" },
      { id: "parolona", name: "Parolona", desc: "scrivi una parola di almeno 10 lettere" },
      { id: "muta", name: "Senza parole", desc: "lascia a Ottavia una sillaba da cui non comincia nessuna parola comune" },
    ],
    "acquario-best-": [   // bolle-e-pinne
      { id: "dieci-specie", name: "Vasca variopinta", desc: "tieni 10 specie diverse nella vasca" },
      { id: "avannotto", name: "Fiocco azzurro", desc: "fai nascere un avannotto" },
      { id: "serenita", name: "Pace perfetta", desc: "porta la serenità della vasca a 100" },
    ],
    "damacinese-best-": [   // dama-cinese
      { id: "catena", name: "Cavalletta", desc: "fai un salto a catena da 6 balzi in una sola mossa" },
      { id: "difficile", name: "Re della stella", desc: "vinci una partita a Difficile, contro due avversari" },
      { id: "lampo", name: "Vento in poppa", desc: "vinci una partita in 42 mosse o meno" },
    ],
    "giardinozen-best-": [   // giardino-zen
      { id: "perfetta", name: "Armonia perfetta", desc: "un visitatore ti dà 100 di armonia a Difficile" },
      { id: "tutto", name: "Ogni cosa al suo posto", desc: "sblocca tutti gli elementi del giardino" },
      { id: "cerchi", name: "Cinque cerchi", desc: "solchi in cerchio attorno a 5 pietre nello stesso giardino" },
    ],
    "paroliere-best-": [   // paroliere-del-borgo
      { id: "otto", name: "Parolona", desc: "componi una parola di almeno 8 lettere" },
      { id: "trenta", name: "Lavagna piena", desc: "trova 30 parole in una partita" },
      { id: "qu", name: "Il dado della Q", desc: "componi una parola con la Q" },
    ],
    "italiapezzi-best-": [   // italia-a-pezzi
      { id: "stivale", name: "Stivale perfetto", desc: "metti tutte le 20 regioni senza un errore" },
      { id: "centro", name: "Colpo da cartografo", desc: "trova un capoluogo a meno di 10 km" },
      { id: "giro", name: "Giro d'Italia", desc: "completa una partita a Difficile" },
    ],
    "casacollina-best-": [   // casa-sulla-collina
      { id: "impavido", name: "Senza un brivido", desc: "completa un piano dal terzo in su senza perdere coraggio" },
      { id: "casa", name: "La casa intera", desc: "sali tutti e cinque i piani fino alla torretta" },
      { id: "riserva", name: "Luce di riserva", desc: "finisci la casa a Normale o Difficile con almeno metà pila" },
    ],
    "tabelline-best-": [   // tabelline-in-volo
      { id: "venti", name: "Venti di fila", desc: "dai 20 risposte giuste di fila in una partita" },
      { id: "tavola", name: "Tavola tutta verde", desc: "porta al verde tutte le 55 caselle della tua tavola pitagorica" },
      { id: "divisioni", name: "Maestro delle divisioni", desc: "finisci una partita a Difficile con almeno 10 divisioni giuste e nessuna sbagliata o mancata" },
    ],
    "guardiano-best-": [   // guardiano-notturno
      { id: "occhio", name: "Occhio di falco", desc: "arriva alle 6:00 senza segnalazioni sbagliate, con almeno 5 stranezze risolte" },
      { id: "veterano", name: "Turno da veterano", desc: "arriva alle 6:00 a Difficile" },
      { id: "lampo", name: "Lampo", desc: "risolvi una stranezza entro 3 secondi dalla sua comparsa" },
    ],
    "composit-best-": [   // il-compositore
      { id: "capolavoro", name: "Capolavoro", desc: "consegna un brano con tutte le regole rispettate e bellezza 100" },
      { id: "ovazione", name: "Ovazione", desc: "a Normale o Difficile, rispetta tutte le regole in tutte e 5 le richieste" },
      { id: "quaderno", name: "Quaderno pieno di musica", desc: "tieni almeno 5 brani nel quaderno dei brani" },
    ],
    "mosaico-best-": [   // bottega-del-mosaico
      { id: "perfetto", name: "Mano ferma", desc: "consegna un mosaico identico al disegno, tessera per tessera" },
      { id: "tre-stelle", name: "Giornata d'oro", desc: "chiudi una giornata con tutti gli ordini a tre stelle, a Normale o Difficile" },
      { id: "galleria", name: "Collezionista", desc: "esponi 10 mosaici nella galleria della bottega" },
    ],
    "stanzachiusa-best-": [   // stanza-chiusa
      { id: "senza-aiuti", name: "Mente lucida", desc: "esci da una stanza senza chiedere aiuti" },
      { id: "lampo", name: "Mano lesta", desc: "esci da una stanza in meno di 75 secondi" },
      { id: "evaso", name: "Evaso!", desc: "esci da tutte e quattro le stanze in una sola partita, partendo dalla prima" },
    ],
    "glicine-best-": [   // villa-glicine
      { id: "fiuto", name: "Fiuto da segugio", desc: "risolvi un caso Normale o Difficile con al massimo 3 indizi, senza sbagliare accusa" },
      { id: "infallibile", name: "Infallibile", desc: "chiudi una serata Normale o Difficile senza accuse sbagliate" },
      { id: "complice", name: "Smascherati in due", desc: "risolvi un caso a Difficile, dove il ladro ha un complice" },
    ],
    "panchina-best-": [   // panchina-d-oro
      { id: "scudetto", name: "Campioni!", desc: "Vinci il campionato" },
      { id: "cinquina", name: "Cinquina", desc: "Vinci una partita con almeno cinque gol di scarto" },
      { id: "rimonta", name: "La rimonta", desc: "Vinci una partita in cui all'intervallo eri in svantaggio" },
      { id: "triennio", name: "Tre anni in panchina", desc: "Supera l'obiettivo per tre stagioni di fila" },
    ],
    "quadri-best-": [   // quadri-a-colori
      { id: "perfetto", name: "Pennellata perfetta", desc: "Finisci un quadro senza errori e senza aiuti" },
      { id: "lampo", name: "Pittore lampo", desc: "Finisci un quadro 10×10 o 12×12 in meno di tre minuti" },
      { id: "album", name: "Pagina completa", desc: "Finisci tutti e sei i quadri di una pagina dell'album" },
      { id: "maestro", name: "Maestro del colore", desc: "Finisci tutti i diciotto quadri" },
    ],
    "borgo-best-": [   // borgo-in-collina
      { id: "villaggio", name: "Da borgo a villaggio", desc: "Arriva a 20 abitanti" },
      { id: "cittadina", name: "Quasi una cittadina", desc: "Arriva a 50 abitanti" },
      { id: "felici", name: "Tutti contenti", desc: "Porta la felicità a 95 con almeno 10 abitanti" },
      { id: "castello", name: "Il castello sulla collina", desc: "Costruisci il castello" },
    ],
    "crepu-best-": [   // compagnia-del-crepuscolo
      { id: "intatti", name: "Nessuno resta indietro", desc: "Vinci una missione senza che cada nessun eroe" },
      { id: "lampo", name: "Colpo di mano", desc: "Vinci una missione entro il quarto turno" },
      { id: "triplo", name: "Tre in un turno", desc: "Sconfiggi tre nemici nello stesso turno" },
      { id: "signore", name: "L'alba sulla marca", desc: "Sconfiggi il Signore della Cenere e vinci la campagna" },
    ],
    "cucciolo-best-": [   // il-mio-cucciolo
      { id: "adulto", name: "È cresciuto!", desc: "Fai diventare adulto il tuo cucciolo" },
      { id: "felice", name: "Felice come una pasqua", desc: "Porta pancia, pulizia, allegria ed energia sopra il 90% tutte insieme" },
      { id: "stelle", name: "Pioggia di stelle", desc: "Prendi 30 stelle in una partita alle stelle" },
      { id: "guardaroba", name: "Guardaroba completo", desc: "Compra tutti e quattro i cappelli" },
    ],
    "tratt-best-": [   // trattoria-di-corsa
      { id: "pienone", name: "Pienone", desc: "Riempi tutti i tavoli della sala nello stesso momento" },
      { id: "perfetta", name: "Giornata perfetta", desc: "Supera un giorno senza che nessun cliente se ne vada arrabbiato" },
      { id: "decimo", name: "Dieci giorni di fila", desc: "Supera il decimo giorno nella stessa carriera" },
      { id: "tutto", name: "Trattoria di lusso", desc: "Compra tutte le migliorie fino all'ultimo livello" },
    ],
    "bivi-best-": [   // fuoco-di-valfonda
      { id: "oro", name: "La fiamma d'oro", desc: "Arriva al finale migliore della storia" },
      { id: "illeso", name: "Senza un graffio", desc: "Riporta il fuoco a Valfonda prima di notte senza perdere mai energia" },
      { id: "esploratore", name: "Esploratore", desc: "Scopri quattro finali diversi (anche in partite diverse)" },
      { id: "seisei", name: "Doppio sei", desc: "Fai sei e sei in un tiro di dadi" },
    ],
    "duo-best-": [   // sfide-a-due
      { id: "fulmine", name: "Riflesso di fulmine", desc: "Vinci a Riflesso toccando in meno di 300 millisecondi" },
      { id: "serie", name: "Cinque di fila", desc: "Vinci cinque sfide di fila contro il telefono" },
      { id: "tutti", name: "Tuttofare", desc: "Vinci tutte e sei le sfide almeno una volta nella stessa partita contro il telefono" },
      { id: "duello", name: "Duello completo", desc: "Gioca in due una sfida fino alla fine, fino a cinque punti" },
    ],
    "saperi-best-": [   // ruota-dei-saperi
      { id: "corona", name: "Corona del sapere", desc: "Vinci tutte le gemme della ruota" },
      { id: "serie", name: "Dieci di fila", desc: "Dai dieci risposte giuste di fila" },
      { id: "lampo", name: "Risposta lampo", desc: "Dai cinque risposte giuste in meno di tre secondi ciascuna in una partita" },
      { id: "senzaaiuti", name: "Tutto da solo", desc: "Vinci una corona senza usare aiuti" },
    ],
    "mazzo-best-": [   // mazzo-del-viandante
      { id: "elite", name: "Cacciatore", desc: "Sconfiggi un nemico élite" },
      { id: "drago", name: "Ammazzadraghi", desc: "Sconfiggi il Drago di Cenere" },
      { id: "secondo", name: "Oltre le terre bruciate", desc: "Sconfiggi lo Scorpione d'Ossidiana, guardiano del secondo atto" },
      { id: "torre", name: "In cima alla torre", desc: "Sconfiggi l'Occhio della Torre, guardiano del terzo atto" },
    ],
    "rune-best-": [   // frecce-e-rune
      { id: "guardiano", name: "Primo guardiano", desc: "Sconfiggi un guardiano" },
      { id: "intatto", name: "Senza un graffio", desc: "Sconfiggi un guardiano senza essere colpito nella sua stanza" },
      { id: "dieci", name: "Dieci stanze", desc: "Supera la decima stanza della prima terra" },
      { id: "terra", name: "Terra nuova", desc: "Finisci tutte e quindici le stanze di una terra" },
      { id: "arsenale", name: "Arsenale", desc: "Raccogli otto rune diverse nella stessa partita" },
    ],
    "abisso-best-": [   // abisso-di-cenere
      { id: "guardiano", name: "Primo guardiano", desc: "Sconfiggi il guardiano del piano 5" },
      { id: "leggendario", name: "Oro dell'Abisso", desc: "Trova un oggetto leggendario" },
      { id: "eroe", name: "Eroe temprato", desc: "Porta il tuo eroe al livello 15" },
      { id: "abisso", name: "Nel cuore dell'Abisso", desc: "Raggiungi il piano 20" },
    ],
    "micio-best-": [   // isola-dei-gatti
      { id: "faro", name: "Luce sul mare", desc: "Costruisci il faro" },
      { id: "oro", name: "Pesce d'oro", desc: "Prendi un pesce d'oro che salta tra le onde" },
      { id: "colonia", name: "Colonia felina", desc: "Arriva a 100 tra gatti e costruzioni" },
      { id: "luna", name: "Nuova luna", desc: "Celebra la Festa della Nuova Luna" },
      { id: "capitano", name: "Capitano dei gatti", desc: "Unisci i gatti della spiaggia fino al Capitano (livello 8)" },
      { id: "tappe", name: "Dieci tappe", desc: "Completa 10 tappe del cammino dell'isola" },
      { id: "album", name: "Album dei gatti", desc: "Trova 8 gatti speciali in visita sull'isola" },
      { id: "leggenda", name: "Gatto leggendario", desc: "Trova un gatto speciale leggendario" },
      { id: "inverno", name: "Tre isole", desc: "Porta la colonia sull'Isola d'Inverno" },
      { id: "coccole", name: "Cento carezze", desc: "Accarezza i gatti dell'isola 100 volte" },
      { id: "pescatore", name: "Libro dei pesci", desc: "Trova 12 specie del libro dei pesci" },
      { id: "arredatore", name: "Isola arredata", desc: "Sistema 6 arredi sull'isola nello stesso momento" },
      { id: "esploratore", name: "Capitan Baffo", desc: "Torna da 5 viaggi in barca" },
      { id: "festa", name: "Gatto delle feste", desc: "Trova un gatto che arriva solo nei giorni di festa" },
    ],
    "mollette-best-": [   // stendi-il-bucato
      { id: "zeroperse", name: "Nemmeno un panno perso", desc: "finisci i 120 secondi senza perdere nessun panno" },
      { id: "lenzuola", name: "Tre lenzuola", desc: "raccogli tre lenzuoli asciutti in una partita" },
      { id: "catena", name: "Raccolta a catena", desc: "raccogli cinque panni asciutti di fila, a pochi secondi uno dall'altro" },
    ],
    "rubamazzo-best-": [   // rubamazzo
      { id: "ruba", name: "Rubamazzo!", desc: "ruba all'avversario una pila di almeno otto carte" },
      { id: "cappotto", name: "Cappotto", desc: "vinci una mano con almeno sedici carte di vantaggio o lasciando l'avversario a otto carte o meno" },
      { id: "duezero", name: "Vittoria piena", desc: "vinci la partita per due mani a zero" },
    ],
    "orchestra-best-": [   // direttore-d-orchestra
      { id: "armonia", name: "Armonia perfetta", desc: "tieni tutte e quattro le sezioni nella fascia per dieci secondi di fila" },
      { id: "concerto", name: "Concerto completo", desc: "arriva alla fine dei 120 secondi senza fischi" },
      { id: "applauso", name: "Ovazione", desc: "chiudi il concerto con almeno l'85% di precisione media" },
    ],
    "sonar-best-": [   // sonar-nel-buio
      { id: "treperle", name: "Tre cristalli", desc: "raccogli i tre cristalli di un livello" },
      { id: "senzagraffi", name: "Nemmeno un graffio", desc: "supera un livello senza subire alcun danno" },
      { id: "cinquelivelli", name: "Esploratore degli abissi", desc: "supera tutti e cinque i livelli" },
    ],
    "gabbie-best-": [   // gabbie-di-numeri
      { id: "pulito", name: "Senza aiuti", desc: "risolvi uno schema senza usare Controlla né Suggerimento" },
      { id: "rapidissimo", name: "Calcolo fulmineo", desc: "risolvi uno schema di almeno 5×5 con più del 60% del tempo ancora sul timer" },
      { id: "cinque", name: "Cinque su cinque", desc: "risolvi tutti e cinque gli schemi di una partita" },
    ],
    "regni-best-": [   // regni-in-guerra
      { id: "conquista", name: "La tana è caduta", desc: "abbatti la tana dei goblin" },
      { id: "lampo", name: "Guerra lampo", desc: "vinci entro cinque minuti e mezzo" },
      { id: "eroico", name: "L'eroe sopravvive", desc: "vinci con l'eroe ancora vivo" },
    ],
    "gnomi-best-": [   // gnomi-alla-carica
      { id: "centogiomi", name: "Folla da cento", desc: "arriva ad avere almeno cento gnomi nella squadra" },
      { id: "evitatutti", name: "Strada libera", desc: "supera una tappa senza combattere nessun gruppo di goblin prima del capo" },
      { id: "cinquestage", name: "Regno liberato", desc: "supera tutte e cinque le tappe" },
    ],
    "brontosauro-best-": [   // il-collo-del-brontosauro
      { id: "golosone", name: "Golosone", desc: "mangia trenta frutti in una partita" },
      { id: "collolungo", name: "Collo da giraffa", desc: "allunga il collo al massimo" },
      { id: "schivata", name: "Mai colpito", desc: "arriva a fine partita senza farti colpire da un pterodattilo" },
    ],
    "barbaverde-best-": [   // tesoro-di-barbaverde
      { id: "colpogiusto", name: "Al primo colpo", desc: "trova il tesoro con la prima buca, senza usare l'aiuto del pappagallo" },
      { id: "pirataveloce", name: "Occhio da pirata", desc: "trova il tesoro con il 70% del tempo ancora sul timer" },
      { id: "mappacompleta", name: "Isole pulite", desc: "trova tutti e cinque i tesori di una partita senza buche sbagliate e senza aiuti" },
    ],
    "murisiepe-best-": [   // muri-di-siepe
      { id: "sbarramento", name: "Sbarramento", desc: "pianta un muro che allunga di almeno tre passi la strada della volpe" },
      { id: "senzamuri", name: "Corsa pulita", desc: "vinci una partita senza piantare nessun muro" },
      { id: "imbattuta", name: "Nemmeno una sconfitta", desc: "vinci la sfida per due a zero" },
    ],
    "vampiro-best-": [   // vampiro-all-ombra
      { id: "illeso", name: "Pelle intatta", desc: "arriva al tramonto senza mai superare il 25% di bruciatura" },
      { id: "tripletta", name: "Tripletta", desc: "fai tre morsi ravvicinati di fila (serie ×3)" },
      { id: "dieci", name: "Sazio", desc: "fai dieci morsi in una partita" },
    ],
    "maggmin-best-": [   // maggiore-o-minore
      { id: "pulito", name: "Senza aiuti", desc: "risolvi uno schema senza usare Controlla né Suggerimento" },
      { id: "rapidissimo", name: "Mente fulminea", desc: "risolvi uno schema di almeno 5×5 con più del 60% del tempo ancora sul timer" },
      { id: "cinque", name: "Cinque su cinque", desc: "risolvi tutti e cinque gli schemi di una partita" },
    ],
    "lift-best-": [   // ascensorista
      { id: "pieno", name: "Tutti a bordo", desc: "porta quattro persone insieme nell'ascensore" },
      { id: "lampo", name: "Corsa lampo", desc: "porta un cliente a destinazione entro 8 secondi da quando è arrivato" },
      { id: "turnointero", name: "Turno senza lamentele", desc: "finisci il turno senza che nessun cliente se ne vada infuriato" },
    ],
    "spezie-best-": [   // mercante-di-spezie
      { id: "ricco", name: "Mercante ricco", desc: "arriva ad avere almeno 2500 monete" },
      { id: "colpogrosso", name: "Colpo grosso", desc: "chiudi una vendita con almeno 300 monete di guadagno" },
      { id: "nessunladro", name: "Strada sicura", desc: "fai almeno otto viaggi senza farti derubare dai briganti" },
    ],
    "recinto-best-": [   // il-recinto
      { id: "puliti", name: "Senza aiuti", desc: "chiudi un recinto senza usare Controlla né Suggerimento" },
      { id: "veloce", name: "Recinto lampo", desc: "chiudi un recinto di almeno 5×5 usando meno della metà del tempo" },
      { id: "tuttirecinti", name: "Cinque su cinque", desc: "chiudi tutti e cinque i recinti di una partita" },
    ],
    "piatti-best-": [   // piatti-roteanti
      { id: "seipiatti", name: "Sei piatti in aria", desc: "tieni in rotazione tutti e sei i piatti per 8 secondi di fila" },
      { id: "allultimo", name: "All'ultimo giro", desc: "salva un piatto quando gli resta pochissima rotazione" },
      { id: "senzacocci", name: "Nemmeno un coccio", desc: "arriva a fine spettacolo senza rompere nessun piatto" },
    ],
    "astrofoto-best-": [   // astrofotografo
      { id: "comete", name: "Cacciatore di comete", desc: "fotografa 3 comete in una partita" },
      { id: "nitida", name: "Meteora in alta definizione", desc: "fotografa una meteora con lo zoom attivo" },
      { id: "serata", name: "Serata perfetta", desc: "scatta almeno 14 foto in una partita senza rovinarne nemmeno una" },
    ],
    "vetro-best-": [   // il-soffiatore-di-vetro
      { id: "perfetto", name: "Pezzo perfetto", desc: "consegna un pezzo con somiglianza di almeno 95%" },
      { id: "rapido", name: "Mano veloce", desc: "consegna un pezzo con almeno il 90% di somiglianza e 15 secondi ancora sul timer" },
      { id: "senzascarti", name: "Nessuno scarto", desc: "finisci tutti e cinque i pezzi senza romperne nemmeno uno" },
    ],
    "camaleonte-best-": [   // il-camaleonte
      { id: "invisibile", name: "Invisibile", desc: "finisci i 90 secondi senza che il falco ti scopra mai" },
      { id: "dorata", name: "Preda dorata", desc: "prendi un insetto dorato" },
      { id: "catena", name: "Lingua veloce", desc: "prendi 12 insetti di fila senza sbagliare" },
    ],
    "sassolini-best-": [   // sassolini-zen
      { id: "senzaaiuti", name: "Senza suggerimenti", desc: "vinci una partita senza usare il suggerimento" },
      { id: "misere", name: "Vince chi perde", desc: "vinci una partita in cui chi prende l'ultimo sassolino perde" },
      { id: "imbattuto", name: "Imbattuto nel giardino", desc: "vinci tutte e cinque le partite di una sfida" },
    ],
    "retro-best-": [   // trattore-in-retromarcia
      { id: "pulito", name: "Nemmeno un graffio", desc: "parcheggia il rimorchio senza urtare niente" },
      { id: "rapido", name: "Manovra lampo", desc: "parcheggia in meno del doppio del tempo minimo (più tre secondi)" },
      { id: "fattore", name: "Fattore provetto", desc: "completa la sesta e ultima manovra di una partita" },
    ],
    "pozioni-best-": [   // pozioni-a-misura
      { id: "preciso", name: "Misura esatta", desc: "ottieni la quantità richiesta con il minimo di mosse e senza suggerimenti" },
      { id: "tre", name: "Tre misure esatte", desc: "chiudi tre prove di una partita con il minimo di mosse" },
      { id: "alchimista", name: "Maestro alchimista", desc: "completa tutte e sei le prove di una partita" },
    ],
    "cordata-best-": [   // cordata-sul-ghiacciaio
      { id: "minimo", name: "Via più breve", desc: "raggiungi la vetta con il numero minimo di mosse e senza suggerimenti" },
      { id: "tre", name: "Tre vie perfette", desc: "chiudi tre salite di una partita con il numero minimo di mosse" },
      { id: "vetta", name: "Cima raggiunta", desc: "completa la sesta e ultima salita di una partita" },
    ],
    "diga-best-": [   // la-diga
      { id: "intatta", name: "Diga intatta", desc: "arriva a fine turno con almeno il 90% di tenuta" },
      { id: "elettrica", name: "Centrale elettrica", desc: "produci 400 di energia con la turbina in un turno" },
      { id: "livellata", name: "Livello perfetto", desc: "tieni per 60 secondi di fila il bacino nella fascia giusta e la portata a valle sicura" },
    ],
    "costell-best-": [   // costellazioni
      { id: "senzaerrori", name: "Occhio di lince", desc: "trova una costellazione senza toccare nemmeno una stella sbagliata" },
      { id: "lampo", name: "Cielo in un lampo", desc: "collega una costellazione in 12 secondi o meno" },
      { id: "astronomo", name: "Astronomo di notte", desc: "trova tutte e otto le costellazioni di una partita" },
    ],
    "maratona-best-": [   // la-maratona
      { id: "vittoria", name: "Primo al traguardo", desc: "vinci una gara" },
      { id: "rimonta", name: "Rimonta da ultimo", desc: "vinci una gara dopo essere stato ultimo a metà percorso" },
      { id: "tripletta", name: "Tripletta", desc: "vinci tutte e tre le gare di una partita" },
    ],
    "pattini-best-": [   // pattinaggio-artistico
      { id: "triplo", name: "Triplo perfetto", desc: "esegui un salto con tre giri, colpendo il tempo con precisione" },
      { id: "senzacadute", name: "Esibizione pulita", desc: "chiudi un programma senza cadute e con almeno il 70% del punteggio massimo" },
      { id: "campione", name: "Oro senza cadute", desc: "chiudi tutti e tre i programmi di una gara senza mai cadere" },
    ],
    "fabbro-best-": [   // il-fabbro
      { id: "impeccabile", name: "Pezzo impeccabile", desc: "finisci un pezzo senza difetti e con battute precise (precisione media dell'80%)" },
      { id: "sulrosso", name: "Sempre sul rosso", desc: "finisci un pezzo con tutte le battute date col ferro nella fascia verde del caldo" },
      { id: "maestro", name: "Maestro fabbro", desc: "finisci tutti e sei i pezzi di una partita" },
    ],
    "frittelle-best-": [   // frittelle-in-pila
      { id: "alpar", name: "Mosse minime", desc: "sistema una pila nel numero minimo di mosse" },
      { id: "bruciate", name: "Dorate dappertutto", desc: "sistema nel numero minimo di mosse una pila con frittelle bruciate" },
      { id: "frittellaio", name: "Frittellaio provetto", desc: "sistema tutte e sei le pile di una partita con al massimo una mossa in più del minimo" },
    ],
    "marea-best-": [   // bassa-marea
      { id: "carico", name: "Carico pieno", desc: "porta al secchio sei tesori in un solo viaggio" },
      { id: "perla", name: "Pescatore di perle", desc: "porta al secchio una perla" },
      { id: "illeso", name: "Mai travolto", desc: "arriva a fine giornata senza essere travolto da nessuna onda" },
    ],
    "ruspa-best-": [   // la-ruspa
      { id: "lampo", name: "Camion lampo", desc: "riempi un camion in 16 secondi o meno" },
      { id: "quattro", name: "Quattro camion", desc: "riempi quattro camion in una partita" },
      { id: "ottocamion", name: "Turno da record", desc: "riempi otto camion in una partita" },
    ],
    "canoa-best-": [   // discesa-in-canoa
      { id: "slalom", name: "Slalom perfetto", desc: "passa in mezzo a otto porte di boe di fila" },
      { id: "sfiorato", name: "Nemmeno un graffio", desc: "completa un tratto senza urtare nessun sasso" },
      { id: "fiume", name: "Campione del fiume", desc: "completa tutti e quattro i tratti di una partita" },
    ],
    "autosc-best-": [   // autoscontri
      { id: "senzascatto", name: "A cornate pulite", desc: "vinci un turno senza mai usare lo scatto" },
      { id: "doppio", name: "Doppia caduta", desc: "spingi fuori pista due avversari in meno di quattro secondi" },
      { id: "campione", name: "Campione della pista", desc: "vinci tutti e sei i turni di una partita" },
    ],
    "sushi-best-": [   // sushi-girevole
      { id: "catena", name: "Catena da maestro", desc: "porta la catena a 12 clienti serviti di fila" },
      { id: "lampo", name: "Servizio lampo", desc: "servi sei clienti quando gli resta più dell'80% della pazienza" },
      { id: "sempre", name: "Nessuno se ne va", desc: "arriva a fine servizio senza perdere nemmeno una vita" },
    ],
    "antincendio-best-": [   // fuoco-nel-bosco
      { id: "illesi", name: "Nemmeno una casetta", desc: "arriva a fine turno senza perdere neanche una casetta" },
      { id: "boscaiolo", name: "Bosco quasi intatto", desc: "finisci il turno con almeno il 70% del bosco e dei prati ancora non bruciati" },
      { id: "pioggia", name: "Pioggia battente", desc: "spegni 35 fuochi in venti secondi" },
    ],
    "tosa-best-": [   // il-tosaerba
      { id: "pulito", name: "Lavoro pulito", desc: "tosa un prato senza urtare alberi o stagni, senza toccare fiori e senza investire ricci" },
      { id: "veloce", name: "Tosatura lampo", desc: "finisci un prato con più del 40% del tempo ancora a disposizione" },
      { id: "giardiniere", name: "Giardiniere dell'anno", desc: "tosa tutti e quattro i prati di una partita" },
    ],
    "impollina-best-": [   // il-giro-dell-ape
      { id: "catena", name: "Catena di polline", desc: "impollina sei fiori di fila senza perdere il polline né farti pungere" },
      { id: "lontano", name: "Lungo volo", desc: "impollina un fiore che dista almeno 300 punti dal fiore del polline" },
      { id: "intatta", name: "Ape intatta", desc: "arriva alla fine del tempo senza nemmeno una puntura" },
    ],
    "siepe-best-": [   // il-topiario
      { id: "perfetto", name: "Lama perfetta", desc: "ottieni una forma con fedeltà del 93% o più" },
      { id: "lampo", name: "Potatura lampo", desc: "ottieni una forma all'80% o più con più di metà del tempo ancora a disposizione" },
      { id: "scultore", name: "Scultore di siepi", desc: "riesci tutte e 6 le forme di una partita (80% o più ciascuna)" },
    ],
    "nebbia-best-": [   // bussola-e-nebbia
      { id: "svelto", name: "Passo svelto", desc: "finisci un percorso con più del 45% del tempo ancora a disposizione" },
      { id: "asciutto", name: "Piedi asciutti", desc: "completa un percorso senza finire nemmeno una volta nell'acqua del lago" },
      { id: "maestro", name: "Maestro d'orientamento", desc: "completa tutti e 6 i percorsi di una partita" },
    ],
    "radio-best-": [   // radio-notturna
      { id: "rapida", name: "Stazione al volo", desc: "chiudi una notte con più di metà del tempo ancora a disposizione" },
      { id: "debole", name: "Voce lontana", desc: "aggancia una stazione debole" },
      { id: "radiocronista", name: "Radiocronista", desc: "supera tutte e sei le notti" },
    ],
    "safari-best-": [   // safari-fotografico
      { id: "perfetta", name: "Scatto da copertina", desc: "fai una foto da 90 punti o più" },
      { id: "serie", name: "Tre di fila", desc: "tre foto buone consecutive senza uno scatto sprecato" },
      { id: "safari", name: "Fotografo dell'anno", desc: "porta a termine tutte e sei le missioni" },
    ],
    "faro-best-": [   // il-guardiano-del-faro
      { id: "pulita", name: "Notte tranquilla", desc: "supera una notte senza naufragi" },
      { id: "tre", name: "Tre sotto la luce", desc: "illumina tre navi nello stesso momento" },
      { id: "convoglio", name: "Convoglio sicuro", desc: "porta in porto sei navi di fila senza naufragi" },
      { id: "guardiano", name: "Guardiano leggendario", desc: "supera tutte e cinque le notti" },
    ],
    "radici-best-": [   // radici-assetate
      { id: "ramificata", name: "Radice ramificata", desc: "arriva ad avere quattro punte vive insieme" },
      { id: "dissetata", name: "Terra dissetata", desc: "bevi tutta l'acqua di una falda prima di arrivarci" },
      { id: "foresta", name: "Albero secolare", desc: "raggiungi tutte e sei le falde" },
    ],
    "centralino-best-": [   // il-centralinista
      { id: "rapido", name: "Linee rapide", desc: "collega cinque chiamate in meno di 8 secondi" },
      { id: "conferenza", name: "Conferenza a tre", desc: "collega una conferenza telefonica a tre" },
      { id: "turno", name: "Turno tranquillo", desc: "finisci un turno senza che nessuno riattacchi" },
      { id: "serata", name: "Regina del centralino", desc: "finisci tutti e cinque i turni" },
    ],
    "funivia-best-": [   // la-funivia
      { id: "preciso", name: "Fermata perfetta", desc: "ferma la cabina al centro della zona verde, a meno di 12 pixel dal segno" },
      { id: "serena", name: "Corsa serena", desc: "arriva in stazione senza che i passeggeri perdano mai la calma" },
      { id: "capostazione", name: "Capostazione", desc: "completa tutte e sei le corse" },
    ],
    "lava-best-": [   // argine-di-lava
      { id: "intatto", name: "Villaggio intatto", desc: "salva tutte le case in un'eruzione" },
      { id: "economo", name: "Poche pietre, buone", desc: "salva tutte le case usando al massimo la metà delle pietre" },
      { id: "vulcanologo", name: "Vulcanologo", desc: "doma tutte e sei le eruzioni" },
    ],
    "sarto-best-": [   // il-sarto
      { id: "filo", name: "Taglio perfetto", desc: "ritaglia un pezzo con almeno il 95% di precisione" },
      { id: "dritto", name: "Mano da sarto", desc: "tre pezzi di fila con almeno il 90% di precisione" },
      { id: "sartoria", name: "Sartoria completa", desc: "ritaglia tutti e sei i pezzi" },
    ],
    "traghetto-best-": [   // il-traghettatore
      { id: "ambulanza", name: "Corsa urgente", desc: "porta un'ambulanza a destinazione" },
      { id: "scarico", name: "Scarico generale", desc: "fai scendere tre passeggeri di fila nello stesso molo" },
      { id: "giornata", name: "Giornata tranquilla", desc: "finisci una giornata senza che nessun passeggero se ne vada" },
      { id: "capitano", name: "Capitano del porto", desc: "finisci tutte e cinque le giornate" },
    ],
    "vasaio-best-": [   // il-vasaio
      { id: "fedele", name: "Capolavoro", desc: "consegna un vaso uguale al disegno al 95% o più" },
      { id: "tris", name: "Mano ferma", desc: "tre vasi di fila con almeno il 90% di somiglianza" },
      { id: "collezione", name: "Collezione completa", desc: "riesci tutti e sei i vasi" },
    ],
    "origami-best-": [   // origami
      { id: "perfetto", name: "Piega perfetta", desc: "risolvi un foglio col numero minimo di pieghe" },
      { id: "tris", name: "Tre di fila", desc: "tre fogli di seguito col numero minimo di pieghe" },
      { id: "lampo", name: "Mani di carta", desc: "risolvi un foglio dal terzo in poi con almeno il 60% del tempo ancora a disposizione" },
      { id: "maestro", name: "Maestro di carta", desc: "risolvi tutti e otto i fogli" },
    ],
    "carillon-best-": [   // carillon
      { id: "orecchio", name: "Orecchio assoluto", desc: "azzecca una melodia intera ascoltandola una sola volta" },
      { id: "perfetta", name: "Tris di perfette", desc: "tre melodie perfette di fila nella stessa partita" },
      { id: "concerto", name: "Gran concerto", desc: "riesci tutte e sei le melodie" },
    ],
    "pesce-best-": [   // pesce-vorace
      { id: "voracita", name: "Voracità", desc: "mangia cinque pesci di seguito prima che la serie si spenga" },
      { id: "nessuno", name: "Intoccabile", desc: "finisci un mare senza farti mangiare nemmeno una volta" },
      { id: "tutti", name: "Re degli abissi", desc: "attraversa tutti e cinque i mari" },
    ],
    "sillabe-best-": [   // sillabe-in-disordine
      { id: "lampo", name: "Lampo di sillabe", desc: "ricomponi una parola in meno di 5 secondi" },
      { id: "quadro", name: "Quadro perfetto", desc: "completa un quadro di quattro parole senza errori né aiuti" },
      { id: "tutte", name: "Maestro di sillabe", desc: "ricomponi tutte e venti le parole di una lezione" },
    ],
    "slittino-best-": [   // slittino-sul-ghiaccio
      { id: "pulita", name: "Discesa pulita", desc: "porta a termine una discesa senza toccare i bordi" },
      { id: "cancelli", name: "Tutti i cancelli", desc: "passa dentro tutti i cancelli di una discesa" },
      { id: "tutte", name: "Campione di slittino", desc: "porta a termine tutte e cinque le discese" },
    ],
    "aquilone-best-": [   // aquilone-nel-vento
      { id: "alto", name: "Mai a terra", desc: "porta a termine un volo senza che l'aquilone tocchi mai terra" },
      { id: "schivata", name: "Schiva-uccelli", desc: "porta a termine un volo con almeno due uccelli senza essere toccato" },
      { id: "tutti", name: "Re del vento", desc: "porta a termine tutti e cinque i voli di una partita" },
    ],
    "moneta-best-": [   // moneta-falsa
      { id: "senza_scorta", name: "Pesata magistrale", desc: "trova la falsa senza usare la pesata di scorta (solo le pesate strettamente necessarie)" },
      { id: "lampo", name: "Occhio di falco", desc: "smaschera la falsa in meno di 25 secondi" },
      { id: "tutti", name: "Cacciatore di falsari", desc: "smaschera la falsa in tutte e cinque le prove" },
    ],
    "trottole-best-": [   // trottole-in-arena
      { id: "tripla", name: "Triplo K.O.", desc: "butta fuori tre avversarie in un solo incontro" },
      { id: "fresca", name: "Giri da campione", desc: "vinci un incontro con più di 80 giri ancora in corpo" },
      { id: "tutti", name: "Campione di trottole", desc: "vinci tutti e cinque gli incontri di un torneo" },
    ],
    "tratto-best-": [   // tratto-unico
      { id: "pulito", name: "Mano ferma", desc: "finisci un ricamo senza tornare indietro neppure una volta" },
      { id: "lampo", name: "Ago lampo", desc: "finisci un ricamo in meno di 12 secondi" },
      { id: "tutti", name: "Ricamatore d'oro", desc: "finisci tutti e sei i ricami di una partita" },
    ],
    "nuoto-best-": [   // gara-di-nuoto
      { id: "distacco", name: "Distacco abissale", desc: "vinci una gara con più di 3 secondi sul secondo" },
      { id: "virate", name: "Virata perfetta", desc: "fai due virate perfette nella stessa gara" },
      { id: "tutti", name: "Campione di nuoto", desc: "vinci tutte e cinque le gare di un torneo" },
    ],
    "gatto-best-": [   // gatto-ladro
      { id: "fantasma", name: "Fantasma", desc: "svaligia una sala senza che nessuna guardia ti illumini neppure un attimo" },
      { id: "lampo", name: "Gatto lampo", desc: "completa una sala in meno di 28 secondi" },
      { id: "tutti", name: "Gatto leggendario", desc: "svaligia tutte e cinque le sale di un colpo" },
    ],
    "torta-best-": [   // torta-a-piani
      { id: "perfetti", name: "Cinque di fila", desc: "fai cinque piani perfetti di fila" },
      { id: "ciliegie", name: "Ciliegina sulla torta", desc: "copri tre ciliegie nello stesso ordine" },
      { id: "tutti", name: "Maestro pasticcere", desc: "consegna tutte e cinque le torte di una partita" },
    ],
    "boomerang-best-": [   // il-boomerang
      { id: "tris", name: "Tris di palloncini", desc: "scoppia tre palloncini con un solo lancio" },
      { id: "presa", name: "Mani di velluto", desc: "riprendi al volo tre boomerang di fila" },
      { id: "tutti", name: "Re del boomerang", desc: "ripulisci tutte e cinque le radure di una partita" },
    ],
    "telegrafista-best-": [   // telegrafista
      { id: "orecchio", name: "Orecchio fino", desc: "riconosci una parola senza riascoltarla" },
      { id: "mano", name: "Mano di burro", desc: "trasmetti una parola senza errori e senza aprire la tabella" },
      { id: "tutti", name: "Capo telegrafista", desc: "porta a termine tutti e sei i telegrammi di un turno" },
    ],
    "cannone-best-": [   // uomo-cannone
      { id: "cerchi", name: "Anelli di fuoco", desc: "passa in tutti i cerchi di un numero (almeno due)" },
      { id: "centro", name: "Dritto al centro", desc: "atterra a meno di 8 pixel dal centro della rete" },
      { id: "tutti", name: "Stella del circo", desc: "porta a segno tutti e cinque i numeri di uno spettacolo" },
    ],
    "rabdomante-best-": [   // rabdomante
      { id: "pulito", name: "Pala sicura", desc: "ripulisci un campo senza scavare neppure una buca a vuoto" },
      { id: "lampo", name: "Fiuto da cane", desc: "ripulisci un campo con cinque scansioni o meno" },
      { id: "tutti", name: "Rabdomante leggendario", desc: "ripulisci tutti e cinque i campi di una partita" },
    ],
    "pendolo-best-": [   // pendolo-matto
      { id: "stelle", name: "Cielo di grotta", desc: "raccogli tutte e cinque le stelle di una grotta e arriva alla bandiera" },
      { id: "senza", name: "Piedi asciutti", desc: "supera una grotta senza cadere nella lava né farti raggiungere" },
      { id: "tutti", name: "Re dei pendoli", desc: "supera tutte e cinque le grotte di una corsa" },
    ],
    "calamita-best-": [   // calamita-matta
      { id: "nessuna", name: "Nemmeno una persa", desc: "libera un tavolo senza perdere nessuna pallina" },
      { id: "serie", name: "Serie perfetta", desc: "metti dieci palline di fila nella buca giusta" },
      { id: "tutti", name: "Calamita d'oro", desc: "libera tutti e cinque i tavoli di una partita" },
    ],
    "ingranaggi-best-": [   // ingranaggi
      { id: "pulito", name: "Mano di velluto", desc: "risolvi una macchina senza errori (niente ingranaggi che non ci stanno, niente blocchi)" },
      { id: "lampo", name: "Orologiaio lampo", desc: "risolvi una macchina in meno di 15 secondi" },
      { id: "tutti", name: "Maestro orologiaio", desc: "risolvi tutte e sei le macchine di una serie" },
    ],
    "lucciole-best-": [   // lucciole-nel-bosco
      { id: "nessuna", name: "Nessuna al buio", desc: "chiudi una notte senza perdere neppure una lucciola" },
      { id: "rapida", name: "Lanterna lampo", desc: "riempi i barattoli in meno di 28 secondi" },
      { id: "tutti", name: "Re delle lucciole", desc: "riesci in tutte e cinque le notti di una serata" },
    ],
    "aggancio-best-": [   // aggancio-orbitale
      { id: "morbido", name: "Bacio alla stazione", desc: "aggancia con una velocità relativa sotto 6 e un angolo sotto 5°" },
      { id: "risparmio", name: "Serbatoio pieno", desc: "aggancia con almeno il 60% del carburante ancora nel serbatoio" },
      { id: "tutti", name: "Pilota d'élite", desc: "aggancia la stazione in tutte e cinque le missioni di una serie" },
    ],
    "mongolfiere-best-": [   // mongolfiere-al-vento
      { id: "stelle", name: "Cielo stellato", desc: "raccogli tutte e cinque le stelle in un volo e atterra sulla pista" },
      { id: "morbido", name: "Piuma sul prato", desc: "atterra sulla pista con una discesa sotto 15" },
      { id: "tutti", name: "Capitano dei venti", desc: "atterra sulla pista in tutti e cinque i voli di una partita" },
    ],
    "tavolozza-best-": [   // tavolozza-matta
      { id: "esatto", name: "Occhio d'artista", desc: "consegna un colore con una differenza sotto 2" },
      { id: "pochi", name: "Mano leggera", desc: "azzecca un colore al primo colpo usando solo le gocce della ricetta" },
      { id: "tutti", name: "Maestro del colore", desc: "azzecca tutti e sei i colori di una serie" },
    ],
    "ombre-best-": [   // teatro-d-ombre
      { id: "lampo", name: "Ombra lampo", desc: "risolvi un quadro con 3 sagome o più in meno di 25 secondi" },
      { id: "perfetto", name: "Ombra perfetta", desc: "ottieni una somiglianza del 99% o più in un quadro" },
      { id: "tutti", name: "Applausi a scena aperta", desc: "risolvi tutti e cinque i quadri di una partita" },
    ],
    "fionda-best-": [   // fionda-cosmica
      { id: "tre", name: "Tre stelle", desc: "supera un livello prendendo tutte e tre le stelle" },
      { id: "primo", name: "Al primo colpo", desc: "supera un livello dal terzo in poi con un solo lancio" },
      { id: "tutti", name: "Tutti i portali", desc: "supera tutti e cinque i livelli di una partita" },
    ],
    "sabbia-best-": [   // sabbia-magica
      { id: "risparmio", name: "Inchiostro da risparmiatore", desc: "supera un livello con almeno il 60% di inchiostro avanzato" },
      { id: "colmo", name: "Fino all'orlo", desc: "riempi tutti i bicchieri di un livello oltre un quarto in più del necessario" },
      { id: "tutti", name: "Clessidra piena", desc: "supera tutti e cinque i livelli di una partita" },
    ],
    "caso-best-": [   // caso-chiuso
      { id: "lampo", name: "Occhio di lince", desc: "risolvi un caso con 7 sospettati o più in meno di 30 secondi" },
      { id: "fiuto", name: "Buon fiuto", desc: "risolvi tre casi senza accuse sbagliate e senza scagionare il colpevole" },
      { id: "tutti", name: "Archivio chiuso", desc: "risolvi tutti e cinque i casi di una partita" },
    ],
    "funambolo-best-": [   // funambolo
      { id: "sicuro", name: "Passo fermo", desc: "chiudi una traversata restando in equilibrio per oltre l'80% del tempo" },
      { id: "intatta", name: "Senza rete", desc: "chiudi una traversata dalla terza in poi senza mai cadere" },
      { id: "grande", name: "La grande traversata", desc: "completa la quinta e ultima traversata" },
    ],
    "eco-best-": [   // eco-di-pipistrello
      { id: "silenzio", name: "Pipistrello silenzioso", desc: "esci da una caverna dalla terza in poi con al massimo due fischi" },
      { id: "intatto", name: "Mai preso", desc: "esci da una caverna dalla quarta in poi senza farti prendere da un gufo" },
      { id: "caverna", name: "Fuori dalla caverna", desc: "esci da tutte e cinque le caverne di una partita" },
    ],
    "ancora-best-": [   // ancora-io
      { id: "sobrio", name: "Passo dopo passo", desc: "risolvi un livello con il minimo dei passi, senza sprecarne nemmeno uno" },
      { id: "serpente", name: "Tre ricordi", desc: "risolvi il quarto livello con al massimo quattro passi in più del minimo" },
      { id: "tutti", name: "Tutti i livelli", desc: "risolvi tutti e quattro i livelli di una partita" },
    ],
    "pulci-best-": [   // domatore-di-pulci
      { id: "serie", name: "Dodici di fila", desc: "metti dodici atterraggi perfetti di fila" },
      { id: "cerchi", name: "Sputafuoco", desc: "infila 30 cerchi di fuoco in una sola partita" },
      { id: "doppio", name: "Doppio salto", desc: "salta oltre una piattaforma e atterra su quella dopo" },
    ],
    "vigile-best-": [   // vigile-urbano
      { id: "liscio", name: "Liscio come l'olio", desc: "arriva a fine turno senza incidenti, con almeno 90 auto passate" },
      { id: "ambulanze", name: "Strada alle sirene", desc: "fai passare cinque ambulanze senza farle aspettare troppo" },
      { id: "scorrevole", name: "Traffico scorrevole", desc: "fai passare 40 auto di fila senza incidenti né ambulanze in ritardo" },
    ],
    "sopra-best-": [   // sopra-e-sotto
      { id: "lampo", name: "Colpo d'occhio", desc: "risolvi uno schema da 5×5 o più in meno di 50 secondi" },
      { id: "pulito", name: "Nemmeno un errore", desc: "risolvi uno schema da 5×5 o più senza mai creare un conflitto" },
      { id: "tutti", name: "Serie completa", desc: "risolvi tutti e cinque gli schemi di una serie" },
    ],
    "lana-best-": [   // filo-di-lana
      { id: "lampo", name: "Filo veloce", desc: "chiudi una figura da 6×6 o più in meno di 60 secondi" },
      { id: "pulito", name: "Senza ripensamenti", desc: "chiudi una figura da 5×5 o più senza mai togliere un filo messo" },
      { id: "tutte", name: "Gomitolo finito", desc: "chiudi tutte e cinque le figure di una serie" },
    ],
    "biglie-best-": [   // biglie-in-cortile
      { id: "pulizia", name: "Colpo grosso", desc: "vinci almeno sette biglie in una sola partita" },
      { id: "zero", name: "Quasi a secco", desc: "vinci una partita lasciando all'avversario al massimo una biglia" },
      { id: "tutte", name: "Re del cortile", desc: "vinci tutte e tre le partite di una giornata" },
    ],
    "orto-best-": [   // orto-di-nonna
      { id: "zucche", name: "Re delle zucche", desc: "raccogli 15 zucche in una giornata" },
      { id: "spaventapasseri", name: "Spaventapasseri", desc: "caccia 15 corvi in una giornata" },
      { id: "ordini", name: "Ordine del mercato", desc: "vendi sei volte la coltura richiesta dal mercato in una giornata" },
    ],
    "matassa-best-": [   // matassa
      { id: "lampo", name: "Colpo di forbici", desc: "sbroglia una matassa da 10 nodi o più in meno di 15 secondi" },
      { id: "pochi", name: "Poche mosse", desc: "sbroglia una matassa da 10 nodi o più con non più mosse di nodi" },
      { id: "tutte", name: "Tutte sbrogliate", desc: "sbroglia tutte e cinque le matasse di una serie" },
    ],
    "specchi-best-": [   // specchi-e-raggi
      { id: "lampo", name: "Raggio lampo", desc: "risolvi uno schema in meno di 15 secondi" },
      { id: "essenziale", name: "Neanche uno di scorta", desc: "a Difficile, risolvi uno schema usando esattamente gli specchi del progetto" },
      { id: "tutti", name: "Tutti gli schemi", desc: "risolvi tutti e cinque gli schemi di una serie" },
    ],
    "esagoni-best-": [   // esagoni
      { id: "essenziale", name: "Strada dritta", desc: "vinci una partita con al massimo tre pedine più del lato del campo" },
      { id: "grande", name: "Campo grande", desc: "vinci la partita sul campo da 11×11" },
      { id: "tutte", name: "Tutte e tre", desc: "vinci tutte e tre le partite della sfida" },
    ],
    "tangram-best-": [   // tangram
      { id: "lampo", name: "Colpo d'occhio", desc: "componi una figura da cinque pezzi o più in meno di 40 secondi" },
      { id: "sette", name: "Tutti e sette", desc: "componi la figura da sette pezzi in meno di 90 secondi" },
      { id: "tutti", name: "Tangram completo", desc: "componi tutte e cinque le figure di una serie" },
    ],
    "fune-best-": [   // tiro-alla-fune
      { id: "ritmo", name: "Tiri perfetti", desc: "metti otto tiri perfetti di fila in un incontro" },
      { id: "lampo", name: "Strappo lampo", desc: "vinci un incontro contro la terza squadra o una successiva in meno di 10 secondi" },
      { id: "campioni", name: "Campioni del paese", desc: "batti tutte e cinque le squadre" },
    ],
    "onda-best-": [   // onda-perfetta
      { id: "doppio", name: "Doppio avvitamento", desc: "fai due giri completi in un solo salto e atterra pulito" },
      { id: "combo", name: "Serie al massimo", desc: "arriva a ×5 con atterraggi puliti dopo i giri" },
      { id: "trio", name: "Tre perfetti", desc: "tre atterraggi perfetti di fila" },
    ],
    "tuffi-best-": [   // gara-di-tuffi
      { id: "pulita", name: "Entrata pulita", desc: "entra in acqua a meno di 3° dalla verticale" },
      { id: "giuria", name: "Dieci dalla giuria", desc: "ottieni almeno 9 da tutti e cinque i giudici in un tuffo" },
      { id: "triplo", name: "Triplo salto", desc: "riesci un tuffo da tre salti o più entrando a meno di 20° dalla verticale" },
    ],
    "tombola-best-": [   // tombola
      { id: "tombola", name: "Doppia tombola", desc: "vinci due tombole nella stessa partita" },
      { id: "quattro", name: "Pioggia di premi", desc: "vinci quattro premi diversi nello stesso giro" },
      { id: "lampo", name: "Dito veloce", desc: "rivendica un premio entro mezzo secondo da quando ne hai diritto" },
    ],
    "sigilli-best-": [   // scacciaspiriti
      { id: "perfetti", name: "Mano di fata", desc: "sciogli otto sigilli di fila con un tratto Perfetto" },
      { id: "doppio", name: "Doppio colpo", desc: "sciogli due sigilli di fila a meno di 0,45 secondi l'uno dall'altro, il secondo con un tratto Perfetto" },
      { id: "tranquilla", name: "Notte tranquilla", desc: "supera nove ondate di fila senza perdere olio (quindici a Facile)" },
    ],
    "lampadine-best-": [   // lampadine
      { id: "lampo", name: "Lampo", desc: "risolvi uno schema in meno di 30 secondi" },
      { id: "perfetto", name: "Senza sbagli", desc: "risolvi uno schema senza aiuti e senza mai mettere due lampadine che si vedono o sbagliare un numero" },
      { id: "senzaiuti", name: "Tutto da solo", desc: "risolvi gli otto schemi di una difficoltà senza chiedere aiuto" },
    ],
    "ragno-best-": [   // ragno-tessitore
      { id: "mille", name: "Mille metri", desc: "attraversa 1.000 metri di giardino in un viaggio" },
      { id: "rugiada", name: "Cinquanta gocce", desc: "raccogli 50 gocce di rugiada in un viaggio" },
      { id: "volo", name: "Gran volo", desc: "fai un salto di 60 metri senza filo" },
    ],
    "fuochi-best-": [   // notte-dei-fuochi
      { id: "tutte", name: "Cielo pulito", desc: "fai scoppiare tutte le lanterne di un cielo, dal terzo in poi" },
      { id: "catena", name: "Catena lunga", desc: "arriva al decimo anello di una catena" },
      { id: "notte", name: "Gran finale", desc: "supera tutti e quindici i cieli senza perdere un razzo di scorta" },
    ],
    "macchinine-best-": [   // pista-delle-macchinine
      { id: "vittoria", name: "Prima bandiera", desc: "vinci una gara" },
      { id: "pulito", name: "Mai fuori pista", desc: "finisci una gara senza uscire di pista" },
      { id: "tris", name: "Campione del circolo", desc: "vinci tutte e tre le gare" },
    ],
    "perle-best-": [   // perle-degli-abissi
      { id: "abisso", name: "Dal fondo dell'abisso", desc: "prendi una perla a più di 110 metri" },
      { id: "carico", name: "Rete piena", desc: "porta in barca cinque perle in una volta" },
      { id: "tesoro", name: "Tutto il tesoro", desc: "porta in barca tutte le perle del mare in una giornata" },
    ],
    "biliardino-best-": [   // biliardino
      { id: "cappotto", name: "Cappotto", desc: "vinci la partita senza subire gol" },
      { id: "rimonta", name: "Rimonta", desc: "vinci una partita in cui eri sotto di due gol" },
      { id: "portiere", name: "Gol del portiere", desc: "segna con un tiro del tuo portiere" },
    ],
    "barattoli-best-": [   // tiro-ai-barattoli
      { id: "strike", name: "Tutte con un tiro", desc: "butta giù tutte le lattine di un banco con una pallina sola" },
      { id: "tris", name: "Tre di fila", desc: "pulisci tre banchi di fila, ognuno con un tiro solo" },
      { id: "fiera", name: "Re della fiera", desc: "finisci i dieci banchi senza perdere un gettone" },
    ],
    "regata-best-": [   // regata
      { id: "vittoria", name: "Primo al traguardo", desc: "vinci una prova" },
      { id: "testa", name: "Sempre in testa", desc: "vinci una prova passando primo a tutte e tre le boe" },
      { id: "regata", name: "Campione della regata", desc: "vinci tutte e tre le prove" },
    ],
    "ingorgo-best-": [   // ingorgo
      { id: "minimo", name: "Al primo colpo", desc: "risolvi un ingorgo con il numero minimo di mosse" },
      { id: "esperto", name: "Vigile esperto", desc: "risolvi con le mosse minime un ingorgo che ne chiede almeno 25" },
      { id: "autista", name: "Autista provetto", desc: "finisci i dieci ingorghi di una difficoltà con almeno due stelle ciascuno" },
    ],
    "giocoliere-best-": [   // giocoliere-in-piazza
      { id: "sette", name: "Sette in aria", desc: "arriva a far girare sette palline" },
      { id: "cento", name: "Cento di fila", desc: "fai una serie di 100 prese senza errori" },
      { id: "pomodori", name: "Schiva-pomodori", desc: "lascia cadere 10 pomodori in uno spettacolo" },
    ],
    "settemezzo-best-": [   // sette-e-mezzo
      { id: "reale", name: "Sette e mezzo reale", desc: "fai sette e mezzo con due carte sole" },
      { id: "matta", name: "Grazie, matta", desc: "vinci una mano arrivando a sette e mezzo con la matta" },
      { id: "filotto", name: "Filotto", desc: "vinci cinque mani di fila" },
      { id: "banco", name: "Sbanca il banco", desc: "finisci le dodici mani con almeno 250 fiches" },
    ],
    "legno-best-": [   // labirinto-di-legno
      { id: "lampo", name: "Lampo", desc: "finisci un labirinto in meno di 12 secondi" },
      { id: "pulito", name: "Mano ferma", desc: "finisci tutti e otto i labirinti senza far cadere una biglia" },
      { id: "stelle", name: "Tutte le stelle", desc: "raccogli tutte le stelle degli otto labirinti in una partita" },
    ],
    "domino-best-": [   // domino
      { id: "venti", name: "Venti!", desc: "fai 20 punti con una tessera sola, il massimo possibile" },
      { id: "senza", name: "Senza pescare", desc: "finisci le tue tessere in una mano senza aver mai pescato" },
      { id: "cappotto", name: "Cappotto", desc: "vinci la partita con il computer sotto i 50 punti" },
    ],
    "formazione-best-": [   // formazione-in-volo
      { id: "velluto", name: "Mano di velluto", desc: "fai tre agganci perfetti di fila" },
      { id: "fiore", name: "Il Fiore", desc: "completa la formazione del Fiore, l'ultima" },
      { id: "pulito", name: "Squadra perfetta", desc: "completa tutte e sei le formazioni senza nemmeno un urto" },
    ],
    "parole-best-": [   // pioggia-di-parole
      { id: "serie", name: "Dita d'oro", desc: "scrivi 25 parole di fila senza sbagliare una lettera" },
      { id: "diluvio", name: "Diluvio", desc: "arriva al livello 10" },
      { id: "lunga", name: "Parolona", desc: "completa una parola di almeno 11 lettere" },
    ],
    "piramide-best-": [   // solitario-piramide
      { id: "piramide", name: "Piramide sgombrata", desc: "togli tutte le 28 carte di una piramide" },
      { id: "tre", name: "Tre su tre", desc: "sgombra tutte e tre le piramidi di una partita" },
      { id: "campione", name: "Faraone", desc: "sgombra una piramide a Difficile" },
    ],
    "cinquefila-best-": [   // cinque-in-fila
      { id: "lampo", name: "Cinque veloce", desc: "vinci in 12 mosse o meno" },
      { id: "pulita", name: "Sempre un passo avanti", desc: "vinci senza che il computer arrivi mai a quattro in fila" },
      { id: "campione", name: "Maestro delle pietre", desc: "vinci una partita a Difficile" },
    ],
    "luci-best-": [   // spegni-le-luci
      { id: "perfetto", name: "Mano ferma", desc: "risolvi tutte e sei le piazze col minimo di tocchi" },
      { id: "lampo", name: "Lampionaio", desc: "risolvi in meno di 15 secondi una piazza che chiede almeno 6 tocchi" },
      { id: "notte", name: "Notte fonda", desc: "spegni tutte le piazze a Difficile" },
    ],
    "incastro-best-": [   // puzzle-a-incastro
      { id: "lampo", name: "Mani di fata", desc: "finisci un puzzle di almeno 24 tessere in meno di due minuti" },
      { id: "grande", name: "Quarantotto", desc: "finisci il puzzle da 48 tessere" },
      { id: "bordo", name: "Prima la cornice", desc: "metti tutte le tessere del bordo prima di quelle in mezzo" },
    ],
    "supertris-best-": [   // super-tris
      { id: "dominio", name: "Cinque quadrati", desc: "vinci conquistando almeno cinque tris piccoli" },
      { id: "lampo", name: "Partita lampo", desc: "vinci in 20 mosse o meno" },
      { id: "campione", name: "Gran tris", desc: "vinci una partita a Difficile" },
    ],
    "oca-best-": [   // gioco-dell-oca
      { id: "oche", name: "Stormo d'oche", desc: "atterra su un'oca cinque volte nella stessa partita" },
      { id: "salvo", name: "Scampato", desc: "vinci dopo essere finito nel pozzo o in prigione" },
      { id: "primo", name: "Re dell'oca", desc: "arriva primo a Difficile" },
    ],
    "pioli-best-": [   // solitario-dei-pioli
      { id: "uno", name: "Uno solo", desc: "lascia una sola biglia sulla tavola" },
      { id: "centro", name: "Nel mezzo", desc: "finisci la croce inglese con l'ultima biglia al centro" },
      { id: "pulito", name: "Tavola europea", desc: "lascia al massimo tre biglie sulla tavola europea" },
    ],
    "hanoi-best-": [   // torre-di-hanoi
      { id: "perfetto", name: "Mossa giusta", desc: "sposta una torre di almeno 5 dischi nel numero minimo di mosse" },
      { id: "otto", name: "Otto piani", desc: "sposta la torre da 8 dischi" },
      { id: "lampo", name: "Mani veloci", desc: "sposta la torre da 6 dischi in meno di un minuto" },
    ],
    "filetto-best-": [   // filetto
      { id: "mulino", name: "Mugnaio", desc: "fai filetto cinque volte nella stessa partita" },
      { id: "intatto", name: "Quasi intatto", desc: "vinci con almeno sette pedine" },
      { id: "campione", name: "Maestro del mulino", desc: "vinci una partita a Difficile" },
    ],
    "raddoppia-best-": [   // raddoppia
      { id: "mille", name: "Mille e ventiquattro", desc: "crea una tessera da 1024" },
      { id: "duemila", name: "Duemilaquarantotto", desc: "crea una tessera da 2048" },
      { id: "pietre", name: "Più duro del sasso", desc: "crea una tessera da 512 a Difficile" },
    ],
    "tavola-best-": [   // tavola-reale
      { id: "gammon", name: "Gammon", desc: "vinci prima che il computer abbia fatto uscire una sola pedina" },
      { id: "colpi", name: "Tre sulla barra", desc: "colpisci tre pedine del computer nella stessa partita" },
      { id: "campione", name: "Re della tavola", desc: "vinci una partita a Difficile" },
    ],
    "scacchi-best-": [   // scacchi
      { id: "lampo", name: "Matto lampo", desc: "vinci in 25 mosse o meno" },
      { id: "promozione", name: "Promozione", desc: "porta un pedone fino in fondo e fallo diventare donna" },
      { id: "campione", name: "Gran maestro", desc: "vinci una partita a Difficile" },
    ],
    "mancala-best-": [   // mancala
      { id: "catena", name: "Tre di fila", desc: "fai cadere l'ultimo seme nel granaio tre volte nello stesso turno" },
      { id: "bottino", name: "Gran bottino", desc: "cattura almeno 10 semi in una volta" },
      { id: "maestro", name: "Maestro dei semi", desc: "vinci una partita a Difficile" },
    ],
    "limonata-best-": [   // limonata-fresca
      { id: "cento", name: "Cento bicchieri", desc: "vendi 100 bicchieri in un solo giorno" },
      { id: "stelle", name: "Fama alle stelle", desc: "porta la fama del chiosco a quattro stelle e mezza" },
      { id: "tesoretto", name: "Tesoretto", desc: "finisci l'estate con almeno 400 euro in cassa" },
    ],
    "occhio-best-": [   // occhio-attento
      { id: "occhiolungo", name: "Occhio di lince", desc: "finisci una scena senza nemmeno un tocco sbagliato" },
      { id: "lampo", name: "Colpo d'occhio", desc: "trova tutte le differenze di una scena in meno di 20 secondi" },
      { id: "tutte", name: "Niente sfugge", desc: "trova tutte le differenze in tutte e 5 le scene a Difficile" },
    ],
    "dadi-best-": [   // poker-di-dadi
      { id: "generale", name: "Generale!", desc: "fai cinque dadi uguali" },
      { id: "bonus", name: "Parte alta piena", desc: "arriva a 63 nella parte alta e prendi il bonus di 35" },
      { id: "trecento", name: "Trecento", desc: "fai almeno 300 punti in una partita" },
    ],
    "curling-best-": [   // curling
      { id: "bottone", name: "Sul bottone", desc: "ferma una stone sul bottone, il cerchietto al centro della casa" },
      { id: "tris", name: "Mano da tre", desc: "segna almeno 3 punti in una sola mano" },
      { id: "campione", name: "Campione del ghiaccio", desc: "vinci una partita a Difficile" },
    ],
    "navale-best-": [   // battaglia-navale
      { id: "cecchino", name: "Occhio di falco", desc: "vinci sparando 40 colpi o meno" },
      { id: "intatta", name: "Flotta intatta", desc: "vinci senza perdere nemmeno una nave" },
      { id: "ammiraglio", name: "Grande ammiraglio", desc: "vinci una battaglia a Difficile" },
    ],
    "cassaforte-best-": [   // cassaforte
      { id: "lampo", name: "Mano lesta", desc: "apri una cassaforte in meno di 30 secondi" },
      { id: "fiuto", name: "Fiuto da scassinatore", desc: "apri una cassaforte in 3 tentativi o meno" },
      { id: "scassinatore", name: "Colpo grosso", desc: "apri tutte e 5 le casseforti a Difficile" },
    ],
    "quadratini-best-": [   // punti-e-quadratini
      { id: "catena", name: "Catena", desc: "conquista 5 quadratini nello stesso turno" },
      { id: "campione", name: "Maestro del quaderno", desc: "vinci una partita a Difficile" },
      { id: "dominio", name: "Dominio", desc: "conquista almeno 18 quadratini su 25" },
    ],
    "ape-best-": [   // ape-ronzina
      { id: "venti", name: "Venti", desc: "fai 20 punti in un volo" },
      { id: "cinquanta", name: "Cinquanta", desc: "fai 50 punti in un volo" },
      { id: "nettare", name: "Barattolo di miele", desc: "raccogli il nettare di 10 fiori in un volo" },
    ],
    "quattro-best-": [   // quattro-in-fila
      { id: "diagonale", name: "In diagonale", desc: "vinci una partita con quattro pedine in diagonale" },
      { id: "tris", name: "Tris di vittorie", desc: "vinci tre partite di fila contro il computer" },
      { id: "fulmine", name: "Fulmine", desc: "vinci usando al massimo 10 pedine" },
    ],
    "quindici-best-": [   // quindici
      { id: "lampo", name: "Lampo", desc: "risolvi uno schema 3×3 in 25 secondi" },
      { id: "risparmio", name: "Mosse contate", desc: "risolvi uno schema 4×4 in al massimo 120 mosse" },
      { id: "maestro", name: "Tutto in ordine", desc: "risolvi tutti e sei gli schemi" },
    ],
    "palleggi-best-": [   // palleggi
      { id: "cinquanta", name: "Cinquanta", desc: "fai 50 punti in una partita" },
      { id: "cento", name: "Cento", desc: "fai 100 punti in una partita" },
      { id: "stelle", name: "Pioggia di stelle", desc: "prendi 10 stelle col pallone in una partita" },
    ],
    "coro-best-": [   // coro-degli-animali
      { id: "dieci", name: "Dieci giri", desc: "completa il giro 10" },
      { id: "venti", name: "Venti giri", desc: "completa il giro 20" },
      { id: "perfetto", name: "Orecchio perfetto", desc: "supera il giro 15 senza nessuna stonatura" },
    ],
    "gemelle-best-": [   // carte-gemelle
      { id: "memoria", name: "Memoria d'elefante", desc: "finisci un livello da almeno 8 coppie senza errori" },
      { id: "combo", name: "Combo da sei", desc: "trova sei coppie di fila senza sbagliare" },
      { id: "tutte", name: "Mazzo finito", desc: "finisci tutti gli otto livelli" },
    ],
    "mongolfiera-best-": [   // mongolfiera
      { id: "perfetta", name: "Senza una sbavatura", desc: "indovina una parola di almeno 7 lettere senza errori e senza aiuti" },
      { id: "proverbio", name: "Saggezza popolare", desc: "indovina un proverbio" },
      { id: "dieci", name: "Dieci su dieci", desc: "indovina tutte le dieci parole di un volo" },
    ],
    "riccio-best-": [   // riccio-goloso
      { id: "tutti", name: "Pancia piena", desc: "finisci tutti i dodici livelli in una partita" },
      { id: "perfetto", name: "Tutte le stelle", desc: "prendi tutte le 36 stelle in una partita" },
      { id: "doppio", name: "Due in un colpo", desc: "taglia due corde con un gesto solo" },
    ],
    "dischetto-best-": [   // dal-dischetto
      { id: "incrocio", name: "All'incrocio", desc: "segna un rigore all'incrocio dei pali" },
      { id: "saracinesca", name: "Saracinesca", desc: "para tre rigori nella stessa partita" },
      { id: "coppa", name: "Coppa in bacheca", desc: "vinci la finale della Coppa dei Rigori" },
    ],
    "boscaiolo-best-": [   // boscaiolo
      { id: "cento", name: "Cento colpi", desc: "dai 100 colpi d'ascia in una partita" },
      { id: "inverno", name: "Fino all'inverno", desc: "taglia fino a vedere la neve (300 colpi)" },
      { id: "oro", name: "Vena d'oro", desc: "taglia 10 ciocchi d'oro in una partita" },
    ],
    "buca-best-": [   // buca-golosa
      { id: "torre", name: "Giù la torre", desc: "inghiotti la torre in centro città" },
      { id: "rivale", name: "Pesce grande", desc: "inghiotti una buca rivale" },
      { id: "metropoli", name: "Metropoli in un boccone", desc: "inghiotti almeno metà delle cose della città in una partita" },
    ],
    "dama-best-": [   // dama
      { id: "dama", name: "Fai dama", desc: "porta una pedina fino in fondo alla scacchiera" },
      { id: "retata", name: "Retata", desc: "prendi almeno tre pezzi in una mossa sola" },
      { id: "campione", name: "Batti il Campione", desc: "vinci una partita a Difficile" },
    ],
    "lancio-best-": [   // lancio-libero
      { id: "centro", name: "Nel mezzo", desc: "atterra nel centro del bersaglio" },
      { id: "anelli", name: "Collana di anelli", desc: "prendi tutti gli anelli di un lancio" },
      { id: "brivido", name: "Sangue freddo", desc: "apri il paracadute sotto i 120 metri e atterra comunque sul bersaglio" },
    ],
    "fili-best-": [   // fili-di-luce
      { id: "lampo", name: "Lampo di genio", desc: "risolvi una griglia da 7×7 in su in meno di 20 secondi, senza aiuti" },
      { id: "perfetto", name: "Tutto illuminato", desc: "finisci una partita con tutte e dieci le griglie piene" },
      { id: "maestro", name: "Maestro dei fili", desc: "finisci tutte e dieci le griglie" },
    ],
    "capostazione-best-": [   // capostazione
      { id: "senzaerrori", name: "Puntuale come un orologio", desc: "finisci un livello, dal terzo in poi, senza un treno sbagliato" },
      { id: "serie", name: "Serie d'oro", desc: "porta 30 treni giusti di fila" },
      { id: "capolinea", name: "Capolinea", desc: "finisci il decimo livello" },
    ],
    "pizzeria-best-": [   // pizzeria-svelta
      { id: "puntogiusto", name: "Al punto giusto", desc: "sforna 10 pizze perfette in una partita" },
      { id: "esaurito", name: "Tutto esaurito", desc: "chiudi una giornata, dalla quarta in poi, senza un cliente scontento" },
      { id: "stellato", name: "Pizzeria stellata", desc: "arriva alla fine dell'ottava giornata" },
    ],
    "teschi-best-": [   // teschi-e-fiocchi
      { id: "fullcombo", name: "Full combo!!", desc: "finisci una canzone senza mancare una freccia" },
      { id: "vittoria", name: "Regina della pista", desc: "vinci una sfida contro la CPU o contro un'amica" },
      { id: "squadra", name: "Tutta la squadra", desc: "finisci una canzone con ognuna delle quattro ragazze" },
    ],
    "lumi-best-": [   // lumi-sul-palco
      { id: "fullcombo", name: "Nessun passo falso", desc: "finisci una canzone senza mancare una nota" },
      { id: "stella", name: "Stella del palco", desc: "ottieni il rango S in una canzone" },
      { id: "tournee", name: "Tournée", desc: "finisci tutte e tre le canzoni" },
    ],
    "ruggine-best-": [   // strada-di-ruggine
      { id: "speronata", name: "Speronata", desc: "investi cinque nemici con un veicolo" },
      { id: "leggendaria", name: "Leggendaria", desc: "trova un'arma leggendaria" },
      { id: "oasi", name: "L'Oasi delle Rondini", desc: "sconfiggi lo Sciacallo e arriva all'Oasi" },
    ],
    "salvamariky-best-": [   // salva-mariky
      { id: "intatto", name: "Senza un graffio", desc: "finisci un livello senza farti colpire e senza cadere" },
      { id: "monete", name: "Salvadanaio", desc: "raccogli 100 monete in una partita" },
      { id: "eroe", name: "Eroe", desc: "sconfiggi il Barone Grugno e salva Mariky" },
    ],
    "bollasubolla-best-": [   // bolla-su-bolla
      { id: "valanga", name: "Valanga", desc: "fai cadere dieci bolle con un tiro solo" },
      { id: "sponda", name: "Di sponda", desc: "fai scoppiare un gruppo con un tiro che ha rimbalzato due volte" },
      { id: "fondo", name: "Fino in fondo", desc: "finisci il ventiquattresimo livello" },
    ],
    "cinque-best-": [   // cinque-lettere
      { id: "indue", name: "In due", desc: "indovina una parola in due tentativi o meno" },
      { id: "lampo", name: "Lampo", desc: "indovina una parola in meno di 30 secondi" },
      { id: "vocabolario", name: "Vocabolario", desc: "indovina tutte e cinque le parole di una partita" },
    ],
    "crucipuzzle-best-": [   // crucipuzzle
      { id: "occhio", name: "Occhio di lince", desc: "risolvi uno schema senza aiuti" },
      { id: "lampo", name: "Lampo", desc: "risolvi uno schema in meno di un minuto e mezzo" },
      { id: "enigmista", name: "Enigmista", desc: "risolvi tutti e cinque gli schemi di una partita" },
    ],
    "tende-best-": [   // tende-e-alberi
      { id: "perfetto", name: "Perfetto", desc: "sistema un prato senza errori e senza aiuti" },
      { id: "lampo", name: "Lampo", desc: "sistema un prato in meno di un minuto" },
      { id: "campeggio", name: "Campeggio pieno", desc: "sistema tutti e cinque i prati di una partita" },
    ],
    "ponti-best-": [   // ponti
      { id: "perfetto", name: "Perfetto", desc: "collega un arcipelago senza errori e senza aiuti" },
      { id: "lampo", name: "Lampo", desc: "collega un arcipelago in meno di un minuto e mezzo" },
      { id: "architetto", name: "Architetto", desc: "collega tutti e cinque gli arcipelaghi di una partita" },
    ],
    "kakuro-best-": [   // kakuro
      { id: "perfetto", name: "Perfetto", desc: "risolvi uno schema senza errori e senza aiuti" },
      { id: "lampo", name: "Lampo", desc: "risolvi uno schema in meno di 3 minuti" },
      { id: "cinque", name: "Tutti e cinque", desc: "risolvi tutti e cinque gli schemi di una partita" },
    ],
    "disegni-best-": [   // disegni-nascosti
      { id: "perfetto", name: "Perfetto", desc: "scopri un disegno senza errori e senza aiuti" },
      { id: "lampo", name: "Lampo", desc: "scopri un disegno in meno di un minuto" },
      { id: "galleria", name: "Galleria", desc: "scopri tutti e cinque i disegni di una partita" },
    ],
    "sudoku-best-": [   // sudoku
      { id: "perfetto", name: "Perfetto", desc: "risolvi uno schema senza errori e senza aiuti" },
      { id: "lampo", name: "Lampo", desc: "risolvi uno schema in meno di 4 minuti" },
      { id: "maratona", name: "Maratona", desc: "risolvi tutti e cinque gli schemi di una partita" },
    ],
    "pecore-best-": [   // pecore-testarde
      { id: "tutte", name: "Tutte a casa", desc: "porta all'ovile tutte le pecore di un livello" },
      { id: "risparmio", name: "Risparmio", desc: "supera un livello da almeno dieci pecore usando al massimo due compiti" },
      { id: "pastore", name: "Pastore", desc: "supera tutti e dieci i livelli" },
    ],
    "reversi-best-": [   // reversi
      { id: "angoli", name: "Quattro angoli", desc: "vinci una partita con tutti e quattro gli angoli tuoi" },
      { id: "schiacciante", name: "Schiacciante", desc: "vinci una partita con almeno 40 pedine di scarto" },
      { id: "campione", name: "Campione del circolo", desc: "batti la Campionessa, l'ultima avversaria del torneo" },
    ],
    "minato-best-": [   // campo-minato
      { id: "pulito", name: "A mani nude", desc: "bonifica un campo senza mettere nemmeno una bandierina" },
      { id: "lampo", name: "Lampo", desc: "bonifica un campo da 16×9 in meno di un minuto e mezzo" },
      { id: "artificiere", name: "Artificiere", desc: "bonifica tre campi di fila senza far scoppiare nemmeno una mina" },
    ],
    "solitario-best-": [   // solitario
      { id: "vittoria", name: "Vittoria", desc: "vinci una mano" },
      { id: "pulita", name: "Senza aiuti", desc: "vinci una mano senza annullare né chiedere aiuto" },
      { id: "lampo", name: "Lampo", desc: "vinci una mano pescando tre carte in meno di 3 minuti" },
    ],
    "corridoi-best-": [   // corridoi-di-ferro
      { id: "pulizia", name: "Pulizia", desc: "elimina tutti i nemici di un piano" },
      { id: "intatta", name: "Senza un graffio", desc: "finisci un piano senza subire danni" },
      { id: "reattore", name: "Il reattore", desc: "raggiungi l'ascensore del quinto piano, il reattore" },
    ],
    "bocce-best-": [   // bocce
      { id: "bacio", name: "A bacio", desc: "ferma una boccia attaccata al pallino" },
      { id: "poker", name: "Quattro su quattro", desc: "segna 4 punti in una sola giocata" },
      { id: "maestro", name: "Il Maestro", desc: "batti il Maestro, il sesto avversario" },
    ],
    "coltelli-best-": [   // lanciatore-di-coltelli
      { id: "anguria", name: "L'anguria", desc: "spacca l'anguria, il primo numero speciale" },
      { id: "dieci", name: "Dieci bersagli", desc: "spacca il decimo bersaglio" },
      { id: "mele", name: "Guglielmo Tell", desc: "infilza 10 mele nella stessa partita" },
    ],
    "cantina-best-": [   // casse-in-cantina
      { id: "perfetto", name: "Cinque perfette", desc: "sistema 5 cantine con il minimo di spinte nella stessa partita" },
      { id: "dieci", name: "Dieci cantine", desc: "sistema la decima cantina" },
      { id: "pulito", name: "Senza ripensamenti", desc: "sistema una cantina da 4 casse senza annullare e senza ricominciare" },
    ],
    "pollaio-best-": [   // guardia-del-pollaio
      { id: "orso", name: "Via l'orso", desc: "scaccia un orso" },
      { id: "intatta", name: "Notte tranquilla", desc: "supera una notte, dalla terza in poi, senza perdere neanche un difensore" },
      { id: "dieci", name: "Dieci notti", desc: "supera la decima notte" },
    ],
    "tuttogas-best-": [   // colline-a-tutto-gas
      { id: "capriola", name: "Capriola", desc: "fai un giro completo in aria e atterra sulle ruote" },
      { id: "luna", name: "Fin sulla Luna", desc: "arriva alla Luna, 1.600 metri dopo la partenza" },
      { id: "goccia", name: "All'ultima goccia", desc: "prendi una tanica con meno del 5% di benzina nel serbatoio" },
    ],
    "briscola-best-": [   // briscola
      { id: "ottanta", name: "Ottanta", desc: "fai almeno 80 punti in una mano" },
      { id: "netto", name: "Due a zero", desc: "batti un avversario senza perdere neanche una mano" },
      { id: "campione", name: "Campione del circolo", desc: "batti il Campione, il sesto avversario" },
    ],
    "scopa-best-": [   // scopa
      { id: "tris", name: "Tris di scope", desc: "fai 3 scope nella stessa smazzata" },
      { id: "piatto", name: "Piatto pieno", desc: "prendi carte, denari, settebello e primiera nella stessa smazzata" },
      { id: "campione", name: "Campione del circolo", desc: "batti il Campione, il sesto avversario" },
    ],
    "fagiolo-best-": [   // su-per-il-fagiolo
      { id: "mille", name: "Mille metri", desc: "sali fino a 1.000 metri sopra l'orto" },
      { id: "uova", name: "Paniere d'oro", desc: "raccogli 25 uova d'oro nella stessa partita" },
      { id: "schiaccia", name: "Schiacciatutto", desc: "schiaccia 5 nemici nella stessa partita" },
    ],
    "salsicce-best-": [   // ladro-di-salsicce
      { id: "fuga", name: "La grande fuga", desc: "scappa per 1.000 metri" },
      { id: "ghiotto", name: "Ghiottone", desc: "raccogli 150 ossi nella stessa partita" },
      { id: "intoccabile", name: "Intoccabile", desc: "corri 600 metri di fila senza inciampare" },
    ],
    "fusione-best-": [   // fusione-cosmica
      { id: "catena", name: "Reazione a catena", desc: "provoca 6 fusioni con un solo lancio" },
      { id: "sole", name: "Accendi una stella", desc: "fondi due Giove e crea il Sole" },
      { id: "trecento", name: "Trecento lanci", desc: "lascia cadere 300 corpi nella stessa partita" },
    ],
    "scala40-best-": [   // scala-40
      { id: "inmano", name: "Chiusura in mano", desc: "apri e chiudi nello stesso turno, calando tutte le carte in una volta" },
      { id: "jolly", name: "Ladro di jolly", desc: "prendi un jolly dal tavolo mettendo al suo posto la carta vera" },
      { id: "tris", name: "Tre di fila", desc: "chiudi tre smazzate di fila" },
    ],
    "fresche-best-": [   // avventure-fresche
      { id: "strike", name: "Valanga", desc: "travolgi 3 nemici con un solo blocco di ghiaccio preso a calci" },
      { id: "illeso", name: "Senza un graffio", desc: "sconfiggi un cattivo senza farti colpire neanche una volta" },
      { id: "ricetta", name: "La ricetta completa", desc: "riprendi la ricetta da tutti e quattro i cattivi, fino al Maresciallo Corno e alla gazza Arraffa" },
    ],
    "dolci-best-": [   // dolci-in-fila
      { id: "bomba", name: "Bomba di cioccolato", desc: "metti cinque dolci in fila e crea una bomba di cioccolato" },
      { id: "cascata", name: "Cascata da cinque", desc: "fai una cascata di 5 file con una mossa sola" },
      { id: "dieci", name: "Dieci livelli", desc: "supera il decimo livello" },
    ],
    "svelato-best-": [   // pianeta-svelato
      { id: "retata", name: "Retata", desc: "schiaccia 3 alieni chiudendoli dentro con una sola linea" },
      { id: "abbattuto", name: "Guardiano abbattuto", desc: "distruggi il guardiano di un pianeta con il laser" },
      { id: "novanta", name: "Quasi tutto", desc: "libera un pianeta svelandone almeno il 90%" },
    ],
    "controllo-best-": [   // torre-di-controllo
      { id: "tris", name: "Tris di atterraggi", desc: "fai atterrare 3 aerei in 3 secondi" },
      { id: "dodici", name: "Cielo affollato", desc: "abbi 12 aerei in volo nello stesso momento" },
      { id: "cinquanta", name: "Cinquanta a terra", desc: "fai atterrare 50 aerei nella stessa partita" },
    ],
    "bilico-best-": [   // palazzo-in-bilico
      { id: "perfetti", name: "Mano ferma", desc: "metti 5 piani PERFETTI di fila" },
      { id: "pulito", name: "Senza sbavature", desc: "finisci un palazzo senza far cadere neanche un piano" },
      { id: "grattacielo", name: "Il grattacielo", desc: "finisci il sesto palazzo, il Grattacielo di Vetro da 22 piani" },
    ],
    "affetta-best-": [   // affettafrutta
      { id: "combo", name: "Combo da sei", desc: "taglia 6 frutti con un fendente solo" },
      { id: "cento", name: "Cento al volo", desc: "in Classico, taglia 100 frutti di fila senza farne cadere neanche uno" },
      { id: "melagrana", name: "Melagrana sfinita", desc: "in Arcade, colpisci la melagrana finale almeno 20 volte" },
    ],
    "taxi-best-": [   // taxi-matto
      { id: "lampo", name: "Tre lampo", desc: "tre corse di fila con la valutazione LAMPO" },
      { id: "pulito", name: "Guida da manuale", desc: "cinque corse di fila senza nessun botto" },
      { id: "venti", name: "Turno da record", desc: "completa 20 corse nella stessa partita" },
    ],
    "orda-best-": [   // ultima-orda
      { id: "finale", name: "Sopravvissuto", desc: "completa una storia: sconfiggi il boss del quinto capitolo" },
      { id: "cinquecento", name: "Cinquecento", desc: "elimina 500 zombie nella stessa partita" },
      { id: "tutte", name: "Tutte le notti", desc: "completa le storie di tutte le sette ambientazioni" },
    ],
    "galoppo-best-": [   // galoppo-d-oro
      { id: "distacco", name: "Vittoria per distacco", desc: "vinci una corsa con almeno 5 lunghezze di vantaggio" },
      { id: "rimonta", name: "Rimonta dall'ultimo posto", desc: "vinci una corsa in cui a metà gara eri ultimo" },
      { id: "granpremio", name: "Il Gran Premio", desc: "vinci l'ottava corsa, il Gran Premio" },
    ],
    "piattello-best-": [   // tiro-al-piattello
      { id: "perfetto", name: "Turno perfetto", desc: "rompi tutti i piattelli di un turno" },
      { id: "doppiette", name: "Cinque doppiette", desc: "rompi entrambi i piattelli in 5 doppiette di fila" },
      { id: "cinque", name: "Tiratore scelto", desc: "supera 5 turni nella stessa gara" },
    ],
    "dardi-best-": [   // freccette-al-bar
      { id: "180", name: "Centottanta!", desc: "tre freccette nel triplo 20 nello stesso turno" },
      { id: "centro", name: "Chiusura al centro", desc: "vinci una partita chiudendo sul centro da 50" },
      { id: "campione", name: "Campione del bar", desc: "batti il Campione del Bar, l'ottavo sfidante" },
    ],
    "skate-best-": [   // rampa-volante
      { id: "720", name: "Settecentoventi", desc: "atterra un 720: due giri interi in aria" },
      { id: "combo", name: "Serie perfetta", desc: "atterra 15 trucchi di fila senza cadere" },
      { id: "parchi", name: "Tre parchi", desc: "supera il terzo parco, il parcheggio di notte" },
    ],
    "green-best-": [   // green-d-oro
      { id: "aquila", name: "Eagle!", desc: "chiudi una buca con due colpi sotto il par (o meglio)" },
      { id: "lungo", name: "Putt da lontano", desc: "imbuca un putt da almeno 8 metri" },
      { id: "giro", name: "Giro in par", desc: "finisci un giro di nove buche al par o sotto" },
    ],
    "giada-best-": [   // tessere-di-giada
      { id: "catena", name: "Catena di giada", desc: "fai 8 coppie di fila, ognuna a meno di 3 secondi dalla precedente" },
      { id: "lampo", name: "Mani svelte", desc: "libera un tavolo con almeno il 40% del tempo ancora da usare" },
      { id: "pulito", name: "Tavolo pulito", desc: "libera un tavolo senza coppie sbagliate, aiuti, rimescolate né tempo scaduto" },
    ],
    "temerario-best-": [   // cavaliere-temerario
      { id: "drago", name: "Ammazzadraghi", desc: "sconfiggi il drago Sbuffo e salva la principessa Melisenda" },
      { id: "intatto", name: "Senza un graffio", desc: "supera 5 stanze di fila senza mai morire" },
      { id: "fulmine", name: "Riflessi di fulmine", desc: "supera 5 pericoli di fila reagendo in meno di 0,4 secondi" },
    ],
    "chitarra-best-": [   // chitarra-infuocata
      { id: "combo", name: "Combo perfetta", desc: "suona una canzone senza mancare neanche una nota" },
      { id: "urlo", name: "Tutti gli urli", desc: "fai tutti gli urli di una canzone" },
      { id: "palco", name: "Padrone del palco", desc: "suona 5 canzoni nello stesso concerto" },
    ],
    "gocce-best-": [   // gocce-in-battaglia
      { id: "otto", name: "Otto in un colpo", desc: "conquista tutte e 8 le gocce intorno con una mossa sola" },
      { id: "cappotto", name: "Cappotto", desc: "dalla terza sfida in poi, vinci senza lasciare all'avversario neanche una goccia" },
      { id: "maestro", name: "Allievo del Maestro", desc: "batti il Gran Maestro, l'ottavo avversario" },
    ],
    "ring-best-": [   // re-del-ring
      { id: "campione", name: "Campione!", desc: "batti il Barone Nero e conquista la cintura" },
      { id: "rapido", name: "Schienata lampo", desc: "vinci un incontro in meno di 30 secondi" },
      { id: "rimonta", name: "Rimonta", desc: "vinci un incontro dopo essere sceso sotto il 25% di energia" },
    ],
    "ombra-best-": [   // il-ninja-dell-ombra
      { id: "maestro", name: "Il maestro è battuto", desc: "sconfiggi il Signore delle Nebbie e libera la principessa" },
      { id: "parata", name: "Lama che para", desc: "respingi 5 proiettili con la spada nella stessa tappa" },
      { id: "illeso", name: "Come un'ombra", desc: "supera una tappa senza perdere vite" },
    ],
    "sedici-best-": [   // sedici-battiti
      { id: "combo", name: "Combo piena", desc: "finisci una canzone senza mancare neanche un segnale" },
      { id: "ss", name: "Voto SS", desc: "fai almeno 950.000 punti in una canzone" },
      { id: "cento", name: "Cento di fila", desc: "prendi 100 segnali di fila senza mancarne uno" },
    ],
    "colline-best-": [   // duello-sulle-colline
      { id: "centro", name: "Tre in pieno", desc: "colpisci in pieno i carri nemici tre volte nella stessa battaglia" },
      { id: "primo", name: "Al primo colpo", desc: "colpisci un nemico con il primo tiro di una battaglia" },
      { id: "illeso", name: "Senza un graffio", desc: "vinci una battaglia senza subire danni" },
    ],
    "demone-best-": [   // le-scale-del-demone
      { id: "demone", name: "Ammazzademoni", desc: "sconfiggi il Demone, che aspetta ogni 5 piani" },
      { id: "tesori", name: "Cacciatore di tesori", desc: "trova il tesoro in 5 piani di fila" },
      { id: "lampo", name: "Piano lampo", desc: "esci da un piano in meno di 20 secondi" },
    ],
    "botte-best-": [   // botte-da-strada
      { id: "senza", name: "Senza un graffio", desc: "finisci una missione senza perdere vite" },
      { id: "tris", name: "Tre in un colpo", desc: "colpisci tre Corvi con un colpo solo (un barile lanciato fa al caso tuo)" },
      { id: "mani", name: "A mani nude", desc: "stendi un Bestione senza usare armi contro di lui" },
    ],
    "dj-best-": [   // notte-da-dj
      { id: "combo", name: "Combo piena", desc: "finisci una canzone senza nessun BAD e nessun POOR" },
      { id: "scratch", name: "Re dello scratch", desc: "prendi 20 scratch di fila senza sbagliarne uno" },
      { id: "aaa", name: "Tripla A", desc: "supera una canzone con il voto AAA" },
    ],
    "soccorso-best-": [   // soccorso-lunare
      { id: "piazzola", name: "Atterraggio di precisione", desc: "posati sulla piazzola più piccola, quella da 150" },
      { id: "ondata", name: "Ondata perfetta", desc: "salva tutti e sei gli astronauti di un'ondata senza perdere moduli" },
      { id: "dischi", name: "Tiro al disco", desc: "abbatti 3 dischi volanti nella stessa ondata" },
    ],
    "pallino-best-": [   // il-viaggio-di-pallino
      { id: "banchetto", name: "Banchetto", desc: "mangia 4 fantasmi con la stessa pillola" },
      { id: "aereo", name: "Abbattuto in volo", desc: "mangia un fantasma in aereo" },
      { id: "liscio", name: "Viaggio liscio", desc: "arriva in fondo a un'andata o a un ritorno senza perdere vite" },
    ],
    "tubi-best-": [   // tubi-e-topi
      { id: "artificiere", name: "Artificiere", desc: "calcia via 3 bombe nello stesso stage" },
      { id: "piccioni", name: "Due piccioni", desc: "scaccia 2 topi con un colpo solo di chiave" },
      { id: "calda", name: "Acqua sempre calda", desc: "riempi la vasca senza farla mai scendere sotto il 30%" },
    ],
    "pinguini-best-": [   // guerra-dei-pinguini
      { id: "tutte", name: "Tutte di là", desc: "vinci un round mandando tutte e dieci le palle dall'altra parte" },
      { id: "sponda", name: "Tiro di sponda", desc: "stordisci il rivale con una palla che ha rimbalzato su una sponda" },
      { id: "netto", name: "Due a zero", desc: "batti un avversario senza perdere neanche un round" },
    ],
    "campanelle-best-": [   // campanelle-volanti
      { id: "arcobaleno", name: "Arcobaleno", desc: "prendi una campanella di ognuno dei cinque colori nella stessa partita" },
      { id: "filotto", name: "Filotto giallo", desc: "prendi una campanella gialla da 5.000" },
      { id: "capo", name: "Capo senza graffi", desc: "sconfiggi un capo senza farti colpire durante lo scontro" },
    ],
    "salomone-best-": [   // la-chiave-del-mago
      { id: "drago", name: "Ammazzadraghi", desc: "togli il pavimento a un drago e fallo spiaccicare" },
      { id: "lampo", name: "Mago lampo", desc: "esci da una sala con più di metà candela ancora accesa" },
      { id: "gemma", name: "Cacciatore di gemme", desc: "prendi una gemma" },
    ],
    "manopole-best-": [   // hockey-a-manopole
      { id: "cappotto", name: "Cappotto", desc: "vinci una partita 3 a 0" },
      { id: "portiere", name: "Gol del portiere", desc: "segna con il tuo portiere" },
      { id: "rimonta", name: "Rimonta", desc: "vinci una partita dopo essere stato sotto di due gol" },
    ],
    "forza-best-": [   // pugno-da-record
      { id: "max", name: "999!", desc: "fai segnare al display il massimo, 999 kg" },
      { id: "primo", name: "Al primo colpo", desc: "batti tre campioni di fila, ognuno con il primo pugno" },
      { id: "acciaio", name: "Pugni d'acciaio", desc: "tira tre pugni da 950 kg o più nella stessa partita" },
    ],
    "trappola-best-": [   // trappola-aliena
      { id: "capo", name: "Giù il capo", desc: "seppellisci il capo rosso" },
      { id: "lampo", name: "Quartiere lampo", desc: "libera un quartiere in meno di 40 secondi" },
      { id: "illeso", name: "Ronda tranquilla", desc: "libera un quartiere senza perdere vite" },
    ],
    "pachinko-best-": [   // pachinko-della-fortuna
      { id: "sette", name: "Tris di sette", desc: "fai scattare la febbre con 7 7 7" },
      { id: "doppia", name: "Doppia febbre", desc: "fai scattare due febbri nella stessa partita" },
      { id: "porta", name: "Porta piena", desc: "fai entrare 6 biglie nella porta durante una sola febbre" },
    ],
    "rotola-best-": [   // rotola-e-centra
      { id: "cento", name: "Angolo da 100", desc: "fai entrare la pallina in un buco da 100" },
      { id: "duecento", name: "Doppio cento", desc: "due palline nei buchi da 100 nello stesso round" },
      { id: "centro", name: "Tris al centro", desc: "tre palline di fila nel 50 al centro" },
    ],
    "monete-best-": [   // cascata-di-monete
      { id: "smeraldo", name: "Smeraldo", desc: "fai cadere uno smeraldo dal bordo davanti" },
      { id: "gemma", name: "Gemma doppia", desc: "vinci un rubino o uno smeraldo con i punti doppi attivi" },
      { id: "valanga", name: "Valanga", desc: "fai cadere 6 monete davanti in un secondo" },
    ],
    "pinza-best-": [   // pinza-fortunata
      { id: "drago", name: "Il drago!", desc: "porta nello scivolo il drago, il peluche più grosso" },
      { id: "doppietta", name: "Doppietta", desc: "vinci due peluche nello stesso tentativo" },
      { id: "gettone", name: "Gettone d'oro", desc: "vinci il gettone d'oro" },
    ],
    "cresta-best-": [   // cresta-lunare
      { id: "tre", name: "Razzo completo", desc: "aggancia il terzo stadio e vola con tutti e tre" },
      { id: "aggancio", name: "Aggancio perfetto", desc: "aggancia uno stadio quasi fermo e perfettamente allineato" },
      { id: "intatta", name: "Ondata intatta", desc: "supera un'ondata senza perdere stadi" },
    ],
    "regiungla-best-": [   // re-della-giungla
      { id: "coccodrilli", name: "Domatore", desc: "stendi 3 coccodrilli con il coltello nello stesso fiume" },
      { id: "salvata", name: "Salvataggio", desc: "salva l'esploratrice dai cannibali" },
      { id: "perfetto", name: "Giro perfetto", desc: "supera tutte e quattro le prove di un giro senza perdere vite" },
    ],
    "passo-best-": [   // il-passo-giusto
      { id: "un-passo", name: "Un passo solo", desc: "arriva al fondo della ciotola tonda in un solo passo" },
      { id: "al-primo", name: "Tre su tre", desc: "attraversa tre valli di fila, ognuna al primo tentativo" },
      { id: "senza-spinta", name: "Senza spinta", desc: "attraversa la banana con il momentum a zero" },
    ],
    "allarmi-best-": [   // falsi-allarmi
      { id: "posta-salva", name: "La posta è salva", desc: "supera lo scenario Spam con zero falsi allarmi" },
      { id: "nessun-malato", name: "Nessuno resta indietro", desc: "supera lo scenario Diagnosi con zero persi: non ti deve sfuggire nemmeno un malato" },
      { id: "mano-ferma", name: "Soglia da orafo", desc: "tre scenari di fila con la soglia ad almeno il 99% di vicinanza" },
    ],
    "proiezione-best-": [   // l-ombra-migliore
      { id: "colpo-d-occhio", name: "Colpo d'occhio", desc: "supera tre nuvole di fila fissando ogni angolo entro cinque secondi" },
      { id: "ombra-esatta", name: "Mezzogiorno in punto", desc: "due nuvole di fila con il 100% di vicinanza al massimo" },
      { id: "a-occhio-nudo", name: "A occhio nudo", desc: "a Difficile, supera tutte e sei le nuvole senza perdere una vita" },
    ],
    "temperatura-best-": [   // la-temperatura-giusta
      { id: "tre-su-tre", name: "Trenta su trenta", desc: "in una partita, dieci giuste su dieci in tutti e tre i prompt che chiedono la risposta giusta" },
      { id: "al-caldo", name: "Scotta ma non sbaglia", desc: "fai stampare la riga giusta con la temperatura a 2.0: ti salva solo il top-p" },
      { id: "buona-la-prima", name: "Buona la prima", desc: "supera tutti e sei i prompt, ciascuno alla prima estrazione" },
    ],
    "premio-best-": [   // il-premio-sbagliato
      { id: "non-a-pezzo", name: "Niente paga a cottimo", desc: "riesci in «Tutto in ordine» lasciando a zero il valore dello sporco tolto" },
      { id: "dispettoso", name: "Robot dispettoso", desc: "in una sola mandata fagli rompere il vaso, rovesciare lo sporco e usare il tappeto" },
      { id: "due-lire", name: "Con due lire", desc: "riesci in «Meno è meglio» con al massimo 4 valori usati su 10" },
    ],
    "fermati-best-": [   // fermati-in-tempo
      { id: "orologio", name: "Orologio svizzero", desc: "tre allenamenti di fila fermati «al momento giusto», cioè con almeno il 97% di bontà" },
      { id: "epoca-esatta", name: "Spaccato all'epoca", desc: "ferma un allenamento proprio all'epoca del minimo" },
      { id: "prima-che-poi", name: "Meglio prima che poi", desc: "in un livello ferma bene tutti e quattro gli allenamenti, sempre prima dell'epoca del minimo" },
    ],
    "aritmetica-best-": [   // aritmetica-delle-parole
      { id: "mai-ingannato", name: "Non ci casco", desc: "evita due trappole di fila: il modello risponde con la parola più vicina, non con la più sensata" },
      { id: "a-mente", name: "Conti a mente", desc: "cinque risposte giuste di fila, ognuna entro sei secondi dalla domanda" },
      { id: "senza-frecce", name: "Senza frecce", desc: "a Difficile, finisci due livelli di fila senza errori" },
    ],
    "vicini-best-": [   // dimmi-con-chi-vai
      { id: "ultima-domanda", name: "Un'ultima domanda", desc: "dalla seconda mappa in poi, superane una usando tutte le domande, fino all'ultima" },
      { id: "poche-parole", name: "Di poche parole", desc: "supera due mappe di fila avanzando ogni volta almeno metà delle domande" },
      { id: "tre-colori", name: "Oracolo a tre colori", desc: "supera una mappa a tre colori senza usare più domande dell'oracolo" },
    ],
    "baricentri-best-": [   // baricentri
      { id: "un-giro", name: "Centro al primo giro", desc: "supera una nuvola da quattro o più gruppi con un solo giro dell'algoritmo" },
      { id: "da-una-parte", name: "Tutti da una parte", desc: "supera una nuvola da quattro o più gruppi partendo con tutti i centri nella stessa metà dell'area" },
      { id: "giro-largo", name: "Il giro largo", desc: "arriva proprio al minimo dopo almeno otto giri dell'algoritmo" },
    ],
    "anomalia-best-": [   // fuori-dal-coro
      { id: "doppietta", name: "Doppietta", desc: "trova due anomalie dello stesso livello a meno di due secondi l'una dall'altra" },
      { id: "sul-filo", name: "Sul filo", desc: "con un solo errore concesso rimasto, finisci due livelli di fila" },
      { id: "dieci-su-dieci", name: "Fiuto infallibile", desc: "trova dieci anomalie di fila senza accusare nessun innocente" },
    ],
    "bit-best-": [   // bravo-bit
      { id: "solo-no", name: "Solo a forza di no", desc: "insegna a Bit un numero di due mosse usando qualche «no» e nemmeno un biscotto" },
      { id: "filotto", name: "Bis, tris e quater", desc: "fai riuscire un numero di almeno due mosse quattro volte di seguito, senza mosse in mezzo" },
      { id: "a-dieta", name: "Cucciolo a dieta", desc: "insegna a Bit un numero di tre mosse con al massimo tre biscotti" },
    ],
    "avanti-best-": [   // guarda-avanti
      { id: "blindata", name: "Mosse blindate", desc: "tre alberi di fila giocando una mossa che ormai non può essere battuta" },
      { id: "meta-al-buio", name: "Metà al buio", desc: "gioca una mossa che ormai non può essere battuta con almeno metà dei finali ancora coperti" },
      { id: "tre-sguardi", name: "Occhi da vendere", desc: "gioca una mossa che ormai non può essere battuta avanzando almeno tre sguardi" },
    ],
    "generazioni-best-": [   // generazioni
      { id: "largo-ai-giovani", name: "Largo ai giovani", desc: "supera un livello in almeno quattro generazioni senza mai riusare un genitore" },
      { id: "capostipite", name: "Capostipite", desc: "supera un livello in almeno quattro generazioni con la stessa bestiolina in tutti gli incroci" },
      { id: "occhio-clinico", name: "Occhio clinico", desc: "dal terzo livello in poi, superane uno in tre generazioni al massimo" },
    ],
    "rumore-best-": [   // dal-rumore
      { id: "passi-avanzati", name: "Sotto risparmio", desc: "supera un livello senza sbagliare un nome e con almeno otto passi avanzati" },
      { id: "nel-rumore", name: "Occhio di lince", desc: "riconosci tre immagini di fila al primo nome, con tre passi al massimo per ciascuna" },
      { id: "dieci-passi", name: "Dieci passi in tutto", desc: "riconosci le cinque immagini di un livello in dieci passi al massimo, senza sbagliare un nome" },
    ],
    "sicuro-best-": [   // quanto-sei-sicuro
      { id: "so-di-non-sapere", name: "So di non sapere", desc: "supera la soglia con almeno tre «non lo so» e nessuna risposta sbagliata" },
      { id: "tutta-la-scala", name: "Tutta la scala", desc: "supera la soglia senza sbagliare, usando almeno una volta tutte e cinque le sicurezze" },
      { id: "certezza", name: "Certezza assoluta", desc: "rispondi giusto a tutte e otto le affermazioni di un livello, sempre al 99%" },
    ],
    "gettoni-best-": [   // coppie-e-gettoni
      { id: "parola-intera", name: "Detto in un gettone", desc: "comprimi una frase in cui una parola di almeno cinque lettere diventa un gettone solo" },
      { id: "tris-perfetto", name: "Zip, zip, zip", desc: "comprimi tre frasi di fila al meglio possibile" },
      { id: "controcorrente", name: "Controcorrente", desc: "arriva al meglio possibile con almeno sei fusioni, senza partire dalla coppia più frequente" },
    ],
    "domanda-best-": [   // la-domanda-giusta
      { id: "azzardo", name: "Me lo sentivo", desc: "tenta una figura quando ne restano almeno otto e indovina: è quella segreta" },
      { id: "quattro-di-fila", name: "Poche ma buone", desc: "trova quattro figure segrete di fila, ognuna nel minimo possibile di domande" },
      { id: "bit-pieni", name: "Un taglio perfetto", desc: "trova la figura segreta dimezzando esattamente, a ogni domanda, quelle rimaste" },
    ],
    "pesi-best-": [   // pesi-e-soglie
      { id: "mano-leggera", name: "Mano leggera", desc: "supera tre lezioni di fila senza nemmeno un ritocco di troppo" },
      { id: "rete-pulita", name: "Rete senza sprechi", desc: "supera una lezione con i due neuroni nascosti A e B senza nemmeno un ritocco di troppo" },
      { id: "accensione", name: "E luce fu", desc: "in una rete con A e B, passa da metà righe giuste o meno a tutte con un solo ritocco" },
    ],
    "esplora-best-": [   // esplora-o-sfrutta
      { id: "due-assaggi", name: "Due assaggi e via", desc: "raggiungi l'obiettivo provando tutte le leve, ma tutte tranne una al massimo due volte" },
      { id: "senza-rimpianti", name: "Acqua passata", desc: "raggiungi l'obiettivo con rimpianto zero" },
      { id: "mondo-nuovo", name: "Aggiornato in corsa", desc: "a Normale o Difficile, raggiungi l'obiettivo in un livello in cui il mondo cambia a metà" },
    ],
    "confine-best-": [   // confine-di-decisione
      { id: "un-pallino", name: "Un pallino basta", desc: "supera la soglia con una retta piegata o un cerchio spostando uno solo dei pallini" },
      { id: "oltre-gli-esempi", name: "Capito, non imparato", desc: "a Normale o Difficile, supera la soglia con almeno 15 punti in più sui dati nuovi che sugli esempi" },
      { id: "sessanta", name: "Sessanta su sessanta", desc: "metti dalla parte giusta tutti e sessanta i punti nuovi di una prova" },
    ],
    "gradiente-best-": [   // discesa-del-gradiente
      { id: "giro-delle-buche", name: "Giro panoramico", desc: "in uno stesso livello fermati in due minimi locali diversi, poi arriva al minimo globale" },
      { id: "di-sponda", name: "Di sponda", desc: "arriva al minimo globale al primo colpo dopo un rimbalzo sul bordo della mappa" },
      { id: "tre-su-tre", name: "Tre su tre", desc: "arriva al minimo globale al primo colpo in tre livelli di fila" },
    ],
    "coerenza-best-": [   // coerenza
      { id: "un-simbolo-in-meno", name: "Uno di meno", desc: "con almeno 12 celle, arriva a tensione zero senza usare mai uno dei quattro simboli" },
      { id: "tre-su-tre", name: "Prima pensa, poi genera", desc: "supera i primi tre livelli tutti al primo colpo, con una sola generazione ciascuno" },
      { id: "parti-uguali", name: "In parti uguali", desc: "arriva a tensione zero usando A, B, C e D lo stesso numero di volte" },
    ],
    "parola-best-": [   // prossima-parola
      { id: "ultimo-secondo", name: "Suspense", desc: "indovina due parole di fila, ognuna nell'ultimo secondo prima che scada il tempo" },
      { id: "mente-lucida", name: "Mente lucida", desc: "supera due livelli di fila senza nemmeno un'allucinazione" },
      { id: "a-colpo-sicuro", name: "Me l'hai tolta di bocca", desc: "indovina otto parole di fila, ognuna in meno di due secondi" },
    ],
    "caos-best-": [   // ordine-dal-caos
      { id: "ultimo-scambio", name: "Giusti giusti", desc: "riordina un'immagine con l'ultimo scambio rimasto" },
      { id: "doppiette", name: "Due piccioni", desc: "in una stessa immagine, per quattro volte manda a posto due tessere con un solo scambio" },
      { id: "strada-piu-breve", name: "La strada più breve", desc: "riordina due immagini di fila con il numero minimo di scambi" },
    ],
    "torneo-best-": [   // torneo-del-drago
      { id: "guardia-alta", name: "Guardia chiusa", desc: "para almeno cinque colpi in un incontro e poi vincilo" },
      { id: "piedi-per-aria", name: "Mai coi piedi per terra", desc: "manda al tappeto un maestro colpendolo solo con il calcio volante" },
      { id: "intoccabile", name: "Intoccabile", desc: "vinci due incontri di fila senza un graffio" },
    ],
    "trivella-best-": [   // trivella-matta
      { id: "ultimo-respiro", name: "Ultimo respiro", desc: "prendi una capsula d'aria quando te ne resta meno del 10%" },
      { id: "testa-dura", name: "Testa dura", desc: "arriva al traguardo rompendo almeno quattro blocchi marroni e senza perdere una vita" },
      { id: "apnea", name: "In apnea", desc: "arriva al traguardo di un livello senza prendere capsule d'aria e senza perdere una vita" },
    ],
    "tamburi-best-": [   // tamburi-del-festival
      { id: "due-mani", name: "A due mani", desc: "in un solo RULLO! batti otto colpi di fila alternando sempre DON e KA" },
      { id: "rimonta", name: "La festa si riaccende", desc: "scendi sotto un quarto di energia e riportala al massimo nella stessa canzone" },
      { id: "orologio", name: "Tamburo svizzero", desc: "finisci una canzone con la combo perfetta e senza nemmeno un QUASI" },
    ],
    "pistole-best-": [   // polvere-e-pistole
      { id: "spegnimiccia", name: "Spegnimiccia", desc: "abbatti al volo tre candelotti di dinamite nella stessa città" },
      { id: "di-sbieco", name: "Giustizia di sbieco", desc: "cattura un ricercato colpendolo solo con i tiri in diagonale" },
      { id: "strada-chiusa", name: "Strada chiusa", desc: "cattura un ricercato senza perdere vite né farti sfuggire banditi a cavallo: abbattine almeno tre" },
    ],
    "tuono-best-": [   // operazione-tuono
      { id: "cucu", name: "Porta in faccia", desc: "nasconditi in una porta giusto in tempo per farti passare davanti un colpo nemico" },
      { id: "silenzio", name: "Con il silenziatore", desc: "arriva alla porta USCITA senza sparare nemmeno un colpo in tutta la missione" },
      { id: "infallibile", name: "Agente infallibile", desc: "compi una missione con almeno dieci nemici abbattuti e senza mandare a vuoto nemmeno un colpo" },
    ],
    "arcobaleno-best-": [   // torre-arcobaleno
      { id: "schiaccia", name: "Piovono arcobaleni", desc: "nella stessa torre schiaccia due mostri rompendo gli arcobaleni" },
      { id: "grigia", name: "Giornata grigia", desc: "raggiungi il forziere in cima senza lanciare nemmeno un arcobaleno in tutta la torre" },
      { id: "tris", name: "Colorati in colonna", desc: "schiaccia tre mostri rompendo un solo arcobaleno" },
    ],
    "capsule-best-": [   // capsule-galattiche
      { id: "anticipo", name: "Neanche il tempo di virare", desc: "nella stessa missione abbatti tre squadriglie intere prima che uno solo dei caccia viri" },
      { id: "ariete", name: "Testa d'ariete", desc: "sperona tre nemici con lo stesso scudo" },
      { id: "di-serie", name: "Nave di serie", desc: "distruggi la corazzata senza aver mai usato POTERE né perso navi dall'inizio della partita" },
    ],
    "ciliegie-best-": [   // ciliegie-e-mele
      { id: "ceste", name: "Due ceste piene", desc: "nello stesso frutteto raccogli due grappoli interi, ognuno con otto ciliegie di fila" },
      { id: "frittella", name: "Doppia frittella", desc: "schiaccia due mostri con la stessa mela" },
      { id: "newton", name: "Legge di gravità", desc: "elimina tutti i mostri di un frutteto usando solo le mele, senza colpirne nessuno con la palla" },
    ],
    "ping-best-": [   // ping-elettronico
      { id: "punta", name: "Di punta", desc: "in una partita fai tre punti con la punta della racchetta, l'ottavo più esterno sopra o sotto" },
      { id: "maratona", name: "Ping, pong, ping, pong…", desc: "vinci uno scambio da almeno venti colpi" },
      { id: "cappotto", name: "Zero a sette", desc: "vinci una partita per 7 a 0, dalla terza macchina del torneo in poi" },
    ],
    "invasori-best-": [   // invasori-dallo-spazio
      { id: "scontri", name: "Scontro frontale", desc: "in una sola ondata distruggi in volo cinque bombe aliene con i tuoi colpi" },
      { id: "trecento", name: "Il disco d'oro", desc: "abbatti il disco volante quando vale 300 punti" },
      { id: "risparmio", name: "Gettone ben speso", desc: "respingi un'ondata intera sparando al massimo 65 colpi" },
    ],
    "terra-best-": [   // terra-dei-mostri
      { id: "lance", name: "Legna da ardere", desc: "nella stessa zona spezza al volo con la spada tre lance dei goblin" },
      { id: "illeso", name: "Il guardiano fa cilecca", desc: "sconfiggi il guardiano di una zona senza perdere nemmeno mezzo cuore nello scontro" },
      { id: "tasche", name: "Tasche cucite", desc: "sconfiggi il guardiano della terza zona senza aver mai comprato niente in bottega" },
    ],
    "fuoricampo-best-": [   // fuoricampo
      { id: "ventaglio", name: "A ventaglio", desc: "nella stessa partita batti una valida a sinistra, una al centro e una a destra" },
      { id: "spalle-al-muro", name: "Spalle al muro", desc: "batti un fuoricampo quando hai già due strike" },
      { id: "basi-piene", name: "Tutti a casa!", desc: "batti un fuoricampo con le basi piene" },
    ],
    "ballo-best-": [   // pista-da-ballo
      { id: "passo-doppio", name: "Passo doppio", desc: "nella stessa canzone prendi tre coppie di frecce con tutte e due PERFETTO" },
      { id: "metronomo", name: "Metronomo umano", desc: "infila quindici PERFETTO di fila nella stessa canzone" },
      { id: "piedi-leggeri", name: "Neanche un passo in più", desc: "finisci una canzone con la combo perfetta e senza mai premere una freccia a vuoto" },
    ],
    "pesca-best-": [   // gara-di-pesca
      { id: "banco-del-pesce", name: "Banco del pesce", desc: "nella stessa gara pesca almeno un pesce di ognuna delle sei specie, dalla sardina al tonno" },
      { id: "grossi", name: "Pochi ma buoni", desc: "vinci una gara tirando su al massimo sette pesci" },
      { id: "lenza-sicura", name: "Lenza sicura", desc: "dalla terza gara in poi, vincine una senza perdere nemmeno un pesce per lo squalo o le meduse" },
    ],
    "volley-best-": [   // pallavolo-da-spiaggia
      { id: "uno-due-tre", name: "Uno, due, tre… SCHIACCIA!", desc: "fai punto con una schiacciata al terzo tocco" },
      { id: "piedi-a-terra", name: "Piedi nella sabbia", desc: "vinci una partita senza saltare mai durante gli scambi" },
      { id: "salvataggio", name: "Salvataggio in tuffo", desc: "tieni su una schiacciata dell'avversario e fai punto in quello stesso scambio" },
    ],
    "coppa-best-": [   // coppa-delle-nevi
      { id: "permesso", name: "Con permesso", desc: "nella discesa libera scavalca un altro sciatore con SALTA, non grazie a gobbe o trampolini" },
      { id: "ricamo", name: "Ricamo sulla neve", desc: "finisci uno slalom gigante senza mancare una porta e senza urtare un paletto" },
      { id: "manuale", name: "Salto da manuale", desc: "nello stesso salto dal trampolino fai uno STACCO PERFETTO e atterra in telemark" },
    ],
    "neve-best-": [   // palle-di-neve
      { id: "zucca", name: "Zucca a bocca asciutta", desc: "libera un piano quando la zucca è già arrivata a darti la caccia" },
      { id: "strike", name: "Strike di neve", desc: "travolgi tre mostri con un solo calcio a una palla di neve" },
      { id: "fiocchi", name: "Neve ben spesa", desc: "libera un piano senza che nemmeno un fiocco di neve vada a vuoto" },
    ],
    "acrobati-best-": [   // acrobati-in-altalena
      { id: "punta", name: "In punta di asse", desc: "atterra per quattro volte di fila sulla punta dell'altalena, nell'ultimo quarto dell'asse" },
      { id: "cielo", name: "Si comincia dal cielo", desc: "completa la fila blu prima di averne completata una gialla o una rossa nella partita" },
      { id: "grappolo", name: "Grappolo di palloncini", desc: "scoppia sei palloncini in un solo volo" },
    ],
    "vetta-best-": [   // vetta-ghiacciata
      { id: "botola", name: "La botola", desc: "fai cadere una foca rompendo con la testa il ghiaccio sotto di lei" },
      { id: "volo", name: "Caccia al volo", desc: "abbatti un uccello con la mazza mentre sei in aria" },
      { id: "pace", name: "Mazza nello zaino", desc: "arriva in vetta a una montagna senza mai usare la mazza e senza perdere vite" },
    ],
    "biplano-best-": [   // biplano-ribelle
      { id: "volta", name: "Attraverso il piombo", desc: "nella stessa missione attraversa tre colpi nemici con la gran volta, senza perdere vite" },
      { id: "quota", name: "Occhio di falco", desc: "distruggi l'obiettivo sganciando la bomba dalla metà alta del cielo" },
      { id: "tappeto", name: "Lavoro completo", desc: "in una sola missione abbatti tutta la contraerea e distruggi l'obiettivo" },
    ],
    "stanze-best-": [   // stanze-del-tesoro
      { id: "disarmato", name: "In punta di piedi", desc: "prendi il tesoro di una stanza ed esci dalla porta senza tirare nemmeno una freccia" },
      { id: "tesoro-prima", name: "Prima il dovere", desc: "prendi il tesoro prima di abbattere un solo mostro, poi ripulisci tutta la stanza" },
      { id: "frecce", name: "Una freccia, un mostro", desc: "ripulisci una stanza senza sprecare nemmeno una freccia" },
    ],
    "monociclo-best-": [   // monociclo-matto
      { id: "ripreso", name: "Di piede e di testa", desc: "rilancia un palloncino con un calcio e poi prendilo sulla testa o in cima alla pila" },
      { id: "doppietta", name: "Due piccioni, un calcio", desc: "rilancia due palloncini con lo stesso calcio" },
      { id: "fachiro", name: "Fachiro in pensione", desc: "dal secondo numero in poi, chiudi un numero con la pila piena e nessun palloncino bucato" },
    ],
    "ladri-best-": [   // ladri-di-carburante
      { id: "intoccate", name: "Giù le mani", desc: "chiudi un'ondata senza che i predoni riescano ad agganciare una sola tanica" },
      { id: "pelo", name: "Dogana di frontiera", desc: "abbatti un predone che traina una tanica quando è già oltre il bordo dello schermo" },
      { id: "colpi", name: "Colpi razionati", desc: "abbatti a cannonate tutti i predoni di un'ondata senza sprecare un colpo" },
    ],
    "panico-best-": [   // panico-spaziale
      { id: "schiacciato", name: "Attenti sotto!", desc: "schiaccia un alieno facendogliene cadere addosso un altro dal piano di sopra" },
      { id: "respiro", name: "Ultimo respiro", desc: "libera la stazione quando restano meno di dieci secondi d'ossigeno" },
      { id: "ascensore", name: "Tre piani in un colpo", desc: "scava tre buche una sopra l'altra e fai precipitare un alieno di tre piani con un solo colpo" },
    ],
    "gelato-best-": [   // corsa-al-gelato
      { id: "al-volo", name: "Scontro di portate", desc: "colpisci al volo con un tuo lancio il cibo tirato da un cuoco" },
      { id: "menu", name: "Menu completo", desc: "nella stessa piazza centra i cuochi con pomodoro, torta, anguria e piselli" },
      { id: "anguria", name: "Bocce all'anguria", desc: "centra due cuochi con la stessa anguria" },
    ],
    "bolla-best-": [   // bolla-pulita
      { id: "tuffo", name: "Tuffo di testa", desc: "infilati nello scarico aperto proprio mentre stai facendo uno scatto" },
      { id: "strike", name: "Due in una schiumata", desc: "schiaccia due nemici durante lo stesso scatto" },
      { id: "cheta", name: "Acqua cheta", desc: "dal terzo lavandino in poi, ripuliscine uno e scendi nello scarico senza scoppiare né scattare" },
    ],
    "cuori-best-": [   // cuori-dal-cielo
      { id: "bottiglia", name: "Vuoto a rendere", desc: "respingi con un pugno una bottiglia della strega" },
      { id: "attico", name: "Cuori d'attico", desc: "prendi quattro cuori di fila stando sul pontile più alto" },
      { id: "asciutti", name: "Cuori all'asciutto", desc: "finisci un livello senza che nemmeno un cuore cada in acqua" },
    ],
    "mago-best-": [   // sotterranei-del-mago
      { id: "radar", name: "Mira col radar", desc: "abbatti un mostro invisibile da lontano, quando solo il radar dice dov'è" },
      { id: "worluk", name: "Uscita sbarrata", desc: "abbatti il mostro in fuga, l'ultimo del sotterraneo, prima che raggiunga una porta" },
      { id: "mago", name: "Fine dell'incantesimo", desc: "dal terzo sotterraneo in poi, colpisci il Mago prima che sparisca" },
    ],
    "isola-best-": [   // isola-della-frutta
      { id: "ape", name: "Ronzio interrotto", desc: "abbatti un'ape con un'ascia lanciata mentre sei a mezz'aria" },
      { id: "digiuno", name: "A stomaco vuoto", desc: "tocca la seconda bandierina di un'isola senza aver mangiato frutta né perso vite" },
      { id: "ruote", name: "Su quattro ruote", desc: "finisci un'isola sullo skateboard preso prima della seconda bandierina, senza mai perderlo" },
    ],
    "orizzonte-best-": [   // orizzonte-di-fuoco
      { id: "ritirata", name: "Ritirata strategica", desc: "abbatti un falco che si tuffa su di te mentre stai tornando indietro" },
      { id: "sminato", name: "Terreno bonificato", desc: "ripulisci un'ondata dopo aver distrutto anche tutte le mine" },
      { id: "torre", name: "Crollo al rallentatore", desc: "durante il tempo lento abbatti una torre corazzata con il moltiplicatore a ×16" },
    ],
    "tomba-best-": [   // tomba-del-faraone
      { id: "lampo", name: "Sorridete, prego", desc: "elimina almeno tre creature con un solo lampo" },
      { id: "razzia", name: "Svuotatombe", desc: "esci da una tomba dopo aver raccolto tutti i suoi tesori" },
      { id: "pace", name: "Riposino in pace", desc: "esci da una tomba senza sparare, senza usare il lampo e senza perdere vite" },
    ],
    "maligna-best-": [   // stella-maligna
      { id: "refurtiva", name: "Consegna deviata", desc: "in una zona raccogli tre cristalli persi dagli operai che abbatti mentre li trasportano" },
      { id: "tutte-a-segno", name: "Neanche una sprecata", desc: "distruggi la Stella senza perdere bombe in quella zona: né intercettate né a vuoto" },
      { id: "risveglio", name: "Torna a dormire", desc: "distruggi la Stella entro 10 secondi dal suo risveglio" },
    ],
    "mirino-best-": [   // mirino-stellare
      { id: "precisione", name: "Bombe di precisione", desc: "manda a segno dieci bombe di fila" },
      { id: "carro", name: "Dove credi di andare?", desc: "distruggi un carro, uno di quelli che scappano dal mirino" },
      { id: "smontata", name: "Smontata pezzo per pezzo", desc: "distruggi i quattro cannoni della nave madre e poi il nucleo, senza sganciare bombe a vuoto" },
    ],
    "cristallo-best-": [   // castelli-di-cristallo
      { id: "bocca-piena", name: "Con la bocca piena", desc: "in un castello elimina tre mangiagemme mentre masticano, senza cappello e senza perdere vite" },
      { id: "cappello", name: "Tanto di cappello", desc: "elimina tre nemici con un solo cappello magico" },
      { id: "a-terra", name: "Zampe a terra", desc: "libera un castello senza mai saltare e senza perdere vite" },
    ],
    "pennello-best-": [   // pennello-svelto
      { id: "angoli", name: "Smussare gli angoli", desc: "riempi i riquadri dei quattro angoli prima di riempirne qualsiasi altro" },
      { id: "blu", name: "Bianchi, rossi e blu", desc: "acchiappa tre guardiani blu dopo aver riempito i quattro angoli, prima che smettano di scappare" },
      { id: "a-terra", name: "Piedi per terra", desc: "dal terzo livello in poi dipingi una griglia intera senza saltare e senza perdere vite" },
    ],
    "gelatine-best-": [   // sfida-delle-gelatine
      { id: "sette", name: "Porzione abbondante", desc: "fai scoppiare un gruppo di almeno sette gelatine dello stesso colore" },
      { id: "catena", name: "Effetto domino", desc: "fai una catena di almeno quattro scoppi" },
      { id: "pulito", name: "Ciotola pulita", desc: "con uno scoppio svuota del tutto il tuo campo" },
    ],
    "rocce-best-": [   // rocce-e-diamanti
      { id: "farfalla", name: "Effetto farfalla", desc: "fai cadere un masso su una farfalla e trasformala in diamanti" },
      { id: "presa", name: "Mani lunghe", desc: "apri l'uscita di una caverna afferrando ogni diamante senza spostarti nella sua casella" },
      { id: "fretta", name: "Toccata e fuga", desc: "supera una caverna con almeno tre quarti del tempo ancora a disposizione" },
    ],
    "stecca-best-": [   // colpo-di-stecca
      { id: "doppietta", name: "Due al prezzo di una", desc: "spaccata esclusa, manda in buca due bilie con un solo colpo senza imbucare la bianca" },
      { id: "sponda", name: "Giro panoramico", desc: "imbuca una bilia con un colpo in cui la bianca tocca prima una sponda, senza imbucare la bianca" },
      { id: "in-ordine", name: "Contare fino a cinque", desc: "in cinque colpi di fila manda in buca la bilia col numero più basso, senza imbucare la bianca" },
    ],
    "fenice-best-": [   // fenice-spaziale
      { id: "scudo", name: "Porta blindata", desc: "in una sola ondata fai schiantare tre uccellini contro lo scudo, senza perdere navi" },
      { id: "tuffo", name: "Tiro al volo", desc: "abbatti tre fenici in picchiata nella stessa ondata" },
      { id: "chirurgo", name: "Operazione chirurgica", desc: "colpisci il pilota dell'astronave madre staccando al massimo otto pezzi fra scafo e nastro" },
    ],
    "zoo-best-": [   // guardiano-dello-zoo
      { id: "cavallina", name: "Salto della cavallina", desc: "scavalca due animali in fuga con un solo salto" },
      { id: "retata", name: "Retata allo zoo", desc: "acchiappa tre animali con un solo retino" },
      { id: "tutti-dentro", name: "Appello perfetto", desc: "dal terzo round (a Difficile dal primo) arriva a fine turno senza far scappare nessun animale" },
    ],
    "raggio-best-": [   // raggio-traente
      { id: "traino", name: "Rimorchio armato", desc: "abbatti un cannone mentre hai la sfera agganciata" },
      { id: "in-pace", name: "Ladro gentiluomo", desc: "porta fuori la sfera di un pianeta senza sparare nemmeno un colpo e senza perdere navi" },
      { id: "doppio-colpo", name: "Prendi i soldi e scappa", desc: "distruggi il reattore e porta fuori anche la sfera prima che il pianeta esploda" },
    ],
    "rampa-best-": [   // rampa-dei-colori
      { id: "domino", name: "Effetto domino", desc: "fai cadere le tessere di un cassone con una fila da tre in modo che cadendo ne formino un'altra" },
      { id: "doppio", name: "Due piccioni", desc: "chiudi due file da tre insieme lanciando una sola tessera" },
      { id: "tabula-rasa", name: "Tabula rasa", desc: "completa un'ondata con i cassoni vuoti e senza perdere nemmeno una tessera" },
    ],
    "raid-best-": [   // raid-sul-fiume
      { id: "solo-il-ponte", name: "Non ce l'ho con voi", desc: "abbatti un ponte senza aver colpito altro nel tratto: né nemici né depositi" },
      { id: "tavoletta", name: "A tavoletta", desc: "vola da un ponte abbattuto al successivo sempre a tutta velocità" },
      { id: "piazza-pulita", name: "Piazza pulita", desc: "da un ponte all'altro, abbatti tutte le navi e tutti gli elicotteri del tratto" },
    ],
    "colpo-best-": [   // colpo-da-sotto
      { id: "mancia", name: "Mancia al volo", desc: "prendi una moneta colpendo da sotto la piattaforma su cui rotola" },
      { id: "due-in-uno", name: "Due con un colpo", desc: "ribalta due nemici insieme colpendo da sotto una piattaforma, senza usare il POW" },
      { id: "pavimento", name: "Pavimento pulito", desc: "supera una fase senza che nessun nemico arrivi al pavimento in fondo" },
    ],
    "talpa-best-": [   // martella-la-talpa
      { id: "mai-a-vuoto", name: "Mai a vuoto", desc: "supera un livello senza dare nemmeno una martellata a vuoto" },
      { id: "raffica", name: "Tre in un secondo", desc: "colpisci tre talpe nello spazio di un secondo" },
      { id: "vena-d-oro", name: "Vena d'oro", desc: "colpisci tre talpe d'oro di fila nella stessa partita, senza farne scappare nessuna" },
    ],
    "salta-best-": [   // salta-e-sperona
      { id: "camion", name: "Peso massimo", desc: "spingi un camion fuori strada a forza di speronate" },
      { id: "ponte", name: "Atterraggio morbido", desc: "scavalca un ponte crollato e atterra schiacciando un'auto o un camion" },
      { id: "tris", name: "Tris di lamiere", desc: "nella stessa tappa schiaccia un'auto blu, una rossa e un camion" },
    ],
    "canestro-best-": [   // canestro-pazzo
      { id: "tabellone", name: "Di sponda", desc: "segna un tiro da 3 punti di rimbalzo sul tabellone, senza toccare il ferro" },
      { id: "tre-ciuf", name: "Ciuf, ciuf, ciuf", desc: "nello stesso round fai tre canestri di fila senza toccare né ferro né tabellone" },
      { id: "infallibile", name: "Infallibile", desc: "supera un round senza sbagliare nemmeno un tiro" },
    ],
    "acchiappa-best-": [   // acchiappabombe
      { id: "piano-alto", name: "Al piano alto", desc: "supera un'ondata da almeno 20 bombe prendendole tutte con il secchio più alto" },
      { id: "in-extremis", name: "In extremis", desc: "quando hai tre secchi, salva tre bombe di fila con quello più basso" },
      { id: "un-secchio", name: "Un secchio basta", desc: "supera un'ondata da almeno 30 bombe con un secchio solo" },
    ],
    "cittadella-best-": [   // cittadella-stellare
      { id: "campo-minato", name: "Campo minato", desc: "distruggi il nucleo con tre mine in giro e senza aver perso astronavi in quella cittadella" },
      { id: "giro-largo", name: "Il giro largo", desc: "distruggi due nuclei di fila, ognuno con un colpo passato da un bordo all'altro dello schermo" },
      { id: "chirurgo", name: "Mano da chirurgo", desc: "distruggi il nucleo facendo saltare al massimo dieci pezzi degli anelli" },
    ],
    "idraulico-best-": [   // idraulico-lampo
      { id: "incrocio", name: "Precedenza a destra", desc: "fai passare l'acqua in tutte e due le direzioni dello stesso incrocio" },
      { id: "tutto-pronto", name: "Tutto pronto", desc: "supera un livello dopo aver premuto ACCELERA prima che l'acqua uscisse dal rubinetto" },
      { id: "fino-all-ultimo", name: "Neanche uno asciutto", desc: "supera un livello senza lasciare nemmeno un tubo asciutto" },
    ],
    "pillole-best-": [   // pillole-pazze
      { id: "due-colori", name: "Doppio effetto", desc: "con una sola pillola elimina due virus di colore diverso" },
      { id: "tre-virus", name: "Terapia d'urto", desc: "elimina tre virus con una sola pillola" },
      { id: "dose-minima", name: "Dose minima", desc: "pulisci una bottiglia usando al massimo 16 pillole" },
    ],
    "tiro-best-": [   // tiro-a-segno
      { id: "sei-bottiglie", name: "Mensola vuota", desc: "abbatti tutte e sei le bottiglie prima che una torni al suo posto" },
      { id: "tre-centri", name: "Occhio di bue", desc: "nello stesso round fai tre centri di fila da 200 punti sui bersagli che spuntano dal bancone" },
      { id: "infallibile", name: "Mano ferma", desc: "supera un round col punteggio minimo senza un colpo a vuoto e senza colpire il gufo" },
    ],
    "carri-best-": [   // carri-di-latta
      { id: "contraerea", name: "Colpo su colpo", desc: "nello stesso stage ferma cinque colpi nemici sparandoci contro" },
      { id: "mani-nude", name: "Senza regali", desc: "completa uno stage senza raccogliere bonus e senza perdere nemmeno un carro" },
      { id: "muretto", name: "Muretto intatto", desc: "completa uno stage senza che il muretto della base perda nemmeno un mattone" },
    ],
    "setmatch-best-": [   // set-e-match
      { id: "al-volo", name: "Al volo", desc: "colpisci la palla prima che rimbalzi e fai punto senza che l'avversario la riprenda" },
      { id: "a-zero", name: "Servizio strappato", desc: "vinci a zero un gioco in cui serve l'avversario" },
      { id: "rimonta", name: "Mai dire quaranta", desc: "vinci un gioco dopo essere stato sotto 0-40" },
    ],
    "minigolf-best-": [   // minigolf-pazzo
      { id: "sponda", name: "Geometria da bar", desc: "manda la pallina in buca con un tiro che rimbalza almeno due volte" },
      { id: "in-uno", name: "Un colpo e via", desc: "fai buca in uno in una buca qualsiasi, tranne «Dritta al buco»" },
      { id: "giro-pulito", name: "Carta immacolata", desc: "completa un giro di nove buche senza superare il par in nessuna" },
    ],
    "fortezza-best-": [   // fortezza-spaziale
      { id: "riserva", name: "All'ultima goccia", desc: "colpisci un serbatoio quando ti resta meno del 15% di carburante" },
      { id: "stormo", name: "Cielo ripulito", desc: "nello spazio aperto, abbatti tutti i caccia di uno stesso gruppo, senza lasciarne passare uno" },
      { id: "robot", name: "Rottame di guardia", desc: "abbatti il robot guardiano senza aver perso navi dall'inizio del giro" },
    ],
    "formichine-best-": [   // formichine
      { id: "di-corsa", name: "Passo di corsa", desc: "supera un livello tenendo la velocità ×3 dal primo all'ultimo secondo" },
      { id: "ponte", name: "Genio pontieri", desc: "supera «Il ponte» senza usare né STOP né BOMBA e senza far esplodere tutte" },
      { id: "finale", name: "Nessuna resta indietro", desc: "porta a casa tutte e 12 le formichine nel «Gran finale»" },
    ],
    "spirale-best-": [   // spirale-galattica
      { id: "satelliti", name: "Silenzio radio", desc: "abbatti tutti e tre i satelliti, cominciando da quello centrale che lampeggia" },
      { id: "accoglienza", name: "Comitato d'accoglienza", desc: "nello stesso warp, abbatti due stormi interi prima che si mettano in formazione" },
      { id: "quaranta", name: "Quaranta su quaranta", desc: "abbatti tutti i 40 nemici di una fase bonus" },
    ],
    "coccinella-best-": [   // coccinella
      { id: "dolce", name: "Il dolce alla fine", desc: "pulisci un giardino mangiando per ultimo un cuore" },
      { id: "cuori-blu", name: "Cuore di ghiaccio", desc: "mangia tutti e tre i cuori di un giardino mentre sono blu e porta il moltiplicatore a ×5" },
      { id: "surgelati", name: "Reparto surgelati", desc: "con gli insetti congelati dall'ortaggio, mangia almeno 12 fiori, cuori o lettere" },
    ],
    "calcetto-best-": [   // calcetto-arcade
      { id: "contropiede", name: "Pulita e letale", desc: "segna entro sei secondi da una scivolata con cui hai tolto palla a un avversario" },
      { id: "manovra", name: "Tiki tacco", desc: "segna dopo almeno tre passaggi riusciti senza che gli avversari prendano la palla" },
      { id: "guanti", name: "Guanti bianchi", desc: "vinci una partita senza subire gol e senza fare nemmeno una scivolata" },
    ],
    "volo-best-": [   // volo-fantastico
      { id: "pattuglia", name: "Pattuglia sciolta", desc: "abbatti tutti i caccia di una formazione, senza lasciarne scappare uno" },
      { id: "a-piedi", name: "Con i piedi per terra", desc: "abbatti due robot di fila colpendoli solo mentre corri a terra, senza perdere vite" },
      { id: "pacifista", name: "Solo per il drago", desc: "sconfiggi il drago senza perdere vite nello stage e senza sparare prima del suo arrivo" },
    ],
    "rampe-best-": [   // rampe-e-fango
      { id: "tronchi", name: "Su una ruota sola", desc: "in una gara, passa sopra due tronchi impennando, senza rallentare fin quasi a fermarti" },
      { id: "tamponati", name: "Distanza di sicurezza", desc: "in una gara, manda a terra due rivali facendoti venire addosso da dietro" },
      { id: "pulita", name: "Tuta immacolata", desc: "taglia il traguardo senza cadere e senza mai atterrare su una ruota sola" },
    ],
    "sergente-best-": [   // sergente-di-ferro
      { id: "tris", name: "Tre in un botto", desc: "elimina almeno tre soldati con una sola granata" },
      { id: "scorta", name: "Non si sa mai", desc: "conquista un forte con la scorta di granate al massimo: nove" },
      { id: "illeso", name: "Nemmeno un graffio", desc: "conquista un forte senza perdere vite dall'inizio della zona" },
    ],
    "basi-best-": [   // basi-stellari
      { id: "mina", name: "Esca esplosiva", desc: "fai saltare una mina che si porta dietro almeno un caccia, senza rimetterci l'astronave" },
      { id: "nucleo", name: "Dritto al cuore", desc: "centra il nucleo di una base che ha ancora tutti e sei i cannoni" },
      { id: "verde", name: "Prima che se ne accorgano", desc: "libera un settore in condizione verde, senza perdere astronavi" },
    ],
    "fiume-best-": [   // giu-per-il-fiume
      { id: "amo", name: "Pescatore pescato", desc: "con una lattina, fai cadere in acqua un pescatore mentre ha l'amo lanciato" },
      { id: "fauci", name: "Bocca chiusa", desc: "metti fuori gioco un alligatore proprio mentre spalanca le fauci" },
      { id: "porte", name: "Slalom perfetto", desc: "arriva in fondo a un fiume dopo aver passato tutte le sue porte" },
    ],
    "cavaliere-best-": [   // cavaliere-in-mutande
      { id: "parati", name: "Contraerea medievale", desc: "in un livello, abbatti in volo cinque fra occhi e massi con lance o pugnali" },
      { id: "mutande", name: "A cuori scoperti", desc: "sconfiggi il ciclope mentre sei in mutande" },
      { id: "lucido", name: "Lucido come nuovo", desc: "supera un livello senza mai perdere l'armatura" },
    ],
    "castelli-best-": [   // castelli-e-cannoni
      { id: "pelo", name: "Malta a presa rapida", desc: "senza castelli chiusi, chiudine uno negli ultimi cinque secondi della riparazione" },
      { id: "mira", name: "Ogni palla una nave", desc: "in una battaglia affonda tutta la flotta, di almeno tre navi, senza mancare un colpo" },
      { id: "quattro", name: "Signore della costa", desc: "finisci una riparazione con tutti e quattro i castelli chiusi dalle mura" },
    ],
    "banca-best-": [   // banca-del-west
      { id: "quattro-cappelli", name: "Giù il cappello!", desc: "fai saltare tutti i cappelli a un ragazzino che ne porta quattro" },
      { id: "nemmeno-un-buco", name: "Nemmeno un buco nel legno", desc: "chiudi una giornata senza sparare un colpo a vuoto e senza perdere una vita" },
      { id: "tre-lampi", name: "Mano di fulmine", desc: "ferma tre banditi di fila con un colpo «FULMINEO!», senza perdere una vita fra l'uno e l'altro" },
    ],
    "colonne-best-": [   // colonne-di-gemme
      { id: "due-in-un-colpo", name: "Due colori, un botto", desc: "completa con la stessa colonna, appena atterra, file di gemme di due tipi diversi" },
      { id: "cinque-in-fila", name: "Collana da cinque", desc: "metti cinque gemme uguali in un'unica fila, in orizzontale, in verticale o in diagonale" },
      { id: "catena-doro", name: "Catena d'oro", desc: "fai una CATENA ×4 con una sola colonna" },
    ],
    "bowling-best-": [   // bowling-strike
      { id: "tutto-effetto", name: "Curva da maestro", desc: "fai strike lanciando con l'effetto al massimo, a sinistra o a destra" },
      { id: "ricucito", name: "Split ricucito", desc: "dopo uno SPLIT!, abbatti col tiro seguente tutti i birilli rimasti" },
      { id: "tutto-chiuso", name: "Senza buchi", desc: "chiudi tutti e dieci i frame di una partita con uno strike o uno spare" },
    ],
    "zona-best-": [   // zona-di-battaglia
      { id: "disco-rotto", name: "Disco rotto", desc: "abbatti un disco volante prima che se ne vada" },
      { id: "a-un-soffio", name: "A un soffio dal naso", desc: "distruggi un missile quando è a meno di 12 metri dal tuo carro" },
      { id: "artigliere", name: "Un colpo, un centro", desc: "supera un'ondata senza che un solo tuo colpo vada a vuoto" },
    ],
    "elisoccorso-best-": [   // elisoccorso
      { id: "passeggeri-a-bordo", name: "Tenetevi forte!", desc: "abbatti un caccia con almeno otto prigionieri a bordo" },
      { id: "posti-esauriti", name: "Posti esauriti", desc: "riempi l'elicottero con 16 prigionieri e portali tutti alla base in un solo viaggio" },
      { id: "nessuno-indietro", name: "Nessuno resta indietro", desc: "compi una missione senza perdere nemmeno un prigioniero" },
    ],
    "biglia-best-": [   // biglia-pazza
      { id: "due-in-buca", name: "Due in buca", desc: "nello stesso percorso, fai cadere nel vuoto due biglie nere" },
      { id: "sangue-freddo", name: "Sangue freddo", desc: "supera Il Ghiacciaio senza cadere e senza farti sciogliere da un verme acido" },
      { id: "a-tutta-biglia", name: "A tutta biglia", desc: "supera la Pista di Prova in meno di 16 secondi" },
    ],
    "canguro-best-": [   // mamma-canguro
      { id: "macedonia", name: "Macedonia", desc: "salva il piccolo dopo aver preso tutta la frutta del livello" },
      { id: "mela-dal-cielo", name: "Gancio al volo", desc: "colpisci con un pugno una mela lasciata cadere dallo scimmione" },
      { id: "mani-in-tasca", name: "Mani in tasca", desc: "dal terzo livello in poi, salva il piccolo senza tirare un pugno né perdere una vita" },
    ],
    "periscopio-best-": [   // periscopio
      { id: "tre-distanze", name: "Vicino, a metà, laggiù", desc: "affonda di fila una nave vicina, una a metà strada e una all'orizzonte, in quest'ordine" },
      { id: "due-lampi", name: "Lepri di mare", desc: "affonda due motosiluranti senza un siluro a vuoto né una nave ospedale fra l'una e l'altra" },
      { id: "dieci-in-fondo", name: "Mare calmo", desc: "affonda dieci navi di fila senza un siluro a vuoto e senza colpire navi ospedale" },
    ],
    "quattrore-best-": [   // quattro-re
      { id: "presa-e-lancio", name: "Restituita al mittente", desc: "abbatti un re con una palla di fuoco che hai bloccato sullo scudo e lanciato" },
      { id: "tre-corone", name: "Tre corone", desc: "vinci un round abbattendo tutti e tre i re con palle respinte o lanciate da te" },
      { id: "mura-di-ferro", name: "Mura di ferro", desc: "vinci un round senza perdere nemmeno un mattone delle tue mura" },
    ],
    "circuito-best-": [   // circuito-mini
      { id: "chiavi-in-mano", name: "Chiavi in mano", desc: "vinci una gara dopo aver raccolto tutte e tre le chiavi inglesi in pista" },
      { id: "solo-asfalto", name: "Solo asfalto", desc: "vinci una gara senza mai finire sull'erba" },
      { id: "dalla-coda", name: "Dalla coda alla vetta", desc: "vinci una gara dopo aver chiuso il primo giro in ultima posizione" },
    ],
    "giungla-best-": [   // esploratore-giungla
      { id: "teste-dure", name: "Teste dure", desc: "attraversa una pozza saltando sulle teste dei coccodrilli, senza usare la liana" },
      { id: "passo-leggero", name: "Passo leggero", desc: "trova cinque tesori di fila senza urtare un tronco e senza perdere una vita" },
      { id: "giro-della-giungla", name: "Il giro del mondo", desc: "fai il giro completo delle 40 schermate della giungla senza perdere una vita" },
    ],
    "cripta-best-": [   // cripta-degli-eroi
      { id: "niente-ossa", name: "Fabbrica chiusa", desc: "distruggi tutti i generatori di ossa di un livello e poi raggiungi l'uscita" },
      { id: "gran-pulizia", name: "Gran pulizia", desc: "fai sparire almeno dodici mostri con una sola pozione" },
      { id: "neanche-un-graffio", name: "Neanche un graffio", desc: "supera un livello, dal terzo in poi, senza farti colpire nemmeno una volta" },
    ],
    "strada-best-": [   // caccia-su-strada
      { id: "spallata", name: "Spallata decisiva", desc: "butta fuori strada una corazzata a spallate, senza olio né fumo" },
      { id: "riserve-in-garage", name: "Riserve in garage", desc: "arriva alla fine del tempo delle auto di riserva senza aver perso nemmeno un'auto" },
      { id: "lista-nera", name: "Lista nera", desc: "elimina dieci nemici di fila senza perdere l'auto e senza colpire un'auto civile" },
    ],
    "asso-best-": [   // asso-dei-cieli
      { id: "da-dietro", name: "Occhi sulla nuca", desc: "abbatti tutti e tre i caccia grigi sbucati insieme da dietro" },
      { id: "attraverso", name: "Aria fresca", desc: "in un solo giro della morte passa attraverso quattro aerei o proiettili nemici" },
      { id: "cielo-rosso", name: "Rosso di sera", desc: "chiudi una missione con tutte le squadriglie rosse abbattute al completo" },
    ],
    "elettrico-best-": [   // labirinto-elettrico
      { id: "duello", name: "Colpo su colpo", desc: "nella stessa stanza annulla due colpi dei robot con i tuoi" },
      { id: "faccina", name: "Faccina, pensaci tu", desc: "in una stanza fai travolgere tre robot da Faccina, poi esci vivo" },
      { id: "disarmato", name: "Mani in tasca", desc: "esci da una stanza con tutti i robot distrutti senza avere sparato nemmeno un colpo" },
    ],
    "mostro-best-": [   // mostro-in-citta
      { id: "al-volo", name: "Spuntino al volo", desc: "nello stesso giorno mangia due soldati alle finestre con un pugno a mezz'aria" },
      { id: "domino", name: "Effetto domino", desc: "butta giù un palazzo mentre un altro sta ancora crollando" },
      { id: "illeso", name: "Pelle dura", desc: "radi al suolo la città di un giorno senza mai perdere energia" },
    ],
    "sciame-best-": [   // sciame-galattico
      { id: "raggio", name: "Corto circuito", desc: "abbatti un comandante mentre tiene aperto il raggio traente, restandone fuori" },
      { id: "doppio", name: "Bentornata a bordo", desc: "libera la nave catturata e vola col doppio caccia" },
      { id: "entrata", name: "Qui non si entra", desc: "abbatti tutti e otto gli alieni di un'entrata prima che si schierino" },
    ],
    "guantoni-best-": [   // guantoni-d-oro
      { id: "ninna-nanna", name: "Ninna nanna", desc: "ottieni il terzo atterramento di un incontro con un super montante" },
      { id: "contro", name: "Schiva e risponde", desc: "metti a segno cinque «CONTRO!» di fila senza farti colpire e senza parare" },
      { id: "intoccabile", name: "Nemmeno sfiorato", desc: "vinci un incontro senza prendere un solo pugno, nemmeno sulla guardia" },
    ],
    "atletica-best-": [   // campioni-atletica
      { id: "stacco", name: "Al pelo", desc: "qualificati nel salto in lungo staccando a meno di mezzo metro dall'asse" },
      { id: "ostacoli", name: "Piedi di velluto", desc: "qualificati nei 110 ostacoli senza urtarne nemmeno uno" },
      { id: "mondo", name: "Record del mondo", desc: "batti il record del mondo in una qualunque delle quattro gare" },
    ],
    "circo-best-": [   // clown-del-circo
      { id: "da-fermo", name: "Leone pigro", desc: "attraversa un cerchio di fuoco saltando da fermo" },
      { id: "tutto-dritto", name: "Senza freni", desc: "arriva al podio senza cadere, fermarti o indietreggiare mai dopo la partenza" },
      { id: "due-scimmie", name: "Due in un colpo", desc: "sulla fune supera due scimmie con un solo salto: quelle blu raggiungono le altre" },
    ],
    "agente-best-": [   // agente-segreto
      { id: "calci", name: "Piedi volanti", desc: "nello stesso edificio stendi tre agenti con il calcio volante" },
      { id: "fuga-lampo", name: "Mai stato qui", desc: "scappa in auto prima di «Sbrigati!» e senza perdere vite in quell'edificio" },
      { id: "disarmato", name: "Con le buone maniere", desc: "scappa in auto senza avere sparato nemmeno un colpo in quell'edificio" },
    ],
    "difensore-best-": [   // difensore-stellare
      { id: "al-volo", name: "Passaggio a terra", desc: "prendi al volo un umanoide che cade e riportalo a terra" },
      { id: "bomba", name: "Pulizie di primavera", desc: "distruggi cinque alieni con una sola bomba intelligente, mine escluse" },
      { id: "tutti-salvi", name: "Nessuno resta indietro", desc: "supera un'ondata con tutti e dieci gli umanoidi ancora vivi" },
    ],
    "villa-best-": [   // villa-dei-gatti
      { id: "porta", name: "Chi bussa?", desc: "nello stesso round stordisci tre volte un gatto aprendogli una porta in faccia" },
      { id: "onda", name: "Corrente d'aria", desc: "spazza via due gatti con l'onda di una sola porta blu" },
      { id: "coppie", name: "Tutto appaiato", desc: "recupera tutta la refurtiva di un round a coppie: cinque «COPPIA!» su cinque" },
    ],
    "porcellina-best-": [   // porcellina-arciera
      { id: "capobranco", name: "Faretra al risparmio", desc: "fai precipitare il capobranco tirando al massimo cinque frecce da quando compare" },
      { id: "bistecca", name: "La cena è servita", desc: "fai precipitare tre lupi con una sola bistecca" },
      { id: "nessuno", name: "Cielo sgombro", desc: "fai precipitare tutti i lupi di un round, nessuno escluso" },
    ],
    "pilota-best-": [   // pilota-del-tempo
      { id: "paracadute", name: "Taxi volante", desc: "salva quattro paracadutisti o astronauti in un'epoca, senza perdere vite nel frattempo" },
      { id: "squadriglie", name: "Nessuno in formazione", desc: "abbatti al completo due squadriglie arrivate una dopo l'altra" },
      { id: "gigante", name: "Chi spara per primo", desc: "distruggi il gigante dell'epoca prima che spari un solo colpo" },
    ],
    "oro-best-": [   // cercatore-d-oro
      { id: "in-testa", name: "Permesso, permesso", desc: "passa sulla testa di una guardia intrappolata in una buca" },
      { id: "sepolte", name: "Lavori in muratura", desc: "nello stesso livello lascia due guardie nelle buche finché non si richiudono" },
      { id: "senza-scavare", name: "Pala in spalla", desc: "completa un livello senza scavare nemmeno una buca" },
    ],
    "rally-best-": [   // rally-bandiere
      { id: "tre-in-fumo", name: "Tre in fumo", desc: "manda in testacoda tre auto rosse con la stessa nuvola di fumo (a Facile, dal terzo round)" },
      { id: "aria-pulita", name: "Aria pulita", desc: "raccogli le dieci bandiere di un round senza usare il fumo e senza perdere vite" },
      { id: "s-poi-l", name: "Dalla S alla L", desc: "in un round prendi per prima la bandiera S e per ultima la L" },
    ],
    "draghi-best-": [   // bolle-di-drago
      { id: "rimbalzi", name: "Palla di gomma", desc: "rimbalza tre volte di seguito sulle bolle vuote senza toccare terra" },
      { id: "fantasma", name: "Fantasma beffato", desc: "fai scoppiare l'ultimo mostro mentre il fantasma invincibile ti dà la caccia" },
      { id: "catena", name: "Tre in un botto", desc: "fai scoppiare almeno tre mostri con una sola catena di bolle" },
    ],
    "kungfu-best-": [   // torre-kung-fu
      { id: "coltelli", name: "Coltelli al mittente", desc: "respingi tre coltelli con pugni o calci nello stesso piano" },
      { id: "volante", name: "Scuola di volo", desc: "batti un maestro colpendolo soltanto con calci in salto" },
      { id: "intatto", name: "Nemmeno un livido", desc: "conquista un piano con l'energia ancora al massimo" },
    ],
    "robotico-best-": [   // assalto-robotico
      { id: "disarmato", name: "Prima la famiglia", desc: "salva tutti gli umani di un'ondata senza avere ancora sparato un colpo" },
      { id: "sfera", name: "Sul nascere", desc: "distruggi una sfera prima che generi anche un solo drone" },
      { id: "famiglia", name: "Sotto i piedi dei giganti", desc: "salva tutti gli umani di un'ondata in cui girano almeno due giganti verdi" },
    ],
    "pattuglia-best-": [   // pattuglia-lunare
      { id: "ombrello", name: "Ombrello spaziale", desc: "distruggi in volo quattro bombe senza perdere una vita" },
      { id: "salti", name: "Salti di gioia", desc: "salta cinque ostacoli di fila, fra crateri, massi e mine, senza sparare un colpo" },
      { id: "tavoletta", name: "A tavoletta", desc: "completa una fase in meno di 35 secondi" },
    ],
    "vortice-best-": [   // vortice
      { id: "zapper", name: "Tabula rasa", desc: "distruggi almeno sei nemici con un solo superzapper" },
      { id: "punta", name: "Punta spuntata", desc: "durante il tuffo cancella a colpi una punta verde e arriva sano e salvo in fondo" },
      { id: "bordo", name: "Nessuno al bordo", desc: "svuota un tunnel senza far arrivare nemici in cima e senza usare il superzapper" },
    ],
    "strillone-best-": [   // strillone
      { id: "cane-skater", name: "Fermi tutti", desc: "nello stesso giorno ferma con i giornali un cane e uno skater" },
      { id: "cassette", name: "Postino provetto", desc: "manda quattro giornali di fila nelle cassette degli abbonati" },
      { id: "perfetta", name: "Giro impeccabile", desc: "completa una giornata senza disdette e senza mai cadere dalla bici" },
    ],
    "scala-best-": [   // scalagrattacieli
      { id: "dita", name: "Dita salve", desc: "arriva in cima a un edificio senza prendere un solo «AHI!» e senza perdere vite" },
      { id: "palloncini", name: "In mongolfiera", desc: "afferra due palloncini mentre scali lo stesso edificio" },
      { id: "ascensore", name: "Ascensore umano", desc: "arriva in cima in meno di 16 secondi, senza «AHI!» e senza perdere vite" },
    ],
    "serpente-best-": [   // serpentone
      { id: "tana", name: "Casa dolce casa", desc: "entra nella tana entro cinque secondi da quando si apre" },
      { id: "abbuffata", name: "Abbuffata", desc: "mangia dieci frutti di fila, ciascuno entro sei secondi da quando compare, senza perdere vite" },
      { id: "stelle", name: "Tris di stelle", desc: "prendi tutte e tre le stelle d'oro dello stesso giardino" },
    ],
    "panino-best-": [   // mastro-panino
      { id: "domino", name: "Effetto domino", desc: "con un solo ingrediente fai cadere a catena anche gli altri tre dello stesso panino" },
      { id: "senza-pepe", name: "Cucina insipida", desc: "completa un livello senza usare il pepe" },
      { id: "passeggeri", name: "Montacarichi", desc: "porta giù almeno tre nemici insieme su un solo ingrediente (a Facile, dal terzo livello)" },
    ],
    "miccia-best-": [   // capitan-miccia
      { id: "volo", name: "Senza scalo", desc: "prendi sei bombe in un solo volo, senza toccare terra né piattaforme" },
      { id: "accese", name: "Seguo la miccia", desc: "prendi dieci bombe con la miccia accesa di fila, nello stesso round" },
      { id: "monete", name: "Soldi facili", desc: "con una sola sfera P raccogli quattro nemici trasformati in monete" },
    ],
    "pinguino-best-": [   // pinguino
      { id: "scossa", name: "Pelo ritto", desc: "stordisci un'ape spingendo il recinto e toccala prima che si riprenda" },
      { id: "uova", name: "Niente nuovi nati", desc: "completa un livello senza far nascere nemmeno un'ape dalle uova" },
      { id: "diamanti", name: "Tris in mezzo al ghiaccio", desc: "metti in fila i tre blocchi di diamante senza che nessuno tocchi il bordo" },
    ],
    "conquista-best-": [   // conquista
      { id: "piano", name: "Chi va piano", desc: "conquista almeno il 15% del campo con una sola linea lenta" },
      { id: "meta", name: "Mezzo a me, mezzo a te", desc: "conquista almeno metà del campo con una sola linea" },
      { id: "lente", name: "Senza alcuna fretta", desc: "completa un livello tracciando soltanto linee lente" },
    ],
    "incursione-best-": [   // incursione
      { id: "riserva", name: "Con i vapori", desc: "colpisci un serbatoio quando ti resta meno di un decimo del carburante" },
      { id: "bombardiere", name: "Bombardiere preciso", desc: "manda a segno sei bombe di fila, senza sprecarne nessuna" },
      { id: "caverna", name: "Al buio e in silenzio", desc: "attraversa tutta la Caverna senza sparare neanche un colpo di laser" },
    ],
    "saloon-best-": [   // saloon
      { id: "sete", name: "A un passo dalla spina", desc: "servi un cliente quando ormai gli manca solo un passo per arrivare alla spina" },
      { id: "incontro", name: "Ti vengo incontro", desc: "in un round prendi tre boccali vuoti stando almeno a metà del bancone, lontano dalla spina" },
      { id: "un-giro", name: "Un giro e fuori", desc: "fai uscire dalla porta otto clienti di fila con una sola bibita a testa" },
    ],
    "scavatore-best-": [   // scavatore
      { id: "profondo", name: "In fondo in fondo", desc: "fai scoppiare un nemico con la pompa nello strato di terra più profondo" },
      { id: "gonfi", name: "Palloncini in coppia", desc: "fai scoppiare un nemico con la pompa mentre ce n'è un altro ancora gonfio" },
      { id: "due-in-uno", name: "Due con un sasso", desc: "schiaccia due nemici con un solo masso" },
    ],
    "scimmione-best-": [   // scimmione
      { id: "martellate", name: "Tre colpi e via", desc: "spacca tre fra barili e fuochi con lo stesso martello" },
      { id: "mani-nude", name: "Svitati a mani nude", desc: "nello schema dei bulloni toglili tutti e otto senza prendere nessun martello" },
      { id: "di-corsa", name: "Su di corsa", desc: "nello schema delle travi arriva da Celeste in meno di 30 secondi" },
    ],
    "giostra-best-": [   // giostra-volante
      { id: "senza-posarsi", name: "Sempre in sella al vento", desc: "disarciona tre nemici di fila senza mai posare le zampe dello struzzo" },
      { id: "frittata", name: "Niente frittata", desc: "prendi al volo cinque uova nella stessa ondata, prima che tocchino terra" },
      { id: "becco", name: "Dritto nel becco", desc: "in un'ondata senza vite perse abbatti lo pterodattilo colpendolo nel becco" },
    ],
    "saltacubi-best-": [   // saltacubi
      { id: "nel-vuoto", name: "Dopo di te, serpente", desc: "salta su un disco volante e fai cadere il serpente nel vuoto" },
      { id: "alle-calcagna", name: "Serpente alle calcagna", desc: "completa un giro col serpente che t'insegue ancora e i due dischi mai usati" },
      { id: "pochi-salti", name: "Neanche un salto di troppo", desc: "completa un giro del livello 1 con non più di 40 salti" },
    ],
    "millepiedi-best-": [   // millepiedi
      { id: "bruciapelo", name: "Ragno a bruciapelo", desc: "abbatti il ragno quando ti è quasi addosso: deve valere 900 punti" },
      { id: "antidoto", name: "Antidoto preventivo", desc: "abbatti lo scorpione prima che avveleni anche un solo fungo" },
      { id: "solo-teste", name: "Tagliatore di teste", desc: "supera un'ondata colpendo soltanto teste, mai un segmento del corpo" },
    ],
    "hockey-best-": [   // hockey-da-tavolo
      { id: "risposta", name: "Risposta immediata", desc: "contro il computer, dopo un gol subito segna col tuo primo tocco sul disco" },
      { id: "biliardo", name: "Geometria applicata", desc: "segna al computer con un tiro che rimbalza almeno due volte sulle sponde laterali" },
      { id: "rimonta", name: "Rimontona", desc: "vinci contro il computer, a Normale o Difficile, dopo essere stato sotto di tre gol" },
    ],
    "allunaggio-best-": [   // allunaggio
      { id: "francobollo", name: "Su un francobollo", desc: "posa il modulo su una piazzola ×5, la più stretta" },
      { id: "a-secco", name: "Gli ultimi metri a secco", desc: "atterra sano e salvo con il serbatoio completamente vuoto" },
      { id: "una-spinta", name: "Una sola spinta", desc: "atterra accendendo il razzo una volta sola in tutta la discesa" },
    ],
    "palloni-best-": [   // scoppia-palloni
      { id: "vetraio", name: "Prima i vetri", desc: "rompi tutti i vetri di un livello, almeno due, prima di colpire il primo pallone" },
      { id: "piccoli-in-fondo", name: "I piccoli per ultimi", desc: "supera un livello senza dinamite scoppiando i palloni minuscoli solo dopo tutti gli altri" },
      { id: "nessuno-sprecato", name: "Neanche un colpo a vuoto", desc: "supera un livello in cui ogni tuo colpo prende un pallone o un vetro" },
    ],
    "flipper-best-": [   // flipper
      { id: "corsie", name: "Luci in corsia", desc: "accendi tutte e tre le corsie in alto con la stessa pallina" },
      { id: "tre-serie", name: "Tiro al bersaglio", desc: "abbatti tutti i bersagli per tre volte prima di perdere la pallina" },
      { id: "giocoliere", name: "Giocoliere", desc: "nella multiball tieni in gioco tutte e tre le palline per 20 secondi" },
    ],
    "bombe-best-": [   // mattoni-e-bombe
      { id: "quattro-mattoni", name: "Quattro in un botto", desc: "in 1 giocatore fai saltare quattro mattoni con una sola bomba, uno per lato" },
      { id: "a-mani-vuote", name: "A mani vuote", desc: "in 1 giocatore vinci un round con almeno un'eliminazione e nessun potenziamento raccolto" },
      { id: "tre-su-tre", name: "Tre su tre", desc: "in 1 giocatore vinci un round eliminando tu tutti e tre gli avversari" },
    ],
    "castello-best-": [   // difesa-del-castello
      { id: "cannonata", name: "Tre con una palla", desc: "elimina almeno tre nemici con un solo colpo di Cannone" },
      { id: "porte-chiuse", name: "Porte chiuse", desc: "supera tutte le ondate di una mappa, drago compreso, senza perdere nemmeno una vita" },
      { id: "tre-torri", name: "Tre torri bastano", desc: "supera una mappa costruendo in tutto non più di tre torri, contando anche quelle vendute" },
    ],
    "scie-best-": [   // scie-di-luce
      { id: "nella-scia", name: "Fine della corsa", desc: "da solo contro il computer, fai schiantare un avversario contro la tua scia" },
      { id: "cruna", name: "Cruna dell'ago", desc: "contro il computer, percorri 12 caselle di fila in un corridoio largo una casella" },
      { id: "senza-turbo", name: "Tre contro uno, piano", desc: "vinci un round con tre avversari in pista senza usare mai il turbo" },
    ],
    "bolle-best-": [   // spara-bolle
      { id: "nessuno-a-vuoto", name: "Neanche una sprecata", desc: "libera un livello senza tiri a vuoto: ogni bolla lanciata deve far scoppiare qualcosa" },
      { id: "cinque-sponde", name: "Mago delle sponde", desc: "fai scoppiare bolle con cinque tiri di fila, tutti dopo un rimbalzo sulla parete" },
      { id: "frana", name: "Giù tutto!", desc: "fai cadere con un solo tiro almeno quindici bolle rimaste senza appiglio" },
    ],
    "meteore-best-": [   // pioggia-di-meteore
      { id: "disco-e-meteora", name: "Due piccioni", desc: "con un solo fuoco abbatti un disco volante e almeno una meteora, reazione a catena compresa" },
      { id: "catena", name: "Gran finale", desc: "distruggi quattro meteore con un solo fuoco, reazione a catena compresa" },
      { id: "risparmio", name: "Fuochi col contagocce", desc: "chiudi un'ondata lanciando meno fuochi delle meteore distrutte, senza perdere città o postazioni" },
    ],
    "rana-best-": [   // rana-in-fuga
      { id: "mosca", name: "Spuntino a casa", desc: "porta una rana nella tana dove si è posata la mosca" },
      { id: "sempre-dritto", name: "Sempre dritto", desc: "porta una rana nella tana con soli salti in avanti: mai uno di lato o indietro" },
      { id: "in-ordine", name: "Ognuna al suo posto", desc: "riempi le cinque tane di un livello da sinistra a destra, senza perdere nemmeno una rana" },
    ],
    "spaccamattoni-best-": [   // spaccamattoni
      { id: "dieci-di-fila", name: "Oltre la barricata", desc: "abbatti dieci mattoni con una pallina prima che torni a toccare la racchetta" },
      { id: "senza-capsule", name: "No, grazie", desc: "abbatti tutti i mattoni di un muro senza raccogliere nemmeno una capsula" },
      { id: "guardiano-intatto", name: "Occhi negli occhi", desc: "sconfiggi il Guardiano senza perdere neanche una vita nello scontro" },
    ],
    "blocchi-best-": [   // blocchi-cadenti
      { id: "dall-orlo", name: "Per un pelo", desc: "fai salire la pila fino alla diciassettesima fila, poi riportala a cinque file o meno" },
      { id: "due-quadruple", name: "Buona la seconda", desc: "fai due quadruple di fila, senza altre righe completate nel mezzo" },
      { id: "t-spin-doppia", name: "Vite e cacciavite", desc: "completa due righe con una T-spin: gira la T all'ultimo istante in un incastro coperto" },
    ],
    "pugni-best-": [   // pugni-di-fuoco
      { id: "ko-proiezione", name: "Fuori dalla porta", desc: "contro il computer, manda K.O. l'avversario con una proiezione (avanti + pugno da vicino)" },
      { id: "pugni-e-calci", name: "Vecchia scuola", desc: "vinci 2-0 contro il computer con soli pugni e calci, senza speciali, super né proiezioni" },
      { id: "boss-perfetto", name: "Allievo e maestro", desc: "vinci un round PERFETTO contro il Maestro Oscuro, senza subire neanche un colpo" },
    ],
    "space-defender-hiscore": [   // space-defender
      { id: "testata", name: "Ariete spaziale", desc: "sperona un nemico con lo scudo attivo: lui esplode e tu non perdi vite" },
      { id: "picchiata", name: "Tiro al piattello", desc: "abbatti un tank arancione in una sola picchiata: tutti i colpi mentre si tuffa su di te" },
      { id: "boss-intatto", name: "Boss a mani pulite", desc: "distruggi un boss senza farti colpire neanche una volta, nemmeno con lo scudo" },
    ],
    "crystal-wars-best-": [   // crystal-wars
      { id: "testa-per-prima", name: "Dritti al cuore", desc: "distruggi il Quartier generale nemico prima di ogni altro suo edificio" },
      { id: "niente-soldati", name: "Pioggia di frecce", desc: "vinci una partita senza addestrare nemmeno un soldato" },
      { id: "tutti-a-casa", name: "Nessuno resta indietro", desc: "vinci una partita senza perdere nemmeno un'unità, lavoratori compresi" },
    ],
    "volpe-saltante-best-": [   // volpe-saltante
      { id: "dal-basso", name: "Toc toc!", desc: "elimina un nemico colpendo da sotto il blocco «?» su cui sta camminando" },
      { id: "doppio-rimbalzo", name: "Rimbalzello", desc: "salta in testa a due nemici di seguito senza toccare terra fra l'uno e l'altro" },
      { id: "tutte-le-monete", name: "Tasche piene", desc: "raccogli tutte le monete di un livello, anche quelle nei blocchi «?», senza perdere vite" },
    ],
    "lama-doro-best-": [   // lama-d-oro
      { id: "tre-con-una", name: "Tre in un lampo", desc: "sconfiggi tre nemici con una sola magia" },
      { id: "tre-arrosti", name: "Grigliata mista", desc: "sconfiggi tre nemici col fuoco del draghetto senza scendere di sella" },
      { id: "senza-un-graffio", name: "Armatura lucida", desc: "completa un livello senza farti colpire nemmeno una volta" },
    ],
    "corsa-tramonto-best-": [   // corsa-al-tramonto
      { id: "ultimo-secondo", name: "Sul filo del secondo", desc: "passa un checkpoint quando manca meno di un secondo allo scadere del tempo" },
      { id: "tre-in-nitro", name: "Razzo in corsia", desc: "sorpassa tre veicoli con un solo nitro, prima che la spinta finisca" },
      { id: "senza-un-graffio", name: "Vernice intatta", desc: "taglia il traguardo senza mai uscire di strada e senza tamponare nessuno" },
    ],
    "topo-goloso-best-": [   // topo-goloso
      { id: "pace-coi-gatti", name: "Trattato di pace", desc: "completa un livello senza mangiare nemmeno un gatto" },
      { id: "quattro-gatti", name: "Quattro gatti", desc: "mangia tutti e quattro i gatti con un solo formaggio grande" },
      { id: "dolce-alla-fine", name: "Il meglio per ultimo", desc: "in un livello, mangia tutte le briciole prima di toccare un formaggio grande" },
    ],
    "asteroidi-best-": [   // asteroidi
      { id: "spento", name: "Motore spento", desc: "supera un'ondata senza motore, senza iperspazio e senza perdere la navicella" },
      { id: "piccolo", name: "Pesce piccolo", desc: "abbatti con un colpo un disco volante piccolo" },
      { id: "mira", name: "Colpi contati", desc: "manda a segno otto colpi di fila" },
    ],
  };
  const KEY = "sala-imprese";
  const load = () => { try { return new Set(JSON.parse(localStorage.getItem(KEY) || "[]")); } catch { return new Set(); } };
  function status(base) {
    const list = LIST[base];
    if (!list) return null;
    const got = load();
    return list.map((f) => ({ ...f, got: got.has(`${base}:${f.id}`) }));
  }
  // records a feat; returns it the first time, null if unknown or already done
  function unlock(base, id) {
    const f = (LIST[base] || []).find((x) => x.id === id);
    if (!f) return null;
    const got = load(), k = `${base}:${id}`;
    if (got.has(k)) return null;
    got.add(k);
    try { localStorage.setItem(KEY, JSON.stringify([...got])); } catch { /* ignore */ }
    return f;
  }
  const count = () => Object.values(LIST).reduce((n, l) => n + l.length, 0);
  const done = () => { const got = load(); let n = 0; for (const [b, l] of Object.entries(LIST)) for (const f of l) if (got.has(`${b}:${f.id}`)) n++; return n; };
  window.SalaImprese = { LIST, status, unlock, count, done };
})();
