# Game Arcade Library

Raccolta di giochi arcade per il browser. Ogni gioco è un singolo file HTML senza dipendenze: basta aprirlo.

## 🕹️ Sala Giochi — `index.html`

Apri `index.html` nella cartella principale per la pagina di raccolta: mostra tutti i 257 giochi con copertina, genere, comandi e i tuoi record per ogni difficoltà (Facile, Normale, Difficile). Tocca «Gioca» per avviare un gioco; in ogni gioco il pulsante «← Sala Giochi» in alto a sinistra (visibile nei menu) riporta alla raccolta.

**Iniziali del record:** quando batti un record compare la schermata da sala giochi per inserire le tue tre iniziali (frecce ↑ ↓ per cambiare lettera, ← → per spostarti, oppure scrivile direttamente; su telefono i tasti ▲ ▼ e OK). Le iniziali vengono salvate insieme al record e compaiono nei menu del gioco e nella Sala Giochi. Il codice è condiviso da tutti i giochi in `shared/iniziali.js`.

**Menu di pausa:** in ogni gioco la pausa offre, oltre a «Continua», anche «Termina partita» (chiude la partita come un normale game over, quindi il punteggio viene conteggiato e, se è un nuovo record, ti chiede le iniziali) ed «Esci alla Sala Giochi» (termina la partita, fa inserire le iniziali se hai battuto un record e poi torna alla raccolta). Anche il pulsante «← Sala Giochi» premuto durante la pausa salva il record prima di uscire.

**Comandi touch: levetta o frecce:** in cima alla Sala Giochi e nel menu di pausa di ogni gioco con la levetta si sceglie se usare la levetta analogica o una croce di frecce. Con le frecce il tocco viene agganciato a una delle otto direzioni (le quattro principali hanno la zona più larga, così le diagonali si prendono solo di proposito) e spinto fino in fondo; la scelta vale per tutti i giochi e resta memorizzata. Funziona anche nei giochi con due levette (la sfida a due di *Pugni di Fuoco*, muovi e spara di *Assalto Robotico*).

**Trofei:** ogni gioco ha tre trofei a punteggio: 🥉 **Bronzo** (la soglia in qualsiasi difficoltà), 🥈 **Argento** (a Normale o Difficile) e 🥇 **Oro** (a Difficile); nei giochi a tempo (*Corsa al Tramonto*, *Crystal Wars*) conta finire entro un certo tempo. I trofei si calcolano dai record salvati, quindi quelli già fatti si sbloccano da soli; quando un record nuovo ne conquista uno compare un avviso in alto. Le soglie sono nella schermata iniziale, in pausa e a fine partita di ogni gioco; in Sala Giochi ogni cabinato mostra i suoi trofei, in cima c'è il totale (su 771) con il numero di giochi giocati e il filtro **Già giocati** mostra solo i giochi con almeno un record. Le soglie vengono dalle partite di prova di un bot per circa un terzo dei giochi e sono stimate sulle regole di punteggio per gli altri (`shared/trofei.js`).

**Imprese:** i traguardi della sala sono pensati in tre livelli. Il **livello 1** sono i trofei di punteggio qui sopra, per tutti i giochi. Il **livello 2** (traguardi di progresso come «arriva al livello 5») abbiamo scelto di non farlo: lo coprono già in parte i trofei e, dove conta, le imprese. Il **livello 3** sono le **imprese** 🏅: due o tre prodezze caratteristiche di ogni gioco, come atterrare sulla piazzola più piccola in *Soccorso Lunare* o seppellire il capo rosso in *Trappola Aliena*. Le imprese di un gioco sono elencate nella sua schermata iniziale, in pausa e a fine partita (tocca un nome per leggere cosa chiede); quando ne fai una compare un avviso azzurro in alto. In Sala Giochi ogni cabinato mostra le sue (🏅 1/3 imprese) e in cima c'è il totale. Si aggiungono a gruppi di giochi: per ora ci sono le 315 imprese di 105 giochi (i 50 da *Re della Giungla* a *Bocce*, più *Corridoi di Ferro*, *Solitario*, *Campo Minato*, *Reversi*, *Pecore Testarde*, *Sudoku*, *Disegni Nascosti*, *Kakuro*, *Ponti*, *Tende e Alberi*, *Crucipuzzle*, *Cinque Lettere*, *Bolla su Bolla*, *Salva Mariky!*, *Strada di Ruggine*, *Lumi sul Palco*, *Teschi & Fiocchi*, *Pizzeria Svelta*, *Capostazione*, *Fili di Luce*, *Lancio Libero*, *Dama*, *Buca Golosa*, *Boscaiolo*, *Dal Dischetto*, *Riccio Goloso*, *Mongolfiera*, *Carte Gemelle*, *Il Coro degli Animali*, *Palleggi*, *Quindici*, *Quattro in Fila*, *Ape Ronzina*, *Punti e Quadratini*, *Cassaforte*, *Battaglia Navale*, *Curling*, *Paracadutista*, *Poker di Dadi*, *Occhio Attento*, *Limonata Fresca*, *Mancala*, *Scacchi*, *Tavola Reale*, *Raddoppia*, *Filetto*, *Torre di Hanoi*, *Solitario dei Pioli*, *Gioco dell'Oca*, *Super Tris*, *Puzzle a Incastro*, *Spegni le Luci*, *Cinque in Fila*, *Solitario Piramide* e *Pioggia di Parole*): i giochi nuovi nascono con le loro, tranne quelli del genere IA, che hanno solo i trofei. Come i record, restano salvate in questo browser (`shared/imprese.js`).

**Generi:** ogni gioco appartiene a una o più famiglie di generi (🚀 Sparatutto, 🪜 Piattaforme, 🎯 Azione e riflessi, 🌀 Labirinti, ⚽ Sport, 🧩 Rompicapo, 🏁 Corse e veicoli, 🏰 Strategia e difesa, 🥊 Picchiaduro, 🗝️ Avventura, 🎵 Ritmo e musica, 🤖 IA): per esempio *Cripta degli Eroi* è avventura, sparatutto e labirinto. Le famiglie sono le etichette colorate di ogni cabinato. Sotto la ricerca una fila di pulsanti, con il numero di giochi di ciascuna famiglia, mostra solo quel genere (toccandolo di nuovo si torna a *Tutti i generi*); anche toccare un'etichetta su un cabinato filtra per quella famiglia. Un gioco con più famiglie compare in ognuna. La scelta resta memorizzata e si combina con la ricerca e con *Già giocati*. Su telefono la fila scorre di lato.

**Cerca:** sotto i trofei c'è una casella per trovare subito un gioco scrivendo parte del nome o del genere (maiuscole e accenti non contano, più parole restringono la ricerca); con Invio si apre il primo gioco trovato, con Esc si svuota. Funziona insieme al filtro *Già giocati*.

## Giochi

### 🚀 Space Defender — `games/space-defender/index.html`

Sparatutto spaziale a ondate in stile arcade classico.

- **Difficoltà:** scegli tra **Facile** (5 vite, nemici lenti, più power-up), **Normale** (3 vite) e **Difficile** (2 vite, nemici aggressivi) nella schermata iniziale o dopo il game over; ogni difficoltà ha il suo record
- **Comandi (tastiera):** `←` `→` oppure `A` `D` per muoversi, `SPAZIO` per sparare, `P` per la pausa, `INVIO` per iniziare; nel menu `←` `→` o `1` `2` `3` per scegliere la difficoltà
- **Comandi (touch):** tocca una difficoltà per iniziare, poi trascina il dito per muovere la nave; lo sparo è automatico
- **Nemici:** grunt (rosa), zigzag (viola), tank (arancioni, sparano mirato) e un **boss ogni 5 ondate**
- **Power-up:** `S` triplo sparo · `R` fuoco rapido · `O` scudo · `♥` vita extra
- Difficoltà crescente, effetti sonori sintetizzati, record salvati nel browser

Per giocare apri `games/space-defender/index.html` nel browser.

### ⚔️ Guerra dei Cristalli — `games/crystal-wars/index.html`

Strategico in tempo reale (RTS): raccogli cristalli, costruisci la base, addestra un esercito e distruggi tutti gli edifici nemici.

- **Economia:** i lavoratori raccolgono cristalli e li portano al quartier generale; ci sono giacimenti vicino alle basi e al centro della mappa
- **Costruire:** premi «Caserma», «Torre» o «Quartier generale» nel pannello in basso (sempre visibili) e tocca la mappa: il lavoratore più vicino, o quello selezionato, va a costruire
- **Edifici:** Caserma (◆150, addestra soldati e arcieri), Torre (◆100, difesa automatica), Quartier generale (◆400, deposito extra e lavoratori)
- **Unità:** Lavoratore (◆50), Soldato (◆60, robusto, corpo a corpo), Arciere (◆75, colpisce a distanza); massimo 40 unità
- **Avversario:** l'IA raccoglie, costruisce, si difende e attacca a ondate sempre più grandi
- **Difficoltà:** Facile, Normale, Difficile (cambiano economia dell'IA, tempi e dimensione degli attacchi e cristalli iniziali); viene salvato il miglior tempo di vittoria per ciascuna
- **Comandi (mouse/touch):** tocca un'unità per selezionarla, trascina per selezionarne tante, doppio tocco per tutte quelle dello stesso tipo; poi tocca il terreno per muoverle, un nemico per attaccarlo, i cristalli per raccoglierli (con il mouse funziona anche il tasto destro). Con un edificio selezionato, tocca il terreno per impostare il punto di raccolta
- **Tasti:** `C` caserma · `T` torre · `G` quartier generale · `Q` `W` addestra dall'edificio selezionato · `A` seleziona l'esercito · `S` lavoratori inattivi · `H` quartier generale · `Esc` annulla · `P` pausa
- Su telefono è consigliato giocare in orizzontale

Per giocare apri `games/crystal-wars/index.html` nel browser.

### 🦊 Volpe Saltante — `games/volpe-saltante/index.html`

Platform a scorrimento laterale in 4 livelli: Prati verdi, Colline al tramonto, Notte stellata e Il castello.

- **Obiettivo:** raggiungi la bandiera in fondo a ogni livello prima che scada il tempo
- **Boss finale:** alla fine del castello il **Lupo Re** chiude il cancello alle tue spalle. Attacca caricando (se sbatte contro il muro resta stordito), balzando (all'atterraggio crea onde d'urto da saltare) e, quando è ferito, lanciando palle di fuoco. Saltagli in testa per colpirlo: 3 colpi a Facile, 4 a Normale, 6 a Difficile. Sconfitto lui compare la bandiera finale
- **Nemici:** saltaci sopra per schiacciarli (tieni premuto il salto per rimbalzare più in alto); i pipistrelli volano avanti e indietro
- **Da raccogliere:** monete (ogni 50 monete una vita extra), cuori, blocchi «?» da colpire da sotto
- **Ostacoli e aiuti:** burroni, spine, molle che ti lanciano in alto, piattaforme mobili, checkpoint
- **Difficoltà:** Facile (5 vite, 3 cuori, nemici lenti), Normale (3 vite, 2 cuori), Difficile (3 vite, 1 cuore, nemici veloci, niente checkpoint); record salvato per ciascuna
- **Comandi (tastiera):** `←` `→` o `A` `D` per muoversi, `SPAZIO` / `↑` / `W` per saltare (più a lungo tieni premuto, più salti in alto), `P` pausa
- **Comandi (touch):** pulsanti ◀ ▶ in basso a sinistra, tocca la metà destra dello schermo per saltare; meglio in orizzontale

Per giocare apri `games/volpe-saltante/index.html` nel browser.

### ⚔️ Lama d'Oro — `games/lama-d-oro/index.html`

Picchiaduro a scorrimento fantasy in stile *Golden Axe*: attraversa il villaggio in fiamme, la foresta oscura, il castello del Signore dell'Ascia e infine la torre del Re Oscuro.

- **Tre eroi giocabili**, da scegliere nella schermata iniziale:
  - **Guerriero:** equilibrato; magia del **tuono** (fino a 6 pozioni)
  - **Amazzone:** veloce, spada lunga, salta più in alto ma ha meno vita; magia del **fuoco**, la più potente (fino a 6 pozioni)
  - **Nano:** lento e con l'ascia corta, ma colpisce fortissimo e ha più vita; magia del **terremoto**, al massimo già con 4 pozioni

- **Combattimento:** combo di 3 spadate (l'ultima atterra il nemico), salto e attacco in salto
- **Nemici:** soldati, scheletri, cavalieri corazzati e cavalieri del drago; attaccano a gruppi, gli altri aspettano il loro turno
- **Gnomi ladri:** colpiscili per far cadere le pozioni blu. La **magia** usa tutte le pozioni: più ne hai (fino a 6), più fulmini colpiscono tutti i nemici sullo schermo
- **Draghi:** disarciona il cavaliere e sali in sella al draghetto: invece della spada sputi fuoco (se vieni colpito cadi di sella)
- **Boss:** il Signore dell'Ascia (livello 3), con un'enorme ascia, cariche e rinforzi
- **Boss finale:** il **Re Oscuro** (livello 4), molto più difficile: si teletrasporta (e sparisce se lo colpisci troppe volte di fila), lancia sfere oscure che ti inseguono (saltale o distruggile con la spada), evoca fulmini su cerchi che compaiono a terra, richiama scheletri e ha una spadata che atterra. Sotto metà vita diventa più veloce e lancia più incantesimi; la quantità di incantesimi dipende dalla difficoltà
- **Difficoltà:** Facile (5 vite, nemici più deboli, un attaccante alla volta), Normale (3 vite), Difficile (2 vite, nemici più forti, fino a 3 attaccanti); record salvato per ciascuna
- **Menu:** `↑` `↓` per scegliere l'eroe, `←` `→` per la difficoltà, `INVIO` per iniziare (oppure tocca le schede)
- **Tastiera:** frecce o WASD per muoversi, `J`/`Z` spada, `K`/`X`/`SPAZIO` salto, `L`/`C` magia, `P` pausa
- **Touch:** levetta virtuale a sinistra (trascina il dito), pulsanti SPADA, SALTO e MAGIA a destra; meglio in orizzontale

Per giocare apri `games/lama-d-oro/index.html` nel browser.

### 🏎️ Corsa al Tramonto — `games/corsa-al-tramonto/index.html`

Corsa automobilistica arcade in pseudo-3D in stile *OutRun*: guida una decappottabile rossa su strade con curve e saliscendi, tra il traffico, contro il tempo.

- **5 tappe:** Costa del Sole, Deserto Rosso, Passo Alpino, Città di Notte e Autostrada del Tramonto, ognuna con paesaggio e colori propri
- **Checkpoint:** a fine tappa guadagni secondi extra; se il tempo finisce la corsa è persa
- **Guida:** fuori strada rallenti e puoi schiantarti contro palme, cactus, pini ed edifici; tamponare il traffico ti fa perdere velocità (camion compresi)
- **Nitro:** spinta extra di velocità, in numero limitato per corsa
- **Difficoltà:** Facile (più tempo, traffico leggero, 4 nitro), Normale (3 nitro), Difficile (poco tempo, traffico intenso e veloce, 2 nitro); miglior tempo salvato per ciascuna
- **Tastiera:** `↑`/`W` accelera, `↓`/`S` frena, `←` `→` sterza, `SPAZIO` nitro, `P` pausa
- **Touch:** ◀ ▶ a sinistra, GAS, FRENO e NITRO a destra; meglio in orizzontale

Per giocare apri `games/corsa-al-tramonto/index.html` nel browser.

### 🐭 Topo Goloso — `games/topo-goloso/index.html`

Inseguimento nel labirinto in stile *Pac-Man*: guida un topolino che mangia briciole di formaggio, inseguito da quattro gatti.

- **Obiettivo:** mangia tutte le briciole del labirinto per passare al livello successivo (sempre più veloce)
- **Gatti:** ognuno ha il suo carattere, come i fantasmi dell'originale: **Rosso** ti insegue, **Rosa** ti taglia la strada, **Azzurro** lavora in coppia con il Rosso, **Arancio** è imprevedibile. Alternano fasi di caccia e di ritirata negli angoli
- **Formaggio grande:** i gatti diventano blu e scappano; mangiali per 200, 400, 800 e 1600 punti. Quando lampeggiano stanno per tornare pericolosi
- **Bonus:** frutta sotto la casetta dei gatti, tunnel laterali per scappare, vita extra a 10.000 punti
- **Difficoltà:** Facile (5 vite, gatti più lenti, formaggio che dura di più), Normale, Difficile (gatti veloci, formaggio breve); record salvato per ciascuna
- **Comandi:** frecce o WASD, `P` pausa; su telefono croce direzionale o scorrimento del dito sul labirinto (si gioca bene anche in verticale)

Per giocare apri `games/topo-goloso/index.html` nel browser.

### 🔥 Pugni di Fuoco — `games/pugni-di-fuoco/index.html`

Picchiaduro a incontri uno contro uno in stile *Street Fighter*: scegli un lottatore e affronta gli altri quattro, poi il boss finale, il **Maestro Oscuro**. Incontri al meglio dei 3 round, 60 secondi a round.

- **Lottatori:**
  - **Kenji** (karate, equilibrato): Onda del Drago, Pugno del Cielo, super Super Onda
  - **Lina** (kung fu, rapidissima): Calcio Vortice, Calcio Fulmine, super Tempesta di Calci
  - **Bruno** (lotta, lento ma devastante): Carica del Toro, Presa Atomica, super Tuffo del Vulcano
  - **Zara** (ninjutsu, sfuggente): Shuriken, Passo d'Ombra (teletrasporto), super Danza delle Ombre
  - **Tonio** (pugilato elettrico, potente da vicino): Palla di Fulmine, Scarica Elettrica, super Tempesta Elettrica
- **Modalità 2 giocatori (Sfida):** due persone sullo stesso dispositivo scelgono lottatore (anche il Maestro Oscuro) e arena; tastiera divisa (G1: WASD + F G H T, G2: frecce + J K L I) oppure due set di comandi touch, uno per lato dello schermo; conteggio delle vittorie e rivincita
- **Tecnica:** tieni indietro per parare (abbassato per i colpi bassi, in piedi per i salti); pugno o calcio si concatenano in combo e possono essere annullati in speciali; avanti + pugno da vicino è una proiezione; spazzata e speciali atterrano l'avversario
- **Barra super:** si riempie colpendo e venendo colpiti; piena, scatena la super del lottatore
- **Arene:** Il Dojo, Il Mercato Notturno, Il Porto, Tetti della Città, La Piazza e Tempio del Vulcano
- **Difficoltà:** Facile, Normale, Difficile (cambiano riflessi, parate, antiaerei e aggressività del computer); record salvato per ciascuna
- **Tastiera:** frecce o WASD per muoversi, `J` pugno, `K` calcio, `L` speciale (`↓` + `L` seconda speciale), `SPAZIO` super, `P` pausa
- **Touch:** levetta a sinistra, PUGNO, CALCIO, SPECIALE e SUPER a destra; meglio in orizzontale

Per giocare apri `games/pugni-di-fuoco/index.html` nel browser.

### 🧱 Blocchi Cadenti — `games/blocchi-cadenti/index.html`

Puzzle a blocchi che cadono in stile *Tetris*: incastra i sette pezzi e completa le righe orizzontali per farle sparire.

- **Punteggio:** singola 100, doppia 300, tripla 500, **quadrupla** 800 (per il livello); T-spin, combo e bonus «di fila» (×1,5) per quadruple e T-spin consecutivi; +2000 per livello se svuoti tutto il campo
- **Livelli:** ogni 10 righe sali di livello e i blocchi cadono più veloci (fino al livello 20)
- **Aiuti:** pezzo fantasma che mostra dove atterrerà, anteprima dei prossimi pezzi, **scorta** per mettere da parte un pezzo; rotazioni con i «wall kick» moderni
- **Difficoltà:** Facile (caduta più lenta, 5 pezzi in anteprima, più tempo per appoggiare), Normale (3 in anteprima), Difficile (parti dal livello 5 e ogni tanto una fila di detriti sale dal fondo); ogni difficoltà ha il suo record
- **Comandi (tastiera):** `←` `→` muovi · `↓` scendi · `SPAZIO` caduta istantanea · `↑` o `X` ruota · `Z` ruota al contrario · `C` scorta · `P` pausa · `M` musica
- **Comandi (touch):** pulsanti in basso, oppure trascina sul campo per muovere, tocca per ruotare, scorri veloce in giù per far cadere; in verticale scorta e anteprima vanno sopra il campo
- Musica di sottofondo sintetizzata (la melodia popolare russa *Korobeiniki*), attivabile e disattivabile

Per giocare apri `games/blocchi-cadenti/index.html` nel browser.

### 🔨 Spaccamattoni — `games/spaccamattoni/index.html`

Rompi-mattoni in stile *Arkanoid*: guida la racchetta, fai rimbalzare la pallina e abbatti tutti i mattoni di 9 muri, poi affronta il boss finale, **il Guardiano**.

- **Muri:** Benvenuto, Scalini, Fortezza, Rombo, Cuore, Invasori, Colonne, Scacchiera, Labirinto; i mattoni argentati vanno colpiti più volte (sempre di più nei muri avanzati), quelli d'oro non si rompono
- **Il Guardiano:** un blocco gigante che si muove, ti guarda e spara sfere di energia alla racchetta (evitale!); più è ferito, più diventa veloce e spara a ventaglio. Ogni tanto lascia cadere una capsula
- **Capsule:** `E` Allarga · `C` Colla (la pallina si attacca alla racchetta) · `L` Laser · `S` Lento · `M` Multi (tre palline) · `V` Vita
- **Rimbalzi:** l'angolo dipende da dove la pallina colpisce la racchetta; la pallina accelera a ogni colpo
- **Difficoltà:** Facile (5 vite, pallina lenta, racchetta larga), Normale (3 vite), Difficile (pallina veloce, racchetta stretta, Guardiano più resistente); ogni difficoltà ha il suo record; vita extra ogni 25.000 punti
- **Comandi:** mouse per muovere e clic per lanciare/sparare, oppure `←` `→` / `A` `D` e `SPAZIO`; `P` pausa
- **Touch:** trascina il dito in qualsiasi punto dello schermo per muovere la racchetta, tocca per lanciare; con il laser si spara da solo mentre tieni il dito giù. Pensato per giocare in verticale

Per giocare apri `games/spaccamattoni/index.html` nel browser.

### 🐸 Rana in Fuga — `games/rana-in-fuga/index.html`

Gioco di attraversamento in stile *Frogger*: porta cinque ranocchie nelle tane sull'altra riva.

- **La strada:** cinque corsie di auto, camion, trattori e un'auto da corsa velocissima
- **Il fiume:** salta su tronchi e tartarughe (che ti trasportano con la corrente); alcune tartarughe si immergono, e se finisci in acqua o vieni trascinato fuori dallo schermo perdi una vita
- **Le tane:** riempile tutte e cinque per passare al livello successivo; una mosca in una tana vale +200. Dal livello 2 un serpente striscia nell'erba a metà strada, dal livello 3 un coccodrillo si nasconde nelle tane e tutte le tartarughe si immergono; il traffico accelera a ogni livello
- **Tempo:** ogni rana ha un tempo limite; i secondi avanzati diventano punti
- **Punti:** 10 per ogni passo in avanti, 50 + tempo avanzato per ogni tana, 1000 per aver riempito tutte le tane; vita extra ogni 20.000 punti
- **Difficoltà:** Facile (5 vite, traffico lento, 40 secondi), Normale (3 vite, 30 secondi), Difficile (traffico veloce, 25 secondi); ogni difficoltà ha il suo record
- **Comandi:** frecce o `W` `A` `S` `D` per saltare · `P` pausa
- **Touch:** croce direzionale, oppure scorri il dito nella direzione del salto; un tocco sul campo = salto in avanti

Per giocare apri `games/rana-in-fuga/index.html` nel browser.

### ☄️ Pioggia di Meteore — `games/pioggia-di-meteore/index.html`

Gioco di difesa in stile *Missile Command*: una pioggia di meteore sta per colpire sei città, e tu le difendi con i fuochi d'artificio lanciati da tre postazioni.

- **Come funziona:** mira un punto del cielo e il fuoco esplode lì; ogni meteora che attraversa lo scoppio viene distrutta e a sua volta esplode, con possibili reazioni a catena. Anticipa la traiettoria: il fuoco impiega un po' ad arrivare (quello della postazione centrale è più veloce)
- **Fuochi contati:** ogni postazione ne ha un numero limitato per ondata; una postazione colpita resta fuori uso fino all'ondata dopo
- **Ondate:** sempre più meteore e più veloci; poi arrivano meteore che si dividono in volo, comete azzurre che schivano i fuochi e dischi volanti che sganciano meteore
- **Punti:** meteora 25, cometa 125, disco volante 100, moltiplicati per il livello dell'ondata (fino a ×6); a fine ondata bonus per ogni fuoco avanzato e ogni città salva; una città bonus ogni 10.000 punti ricostruisce una città distrutta
- **Fine partita:** quando tutte le città sono state colpite
- **Difficoltà:** Facile (meteore lente, 12 fuochi per postazione), Normale (10 fuochi), Difficile (meteore veloci, 9 fuochi, divisioni già dalla 2ª ondata); ogni difficoltà ha il suo record
- **Comandi:** mouse per mirare e clic per sparare dalla postazione più vicina; `A` `S` `D` sparano dalla postazione sinistra, centrale o destra; senza mouse, frecce per mirare e `SPAZIO` per sparare; `P` pausa
- **Touch:** tocca il cielo dove vuoi far esplodere un fuoco

Per giocare apri `games/pioggia-di-meteore/index.html` nel browser.

### 🫧 Spara Bolle — `games/spara-bolle/index.html`

Puzzle in stile *Puzzle Bobble*: spara bolle colorate verso il soffitto e liberalo prima che scenda troppo.

- **Regole:** quando tre o più bolle dello stesso colore si toccano scoppiano; le bolle che restano senza appiglio al soffitto cadono e valgono ancora più punti
- **Il soffitto:** dopo un certo numero di tiri che non fanno scoppiare nulla scende di una fila; se le bolle superano la linea tratteggiata la partita finisce
- **Aiuti:** mirino a puntini che mostra la traiettoria (anche i rimbalzi sulle pareti) e bolla di riserva da scambiare con quella pronta; ogni colore ha anche un simbolo (cuore, stella, goccia, foglia, luna, sole) per riconoscerlo meglio
- **Livelli:** 12 livelli con forme diverse e sempre più colori (da 3 a 6); dal livello 3 arrivano le **bombe**, che fanno esplodere tutte le bolle vicine; bonus di fine livello più alto se usi pochi tiri
- **Difficoltà:** Facile (mirino lungo, soffitto ogni 10 tiri a vuoto, un colore in meno), Normale (mirino medio, ogni 8 tiri), Difficile (mirino corto, ogni 6 tiri, una fila in più); ogni difficoltà ha il suo record
- **Comandi:** mouse per mirare e clic per sparare, clic destro o `C` per scambiare; oppure `←` `→` per mirare e `SPAZIO` per sparare; `P` pausa
- **Touch:** trascina il dito per mirare e lascialo per sparare (se lo lasci in basso il tiro si annulla); tocca la bolla di riserva per scambiarla

Per giocare apri `games/spara-bolle/index.html` nel browser.

### 🏍️ Scie di Luce — `games/scie-di-luce/index.html`

Duello di moto di luce in stile *Tron*: ogni moto lascia dietro di sé una scia che nessuno può attraversare. Chi tocca una scia (anche la propria) o il bordo dell'arena è fuori; l'ultimo in pista vince il round.

- **1 giocatore:** round dopo round contro moto guidate dal computer, sempre più numerose (fino a tre) e veloci; perdi una vita quando vieni eliminato. Punti per ogni tratto percorso, per ogni avversario che si schianta e per ogni round vinto
- **2 giocatori sullo stesso dispositivo:** sfida al meglio dei 5 round (vince chi arriva a 3)
- **Turbo ⚡:** accelera per un attimo, poi si ricarica (barra sotto il punteggio)
- **Difficoltà:** Facile (5 vite, moto più lente, il computer sbaglia spesso), Normale (3 vite, il computer calcola lo spazio libero prima di girare), Difficile (moto veloci, il computer prova a tagliarti la strada e usa il turbo); in 2 giocatori la difficoltà cambia la velocità
- **Comandi (1 giocatore):** frecce o `W` `A` `S` `D` per girare · `SPAZIO` turbo · `P` pausa
- **Comandi (2 giocatori):** Giocatore 1 `W` `A` `S` `D` + `Q` turbo · Giocatore 2 frecce + `INVIO` o `L` turbo
- **Touch:** ⟲ ⟳ per girare e ⚡ per il turbo (in 2 giocatori ognuno ha i suoi pulsanti, a sinistra e a destra), oppure scorri il dito sull'arena

Per giocare apri `games/scie-di-luce/index.html` nel browser.

### 🏰 Difesa del Castello — `games/difesa-del-castello/index.html`

Tower defense: goblin, lupi, orchi, troll e pipistrelli marciano lungo il sentiero verso il castello. Costruisci torri sul prato, potenziale e resisti a 8 ondate su ciascuna delle tre mappe (Il Prato, Il Deserto, La Valle Innevata); all'ultima ondata di ogni mappa arriva un **drago**.

- **Torri:** Arcieri (veloci, un bersaglio), Cannone (colpo ad area, non colpisce chi vola), Gelo (rallenta i nemici), Fulmine (salta da un nemico all'altro); Gelo e Fulmine ignorano l'armatura dei troll e del drago. Ogni torre si potenzia fino al livello 3 e si può vendere recuperando parte delle monete
- **Nemici:** goblin, lupi velocissimi, orchi resistenti, troll corazzati, pipistrelli volanti e il drago; diventano più forti a ogni ondata e a ogni mappa
- **Monete:** si guadagnano eliminando i nemici e superando le ondate; chiamare l'ondata in anticipo dà monete extra
- **Vite:** ogni nemico che raggiunge il castello costa una vita (il drago ne costa 5)
- **Difficoltà:** Facile (30 vite, 240 monete, nemici più deboli), Normale (20 vite, 180 monete), Difficile (15 vite, 150 monete, nemici più resistenti); ogni difficoltà ha il suo record
- **Comandi:** scegli una torre nella barra in basso (o tasti `1`–`4`) e clicca un prato libero; clicca una torre per potenziarla (`U`) o venderla (`V`); `SPAZIO` fa partire l'ondata, `F` raddoppia la velocità, `P` pausa
- **Touch:** scegli una torre, tocca un prato libero per vedere il raggio e tocca di nuovo per costruire

Per giocare apri `games/difesa-del-castello/index.html` nel browser.

### ☄️ Asteroidi — `games/asteroidi/index.html`

Sparatutto vettoriale in stile *Asteroids*: la tua navicella è in un campo di asteroidi e deve distruggerli tutti. I bordi dello schermo sono collegati: esci da un lato e rientri dall'altro.

- **Asteroidi:** quelli grandi si spezzano in due medi, i medi in due piccoli, sempre più veloci (20, 50 e 100 punti)
- **Dischi volanti:** quello grande spara a caso (200 punti), quello piccolo mira alla navicella (1000 punti); anche gli asteroidi possono distruggerli
- **Iperspazio:** fa sparire la navicella e la fa ricomparire in un punto a caso, per le situazioni disperate
- **Ondate:** a ogni ondata più asteroidi e più veloci; il battito di sottofondo accelera man mano che ne restano pochi; vita extra ogni 10.000 punti
- **Difficoltà:** Facile (5 vite, asteroidi lenti, dischi volanti meno precisi), Normale (3 vite), Difficile (asteroidi veloci e più numerosi, dischi volanti precisissimi); ogni difficoltà ha il suo record
- **Comandi:** `←` `→` ruota · `↑` spinta · `SPAZIO` fuoco · `SHIFT` o `H` iperspazio · `P` pausa
- **Touch:** ⟲ ⟳ per ruotare, ▲ spinta, ● fuoco (tieni premuto per sparare di continuo), ✧ iperspazio

Per giocare apri `games/asteroidi/index.html` nel browser.

### 💣 Mattoni e Bombe — `games/mattoni-e-bombe/index.html`

Battaglia a bombe in stile *Bomberman*: quattro bombaroli in un'arena piena di mattoni. Piazza le bombe per far saltare i mattoni e aprirti la strada, raccogli i potenziamenti e intrappola gli avversari nelle esplosioni, senza restarci tu. L'ultimo in piedi vince il round; vince chi arriva per primo a 3 round.

- **Potenziamenti** (nascosti sotto i mattoni): 💣 una bomba in più alla volta · 🔥 esplosione più lunga · 👟 più velocità
- **Esplosioni:** le fiamme si fermano contro i blocchi di pietra e al primo mattone; una bomba colpita dalle fiamme esplode subito, a catena
- **Morte improvvisa:** dopo 100 secondi l'arena si chiude a spirale
- **1 giocatore:** tu contro tre bombaroli del computer, torneo dopo torneo sempre più veloci; punti per mattoni, potenziamenti, avversari eliminati, round e tornei vinti. La partita finisce quando un avversario vince un torneo
- **2 giocatori sullo stesso dispositivo:** voi due più due bombaroli del computer
- **Difficoltà:** Facile (avversari lenti a reagire che a volte restano intrappolati), Normale (avversari che scappano dalle esplosioni), Difficile (avversari rapidi che ti danno la caccia); ogni difficoltà ha il suo record
- **Comandi (1 giocatore):** frecce o `W` `A` `S` `D` per muoverti · `SPAZIO` bomba · `P` pausa
- **Comandi (2 giocatori):** Giocatore 1 `W` `A` `S` `D` + `Q` o `SPAZIO` · Giocatore 2 frecce + `INVIO` o `L`
- **Touch:** croce direzionale e pulsante 💣 (in 2 giocatori ognuno ha i suoi comandi)

Per giocare apri `games/mattoni-e-bombe/index.html` nel browser.

### 🎡 Flipper — `games/flipper/index.html`

Flipper verticale con tre tavoli da scegliere nel menu: lancia la pallina con la molla e tienila in gioco con le due palette.

- **Luna Park:** tre respingenti (100 punti), tre bersagli abbattibili sulla sinistra e una buca che trattiene la pallina per un attimo (1.500 punti)
- **Abissi Marini:** quattro meduse-respingenti, bersagli sulla destra, la conchiglia che trattiene la pallina e il **vortice** al centro, che fa girare la pallina e dà punti finché ci resta dentro
- **Galassia:** pianeti con gli anelli, una **cometa** che attraversa il tavolo (500 punti) e il **buco nero**, che inghiotte la pallina e la fa uscire dal buco bianco (1.000 punti; ogni tre viaggi **SUPERNOVA** da 5.000). Dopo ogni viaggio il buco nero resta chiuso per qualche secondo
- **In tutti i tavoli:** due fionde, tre corsie luminose in alto e il moltiplicatore fino a ×5; premendo le palette le luci delle corsie scorrono, così puoi allinearle
- **Bersagli:** abbattili tutti per 2.500 punti; la seconda volta scatta la **MULTIBALL** con tre palline in gioco
- **Salvapalla:** subito dopo il lancio, se la pallina cade viene restituita
- **Bonus di fine pallina:** tutto ciò che colpisci accumula un bonus, moltiplicato per il moltiplicatore quando perdi la pallina
- **Difficoltà:** Facile (5 palline, salvapalla di 10 secondi, tavolo meno inclinato), Normale (3 palline, 6 secondi), Difficile (3 palline, 3 secondi, tavolo più ripido); ogni tavolo ha un record per difficoltà, e la Sala Giochi mostra il migliore
- **Comandi:** `←` o `Z` paletta sinistra · `→` o `M` paletta destra · tieni premuto `SPAZIO` o `↓` per caricare la molla e lascia per lanciare · `P` pausa; nel menu `←` `→` cambiano tavolo
- **Touch:** tocca la metà sinistra o destra dello schermo per le palette; per lanciare tieni premuto sulla destra e lascia

Per giocare apri `games/flipper/index.html` nel browser.

### 🎈 Scoppia Palloni — `games/scoppia-palloni/index.html`

Sparatutto in stile *Pang*: palloni giganti rimbalzano davanti ai monumenti di tutto il mondo e tu li fai scoppiare con un arpione sparato verso l'alto.

- **Palloni:** ogni pallone colpito si divide in due più piccoli (quattro misure, da 50 a 200 punti); i più piccoli scoppiano. Se un pallone ti tocca perdi una vita e il livello ricomincia
- **Giro del mondo:** 15 livelli in cinque luoghi (Monte Fuji, Colosseo, Piramidi, Torre Eiffel, Torre di Pisa), ognuno con il suo sfondo e il suo colore dei palloni
- **Piattaforme:** quelle di pietra fermano l'arpione, quelle di vetro si rompono (100 punti)
- **Tempo:** ogni livello ha un tempo limite; i secondi che avanzano valgono 20 punti l'uno
- **Sorprese:** a volte un pallone lascia cadere un oggetto: doppio arpione, arpione fisso (resta appeso al soffitto), pistola a raffica, orologio (ferma i palloni per 5 secondi), scudo (para un colpo), dinamite (divide tutti i palloni fino ai più piccoli), frutta e vita extra
- **2 giocatori:** si gioca in coppia sullo stesso dispositivo, ognuno con il suo punteggio e le sue vite
- **Difficoltà:** Facile (5 vite, palloni più lenti, più tempo e più sorprese), Normale (3 vite), Difficile (3 vite, palloni più veloci, meno tempo); ogni difficoltà ha il suo record
- **Comandi (1 giocatore):** `←` `→` o `A` `D` per muoverti · `SPAZIO`, `↑` o `W` per sparare · `P` pausa
- **Comandi (2 giocatori):** giocatore 1 `A` `D` e `W` o `SPAZIO` · giocatore 2 `←` `→` e `↑` o `INVIO`
- **Touch:** pulsanti ◀ ▶ e ● sullo schermo; in due, ognuno ha i suoi pulsanti ai lati

Per giocare apri `games/scoppia-palloni/index.html` nel browser.

### 🚀 Allunaggio — `games/allunaggio/index.html`

Simulatore di atterraggio in stile *Lunar Lander*: porta il modulo sulle piazzole senza schiantarti, dosando il razzo e il carburante.

- **Pilotaggio:** il razzo spinge nella direzione in cui è inclinato il modulo; ruota per correggere la deriva orizzontale e raddrizzati prima di toccare il suolo
- **Atterraggio:** entrambi i piedi sulla piazzola, modulo quasi dritto e velocità basse (gli indicatori in alto diventano rossi quando sei troppo veloce o inclinato). Vicino al suolo la visuale fa uno zoom automatico
- **Punti:** 50 × il moltiplicatore della piazzola (×2, ×3, ×4, ×5: le piazzole piccole valgono di più); l'atterraggio perfetto vale il doppio e dà più carburante
- **Carburante:** è la tua unica risorsa: ogni atterraggio ne restituisce un po', ogni schianto ne costa 150. Quando finisce la missione è chiusa
- **Quattro mondi:** Luna (nessun vento), Marte (vento leggero), Io (gravità forte, con Giove nel cielo) e Titano (raffiche forti, con Saturno), tre stage ciascuno; poi il giro ricomincia con la gravità più forte
- **Difficoltà:** Facile (1.500 di carburante, gravità ridotta), Normale (1.000), Difficile (800, gravità più forte, atterraggi più delicati); ogni difficoltà ha il suo record
- **Comandi:** `←` `→` o `A` `D` ruota · `↑`, `W` o `SPAZIO` razzo · `↓` o `S` raddrizza il modulo · `P` pausa
- **Touch:** ⟲ ⟳ per ruotare, ◎ per raddrizzare, ▲ per il razzo

Per giocare apri `games/allunaggio/index.html` nel browser.

### 🏒 Hockey da Tavolo — `games/hockey-da-tavolo/index.html`

L'air hockey delle sale giochi su un tavolo verticale: il disco scivola sul cuscino d'aria, rimbalza sulle sponde e va mandato nella porta avversaria.

- **Contro il computer:** tre difficoltà (Facile, Normale, Difficile). Il computer attacca quando il disco è nella sua metà, prova i tiri di sponda, mira dal lato lasciato scoperto e difende la porta prevedendo i rimbalzi
- **2 giocatori:** sullo stesso dispositivo; su tablet o telefono ognuno trascina la sua racchetta nella sua metà del tavolo, e le scritte si girano verso chi gioca in alto
- **Opzioni:** partite a 5, 7 o 9 gol e la modalità **2 dischi**, con due dischi in gioco contemporaneamente
- **Record:** contro il computer ogni partita vinta dà punti in base allo scarto, ai gol segnati e alla velocità; ogni difficoltà ha il suo record
- **Comandi:** mouse (senza bisogno di cliccare), oppure frecce o `W` `A` `S` `D` · in 2 giocatori il blu usa le frecce e il rosso `W` `A` `S` `D` · `P` pausa
- **Touch:** trascina il dito per muovere la racchetta

Per giocare apri `games/hockey-da-tavolo/index.html` nel browser.

### 🐛 Millepiedi — `games/millepiedi/index.html`

Sparatutto in stile *Centipede*: un millepiedi scende a zigzag in un campo di funghi e tu, in fondo allo schermo, gli spari contro.

- **Il millepiedi:** avanza in orizzontale e ogni volta che sbatte contro un fungo o il bordo scende di una fila. Ogni segmento colpito diventa un fungo e spezza il millepiedi in due: il pezzo dietro prosegue con una testa nuova (testa 100 punti, segmento 10)
- **Funghi:** servono quattro colpi per distruggerli (1 punto). Quando perdi una vita, i funghi danneggiati vengono riparati e valgono 5 punti l'uno
- **Ragno:** rimbalza a zigzag nella tua zona e mangia i funghi; vale 300, 600 o 900 punti a seconda di quanto è vicino quando lo colpisci
- **Pulce:** dalla seconda ondata, se nella tua zona ci sono pochi funghi, cade dall'alto seminandone di nuovi; servono due colpi (200 punti)
- **Scorpione:** dalla terza ondata attraversa il campo e avvelena i funghi: il millepiedi che li tocca piomba dritto verso di te (1000 punti)
- **Ondate:** a ogni ondata cambiano i colori, il millepiedi è più veloce e arrivano teste sciolte in più; se il millepiedi raggiunge il fondo, nuove teste entrano dai lati
- **Vite:** vita extra ogni 12.000 punti
- **Difficoltà:** Facile (5 vite, millepiedi lento), Normale (3 vite), Difficile (3 vite, millepiedi veloce, più funghi, ragni scatenati); ogni difficoltà ha il suo record
- **Comandi:** mouse per muoverti e clic (tenuto) per sparare, oppure frecce o `W` `A` `S` `D` e `SPAZIO` · `P` pausa
- **Touch:** trascina il dito ovunque sullo schermo per muoverti, come una trackball; finché il dito è appoggiato spari

Per giocare apri `games/millepiedi/index.html` nel browser.

### 🟧 Saltacubi — `games/saltacubi/index.html`

Gioco isometrico in stile *Q\*bert*: salta di cubo in cubo lungo una piramide di 28 cubi e cambia il colore di tutte le facce superiori.

- **Livelli:** livello 1, basta un salto per cubo; livello 2, servono due salti (c'è un colore intermedio); livello 3, risaltare su un cubo finito lo fa tornare indietro; livello 4, due salti e il ritorno indietro. Ogni livello ha quattro giri con colori diversi, poi si ricomincia più veloci
- **Nemici:** le palle rosse rimbalzano giù dalla cima; la palla viola arrivata in fondo diventa **Coily**, il serpente che ti insegue
- **Dischi volanti:** ai lati della piramide; saltaci sopra per tornare in cima. Se Coily ti sta inseguendo, ti segue nel vuoto (500 punti). I dischi non usati valgono 50 punti a fine giro
- **Amici e disturbatori:** la palla verde congela tutti i nemici per qualche secondo; **Sam** rimette i colori com'erano, ma se lo prendi vale 300 punti
- **Punti:** 25 per cubo colorato, bonus a fine giro che cresce di giro in giro, vita extra a 8.000 punti e poi ogni 14.000
- **Difficoltà:** Facile (5 vite, nemici lenti e meno numerosi), Normale (3 vite), Difficile (3 vite, nemici veloci e numerosi); ogni difficoltà ha il suo record
- **Comandi:** le frecce sono ruotate di 45° come nel cabinato: `↑` su a destra, `→` giù a destra, `↓` giù a sinistra, `←` su a sinistra; in alternativa `Q` `E` `Z` `C` o il tastierino `7` `9` `1` `3` · `P` pausa
- **Touch:** quattro tasti in diagonale, oppure tocca lo schermo dalla parte verso cui vuoi saltare

Per giocare apri `games/saltacubi/index.html` nel browser.

### 🦤 Giostra Volante — `games/giostra-volante/index.html`

Duelli in volo in stile *Joust*: in sella a uno struzzo volante sbatti le ali per salire e sfidi i cavalieri nemici sopra un lago di lava.

- **La giostra:** quando due cavalieri si scontrano vince chi ha la lancia più in alto; alla stessa altezza si rimbalza entrambi
- **Nemici:** Predone rosso (500), Cacciatore grigio (750) e Signore Oscuro blu (1500), sempre più veloci e furbi
- **Uova:** ogni nemico disarcionato diventa un uovo. Raccoglilo (250, 500, 750, 1000 punti di fila, più 500 se lo prendi al volo) prima che si schiuda: altrimenti ne esce un cavaliere di grado superiore
- **Pericoli:** la lava sul fondo; dall'ondata 3 la mano del troll esce dalla lava e afferra chi vola basso; se un'ondata dura troppo arriva lo pterodattilo, che si abbatte solo colpendolo dritto nel becco
- **Ondate speciali:** ogni cinque ondate c'è l'ondata delle uova, e alcune ondate di sopravvivenza danno 3.000 punti se nessuno perde una vita
- **Schermo:** i bordi sono collegati, uscendo da un lato si rientra dall'altro
- **2 giocatori:** in cooperativa sullo stesso dispositivo, ognuno con il suo punteggio e le sue vite; vita extra ogni 20.000 punti
- **Difficoltà:** Facile (6 vite, nemici più lenti), Normale (4 vite), Difficile (3 vite, nemici veloci, uova che si schiudono in fretta); ogni difficoltà ha il suo record
- **Comandi:** 1 giocatore: `←` `→` o `A` `D` per girarti e correre, `SPAZIO`, `↑` o `W` per sbattere le ali (tieni premuto per continuare a volare) · 2 giocatori: giocatore 1 `A` `D` e `W`, giocatore 2 `←` `→` e `↑` · `P` pausa
- **Touch:** ◀ ▶ e ▲; in due, ognuno ha i suoi tasti ai lati

Per giocare apri `games/giostra-volante/index.html` nel browser.

### 🦍 Scimmione — `games/scimmione/index.html`

Piattaforme in stile *Donkey Kong*: lo Scimmione ha rapito Paolina e la tiene in cima a un cantiere. Sali lungo travi e scale per salvarla.

- **Le travi (25 m):** lo Scimmione lancia barili che rotolano giù per le travi inclinate e a volte scendono dalle scale. Saltali (100 punti) e arriva in cima da Paolina. I barili che finiscono nel bidone dell'olio fanno nascere dei fuochi che girano per il cantiere
- **I bulloni (100 m):** cammina sui bulloni gialli per toglierli (100 punti ciascuno); quando li hai tolti tutti e otto la struttura cede e lo Scimmione precipita. Dove hai tolto un bullone resta un buco da saltare. I fuochi ti inseguono tra i piani
- **Martello:** afferralo per spaccare barili (300, 500 o 800 punti) e fuochi (500) per qualche secondo; col martello in mano non puoi saltare né salire le scale
- **Cadute:** cadere da troppo in alto è fatale, e le scale rotte non si possono salire
- **Bonus:** il bonus tempo scende di continuo; quello che resta a fine schema si aggiunge al punteggio, e se arriva a zero perdi una vita
- **Livelli:** dopo i due schemi si ricomincia più veloci; vita extra a 10.000 punti e poi ogni 20.000
- **Difficoltà:** Facile (5 vite, barili lenti, più tempo), Normale (3 vite), Difficile (3 vite, barili veloci, più fuochi, meno tempo); ogni difficoltà ha il suo record
- **Comandi:** `←` `→` cammina · `↑` `↓` sali e scendi le scale · `SPAZIO` salta · `P` pausa
- **Touch:** croce direzionale a sinistra e tasto SALTA a destra

Per giocare apri `games/scimmione/index.html` nel browser.

### ⛏️ Scavatore — `games/scavatore/index.html`

Gioco in stile *Dig Dug*: scava gallerie nel sottosuolo e liberalo dai mostri.

- **Scavare:** muovendoti nella terra apri nuove gallerie (10 punti per ogni tratto nuovo); gli strati di terreno cambiano colore con la profondità
- **La pompa:** si spara lungo le gallerie; quando aggancia un nemico continua a premere per gonfiarlo finché scoppia. Se smetti di pompare, si sgonfia e riparte. Più in basso scoppia, più vale (da 200 a 500 punti)
- **Nemici:** Pooka (rosso con gli occhialoni) e Fygar, il drago verde che si ferma e sputa fuoco attraverso la terra; colpito di fianco vale il doppio. Ogni tanto diventano fantasmi e attraversano la terra per raggiungerti. L'ultimo nemico rimasto prova a scappare in superficie
- **Massi:** scava sotto un masso e dopo qualche istante cade: schiaccia i nemici (1.000 punti per uno, 2.500 per due e così via), ma anche te
- **Verdura bonus:** dopo due massi caduti appare al centro una verdura da raccogliere
- **Round:** ogni round ha più nemici e più draghi, e i nemici sono più veloci; vita extra a 10.000 punti e poi ogni 20.000
- **Difficoltà:** Facile (5 vite, nemici lenti), Normale (3 vite), Difficile (3 vite, nemici veloci, fantasmi frequenti); ogni difficoltà ha il suo record
- **Comandi:** frecce o `W` `A` `S` `D` per scavare e muoverti · `SPAZIO` pompa (premi più volte per gonfiare) · `P` pausa
- **Touch:** croce direzionale e tasto POMPA

Per giocare apri `games/scavatore/index.html` nel browser.

### 🍺 Saloon — `games/saloon/index.html`

Gioco del barista in stile *Tapper*: quattro banconi, clienti assetati che avanzano dalla porta e bibite alla spina da far scivolare verso di loro.

- **Servire:** alla spina riempi il boccale e lo lanci lungo il bancone. Il primo cliente assetato lo prende e viene spinto indietro; se esce dalla porta è servito (50 punti), altrimenti beve e torna avanti
- **Boccali vuoti:** chi ha finito di bere rilancia il boccale vuoto verso la spina: prendilo (100 punti) prima che cada dal bancone
- **Mance:** a volte un cliente lascia una moneta sul bancone: raccoglila camminando lungo il bancone (1500 punti) e arrivano le ballerine, che distraggono tutti i clienti per qualche secondo
- **Errori:** perdi una vita se un cliente arriva alla spina, se lanci una bibita che nessuno prende o se cade un boccale vuoto
- **Round:** ogni round ha più clienti, più veloci; ogni quattro round il locale cambia (saloon, stadio, locale rock, stazione spaziale)
- **Difficoltà:** Facile (5 vite, clienti lenti), Normale (3 vite), Difficile (3 vite, clienti veloci e numerosi); ogni difficoltà ha il suo record
- **Comandi:** `↑` `↓` cambia bancone · `←` `→` cammina lungo il bancone · `SPAZIO` riempi e lancia · `P` pausa
- **Touch:** croce a sinistra e tasto SERVI a destra

Per giocare apri `games/saloon/index.html` nel browser.

### ✈️ Incursione — `games/incursione/index.html`

Sparatutto a scorrimento orizzontale in stile *Scramble*: voli a bassa quota oltre le linee nemiche fino alla base segreta.

- **Armi:** il laser spara in avanti, le bombe cadono ad arco sui bersagli a terra (al massimo due in aria)
- **Carburante:** si consuma di continuo; colpisci i serbatoi FUEL per fare rifornimento (150 punti). Se si esaurisce, l'aereo perde quota e precipita
- **Sei settori:** Montagne (missili che decollano), Dischi volanti, Pioggia di meteore (indistruttibili: vanno schivati), Caverna, Labirinto (gallerie strette) e Base nemica. La barra in alto mostra a che punto sei
- **Bersagli:** missili 50 (80 se colpiti in volo), bersagli ? da 100 a 300, dischi volanti 100, base nemica 800 e missione compiuta. Se manchi la base, l'ultimo settore ricomincia
- **Vite:** toccare il terreno, un missile, un disco o una meteora costa una vita e si riparte dall'inizio del settore; vita extra a 10.000 punti e poi ogni 20.000
- **Missioni:** dopo la base si riparte con una nuova missione, più veloce e con un paesaggio diverso
- **Difficoltà:** Facile (5 vite, più carburante, meno missili), Normale (3 vite), Difficile (3 vite, più veloce, il carburante finisce in fretta); ogni difficoltà ha il suo record
- **Comandi:** frecce o `W` `A` `S` `D` per volare · `SPAZIO` o `Z` spara · `X` o `B` bomba · `P` pausa
- **Touch:** croce a sinistra, tasti BOMBA e FUOCO a destra

Per giocare apri `games/incursione/index.html` nel browser.

### 🟪 Conquista — `games/conquista/index.html`

Gioco di territorio in stile *Qix*: conquista il campo tracciando linee, mentre il Qix rimbalza nell'area libera.

- **Tracciare:** il segnalino corre lungo i bordi; tenendo premuto il tasto di tracciamento entri nell'area libera lasciando una linea. Quando la chiudi su un bordo, la zona senza Qix diventa tua
- **Veloce o lenta:** la linea veloce vale 100 punti per ogni 1% conquistato, quella lenta il doppio ma ti lascia esposto più a lungo
- **Pericoli:** il Qix ti distrugge se tocca la linea mentre la disegni; le scintille corrono lungo i bordi; se ti fermi a metà linea parte una miccia che la brucia fino a raggiungerti
- **Livelli:** conquista il 75% del campo per passare al livello successivo (1000 punti per ogni punto percentuale in più); più avanti arrivano un secondo Qix e più scintille, e i colori cambiano
- **Difficoltà:** Facile (5 vite, Qix lento), Normale (3 vite), Difficile (3 vite, Qix veloce, più scintille); ogni difficoltà ha il suo record
- **Comandi:** frecce per muoverti · tieni premuto `SPAZIO` per tracciare veloce, `X` per tracciare lento · `P` pausa
- **Touch:** croce a sinistra, tasti TRACCIA e LENTO a destra

Per giocare apri `games/conquista/index.html` nel browser.

### 🐧 Pinguino di Ghiaccio — `games/pinguino/index.html`

Labirinto di ghiaccio in stile *Pengo*: un pinguino contro le api delle nevi, a colpi di blocchi di ghiaccio.

- **Spingere:** un blocco con spazio libero davanti scivola finché non urta qualcosa e schiaccia le api sul suo cammino (400, 1600, 3200, 6400 punti in un colpo solo). Un blocco bloccato si frantuma (30 punti)
- **Uova:** alcune api dormono dentro uova nascoste nel ghiaccio (lampeggiano all'inizio del livello). Rompendo il blocco distruggi l'uovo (500 punti); ogni volta che un'ape muore ne nasce un'altra da un uovo
- **Il recinto:** spingendo il bordo elettrico stordisci le api che lo toccano; toccando un'ape stordita la elimini (100 punti)
- **Tre diamanti:** metti in fila i tre blocchi di diamante per 10.000 punti (5.000 se toccano il bordo) e stordire tutte le api
- **Api:** inseguono il pinguino e a volte mangiano il ghiaccio per aprirsi la strada; dopo un minuto diventano più veloci
- **Livelli:** finiscono quando tutte le api e le uova sono eliminate; più sei veloce, più bonus prendi (fino a 5.000 sotto i 20 secondi)
- **Difficoltà:** Facile (5 vite, api lente), Normale (3 vite), Difficile (3 vite, api veloci che rompono spesso il ghiaccio); ogni difficoltà ha il suo record
- **Comandi:** frecce o `W` `A` `S` `D` per muoverti · `SPAZIO` per spingere · `P` pausa
- **Touch:** croce a sinistra e tasto SPINGI a destra

Per giocare apri `games/pinguino/index.html` nel browser.

### 💣 Capitan Miccia — `games/capitan-miccia/index.html`

Piattaforme a salti in stile *Bomb Jack*: un supereroe col mantello deve raccogliere tutte le 24 bombe di ogni schermo.

- **Salti e planata:** tieni premuto per saltare altissimo; in aria premi di nuovo e tieni per planare lentamente
- **Miccia accesa:** una bomba alla volta ha la miccia accesa (200 punti invece di 100); prendendola si accende la successiva. Con almeno 20 micce accese nel round arriva un bonus da 10.000 a 50.000 punti
- **Nemici:** mummie che cadono sulle piattaforme e dopo un po' si trasformano in uccelli che ti inseguono in volo
- **Sfera P:** per 6 secondi trasforma i nemici in monete da 100, 200, 300… punti; la rara **sfera E** regala una vita
- **5 scenari:** Egitto, Grecia, Castello, Metropoli e Luna, ognuno con le sue piattaforme; i nemici accelerano a ogni round
- **Difficoltà:** Facile (5 vite, nemici lenti e meno numerosi), Normale, Difficile (nemici veloci e numerosi); record separati per ogni difficoltà
- **Comandi:** ← → per muoverti, SPAZIO/↑/Z per saltare, P per la pausa; su telefono pulsanti ◀ ▶ e SALTA

Per giocare apri `games/capitan-miccia/index.html` nel browser.

### 🍔 Mastro Panino — `games/mastro-panino/index.html`

Piattaforme e scale in stile *Burger Time*: un cuoco deve comporre quattro panini giganti facendo cadere gli ingredienti fino ai piatti.

- **Ingredienti:** cammina da un capo all'altro di pane, insalata, hamburger o fondo del panino per farlo cadere di un piano (50 punti). Se cade su un altro ingrediente, anche quello scende: a catena fino ai piatti
- **Nemici:** wurstel, uova e cetriolini ti inseguono per scale e piani. Schiacciali facendogli cadere addosso un ingrediente (500 punti) o falli salire su un ingrediente prima che cada: vengono portati giù (1.000, 2.000, 4.000…)
- **Pepe:** una spruzzata stordisce per 3 secondi i nemici davanti a te (100 punti), ma le dosi sono contate; ogni livello completato ne regala una
- **Tazzina di caffè:** compare a metà livello; prendila per un pepe in più e fino a 1.500 punti
- **3 cucine:** il Chiosco, la Tavola Calda e il Grand Hotel, con scale e piani diversi; i nemici aumentano a ogni livello
- **Difficoltà:** Facile (5 vite, 7 pepi, nemici lenti e meno numerosi), Normale, Difficile (nemici veloci e numerosi); record separati per ogni difficoltà
- **Comandi:** frecce o `W` `A` `S` `D` per camminare e salire le scale · `SPAZIO` o `Z` per il pepe · `P` pausa
- **Touch:** croce a sinistra e tasto PEPE a destra

Per giocare apri `games/mastro-panino/index.html` nel browser.

### 🐍 Serpentone — `games/serpentone/index.html`

Il classico *Snake* con otto labirinti: guida il serpente affamato senza sbattere contro i muri o morderti la coda.

- **Frutti:** mele, ciliegie, banane, uva e fragole; ognuno allunga il serpente di 3. Valgono 50 + 10 punti per livello, fino a 4 volte tanto se li mangi uno dopo l'altro in fretta
- **Stella d'oro:** compare ogni tanto per pochi secondi e vale 500 punti e più
- **La tana:** dopo 12 frutti si apre una tana; entrandoci passi al giardino successivo con un bonus di 1.000 × livello
- **8 giardini:** il Prato, i Quattro Sassi, il Passaggio, la Croce, le Colonne, le Stanze, la Spirale e il Labirinto. In alcuni i varchi nel bordo ti portano dall'altra parte dello schermo
- **Velocità:** il serpente accelera a ogni livello
- **Difficoltà:** Facile (5 vite, lento), Normale, Difficile (velocissimo); record separati per ogni difficoltà
- **Comandi:** frecce o `W` `A` `S` `D` per girare (si possono memorizzare due svolte di fila) · `P` pausa
- **Touch:** frecce sullo schermo oppure scorri il dito sul gioco

Per giocare apri `games/serpentone/index.html` nel browser.

### 🏢 Scalagrattacieli — `games/scalagrattacieli/index.html`

Arrampicata in stile *Crazy Climber*: scala a mani nude la facciata dei grattacieli fino all'elicottero che ti aspetta sul tetto.

- **Finestre:** puoi salire o spostarti solo verso una finestra aperta. Le tapparelle che scendono (rosse) avvisano che si sta chiudendo: se si chiude mentre la tieni scivoli giù di un piano, se si chiude mentre ci arrivi torni indietro
- **Pericoli:** gli inquilini arrabbiati lanciano vasi di fiori, le travi d'acciaio cadono dall'alto (un «!» rosso avvisa su quali colonne) e i piccioni sganciano i loro regalini
- **Palloncino:** ogni tanto ne sale uno accanto a te; afferralo per 1.000 punti e un passaggio di 5 piani
- **4 edifici:** il Palazzo degli Uffici (24 piani), l'Hotel al Tramonto (30), la Torre di Vetro (36) e il Grattacielo dei Record (42), sempre più stretti verso la cima
- **Punti:** 20 per ogni piano nuovo; in cima bonus di 1.000 × edificio più il bonus tempo che scende mentre sali
- **Difficoltà:** Facile (5 vite, poche finestre dispettose e pochi oggetti), Normale, Difficile; record separati per ogni difficoltà
- **Comandi:** tieni premuto ↑ o `W` per salire · ← → per spostarti di finestra · ↓ per scendere · `P` pausa
- **Touch:** ◀ ▶ a sinistra, ▲ ▼ a destra in orizzontale; croce sotto il gioco in verticale

Per giocare apri `games/scalagrattacieli/index.html` nel browser.

### 📰 Lo Strillone — `games/strillone/index.html`

Consegne in bici in stile *Paperboy*: ogni mattina pedali lungo Via dei Tigli e lanci il giornale verso le case a sinistra.

- **Abbonati:** le case colorate (con la bandierina rossa sulla cassetta) aspettano il giornale. Nella cassetta vale 250 punti, sullo zerbino 100
- **Disdette:** a fine giornata chi è rimasto senza giornale, o si ritrova un vetro rotto, disdice. Se nessuno disdice arriva un bonus di 3.000 punti e un nuovo abbonato; se non resta nessun abbonato è game over
- **Case grigie:** non sono abbonate; romperne i vetri vale 100 punti, rovesciare i bidoni 150
- **Pericoli:** idranti, buche, lavori in corso, auto parcheggiate e in arrivo, cani che ti rincorrono e skater che attraversano (un giornale ben tirato li ferma)
- **Giornali:** ne hai 10; raccogli i pacchi sulla strada per rifornirti
- **La settimana:** dal lunedì alla domenica e poi si ricomincia, con sempre più traffico
- **Difficoltà:** Facile (5 vite, strade tranquille), Normale, Difficile (traffico e cani ovunque); record separati per ogni difficoltà
- **Comandi:** ← → per sterzare · ↑ ↓ per accelerare e frenare · `SPAZIO` o `Z` per lanciare · `P` pausa
- **Touch:** croce a sinistra e tasto LANCIA a destra

Per giocare apri `games/strillone/index.html` nel browser.

### 🌀 Vortice — `games/vortice/index.html`

Sparatutto vettoriale in stile *Tempest*: la tua navicella ad artiglio gira sul bordo di un tunnel al neon e spara giù per le corsie.

- **Farfalle (rosse):** salgono cambiando corsia; arrivate in cima ti inseguono lungo il bordo e ti afferrano (150 punti)
- **Cisterne (viola):** colpite o arrivate in cima si dividono in due farfalle (100 punti)
- **Spinosi (verdi):** salgono lasciando una punta nella loro corsia e poi tornano giù (50 punti); le punte si accorciano sparandoci sopra
- **Colpi nemici:** salgono lungo la corsia; si possono abbattere
- **Superzapper:** uno per livello, distrugge tutti i nemici nel tunnel
- **Il tuffo:** quando il tunnel è vuoto ti tuffi nel successivo (bonus 500 × livello): cambia corsia per evitare le punte verdi!
- **8 tunnel:** Cerchio, Quadrato, Croce, V, Stella, Pianura, Triangolo e Onda, poi si ricomincia più veloci
- **Difficoltà:** Facile (5 vite, nemici lenti), Normale, Difficile; record separati per ogni difficoltà
- **Comandi:** ← → per girare sul bordo · `SPAZIO` o `Z` per sparare (tieni premuto) · `X` o ↓ superzapper · `P` pausa
- **Touch:** ⟲ ⟳ a sinistra, ZAP e FUOCO a destra

Per giocare apri `games/vortice/index.html` nel browser.

### 🚙 Pattuglia Lunare — `games/pattuglia-lunare/index.html`

Corsa e spari a scorrimento in stile *Moon Patrol*: guida il fuoristrada lunare lungo la strada dal punto A al punto Z.

- **Il cannone:** spara insieme in avanti (contro massi e carri armati) e verso l'alto (contro dischi volanti e bombe)
- **Ostacoli:** crateri piccoli e grandi e mine da saltare; massi da saltare o distruggere (quelli grandi vogliono due colpi); carri armati che sparano proiettili radenti
- **Dal cielo:** dischi volanti che sganciano bombe e bombardieri arancioni le cui bombe aprono nuovi crateri sulla strada
- **Velocità:** accelera o rallenta per saltare al momento giusto e schivare le bombe
- **Punti di controllo:** una lettera ogni tratto; se perdi una vita riparti dall'ultima. Ogni 5 lettere finisce una fase con bonus tempo
- **4 ambientazioni:** il Mare della Tranquillità, il Cratere Copernico, il Lato Oscuro e la Base Nemica, sempre più pericolose
- **Punti:** 50 per ogni salto di un ostacolo, 100 un masso (200 quello grande), 200 un disco volante, 300 un bombardiere, 500 un carro armato
- **Difficoltà:** Facile (5 vite, meno ostacoli e nemici), Normale, Difficile; record separati per ogni difficoltà
- **Comandi:** ← → per rallentare e accelerare · ↑ o `SPAZIO` per saltare · `Z` o `X` per sparare · `P` pausa
- **Touch:** ◀ ▶ a sinistra, FUOCO e SALTA a destra

Per giocare apri `games/pattuglia-lunare/index.html` nel browser.

### 🤖 Assalto Robotico — `games/assalto-robotico/index.html`

Sparatutto a due levette in stile *Robotron*: ti muovi in una direzione e spari in un'altra, nell'arena invasa dai robot.

- **Robot rossi:** marciano verso di te, sempre più veloci a ogni ondata (100 punti)
- **Giganti verdi:** indistruttibili; i colpi li respingono soltanto. Vagano per l'arena e schiacciano gli umani
- **Sfere:** fluttuano e generano droni che ti inseguono sparando scintille rimbalzanti (sfera 1.000, drone 150)
- **Ostacoli elettrici:** fermi ma letali al tocco; si possono distruggere (25)
- **La famiglia:** papà, mamma e bimbo vagano chiedendo aiuto; raggiungili per salvarli: 1.000, 2.000… fino a 5.000 punti ciascuno
- **Ondate:** finiscono quando restano solo i giganti e gli ostacoli; bonus 1.000 × ondata
- **Difficoltà:** Facile (5 vite, robot lenti e meno numerosi), Normale, Difficile; record separati per ogni difficoltà
- **Comandi:** `W` `A` `S` `D` per muoverti · frecce per sparare in 8 direzioni, oppure tieni premuto il mouse per mirare · `P` pausa
- **Touch:** levetta sinistra per muoverti, levetta destra per sparare in qualsiasi direzione

Per giocare apri `games/assalto-robotico/index.html` nel browser.

### 🥋 Torre del Kung Fu — `games/torre-kung-fu/index.html`

Picchiaduro a piani in stile *Kung-Fu Master*: sali la pagoda un piano alla volta, a pugni e calci, contro orde di scagnozzi.

- **Attacchi:** pugno (veloce) e calcio (più lungo); da accovacciato colpiscono in basso, in salto a mezz'aria
- **Afferratori (viola):** ti bloccano e ti tolgono energia; scuotili di dosso premendo più volte ◀ ▶ (100 punti)
- **Nani saltellanti (verdi):** piccoli e rapidi, si colpiscono solo da accovacciati (300)
- **Lanciatori di coltelli (rossi):** tengono le distanze e lanciano coltelli alti (abbassati) o bassi (salta); due colpi per abbatterli (500). I coltelli si possono anche respingere
- **I maestri:** in fondo a ogni piano un boss con la sua barra di energia: il Maestro del Bastone, il Lanciatore di Boomerang, il Gigante, il Mago delle Ombre e il Signore della Torre. Quando lampeggia sta per colpire: abbassati se il colpo è alto, salta se è basso (2.000 × piano)
- **Tempo ed energia:** 90 secondi per piano; il tempo e l'energia avanzati diventano bonus
- **Difficoltà:** Facile (5 vite, nemici lenti, colpi meno dolorosi), Normale, Difficile; record separati per ogni difficoltà
- **Comandi:** ← → per camminare · ↑ salta · ↓ abbassati · `Z` pugno · `X` calcio · `P` pausa
- **Touch:** croce a sinistra, PUGNO e CALCIO a destra

Per giocare apri `games/torre-kung-fu/index.html` nel browser.

### 🐉 Bolle di Drago — `games/bolle-di-drago/index.html`

Piattaforme e bolle in stile *Bubble Bobble*: un draghetto soffia bolle per catturare i mostri.

- **Bolle:** una bolla appena soffiata che colpisce un mostro lo intrappola; poi sale verso il soffitto. Toccala per farla scoppiare: il mostro diventa frutta da raccogliere
- **Catene:** le bolle che si toccano scoppiano insieme; ogni mostro della catena vale il doppio (1.000, 2.000, 4.000…) e dà frutta più preziosa, dalle ciliegie al diamante
- **Rimbalzi:** tieni premuto SALTA cadendo su una bolla vuota per rimbalzarci sopra e raggiungere i piani alti
- **Piattaforme:** si attraversano saltando dal basso; cadendo dal buco nel pavimento si rientra dall'alto
- **Mostri:** robottini a carica e fantasmi incappucciati che lanciano sassi. Se restano troppo nella bolla scappano, rossi e più veloci
- **Sbrigati:** se ci metti troppo i mostri si arrabbiano e poi arriva un fantasma invincibile
- **6 livelli** che poi ricominciano più difficili
- **Difficoltà:** Facile (5 vite, mostri lenti, bolle che tengono di più), Normale, Difficile; record separati per ogni difficoltà
- **Comandi:** ← → per camminare · ↑ o `SPAZIO` per saltare · `Z` o `X` per soffiare · `P` pausa
- **Touch:** ◀ ▶ a sinistra, BOLLA e SALTA a destra

Per giocare apri `games/bolle-di-drago/index.html` nel browser.

### 🏁 Rally delle Bandiere — `games/rally-bandiere/index.html`

Labirinto in auto in stile *Rally-X*: la tua auto blu corre in un grande labirinto che scorre, con un radar che mostra tutta la mappa.

- **Bandiere:** raccogline 10 per finire il round; valgono 100, 200, 300… una più dell'altra
- **Bandiere speciali:** la S (viola) raddoppia il valore delle successive, la L (verde) fa il pieno di carburante
- **Carburante:** scende col tempo; a secco l'auto va pianissimo. Quello avanzato a fine round vale 20 punti a goccia
- **Auto rosse:** ti inseguono lungo le strade; lascia una cortina di fumo e chi ci entra va in testacoda (il fumo consuma un po' di carburante)
- **Massi:** fermi sulla strada, da evitare
- **Radar:** sul pannello a destra, con le bandiere (gialle), gli inseguitori (rossi) e te (bianco)
- **4 paesaggi:** campagna, città, deserto e neve, con un labirinto nuovo a ogni round e sempre più inseguitori
- **Difficoltà:** Facile (5 vite, meno inseguitori, più carburante), Normale, Difficile; record separati per ogni difficoltà
- **Comandi:** frecce o `W` `A` `S` `D` per sterzare (l'auto va sempre avanti) · `SPAZIO` o `Z` per il fumo · `P` pausa
- **Touch:** levetta a sinistra (basta un colpetto verso la direzione: la svolta viene fatta al primo incrocio utile) e tasto FUMO a destra

Per giocare apri `games/rally-bandiere/index.html` nel browser.

### ⛏️ Cercatore d'Oro — `games/cercatore-d-oro/index.html`

Rompicapo d'azione in stile *Lode Runner*: raccogli tutto l'oro del livello fra mattoni, scale e corde, senza mai poter saltare.

- **Oro:** 250 punti a lingotto; quando li hai presi tutti compare la scala segreta che porta all'uscita in alto (1.500 punti a livello)
- **Scavare:** apri una buca nel mattone in basso a sinistra o a destra; la buca si richiude da sola dopo qualche secondo
- **Guardie:** ti inseguono su scale e corde e possono rubare l'oro; se cadono in una buca restano intrappolate (75 punti) e lasciano l'oro. Se la buca si richiude con loro dentro, rinascono in alto (altri 75 punti)
- **Corde:** ci si appende e ci si sposta di lato; premi giù per lasciarsi cadere
- **4 livelli** che poi ricominciano più veloci; vita extra a 20.000 punti e poi ogni 30.000
- **Difficoltà:** Facile (5 vite, guardie lente, buche aperte più a lungo), Normale, Difficile; record separati per ogni difficoltà
- **Comandi:** frecce o `W` `A` `S` `D` per muoversi · `Z`/`Q` scava a sinistra · `X`/`E` scava a destra · `P` pausa
- **Touch:** levetta a sinistra per muoversi e due tasti SCAVA (◀ e ▶) a destra

Per giocare apri `games/cercatore-d-oro/index.html` nel browser.

### ✈️ Pilota del Tempo — `games/pilota-del-tempo/index.html`

Duelli aerei in stile *Time Pilot*: il tuo jet resta al centro dello schermo e vira libero a 360° in un cielo senza confini, attraverso cinque epoche.

- **Epoche:** 1910 biplani, 1940 caccia a elica, 1970 elicotteri, 1983 jet supersonici, 2001 UFO nello spazio; poi si ricomincia, più veloci
- **Nemici:** ti inseguono virando e sparano; elicotteri e jet lanciano missili a ricerca (si possono abbattere, 150 punti), gli UFO sparano a ventaglio
- **Squadriglie:** gruppi di 5 aerei in formazione; abbatterli tutti vale 1.000 punti di bonus
- **Gigante dell'epoca:** abbatti abbastanza nemici (la barra in alto) e arriva il dirigibile, il bombardiere, l'elicottero da trasporto, il bombardiere strategico o la nave madre. Una freccia rossa sul bordo indica dove si trova; distruggilo per aprire il varco del tempo
- **Paracadutisti:** volaci sopra per salvarli (500, 1.000, 1.500… punti); la freccia verde li indica. Nel 2001 sono astronauti
- **Vite extra:** a 10.000 punti e poi ogni 40.000
- **Difficoltà:** Facile (5 vite, 28 nemici per epoca, spari lenti), Normale (40 nemici), Difficile (50 nemici, cieli affollati); record separati per ogni difficoltà
- **Comandi:** frecce o `W` `A` `S` `D` per virare, anche in diagonale · `SPAZIO` o `Z` tenuti premuti per sparare · `P` pausa
- **Touch:** levetta analogica a sinistra (spingi verso dove vuoi andare e l'aereo vira da solo) e tasto FUOCO a destra da tenere premuto

Per giocare apri `games/pilota-del-tempo/index.html` nel browser.

### 🐷 Porcellina Arciera — `games/porcellina-arciera/index.html`

Tiro con l'arco in stile *Pooyan*: mamma porcellina sale e scende nella cesta della carrucola e scocca frecce contro i lupi appesi ai palloncini.

- **Round pari, discesa:** i lupi saltano dalla rupe e scendono col palloncino. Se toccano terra si arrampicano sull'impalcatura e aspettano a un piano: se la cesta passa lì davanti, mordono
- **Round dispari, salita:** i lupi salgono dal bosco verso la rupe; quelli che arrivano in cima ti tirano sassi. Alla fine arriva il capobranco, con un pallone che regge 5 frecce (2.000 punti)
- **Frecce:** bucano solo i palloncini, sul lupo rimbalzano; al massimo due in volo
- **Sassi:** i lupi li lanciano a parabola verso la cesta; schivali o abbattili con una freccia (50 punti)
- **Bistecca:** ogni tanto compare in cima alle rotaie; sali a prenderla e il tiro successivo la lancia: ogni lupo che incontra precipita (200, 400, 800… punti)
- **Punti:** lupo in discesa 100, in salita 200; bonus a fine round (1.000 in più se non perdi vite); vita extra a 15.000 punti e poi ogni 30.000
- **Difficoltà:** Facile (5 vite, lupi lenti, pochi sassi), Normale, Difficile; record separati per ogni difficoltà
- **Comandi:** frecce su/giù o `W`/`S` per muovere la cesta · `SPAZIO` o `Z` per tirare (tenuto premuto tira di continuo) · `P` pausa
- **Touch:** levetta a sinistra (conta solo su e giù; più la spingi, più la cesta va veloce) e tasto TIRA a destra

Per giocare apri `games/porcellina-arciera/index.html` nel browser.

### 🐭 Villa dei Gatti — `games/villa-dei-gatti/index.html`

Piattaforme con trampolini in stile *Mappy*: il topo poliziotto deve recuperare la refurtiva nascosta nei cinque piani della villa dei gatti.

- **Trampolini:** si sale e si scende solo rimbalzando nei tre pozzi; mentre rimbalzi, tieni premuta una direzione per saltare giù al piano che stai attraversando. Al quarto rimbalzo di fila il trampolino si rompe (il colore passa da verde a blu, giallo e rosso)
- **Gatti:** sui trampolini non ti prendono, sui pavimenti sì. Ti inseguono piano per piano e saltano giù dove sei tu
- **Porte:** si aprono e chiudono col tasto PORTA; le porte chiuse fermano i gatti. Aprirla in faccia a un gatto lo stordisce (50 punti)
- **Porte blu:** aprendole parte un'onda che spazza via tutti i gatti del piano: 200, 400, 800… punti
- **Refurtiva:** radio 100, TV 200, computer 300, quadro 400, cassaforte 500; due oggetti uguali presi di fila valgono doppio. Raccoglili tutti per finire il round (bonus per round e tempo)
- **Sbrigati:** dopo un po' arriva un gatto in più e tutti corrono più veloci
- **Difficoltà:** Facile (5 vite, gatti lenti e meno numerosi), Normale, Difficile; record separati per ogni difficoltà
- **Comandi:** frecce ←→ o `A` `D` per correre e per saltare giù dal trampolino · `SPAZIO` o `Z` apre e chiude la porta · `P` pausa
- **Touch:** levetta a sinistra (conta solo destra e sinistra) e tasto PORTA a destra

Per giocare apri `games/villa-dei-gatti/index.html` nel browser.

### 🛸 Difensore Stellare — `games/difensore-stellare/index.html`

Sparatutto a scorrimento orizzontale in stile *Defender*: la tua astronave sorvola un pianeta che gira in tondo, e il radar in alto mostra tutto quello che succede.

- **Umanoidi:** dieci persone camminano sulla superficie. I rapitori verdi scendono, ne afferrano una e la portano in cielo: se arrivano in cima diventano mutanti velocissimi
- **Salvataggio:** abbatti il rapitore e l'umanoide cade: prendilo al volo (500 punti) e riportalo a terra (altri 500). Se cade da poco in alto si salva da solo (250), da troppo in alto no
- **Pianeta:** se muoiono tutti gli umanoidi il pianeta esplode e restano solo mutanti; ogni 5 ondate arrivano nuovi umanoidi e il pianeta torna com'era
- **Nemici:** rapitori e mutanti (150), bombardieri che lasciano mine (250), capsule che liberano uno sciame di cacciatori (1.000), e i velocissimi inseguitori se ci metti troppo
- **Bombe intelligenti:** distruggono tutto quello che è sullo schermo; ne hai 3 e ne guadagni una con ogni nave extra (a 10.000, 30.000, 60.000, 100.000 punti…)
- **Bonus d'ondata:** punti per ogni umanoide ancora vivo
- **Difficoltà:** Facile (5 navi, alieni lenti che sparano poco), Normale, Difficile; record separati per ogni difficoltà
- **Comandi:** frecce o `W` `A` `S` `D` per volare (spingi nell'altra direzione per girarti) · `SPAZIO` o `Z` per sparare · `B` o `X` per la bomba intelligente · `P` pausa
- **Touch:** levetta a sinistra per volare, tasti FUOCO (da tenere premuto) e BOMBA a destra

Per giocare apri `games/difensore-stellare/index.html` nel browser.

### 🕵️ Agente Segreto — `games/agente-segreto/index.html`

Azione in stile *Elevator Action*: la spia atterra sul tetto di un grattacielo nemico e deve scendere fino al garage, con la visuale che scorre piano per piano.

- **Documenti segreti:** stanno dietro le porte rosse (con la freccetta ▲). Fermati davanti e premi su per entrare (500 punti); servono tutti per poter scappare
- **Ascensori:** tre in fila, e uno in più dal secondo edificio. Quando sei dentro li guidi tu con su e giù; altrimenti vanno su e giù da soli. Un pozzo senza la cabina al tuo piano non si attraversa
- **Agenti:** escono dalle porte blu e sparano alto o basso: abbassati per i colpi alti, salta per quelli bassi. Colpiscili con la pistola (100) o con un calcio volante (150); se ti toccano a terra ti prendono. Anche loro si abbassano per schivare, ma un colpo sparato accovacciato li prende sempre
- **Fuga:** con tutti i documenti raggiungi l'auto nel garage in fondo all'edificio; bonus per l'edificio e per il tempo
- **Edifici:** sempre più alti (fino a 20 piani) e con più documenti; dopo un po' scatta «Sbrigati!» e gli agenti aumentano
- **Difficoltà:** Facile (5 vite, agenti lenti e pochi colpi), Normale, Difficile; record separati per ogni difficoltà
- **Comandi:** frecce: ←→ cammina · ↑ porta rossa o ascensore su · ↓ abbassati o ascensore giù · `SPAZIO` o `Z` spara · `X` salta · `P` pausa
- **Touch:** levetta a sinistra, tasti SALTA e SPARA a destra

Per giocare apri `games/agente-segreto/index.html` nel browser.

### 🎪 Clown del Circo — `games/clown-del-circo/index.html`

Acrobazie in stile *Circus Charlie*: il clown affronta tre numeri da 100 metri, uno dopo l'altro, poi si ricomincia più veloci.

- **Il leone e i cerchi di fuoco:** in groppa al leone, salta attraverso i cerchi che arrivano (100 punti; quello piccolo col sacchetto vale 500 ma il varco è stretto) e sopra i bracieri (200)
- **Il funambolo:** sulla fune, salta le scimmie che vengono incontro (100); quelle blu corrono il doppio (200)
- **Le palle giganti:** in equilibrio su una palla, salta sulla prossima che arriva rotolando prima che le due si scontrino (150 a salto)
- **Il salto** segue la direzione in cui stai andando: puoi anche fermarti o indietreggiare per aspettare il momento giusto
- **Bonus:** parte da 5.000 e scende col tempo; al podio lo incassi. Se arriva a zero perdi una vita
- **Traguardi:** i cartelli segnano i metri che mancano; se cadi riparti dall'ultimo quarto di percorso
- **Difficoltà:** Facile (5 vite, ostacoli più radi e più lenti), Normale, Difficile; record separati per ogni difficoltà
- **Comandi:** frecce ←→ o `A` `D` per avanzare e indietreggiare · `SPAZIO`, `Z` o ↑ per saltare · `P` pausa
- **Touch:** levetta a sinistra (conta solo destra e sinistra) e tasto SALTA a destra

Per giocare apri `games/clown-del-circo/index.html` nel browser.

### 🏃 Campioni d'Atletica — `games/campioni-atletica/index.html`

Gare a pulsanti in stile *Track & Field*: quattro prove allo stadio, una dopo l'altra, con la qualificazione da superare.

- **Correre:** premi i due tasti uno dopo l'altro (sinistro, destro, sinistro…): più sei rapido, più vai veloce. Premere due volte lo stesso tasto fa perdere velocità
- **100 metri:** aspetta lo sparo dopo «Pronti…»: partire prima è falsa partenza, alla terza sei squalificato. Il rivale in rosso corre sul filo della qualificazione
- **Salto in lungo e giavellotto:** prendi velocità, poi tieni premuto SALTA/LANCIA: l'angolo sale finché non rilasci (ideale 40–45°). Superare l'asse o la linea di lancio è nullo; 3 tentativi
- **110 ostacoli:** salta ogni ostacolo al momento giusto; se lo urti perdi metà della velocità
- **Qualificazione:** se la manchi perdi una vita e ripeti la gara. Dopo le quattro gare si ricomincia con misure più difficili
- **Punti:** in base al tempo o alla misura, più 500 per ogni qualificazione
- **Difficoltà:** Facile (5 vite, qualificazioni più facili), Normale, Difficile; record separati per ogni difficoltà
- **Comandi:** `Z` e `X` (oppure ← e →) alternati per correre · `SPAZIO` o ↑ per saltare e lanciare (tienilo premuto per l'angolo) · `P` pausa
- **Touch:** tasti SINISTRO e DESTRO per i due pollici, e il tasto giallo al centro per saltare e lanciare

Per giocare apri `games/campioni-atletica/index.html` nel browser.

### 🥊 Guantoni d'Oro — `games/guantoni-d-oro/index.html`

Pugilato in stile *Punch-Out!!*: vedi il ring alle spalle del tuo pugile e affronti cinque avversari, ognuno con il suo stile: Tonio Tartaruga, Gigi Gancio, Mister Montante, Zar Zorro e Il Colosso.

- **Leggere i colpi:** prima di colpire l'avversario carica il guantone, che si illumina. Bianco è un diretto (para o schiva), arancio un gancio (schiva dalla parte opposta al guantone; parando dimezzi il danno), rosso un montante (solo schivata di lato). Alcuni fanno finte
- **Colpire:** la guardia dell'avversario copre il volto o il corpo; tieni su per mirare al volto, altrimenti colpisci al corpo. I pugni sulla guardia stancano (cuori ♥): a zero resti senza fiato per un attimo
- **Contrattacco:** subito dopo una schivata l'avversario è scoperto: il primo colpo fa danni doppi e ti dà una ★. Con le stelle usi il **super montante**, che va sempre a segno
- **Atterramenti:** chi finisce al tappeto ha il conteggio fino a 10; tre atterramenti sono K.O. tecnico. Quando cadi tu, premi i pugni in fretta per rialzarti
- **Incontri:** 3 round da un minuto; se nessuno va K.O. si decide ai punti. Una sconfitta costa una vita e si rifà l'incontro; battuti tutti e cinque, il circuito ricomincia più duro
- **Difficoltà:** Facile (5 vite, avversari più lenti da leggere e meno potenti), Normale, Difficile; record separati per ogni difficoltà
- **Comandi:** ← → schiva · ↓ para · ↑ tienilo premuto per mirare al volto · `Z` e `X` pugni sinistro e destro · `SPAZIO` super · `P` pausa
- **Touch:** levetta a sinistra (◀▶ schiva, ▼ para, ▲ volto), tasti SINISTRO, DESTRO e ★ SUPER a destra

Per giocare apri `games/guantoni-d-oro/index.html` nel browser.

### 🛸 Sciame Galattico — `games/sciame-galattico/index.html`

Sparatutto a formazione in stile *Galaga*: api, farfalle e comandanti alieni entrano a spirale, si schierano e poi si tuffano sulla tua nave.

- **Formazione:** 40 alieni per livello. Api (50), farfalle (80) e comandanti verdi (due colpi, 150); abbattuti in picchiata valgono il doppio o più (comandante 400)
- **Entrate:** ogni livello ha un suo schema d'ingresso: gli alieni arrivano in fila dall'alto al centro, dai lati in basso, dagli angoli in alto, a metà schermo o con un'ampia virata, in combinazioni diverse (sei schemi per i livelli normali e tre per i bonus). Dopo il primo giro gli schemi tornano, a volte rovesciati da destra a sinistra
- **Picchiate:** gli alieni si staccano dallo schieramento con un mezzo giro e scendono su di te sparando; le farfalle zigzagano
- **Raggio traente:** un comandante può scendere e aprire un raggio: se ci finisci dentro la tua nave viene catturata (perdi una vita) e resta sopra di lui
- **Doppio caccia:** abbatti quel comandante mentre si tuffa e la nave prigioniera torna da te: voli con due caccia affiancati, spari il doppio (1.000 punti). Se lo colpisci mentre è in formazione, la nave è persa. Un colpo nemico fa perdere solo uno dei due caccia
- **Livelli bonus:** al livello 3 e poi ogni 4, quaranta alieni sfilano senza sparare: 100 punti a colpo e 10.000 se li prendi tutti
- **Navi extra:** a 20.000 e 70.000 punti, poi ogni 70.000; a fine partita vedi la precisione di tiro
- **Difficoltà:** Facile (5 navi, tuffi lenti e pochi colpi), Normale, Difficile; record separati per ogni difficoltà
- **Comandi:** frecce ←→ o `A` `D` per muoverti · `SPAZIO` o `Z` per sparare · `P` pausa
- **Touch:** levetta a sinistra (conta solo destra e sinistra) e tasto FUOCO a destra, da tenere premuto

Per giocare apri `games/sciame-galattico/index.html` nel browser.

### 🦎 Mostro in Città — `games/mostro-in-citta/index.html`

Distruzione in stile *Rampage*: sei Lucertolone, una lucertola alta come un palazzo, e ogni giorno devi radere al suolo i grattacieli della città.

- **Arrampicarsi:** davanti a una facciata premi su per aggrapparti; poi ti muovi in tutte le direzioni sulla facciata, sali fino al tetto o salti giù
- **Pugni:** ogni finestra si crepa al primo pugno e si sfonda al secondo (10 e 50 punti). Con abbastanza danni, o con tutto il piano terra sfondato, il palazzo crolla (100 punti per piano); se ci sei sopra cadi giù
- **Finestre:** soldati che sparano (200 punti se li mangi con un pugno), cittadini che chiedono aiuto e cibo: tutti ti ridanno energia
- **Esercito:** carri armati che sparano proiettili a parabola (a pugni o saltandoci sopra, 500) ed elicotteri che sparano da lontano e poi si avvicinano all'altezza del tuo pugno: è quello il momento di colpirli (due pugni, 500)
- **Energia:** la barra in alto; a zero il mostro si rimpicciolisce e perdi una vita. Finita la città ricevi un bonus e ne recuperi un po'
- **Giorni:** città con più palazzi, più alti, e un esercito sempre più numeroso
- **Difficoltà:** Facile (5 vite, militari meno numerosi e meno dannosi), Normale, Difficile; record separati per ogni difficoltà
- **Comandi:** frecce per camminare e arrampicarti (un tocco dalla parte opposta ti gira sul posto) · `Z` pugno · `X` o `SPAZIO` salto · `P` pausa
- **Touch:** levetta a sinistra (anche in diagonale sulla facciata), tasti SALTA e PUGNO a destra

Per giocare apri `games/mostro-in-citta/index.html` nel browser.

### ⚡ Labirinto Elettrico — `games/labirinto-elettrico/index.html`

Sparatutto nel labirinto in stile *Berzerk*: sei un intruso nella base dei robot e attraversi una stanza dopo l'altra.

- **Muri elettrificati:** ogni stanza è un labirinto di muri blu che fulminano al contatto. Si esce da una delle porte aperte; quella da cui sei entrato si chiude alle tue spalle
- **Robot:** 50 punti ciascuno. Sparano quando sono allineati con te (in orizzontale, in verticale o in diagonale) e hanno la visuale libera. Di solito aggirano i muri, ma ogni tanto qualcuno distratto ci finisce contro; muoiono anche scontrandosi tra loro o colpiti dai compagni. Ogni due stanze cambiano colore: i gialli non sparano, poi diventano più veloci, sparano di più e imparano a evitare i muri. Ogni tanto ti gridano qualcosa
- **Bonus:** se li abbatti tutti prima di uscire, 10 punti per ogni robot della stanza
- **Faccina:** se resti troppo in una stanza entra dalla porta un sorriso giallo che rimbalza verso di te attraversando i muri. Non si può abbattere: devi scappare
- **Sparare:** tieni premuto il fuoco: resti fermo e spari nella direzione in cui punti (8 direzioni)
- **Vite extra:** a 5.000 punti e poi ogni 10.000
- **Difficoltà:** Facile (5 vite, robot lenti, Faccina arriva più tardi), Normale, Difficile; record separati per ogni difficoltà
- **Comandi:** frecce o `W` `A` `S` `D` per muoverti, anche in diagonale · tieni premuto `SPAZIO` o `Z` e scegli la direzione con le frecce per sparare · `P` pausa
- **Touch:** levetta a 8 direzioni a sinistra e tasto FUOCO a destra (tenendolo premuto resti fermo e spari dove punta la levetta)

Per giocare apri `games/labirinto-elettrico/index.html` nel browser.

### ✈️ Asso dei Cieli — `games/asso-dei-cieli/index.html`

Sparatutto aereo a scorrimento verticale in stile *1942*: decolli dalla portaerei e voli sopra l'oceano, una missione dopo l'altra.

- **Nemici:** caccia verdi (50) che arrivano in colonna, di lato o fanno inversione a U; caccia grigi (80) che sbucano da dietro, annunciati da un «!» in basso; bombardieri (7 colpi, 500) che si fermano e sparano a ventaglio
- **Squadriglia rossa:** cinque caccia rossi (100 l'uno) che fanno un giro della morte; se li abbatti tutti lasciano un POW
- **POW:** P fuoco quadruplo · G due gregari ai lati (ognuno regge un colpo) · L un giro extra · B bomba che abbatte tutto lo schermo · ★ 1.000 punti. Ogni POW vale anche 500 punti
- **Giro della morte:** per un istante sei intoccabile; ne hai 3 per missione (4 a Facile)
- **Fortezza volante:** a fine missione arriva il bombardiere gigante (5.000). Se non lo abbatti in tempo scappa
- **Atterraggio:** si torna sulla portaerei, con un bonus in base alla percentuale di aerei abbattuti (10.000 se li prendi tutti)
- **Aerei extra:** a 20.000 punti e poi ogni 80.000
- **Difficoltà:** Facile (5 aerei, nemici lenti che sparano poco), Normale, Difficile; record separati per ogni difficoltà
- **Comandi:** frecce o `W` `A` `S` `D` per volare · tieni premuto `SPAZIO` o `Z` per sparare · `X` o `SHIFT` giro della morte · `P` pausa
- **Touch:** levetta analogica a sinistra, tasti GIRO e FUOCO a destra (tieni premuto FUOCO per la raffica)

Per giocare apri `games/asso-dei-cieli/index.html` nel browser.

### 🚗 Caccia su Strada — `games/caccia-su-strada/index.html`

Inseguimento armato a scorrimento verticale in stile *Spy Hunter*: sei un agente al volante di un'auto con la mitragliatrice, su una strada che non finisce mai.

- **La strada:** curve, restringimenti, ponti sul fiume e tratti con lo spartitraffico in mezzo. Se esci dall'asfalto o finisci sullo spartitraffico perdi l'auto
- **Nemici:** tagliagomme (150), che ti affianca e, quando le lame lampeggiano, ti viene addosso; limousine (200, 3 colpi) con il pistolero che si sporge e spara di lato; corazzata (300), che ti sperona e su cui i proiettili rimbalzano: va spinta fuori strada; elicottero (500), che sgancia bombe dove stai per arrivare e si abbatte solo con i missili
- **Auto civili:** non colpirle, costano 250 punti
- **Furgone armi:** infilati nel suo retro per caricare olio (chi ti segue sbanda), fumo (chi ti segue non vede) o missili. Se c'è l'elicottero, carichi i missili
- **Auto di riserva:** all'inizio le auto perse non contano (90 secondi a Facile, 60 a Normale, 40 a Difficile); poi hai le tue auto, e ne guadagni una ogni 10.000 punti
- **Punti:** anche per la strada percorsa
- **Difficoltà:** Facile (4 auto, nemici più lenti, le lame lampeggiano più a lungo), Normale, Difficile (strade più strette, più nemici insieme); record separati per ogni difficoltà
- **Comandi:** `←` `→` per sterzare, `↑` accelera, `↓` frena (anche `W` `A` `S` `D`) · tieni premuto `SPAZIO` o `Z` per sparare · `X` o `SHIFT` arma speciale · `P` pausa
- **Touch:** levetta analogica a sinistra (di lato sterzi, in su acceleri, in giù freni), tasti ARMA e FUOCO a destra

Per giocare apri `games/caccia-su-strada/index.html` nel browser.

### 🗝️ Cripta degli Eroi — `games/cripta-degli-eroi/index.html`

Avventura nei sotterranei in stile *Gauntlet*: scendi livello dopo livello in una cripta sempre nuova, a caccia dell'uscita.

- **Eroi:** Guerriero (colpi potenti, corazza robusta), Valchiria (lo scudo para metà dei colpi), Mago (la magia più forte), Elfo (velocissimo, frecce a raffica)
- **Generatori:** mucchi d'ossa che sfornano mostri finché non li distruggi (100 punti per grado; i più forti richiedono più colpi e scendono di grado quando li colpisci)
- **Mostri:** fantasmi che si scagliano su di te, orchi che ti bastonano, demoni che sputano fuoco (dal livello 2), stregoni che svaniscono (dal livello 3). Più alto il grado, più sono forti
- **La vita cala col tempo:** mangia il cibo (+150) e non sparargli, altrimenti lo distruggi! Anche le pozioni si rompono se le colpisci
- **Chiavi e porte:** ogni chiave apre una porta; ce n'è sempre una in più del necessario
- **Pozioni:** usale per spazzare via tutti i mostri in vista e danneggiare i generatori
- **La Morte:** dal livello 4 si aggira nella cripta, attraversa i muri e ti succhia la vita. Solo una pozione la sconfigge (1.000 punti)
- **Difficoltà:** Facile (vita 1.500, mostri più deboli, una pozione iniziale), Normale (vita 1.000), Difficile (vita 800); record separati per ogni difficoltà
- **Comandi:** frecce o `W` `A` `S` `D` per muoverti, anche in diagonale · tieni premuto `SPAZIO` o `Z` per fermarti e sparare nella direzione in cui punti · `X` o `SHIFT` pozione · `P` pausa
- **Touch:** levetta a 8 direzioni a sinistra, tasti MAGIA e FUOCO a destra (tenendo FUOCO resti fermo e spari dove punta la levetta)

Per giocare apri `games/cripta-degli-eroi/index.html` nel browser.

### 🌴 Esploratore della Giungla — `games/esploratore-giungla/index.html`

Avventura a schermate in stile *Pitfall!*: 12 tesori nascosti in una giungla di 40 schermate che gira in tondo, e un tempo limite.

- **Liane:** sopra stagni e pozze di catrame si passa solo dondolando. Salta per aggrapparti, salta di nuovo (o giù) per lasciarla quando sei dall'altra parte
- **Coccodrilli:** salta sulle loro teste quando hanno la bocca chiusa; se la aprono mentre ci sei sopra, ti mangiano
- **Sabbie mobili:** si aprono e si chiudono; attraversa quando sono chiuse
- **Tronchi:** rotolano o stanno fermi; non uccidono, ma ogni botta costa 100 punti
- **Fuoco e serpenti:** vanno saltati
- **Tunnel:** scendi dai buchi con la scala. Sotto ogni schermata ne vale tre in superficie, ma ci sono scorpioni da saltare e muri di mattoni che sbarrano la strada
- **Tesori:** sacco di monete 2.000, lingotto d'argento 3.000, lingotto d'oro 4.000, anello di diamanti 5.000. Si parte da 2.000 punti; trovarli tutti vale 10 punti per ogni secondo rimasto
- **Difficoltà:** Facile (8 minuti, 5 vite, tutto più lento), Normale (6 minuti), Difficile (5 minuti e mezzo, tutto più veloce); record separati per ogni difficoltà
- **Comandi:** `←` `→` per correre · `↑` `↓` per le scale e per lasciare la liana · `SPAZIO` per saltare · `P` pausa
- **Touch:** levetta a sinistra, tasto SALTA a destra

Per giocare apri `games/esploratore-giungla/index.html` nel browser.

### 🏁 Circuito Mini — `games/circuito-mini/index.html`

Corse di macchinine viste dall'alto in stile *Super Sprint*: quattro auto su una pista che sta tutta in uno schermo, tre giri per gara.

- **Circuiti:** L'Ovale, La Chicane, Il Serpente e I Tornanti, uno dopo l'altro; poi si ricomincia, con avversari sempre più veloci
- **Per continuare:** devi arrivare almeno 3° (Facile), 2° (Normale) o 1° (Difficile)
- **Arrivo:** 1° 1.500 · 2° 900 · 3° 500 · 4° 200 punti
- **Chiavi inglesi:** 100 punti ciascuna; ogni tre, fra una gara e l'altra scegli un potenziamento: velocità, accelerazione o aderenza (fino a 5 per tipo)
- **Pista:** l'erba ti rallenta molto; dalla seconda gara compaiono l'olio, che ti fa sbandare, e le pozzanghere, che ti frenano. Le auto si urtano e si spingono
- **Difficoltà:** Facile, Normale, Difficile; record separati per ogni difficoltà
- **Comandi:** `←` `→` sterzo · `↑` o `SPAZIO` acceleratore · `↓` freno (da fermo, retromarcia) · `P` pausa
- **Touch:** punta la levetta nella direzione in cui vuoi andare, più la spingi più acceleri; tasto FRENO a destra

Per giocare apri `games/circuito-mini/index.html` nel browser.

### 👑 Quattro Re — `games/quattro-re/index.html`

Battaglia di castelli in stile *Warlords*: quattro castelli agli angoli, ognuno con un re dentro le mura e uno scudo che corre lungo un arco.

- **Il tuo castello:** quello blu in basso a sinistra. Muovi lo scudo per respingere le palle di fuoco prima che sgretolino le tue mura e colpiscano il re
- **Prendi:** tieni premuto per bloccare la palla sullo scudo, lascia per lanciarla nella direzione in cui guarda lo scudo
- **Palle di fuoco:** accelerano durante il round e ogni 25 secondi ne arriva un'altra, fino a tre
- **Round:** l'ultimo re rimasto vince. Se cade il tuo, perdi una vita. Round dopo round gli avversari diventano più bravi
- **Punti:** mattone nemico 10 (se la palla l'hai lanciata tu) · re nemico 500 · round vinto 1.000 più 5 per ogni tuo mattone rimasto
- **Difficoltà:** Facile (3 vite, avversari distratti, palla lenta), Normale (2 vite), Difficile (1 vita, palla veloce); record separati per ogni difficoltà
- **Comandi:** `↑` `←` e `↓` `→` per spostare lo scudo lungo l'arco · tieni premuto `SPAZIO` per bloccare la palla · `P` pausa
- **Touch:** punta la levetta dove vuoi lo scudo (in su o a destra), tasto PRENDI a destra

Per giocare apri `games/quattro-re/index.html` nel browser.

### 🔭 Periscopio — `games/periscopio/index.html`

Battaglia navale a tempo in stile *Sea Wolf*: dal periscopio del tuo sottomarino vedi passare le navi nemiche su tre distanze diverse.

- **Siluri:** il siluro ci mette tempo ad arrivare (e rallenta verso l'orizzonte), quindi devi anticipare il bersaglio. Hai cinque tubi che si ricaricano da soli
- **Navi:** mercantile 100, petroliera 150, cacciatorpediniere 300, motosilurante 500 (velocissima). Valgono ×1,5 a metà strada e ×2 all'orizzonte
- **Colpi di fila:** +50 per ogni nave affondata consecutivamente (fino a +500); un siluro a vuoto azzera la serie
- **Nave ospedale:** bianca con la croce rossa, non colpirla: −500
- **Mine:** galleggiano vicino a te e fermano i siluri
- **Tempo extra:** 20 secondi quando raggiungi 2.500 (Facile), 3.000 (Normale) o 4.000 punti (Difficile)
- **Difficoltà:** Facile (2 minuti, navi lente), Normale (90 secondi), Difficile (75 secondi, navi veloci, più mine e navi ospedale); record separati per ogni difficoltà
- **Comandi:** `←` `→` o `A` `D` per girare il periscopio · `SPAZIO` o `Z` per lanciare · `P` pausa
- **Touch:** levetta a destra e sinistra per il periscopio, tasto FUOCO a destra

Per giocare apri `games/periscopio/index.html` nel browser.

### 🦘 Mamma Canguro — `games/mamma-canguro/index.html`

Piattaforme e pugni in stile *Kangaroo*: le scimmie hanno portato il tuo piccolo in cima all'albero e tu devi salire piano dopo piano per salvarlo.

- **Mele:** le scimmie scendono dagli alberi ai lati e lanciano mele alte (abbassati) o basse (saltale). Puoi anche prenderle a pugni: quelle alte stando in piedi, quelle basse da abbassata
- **Scimmione:** dal secondo livello lascia cadere mele dall'alto; dove stanno per cadere lampeggia un segnale rosso
- **Scimmie a piedi:** dal terzo livello alcune scendono sul piano e vengono verso di te: un pugno e via
- **Frutta:** appesa sopra ogni piano, si prende saltando (mela 100, fragola 200, banana 300, uva 400 secondo il livello)
- **Campanella:** in cima; salta e dalle un pugno per far ricomparire la frutta
- **Bonus:** parte da 3.000 e cala col tempo; salvando il piccolo lo incassi, se arriva a zero perdi una vita
- **Punti:** mela colpita 100 · scimmia 200 · vita extra ogni 20.000
- **Difficoltà:** Facile (5 vite, scimmie lente), Normale (3 vite), Difficile (3 vite, scimmie scatenate); record separati per ogni difficoltà
- **Comandi:** `←` `→` per camminare · `↑` `↓` scale · `↓` abbassati · `SPAZIO` salta · `Z` o `X` pugno · `P` pausa
- **Touch:** levetta a sinistra, tasti SALTA e PUGNO a destra

Per giocare apri `games/mamma-canguro/index.html` nel browser.

### 🔮 Biglia Pazza — `games/biglia-pazza/index.html`

Percorsi con la biglia in stile *Marble Madness*: porta la biglia fino al traguardo a scacchi lungo piste sospese nel vuoto.

- **Inerzia:** la biglia accelera e frena piano; se esce dal pavimento cade e riparte dall'ultimo punto sicuro, ma il tempo continua a correre
- **Percorsi:** Pista di Prova, I Ponti, Il Ghiacciaio, La Fossa e Follia, poi si ricomincia con meno tempo
- **Ostacoli:** ponti stretti, pendenze (le frecce) che ti spingono verso il bordo, ghiaccio dove non si frena, blocchi rialzati su cui rimbalzi
- **Nemici:** le biglie nere ti vengono addosso e ti spingono (se cadono loro, 500 punti); i vermi acidi, se li tocchi, ti sciolgono
- **Tempo:** ogni percorso aggiunge secondi, e quelli che avanzi passano al percorso dopo. Quando finisce il tempo, la partita è finita
- **Punti:** 10 per ogni fila di strada nuova · traguardo 1.000 più 20 per ogni secondo rimasto
- **Difficoltà:** Facile (più tempo, nemici lenti, pendenze dolci), Normale, Difficile (meno tempo, nemici svelti, pendenze ripide); record separati per ogni difficoltà
- **Comandi:** frecce o `W` `A` `S` `D` per spingere la biglia · `P` pausa
- **Touch:** una levetta analogica: più la spingi, più la biglia accelera in quella direzione

Per giocare apri `games/biglia-pazza/index.html` nel browser.

### 🚁 Elisoccorso — `games/elisoccorso/index.html`

Salvataggio in elicottero in stile *Choplifter*: vola oltre il confine, libera i prigionieri e riportali alla base.

- **Missione:** colpisci le baracche (con un missile volando bassi o con una bomba) per aprirle; i prigionieri escono e ti fanno segno. Atterra vicino a loro e corrono a bordo, fino a 16 alla volta. Riportali alla base e atterra sulla piazzola: scendono ed entrano nell'hangar. La missione finisce quando non resta più nessuno da salvare
- **Attenzione ai prigionieri:** atterrare sopra qualcuno lo schiaccia (si scansano se scendi piano), le tue bombe li colpiscono e i colpi dei carri che finiscono a terra pure. Se l'elicottero viene abbattuto, chi è a bordo è perso
- **Nemici:** carri armati (100) che sparano a parabola, da colpire con le bombe o con i missili volando rasoterra; caccia (250) annunciati da un avviso lampeggiante sul bordo dello schermo, che sparano e sganciano bombe se sei vicino a terra, da abbattere con i missili alla loro quota; dalla terza missione mine volanti (200) che ti inseguono, da colpire con missili o bombe
- **Punti:** 200 per ogni prigioniero salvato · a fine missione 50 in più per ciascuno e 3.000 se li hai salvati tutti · un elicottero extra ogni 25.000 punti
- **Missioni:** ogni missione ha più baracche e prigionieri, più carri e più caccia; la mappa in alto mostra base, baracche, prigionieri e nemici
- **Difficoltà:** Facile (4 elicotteri da 4 colpi, nemici lenti e imprecisi), Normale (3 da 3), Difficile (3 da 2, fuoco fitto e caccia frequenti); record separati per ogni difficoltà
- **Comandi:** frecce o `W` `A` `S` `D` per volare (giù per atterrare, su per decollare) · `Spazio` o `J` missile (tieni premuto per sparare di continuo) · `B` o `K` bomba · `P` pausa
- **Touch:** levetta analogica per volare, pulsanti MISSILE (tieni premuto) e BOMBA

Per giocare apri `games/elisoccorso/index.html` nel browser.

### 🛡️ Zona di Battaglia — `games/zona-di-battaglia/index.html`

Battaglia di carri armati in prima persona in stile *Battlezone*: grafica vettoriale verde, radar e una pianura sconfinata piena di ostacoli.

- **Visuale:** sei nella torretta del carro. All'orizzonte montagne e un vulcano in eruzione; in alto il radar mostra i nemici entro 100 metri, e una scritta ti dice se il nemico più vicino è a sinistra, a destra o alle spalle
- **Il colpo:** un proiettile alla volta, dritto davanti a te; il mirino diventa rosso quando un bersaglio è sulla traiettoria
- **Riparo:** piramidi e cubi fermano i proiettili, i tuoi e quelli nemici, e bloccano il carro. I nemici li aggirano e cercano una linea di tiro libera prima di sparare
- **Nemici:** carro armato (1.000), che prima di sparare si ferma e si allinea con te; supercarro (3.000, dalla terza ondata), più veloce e con colpi più rapidi; missile a ricerca (2.000, dalla seconda ondata), che arriva a zig-zag scavalcando gli ostacoli; disco volante (5.000), innocuo e di passaggio
- **Ondate:** ogni ondata chiede di distruggere più nemici (4, poi 6, 8…) e ne mette in campo di più insieme; bonus di 1.000 per il numero dell'ondata · un carro extra ogni 30.000 punti (50.000 a Difficile)
- **Difficoltà:** Facile (5 carri, nemici lenti a mirare e colpi lenti), Normale (3 carri), Difficile (3 carri, fuoco più rapido e missili più frequenti); record separati per ogni difficoltà
- **Comandi:** `↑` `↓` o `W` `S` per avanzare e retrocedere · `←` `→` o `A` `D` per girare · `Spazio` fuoco · `P` pausa
- **Touch:** una levetta analogica (su e giù per muoverti, sinistra e destra per girare) e il pulsante FUOCO

Per giocare apri `games/zona-di-battaglia/index.html` nel browser.

### 🎳 Bowling Strike — `games/bowling-strike/index.html`

Bowling in stile sala giochi: una pista al neon vista da dietro il lanciatore, con la telecamera che segue la boccia fino ai birilli.

- **Il tiro, in tre tocchi:** sposta il lanciatore a destra o a sinistra e premi TIRA; la freccia della mira oscilla, fermala; poi sale e scende la barra della potenza e, intanto, con la levetta dai effetto. Premi TIRA per lanciare
- **Pista vera:** misure reali di pista, boccia e birilli. L'olio copre i primi due terzi della pista: l'effetto fa curvare la boccia soprattutto verso la fine, dove l'olio non c'è più
- **Birilli:** cadono a catena, si spingono tra loro, rimbalzano sulle pareti laterali e finiscono nella buca. Al momento dell'impatto il gioco rallenta per farti vedere lo scontro. Il riquadro in alto a destra mostra quali sono ancora in piedi
- **La tasca:** colpire in pieno il birillo 1 lascia spesso uno split; gli strike nascono entrando tra l'1 e il 3 (o tra l'1 e il 2), meglio se con un po' d'effetto verso il centro
- **Regole:** 10 frame, due tiri per frame; nel decimo un tiro in più se fai strike o spare. Strike vale 10 più i due tiri seguenti, spare 10 più il tiro seguente; partita perfetta 300. Il tabellone segna X, / e -, e il gioco annuncia strike, spare, split, doppio e tacchino
- **Difficoltà:** Facile (mira e potenza lente, traiettoria disegnata fino ai birilli), Normale (solo il primo tratto della traiettoria), Difficile (mira e potenza veloci, nessuna traiettoria); record separati per ogni difficoltà
- **Comandi:** `←` `→` per spostarti e poi per l'effetto · `Spazio` o `Invio` per fermare mira e potenza e lanciare · `P` pausa
- **Touch:** levetta a sinistra e a destra, pulsante TIRA

Per giocare apri `games/bowling-strike/index.html` nel browser.

### 💎 Colonne di Gemme — `games/colonne-di-gemme/index.html`

Rompicapo in stile *Columns*: nel pozzo di un tempio antico scendono colonne di tre gemme da mettere in fila.

- **Le gemme:** rubino, smeraldo, zaffiro, topazio, ametista e corniola, ognuna con una forma diversa (quadrato, esagono, cerchio, triangolo, rombo, ottagono) per riconoscerle anche senza badare al colore
- **Come si gioca:** sposta la colonna, fai scorrere l'ordine delle sue tre gemme e falla scendere. Tre o più gemme uguali in fila, in orizzontale, in verticale o in diagonale, spariscono; quelle sopra ricadono e, se formano altre file, è una catena
- **Colonna magica:** ogni tanto (più spesso quando il pozzo è quasi pieno) scende una colonna che brilla di tutti i colori: dove atterra fa sparire tutte le gemme del colore che tocca
- **Punti:** 10 per gemma × numero della catena × livello, più un premio per le file di quattro o più · 1 punto per riga scesa più in fretta, 2 per riga con la caduta immediata
- **Livelli:** ogni 35 gemme eliminate si sale di livello e la colonna cade più veloce. La partita finisce quando non c'è più spazio dove entrano le colonne; il pozzo si arrossa quando le gemme arrivano in cima
- **Difficoltà:** Facile (5 tipi di gemme, caduta lenta, un'ombra mostra dove atterrerà la colonna), Normale (6 tipi), Difficile (6 tipi, caduta veloce che accelera presto); record separati per ogni difficoltà
- **Comandi:** `←` `→` sposta · `↓` scendi più in fretta · `↑` o `X` cambia l'ordine · `Spazio` caduta immediata · `P` pausa
- **Touch:** levetta (sinistra e destra per spostare, giù per scendere, una spinta decisa in su per la caduta immediata) e i pulsanti CAMBIA e GIÙ

Per giocare apri `games/colonne-di-gemme/index.html` nel browser.

### 🤠 Banca del West — `games/banca-del-west/index.html`

Gioco di riflessi in stile *Bank Panic*: sei lo sceriffo al bancone di una banca con dodici porte disposte in cerchio, e ne vedi tre alla volta.

- **Chi entra:** i clienti (una signora, un signore col cilindro, un minatore, un cowboy) posano il loro sacco d'oro e la porta riceve il suo $ (50); i banditi, col fazzoletto rosso, portano la mano alla fondina ed estraggono: devi sparare prima tu (100, 200 o 300, e 500 se sei fulmineo). Le dita che fremono sulla fondina avvisano che sta per estrarre
- **Attenzione:** mai sparare a un cliente. Dal secondo giorno alcuni clienti hanno un'ombra alle spalle: è un bandito che lo spinge da parte e prende il suo posto. Il ragazzino porta una pila di cappelli: falli saltare uno a uno (100 l'uno), ma non colpire lui
- **Dinamite:** ogni tanto qualcuno la piazza su una porta, di solito una che non stai guardando. La barra in alto mostra dove e quanto manca: raggiungila e colpiscila tre volte (200) prima che esploda
- **La giornata:** finisce quando tutte e dodici le porte hanno ricevuto un deposito, con un bonus per il tempo rimasto. Se il tempo finisce, perdi una vita. Ogni giorno i banditi sono più rapidi
- **Si perde una vita** se un bandito spara per primo, se colpisci un cliente o il ragazzino, se la dinamite esplode o se finisce il tempo; una vita extra ogni 30.000 punti
- **Difficoltà:** Facile (5 vite, banditi lenti a estrarre, dinamite con la miccia lunga, più tempo), Normale (3 vite), Difficile (3 vite, banditi fulminei, più dinamite, meno tempo); record separati per ogni difficoltà
- **Comandi:** `←` `→` per girare nella sala · `1` `2` `3` o `J` `K` `L` per sparare alla porta di sinistra, di centro e di destra · anche un clic sulla porta · `P` pausa
- **Touch:** la levetta fa girare la sala; tocca direttamente la porta per sparare (con il telefono in verticale ci sono anche i pulsanti ◀ ● ▶)

Per giocare apri `games/banca-del-west/index.html` nel browser.

### 🏰 Castelli e Cannoni — `games/castelli-e-cannoni/index.html`

Strategia e azione in stile *Rampart*: difendi i tuoi castelli sulla costa dalle navi che arrivano dal mare.

- **Tre fasi per turno:** in **battaglia** muovi il mirino e spari con i cannoni alle navi, mentre loro bombardano le tue mura e i tuoi cannoni; in **riparazione**, a tempo, piazzi pezzi di muro di forme diverse (il prossimo pezzo è in alto) per richiudere le mura; poi piazzi i nuovi **cannoni** (quadrati 2×2) dentro le mura chiuse
- **Mura chiuse:** un castello è salvo se le mura lo circondano senza buchi; anche due blocchi che si toccano solo in diagonale chiudono. Il territorio chiuso si colora di azzurro e la bandiera del castello diventa d'oro. Se alla fine della riparazione non hai chiuso nessun castello perdi una vita, e i muratori rifanno le mura attorno al tuo castello
- **Cannoni:** ogni cannone ha un colpo alla volta e spara solo se all'inizio della battaglia era dentro le mura; le navi possono distruggerlo in tre colpi. Più castelli chiudi, più cannoni ricevi
- **Navi:** galeoni (300) e, dal terzo turno, corazzate con le vele rosse (800, due colpi, tre a Difficile). Ogni turno sono di più, sparano più spesso e la battaglia dura di più; affondarle tutte vale un bonus
- **Punti:** a ogni riparazione riuscita 500 per castello chiuso, 500 in più per il tuo castello e 5 per ogni casella di territorio
- **Difficoltà:** Facile (3 vite, 28 secondi per riparare, navi lente), Normale (2 vite, 22 secondi), Difficile (2 vite, 17 secondi, più navi e corazzate più resistenti); record separati per ogni difficoltà
- **Comandi:** frecce per muovere · `Spazio` piazza il pezzo o il cannone, oppure spara · `X` o `R` ruota il pezzo · col mouse: clic per piazzare o sparare, tasto destro per ruotare · `P` pausa
- **Touch:** tocca il campo per piazzare o per sparare in quel punto; oppure levetta per il cursore e i pulsanti RUOTA e AZIONE

Per giocare apri `games/castelli-e-cannoni/index.html` nel browser.

### 🛡️ Cavaliere in Mutande — `games/cavaliere-in-mutande/index.html`

Piattaforme d'azione in stile *Ghosts 'n Goblins*: un cavaliere va a salvare la principessa rapita da un ciclope.

- **Armatura:** al primo colpo l'armatura vola via e il cavaliere resta in mutande a cuori; al secondo colpo resta solo lo scheletro. Un'armatura nuova si trova nelle giare
- **Quattro mondi:** il Cimitero, la Foresta, il Villaggio Fantasma e il Castello, poi si ricomincia con mostri più veloci. Buche da saltare (nella foresta c'è l'acqua), lapidi, ceppi, barili e colonne che fermano le lance, piattaforme sospese. A metà livello la bandiera segna il punto da cui si riparte
- **Mostri:** zombi che escono dalla terra (100), corvi che si alzano dalle lapidi (100), fantasmi che fluttuano (150), piante carnivore che sputano occhi (200, due colpi) e il diavoletto rosso (1.000), che vola, si ferma sbattendo le ali prima di tuffarsi su di te e schiva le lance
- **Il ciclope:** alla fine di ogni livello, nell'arena dietro il cancello, lancia massi e salta facendo tremare il terreno (5.000); la chiave che lascia apre il livello successivo. Lance e pugnali abbattono in volo occhi e massi
- **Armi e giare:** si parte con la lancia; nelle giare (e da alcuni mostri) si trovano il pugnale (veloce, tre alla volta), la torcia (va ad arco e brucia a terra), l'armatura e sacchi d'oro
- **Tempo:** ogni livello ha un tempo limite; quello che avanza diventa bonus. Una vita extra ogni 30.000 punti
- **Difficoltà:** Facile (5 vite, mostri lenti, più armature, più tempo), Normale (3 vite), Difficile (3 vite, mostri veloci e numerosi, il diavoletto resiste e schiva di più, meno tempo); record separati per ogni difficoltà
- **Comandi:** `←` `→` cammina · `↓` abbassati · `Spazio` o `↑` salta · `Z` `X` o `J` lancia (tieni premuto per lanciare di continuo) · `P` pausa
- **Touch:** levetta (giù per abbassarti) e i pulsanti SALTA e LANCIA

Per giocare apri `games/cavaliere-in-mutande/index.html` nel browser.

### 🛟 Giù per il Fiume — `games/giu-per-il-fiume/index.html`

Discesa in ciambella in stile *Toobin'*: sdraiato su una ciambella rosa, scendi il fiume fino al traguardo a scacchi.

- **Pagaiare:** la corrente ti porta giù; con la levetta o le frecce pagai di lato per sterzare, contro corrente per frenare e verso valle per andare più veloce. La corrente segue le curve del fiume
- **Quattro fiumi:** il Canyon, la Palude (piena di alligatori), la Giungla (più rami e mulinelli) e il Fiume Ghiacciato, poi si ricomincia con la corrente più forte. Nelle **rapide** l'acqua corre più veloce e ci sono più rocce; i **mulinelli** ti trascinano in tondo
- **Cosa buca la ciambella:** i rami spinosi che sporgono dalle rive, il morso degli alligatori e gli ami dei pescatori. Rocce e tronchi galleggianti ti fanno solo rimbalzare
- **Alligatori:** si avvicinano piano, poi si fermano e spalancano le fauci rosse: è il momento di spostarsi, perché scattano verso il punto dove eri. Ogni tanto si immergono (si vedono solo gli occhi). Due lattine li mettono fuori gioco (300)
- **Pescatori:** dalla riva lanciano l'amo vicino a dove stai andando; un cerchio rosso sull'acqua mostra dove cadrà, e poi lo riavvolgono attraversando il fiume. Una lattina li fa cadere in acqua (500)
- **Punti:** porte tra due boe 500, poi 1.000, 1.500… se le passi tutte di fila · forziere 1.000 · all'arrivo 100 per ogni lattina rimasta, un bonus per il tempo e uno per il fiume. Le lattine si raccolgono galleggianti (fino a 9); una ciambella extra ogni 25.000 punti
- **Difficoltà:** Facile (5 ciambelle, corrente lenta, meno pericoli), Normale (3 ciambelle), Difficile (3 ciambelle, corrente forte, alligatori più svelti); record separati per ogni difficoltà
- **Comandi:** frecce o `W` `A` `S` `D` per pagaiare · `Spazio` o `J` lancia una lattina nella direzione delle frecce (verso valle se non ne premi) · `P` pausa
- **Touch:** levetta per pagaiare, pulsante LANCIA (la lattina parte dove punta la levetta)

Per giocare apri `games/giu-per-il-fiume/index.html` nel browser.

### 🛰️ Basi Stellari — `games/basi-stellari/index.html`

Sparatutto spaziale in stile *Bosconian*: la tua astronave vola sempre in avanti in uno spazio che si ripete all'infinito e spara insieme davanti e dietro.

- **Settori:** in ogni settore ci sono da 3 a 8 basi nemiche; il radar in alto a destra mostra le basi (verdi), il capo della formazione (lampeggiante) e la tua posizione, e le frecce ai bordi dello schermo indicano le basi fuori vista. Distrutte tutte, il settore è liberato e ne arriva uno nuovo, con più basi e più mine
- **Basi:** ogni base ha 6 cannoni attorno all'anello, che sparano verso di te. Abbattili tutti (200 l'uno, 1.000 alla fine) oppure infila un colpo nell'apertura dell'anello e centra il nucleo: 1.500 in un colpo solo. Se urti una base rimbalzi
- **Caccia:** verdi (veloci, 50), blu (60) e viola (lenti ma resistono a due colpi, 70). Ogni tanto arriva una **formazione**: colpisci il capo e i gregari si disperdono, fino a 1.500 punti se lo abbatti per primo
- **Pericoli:** asteroidi (10 punti) e mine spaziali (20): colpita, la mina esplode e si porta dietro caccia e asteroidi vicini, ma anche te se sei troppo vicino
- **Condizione:** verde, poi gialla e rossa man mano che resti nel settore (i nemici si fanno più aggressivi); liberare il settore in condizione verde vale 2.000 punti in più. Astronave extra a 20.000 punti e poi ogni 30.000
- **Difficoltà:** Facile (5 astronavi, nemici lenti, colpi radi), Normale (3 astronavi), Difficile (3 astronavi, caccia numerosi, basi che sparano fitto); record separati per ogni difficoltà
- **Comandi:** frecce o `W` `A` `S` `D` per la direzione (anche in diagonale) · `Spazio` o `J` fuoco (tieni premuto) · `P` pausa
- **Touch:** levetta per la direzione, pulsante FUOCO

Per giocare apri `games/basi-stellari/index.html` nel browser.

### 🪖 Sergente di Ferro — `games/sergente-di-ferro/index.html`

Sparatutto a piedi in stile *Commando*: da solo contro un esercito, avanzi verso l'alto (lo schermo non torna mai indietro) fino al forte nemico in cima a ogni zona.

- **Quattro zone:** la Giungla, il Deserto, la Città in Rovina e la Valle Innevata, poi si ricomincia con nemici più rapidi. Alberi, rocce e macerie fermano te e i proiettili; i sacchi di sabbia fermano solo il passo (i colpi ci passano sopra); fiumi e canali si attraversano sui ponti
- **Soldati:** i fucilieri si fermano e mirano (una lineetta rossa e un lampo giallo mostrano dove spareranno) 100 · i granatieri lanciano una granata che cade dove c'è il cerchio rosso lampeggiante 150 · alcuni restano di guardia dietro i sacchi di sabbia finché non ti avvicini, altri ti corrono addosso
- **Bunker:** la feritoia lampeggia di rosso prima di sparare tre colpi a ventaglio; si distruggono con otto colpi o con una granata (500)
- **Jeep:** sulle strade un triangolo «!» avvisa che sta per arrivarne una; ti investe se sei sulla sua strada, si ferma con tre colpi o una granata (300)
- **Prigionieri e granate:** tocca i prigionieri legati al palo per liberarli (1.000); le casse «G» danno 3 granate (fino a 9). Le granate volano oltre ostacoli e sacchi di sabbia e non feriscono te
- **Il forte:** in cima alla zona i difensori escono dal portone; eliminali tutti per conquistare il forte e prendere il bonus (2.000 per zona e 200 per ogni granata rimasta). Vita extra a 20.000 punti e poi ogni 30.000
- **Difficoltà:** Facile (5 vite, nemici più lenti e colpi radi), Normale (3 vite), Difficile (3 vite, nemici numerosi e rapidi di mira); record separati per ogni difficoltà
- **Comandi:** frecce o `W` `A` `S` `D` per camminare (spari nella direzione in cui cammini) · `Spazio` o `J` fuoco (tieni premuto) · `K` o `X` granata · `P` pausa
- **Touch:** levetta per camminare e mirare, pulsanti FUOCO (tieni premuto) e BOMBA

Per giocare apri `games/sergente-di-ferro/index.html` nel browser.

### 🏍️ Rampe e Fango — `games/rampe-e-fango/index.html`

Motocross a salti in stile *Excitebike*: quattro corsie viste di lato, rampe che attraversano tutta la pista e un tempo limite per ogni gara.

- **Gare:** arriva al traguardo a scacchi prima che scada il tempo, poi si passa alla gara successiva (più lunga, con più rampe e un tempo più stretto). Quattro piste: Deserto, Bosco, Stadio di Notte e Cava d'Argilla. Se il tempo finisce, la partita è finita
- **Salti:** in volo inclini la moto; il segno sul terreno dove atterrerai diventa verde quando l'angolo è giusto (atterraggio perfetto +200), giallo se atterri sulla ruota dietro o davanti (rallenti) e rosso se cadrai
- **Turbo:** più veloce del gas, ma scalda il motore: quando la temperatura arriva in fondo il motore si ferma per 3 secondi. Le frecce azzurre su una corsia lo raffreddano di colpo
- **Corsie:** il fango rallenta; sui tronchi cadi, a meno di passarci sopra impennando (tieni ← a terra) o andando piano
- **Rivali:** superarli vale 100; se tamponi un rivale cadi tu, se è lui a venirti addosso da dietro cade lui (+500)
- **Punti:** a ogni traguardo 1.000 per il numero della gara più 100 per ogni secondo avanzato
- **Difficoltà:** Facile (tempo largo, motore che scalda piano, 3 rivali), Normale (4 rivali), Difficile (tempo stretto, motore che scalda in fretta, 5 rivali); record separati per ogni difficoltà
- **Comandi:** `↑` `↓` (o `W` `S`) cambiano corsia · `←` `→` (o `A` `D`) inclinano la moto (a terra `←` impenna) · `Z`, `J` o `Spazio` gas · `X` o `K` turbo · `P` pausa
- **Touch:** levetta (su/giù corsia, sinistra/destra inclina), pulsanti GAS e TURBO da tenere premuti

Per giocare apri `games/rampe-e-fango/index.html` nel browser.

### 🚀 Volo Fantastico — `games/volo-fantastico/index.html`

Sparatutto in finto 3D in stile *Space Harrier*: con il cannone e lo zaino a razzo voli sopra un pavimento a scacchi che ti corre incontro, muovendoti liberamente in tutto lo schermo.

- **Quattro mondi:** la Valle dei Funghi, il Deserto di Cristallo, il Mare di Nuvole e il Pianeta Rosso, poi si ricomincia più veloci. Ogni stage dura una quarantina di secondi (la barra in alto), poi arriva il drago
- **Ostacoli:** funghi, cristalli, nuvole e guglie si schivano o si abbattono con un colpo (50); le colonne sono troppo alte da sorvolare, fermano i colpi e non si distruggono: passa di lato, anche quando arrivano a coppie come un cancello
- **Nemici:** caccia in formazione (200), anelli che girano in tondo e poi si lanciano verso di te (300), rocce volanti (100, due colpi) e robot che camminano verso di te sparando (1.000, cinque colpi)
- **Palle di fuoco:** vanno verso il punto dove eri quando sono partite, quindi basta spostarsi; non si possono abbattere
- **Il drago:** vola a zig-zag in fondo allo stage; solo la testa è vulnerabile, il corpo para i colpi. Apre la bocca prima di sputare fuoco. Sconfitto vale 5.000 più il bonus dello stage. Vita extra ogni 40.000 punti
- **Difficoltà:** Facile (5 vite, nemici più lenti e colpi più radi), Normale (3 vite), Difficile (3 vite, più nemici, colpi più fitti e veloci); record separati per ogni difficoltà
- **Comandi:** frecce o `W` `A` `S` `D` per volare · `Spazio`, `J` o `Z` fuoco (tieni premuto) · `P` pausa. Vicino a terra l'eroe corre
- **Touch:** levetta per volare, pulsante FUOCO da tenere premuto

Per giocare apri `games/volo-fantastico/index.html` nel browser.

### ⚽ Calcetto Arcade — `games/calcetto-arcade/index.html`

Calcio a cinque in stile *Tehkan World Cup*: campo al coperto visto dall'alto, con le sponde tutto intorno (la palla rimbalza e torna in campo), il pallone che si vede sempre e un radar in basso con tutti i giocatori.

- **Il torneo:** a eliminazione diretta contro sei squadre sempre più forti (Gatti Rossi, Lupi Neri, Tori Gialli, Squali Verdi, Aquile Viola e Leoni d'Oro), poi una nuova coppa ancora più dura. Ogni partita dura 1 minuto e 40 secondi: se vinci passi il turno, se pareggi si va al golden goal (chi segna per primo vince), se perdi sei fuori
- **Chi controlli:** sempre il giocatore degli Azzurri più vicino alla palla, segnato dall'anello giallo; quando passi il controllo va a chi riceve (se non muovi la levetta, corre da solo incontro alla palla). Il portiere gioca da solo
- **In attacco:** PASSA verso il compagno a cui punti (senza direzione, al più avanzato e libero) · TIRA verso la porta: con su o giù miri all'angolo alto o basso. Da vicino e sull'angolo il portiere ci arriva a fatica, dal centro o da lontano para quasi sempre; i difensori possono murare il tiro
- **In difesa:** PASSA cambia giocatore · TIRA fa la scivolata che toglie palla all'avversario; standogli attaccato puoi anche rubargliela. Anche gli avversari entrano in scivolata e ti pressano
- **Punti:** gol 1.000 · vittoria 3.000 per il numero del turno · 500 per ogni gol di scarto · porta inviolata 1.000
- **Difficoltà:** Facile (avversari lenti e imprecisi, il tuo portiere para di più), Normale, Difficile (avversari veloci, pressing e tiri precisi); record separati per ogni difficoltà
- **Comandi:** frecce o `W` `A` `S` `D` per correre · `Z` o `J` passa (in difesa: cambia) · `X`, `K` o `Spazio` tira (in difesa: scivolata) · `P` pausa
- **Touch:** levetta per correre, pulsanti PASSA e TIRA

Per giocare apri `games/calcetto-arcade/index.html` nel browser.

### 🐞 Coccinella — `games/coccinella/index.html`

Labirinto in stile *Lady Bug*: una coccinella mangia i fiori di un giardino a labirinto, inseguita dagli insetti che escono uno alla volta dalla tana al centro.

- **I cancelletti:** le sbarre verdi girano attorno al loro perno quando la coccinella le spinge, che passa sempre; gli insetti invece non possono attraversarle. Girandole si apre la strada e si chiude fuori chi insegue. Ogni giardino ha un labirinto nuovo, senza vicoli ciechi
- **La tana:** la luce che corre lungo il bordo del labirinto fa uscire un insetto a ogni giro (quattro per giardino). Quando sono usciti tutti, al centro compare un ortaggio: mangiarlo vale 1.000 punti più 500 per giardino e congela gli insetti per 5 secondi
- **Fiori e cuori:** fiore 10 · cuore 100; se mangi un cuore mentre è blu il moltiplicatore sale a ×2, ×3 e ×5 per tutto il giardino
- **EXTRA:** le lettere valgono 300; prese quando sono gialle si accendono in basso, e completando la parola EXTRA si guadagna una vita
- **Teschi:** veleno per la coccinella, ma anche per gli insetti che ci passano sopra. Non chiudono mai fuori nessuna parte del giardino
- **Giardino pulito:** quando restano solo i teschi, bonus di 1.000 per il numero del giardino e si passa al successivo, con insetti più veloci e più teschi
- **Difficoltà:** Facile (5 vite, insetti lenti e distratti), Normale (3 vite), Difficile (3 vite, insetti veloci che ti inseguono); record separati per ogni difficoltà
- **Comandi:** frecce o `W` `A` `S` `D`: la coccinella gira al primo incrocio nella direzione scelta e prosegue da sola · `P` pausa
- **Touch:** una levetta

Per giocare apri `games/coccinella/index.html` nel browser.

### 🌀 Spirale Galattica — `games/spirale-galattica/index.html`

Sparatutto circolare in stile *Gyruss*: l'astronave gira lungo il bordo di un grande cerchio e spara verso il centro, in un viaggio a warp da Nettuno fino alla Terra (Nettuno, Urano, Saturno, Giove, Marte e Terra, poi si ricomincia più veloci).

- **Come ci si muove:** punta la levetta (o le frecce, anche in diagonale) verso il punto del cerchio in cui vuoi andare, e l'astronave ci arriva per la strada più breve
- **Gli stormi:** ogni warp arrivano tre stormi da otto che entrano a spirale, dal centro o da fuori, e si mettono in formazione al centro; da lì alcuni scendono in picchiata verso di te. 150 mentre arrivano, 100 in formazione, 200 in picchiata
- **I colpi nemici:** viaggiano verso il bordo; quelli di chi arriva o scende in picchiata curvano verso il punto dove eri quando sono partiti, quindi basta spostarsi di lato
- **Satelliti:** a volte al centro compaiono tre satelliti collegati: quelli laterali valgono 300, quello centrale che lampeggia regala il doppio colpo (1.000) fino alla prossima vita persa
- **Pianeti e fase bonus:** dopo due warp si arriva sul pianeta (bonus) e parte la fase bonus: 40 nemici che non sparano, 100 l'uno e 10.000 se li abbatti tutti. Navicella extra a 30.000 punti e poi ogni 60.000
- **Difficoltà:** Facile (5 navicelle, nemici un po' più lenti), Normale (3 navicelle), Difficile (3 navicelle, picchiate e colpi fitti); record separati per ogni difficoltà
- **Comandi:** frecce o `W` `A` `S` `D` per scegliere il punto del cerchio · `Spazio`, `J` o `Z` fuoco (tieni premuto) · `P` pausa
- **Touch:** levetta e pulsante FUOCO

Per giocare apri `games/spirale-galattica/index.html` nel browser.

### 🐜 Formichine — `games/formichine/index.html`

Rompicapo in stile *Lemmings*: le formichine escono dalla botola e camminano dritte, senza pensare. Cadono nei burroni, affogano nell'acqua e tornano indietro quando sbattono contro un muro. Il terreno si scava pixel per pixel, tranne l'acciaio.

- **Lo scopo:** in ogni livello bisogna portarne a casa un certo numero (per esempio 7 su 10) prima che scada il tempo. Se non ce la fai perdi un tentativo e rifai il livello; senza tentativi la partita finisce
- **I lavori** (ogni livello ne dà un numero limitato):
  - **SALI**, per sempre: si arrampica sui muri verticali
  - **OMBRELLO**, per sempre: plana dall'alto; senza, un salto troppo alto è fatale
  - **BOMBA**: esplode dopo 5 secondi e apre un buco (serve anche a liberare uno STOP)
  - **STOP**: si ferma a braccia aperte e fa tornare indietro le altre
  - **SCALA**: costruisce 12 gradini in salita, anche sopra i burroni
  - **SFONDA**: scava un tunnel dritto nei muri di terra
  - **SCAVA**: scava in giù
- **Otto livelli:** Basta una buca, Una scala per salire, Il muro, Il ponte, Ombrelli aperti, Scalatori, Giù e poi dritto, Il gran finale; poi si ricomincia con meno tempo. Ogni livello è stato verificato risolvibile su tutte le difficoltà
- **Punti:** 100 per ogni formichina a casa, 5 per ogni secondo avanzato, 2.000 se le salvi tutte
- **Difficoltà:** Facile (5 tentativi, un lavoro in più di ogni tipo, più tempo, bastano meno formichine), Normale (3 tentativi), Difficile (3 tentativi, meno tempo, bisogna salvarne di più); record separati per ogni difficoltà
- **Comandi:** scegli il lavoro (tasti `1`–`7` o clic sulla barra in basso) e clicca una formichina, oppure muovi il mirino con le frecce e premi `Spazio` · `F` velocità ×3 · `B` fa esplodere tutte (quando sono bloccate) · `P` pausa
- **Touch:** tocca il lavoro nella barra e poi la formichina (basta toccarle vicino); meglio col telefono in orizzontale

Per giocare apri `games/formichine/index.html` nel browser.

### 🏰 Fortezza Spaziale — `games/fortezza-spaziale/index.html`

Sparatutto isometrico in stile *Zaxxon*: la nave avanza da sola sopra le fortezze nemiche, e tu la sposti di lato e cambi quota. L'ombra sul pavimento e l'altimetro a destra (con la quota del prossimo varco, della prossima barriera o del prossimo caccia) aiutano a capire a che altezza sei.

- **Il percorso:** una fortezza, un tratto di spazio aperto, una seconda fortezza con il robot guardiano in fondo, poi si ricomincia più veloci
- **Muri:** si passano solo dal varco evidenziato in giallo (giusta posizione di lato e giusta quota); anche i colpi si fermano sui mattoni
- **Barriere elettriche:** raggi a una certa quota da un capo all'altro della fortezza; si passano sopra o sotto
- **Bersagli:** torrette che sparano verso di te 100 · serbatoi 300 (e 30 di carburante) · radar 1.000 (due colpi) · nello spazio, caccia che arrivano di fronte 200 (colpiscili alla loro quota o schivali: urtarli è fatale)
- **Carburante:** cala di continuo (più piano nello spazio); se finisce, la nave precipita. Si fa il pieno colpendo i serbatoi, che stanno a terra: bisogna volare bassi
- **Robot guardiano:** si muove di lato e in quota e spara; va colpito al petto dieci volte (di più nei giri successivi) prima che se ne vada (5.000). Nave extra a 20.000 punti e poi ogni 30.000
- **Difficoltà:** Facile (5 navi, torrette lente, varchi più larghi), Normale (3 navi), Difficile (3 navi, colpi fitti, varchi stretti); record separati per ogni difficoltà
- **Comandi:** `←` `→` di lato · `↑` `↓` sali e scendi (o `W` `A` `S` `D`) · `Spazio`, `J` o `Z` fuoco (tieni premuto) · `P` pausa
- **Touch:** levetta (destra/sinistra di lato, su/giù sali e scendi) e pulsante FUOCO

Per giocare apri `games/fortezza-spaziale/index.html` nel browser.

### ⛳ Minigolf Pazzo — `games/minigolf-pazzo/index.html`

Minigolf visto dall'alto, con nove buche ognuna con il suo trabocchetto. Si mira, si carica la forza (la barra sale e scende finché tieni premuto) e si tira: la pallina rimbalza sulle sponde e rallenta da sola.

- **Le buche:** dritta, a gomito, con un blocco in mezzo, con il mulino a vento, con il laghetto, a zig zag, con la rampa, con i respingenti da flipper e un gran finale con tutto insieme
- **Ostacoli:** le pale del mulino girano e respingono la pallina · l'acqua costa un colpo di penalità e riporta la pallina dove l'avevi tirata · la sabbia frena · le rampe (frecce) spingono di lato · i respingenti la rilanciano più veloce
- **Punteggio:** per ogni buca 150 punti per ogni colpo sotto «par +3», buca in uno +1.000; bonus a fine giro (di più se chiudi sotto il par). Al massimo 8 colpi per buca
- **Limite di colpi:** in ogni giro puoi superare il par solo di un certo numero di colpi; oltre, la partita finisce
- **Giri:** dopo 9 buche il percorso torna allo specchio, con mulini più veloci e un colpo in meno di margine a ogni giro
- **Difficoltà:** Facile (+12 per giro, mulini lenti), Normale (+7), Difficile (+4, mulini veloci); record separati per ogni difficoltà
- **Comandi:** `←` `→` mira (con `↑` o `↓` premuto la mira è più fine) · `Spazio`, `J` o `Invio` tieni premuto per caricare e rilascia per tirare · oppure trascina col mouse all'indietro, come una fionda · `P` pausa
- **Touch:** levetta per mirare e pulsante TIRA (tieni premuto e rilascia), oppure trascina sul campo all'indietro come una fionda

Per giocare apri `games/minigolf-pazzo/index.html` nel browser.

### 🎾 Set e Match — `games/set-e-match/index.html`

Tennis arcade visto da dietro le spalle del tuo giocatore. Si gioca un torneo a eliminazione: quattro avversari, dal primo turno alla finale, ognuno più veloce e preciso del precedente. Ogni partita è un set corto: vince chi arriva per primo a 3 giochi, con il punteggio vero del tennis (15, 30, 40, parità, vantaggio).

- **Colpire:** corri verso la pallina e premi TIRA poco prima che ti arrivi: con il tempo giusto il colpo è veloce e preciso, troppo presto o troppo tardi va storto (e può finire fuori o in rete)
- **Mirare:** conta la direzione che tieni mentre colpisci: sinistra o destra per gli angoli, su per un colpo lungo, giù per uno corto e angolato. Il PALLONETTO va alto e lungo, utile se l'avversario è a rete
- **Servizio:** TIRA per lanciare la palla in aria, di nuovo TIRA quando è in alto; più sei preciso, più il servizio è forte. La palla deve cadere nel riquadro evidenziato; due falli di fila sono un doppio fallo
- **Avversari:** corrono verso la pallina dopo un attimo di reazione, lasciano andare le palle che escono e, se li fai correre molto, sbagliano più spesso; i più forti cercano l'angolo libero
- **Tornei:** cemento (rimbalzo regolare), terra rossa (palla lenta e alta), erba (palla veloce e bassa); dopo ogni torneo vinto il successivo ha avversari più forti
- **Punteggio:** punto 100 · ace +300 · vincente +150 · gioco 500 · partita vinta 2.000 × turno × torneo · torneo vinto 10.000 × torneo
- **Difficoltà:** Facile (avversari lenti e fallosi, racchetta più lunga), Normale, Difficile (avversari veloci e precisi fin dal primo turno); record separati per ogni difficoltà
- **Comandi:** frecce o `W` `A` `S` `D` per correre e mirare · `Spazio`, `J` o `Invio` tira · `K` o `Shift` pallonetto · `P` pausa
- **Touch:** levetta per correre e mirare, pulsanti TIRA e PALLONETTO

Per giocare apri `games/set-e-match/index.html` nel browser.

### 🛡️ Carri di Latta — `games/carri-di-latta/index.html`

Carri armati in un labirinto visto dall'alto, in stile *Battle City*. In fondo al campo c'è la tua base, un'aquila protetta da un muretto di mattoni: venti carri nemici per stage entrano dalle tre porte in alto e cercano di colpirla. Distruggili tutti per passare allo stage successivo.

- **Terreno:** i mattoni si sbriciolano un pezzo alla volta sotto i colpi (anche i tuoi!) · l'acciaio ferma i colpi · l'acqua blocca i carri ma non i proiettili · sotto gli alberi i carri si nascondono
- **Nemici:** base 100 · veloce 200 · cannone (colpi rapidi) 300 · corazzato, cambia colore a ogni colpo e ne servono 4, 400. Al massimo 4 nemici in campo alla volta
- **Bonus:** i carri che lampeggiano di rosso, se colpiti, fanno comparire un bonus (500): stella (colpi più veloci, poi due colpi, poi colpi che rompono l'acciaio) · elmetto (scudo) · granata (distrugge tutti i nemici in campo) · orologio (nemici fermi) · pala (muro della base d'acciaio per qualche secondo) · carro (vita extra)
- **Fine partita:** se colpiscono la base o perdi tutti i carri. Stage completato +1.000, carro extra ogni 20.000 punti
- **Stage:** sei campi diversi, poi si ricomincia allo specchio con più nemici veloci e corazzati
- **Difficoltà:** Facile (5 carri, nemici lenti a sparare), Normale (3 carri), Difficile (3 carri, nemici che sparano spesso e arrivano in fretta); record separati per ogni difficoltà
- **Comandi:** frecce o `W` `A` `S` `D` per guidare · `Spazio`, `J` o `Z` fuoco (tieni premuto) · `P` pausa
- **Touch:** levetta per guidare (quattro direzioni) e pulsante FUOCO

Per giocare apri `games/carri-di-latta/index.html` nel browser.

### 🎯 Tiro a Segno — `games/tiro-a-segno/index.html`

Il baraccone del tiro a segno del luna park, in stile *Duck Hunt*: si spara toccando o cliccando direttamente sui bersagli. In ogni round di 40 secondi bisogna raggiungere un punteggio minimo, che cresce round dopo round; se non ci arrivi, la partita finisce.

- **Bersagli:** papere sulla fila alta 60 · conigli sulla fila di mezzo, più piccoli e veloci, 100 · bottiglie sulla mensola 40 (si rimettono a posto dopo qualche secondo) · bersagli che spuntano dal bancone 50, 100 o 200 al centro · palloncini 30
- **Speciali:** papera d'oro che vola in alto 500 · orologio +5 secondi. Il **gufo col cartello NO!** non va colpito: costa 200 punti e 3 secondi
- **Combo:** ogni 5 colpi a segno di fila il moltiplicatore sale (fino a ×4); un colpo a vuoto lo azzera
- **Fucile:** 6 colpi; a caricatore vuoto si ricarica da solo, ma puoi ricaricare prima con il pulsante RICARICA sul bancone
- **Round:** a fine round, bonus per la precisione; ogni tre round c'è un round bonus di palloncini senza punteggio minimo
- **Difficoltà:** Facile (bersagli lenti, minimo basso), Normale, Difficile (bersagli veloci, minimo alto); record separati per ogni difficoltà
- **Comandi:** mouse per mirare e clic per sparare · tasto destro o `R` ricarica · in alternativa frecce per spostare il mirino e `Spazio` per sparare · `P` pausa
- **Touch:** tocca un bersaglio per sparargli, tocca RICARICA per ricaricare

Per giocare apri `games/tiro-a-segno/index.html` nel browser.

### 💊 Pillole Pazze — `games/pillole-pazze/index.html`

Rompicapo in stile *Dr. Mario*. Una bottiglia di 8×16 caselle è piena di virus rossi, gialli e blu; dall'alto scendono pillole fatte di due metà colorate. Metti in fila almeno quattro pezzi dello stesso colore, in orizzontale o in verticale e virus compresi: spariscono, e le metà di pillola rimaste sospese ricadono, anche a catena.

- **Obiettivo:** eliminare tutti i virus della bottiglia; ogni livello ne ha quattro in più (e più in alto)
- **Punti:** il primo virus eliminato con una pillola vale 100, il secondo 200, poi 400, 800… anche se arrivano a catena; ×2 a Normale e ×3 a Difficile. Bottiglia pulita: bonus di 1.000 × livello
- **Aiuti:** l'ombra mostra dove cadrà la pillola; a destra c'è la pillola successiva
- **Fine partita:** ogni 10 pillole si cade un po' più in fretta; se la bocca della bottiglia si chiude e la nuova pillola non entra, è finita
- **Difficoltà:** Facile (caduta lenta, virus solo in basso), Normale (caduta media), Difficile (caduta veloce, virus fin quasi in cima); record separati per ogni difficoltà
- **Comandi:** `←` `→` sposta · `↓` scendi più veloce · `↑`, `X` o `Z` ruota · `Spazio` caduta immediata · `P` pausa
- **Touch:** levetta (destra/sinistra per spostare, giù per scendere) e pulsanti RUOTA e GIÙ

Per giocare apri `games/pillole-pazze/index.html` nel browser.

### 🚰 Idraulico Lampo — `games/idraulico-lampo/index.html`

Rompicapo a tempo in stile *Pipe Dream*. Su un pavimento di 7×9 caselle c'è un rubinetto; in alto arriva una fila di pezzi di tubo (dritti, curve e incroci) e tu li posi uno alla volta toccando le caselle. Allo scadere del conto alla rovescia l'acqua esce e scorre nei tubi: se trova una casella vuota, un tubo che non combacia o il bordo, allaga tutto.

- **Livello superato:** se l'acqua riempie almeno il numero di tubi richiesto (10 al primo livello, due in più a ogni livello). Nei livelli successivi l'acqua scorre più in fretta e c'è meno tempo per prepararsi; dal livello 3 compaiono massi che occupano alcune caselle
- **Cambiare un tubo:** tocca un tubo ancora vuoto per sostituirlo con il pezzo nuovo (−50 punti e un attimo di attesa); i tubi già pieni non si toccano
- **Punti:** 50 per ogni tubo pieno (100 dopo aver premuto ACCELERA) · incrocio attraversato in tutte e due le direzioni +500 · livello superato 1.000 + 100 per ogni tubo oltre il minimo · a fine livello −20 per ogni tubo rimasto asciutto
- **ACCELERA:** quando il percorso è pronto, fa partire subito l'acqua e la fa correre (punti doppi)
- **Tentativi:** se l'acqua si ferma prima del minimo perdi un tentativo e rifai il livello con una nuova disposizione
- **Difficoltà:** Facile (3 tentativi, acqua lenta, più tempo prima che parta), Normale (2 tentativi), Difficile (1 tentativo, acqua veloce); record separati per ogni difficoltà
- **Comandi:** clic su una casella per posare il pezzo · in alternativa frecce per spostare il cursore e `Spazio` per posare · `F` accelera · `P` pausa
- **Touch:** tocca una casella per posare il pezzo, tocca ACCELERA per far correre l'acqua

Per giocare apri `games/idraulico-lampo/index.html` nel browser.

### 🌀 Cittadella Stellare — `games/cittadella-stellare/index.html`

Sparatutto vettoriale in stile *Star Castle*. Al centro dello schermo c'è un cannone protetto da tre anelli di energia che ruotano in versi opposti; tu guidi un'astronave che ruota e accelera (lo schermo continua dai bordi) e devi aprire un varco fino al nucleo.

- **Anelli:** ogni pezzo regge due colpi (al primo si scurisce) · esterno 10 · centrale 20 · interno 30. Un anello distrutto del tutto si ricostruisce dopo un paio di secondi: bisogna far passare un colpo quando i varchi dei tre anelli si allineano
- **Nucleo:** colpirlo vale 1.000 × numero della cittadella (fino a 5.000); poi ne arriva una nuova, più veloce
- **Il cannone:** ruota verso di te e, quando ti vede attraverso i varchi, si carica (compare una linea rossa tratteggiata) e spara una palla di fuoco che non si può fermare: spostati di lato. Le astronavi appena arrivate hanno qualche secondo di scudo
- **Mine:** escono dal centro e ti inseguono; colpiscile (50)
- **Astronavi:** una in più ogni 10.000 punti; il campo della cittadella respinge l'astronave se ti avvicini troppo
- **Difficoltà:** Facile (5 astronavi, il cannone avvisa prima e spara piano, mine lente), Normale (3 astronavi), Difficile (3 astronavi, il cannone spara spesso, mine veloci); record separati per ogni difficoltà
- **Comandi:** `←` `→` ruota · `↑` spinta · `Spazio`, `J` o `Z` fuoco (tieni premuto) · `P` pausa
- **Touch:** levetta (l'astronave si gira da quella parte e accelera) e pulsante FUOCO

Per giocare apri `games/cittadella-stellare/index.html` nel browser.

### 💣 Acchiappabombe — `games/acchiappabombe/index.html`

Gioco di riflessi in stile *Kaboom!*. In cima a un muro di mattoni un bombarolo mascherato corre avanti e indietro e lascia cadere bombe con la miccia accesa; in basso tu muovi tre secchi d'acqua impilati e devi prenderle tutte al volo.

- **Ondate:** la prima ha 10 bombe, ogni ondata successiva 10 in più; le bombe cadono più veloci, più fitte, e il bombarolo corre e cambia direzione più spesso
- **Punti:** ogni bomba presa vale 10 nella prima ondata, 20 nella seconda… fino a 80
- **Bomba mancata:** quando una bomba tocca terra scoppiano tutte quelle ancora in aria, perdi il secchio più in basso e torni all'ondata precedente; senza secchi la partita finisce. Con meno secchi la «rete» è più corta: è più difficile recuperare una bomba presa in ritardo
- **Secchio extra:** ne ritorna uno a 1.000 punti, poi a 3.000, 6.000, 10.000… (massimo 3)
- **Difficoltà:** Facile (secchi larghi, bombe più lente e meno fitte), Normale, Difficile (secchi stretti, bombe veloci); record separati per ogni difficoltà
- **Comandi:** muovi il mouse (i secchi lo seguono) oppure `←` `→` · `P` pausa
- **Touch:** trascina il dito a destra e a sinistra in qualsiasi punto dello schermo, anche fuori dal campo: i secchi seguono il movimento

Per giocare apri `games/acchiappabombe/index.html` nel browser.

### 🏀 Canestro Pazzo — `games/canestro-pazzo/index.html`

Sfida di tiri a canestro a tempo, come le macchine *Pop-A-Shot* delle sale giochi, vista di lato. Il pallone vola con una vera traiettoria e rimbalza sul ferro e sul tabellone; i palloni sono infiniti, ma ci vuole mezzo secondo per prenderne un altro.

- **Round:** 40 secondi per fare almeno il punteggio richiesto (che cresce a ogni round). Dal secondo round il canestro scorre avanti e indietro, dal terzo anche su e giù, sempre più veloce
- **Punti:** canestro 2 · da oltre la linea dei 3 punti 3 · +1 se entra senza toccare ferro né tabellone («ciuf!»). 3 canestri di fila: **a fuoco**, punti doppi finché non sbagli
- **Posizioni:** 3 tiri da ogni posizione, poi il tiratore si sposta lungo il campo (le ultime sono da 3 punti)
- **Fine round:** 2 punti bonus per ogni punto oltre il minimo
- **Mira:** mentre prendi la mira si vede l'inizio della traiettoria e la barra della forza accanto al tiratore
- **Difficoltà:** Facile (traiettoria mostrata a lungo, minimo basso, canestro lento), Normale, Difficile (traiettoria appena accennata, minimo alto, canestro più veloce); record separati per ogni difficoltà
- **Comandi:** trascina col mouse all'indietro e lascia per tirare, come una fionda · in alternativa `↑` `↓` angolo, `←` `→` forza, `Spazio` tira · `P` pausa
- **Touch:** trascina all'indietro in qualsiasi punto dello schermo e lascia: più tiri lontano, più il tiro è forte

Per giocare apri `games/canestro-pazzo/index.html` nel browser.

### 🚗 Salta e Sperona — `games/salta-e-sperona/index.html`

Corsa vista dall'alto in stile *Bump 'n' Jump*. La tua auto rosa corre da sola a velocità di crociera (puoi accelerare o frenare) e sa **saltare**: ogni tappa è una strada di campagna piena di altre auto, con qualche ponte crollato da scavalcare, fino al traguardo.

- **Salto:** possibile oltre 110 km/h; più vai veloce, più salti lontano (i salti lenti galleggiano un po' di più, così un ponte crollato si supera sempre). Un cartello giallo avvisa del ponte crollato
- **Schiacciata:** atterra su un'auto per distruggerla · blu 200 · rossa 300 · camion 500
- **Speronata:** spingila di lato fuori strada · blu 300 · rossa 400 · camion 800 (pesa il doppio: ci vogliono più colpi)
- **Pericoli:** finire fuori strada o in acqua, oppure tamponare forte un'auto più lenta. Le auto rosse ti cercano per speronarti, a volte arrivando da dietro
- **Tappe:** primavera, estate, autunno e inverno a ripetizione, con strade sempre più strette, più traffico e ponti crollati più frequenti. Al traguardo 1.000 punti più 100 per ogni auto distrutta; auto extra ogni 20.000 punti
- **Difficoltà:** Facile (5 auto, strada larga, pochi speronatori), Normale (3 auto), Difficile (3 auto, strada stretta, speronatori aggressivi); record separati per ogni difficoltà
- **Comandi:** `←` `→` sterza · `↑` accelera · `↓` frena · `Spazio`, `J` o `Z` salta · `P` pausa
- **Touch:** levetta (destra/sinistra sterza, su accelera, giù frena) e pulsante SALTO

Per giocare apri `games/salta-e-sperona/index.html` nel browser.

### 🔨 Martella la Talpa — `games/martella-la-talpa/index.html`

Il classico *Whac-A-Mole* delle sale giochi. Nove buche in un prato: le talpe spuntano per un attimo e vanno colpite col martello prima che tornino sotto terra.

- **Talpe:** marrone 100 · con l'elmetto ci vogliono due colpi (al primo l'elmetto vola via e la talpa resta fuori un po' di più) 250 · la talpa d'oro, velocissima, 500
- **Coniglietto:** non va colpito! −300 punti e un cuore in meno; se lo lasci stare se ne va senza danni
- **Cuori:** ogni talpa che scappa ne costa uno; senza cuori la partita finisce
- **Combo:** ogni 6 talpe colpite di fila il moltiplicatore sale, fino a ×4; una talpa scappata o un coniglio colpito lo azzerano
- **Livelli:** ogni 15 talpe si sale di livello (bonus 500 × livello): le talpe restano fuori meno tempo e ne spuntano di più insieme. Ogni due livelli si riprende un cuore
- **Difficoltà:** Facile (7 cuori, talpe più lente a rientrare), Normale (5 cuori), Difficile (5 cuori, talpe velocissime, più coniglietti); record separati per ogni difficoltà
- **Comandi:** clic sulle talpe · oppure tastierino numerico `7` `8` `9` / `4` `5` `6` / `1` `2` `3` (o `Q` `W` `E` / `A` `S` `D` / `Z` `X` `C`), disposti come le buche · `P` pausa
- **Touch:** tocca la talpa

Per giocare apri `games/martella-la-talpa/index.html` nel browser.

### 🐢 Colpo da Sotto — `games/colpo-da-sotto/index.html`

Piattaforme su schermo singolo in stile *Mario Bros* (quello da sala giochi). Un muratore col caschetto giallo lavora in un cantiere sotterraneo a quattro piani di piattaforme; dai tubi in alto escono bestiacce che camminano, cadono di piano in piano e, arrivate in fondo, rientrano nei tubi per ricominciare dall'alto. I lati dello schermo sono collegati.

- **Come si batte un nemico:** non ci si salta sopra. Si salta **sotto** la piattaforma su cui cammina: il colpo lo ribalta. Poi bisogna raggiungerlo e toccarlo per buttarlo fuori con un calcio (800) prima che si rialzi, più arrabbiato e più veloce
- **Nemici:** tartaruga (un colpo) · granchio (al primo colpo si arrabbia, al secondo si ribalta) · mosca (salta di continuo: si ribalta solo mentre tocca la piattaforma). L'ultimo nemico di ogni fase corre più veloce, ma mai più del muratore
- **POW:** il blocco al centro, colpito da sotto, ribalta tutti i nemici a terra; regge 3 colpi e torna nuovo ogni 3 fasi
- **Monete:** dopo ogni calcio una moneta esce da un tubo: prendila o colpiscila da sotto (800)
- **Fasi:** tartarughe, poi granchi, poi mosche, poi tutto insieme, con sempre più nemici; fase superata 1.000 × fase (fino a 5.000). Vita extra ogni 20.000 punti
- **Difficoltà:** Facile (5 vite, nemici lenti, restano ribaltati a lungo), Normale (3 vite), Difficile (3 vite, nemici veloci che si rialzano in fretta); record separati per ogni difficoltà
- **Comandi:** `←` `→` corri · `Spazio`, `↑`, `J` o `Z` salta · `P` pausa
- **Touch:** levetta per correre e pulsante SALTA

Per giocare apri `games/colpo-da-sotto/index.html` nel browser.

### ✈️ Raid sul Fiume — `games/raid-sul-fiume/index.html`

Sparatutto a scorrimento verticale in stile *River Raid*. Un caccia giallo vola a pelo d'acqua risalendo un fiume nemico che si allarga, si stringe in gole strette e si divide attorno alle isole. Il fiume non finisce mai: ogni tratto tra due ponti è diverso.

- **Volo:** il fiume scorre da solo; levetta o frecce per virare, su per accelerare, giù per rallentare. Toccare le rive (o le isole) fa precipitare l'aereo
- **Nemici:** nave (30) · elicottero (60) · jet (100, dal terzo tratto attraversa lo schermo da un lato all'altro). Navi ed elicotteri a volte restano fermi, a volte si mettono in moto quando ti avvicini e fanno avanti e indietro tra le rive; urtarli è fatale
- **Carburante:** la lancetta E–½–F scende di continuo; sorvola i depositi a strisce (BENZ) per fare il pieno, meglio se rallentando. Colpirli vale 80 punti, ma è benzina persa. Sotto un quarto suona l'allarme
- **Ponti:** alla fine di ogni tratto un ponte sbarra il fiume: abbattilo (500) o ci sbatti contro. Ogni ponte abbattuto è il punto di ripartenza dopo una caduta, con il pieno fatto e lo stesso tratto di fiume
- **Progressione:** tratto dopo tratto il fiume si fa più stretto e i nemici più numerosi e svelti. Aereo extra ogni 10.000 punti
- **Difficoltà:** Facile (5 aerei, fiume largo, nemici lenti, 3 depositi per tratto, benzina che dura di più), Normale (4 aerei), Difficile (3 aerei, fiume stretto, nemici svelti, benzina che finisce presto); record separati per ogni difficoltà
- **Comandi:** `←` `→` vira · `↑` accelera · `↓` rallenta · `Spazio`, `J` o `Z` spara (tieni premuto) · `P` pausa
- **Touch:** levetta per virare e cambiare velocità, pulsante FUOCO da tenere premuto

Per giocare apri `games/raid-sul-fiume/index.html` nel browser.

### 🎨 Rampa dei Colori — `games/rampa-dei-colori/index.html`

Puzzle d'azione in stile *Klax*. Le tessere colorate rotolano una capriola dopo l'altra giù da un nastro a cinque corsie; in fondo la tua paletta le prende al volo e le lancia nei cinque cassoni sottostanti (5 caselle ciascuno). Ogni colore ha anche un simbolo (cerchio, triangolo, quadrato, rombo, stella, croce).

- **KLAX:** tre o più tessere dello stesso colore in fila nei cassoni spariscono e quelle sopra cadono giù. Verticale 100, orizzontale 500, diagonale 2.000, moltiplicati per le tessere oltre le due. Un KLAX provocato dalla caduta di un altro vale il doppio, poi il triplo…
- **La paletta:** regge fino a 5 tessere impilate; si lancia sempre quella in cima. Puoi anche rilanciarla sul nastro per prendere tempo. Se una tessera arriva in fondo e la paletta non c'è (o è piena), è persa
- **Ondate:** ognuna ha un obiettivo (fai N KLAX, prendi N tessere, fai N KLAX orizzontali o in diagonale). Completata l'ondata, 500 × ondata + 100 per ogni casella vuota, poi si riparte con i cassoni vuoti, il nastro più veloce e più colori. Si perde lasciando cadere troppe tessere in una sola ondata
- **Difficoltà:** Facile (5 tessere perse concesse per ondata, nastro lento, un colore in meno), Normale (3), Difficile (2, nastro veloce, un colore in più); record separati per ogni difficoltà
- **Comandi:** `←` `→` sposta la paletta · `Spazio` o `↓` lancia nel cassone · `↑` rilancia sul nastro · `P` pausa · col mouse: clic sul nastro per spostarti, clic su un cassone per lanciarci la tessera
- **Touch:** levetta (su per rilanciare) e pulsante LANCIA, oppure tocca direttamente il nastro o un cassone

Per giocare apri `games/rampa-dei-colori/index.html` nel browser.

### 🧲 Raggio Traente — `games/raggio-traente/index.html`

Astronave a gravità in stile *Thrust*. Scendi con la tua navicella nelle caverne di un pianeta, aggancia la sfera di energia posata sul suo piedistallo e riportala fuori, oltre la linea tratteggiata nel cielo. La gravità ti tira sempre giù e la sfera appesa a un'asta rigida dondola sotto la nave: bisogna guidare con delicatezza.

- **Volo:** ruoti la nave e accendi il motore, che spinge nella direzione del muso. Con la sfera agganciata la nave è più pesante e sale più lentamente
- **Raggio traente:** passa lentamente poco sopra la sfera e si aggancia da sola. Stando sopra un serbatoio FUEL fai il pieno (300 punti a serbatoio vuotato). Senza carburante la nave precipita; ogni nave nuova porta comunque una piccola riserva
- **Pericoli:** le rocce e i cannoni sulle pareti. Un cannone che ti ha nel mirino si illumina un attimo prima di sparare; abbatterlo vale 750. Sfiorare piano la roccia fa solo rimbalzare (su Facile e Normale), un urto deciso distrugge nave e sfera
- **Reattore:** ogni colpo zittisce i cannoni per qualche secondo; se lo distruggi, parte il conto alla rovescia e devi scappare prima che il pianeta esploda (3.000, e la missione vale anche senza sfera)
- **Pianeti:** 6 caverne sempre più profonde e armate, poi si ricomincia con la gravità più forte e i cannoni più svelti. Sfera recuperata 2.000 + 500 per pianeta; nave extra ogni 10.000 punti
- **Difficoltà:** Facile (5 navi, cannoni lenti e imprecisi, gravità leggera, urti leggeri perdonati), Normale (4 navi), Difficile (3 navi, cannoni svelti e precisi, gravità forte, basta sfiorare la roccia); record separati per ogni difficoltà
- **Comandi:** `←` `→` ruota · `↑` motore · `Spazio`, `J` o `Z` spara (tieni premuto) · `P` pausa
- **Touch:** la levetta punta il muso dove vuoi, spinta fino in fondo accende anche il motore; pulsante FUOCO da tenere premuto

Per giocare apri `games/raggio-traente/index.html` nel browser.

### 🦁 Guardiano dello Zoo — `games/guardiano-dello-zoo/index.html`

Azione in stile *Zoo Keeper*. Gli animali chiusi nel recinto prendono a testate i mattoni del muro per scappare; tu sei il guardiano e corri lungo il muro per rimetterli a posto.

- **Il muro:** 48 mattoni. Ogni testata li incrina (l'orso vale doppio, l'elefante triplo) finché crollano, e da un varco l'animale scappa. Passando lungo il muro ripari ogni mattone davanti a te: 10 punti, 20 se era crollato
- **Animali in fuga:** ti inseguono (senza mai essere veloci quanto te) e se ti prendono perdi una vita. Appena usciti dal varco restano un attimo frastornati. Con il salto li scavalchi (100 per ogni animale saltato)
- **Retino e frutta:** quando qualcuno è scappato, ogni tanto compare un retino: per qualche secondo acchiappi gli animali in fuga e li riporti nel recinto (300). La frutta dà punti extra
- **Round:** resisti fino allo scadere del tempo; 250 punti per ogni animale ancora nel recinto. Poi il recinto viene ricostruito e arrivano più animali, sempre più svelti: conigli e leoni, poi serpenti, orsi ed elefanti. Se ti prendono, gli animali in fuga vengono riportati dentro. Vita extra ogni 20.000 punti
- **Difficoltà:** Facile (5 vite, animali lenti, retini più frequenti), Normale (3 vite), Difficile (3 vite, animali svelti, mattoni più fragili); record separati per ogni difficoltà
- **Comandi:** frecce o `WASD` per correre · `Spazio`, `J` o `Z` salta · `P` pausa
- **Touch:** levetta per correre e pulsante SALTA

Per giocare apri `games/guardiano-dello-zoo/index.html` nel browser.

### 🦅 Fenice Spaziale — `games/fenice-spaziale/index.html`

Sparatutto a schermo fisso in stile *Phoenix*. Guidi un caccia in fondo allo schermo contro cinque ondate diverse, che poi ricominciano più veloci.

- **Lo stormo (ondate 1 e 2):** uccellini alieni in formazione che, a turno, si lanciano in picchiata ondeggiando e sparando. 20 punti in formazione, 80 in picchiata. Il secondo stormo è rosso e più svelto
- **Le fenici (ondate 3 e 4):** grandi uccelli che planano e ogni tanto scendono in picchiata. Solo un colpo al corpo le abbatte: le ali perdono pezzi ma ricrescono dopo un paio di secondi. Valgono da 100 a 800 punti, di più quanto più sono vicine
- **L'astronave madre (ondata 5):** scende lentamente sparando, scortata da qualche uccellino. Per colpire il pilota alieno devi scavare un buco nello scafo e nel nastro viola che gli gira sotto (10 punti a pezzo); colpirlo vale da 2.000 a 8.000 punti
- **Scudo:** per poco più di un secondo ti protegge da colpi e uccelli (quelli che ci sbattono contro esplodono), ma intanto non puoi muoverti né sparare; poi deve ricaricarsi
- **Difficoltà:** Facile (5 navi, nemici lenti che sparano poco, scudo che si ricarica in fretta), Normale (3 navi), Difficile (3 navi, nemici più svelti e aggressivi, scudo lento); record separati per ogni difficoltà. Nave extra ogni 10.000 punti
- **Comandi:** `←` `→` muoviti · `↓` scudo · `Spazio`, `J` o `Z` spara (tieni premuto) · `P` pausa
- **Touch:** levetta per muoverti (giù per lo scudo) e pulsante FUOCO da tenere premuto

Per giocare apri `games/fenice-spaziale/index.html` nel browser.

### 🎱 Colpo di Stecca — `games/colpo-di-stecca/index.html`

Biliardo a buche da sala giochi, in stile *Side Pocket*. Sul tavolo ci sono nove bilie numerate disposte a rombo; lo scopo è mandarle tutte in buca, un tavolo dopo l'altro, prima di finire i colpi.

- **Colpi:** si parte con un certo numero di colpi. Una steccata che non manda niente in buca, o la bianca in buca (che poi torna sul tavolo), costa un colpo. La prima steccata di ogni tavolo, quella che spacca il rombo, è gratis
- **Punti:** ogni bilia vale 50 × il suo numero. Se imbuchi la bilia col numero più basso rimasta, i punti del colpo raddoppiano; più bilie nello stesso colpo valgono 500 in più ciascuna, e ogni colpo buono di una serie aggiunge 100
- **Colpi extra:** uno ogni 2 colpi buoni di fila (3 a Difficile), e tre a ogni tavolo pulito, che vale anche 1.000 × tavolo + 300 per ogni colpo rimasto
- **Mira:** la traiettoria tratteggiata mostra dove va la bianca. A Facile si vedono anche la bilia fantasma nel punto d'impatto, dove andrà la bilia colpita e dove scivolerà la bianca; a Normale la traiettoria arriva fino all'impatto; a Difficile se ne vede solo un pezzetto
- **Difficoltà:** Facile (10 colpi), Normale (7), Difficile (6); record separati per ogni difficoltà
- **2 giocatori:** sfida a turno sullo stesso dispositivo, su 3 tavoli. Chi manda in buca una bilia tira ancora; una steccata a vuoto o la bianca in buca passano la stecca all'altro (in alto si vede chi è di turno, e la stecca prende il suo colore). I punti delle bilie sono gli stessi, chi pulisce un tavolo prende 1.000 punti e la spaccata si alterna. Prima di iniziare scegli come si vince: **più punti** (vince chi ne ha di più dopo i 3 tavoli, a parità contano i tavoli) oppure **più tavoli** (al meglio dei 3: chi ne pulisce 2 ha vinto, a parità contano i punti); la scelta resta memorizzata e in basso durante la partita si vede quale regola vale. La difficoltà sceglie solo l'aiuto alla mira, e in 2 giocatori non si registrano record
- **Comandi:** `←` `→` gira la stecca (un tocco breve la sposta di circa un grado, tenendo premuto gira sempre più svelta) · `↑` `↓` mira fine · clic o trascina sul tavolo per puntare lì (cliccando su una bilia la stecca punta esattamente al suo centro) · tieni premuto `Spazio` (la potenza va su e giù) e lascialo per tirare · `P` pausa
- **Touch:** tocca il tavolo e trascina il dito: la stecca segue il dito (toccando una bilia punta al suo centro); levetta a destra e sinistra per girarla, su e giù per la mira fine (anche con le frecce); tieni premuto TIRA e lascialo per tirare

Per giocare apri `games/colpo-di-stecca/index.html` nel browser.

### 🪨 Rocce e Diamanti — `games/rocce-e-diamanti/index.html`

Rompicapo d'azione in stile *Boulder Dash*. Un minatore col caschetto scava nella terra di una caverna piena di massi e diamanti: per aprire l'uscita deve raccoglierne abbastanza prima che scada il tempo. Ogni caverna è grande più dello schermo, che la segue scorrendo.

- **Massi e diamanti:** cadono appena non hanno più terra sotto e rotolano giù da altri massi, diamanti e muri di mattoni. Un masso che ti cade in testa ti schiaccia: se ci passi sotto e poi scendi, scansati subito di lato! Puoi spingere un masso di lato se dietro c'è spazio vuoto
- **Lucciole e farfalle:** girano lungo le pareti delle loro tane; se le tocchi esplodono. Fai cadere loro addosso un masso: la lucciola esplode e basta, la farfalla diventa nove diamanti
- **Ameba:** in alcune caverne una massa verde cresce nella terra. Se resta chiusa si trasforma in diamanti, se diventa troppo grande in un mucchio di massi
- **Uscita:** quando hai i diamanti che servono, la porta nel muro comincia a lampeggiare; i diamanti raccolti dopo valgono il doppio, e ogni secondo avanzato 10 punti. Vita extra ogni 5.000 punti
- **Caverne:** ognuna è sempre la stessa, sempre più piena di massi, lucciole e farfalle; se perdi una vita la caverna ricomincia da capo
- **Difficoltà:** Facile (5 vite, più tempo, servono meno diamanti, la caverna si muove più lenta), Normale (3 vite), Difficile (3 vite, meno tempo, più diamanti, caverna più svelta); record separati per ogni difficoltà
- **Comandi:** frecce o `WASD` per scavare · tieni `Spazio` e premi una freccia per afferrare ciò che hai accanto senza spostarti · `P` pausa
- **Touch:** levetta nelle quattro direzioni; tieni PRENDI e muovi la levetta per afferrare senza spostarti

Per giocare apri `games/rocce-e-diamanti/index.html` nel browser.

### 🍮 Sfida delle Gelatine — `games/sfida-delle-gelatine/index.html`

Puzzle a sfida in stile *Puyo Puyo*: due campi affiancati, il tuo a sinistra e quello del computer a destra. Nei campi cadono coppie di gelatine colorate, le stesse per entrambi.

- **Scoppi:** quattro o più gelatine dello stesso colore che si toccano (in orizzontale o in verticale) scoppiano, e quelle sopra cadono. Se cadendo formano un altro gruppo parte una **catena**: ogni anello vale molto più del precedente
- **Gelatine grigie:** ogni scoppio manda gelatine grigie nel campo del rivale, che piovono giù quando ha finito di posare la sua coppia (le icone sopra il campo avvisano di quante ne arrivano). Le tue catene annullano per prime quelle dirette a te. Una gelatina grigia sparisce solo se accanto scoppia un gruppo
- **Sconfitta:** perde chi riempie la casella di partenza (quella segnata con la X in cima al campo)
- **Rivali:** otto avversari sempre più svelti e capaci di preparare catene lunghe (Gelatino, Budino, Marmellata, Caramella, Meringa, Torrone, Panna Cotta e Re Tiramisù), poi si ricomincia. Ogni vittoria vale 2.000 × il numero della sfida; se perdi, consumi un cuore e rigiochi la sfida
- **Difficoltà:** Facile (3 cuori, rivali lenti e distratti), Normale (2 cuori), Difficile (1 cuore, rivali svelti che preparano catene lunghe); record separati per ogni difficoltà
- **Comandi:** `←` `→` sposta la coppia · `↓` falla scendere · `↑`, `X` o `Spazio` ruota · `Z` ruota all'indietro · `P` pausa
- **Touch:** levetta (giù per scendere, su per ruotare) e pulsante RUOTA

Per giocare apri `games/sfida-delle-gelatine/index.html` nel browser.

### 🖌️ Pennello Svelto — `games/pennello-svelto/index.html`

Labirinto da dipingere in stile *Amidar*. Un imbianchino col rullo corre lungo le linee di una griglia: ogni tratto che percorre da un incrocio all'altro resta dipinto di giallo, e quando un riquadro ha tutti i lati dipinti si riempie di colore. Le linee verticali cambiano da una fascia all'altra, quindi i riquadri hanno forme diverse, e ogni livello ha una griglia nuova.

- **Punti:** 10 per ogni tratto dipinto, 50 × livello per ogni riquadro riempito; griglia completata: 500 × livello + 200 per ogni salto avanzato
- **Guardiani:** scendono a zig-zag (lungo una linea fino al primo tratto verticale, un passo su o giù, poi avanti), e dal secondo livello (dal terzo su Facile, da subito su Difficile) uno gira di continuo lungo il bordo. Se ti prendono perdi una vita, ma i tratti dipinti restano
- **Salto:** per un attimo tutti i guardiani saltano e puoi passare sotto di loro; i salti sono pochi e si ricaricano a ogni vita
- **Quattro angoli:** riempi i riquadri dei quattro angoli e per qualche secondo i guardiani scappano, blu: acchiappali (200, 400, 800…)
- **Difficoltà:** Facile (5 vite, 5 salti, guardiani lenti), Normale (3 vite, 3 salti), Difficile (3 vite, 2 salti, guardiani svelti e più numerosi); record separati per ogni difficoltà. Vita extra ogni 25.000 punti
- **Comandi:** frecce o `WASD` per correre (tieni premuta in anticipo la direzione della prossima svolta) · `Spazio`, `J` o `Z` salta · `P` pausa
- **Touch:** levetta per correre e pulsante SALTA

Per giocare apri `games/pennello-svelto/index.html` nel browser.

### 💠 Castelli di Cristallo — `games/castelli-di-cristallo/index.html`

Raccogli-gemme isometrico in stile *Crystal Castles*. Un orsetto gira per castelli fatti di terrazze, torri, rampe e ponti su tre altezze, e deve raccogliere tutte le gemme sparse sui pavimenti. Le pareti possono nasconderlo alla vista: in quel caso se ne vede la sagoma in trasparenza.

- **I castelli:** sei castelli disegnati a mano (Il Cortile, Le Due Torri, Il Labirinto, La Fortezza, Le Scalinate, Il Ponte). Si sale e si scende solo dalle rampe; dopo il sesto si ricomincia con più nemici e più veloci
- **Nemici:** i mangiagemme puntano alle gemme e se le mangiano, e toccarli mentre masticano li elimina (500). Gli alberi maligni (dal primo castello) e le sfere di cristallo (dal secondo, dal terzo su Facile) ti inseguono lungo i corridoi: si scavalcano con un salto
- **Cappello magico:** uno per castello, in un punto fisso; per qualche secondo elimini chiunque tocchi (500, sfera 700, api 1.500). I nemici eliminati tornano dopo qualche secondo
- **Api:** se resti troppo in un castello (90 s su Facile, 70 s su Normale, 55 s su Difficile) arriva uno sciame di api che vola sopra muri e buchi e non si può saltare. Con le api ricompare il cappello magico, se l'avevi già usato
- **Punti:** 10 per gemma; l'ultima gemma del castello vale da 1.000 in su (cresce col castello, fino a 5.000); castello perfetto (nessuna gemma mangiata) 2.000. Vita extra ogni 15.000 punti
- **Difficoltà:** Facile (5 vite, nemici lenti, cappello lungo), Normale (3 vite), Difficile (3 vite, nemici svelti e più numerosi, cappello breve); record separati per ogni difficoltà
- **Comandi:** frecce o `WASD` per muoverti (le direzioni sono quelle dello schermo) · `Spazio`, `J` o `Z` salta · `P` pausa
- **Touch:** levetta per muoverti e pulsante SALTA

Per giocare apri `games/castelli-di-cristallo/index.html` nel browser.

### 🛩️ Mirino Stellare — `games/mirino-stellare/index.html`

Sparatutto a scorrimento verticale in stile *Xevious*. La nave sorvola una pianura aliena di boschi, fiumi e strade con due armi: il cannone spara da solo verso l'alto contro i velivoli, le bombe cadono sul punto indicato dal mirino davanti alla nave e colpiscono solo ciò che sta a terra.

- **Il mirino:** diventa rosso quando sotto c'è qualcosa da bombardare, anche dove non si vede nulla: in ogni area c'è una torre nascosta che compare solo quando la colpisci (2.000). Si sgancia una bomba alla volta
- **Velivoli:** anelli che scendono e scappano di lato (30), caccia che si fermano a sparare (50), falchi che piombano dai lati (100, dall'area 2) e inseguitori che ti puntano (70, dall'area 3)
- **A terra:** piramidi (100), radar (200), torrette che sparano (300), blindati che pattugliano le strade (800, dall'area 2), carri che scappano quando il mirino si avvicina (1.500, dall'area 2) e fortini che sparano a ventaglio (1.000, dall'area 3)
- **Nave madre:** verso la fine di ogni area passa lentamente sopra la pianura con quattro cannoni (300 l'uno): bombardane il nucleo al centro per distruggerla tutta (4.000). Se la lasci passare, l'area continua
- **Aree:** i colpi nemici diventano più veloci e più frequenti a ogni area. Vita extra ogni 20.000 punti
- **Difficoltà:** Facile (5 vite, colpi nemici lenti e rari), Normale (3 vite), Difficile (3 vite, colpi veloci e più nemici); record separati per ogni difficoltà
- **Comandi:** frecce o `WASD` per volare (il cannone spara da solo) · `Spazio`, `X`, `J` o `Z` bomba · `P` pausa
- **Touch:** levetta per volare e pulsante BOMBA

Per giocare apri `games/mirino-stellare/index.html` nel browser.

### 💀 Stella Maligna — `games/stella-maligna/index.html`

Caccia nello spazio in stile *Sinistar*. La nave vola in un settore di spazio che si ripete ai bordi, pieno di planetoidi. Gli operai alieni ne estraggono cristalli e li portano in un cantiere dove costruiscono pezzo dopo pezzo la Stella Maligna, un teschio gigante: quando è completa si sveglia, ti insulta e ti dà la caccia.

- **Cristalli e bombe:** il cannone spara da solo; colpendo un planetoide ogni tanto se ne stacca un cristallo (200). Ogni cristallo raccolto diventa una bomba stellare (massimo 20)
- **Bombe stellari:** inseguono la Stella da sole e ne staccano un pezzo a colpo (500), anche mentre è ancora in costruzione. Operai e guerrieri che si mettono in mezzo le intercettano. I colpi normali rimbalzano sulla Stella
- **La Stella:** si completa con i cristalli portati dagli operai, e comunque da sola un pezzo ogni 12 secondi; gli operai la riparano anche quando è sveglia. Se ti tocca ti divora. Distrutta vale 15.000 × zona e si passa alla zona successiva, con una Stella più grande e veloce e più nemici
- **Nemici:** operai (150) che raccolgono e trasportano cristalli, guerrieri (500) che ti girano intorno e sparano; tornano dopo qualche secondo
- **Radar:** in alto a destra mostra planetoidi, cristalli, nemici e la Stella; una freccia sul bordo dello schermo indica dov'è la Stella
- **Difficoltà:** Facile (5 vite, Stella più lenta, nemici che sparano poco), Normale (3 vite), Difficile (3 vite, Stella veloce, più nemici e più colpi); record separati per ogni difficoltà. Vita extra ogni 20.000 punti
- **Comandi:** frecce o `WASD` per volare (la nave si gira nella direzione indicata e il cannone spara da solo) · `Spazio`, `X`, `J` o `Z` bomba stellare · `P` pausa
- **Touch:** levetta per volare e pulsante BOMBA

Per giocare apri `games/stella-maligna/index.html` nel browser.

### 🏺 Tomba del Faraone — `games/tomba-del-faraone/index.html`

Labirinto a scorrimento in stile *Tutankham*. Un esploratore entra in una tomba egizia che scorre in orizzontale: corridoi di arenaria con geroglifici e torce, tesori nei vicoli ciechi e, verso il fondo, la chiave che apre la porta d'uscita. Ogni tomba è un labirinto nuovo, più lungo del precedente.

- **Il fucile:** spara solo a destra e a sinistra, nella direzione in cui guardi (puoi girarti senza muoverti). Nei corridoi verticali sei scoperto
- **Il lampo:** elimina tutte le creature sullo schermo e blocca per un po' le tane vicine; uno per vita (due su Facile)
- **Il tempo:** ogni tomba ha il suo tempo; quando finisce il fucile s'inceppa e resta solo il lampo. Il tempo avanzato vale 10 punti al secondo all'uscita
- **Creature:** escono dalle tane scavate nel pavimento quando ti avvicini: cobra (100), pipistrelli veloci e imprevedibili (200, dalla seconda tomba), scorpioni che non mollano (150, dalla terza)
- **Tesori:** coppa 500, anello 800, scarabeo 1.000, corona 1.500, maschera 2.000 · chiave 1.000 · uscita 1.000 × tomba
- **Punti di ripartenza:** i simboli ankh lungo il percorso; se perdi una vita riparti dall'ultimo che hai superato. Vita extra ogni 20.000 punti
- **Difficoltà:** Facile (5 vite, creature lente e rare, 2 lampi, più tempo), Normale (3 vite, 1 lampo), Difficile (3 vite, creature svelte e numerose, meno tempo); record separati per ogni difficoltà
- **Comandi:** frecce o `WASD` per muoverti · `Spazio`, `J` o `Z` spara (tenendo premuto spara di continuo) · `X` o `K` lampo · `P` pausa
- **Touch:** levetta per muoverti, pulsanti FUOCO e LAMPO

Per giocare apri `games/tomba-del-faraone/index.html` nel browser.

### 🌅 Orizzonte di Fuoco — `games/orizzonte-di-fuoco/index.html`

Sparatutto in prospettiva in stile *Juno First*. La nave corre su una griglia luminosa che si perde all'orizzonte: le ondate nemiche arrivano dal fondo, piccole e lontane, e diventano sempre più grandi man mano che si avvicinano. Puoi spostarti di lato, accelerare, frenare e anche tornare indietro per guadagnare tempo.

- **Nemici:** dischi che ondeggiano e, quando sono vicini, si lanciano nella tua corsia (100); falchi che restano sospesi davanti a te e poi si tuffano (150); torri corazzate che resistono a 4 colpi e sparano a ventaglio (500, dalla seconda ondata); mine ferme sul terreno (50). Chi ti supera torna di nuovo dall'orizzonte
- **Astronauta:** ogni tanto ne compare uno sulla griglia; raccoglilo e per 6 secondi il tempo rallenta e ogni abbattimento vale il doppio del precedente (×2, ×4, ×8, fino a ×16)
- **Ondate:** finisce quando hai abbattuto tutti i velivoli (1.000 × ondata). A ogni ondata i nemici sono più numerosi, più veloci e sparano di più. Vita extra a 30.000 punti e poi ogni 50.000
- **Difficoltà:** Facile (5 vite, nemici lenti e meno colpi), Normale (3 vite), Difficile (3 vite, nemici svelti, molti più colpi); record separati per ogni difficoltà
- **Comandi:** frecce o `WASD` (destra/sinistra per spostarti, su per accelerare, giù per tornare indietro) · tieni premuto `Spazio`, `J`, `Z` o `X` per sparare · `P` pausa
- **Touch:** levetta per muoverti e regolare la velocità, tieni premuto FUOCO

Per giocare apri `games/orizzonte-di-fuoco/index.html` nel browser.

### 🏝️ Isola della Frutta — `games/isola-della-frutta/index.html`

Corsa a piattaforme in stile *Wonder Boy*. Un ragazzino attraversa di corsa un'isola tropicale fatta di prati, buche, gradini e piattaforme di legno. La vitalità (la barra in alto) cala di continuo: per andare avanti bisogna mangiare la frutta sparsa lungo il percorso.

- **Ostacoli:** buche (ci si cade), sassi (si inciampa e si perde vitalità), falò (dalla seconda isola) e gradini da saltare. Il salto è più alto se tieni premuto
- **Nemici:** lumache, api che volano basse (pericolose nei salti), rane che saltano verso di te (dalla seconda isola), ragni appesi al filo e cobra (dalla terza). Si scavalcano, oppure si abbattono con l'ascia
- **Uova:** si rompono toccandole. Dentro c'è l'ascia da lanciare (resta finché non perdi una vita), lo skateboard (corri più veloce e para un colpo), la fata (invincibile per 6 secondi, travolgi i nemici), un cesto di frutta (1.000 punti e vitalità piena)… oppure la melanzana, che per 8 secondi fa calare la vitalità tre volte più in fretta
- **Punti:** frutta 50–500, nemici 100–200; all'arrivo vitalità × 20 + 1.000 × isola. Ogni isola è nuova e più lunga. Vita extra ogni 20.000 punti
- **Ripartenze:** due bandierine lungo il percorso; se perdi una vita riparti dall'ultima toccata, con la vitalità piena
- **Difficoltà:** Facile (5 vite, vitalità che cala piano, nemici lenti), Normale (3 vite), Difficile (3 vite, vitalità che cala in fretta, più ostacoli); record separati per ogni difficoltà
- **Comandi:** frecce o `WASD` per correre · `Spazio`, `Z` o freccia su per saltare (tieni premuto per saltare più in alto) · `X` o `J` lancia l'ascia · `P` pausa
- **Touch:** levetta per correre, pulsanti SALTA e ASCIA

Per giocare apri `games/isola-della-frutta/index.html` nel browser.

### 🧙 Sotterranei del Mago — `games/sotterranei-del-mago/index.html`

Caccia nel labirinto in stile *Wizard of Wor*. Un guerriero entra nei sotterranei del Mago, un labirinto simmetrico di 11 × 6 celle diverso a ogni livello, e deve abbattere tutti i mostri. Spara nelle quattro direzioni, ma un solo colpo alla volta, come nel cabinato originale.

- **Mostri:** sei Burwor blu (100) all'inizio; mentre cadono escono Garwor gialli (200) e Thorwor rossi (500), più veloci e decisi a darti la caccia. Garwor e Thorwor diventano invisibili a tratti (si rivedono solo quando sono vicinissimi); i mostri si illuminano un attimo prima di sparare lungo il corridoio
- **Radar:** sotto il labirinto mostra sempre la posizione di tutti i mostri, anche di quelli invisibili
- **Porte laterali:** a metà altezza, a sinistra e a destra; passando da una si esce dall'altra parte, e per qualche secondo si chiudono dietro di te
- **Worluk e Mago:** ripulito il sotterraneo arriva il Worluk, veloce, che cerca di scappare da una porta (1.000 se lo prendi). Dal terzo sotterraneo a volte compare il Mago, che sparisce e riappare in giro per il labirinto e spara (2.500)
- **Punti:** ogni sotterraneo ripulito vale 1.000 × sotterraneo; più resti dentro, più i mostri accelerano (si sente dal battito di sottofondo). Vita extra ogni 20.000 punti
- **Difficoltà:** Facile (5 vite, mostri lenti che sparano poco), Normale (3 vite), Difficile (3 vite, mostri svelti e più spari); record separati per ogni difficoltà
- **Comandi:** frecce o `WASD` per muoverti · `Spazio`, `J`, `Z` o `X` spara nella direzione in cui guardi · `P` pausa
- **Touch:** levetta per muoverti e pulsante FUOCO

Per giocare apri `games/sotterranei-del-mago/index.html` nel browser.

### 💘 Cuori dal Cielo — `games/cuori-dal-cielo/index.html`

Piattaforme in stile *Popeye*. Dal balcone di una casa sul porto una ragazza lancia cuori che scendono ondeggiando verso il mare; un marinaio gira per quattro pontili collegati da scale e deve prenderli tutti prima che affondino. Il layout delle scale cambia a ogni livello e i pontili si attraversano da un lato all'altro.

- **I cuori:** valgono di più se li prendi in alto (100 dal molo, 300, 500, 800 sui pontili più alti). Uno che cade in acqua resta a galla qualche secondo (dal molo puoi ancora salvarlo, 50); se affonda perdi una vita. Prendine il numero richiesto per passare livello
- **Il bullo:** ti insegue per pontili e scale; se ti tocca perdi una vita, e se sei proprio sopra o sotto di lui carica un pugno attraverso il pavimento (il punto colpito si illumina prima). Un tuo pugno lo stordisce per un attimo
- **Spinaci:** una lattina per livello; per qualche secondo il bullo scappa e se lo prendi vola in mare (3.000), poi torna dall'alto. Finire un livello senza spinaci vale 1.500 in più
- **La strega:** dal secondo livello compare sul bordo di un pontile e tira bottiglie lungo il pavimento: respingile a pugni (100) o colpisci lei (500) e se ne va
- **Difficoltà:** Facile (5 vite, bullo lento, i cuori affondano piano), Normale (3 vite), Difficile (3 vite, bullo svelto, più cuori insieme e affondano prima); record separati per ogni difficoltà. Vita extra ogni 20.000 punti
- **Comandi:** frecce o `WASD` (su e giù sulle scale) · `Spazio`, `J`, `Z` o `X` per il pugno · `P` pausa
- **Touch:** levetta per camminare e salire, pulsante PUGNO

Per giocare apri `games/cuori-dal-cielo/index.html` nel browser.

### 🧼 Bolla Pulita — `games/bolla-pulita/index.html`

Arcade in stile *Bubbles*. Sei una bolla di sapone che scivola in un lavandino visto dall'alto, con il vortice dello scarico che ti tira verso il centro. Mangiando lo sporco diventi più grande, e quando hai ripulito tutto lo scarico si apre: tuffati dentro per passare al lavandino successivo.

- **Lo sporco:** briciole (10), macchie di grasso (20) e formiche che camminano (50). Ogni boccone ti fa crescere: la bolla passa da piccola a media, grande e gigante (i cerchi nell'HUD), e da grande le spuntano gli occhi
- **Scarafaggi:** escono dallo scarico (prima si vede la testa) e ti inseguono finché sei piccola; da grande scappano loro e li schiacci (300)
- **Spazzole e lamette:** la spazzola attraversa il lavandino pulendo lo sporco al posto tuo e ti scoppia finché non sei grande (200); la lametta gira impazzita e rimbalza sui bordi, e si schiaccia solo da gigante (500). Le spugne (dal terzo lavandino) ti respingono finché sei piccola, poi le schiacci (100)
- **Scatto:** uno slancio veloce nella direzione della levetta, poi si ricarica (barra gialla nell'HUD)
- **Lo scarico:** finché c'è sporco la grata è chiusa; ripulito il lavandino entri e prendi 1.000 × il numero del lavandino più 10 per boccone mangiato. Se scoppi rinasci lontano dai nemici, di una taglia più piccola
- **Difficoltà:** Facile (5 vite, scarafaggi lenti e pochi, vortice debole), Normale (3 vite), Difficile (3 vite, scarafaggi più veloci e numerosi, lamette prima); record separati per ogni difficoltà. Vita extra ogni 30.000 punti
- **Comandi:** frecce o `WASD` per scivolare · `Spazio`, `J` o `Z` per lo scatto · `P` pausa
- **Touch:** levetta per scivolare, pulsante SCATTO

Per giocare apri `games/bolla-pulita/index.html` nel browser.

### 🍦 Corsa al Gelato — `games/corsa-al-gelato/index.html`

Battaglia di cibo in stile *Food Fight*. In fondo a una piazza c'è un cono gelato che si scioglie; per prenderlo bisogna prima liberarlo dalla campana di vetro centrando abbastanza cuochi, che escono dai tombini, ti inseguono e ti tirano addosso di tutto.

- **Il cibo:** passando su un mucchio con le mani vuote prendi 3 colpi di quel tipo e li lanci nella direzione in cui guardi. Il pomodoro è veloce, la torta è grossa e facile da far arrivare, l'anguria trapassa più cuochi, i piselli partono a ventaglio. Quando il cibo scarseggia arrivano nuovi vassoi
- **I cuochi:** 100 punti a colpo, che salgono se ne prendi tanti di fila; un cuoco colpito torna nel tombino e poi riesce. Raccolgono anche loro il cibo e, quando alzano il braccio, stanno per tirare (mirando dove stai andando); i più svelti si scansano dai tuoi lanci. Colpire al volo il cibo di un cuoco vale 50
- **Tombini:** quando un tombino è aperto (bordo rosso, coperchio spostato) non camminarci sopra
- **Il gelato:** la campana si alza dopo un certo numero di cuochi colpiti (indicato sulla campana e nell'HUD, uno in più a ogni piazza); prendere il cono vale 1.000 più 50 per ogni secondo rimasto. Se si scioglie perdi una vita, ma i cuochi già colpiti restano contati
- **Difficoltà:** Facile (5 vite, cuochi lenti, pochi e con la mira scarsa, il gelato dura di più), Normale (3 vite), Difficile (3 vite, più cuochi, più svelti, mirano meglio e servono più colpi); record separati per ogni difficoltà. Vita extra ogni 30.000 punti
- **Comandi:** frecce o `WASD` per correre e mirare · `Spazio`, `J` o `Z` per lanciare · `P` pausa
- **Touch:** levetta per correre e mirare, pulsante LANCIA

Per giocare apri `games/corsa-al-gelato/index.html` nel browser.

### 👨‍🚀 Panico Spaziale — `games/panico-spaziale/index.html`

Piattaforme in stile *Space Panic*. Una stazione spaziale di cinque piani collegati da scale è invasa dagli alieni, e l'astronauta non ha armi: solo una pala e una bombola d'ossigeno che si svuota.

- **Scavare:** tieni premuto SCAVA per aprire una buca nel pavimento davanti a te (non dove ci sono le scale e non sul piano più basso). L'astronauta ci passa sopra con cautela, gli alieni invece ci cadono dentro. Tenendo premuto davanti a una buca vuota la riempi di nuovo
- **Colpire:** un alieno intrappolato resta nella buca per qualche secondo (la barretta sopra di lui); premi SCAVA davanti a lui per farlo precipitare al piano di sotto. Se non lo colpisci in tempo esce, la buca si richiude e lui diventa più svelto per un po'
- **Gli alieni:** il rosso muore con una caduta (100), il verde deve cadere per due piani in tutto (300), il bianco per tre (500); i pallini gialli mostrano quanto sono già caduti. Scava buche una sopra l'altra per farli precipitare di più piani in un colpo (punti × piani). Chi cade schiaccia gli alieni che trova sotto (punti doppi)
- **Ossigeno:** se finisce perdi una vita; quando sta per finire gli alieni si agitano. Liberata la stazione, l'ossigeno rimasto vale 10 punti al secondo
- **Difficoltà:** Facile (5 vite, alieni lenti che restano a lungo nelle buche, tanto ossigeno), Normale (3 vite), Difficile (3 vite, alieni svelti che ti inseguono ed escono presto dalle buche, meno ossigeno); record separati per ogni difficoltà. Vita extra ogni 20.000 punti
- **Comandi:** frecce o `WASD` per camminare e salire le scale · tieni premuto `Spazio`, `J` o `Z` per scavare o riempire, premilo per colpire · `P` pausa
- **Touch:** levetta per camminare e salire, pulsante SCAVA

Per giocare apri `games/panico-spaziale/index.html` nel browser.

### ⛽ Ladri di Carburante — `games/ladri-di-carburante/index.html`

Difesa in grafica vettoriale in stile *Rip Off*. Al centro del deserto ci sono le ultime taniche di carburante; i predoni arrivano a ondate dai bordi, le agganciano e cercano di trascinarle fuori dallo schermo. Il tuo carro armato rinasce sempre: la partita finisce quando hai perso l'ultima tanica.

- **Il carro:** gira e avanza nella direzione della levetta (o delle frecce) e spara dal cannone; al massimo due colpi in volo alla volta
- **I predoni:** valgono 50 punti più 25 per ogni ondata. Se abbatti un predone mentre traina, la tanica resta dov'è (ma un altro può venire a prenderla). Avvicinandosi zigzagano, e a ogni ondata sono di più e più veloci
- **Armati e corazzati:** con il passare delle ondate alcuni predoni hanno il cannone e ti sparano se ti avvicini; quelli con il doppio scafo vanno colpiti due volte. Se ti colpiscono o ti speronano il carro esplode e rientra dopo un paio di secondi
- **Ondata pulita:** se non perdi nessuna tanica prendi 200 × il numero dell'ondata
- **Difficoltà:** Facile (10 taniche, predoni lenti che sparano poco e crescono piano), Normale (8 taniche), Difficile (6 taniche, predoni svelti, armati e corazzati prima, mira migliore); record separati per ogni difficoltà
- **Comandi:** frecce o `WASD` per guidare · `Spazio`, `J` o `Z` per sparare (tieni premuto per sparare di continuo) · `P` pausa
- **Touch:** levetta per guidare, pulsante FUOCO

Per giocare apri `games/ladri-di-carburante/index.html` nel browser.

### 🤡 Monociclo Matto — `games/monociclo-matto/index.html`

Arcade in stile *Kickman*. Sotto il tendone del circo un clown pedala avanti e indietro sul monociclo, mentre dall'alto scendono palloncini da prendere sulla testa e impilare uno sull'altro.

- **La pila:** ogni palloncino preso vale 10 × l'altezza della pila (fino a 11; oltre, 100 a palloncino). Più è alta più vale, ma ondeggia quando acceleri, e il punto dove atterra il prossimo (la lineetta sopra la pila) si sposta
- **Il calcio:** un palloncino che ti sfugge si può rilanciare in alto con un calcio quando è basso vicino ai piedi (30 punti); poi ricade e puoi prenderlo. Se tocca terra scoppia e perdi una vita
- **Gli spilli:** dal secondo numero cadono spilli (con una linea che mostra dove arriveranno): se colpiscono la pila bucano il palloncino in cima, se ti cadono in testa perdi una vita
- **Il numero:** a ogni numero i palloncini sono di più, più veloci e ne cadono di più insieme. A fine numero ogni palloncino in pila vale 100 × il numero
- **Difficoltà:** Facile (5 vite, palloncini lenti e pochi insieme, spilli rari), Normale (3 vite), Difficile (3 vite, palloncini svelti e numerosi, tanti spilli); record separati per ogni difficoltà. Vita extra ogni 20.000 punti
- **Comandi:** frecce o `A` `D` per pedalare · `Spazio`, `J`, `Z` o `↑` per il calcio · `P` pausa
- **Touch:** levetta a destra e sinistra per pedalare, pulsante CALCIO

Per giocare apri `games/monociclo-matto/index.html` nel browser.

### 🏹 Stanze del Tesoro — `games/stanze-del-tesoro/index.html`

Avventura in stile *Venture*. Ogni sotterraneo ha quattro stanze (la sala dei serpenti, la cripta degli scheletri, la tana dei ragni e il covo dei goblin), ognuna con un tesoro. Dalla mappa del sotterraneo si entra nelle stanze dalle porte; dentro la visuale si ingrandisce.

- **I corridoi:** sulla mappa girano i guardiani, verdi e voraci: non si possono abbattere, ti inseguono se ti avvicini e ti toccano per una vita. Entra in una stanza camminando nella sua porta
- **Le stanze:** prendi il tesoro (300 + 100 per sotterraneo) e abbatti i mostri con l'arco: una sola freccia alla volta, tirata nella direzione in cui guardi. Un mostro vale 100, 200 se l'abbatti dopo aver preso il tesoro; ripulire tutta la stanza vale 500. I mostri abbattuti restano a terra per qualche secondo e scottano: non toccarli
- **Il guardiano:** se resti troppo in una stanza (la barra in alto) un guardiano entra passando attraverso i muri e ti dà la caccia: esci dalla porta
- **Il sotterraneo:** con tutti e quattro i tesori si scende al sotterraneo successivo (bonus 1.000 × sotterraneo), con mostri più numerosi e veloci; le mappe si alternano. I tesori presi restano presi anche se perdi una vita
- **Difficoltà:** Facile (5 vite, mostri lenti e meno numerosi, il guardiano arriva tardi), Normale (3 vite), Difficile (3 vite, mostri svelti e numerosi, il guardiano arriva presto); record separati per ogni difficoltà. Vita extra a 20.000 punti e poi ogni 40.000
- **Comandi:** frecce o `WASD` per camminare · `Spazio`, `J` o `Z` per tirare · `P` pausa
- **Touch:** levetta per camminare, pulsante FRECCIA

Per giocare apri `games/stanze-del-tesoro/index.html` nel browser.

### 🪂 Biplano Ribelle — `games/biplano-ribelle/index.html`

Sparatutto a scorrimento orizzontale in stile *Sky Kid*. Un piccolo biplano attraversa campagne, colline e villaggi nemici; la mitragliatrice spara da sola in avanti e il compito del pilota è schivare, scegliere la quota e portare a termine la missione.

- **La gran volta:** il pulsante GIRO fa compiere al biplano un giro della morte: durante la volta i colpi nemici non lo toccano (gli scontri sì) e non spara. Toccare terra è fatale
- **I nemici:** caccia che arrivano a ondate ondeggiando (100), bombardieri che scendono in picchiata verso di te (150) e, a terra, la contraerea che lampeggia prima di sparare (200: si abbatte volando basso davanti a lei)
- **La missione:** a metà percorso c'è una bomba su una piazzola: passaci sopra volando basso per caricarla. Da quel momento il pulsante GIRO la sgancia; la bomba cade in avanti, e se centra la fabbrica nemica (l'obiettivo vicino alla fine) vale 2.000 + 500 per missione. Se perdi una vita con la bomba a bordo, la ritrovi al rientro
- **Le missioni:** ogni missione è più lunga e con più nemici, più veloci e che sparano più spesso; la barra in alto mostra dove sono la bomba e l'obiettivo
- **Difficoltà:** Facile (5 vite, nemici lenti che sparano poco), Normale (3 vite), Difficile (3 vite, nemici svelti e numerosi, contraerea più precisa); record separati per ogni difficoltà. Vita extra a 20.000 punti e poi ogni 25.000
- **Comandi:** frecce o `WASD` per volare · `Spazio`, `J` o `Z` per la gran volta o per sganciare · `P` pausa
- **Touch:** levetta per volare, pulsante GIRO

Per giocare apri `games/biplano-ribelle/index.html` nel browser.

### 🏔️ Vetta Ghiacciata — `games/vetta-ghiacciata/index.html`

Arrampicata in stile *Ice Climber*. Uno scalatore col martello deve arrivare in cima alla montagna, piano dopo piano; la visuale sale insieme a lui e non torna indietro.

- **Il ghiaccio:** saltando sotto un blocco di ghiaccio lo rompi con la testa (10 punti) e apri un buco: salta di nuovo per passare al piano di sopra (chi sale da un buco largo un blocco atterra sul bordo più vicino). La roccia marrone non si rompe
- **Le foche:** girano per i piani e, quando trovano un buco, lo richiudono spingendoci dentro un blocco nuovo. Se rompi il ghiaccio sotto una foca, cade al piano di sotto. Toccarle costa una vita; con la mazza le mandi via (400)
- **Gli uccelli:** dal terzo piano scendono in picchiata verso di te; la mazza li abbatte (300)
- **Le cadute:** se cadi più in basso del fondo dello schermo perdi una vita e riparti dal piano più basso ancora visibile
- **La vetta:** in cima c'è un tetto di roccia con qualche varco e la bandiera: arrivarci vale 3.000 più un bonus per il tempo. Ogni montagna ha più piani della precedente (fino a 14)
- **Difficoltà:** Facile (5 vite, foche lente e pochi uccelli), Normale (3 vite), Difficile (3 vite, foche svelte e numerose, tanti uccelli); record separati per ogni difficoltà. Vita extra a 20.000 punti e poi ogni 30.000
- **Comandi:** frecce o `A` `D` per camminare · `Spazio`, `W`, `↑` o `J` per saltare · `X`, `K` o `Z` per la mazza · `P` pausa
- **Touch:** levetta per camminare, pulsanti SALTA e MAZZA

Per giocare apri `games/vetta-ghiacciata/index.html` nel browser.

### 🤸 Acrobati in Altalena — `games/acrobati-in-altalena/index.html`

Arcade in stile *Circus*. Sotto il tendone ci sono due acrobati e un'altalena: uno vola in alto scoppiando i palloncini, l'altro aspetta seduto sull'estremità bassa. Si controlla solo l'altalena, spostandola a destra e a sinistra.

- **L'atterraggio:** chi ricade deve atterrare sulla metà alzata dell'altalena: l'asse si ribalta e lancia in aria il compagno. Più vicino alla punta atterri, più alto vola il compagno; vicino al centro il lancio è più basso. Se atterri sul lato del compagno o per terra perdi un acrobata
- **I palloncini:** tre file che scorrono in direzioni diverse: blu 30, gialli 20, rossi 10. Una fila completata vale 500, 300 o 200 × il numero e si riempie di nuovo
- **I numeri:** ogni tre file completate si passa al numero successivo: palloncini più veloci, gravità più forte e rimbalzi laterali più larghi. Gli acrobati rimbalzano sulle pareti del tendone
- **Difficoltà:** Facile (5 acrobati, voli più lenti, altalena più tollerante), Normale (3 acrobati), Difficile (3 acrobati, voli svelti, rimbalzi larghi e nessun margine); record separati per ogni difficoltà. Acrobata extra a 10.000 punti e poi ogni 15.000
- **Comandi:** frecce o `A` `D` per spostare l'altalena · `P` pausa
- **Touch:** levetta a destra e sinistra

Per giocare apri `games/acrobati-in-altalena/index.html` nel browser.

### ⛄ Palle di Neve — `games/palle-di-neve/index.html`

Piattaforme a schermo fisso in stile *Snow Bros*. Un pupazzo di neve affronta i mostri di una torre piano per piano; per passare al piano successivo bisogna eliminarli tutti.

- **La neve:** con NEVE il pupazzo tira un fiocco davanti a sé (10 punti). Ogni colpo copre il mostro di uno strato: con due strati resta bloccato e innocuo, con quattro diventa una palla di neve. Se lo lasci stare la neve si scioglie e torna a camminare (la palla lampeggia quando sta per sciogliersi)
- **Il calcio:** davanti a una palla di neve, NEVE la calcia: rotola nella direzione in cui guardi, cade giù dai bordi dei piani, rimbalza sulle pareti e travolge ogni mostro che incontra (1.000, 2.000, 4.000, 8.000… per i mostri presi in fila). Sul piano terra si rompe alla prima parete (500). Ogni mostro lascia un frutto da raccogliere (200-800). Camminando contro una palla la spingi piano
- **I mostri:** diavoletti che girano per i piani, rane che saltano al piano di sopra, draghetti che sputano fiamme lungo il loro piano. Anche loro scendono e salgono per inseguirti
- **La zucca:** se resti troppo su un piano (la barra in alto) arriva una zucca invincibile che attraversa tutto e ti insegue. Finire in fretta dà un bonus
- **Movimento:** si salta attraverso le piattaforme dal basso; con giù + SALTA si scende da una piattaforma. I piani si alternano fra cinque schemi
- **Difficoltà:** Facile (5 vite, mostri lenti e uno in meno, la neve si scioglie piano), Normale (3 vite, un mostro in più), Difficile (3 vite, due mostri in più e più svelti, draghetti già dal secondo piano, la zucca arriva prima); record separati per ogni difficoltà. Vita extra a 30.000 punti e poi ogni 40.000
- **Comandi:** frecce o `A` `D` per camminare · `Spazio`, `W`, `↑` o `J` per saltare (con `↓` scendi da una piattaforma) · `X`, `K` o `Z` per la neve e il calcio · `P` pausa
- **Touch:** levetta (o frecce) per camminare, pulsanti SALTA e NEVE

Per giocare apri `games/palle-di-neve/index.html` nel browser.

### ⛷️ Coppa delle Nevi — `games/coppa-delle-nevi/index.html`

Sci in stile *Alpine Ski*. Una coppa del mondo a tappe: ogni tappa ha tre prove, sempre nello stesso ordine, e la gara finisce quando in una prova scade il tempo.

- **Discesa libera:** la pista scende serpeggiando tra i boschi; si guida verso destra e sinistra, accucciati si va più forte e frenando a spazzaneve si rallenta (la velocità è in km/h). Alberi e rocce fanno cadere, e anche gli altri sciatori che scendono più piano; con SALTA si scavalcano rocce e sciatori (300). Le bandierine valgono 200, le gobbe frenano e fanno saltare, i trampolini fanno volare (250). 5 punti per ogni metro di discesa
- **Slalom gigante:** porte rosse e blu alternate da passare tra i due paletti: 100 punti la prima e 25 in più per ogni porta presa di fila (fino a 300). Una porta mancata toglie secondi al tempo, urtare un paletto fa perdere velocità
- **Salto dal trampolino:** visto di lato. Si scende lungo la rincorsa (giù per accucciarsi e prendere velocità) e si stacca con SALTA nella zona verde vicino al dente: più vicino al bordo, più lungo il volo. In aria il vento sbilancia il saltatore e la levetta lo rimette dritto (barra EQUILIBRIO): più si sta dritti, più si plana. Vicino alla neve compare ATTERRA!: premendo SALTA in quel momento si atterra in telemark (300). 10 punti al metro e fino a 200 di stile; chi atterra storto cade e prende metà dei punti. Il punto K è a 110 metri. Il salto non ha tempo limite
- **Tempo e tappe:** discesa e slalom hanno un tempo limite; all'arrivo ogni secondo avanzato vale 100 punti. A ogni tappa le piste si allungano e si stringono, ci sono più ostacoli, più porte e meno tempo, e tutti i punti valgono di più (×1,5 alla seconda tappa, ×2 alla terza…)
- **Difficoltà:** Facile (più tempo, porte larghe, meno ostacoli, vento leggero, porta mancata 2 secondi), Normale (porta mancata 3 secondi), Difficile (tempo stretto, porte strette, più ostacoli, sciatori più svelti, vento forte, porta mancata 4 secondi); record separati per ogni difficoltà
- **Comandi:** `←` `→` o `A` `D` per curvare · `↓` per accucciarsi, `↑` per frenare · `Spazio` o `J` per saltare (nel trampolino: staccare e atterrare in telemark; `←` `→` per l'equilibrio) · `P` pausa
- **Touch:** levetta (o frecce) per curvare, accucciarsi e frenare, pulsante SALTA

Per giocare apri `games/coppa-delle-nevi/index.html` nel browser.

### 🏐 Pallavolo da Spiaggia — `games/pallavolo-da-spiaggia/index.html`

Beach volley uno contro uno in stile *Arcade Volleyball*. Un torneo sulla sabbia contro sei avversari sempre più forti; dopo il sesto si ricomincia, con avversari ancora più svelti.

- **Il colpo:** il pallone rimbalza su di te, e il punto in cui ti tocca decide dove va: preso in pieno sopra la testa sale in un pallonetto, preso dal lato della rete parte teso e veloce (e passa sempre sopra la rete), preso dal lato opposto resta nella tua metà campo. L'ombra sulla sabbia aiuta a capire dove scende
- **Tre tocchi:** ogni squadra ha al massimo tre tocchi di fila (i pallini in alto); al quarto è fallo e il punto va all'avversario
- **Schiacciata:** in salto, vicino alla rete e con il pallone sopra la rete, SCHIACCIA lo spara giù nell'altro campo
- **Battuta:** chi vince il punto batte; SCHIACCIA (o SALTA) per battere, con `←` `→` la battuta è più corta o più lunga
- **Gli avversari:** Bruno il Bagnino, Sara la Surfista, Gino il Gelataio, Lola la Schiacciatrice, Max il Muro (salta a murare sotto rete) e Rita la Campionessa: ognuno più svelto, più preciso e più propenso a schiacciare del precedente
- **Partite:** a 7 punti con 2 di scarto. Punto vinto 100 (con una schiacciata 200, ace in battuta 300), partita vinta 1.000 più 100 per ogni punto di scarto; dalla seconda partita tutto vale di più. Alla prima partita persa il torneo finisce
- **Difficoltà:** Facile (puoi perdere una partita, avversari più lenti e imprecisi), Normale, Difficile (avversari più svelti, precisi e aggressivi sotto rete); record separati per ogni difficoltà
- **Comandi:** frecce o `A` `D` per correre · `Spazio`, `W`, `↑` o `J` per saltare · `X`, `K` o `Z` per schiacciare e battere · `P` pausa
- **Touch:** levetta (o frecce) per correre, pulsanti SALTA e SCHIACCIA

Per giocare apri `games/pallavolo-da-spiaggia/index.html` nel browser.

### 🎣 Gara di Pesca — `games/gara-di-pesca/index.html`

Pesca in stile *Fishing Derby*. Due pescatori, uno per pontile, si sfidano a chi tira su per primo 40 kg di pesce; vinta una gara arriva un rivale più bravo.

- **L'amo:** con la levetta (o le frecce) muovi l'amo in acqua. Toccando un pesce lo agganci; i pesci nuotano a file, e più sono in fondo più pesano: sardina 1 kg, sgombro 2, orata 3, spigola 4, ricciola 5, tonno 6. Dalla seconda gara in fondo può passare il pesce d'oro (10 kg), velocissimo
- **Tirare su:** col pesce all'amo la lenza sale da sola, piano; tenendo premuto MULINELLO sale molto più veloce. Il pesce si dibatte e trascina l'amo di lato, e i pesci pesanti salgono più lenti. Col pesce all'amo puoi ancora spostarlo di lato
- **Lo squalo:** nuota appena sotto la superficie e si avventa sui pesci che stanno per arrivare: se li raggiunge se li mangia (anche quelli del rivale). Aspetta che si allontani, poi riavvolgi in fretta
- **Le meduse:** dalla seconda gara; se toccano il tuo pesce lo fanno scappare, e se toccano l'amo vuoto lo scuotono per un attimo
- **I rivali:** Nonno Peppino, Zia Rosetta, Capitan Baffo, Lupo di Mare e Marina la Campionessa, ognuno più svelto, più preciso e più furbo con lo squalo; poi si ricomincia, ancora più bravi
- **Punti:** 100 per ogni kg pescato, gara vinta 500 più 20 per ogni kg di vantaggio; dalla seconda gara tutto vale di più. Alla prima gara persa la sfida finisce
- **Difficoltà:** Facile (puoi perdere una gara, rivali più lenti, squalo pigro, meno meduse), Normale, Difficile (rivali più svelti, squalo affamato, più meduse); record separati per ogni difficoltà
- **Comandi:** frecce o `W` `A` `S` `D` per muovere l'amo · tieni premuto `Spazio` o `J` per riavvolgere veloce · `P` pausa
- **Touch:** levetta (o frecce) per muovere l'amo, tieni premuto MULINELLO

Per giocare apri `games/gara-di-pesca/index.html` nel browser.

### 🕺 Pista da Ballo — `games/pista-da-ballo/index.html`

Gioco di ritmo in stile *Dance Dance Revolution*. Le frecce salgono lungo quattro corsie (← ↓ ↑ →) a tempo di musica: va premuta la direzione giusta quando ogni freccia arriva sulla sagoma in alto.

- **La musica:** tutte le canzoni sono suonate dal gioco stesso (batteria, basso, accordi) e la melodia suona esattamente sulle frecce, così si sente quando premere. Sei canzoni a serata (*Luci al Neon*, *Febbre del Sabato*, *Pioggia di Stelle*, *Ritmo Vulcano*, *Galassia Disco*, *Mezzanotte a Mille*) da 112 a 152 battiti al minuto; poi tornano, ancora più veloci. Le frecce cambiano a ogni partita
- **Le frecce:** rosse sul battito, blu a metà battito, gialle sui quarti; dalla seconda canzone arrivano anche due frecce insieme (sempre una coppia che si preme con una diagonale)
- **Precisione:** PERFETTO 300, OTTIMO 200, BENE 100; ogni freccia presa di fila aggiunge l'1% (fino al doppio), e dalla seconda canzone tutto vale di più
- **Energia:** ogni freccia mancata svuota la barra (sempre di più a ogni canzone), quelle prese bene la ricaricano; se si svuota la serata finisce. A fine canzone: voto da D a S, bonus, e 1.500 in più per la combo perfetta senza errori
- **Pausa:** la canzone riparte un attimo prima del punto in cui si era fermata
- **Difficoltà:** Facile (canzoni più lente, meno frecce, un errore costa poco), Normale, Difficile (canzoni più veloci, più frecce e salti, un errore costa caro); record separati per ogni difficoltà
- **Comandi:** frecce o `W` `A` `S` `D` · `P` pausa
- **Touch:** si spinge la levetta verso la freccia e si torna al centro tra una e l'altra; in diagonale si premono due frecce insieme. Con l'impostazione *frecce* della Sala Giochi la levetta diventa una croce, ancora più comoda per questo gioco

Per giocare apri `games/pista-da-ballo/index.html` nel browser.

### ⚾ Fuoricampo — `games/fuoricampo/index.html`

Baseball in battuta, visto da dietro casa base. Un campionato contro squadre sempre più forti: ogni partita è una rimonta, in cui bisogna fare più punti di quelli che gli avversari hanno già segnato.

- **Il lancio:** il lanciatore tira palle veloci, curve (che piegano di lato), cambi di velocità (più lenti, per ingannare) e palle che affondano all'ultimo; in alto a destra compaiono il tipo di lancio e la velocità. Il riquadro tratteggiato è la zona dello strike
- **La battuta:** il cerchio è il punto in cui passerà la mazza: con la levetta lo porti dove arriverà la palla e con BATTI colpisci. Il tempismo decide la direzione (presto = a sinistra, tardi = a destra, troppo presto o tardi = foul), il punto d'impatto l'altezza (mazza sopra la palla = rasoterra, sotto = palla alta, al centro = linea tesa). Più il colpo è pulito, più la palla va lontano
- **Il conteggio:** 3 strike e sei eliminato (anche se manchi la palla), 4 ball e vai in base; il foul conta come strike fino al secondo. Con 3 eliminati la ripresa finisce. Una palla che non è nel riquadro conviene lasciarla passare
- **Dopo il colpo:** il campo si vede dall'alto, con la palla in volo e i difensori che corrono; valida, doppio, triplo o fuoricampo fanno avanzare i corridori sulle basi. Il muro è a 100 metri sulle linee e a 122 al centro
- **La partita:** 3 riprese (4 a Facile) per superare i punti degli avversari; appena li superi hai vinto. In pareggio si gioca una ripresa supplementare
- **Le squadre:** Gabbiani di Rimini, Leoni di Nettuno, Volpi di Parma, Squali di Bologna, Tori di Grosseto e Draghi di San Marino, con lanciatori sempre più veloci e lanci sempre più vari; poi il campionato ricomincia, ancora più duro
- **Punti:** singolo 100, doppio 200, triplo 300, fuoricampo 500, ogni punto segnato 150, base ball 30; vittoria 1.000 più 300 per ogni punto di scarto; dalla seconda partita tutto vale di più
- **Difficoltà:** Facile (4 riprese, una partita di riserva, lanci più lenti, mazza più larga), Normale, Difficile (lanci più veloci, mazza più stretta); record separati per ogni difficoltà
- **Comandi:** frecce o `W` `A` `S` `D` per muovere la mazza · `Spazio` o `J` per battere · `P` pausa
- **Touch:** levetta (o frecce) per muovere la mazza, pulsante BATTI

Per giocare apri `games/fuoricampo/index.html` nel browser.

### 🗡️ Terra dei Mostri — `games/terra-dei-mostri/index.html`

Avventura a piattaforme in stile *Wonder Boy in Monster Land*. Un giovane eroe con una spada di legno attraversa sei terre invase dai mostri (Prati di Smeraldo, Bosco Oscuro, Grotte di Cristallo, Palude Nebbiosa, Vulcano Ardente e Castello del Drago); dopo l'ultima si ricomincia con mostri più forti.

- **Il viaggio:** si va verso destra camminando e saltando tra gradini, sporgenze e burroni; cadere in un burrone costa un cuore e si riparte dal bordo. Sulle sporgenze più alte ci sono monete
- **I mostri:** lumache, serpenti che saltano, pipistrelli che si tuffano, goblin che lanciano lance (dalla seconda zona) e scheletri robusti (dalla terza). Tutti si sconfiggono con la spada (anche le lance si possono spezzare al volo) e lasciano monete
- **La bottega:** a metà di ogni zona; ci si entra con su davanti alla porta. Spada (di ferro, d'argento, leggendaria: colpisce più forte), armatura (cotta, corazza, armatura d'oro: toglie danno), stivali (alati, di vento: più veloci e più alti), pozione (+2 cuori) e clessidra
- **La clessidra:** in alto a destra; quando si svuota perdi un cuore e si rigira. In bottega si può comprarne una nuova, e il tempo avanzato al guardiano vale punti
- **I guardiani:** in fondo a ogni zona, a turno il Ciclope (cammina verso di te e salta: all'atterraggio due onde corrono sul terreno, da saltare; colpito arretra un attimo) e il Drago (vola, sputa fuoco e ogni tanto scende in picchiata: è allora, o saltando, che si colpisce)
- **Cuori:** a metà (💔); i danni vanno da mezzo cuore a un cuore e mezzo, l'armatura li riduce
- **Punti:** 100 per ogni colpo che serve a battere un mostro, 10 per ogni moneta, 2.000 per zona a ogni guardiano, 1.000 per zona più il tempo avanzato a ogni zona liberata
- **Difficoltà:** Facile (7 cuori, clessidra lenta, botteghe meno care), Normale (5 cuori), Difficile (4 cuori, clessidra veloce, mostri più robusti e svelti, burroni un po' più larghi); record separati per ogni difficoltà
- **Comandi:** frecce o `A` `D` per camminare · `↑` o `W` davanti a una porta per entrare · `Spazio` o `J` per saltare · `X`, `K` o `Z` per la spada · in bottega `↑` `↓` per scegliere, `X` o `Invio` per comprare, `Spazio` per uscire · `P` pausa
- **Touch:** levetta (o frecce) per camminare e per entrare e scegliere in bottega, pulsanti SALTA e SPADA

Per giocare apri `games/terra-dei-mostri/index.html` nel browser.

### 👾 Invasori dallo Spazio — `games/invasori-dallo-spazio/index.html`

Sparatutto in stile *Space Invaders*, fedele all'originale del 1978. Cinquantacinque alieni in cinque file marciano a scatti da un lato all'altro dello schermo e scendono di un passo ogni volta che toccano il bordo.

- **La marcia:** la formazione si muove al ritmo di quattro note gravi, che accelerano insieme a lei: meno alieni restano, più vanno veloci (l'ultimo corre da una parte all'altra). Se arrivano in fondo, la Terra è invasa e la partita finisce
- **Il cannone:** si muove lungo il fondo e ha un solo colpo in volo alla volta; un colpo può anche scontrarsi con una bomba aliena e distruggerla
- **I bunker:** quattro ripari che si sbriciolano pezzo per pezzo sotto le bombe, sotto i tuoi colpi e sotto gli alieni che ci passano sopra; si ricostruiscono a ogni ondata
- **Le bombe:** tre tipi (a zig-zag, a pistone, rotanti), cadono dal fondo delle colonne e spesso proprio sopra il cannone
- **Il disco volante:** ogni tanto attraversa la fascia rossa in alto; vale 50, 100, 150 o 300 punti a seconda del numero di colpi sparati (come nell'originale: il 23° colpo e poi ogni 15° valgono 300)
- **Punti:** alieni in alto 30, in mezzo 20, in basso 10; un solo cannone in più, a 1.500 punti
- **Le ondate:** ognuna parte un po' più in basso della precedente, con alieni più svelti e bombe più fitte e veloci
- **Lo schermo:** nero con le fasce colorate delle pellicole trasparenti del cabinato originale (rossa in alto, verde in basso)
- **Difficoltà:** Facile (5 cannoni, marcia più lenta, meno bombe), Normale (3 cannoni, come nel 1978), Difficile (marcia più svelta, più bombe e più veloci); record separati per ogni difficoltà
- **Comandi:** frecce o `A` `D` per muovere il cannone · `Spazio`, `J`, `X` o `↑` per sparare · `P` pausa
- **Touch:** levetta (o frecce) per muovere il cannone, pulsante FUOCO (tenendolo premuto spara appena può)

Per giocare apri `games/invasori-dallo-spazio/index.html` nel browser.

### 🏓 Ping Elettronico — `games/ping-elettronico/index.html`

Tennis elettronico in stile *Pong* (1972), il gioco da cui sono nate le sale giochi: due racchette, una pallina quadrata, la rete tratteggiata e i punti a grandi cifre, bianchi su nero.

- **Il colpo:** la racchetta è divisa in otto parti, come nell'originale: al centro la pallina riparte dritta, verso i bordi sempre più storta. A ogni colpo va un po' più veloce, finché qualcuno non ci arriva più
- **Il torneo:** sei macchine, ognuna con il suo trucco: *Ping 72* (le regole del 1972), *Tele-Sport* (pallina più veloce), *Odissea* (un muro mobile in mezzo al campo), *Video-Duo* (due palline in gioco), *Mini-Max* (racchette più corte) e *Supremo* (tutto insieme); poi il torneo ricomincia con macchine più brave
- **Le partite:** a 7 punti; dopo ogni punto la pallina parte verso chi l'ha perso. Alla prima partita persa il torneo finisce
- **Punti:** 10 per ogni colpo, 100 per punto (più fino a 200 per gli scambi lunghi), partita vinta 1.000 più 200 per ogni punto di scarto; dalla seconda partita tutto vale di più
- **Difficoltà:** Facile (puoi perdere una partita, macchine più lente, pallina più calma), Normale, Difficile (macchine più svelte e precise, pallina più veloce); record separati per ogni difficoltà
- **Comandi:** frecce `↑` `↓` o `W` `S` · `P` pausa
- **Touch:** levetta (o frecce) su e giù

Per giocare apri `games/ping-elettronico/index.html` nel browser.

### 🍒 Ciliegie e Mele — `games/ciliegie-e-mele/index.html`

Azione nel sottosuolo in stile *Mr. Do!*. Un clown scava gallerie nella terra di un frutteto per raccogliere le ciliegie, mentre i mostri escono uno alla volta dalla tana al centro e lo inseguono lungo le gallerie.

- **Scavare:** il clown si muove a passi di una casella e lascia dietro di sé una galleria; nella terra va un po' più piano. I mostri camminano solo nelle gallerie, ma se non riescono a raggiungerti alcuni diventano *scavatori* blu e ti vengono incontro attraverso la terra
- **Le ciliegie:** quattro grappoli da otto; 50 punti l'una e 500 in più per otto di fila dallo stesso grappolo senza fermarsi. Raccoglierle tutte chiude il frutteto
- **Le mele:** scavando sotto una mela, appena ti sposti traballa e cade, schiacciando i mostri che incontra (1.000, 2.000, 4.000…) ma anche il clown, se è sotto. Se cade da più di un piano si rompe. Lungo una galleria si può spingere di lato
- **La palla magica:** lanciata nella direzione in cui guardi, rimbalza lungo le gallerie e abbatte il primo mostro che tocca (500); poi ricompare in mano dopo una pausa che si allunga a ogni mostro colpito (la barra PALLA in alto). Se non colpisce nessuno torna da sola
- **Il dolcetto:** quando dalla tana sono usciti tutti i mostri, al centro compare un dolcetto: mangiarlo vale 1.000 e blocca i mostri per qualche secondo
- **Fine del frutteto:** quando hai raccolto tutte le ciliegie o eliminato tutti i mostri; ogni frutteto ha un terreno di colore diverso, più mele e più mostri. Vita extra a 10.000 punti e poi ogni 20.000
- **Difficoltà:** Facile (5 vite, mostri più lenti e uno in meno, la palla torna prima), Normale (3 vite), Difficile (mostri più svelti e uno in più, scavatori più frequenti); record separati per ogni difficoltà
- **Comandi:** frecce o `W` `A` `S` `D` per scavare · `Spazio`, `J` o `X` per lanciare la palla · `P` pausa
- **Touch:** levetta (o frecce) nelle quattro direzioni, pulsante PALLA

Per giocare apri `games/ciliegie-e-mele/index.html` nel browser.

### 🛸 Capsule Galattiche — `games/capsule-galattiche/index.html`

Sparatutto a scorrimento orizzontale in stile *Gradius*, con la sua celebre barra delle armi. La nave vola tra montagne, caverne di ghiaccio e basi nemiche, fino alla grande corazzata di fine missione.

- **La barra delle armi:** in basso ci sono sei caselle: VELOCITÀ, MISSILE, DOPPIO, LASER, OPZIONE e ?. Ogni capsula arancione raccolta sposta la luce di una casella; con POTERE prendi l'arma illuminata e la luce si spegne. Conviene aspettare di arrivare all'arma che serve
- **Le armi:** velocità (fino a 5 livelli) · missile (scende in diagonale e poi corre lungo il terreno, ottimo contro i cannoni) · doppio (un secondo colpo in diagonale verso l'alto) · laser (un raggio lungo che trapassa i nemici; doppio e laser si escludono) · opzione (fino a 4 sfere arancioni che seguono la scia della nave e sparano con lei) · ? (uno scudo sul muso che assorbe colpi e urti)
- **Le capsule:** le lasciano le squadriglie di sei abbattute per intero e i nemici rossi
- **I nemici:** squadriglie a girandola, volanti che ondeggiano, cannoni sul terreno e sul soffitto, portelli che sfornano piccoli caccia
- **La corazzata:** in fondo a ogni missione, con quattro raggi e un nucleo protetto da tre pareti: prima si abbattono le pareti, poi il nucleo (10.000 punti). Se non la distruggi in tempo se ne va
- **Attenzione:** montagne, caverne e nemici distruggono la nave
- **Punti:** nemici 100-200, cannoni 200, portelli 800, capsula 500, squadriglia completa 100 in più, corazzata 10.000 e 2.000 per missione; nave extra a 20.000, 70.000 e poi ogni 70.000
- **Difficoltà:** Facile (5 navi, nemici che sparano meno e più piano), Normale (3 navi; dopo una caduta resta la velocità ma si perdono le altre armi), Difficile (più colpi nemici e più veloci; cadendo si perde tutto, come nell'originale); record separati per ogni difficoltà
- **Comandi:** frecce o `W` `A` `S` `D` per volare · `Spazio` o `J` per sparare (tieni premuto) · `X`, `K` o `Z` per POTERE · `P` pausa
- **Touch:** levetta (o frecce) per volare, pulsanti FUOCO (tieni premuto) e POTERE

Per giocare apri `games/capsule-galattiche/index.html` nel browser.

### 🌈 Torre dell'Arcobaleno — `games/torre-arcobaleno/index.html`

Piattaforme in verticale in stile *Rainbow Islands*: si sale una torre di sporgenze fino al forziere in cima, lanciando arcobaleni che sono insieme arma e ponte.

- **L'arcobaleno:** compare davanti a te con un arco; mentre si forma abbatte i mostri che tocca (anche quelli poco sopra, se lo lanci in salto). Poi ci puoi camminare sopra e saltare dalla cima per arrivare più in alto. Ne puoi avere 2 alla volta (3 con la stella) e dopo qualche secondo svaniscono
- **Romperlo:** premi giù mentre ci sei sopra e l'arcobaleno cade, schiacciando i mostri che incontra: 300, poi 600, 1.200…
- **L'acqua:** dopo un po' comincia a salire, sempre più in fretta; se ti raggiunge perdi una vita. Ogni torre è più alta della precedente
- **I mostri:** bruchi che passeggiano sulle sporgenze, api che volano ondeggiando (dalla torre 2), ragni che scendono dal filo (dalla torre 3). Si abbattono tutti con l'arcobaleno
- **Premi:** ogni mostro abbattuto lascia una gemma (200); a volte scarpe rosse (più veloce) o una stella (un arcobaleno in più)
- **Punti:** mostro 100, gemma 200, 10 ogni tratto di salita, forziere 1.000 per torre più un bonus per la distanza dall'acqua; vita extra a 30.000 e poi ogni 50.000
- **Isole:** fiori, giocattoli, dolci e draghi, due torri ciascuna, poi si ricomincia
- **Difficoltà:** Facile (5 vite, l'acqua arriva tardi e sale piano, mostri più lenti), Normale (3 vite), Difficile (3 vite, l'acqua arriva presto e sale svelta, più mostri); record separati per ogni difficoltà
- **Comandi:** frecce o `A` `D` per camminare · `↓` o `S` su un arcobaleno per romperlo · `Spazio`, `W`, `↑` o `J` per saltare · `X`, `K` o `Z` per l'arcobaleno · `P` pausa
- **Touch:** levetta per camminare (giù su un arcobaleno per romperlo), pulsanti SALTA e ARCO

Per giocare apri `games/torre-arcobaleno/index.html` nel browser.

### 🕵️ Operazione Tuono — `games/operazione-tuono/index.html`

Sparatutto a piedi in stile *Rolling Thunder*: un agente segreto attraversa il covo degli incappucciati, una lunga strada con i balconi sopra e tante porte, fino alla porta USCITA.

- **Due piani:** con su + salto balzi sul balcone sopra di te, con giù + salto ne scendi. Il salto normale serve a scavalcare i colpi bassi e i nemici che corrono
- **Schivare:** accucciato eviti i colpi alti; i colpi bassi (sparati da nemici accucciati) si saltano. Anche i nemici si accucciano: per colpirli spara da accucciato
- **Le porte:** dalle porte escono i nemici, ma tenendo premuto su davanti a una porta ci entri e ti nascondi per un attimo. Quelle con la scritta COLPI danno 30 proiettili, quelle con MITRA una raffica di 60 colpi (tieni premuto per sparare). Finite le munizioni la pistola spara ancora, ma piano e lentamente
- **I nemici:** incappucciati blu che sparano e ti seguono sui balconi (200), rossi che ti corrono addosso (300), gialli che lanciano bombe a mano (2 colpi, 500); le bombe si possono abbattere al volo (100)
- **Energia e tempo:** ogni agente regge 2 colpi (uno solo a Difficile) e ogni missione ha 150 secondi
- **Punti:** porta USCITA 1.000 per missione più 10 per ogni secondo rimasto; vita extra a 20.000 e poi ogni 30.000
- **Difficoltà:** Facile (5 vite, nemici che sparano meno e più piano), Normale (3 vite), Difficile (3 vite, un colpo e sei fuori come nell'originale, nemici più numerosi e svelti); record separati per ogni difficoltà
- **Comandi:** frecce o `W` `A` `S` `D` · `↓` accucciati · `↑` (tenuto) entra in una porta · `Spazio` o `K` salta (con `↑` sul balcone, con `↓` giù) · `J`, `X` o `Z` spara · `P` pausa
- **Touch:** levetta (giù accucciati, su davanti a una porta per entrarci), pulsante piccolo SALTA e pulsante grande FUOCO

Per giocare apri `games/operazione-tuono/index.html` nel browser.

### 🤠 Polvere e Pistole — `games/polvere-e-pistole/index.html`

Sparatutto a scorrimento verticale nel Far West in stile *Gun.Smoke*: lo sceriffo risale la strada principale di ogni città, che scorre da sola, fino al covo del ricercato del manifesto.

- **Tre direzioni di tiro:** un pulsante spara in diagonale a sinistra, uno dritto e uno in diagonale a destra (tenuti premuti continuano a sparare). Le diagonali servono soprattutto per i pistoleri che si affacciano alle finestre ai lati della strada
- **Gittata:** i colpi arrivano fino a una certa distanza, quindi bisogna avvicinarsi ai banditi
- **I banditi:** a piedi (100), alle finestre (200, colpibili solo quando sono affacciati), dinamitardi che lanciano candelotti (300; il candelotto si può abbattere al volo, 50), a cavallo che scendono al galoppo (2 colpi, 400)
- **Le botti:** bloccano i colpi (anche quelli nemici) e con due colpi si rompono (50). Dentro possono esserci stivali (più veloce), fucile (colpi più lunghi), un cavallo (regge 3 colpi) o una stella (1.000)
- **Il ricercato:** in fondo alla strada la città si ferma e arriva il ricercato: spara a ventaglio, lancia dinamite e chiama rinforzi. La taglia vale 2.000 più 1.000 per città
- **Punti:** vita extra a 30.000 e poi ogni 50.000
- **Difficoltà:** Facile (5 vite, ogni città comincia a cavallo, banditi più lenti a sparare; dopo una caduta si tengono stivali e fucile), Normale (3 vite), Difficile (3 vite, più banditi, più colpi e più veloci); record separati per ogni difficoltà
- **Comandi:** frecce o `W` `A` `S` `D` per muoverti · `J` `K` `L` (oppure `Z` `X` `C`) per sparare a sinistra, dritto e a destra · `P` pausa
- **Touch:** levetta per muoverti, pulsanti ◤ ▲ ◥ per sparare

Per giocare apri `games/polvere-e-pistole/index.html` nel browser.

### 🥁 Tamburi del Festival — `games/tamburi-del-festival/index.html`

Gioco di ritmo in stile *Taiko no Tatsujin*: si suona il grande tamburo della festa d'estate sulla musica del festival, tutta sintetizzata nel browser.

- **DON e KA:** le note scorrono da destra verso il cerchio; quando ci arrivano, le rosse si battono al centro del tamburo (DON) e le blu sul bordo (KA). Il tamburo sbagliato conta come errore
- **Note grandi:** valgono il doppio
- **Rulli e palloncini:** sulle strisce gialle (RULLO!) ogni colpo vale 100, quindi batti più veloce che puoi; i palloncini scoppiano dopo il numero di DON scritto sopra (1.500)
- **Precisione:** PERFETTO 300 · BENE 150 · QUASI 50; ogni colpo di fila aggiunge l'1% (fino al doppio), ogni 50 di fila partono i fuochi d'artificio
- **Energia:** ogni nota mancata svuota la barra, ogni nota presa la riempie; se si svuota il festival finisce
- **Canzoni:** sei canzoni sempre più veloci e fitte (da *Lanterne di Carta* a *Luna d'Estate*), poi ricominciano più veloci; a fine canzone bonus di 1.000, un voto da D a S e 1.500 per la combo perfetta, moltiplicati per il numero della canzone
- **Difficoltà:** Facile (canzoni più lente, ritmi semplici, un errore costa poco), Normale, Difficile (canzoni più veloci e ritmi più fitti); record separati per ogni difficoltà
- **Comandi:** DON con `F`, `J`, `Spazio` o `↓` · KA con `D`, `K`, `←` o `→` · `P` pausa
- **Touch:** pulsante KA (blu) per il pollice sinistro e DON (rosso) per il destro

Per giocare apri `games/tamburi-del-festival/index.html` nel browser.

### ⛏️ Trivella Matta — `games/trivella-matta/index.html`

Rompicapo d'azione in stile *Mr. Driller*: si scava verso il basso in un pozzo pieno di blocchi colorati, per cento metri a livello, prima che finisca l'aria.

- **La trivella:** scava sotto, di lato o sopra; un colpo distrugge tutti i blocchi dello stesso colore che si toccano (10 punti a blocco). Si cammina a destra e a sinistra e si sale un gradino alto un blocco
- **I crolli:** i blocchi rimasti senza appoggio tremano per un attimo e poi cadono; se ti cadono addosso ti schiacciano, quindi spostati. Se cadendo toccano altri blocchi del loro colore e il gruppo arriva ad almeno quattro, spariscono (20 punti a blocco, di più a catena)
- **L'aria:** scende di continuo e sempre più in fretta nei livelli avanzati; le capsule blu ne danno il 20%. I blocchi marroni con la X vogliono cinque colpi e costano il 20% d'aria
- **Il traguardo:** in fondo a ogni livello c'è la striscia a scacchi: 1.000 punti per livello più 10 per ogni punto d'aria rimasto, poi un pozzo nuovo con più blocchi marroni
- **Punti:** 10 a metro scavato; vita extra a 50.000 e poi ogni 100.000
- **Difficoltà:** Facile (5 vite, l'aria dura di più, meno blocchi marroni), Normale (3 vite), Difficile (3 vite, l'aria finisce prima, più blocchi marroni); record separati per ogni difficoltà
- **Comandi:** frecce o `A` `D` per camminare, `↓` `↑` per scegliere dove scavare · `Spazio`, `J` o `X` per scavare (tieni premuto) · `P` pausa
- **Touch:** levetta per camminare e scegliere dove scavare, pulsante TRIVELLA

Per giocare apri `games/trivella-matta/index.html` nel browser.

### 🐉 Torneo del Drago — `games/torneo-del-drago/index.html`

Picchiaduro uno contro uno in stile *Yie Ar Kung-Fu*: il giovane Oolong affronta uno dopo l'altro gli otto maestri del torneo, ognuno con la sua arma e il suo modo di combattere.

- **I maestri:** Wang il Bastone, Tao il Soffio di Fuoco (palle di fuoco alte e basse), Chen la Catena (lunghissima, in alto e in basso), Lang delle Stelle (shuriken e salti), Mei dei Ventagli, Sun la Spada (affondo), Bai il Calcio Volante e infine Li il Gran Maestro, che usa un po' di tutto. Dopo Li si ricomincia, con maestri più forti
- **Difendersi:** guarda come il maestro si prepara: accucciati sotto i colpi alti, salta quelli bassi, para quelli medi tenendo la levetta all'indietro (in piedi pari alti e medi, accucciato bassi e medi)
- **Attaccare:** pugno (veloce, corto) e calcio (più lungo e forte); da accucciato il pugno basso e la spazzata; in salto il calcio volante. Anche i maestri parano e contrattaccano se stai troppo vicino
- **Incontri:** 60 secondi; allo scadere vince chi ha più energia. Se vai al tappeto perdi una vita e rifai lo stesso incontro
- **Punti:** pugno 100 · calcio e spazzata 200 · calcio volante 300 (di più dal secondo giro) · vittoria 1.000 per incontro più 20 per punto di energia rimasta e 10 per secondo · senza un graffio 3.000 · vita extra a 30.000 e poi ogni 50.000
- **Difficoltà:** Facile (5 vite, maestri più lenti e che colpiscono meno forte), Normale (3 vite), Difficile (3 vite, maestri più svelti, robusti e che parano di più); record separati per ogni difficoltà
- **Comandi:** frecce o `W` `A` `S` `D` · `↑` salta · `↓` accucciati · indietro para · `J` pugno · `K` (o `Spazio`) calcio · `P` pausa
- **Touch:** levetta (su salta, giù accucciati, all'indietro para), pulsanti PUGNO e CALCIO

Per giocare apri `games/torneo-del-drago/index.html` nel browser.

### 🦁 Re della Giungla — `games/re-della-giungla/index.html`

Avventura in quattro prove in stile *Jungle Hunt*: i cannibali hanno rapito l'esploratrice e l'eroe con il casco coloniale attraversa la giungla per salvarla. Finite le quattro prove si ricomincia, tutto più veloce.

- **Le liane:** l'eroe dondola appeso a una liana; con SALTA la lascia e lo slancio dell'oscillazione lo porta avanti: bisogna afferrare la liana successiva (basta passarci vicino con le mani). Chi cade finisce nel fiume. Ogni liana è sempre raggiungibile dalla precedente, basta scegliere il momento
- **Il fiume:** si nuota in tutte le direzioni; il coltello uccide un coccodrillo solo se ha la bocca chiusa, il corpo tocca sempre, il muso solo quando è aperto. Sott'acqua il fiato cala: in superficie si respira, ma ogni tanto anche lì passa un coccodrillo
- **La collina dei massi:** si risale il pendio mentre rotolano giù i massi: quelli grandi si saltano, quelli piccoli rimbalzano e si passano accucciati o al momento giusto
- **Il villaggio:** due cannibali saltellano, ognuno al suo ritmo: si saltano quando sono a terra (in salto l'eroe va più lontano) o ci si passa sotto quando sono in aria. Arrivati al pentolone l'esploratrice è salva
- **Punti:** liana presa 100 · coccodrillo 200 · masso superato 100 · cannibale saltato 300 · riva raggiunta 500 · esploratrice salvata 2.000 · ogni prova vale il bonus di tempo che scende, tutto moltiplicato per il giro; vita extra a 30.000 e poi ogni 70.000. Nel fiume e sulla collina, dopo una caduta si riparte poco prima del punto raggiunto
- **Difficoltà:** Facile (5 vite, tutto più lento, liane più facili da afferrare), Normale (3 vite), Difficile (3 vite, tutto più veloce, liane più lontane); record separati per ogni difficoltà
- **Comandi:** frecce o `W` `A` `S` `D` per correre, nuotare e accucciarti · `Spazio` o `K` per saltare e lasciare la liana · `J` o `X` per il coltello · `P` pausa
- **Touch:** levetta, pulsanti SALTA e COLTELLO

Per giocare apri `games/re-della-giungla/index.html` nel browser.

### 🚀 Cresta Lunare — `games/cresta-lunare/index.html`

Sparatutto spaziale in stile *Moon Cresta*, con il razzo a tre stadi da agganciare in volo.

- **Il razzo a stadi:** si parte con il primo stadio, il più piccolo; gli altri aspettano in riserva. Ogni due ondate, se c'è uno stadio in riserva e il razzo ne ha meno di tre, arriva l'**aggancio**: lo stadio in attesa è in basso e il razzo scende dall'alto; con la levetta ti allinei e con FUOCO accendi i retrorazzi per frenare. Se tocchi allineato e piano gli stadi si uniscono (1.000 per ondata più un bonus per la delicatezza); se sbagli non perdi nulla, ma lo stadio resta in riserva
- **Più stadi, più cannoni:** uno sparo con il primo stadio, tre con due stadi, cinque (di cui due in diagonale) con tre. Ma il razzo diventa più alto e più facile da colpire, e ogni colpo fa perdere uno stadio. Quando il razzo è distrutto parte uno stadio dalla riserva; senza riserve la missione finisce
- **Le ondate:** occhi freddi che volteggiano e scendono in picchiata (50), super mosche veloci che zigzagano (80), pile atomiche che rimbalzano e colpite si dividono in due (100), pioggia di meteore che cadono (60, le grandi vogliono due colpi). In picchiata i nemici valgono il doppio, e dalla quinta ondata tutto vale di più
- **Punti:** ondata superata 500 per ogni coppia di ondate; stadio extra in riserva a 30.000 e poi ogni 60.000
- **Difficoltà:** Facile (3 stadi di riserva, nemici più lenti, aggancio più facile), Normale (2 stadi di riserva), Difficile (2 stadi di riserva, nemici più svelti e aggressivi, aggancio più delicato); record separati per ogni difficoltà
- **Comandi:** frecce o `A` `D` per spostarti · `Spazio`, `J` o `X` per sparare (tieni premuto) e, nell'aggancio, per i retrorazzi · `P` pausa
- **Touch:** levetta e pulsante FUOCO

Per giocare apri `games/cresta-lunare/index.html` nel browser.

### 🧸 Pinza Fortunata — `games/pinza-fortunata/index.html`

La macchina acchiappa-peluche delle sale giochi: una gru con la pinza sopra una vetrina piena di premi, che si ammucchiano, rotolano e si spingono a vicenda con una piccola fisica vera.

- **Un gettone, un tentativo:** sposti la gru a destra e sinistra (hai pochi secondi) e premi PRENDI: la pinza scende fino al primo peluche che incontra, si chiude, risale e porta il premio allo scivolo a sinistra
- **La presa:** più la pinza è centrata sul peluche, più stringe; i peluche grandi pesano di più. Con una presa debole il premio può scivolare durante la salita o il viaggio. Ogni tanto la macchina è generosa: PINZA FORTE!
- **Colpi fortunati:** i premi spinti nello scivolo da un altro contano anche loro; due premi nello stesso tentativo valgono il doppio, tre il triplo
- **I premi:** palla 80 · orsetto 100 · coniglio 150 · gatto 200 · stella 300 (piccola, scomoda da prendere) · drago 500 (pesante) · gettone d'oro +2 gettoni. Ogni 1.500 punti un gettone in regalo
- **Le macchine:** quando restano pochi peluche la macchina è svuotata (1.000 punti per macchina e 2 gettoni) e ne arriva una nuova, con la pinza un po' più avara e i premi che valgono il 25% in più. La partita finisce quando finiscono i gettoni
- **Difficoltà:** Facile (15 gettoni, pinza più forte, più tempo per mirare), Normale (10 gettoni), Difficile (8 gettoni, pinza più debole, meno tempo); record separati per ogni difficoltà
- **Comandi:** frecce o `A` `D` per spostare la gru · `Spazio`, `J` o `↓` per calare la pinza · `P` pausa
- **Touch:** levetta e pulsante PRENDI

Per giocare apri `games/pinza-fortunata/index.html` nel browser.

### 🪙 Cascata di Monete — `games/cascata-di-monete/index.html`

Lo spingi-monete delle sale giochi, visto dall'alto: un piano pieno di monete, un pistone che in fondo va avanti e indietro e il bordo da cui cadono le vincite. Le monete si spingono a vicenda con una piccola fisica vera.

- **Inserire le monete:** sposti la fessura a destra e sinistra e fai cadere una moneta (tenendo premuto ne cade una raffica). La moneta finisce davanti al pistone, che la spinge contro tutte le altre
- **Vincere e perdere:** le monete che cadono dal bordo davanti tornano nel portamonete (10 punti, 20 se cadono nella zona d'oro al centro); quelle che scivolano nei canali laterali sono perse. Conviene mirare dove il bordo è già pieno, lontano dai lati
- **Premi speciali:** ogni tot monete la macchina aggiunge un premio da spingere giù: rubino (300), smeraldo (500), pioggia di monete (6 monete gratis sul piano), ×2 (punti doppi per 25 secondi), barriere (lati chiusi per 15 secondi)
- **Fine:** quando le monete sono finite e il piano non ne lascia cadere più nessuna per qualche secondo
- **Difficoltà:** Facile (40 monete, premi speciali più frequenti), Normale (25 monete), Difficile (18 monete, premi più rari); record separati per ogni difficoltà
- **Comandi:** frecce o `A` `D` per spostare la fessura · `Spazio`, `J` o `↓` per far cadere una moneta (tieni premuto) · `P` pausa
- **Touch:** levetta e pulsante MONETA

Per giocare apri `games/cascata-di-monete/index.html` nel browser.

### 🎳 Rotola e Centra — `games/rotola-e-centra/index.html`

Lo skee-ball delle sale giochi: una pista in salita con una gobba in fondo e un bersaglio a cerchi su cui far atterrare le palline.

- **Il tiro:** con la levetta sposti la mira a destra e sinistra; poi tieni premuto TIRA: la barra della forza sale e scende, e quando lasci la pallina parte. Poca forza e resta nei cerchi bassi (o non arriva nemmeno), troppa e va oltre il bordo. Sulla barra due tacche indicano la forza giusta per il 50 (bianca) e per i 100 (rosa)
- **I cerchi:** 10, 20, 30, 40 e il 50 al centro; i due buchi negli angoli in alto valgono 100. All'atterraggio la pallina rimbalza un po', quindi non è mai tutto deciso
- **I round:** nove palline per round e un obiettivo da raggiungere, che cresce a ogni round. Se lo raggiungi prendi 500 per round più 10 per ogni punto in più; se lo manchi la partita finisce
- **Difficoltà:** Facile (obiettivo più basso, la barra della forza va più piano, rimbalzi più docili), Normale (l'obiettivo sale di 40 a ogni round), Difficile (obiettivo più alto, barra più veloce, rimbalzi più cattivi); record separati per ogni difficoltà
- **Comandi:** frecce o `A` `D` per mirare · tieni premuto `Spazio` (o `J`) e lascia al momento giusto · `P` pausa
- **Touch:** levetta e pulsante TIRA (tienilo premuto e lascia)

Per giocare apri `games/rotola-e-centra/index.html` nel browser.

### 🎰 Pachinko della Fortuna — `games/pachinko-della-fortuna/index.html`

Il pachinko delle sale giochi giapponesi: un pannello verticale pieno di chiodi d'ottone in cui le biglie entrano dall'alto e rimbalzano fino in fondo.

- **La manopola:** l'unica cosa che controlli è la forza del lancio, cioè il punto in cui le biglie entrano in cima al pannello (il triangolino rosa). Tenendo premuto LANCIA ne parte una ogni tre decimi di secondo. Non tutti i punti rendono uguale: come nel pachinko vero, conviene trovare il "corridoio" buono e restarci
- **Le tasche:** la tasca centrale (AVVIO) dà 3 biglie e fa girare i rulli; i due tulipani ai lati ne danno 4. Le biglie che arrivano in fondo sono perse. La finestra dei rulli al centro è un ostacolo: le biglie ci girano intorno
- **I rulli e la febbre:** quando i primi due numeri sono uguali c'è l'ATTESA; con tre numeri uguali scatta la FEBBRE: la grande porta in basso si apre per 9 secondi e ogni biglia che ci entra ne vale 13. Le biglie entrate nella tasca mentre i rulli girano restano in attesa (fino a quattro)
- **Punti:** ogni biglia vinta 10 · febbre 500 per la prima, 1.000 per la seconda e così via
- **Fine:** quando le biglie sono finite e il pannello è vuoto
- **Difficoltà:** Facile (300 biglie, la febbre arriva più spesso), Normale (200 biglie), Difficile (150 biglie, febbre più rara); record separati per ogni difficoltà
- **Comandi:** frecce o `A` `D` per la forza · tieni premuto `Spazio` (o `J`) per lanciare · `P` pausa
- **Touch:** levetta per la manopola, pulsante LANCIA (tienilo premuto)

Per giocare apri `games/pachinko-della-fortuna/index.html` nel browser.

### 👽 Trappola Aliena — `games/trappola-aliena/index.html`

Ispirato a *Heiankyo Alien* (1979), il nonno dei giochi "scava la buca": gli alieni sono sbarcati nell'antica capitale giapponese e girano per le sue strade a scacchiera. Tu sei la guardia di ronda e hai solo una pala.

- **La pala:** tieni premuto SCAVA per scavare la strada davanti a te (la direzione in cui guardi; con il pulsante premuto la levetta ti fa solo girare). Su una buca vuota la ricopri, su un alieno intrappolato lo seppellisci. Finito un lavoro, lascia il pulsante prima del successivo. Non si scava sotto i piedi di un alieno, e nelle buche non ci cammini nemmeno tu
- **Gli alieni:** chi cade in una buca resta bloccato per qualche secondo (l'anello intorno alla buca mostra quanto); se non lo seppellisci in tempo esce e la buca crolla. Gli alieni furbi vedono una buca aperta e la aggirano: conviene scavarla all'ultimo, quando ci stanno già venendo incontro. Dal quartiere 3 c'è un capo rosso, più veloce, che esce prima
- **Quartieri:** seppelliscili tutti per passare al successivo, con un alieno in più e alieni più svelti. Hai 100 secondi per quartiere: poi gli alieni si arrabbiano e corrono di più (nessuna penalità oltre a questa)
- **Punti:** alieno 100 × quartiere · capo rosso 300 × quartiere · bonus tempo a fine quartiere (secondi rimasti × 10 × quartiere) · vita extra a 10.000 e a 40.000
- **Difficoltà:** Facile (4 vite, alieni lenti e distratti, restano a lungo nella buca), Normale (3 vite), Difficile (3 vite, un alieno in più, più svelti e furbi, escono presto); record separati per ogni difficoltà
- **Comandi:** frecce o `WASD` per camminare e girarti · tieni premuto `Spazio` (o `J`) per scavare · `P` pausa
- **Touch:** levetta e pulsante SCAVA (tienilo premuto)

Per giocare apri `games/trappola-aliena/index.html` nel browser.

### 🥊 Pugno da Record — `games/pugno-da-record/index.html`

La macchina del pugno delle sale giochi: il cuscinetto rosso si alza dalla macchina, tu carichi il colpo e il display luminoso dice quanti chili hai picchiato.

- **Il pugno:** tieni premuto PUGNO per caricare: la barra sale e scende, e il colpo è al massimo quando lasci con la barra in cima (la freccia gialla). Se tieni premuto troppo a lungo il braccio si stanca e ogni picco è più basso. Se non carichi entro 8 secondi il cuscinetto si abbassa e il pugno è perso
- **La mira:** sposta il guantone sotto il cuscinetto (la linea tratteggiata mostra dove colpirai). Più sei centrato più chili segni; se manchi il cuscinetto è zero. Dal secondo round il cuscinetto oscilla sul suo braccio, sempre più largo e veloce: il guantone ci mette un attimo ad arrivare, quindi conviene anticipare
- **I campioni:** ogni round c'è un campione da battere con uno dei tuoi tre pugni (da Nonna Pina al Campione); il record da battere sale a ogni round, fino a 985 kg. Se non lo batti la sfida finisce (a Facile hai una rivincita)
- **Punti:** ogni chilo 1 punto · campione battuto 200 × round, più 150 × round per ogni pugno risparmiato · pugno d'acciaio (950 kg o più) 100 × round
- **Difficoltà:** Facile (una rivincita, campioni più deboli, barra più lenta, il cuscinetto oscilla piano), Normale, Difficile (campioni più forti, barra veloce, il cuscinetto oscilla di più); record separati per ogni difficoltà
- **Comandi:** frecce o `A` `D` per il guantone · tieni premuto `Spazio` (o `J`) e lascia · `P` pausa
- **Touch:** levetta e pulsante PUGNO (tienilo premuto e lascia)

Per giocare apri `games/pugno-da-record/index.html` nel browser.

### 🏒 Hockey a Manopole — `games/hockey-a-manopole/index.html`

L'hockey da tavolo dei bar e delle sale giochi, quello con gli omini sulle stecche: sei per squadra (portiere, due difensori, due ali e il centro), ognuno fermo nella sua scanalatura.

- **L'omino:** guidi sempre il tuo omino più vicino al disco (cerchiato in giallo); gli altri seguono il disco da soli, ma piano, e il portiere si sposta davanti alla porta. Ogni omino si muove solo dentro la sua scanalatura
- **Il tiro:** premi TIRO quando il disco è vicino al tuo omino: la stecca lo spara verso la porta avversaria. Tieni la levetta in su o in giù mentre premi per mirare all'angolo alto o basso; senza levetta tiri al centro, dritto sul portiere. Il disco rimbalza sulle sponde e sugli omini
- **La partita:** vince chi arriva a 3 gol. Dopo 2 minuti vince chi è in vantaggio; in parità si va al gol d'oro. Un disco fermo dove nessuno può giocarlo torna al centro
- **Il torneo:** ogni partita vinta porta alla squadra successiva, più veloce, più precisa e con un portiere più svelto. Se perdi esci dal torneo (a Facile hai una rivincita)
- **Punti:** gol 100 × partita · vittoria 500 × partita, più 100 × partita per ogni gol di scarto
- **Difficoltà:** Facile (una rivincita, avversari lenti e imprecisi), Normale, Difficile (avversari svelti e precisi fin dalla prima partita); record separati per ogni difficoltà
- **Comandi:** frecce o `WASD` per l'omino · `Spazio` (o `J`) per tirare · `P` pausa
- **Touch:** levetta e pulsante TIRO

Per giocare apri `games/hockey-a-manopole/index.html` nel browser.

### 🗝️ La Chiave del Mago — `games/la-chiave-del-mago/index.html`

Ispirato a *Solomon's Key* (1986): un rompicapo d'azione nelle sale di un castello. In ogni sala c'è una chiave da prendere e una porta da raggiungere, e il mago ha una bacchetta che crea e distrugge blocchi.

- **La bacchetta:** MAGIA crea un blocco di mattoni nella casella davanti al mago, o lo fa sparire se c'è già. Accucciato (levetta giù) lavora sulla casella davanti e un piano più in basso, per gettare ponti. La pietra grigia non si tocca. Non si crea un blocco sopra la porta, un oggetto, uno specchio o un mostro
- **Il mago:** cammina, salta al massimo due blocchi e in aria si sposta di una casella. La prima spinta di levetta lo gira, tenendola cammina. Una testata contro un blocco di mattoni lo crepa, la seconda lo rompe
- **I mostri:** i goblin camminano sul loro piano e corrono verso di te se ti vedono; i fantasmi volano in diagonale e rimbalzano sui blocchi; i draghi stanno fermi e sputano fuoco quando sei alla loro altezza (prima la bocca diventa incandescente). Gli specchi ne fanno uscire di nuovi. Tutti si eliminano con le palle di fuoco (due per ogni giara) e chi cammina si spiaccica se gli togli il pavimento. Un blocco ferma goblin, fantasmi e fiammate
- **Sale:** dieci sale disegnate a mano, poi ricominciano con mostri più svelti e specchi più frequenti. Ogni sala ha un tempo (la candela a destra): se finisce perdi una vita e la sala ricomincia
- **Punti:** chiave 500 · sala 1.000 più 20 per ogni secondo rimasto · goblin 200, fantasma 300, drago 600 · mostro spiaccicato 400 (drago 800) · gemma 1.000 · giara 100 · vita extra a 30.000 e a 80.000
- **Difficoltà:** Facile (4 vite, 100 secondi per sala, mostri lenti), Normale (3 vite, 80 secondi), Difficile (3 vite, 65 secondi, mostri svelti, specchi frequenti); record separati per ogni difficoltà
- **Comandi:** frecce o `WASD` (su salta, giù accucciati) · `Spazio` o `J` magia · `K` o `X` fuoco · `P` pausa
- **Touch:** levetta (su salta, giù accucciati), pulsante grande MAGIA e piccolo FUOCO

Per giocare apri `games/la-chiave-del-mago/index.html` nel browser.

### 🔔 Campanelle Volanti — `games/campanelle-volanti/index.html`

Ispirato a *TwinBee* (1985): uno sparatutto verticale allegro, con una navicella tonda contro fragole, tazze, carote, api e cipolle volanti, sopra un mare pieno di isole.

- **Le campanelle:** spara a una nuvola e ne esce una campanella. Ogni colpo la fa rimbalzare verso l'alto, e ogni quattro colpi cambia colore: gialla, bianca, azzurra, verde, rossa e di nuovo gialla. Quando ha il colore che vuoi, smetti di sparare e prendila. Se cade in fondo è persa
- **I colori:** gialla dà punti (500, 1.000, 1.500, 2.000, 3.000, poi 5.000 se le prendi gialle di fila); bianca il doppio colpo; azzurra più velocità (fino a 3); verde due navicelle gemelle che sparano con te per 20 secondi; rossa uno scudo che para tre colpi. I poteri sono nel pannello a destra
- **Le bombe:** BOMBA sgancia una bomba che cade poco più avanti, sul terreno: distrugge i cannoni che ti sparano (200) e le casette (400), che lasciano una mela (500) o una torta (1.000) da prendere
- **Stage:** un minuto di ondate (la barra "verso il capo"), poi arriva il capo: il Pentolone, la Cipolla Gigante o la Teiera Furiosa, ognuno con tre tipi di raffica. Sconfitto il capo (5.000 × stage) si passa allo stage successivo, più fitto e veloce
- **Vite:** un colpo toglie una vita, il doppio colpo, lo scudo e i gemelli (resta un livello di velocità) · vita extra a 30.000 e a 100.000
- **Difficoltà:** Facile (4 vite, nemici più lenti e meno colpi), Normale (3 vite), Difficile (3 vite, nemici svelti, colpi fitti); record separati per ogni difficoltà
- **Comandi:** frecce o `WASD` · tieni premuto `Spazio` (o `J`) per sparare · `K` o `X` per la bomba · `P` pausa
- **Touch:** levetta, pulsante grande SPARA (tienilo premuto) e piccolo BOMBA

Per giocare apri `games/campanelle-volanti/index.html` nel browser.

### 🐧 Guerra dei Pinguini — `games/guerra-dei-pinguini/index.html`

Ispirato a *Penguin-Kun Wars* (1985): un pinguino e un rivale ai due capi di un lungo tavolo, con dieci palle in mezzo, da far finire tutte dall'altra parte.

- **Il tavolo:** ognuno si muove solo nella sua zona, in fondo alla sua metà. Le due metà sono leggermente inclinate verso il fondo, quindi le palle rotolano sempre verso chi le deve giocare
- **Le palle:** una palla lenta che ti tocca la prendi in mano (una alla volta). LANCIA la tira dritta verso l'altra parte; con la levetta in su o in giù mentre lanci la tiri di sbieco, e rimbalza sulle sponde. Una palla veloce che arriva addosso a qualcuno lo stordisce per due secondi e gli fa cadere quella che teneva
- **Il round:** dura un minuto. Alla fine vince chi ha meno palle nella sua metà (contano anche quelle in mano); in parità si rigioca. Chi se le ritrova tutte e dieci perde subito. Il contatore in alto mostra quante palle ha ciascuno
- **Il torneo:** vinci due round e batti l'avversario: koala, castoro, panda, volpe, topo e orso polare, ognuno più svelto, più preciso e più bravo a schivare. Poi si ricomincia, ancora più veloci. Se perdi esci dal torneo (a Facile hai una rivincita)
- **Punti:** colpo a segno 300 × partita · round vinto 1.000 × partita più 100 × partita per ogni palla di scarto · avversario battuto 2.000 × partita
- **Difficoltà:** Facile (una rivincita, avversari lenti), Normale, Difficile (avversari svelti e precisi); record separati per ogni difficoltà
- **Comandi:** frecce o `WASD` per muoverti · `Spazio` (o `J`) per lanciare · `P` pausa
- **Touch:** levetta e pulsante LANCIA

Per giocare apri `games/guerra-dei-pinguini/index.html` nel browser.

### 🔧 Tubi e Topi — `games/tubi-e-topi/index.html`

Ispirato a *Frisky Tom* (1981): sei l'idraulico, e l'acqua deve scendere dal serbatoio, lungo un tubo pieno di curve, fino alla vasca dove un ippopotamo aspetta il bagno. Ma il tubo è pieno di topi.

- **Il tubo:** l'idraulico ci cammina sopra e ci si arrampica; la levetta lo porta avanti o indietro lungo il tubo nella direzione che indichi (alle curve cambia direzione con la levetta). L'acqua avanza fino al primo buco, e solo con il tubo intero arriva alla vasca
- **La chiave inglese:** con un pezzo di ricambio in mano, CHIAVE davanti a un buco (cerchiato in rosso) lo aggiusta. I pezzi si prendono passando sopra una delle tre casse, uno alla volta. Senza pezzo, la chiave colpisce i topi e le bombe vicini
- **I topi:** escono dai buchi nel muro, corrono lungo il tubo e si fermano a rosicchiarlo ("gnam"): se non li scacci in tempo staccano un pezzo. Se ti corrono addosso ti fanno perdere l'equilibrio per un attimo. Dallo stage 2 arrivano i topi rossi con la bomba: la lasciano sul tubo e, se non la calci via prima che il conto alla rovescia finisca, salta via un pezzo di tubo da tre caselle
- **La vasca:** si riempie quando l'acqua arriva fin lì e si svuota quando il tubo è rotto (con il tubo intero e l'acqua ancora in viaggio resta ferma). Piena al 100% si passa allo stage successivo, con un tubo nuovo e più topi; se si svuota del tutto perdi una vita
- **Punti:** acqua nella vasca 10 per ogni punto di livello · topo 100 × stage · bomba calciata 200 × stage · tubo aggiustato 50 · vasca piena 1.000 × stage
- **Difficoltà:** Facile (4 vite, topi lenti e pochi, la vasca si svuota piano), Normale (3 vite), Difficile (3 vite, topi svelti e tanti, la vasca si svuota in fretta); record separati per ogni difficoltà
- **Comandi:** frecce o `WASD` per seguire il tubo · `Spazio` (o `J`) per la chiave · `P` pausa
- **Touch:** levetta e pulsante CHIAVE

Per giocare apri `games/tubi-e-topi/index.html` nel browser.

### 🎩 Il Viaggio di Pallino — `games/il-viaggio-di-pallino/index.html`

Ispirato a *Pac-Land* (1984): Pallino, una pallina arancione con il berretto e le scarpe rosse, accompagna una fatina smarrita fino al Paese delle Fate, e poi torna a casa. Un percorso a scorrimento verso destra, con il tempo contato.

- **La strada:** salta gli idranti (alcuni, segnati da una stella, spinti si aprono e lasciano frutta o una pillola), i fossi (in quelli grandi c'è un trampolino: atterraci sopra e rimbalzi dall'altra parte) e i laghetti: in acqua premi SALTA di continuo per nuotare, e per uscire dalla riva salta fuori. Lo schermo non torna indietro
- **I fantasmi:** a piedi (saltellano con un ritmo regolare e tornano indietro davanti ai fossi), in macchina (sfrecciano: saltali) e in aereo (lasciano cadere fantasmini). La pillola magica li fa diventare azzurri per qualche secondo: allora si mangiano, 200, 400, 800 e 1.600 punti di fila (gli aerei il doppio)
- **Andata e ritorno:** all'andata la fatina vola con te; arrivato dalle fate ricevi gli stivali magici e al ritorno puoi saltare di nuovo anche in aria. Ogni viaggio completo è più lungo e più affollato del precedente
- **Vite e tempo:** se cadi, affoghi o ti prende un fantasma riparti dall'ultimo punto sicuro; se il tempo finisce perdi una vita · vita extra a 30.000 e a 80.000
- **Punti:** fantasmi mangiati 200-1.600 · frutta 300 × viaggio · arrivo 1.000 × viaggio più 10 × viaggio per ogni secondo rimasto
- **Difficoltà:** Facile (4 vite, 115 secondi, fantasmi più lenti e radi), Normale (3 vite, 95 secondi), Difficile (3 vite, 85 secondi, fantasmi svelti e fitti); record separati per ogni difficoltà
- **Comandi:** frecce o `A` `D` per camminare · `Spazio` (o `J`) per saltare · `P` pausa
- **Touch:** levetta e pulsante SALTA

Per giocare apri `games/il-viaggio-di-pallino/index.html` nel browser.

### 🚀 Soccorso Lunare — `games/soccorso-lunare/index.html`

Ispirato a *Lunar Rescue* (1979): sei astronauti sono rimasti a terra sulla Luna e la nave madre passa sopra di loro. Ogni viaggio del modulo ne salva uno.

- **La discesa:** RAZZO sgancia il modulo dal portellone della nave madre. Scendendo attraversi una fascia di asteroidi che scorrono a destra e a sinistra: schivali spostandoti di lato. Tieni premuto RAZZO per frenare (il carburante è contato: la barra in alto). Tocca terra solo su una delle tre piazzole verdi e piano: in alto la velocità di discesa diventa rossa quando sarebbe troppo alta. Più la piazzola è piccola, più punti vale (50, 100, 150)
- **La risalita:** l'astronauta corre a bordo e il modulo riparte da solo verso l'alto. Ora RAZZO spara: abbatti asteroidi e dischi volanti, che arrivano dai lati e a volte ti puntano. In cima centra il portellone della nave madre (che si sposta): se lo manchi scivoli sotto lo scafo finché non ti allinei
- **Ondate:** salvati tutti e sei gli astronauti passi all'ondata successiva, con più asteroidi, più veloci, e dischi che attaccano anche durante la discesa. Se il modulo esplode con un astronauta a bordo, l'astronauta torna sulla piazzola ad aspettare
- **Punti:** atterraggio 50/100/150 × ondata · astronauta in salvo 250 × ondata · disco 100 × ondata · asteroide 30 · ondata completa 1.000 × ondata · modulo extra a 5.000 e a 20.000
- **Difficoltà:** Facile (4 moduli, asteroidi lenti, dischi rari, in discesa solo dall'ondata 5), Normale (3 moduli, dischi in discesa dall'ondata 3), Difficile (3 moduli, asteroidi svelti e fitti, tanti dischi, in discesa già dall'ondata 2); record separati per ogni difficoltà
- **Comandi:** frecce o `A` `D` per spostarti · `Spazio` (o `J`) per sganciare, frenare e sparare · `P` pausa
- **Touch:** levetta e pulsante RAZZO

Per giocare apri `games/soccorso-lunare/index.html` nel browser.

### 🎧 Notte da DJ — `games/notte-da-dj/index.html`

Ispirato a *beatmania* (1997), il simulatore di DJ da sala giochi: una consolle con cinque tasti (bianco, nero, bianco, nero, bianco) e un giradischi.

- **Le note:** scendono nelle sei corsie e vanno suonate quando toccano la linea rossa: bianche e blu sui tasti, rosse sul disco (lo scratch). Due note alla stessa altezza si suonano insieme. Ogni nota è un pezzo della melodia: batteria e basso vanno da soli, la melodia la suoni tu, e se manchi una nota nella canzone resta un buco. Le note più acute stanno sui tasti più a destra, quindi una scala si vede come una scalinata
- **Il groove:** ogni GREAT o GOOD riempie la barra del groove sotto la consolle, ogni BAD e ogni nota mancata (POOR) la svuota. Conta solo la fine: se a fine canzone il groove è almeno all'80% (la parte rossa) la canzone è superata, se no il pubblico fischia e la serata finisce. Sullo schermo a destra il pubblico alza le mani man mano che il groove sale
- **Il set:** house, hip hop, techno, eurobeat, jungle e trance, poi si ricomincia più veloci. Ogni canzone ha più note, accordi, scratch e note veloci della precedente
- **Punti:** GREAT 300 · GOOD 150 · BAD 40, e ogni nota di fila aggiunge l'1% (fino al doppio) · dalla 2ª canzone tutto vale il 15% in più ogni canzone · canzone superata 1.000 × canzone più un bonus per il voto (da F ad AAA, contando GREAT e GOOD) e 2.000 × canzone per la combo piena
- **Imprese:** Combo piena (nessun BAD e nessun POOR in una canzone) · Re dello scratch (20 scratch di fila) · Tripla A (voto AAA)
- **Difficoltà:** Facile (canzoni più lente, meno note, il groove sale di più e scende di meno), Normale, Difficile (canzoni più veloci, più note, accordi e scratch, groove più severo); record separati per ogni difficoltà
- **Comandi:** `Z` `S` `X` `D` `C` per i cinque tasti · `Spazio` o `Maiusc` per il disco · `P` pausa
- **Touch:** a sinistra il disco (toccalo, o spingilo su e giù come una levetta, per lo scratch) · a destra i cinque tasti, disposti come sulla consolle vera

Per giocare apri `games/notte-da-dj/index.html` nel browser.

### 👊 Botte da Strada — `games/botte-da-strada/index.html`

Ispirato a *Double Dragon* (1987): la banda dei Corvi ha rapito Giulia e Rocco attraversa la città a suon di pugni per riprendersela. La strada è larga: si cammina a destra e a sinistra e anche su e giù, verso il muro o verso il bordo.

- **Le botte:** PUGNO tre volte di fila fa due pugni e un calcio, e il calcio manda a terra. Anche tre colpi di fila mandano a terra un Corvo. Con SALTO e poi PUGNO in aria si tira un calcio volante. Chi è a terra non si può colpire finché non si rialza
- **Le armi:** PUGNO sopra una mazza o un coltello per raccoglierli. La mazza colpisce lontano e manda sempre a terra, il coltello si lancia. Il barile si raccoglie e si lancia, e travolge tutti quelli che trova sulla sua linea. Le casse si rompono a pugni e dentro c'è una pizza (rimette in forze), un coltello o una mazza. Se Rocco va a terra perde l'arma
- **I Corvi:** il Teppista, Mazza (con la mazza da baseball), Frusta (arriva lontano), Coltello (resta a distanza e lancia coltelli), il Bestione (grosso e duro: lo mandano a terra solo calci, calci volanti e armi) e il Corvo, il capo della banda. Prima di colpire tirano indietro il braccio, che lampeggia: è il momento di spostarsi su o giù, o di colpirli per primi. Attaccano solo in pochi alla volta, gli altri aspettano intorno
- **Le missioni:** il quartiere, la fabbrica, il bosco e il covo dei Corvi, ognuna con quattro scontri e un capo alla fine. Dopo il covo Giulia è libera, ma i Corvi tornano in città più forti e si ricomincia
- **Punti:** pugni 50 · calci 100 · calcio volante e lanci 150 · Corvi stesi 300-1.500 · il Corvo 5.000 · missione 3.000 × missione · vita extra a 50.000 e poi ogni 80.000
- **Imprese:** Senza un graffio (una missione senza perdere vite) · Tre in un colpo (tre Corvi colpiti dallo stesso colpo) · A mani nude (un Bestione steso senza armi)
- **Difficoltà:** Facile (4 vite, colpi leggeri, i Corvi attaccano uno alla volta, pizza abbondante), Normale (3 vite, attaccano in due), Difficile (3 vite, colpi duri, Corvi più resistenti e svelti a colpire, attaccano in tre); record separati per ogni difficoltà
- **Comandi:** frecce o `W` `A` `S` `D` per camminare · `Spazio` (o `J`) pugno · `K` (o `X`) salto · `P` pausa
- **Touch:** levetta, pulsante PUGNO grande e SALTO piccolo

Per giocare apri `games/botte-da-strada/index.html` nel browser.

### 🗝️ Le Scale del Demone — `games/le-scale-del-demone/index.html`

Ispirato a *The Tower of Druaga* (1984): il Demone tiene prigioniera Kiara in cima alla torre, e Gilberto, il cavaliere d'oro, sale piano dopo piano. Ogni piano è un labirinto nuovo, con qualche passaggio in più per aggirare i mostri.

- **Chiave e porta:** in ogni piano bisogna prendere la chiave e poi raggiungere la porta per le scale, prima che finisca il tempo. Finito il tempo arrivano i fuochi fatui, che passano attraverso i muri (si sconfiggono anche loro con la spada)
- **Spada e scudo:** tieni premuto SPADA per sguainarla: i mostri che tocchi perdono forza in fretta, e Gilberto ne perde poca. Senza spada i mostri fanno molto più male, ma lo scudo davanti para gli incantesimi: basta guardare verso l'incantesimo che arriva. La salute si vede in alto e risale un po' a ogni piano
- **I mostri:** gelatine verdi e blu (girano a caso), maghi (compaiono in linea con Gilberto, lanciano un incantesimo e spariscono: con la spada si sconfiggono mentre sono visibili), cavalieri neri e rossi (inseguono, e il duello costa salute), fantasmi (passano i muri e a tratti si vedono appena). Ogni 5 piani c'è il Demone, che sputa fuoco lungo i corridoi e tiene la chiave finché non lo sconfiggi. Si sconfiggono tutti
- **Il tesoro:** ogni piano ne nasconde uno, e in alto c'è scritto cosa fare perché compaia (sconfiggere tutte le gelatine, un mago o un cavaliere, prendere la chiave in fretta, toccare la porta prima della chiave, restare fermi con la spada sguainata, parare due incantesimi). Il tesoro può essere la spada d'argento (colpi più forti), l'armatura (meno danni), gli stivali (più veloce), la candela (mostra dove compariranno i maghi), la pozione, la clessidra (+20 secondi) o una gemma
- **Punti:** mostri 100-800 · Demone 5.000 · chiave 200 · tesoro 1.000 · piano 1.000 più 20 per ogni secondo rimasto (di più dopo ogni Demone) · vita extra a 30.000 e poi ogni 70.000
- **Imprese:** Ammazzademoni (sconfiggi il Demone) · Cacciatore di tesori (il tesoro in 5 piani di fila) · Piano lampo (un piano in meno di 20 secondi)
- **Difficoltà:** Facile (4 vite, 80 secondi a piano, meno mostri e meno danni), Normale (3 vite, 70 secondi), Difficile (3 vite, 60 secondi, più mostri, più forti, incantesimi più veloci); record separati per ogni difficoltà
- **Comandi:** frecce o `W` `A` `S` `D` per camminare · tieni premuto `Spazio` (o `J`) per la spada · `P` pausa
- **Touch:** levetta e pulsante SPADA da tenere premuto

Per giocare apri `games/le-scale-del-demone/index.html` nel browser.

### 💥 Duello sulle Colline — `games/duello-sulle-colline/index.html`

Ispirato ad *Artillery Duel* (1983): il tuo carro armato verde contro i carri dei generali nemici, appostati sulle colline. Si spara un colpo a testa, a turno.

- **La mira:** gira la canna a destra e a sinistra (su e giù la ritocca di un grado alla volta), poi tieni premuto FUOCO: la barra della potenza si carica e, se la tieni troppo, torna indietro. Lascia il pulsante per sparare
- **Il vento:** la freccia in alto mostra da che parte soffia e quanto forte, e cambia a ogni turno. Spinge i proiettili per tutto il volo, e le nuvole si muovono con lui
- **Le colline:** ogni esplosione scava un cratere, e un carro rimasto senza terra sotto scivola giù (una caduta lunga fa un po' di danno). Una collina in mezzo si supera alzando la canna
- **I danni:** più vicino scoppia il colpo, più fa male, e un colpo in pieno sul carro fa molto di più. La barra sopra ogni carro è la sua corazza. Su Facile e Normale resta disegnato il tuo tiro precedente e sulla barra della potenza c'è il segno di quella usata, così si corregge la mira; su Facile si vede anche l'inizio della traiettoria
- **Le battaglie:** si vince distruggendo tutti i carri nemici. Dalla 4ª battaglia i generali sono due, dalla 7ª tre, e più si va avanti più i generali mirano bene. Dopo ogni vittoria il carro viene riparato un po'; la partita finisce quando il tuo carro è distrutto
- **Punti:** 10 per ogni punto di danno inflitto · colpo in pieno 500 · carro nemico distrutto 1.000 × battaglia · vittoria 500 × battaglia più 10 per ogni punto di corazza rimasto
- **Imprese:** Tre in pieno (tre colpi in pieno nella stessa battaglia) · Al primo colpo (colpisci un nemico con il primo tiro di una battaglia) · Senza un graffio (vinci una battaglia senza subire danni)
- **Difficoltà:** Facile (corazza più robusta, vento leggero, l'inizio della traiettoria si vede, i generali mirano male), Normale (si vede il tiro precedente), Difficile (vento forte, nessun aiuto, i generali correggono il tiro in fretta); record separati per ogni difficoltà
- **Comandi:** frecce sinistra e destra per la canna, su e giù per ritoccarla · tieni premuto `Spazio` (o `J`) e lascia per sparare · `P` pausa
- **Touch:** levetta (destra e sinistra per la canna, su e giù per i ritocchi) e pulsante FUOCO da tenere premuto e lasciare

Per giocare apri `games/duello-sulle-colline/index.html` nel browser.

### 🟧 Sedici Battiti — `games/sedici-battiti/index.html`

Ispirato a *jubeat* (2008): una griglia di 4 × 4 quadri e una canzone. Si gioca toccando i quadri, ed è pensato prima di tutto per il telefono; con il telefono in verticale la griglia si allarga a tutto lo schermo e le informazioni vanno sotto.

- **I segnali:** su un quadro compare un riquadro che cresce dal centro; va toccato quando riempie il quadro, a tempo con la musica (diventa giallo quando ci siamo). Due segnali nello stesso momento compaiono a specchio sulla stessa riga: si toccano insieme
- **La melodia:** batteria e basso vanno da soli, e ogni quadro ha la sua nota (le righe più in alto suonano più acute). Toccando i quadri a tempo si suona la melodia, e i segnali disegnano forme sulla griglia: righe, colonne, il giro dei quadri esterni, diagonali, zig zag
- **I punti:** ogni canzone vale fino a 1.000.000. 900.000 si dividono tra i segnali secondo la precisione (PERFETTO pieno, OTTIMO 70%, BENE 40%, MANCATO niente), gli altri 100.000 vengono dalla serie più lunga di segnali presi. Il voto va da E a EXC (tutto perfetto), passando per C (700.000), S (900.000), SS e SSS. La barra in basso mostra la canzone a fette, colorate dal tocco peggiore di ognuna
- **Il concerto:** la prima canzone si supera con 700.000 punti, e il pubblico diventa più esigente: ogni canzone ne chiede 15.000 in più (fino a 900.000). Se una canzone non arriva alla soglia il concerto finisce. Il punteggio della partita è la somma delle canzoni. House, synthpop, groove, chiptune, eurobeat e jungle, poi si ricomincia più veloci
- **Imprese:** Combo piena (una canzone senza mancati) · Voto SS (almeno 950.000 in una canzone) · Cento di fila (100 segnali di fila)
- **Difficoltà:** Facile (canzoni più lente, meno segnali, tempi più larghi, la prima canzone si supera con 650.000), Normale (700.000), Difficile (canzoni più veloci, più segnali e coppie, tempi più stretti, 750.000); record separati per ogni difficoltà
- **Comandi:** sulla tastiera una riga di tasti per ogni riga di quadri: `1` `2` `3` `4` · `Q` `W` `E` `R` · `A` `S` `D` `F` · `Z` `X` `C` `V`, oppure il mouse · `P` pausa
- **Touch:** si toccano direttamente i quadri, anche con più dita insieme

Per giocare apri `games/sedici-battiti/index.html` nel browser.

### 🥷 Il Ninja dell'Ombra — `games/il-ninja-dell-ombra/index.html`

Ispirato a *The Legend of Kage* (1985): il Signore delle Nebbie ha rapito la principessa Kiri, e il ninja dell'Ombra (fascia rossa e lunghi capelli al vento) va a liberarla. Basta un colpo per cadere, come nell'originale.

- **Il viaggio:** il bosco (rami a due altezze sugli alberi), il fiume (si guada piano, tronchi e scogli per saltare), le mura del castello (sporgenze di pietra) e la torre. In ogni percorso il portale in fondo si apre solo dopo aver sconfitto un certo numero di nemici (in alto: NEMICI 3/8). Non ci sono buche né cadute mortali
- **Il salto:** altissimo, fino ai rami e alle sporgenze. Giù + SALTO per scendere da un ramo
- **Il colpo:** lancia uno shuriken davanti (al massimo tre in volo); con la levetta in su lo lancia in diagonale verso l'alto. Se un nemico o un proiettile è vicino, invece sfodera la spada, che colpisce da vicino e respinge shuriken e fuoco: un proiettile respinto torna indietro e colpisce chi lo trova
- **I nemici:** ninja blu e rossi (corrono, saltano sui rami, lanciano shuriken, i rossi due alla volta, e a volte saltano per schivare i tuoi), monaci (sputano palle di fuoco ad arco, servono due shuriken o un colpo di spada) e alla torre il Signore delle Nebbie, che sparisce e ricompare sulle sporgenze lanciando un ventaglio di shuriken. Si sconfiggono tutti, e toccare un ninja nemico fa cadere
- **Le stagioni:** liberata la principessa, il Signore delle Nebbie la rapisce di nuovo e si ricomincia: primavera, estate, autunno, inverno, con nemici più numerosi e svelti
- **Punti:** ninja 100-200 · monaco 300 · proiettile respinto 50 · Signore delle Nebbie 3.000 · percorso 2.000 × tappa · principessa 5.000 × 4 · vita extra a 20.000 e poi ogni 30.000
- **Imprese:** Il maestro è battuto (sconfiggi il Signore delle Nebbie) · Lama che para (5 proiettili respinti nella stessa tappa) · Come un'ombra (una tappa senza perdere vite)
- **Difficoltà:** Facile (5 vite, pochi nemici alla volta, shuriken più lenti, il Signore delle Nebbie lancia uno shuriken alla volta), Normale (3 vite, ventaglio di due), Difficile (3 vite, nemici fitti e veloci, ventaglio di tre); record separati per ogni difficoltà
- **Comandi:** frecce o `A` `D` per correre, su per mirare in alto · `Spazio` (o `J`) colpo · `K` (o `X`) salto (giù + salto per scendere) · `P` pausa
- **Touch:** levetta, pulsante COLPO grande e SALTO piccolo

Per giocare apri `games/il-ninja-dell-ombra/index.html` nel browser.

### 🤼 Re del Ring — `games/re-del-ring/index.html`

Ispirato a *WWF Superstars* (1989): un torneo di wrestling contro sei lottatori, fino alla cintura di campione. Il ring si vede dal pubblico, con le corde, l'arbitro e il pubblico che si agita.

- **Il pugno:** COLPO tira un pugno. Tre di fila stordiscono l'avversario (le stelline sopra la testa): in quel momento non resiste alle prese. Quando l'avversario tira indietro il braccio (che lampeggia) sta per colpire: spostati o colpisci prima
- **La presa:** da vicino, PRESA afferra l'avversario e parte il tiro alla fune: premete COLPO più in fretta che potete (la barra in alto mostra chi sta vincendo, e chi ha più energia tira un po' di più). Chi vince scaraventa l'altro sul tappeto; uno stordito non può resistere
- **La schienata:** PRESA su un avversario a terra lo schiena e l'arbitro conta. Chi è sotto deve premere COLPO in fretta per liberarsi prima del tre: più energia ha perso, più pressioni servono. Quindi prima si stanca l'avversario con pugni e proiezioni, poi si schiena. Vale anche al contrario: se ti schienano, premi!
- **Gli incontri:** tre minuti ciascuno; se il tempo finisce vince chi ha più energia. Toro Bravo, Mister Uragano, la Maschera d'Argento, il Gigante di Pietra, Capitan Vulcano e il Barone Nero, il campione; poi il torneo ricomincia più duro. Un incontro perso si può rigiocare con le rivincite
- **Punti:** pugno 50 · proiezione 300 · liberarsi da una schienata 200 · vittoria 2.000 × incontro più 10 per secondo rimasto e 20 per punto di energia
- **Imprese:** Campione! (batti il Barone Nero) · Schienata lampo (vinci in meno di 30 secondi) · Rimonta (vinci dopo essere sceso sotto il 25% di energia)
- **Difficoltà:** Facile (2 rivincite, avversari più lenti e meno forti nelle prese), Normale (1 rivincita), Difficile (nessuna rivincita, avversari svelti e fortissimi nelle prese); record separati per ogni difficoltà
- **Comandi:** frecce o `W` `A` `S` `D` per muoverti · `Spazio` (o `J`) colpo, da premere in fretta nelle prese · `K` (o `X`) presa e schienata · `P` pausa
- **Touch:** levetta, pulsante COLPO grande e PRESA piccolo

Per giocare apri `games/re-del-ring/index.html` nel browser.

### 💧 Gocce in Battaglia — `games/gocce-in-battaglia/index.html`

Ispirato ad *Ataxx* (1990): le tue gocce blu contro le gocce rosse del computer, su una griglia di 7 × 7 con qualche casella bloccata. Si gioca toccando la griglia; con il telefono in verticale la griglia si allarga e le informazioni vanno sotto.

- **La mossa:** tocca una tua goccia e poi una casella vuota. Nelle 8 caselle intorno (in verde) la goccia si duplica: resta dov'è e ne nasce un'altra. Nelle caselle a due passi (in giallo) salta: arriva più lontano, ma lascia vuota la casella di partenza
- **La conquista:** dove arriva la goccia, tutte le gocce rosse nelle caselle intorno diventano blu (e lo stesso vale per le mosse dell'avversario)
- **La fine:** quando la griglia è piena, o un colore non ha più gocce, vince chi ne ha di più. Chi non può muovere passa, e l'altro continua a riempire. Il pareggio non basta per andare avanti
- **Gli avversari:** Goccia Pigra, Goccia Golosa, Bolla Furba, Spruzzo, Pozza Scura, Onda Rossa, Tempesta e il Gran Maestro. I primi guardano solo la mossa che fanno, i successivi anche la tua risposta, il Gran Maestro ancora più avanti; ognuno ogni tanto sbaglia. Ogni sfida ha una disposizione diversa di caselle bloccate. Dopo il Gran Maestro si ricomincia, contro avversari più attenti
- **Il tempo:** per ogni mossa c'è un tempo (la barra verde); se scade, la goccia muove da sola
- **Punti:** per ogni mossa, le gocce conquistate al quadrato × 10 · vittoria 1.000 × sfida più 100 per ogni goccia di vantaggio
- **Imprese:** Otto in un colpo (conquista tutte e 8 le gocce intorno con una mossa) · Cappotto (dalla terza sfida in poi, vinci senza lasciare gocce all'avversario) · Allievo del Maestro (batti il Gran Maestro)
- **Difficoltà:** Facile (2 rivincite, 25 secondi per mossa, avversari che sbagliano spesso), Normale (1 rivincita, 18 secondi), Difficile (nessuna rivincita, 12 secondi, avversari che sbagliano poco); record separati per ogni difficoltà
- **Comandi:** clic su una tua goccia e poi sulla casella, oppure frecce per il cursore e `Spazio` (o `J`) per scegliere, `Esc` annulla · `P` pausa
- **Touch:** si toccano direttamente le gocce e le caselle

Per giocare apri `games/gocce-in-battaglia/index.html` nel browser.

### 🎸 Chitarra Infuocata — `games/chitarra-infuocata/index.html`

Ispirato a *Guitar Freaks* (1998): sul palco con la chitarra elettrica, e si suona con due mani. Batteria e basso vanno da soli; la chitarra la suoni tu, e ogni pennata giusta suona l'accordo della sua nota (distorto, come si deve).

- **La mano sinistra (i tasti):** le note scendono su tre corde colorate. Con la levetta (o le frecce) tieni il tasto giusto: a sinistra il rosso, su il verde, a destra il blu. Gli accordi di due tasti, legati da una barra, sono le diagonali: su a sinistra rosso+verde, su a destra verde+blu. I cerchi in basso mostrano i tasti che stai tenendo
- **La mano destra (la pennata):** premi PLETTRO quando la nota arriva sulla linea. Se tieni il tasto sbagliato la nota è STONATA e conta come mancata. Le note seguono un giro di chitarra: le note più acute stanno più a destra sul manico
- **L'urlo:** in fondo a ogni frase compare una fascia URLO: dai un colpo di levetta in giù (o freccia giù) mentre è accesa, e il chitarrista alza la chitarra al cielo (bonus 500 ed energia)
- **L'energia:** le note mancate e stonate la fanno scendere, quelle prese la fanno risalire; se finisce il pubblico fischia e il concerto finisce. Il pubblico alza le mani quando l'energia è alta
- **Il concerto:** rock'n'roll, punk, surf, hard rock, metal e una ballata rock, poi si ricomincia più veloci; ogni canzone ha più note e accordi
- **Punti:** PERFETTO 300 · OTTIMO 200 · BENE 100, e ogni nota di fila aggiunge l'1% (fino al doppio) · urlo 500 · canzone 1.000 × canzone più un voto da D a S · combo perfetta 1.500 × canzone
- **Imprese:** Combo perfetta (una canzone senza note mancate) · Tutti gli urli (tutti gli urli di una canzone) · Padrone del palco (5 canzoni nello stesso concerto)
- **Difficoltà:** Facile (canzoni più lente, meno note e accordi, un errore costa poco), Normale, Difficile (canzoni più veloci, più note, accordi e cambi, un errore costa caro); record separati per ogni difficoltà
- **Comandi:** frecce o `W` `A` `S` `D` per il tasto (su+sinistra e su+destra per gli accordi, giù per l'urlo) · `Spazio` (o `J`) la pennata · `P` pausa
- **Touch:** la levetta a sinistra tiene il tasto, il pulsante PLETTRO a destra dà la pennata

Per giocare apri `games/chitarra-infuocata/index.html` nel browser.

### 🛡️ Il Cavaliere Temerario — `games/cavaliere-temerario/index.html`

Ispirato a *Dragon's Lair* (1983): il drago Brace tiene prigioniera la principessa Dafne in fondo al castello, e il cavaliere Dario deve arrivarci. Non si cammina e non si salta a piacere: in ogni stanza i pericoli arrivano uno dopo l'altro, e per ognuno c'è una sola mossa giusta, al momento giusto.

- **Il lampo:** quando un pericolo sta per colpire, lampeggia il punto da cui ci si salva: l'uscita a sinistra o a destra, il cornicione o la corda in alto, il mostro da colpire, il pavimento per abbassarsi. La barretta sotto il cavaliere mostra quanto tempo resta
- **Le mosse:** levetta su per saltare (pavimento che crolla, macigno, corda sul baratro), giù per abbassarsi sotto la lama, a sinistra o a destra per scappare dalle fiamme o correre verso l'uscita · SPADA contro scheletri, goblin, serpenti, pipistrelli e il drago
- **Gli errori:** una mossa sbagliata, troppo tardi o molto prima del lampo, e il cavaliere fa una brutta fine (bruciato, schiacciato, giù nel baratro): si perde una vita e si ricomincia la stanza
- **Il castello:** otto stanze in ordine casuale (la sala delle torce, il ponte che crolla, la cripta, la cucina, il pozzo dei serpenti, la biblioteca stregata, il fiume sotterraneo, la sala del trono), poi il covo del drago. Salvata Dafne si guadagna una vita, il drago si risveglia e si ricomincia, con meno tempo per reagire
- **Punti:** ogni pericolo superato 100-200 (di più se reagisci in fretta) × stanza · stanza superata 1.000 × stanza · drago 10.000, e ogni giro vale di più
- **Imprese:** Ammazzadraghi (sconfiggi il drago e salva Dafne) · Senza un graffio (5 stanze di fila senza morire) · Riflessi di fulmine (5 pericoli di fila reagendo in meno di 0,4 secondi)
- **Difficoltà:** Facile (5 vite, compare anche la freccia della mossa, più tempo), Normale (4 vite, solo il lampo), Difficile (3 vite, il lampo dura poco e il tempo è pochissimo); record separati per ogni difficoltà
- **Comandi:** frecce o `W` `A` `S` `D` per le direzioni · `Spazio` (o `J`) spada · `P` pausa
- **Touch:** una spinta della levetta a sinistra nella direzione giusta, il pulsante SPADA a destra

Per giocare apri `games/cavaliere-temerario/index.html` nel browser.

### 🀄 Le Tessere di Giada — `games/tessere-di-giada/index.html`

Ispirato a *Shanghai* (1986, poi in sala giochi): il solitario con le tessere del mahjong. Sul tavolo verde ci sono tessere impilate su più piani; bisogna toglierle tutte, due uguali alla volta, prima che finisca il tempo.

- **Le tessere libere:** si può prendere una tessera solo se non ha niente sopra e ha scoperto il lato sinistro o il lato destro. A Facile le tessere bloccate sono più scure
- **Le tessere:** cerchi, bambù e numeri da 1 a 9, i quattro venti (N, E, S, O), tre draghi (rosso, verde, bianco) e due fiori (il pruno e il sole); ognuna va con una uguale
- **I tavoli:** la piramide, il ponte e la fortezza, poi si ricomincia con meno tempo. Ogni tavolo si può sempre finire; se però non resta nessuna coppia libera le tessere si rimescolano, e costa qualche secondo
- **Il tempo:** quando finisce si perde una vita e si continua lo stesso tavolo con un po' di tempo in più; senza vite la partita è finita
- **Punti:** coppia 20 × tavolo · le coppie fatte a meno di 3 secondi l'una dall'altra fanno catena (× 2, × 3... fino a × 10) · tavolo liberato 1.000 più 10 per secondo avanzato, × tavolo
- **Imprese:** Catena di giada (8 coppie di fila, ognuna a meno di 3 secondi dalla precedente) · Mani svelte (un tavolo liberato con almeno il 40% del tempo) · Tavolo pulito (un tavolo senza coppie sbagliate, aiuti, rimescolate né tempo scaduto)
- **Difficoltà:** Facile (tanto tempo, tessere bloccate scurite, 3 aiuti per tavolo), Normale (1 aiuto, una coppia sbagliata costa 2 secondi), Difficile (2 vite, poco tempo, nessun aiuto, una coppia sbagliata costa 4 secondi); record separati per ogni difficoltà
- **Comandi:** clic su una tessera e poi su quella uguale, oppure frecce o `W` `A` `S` `D` per il cursore e `Spazio` (o `J`) per scegliere · `H` aiuto · `X` annulla · `P` pausa
- **Touch:** si toccano direttamente le tessere; AIUTO in alto mostra una coppia

Per giocare apri `games/tessere-di-giada/index.html` nel browser.

### ⛳ Green d'Oro — `games/green-d-oro/index.html`

Ispirato ai golf da sala giochi come *Golden Tee* (1989): nove buche viste dall'alto, con fairway, erba alta, alberi, bunker, laghetti e il vento che sposta la palla.

- **Mira e bastone:** all'inizio di ogni colpo la mira punta già alla bandiera (o alla curva del fairway) e il bastone è scelto per la distanza; la levetta a sinistra e a destra corregge la mira, su e giù cambia bastone (legno 1 e 3, ferri 5, 7 e 9, wedge, sand, putter). Il cerchio mostra dove arriva il tiro a piena forza
- **Lo swing:** un tocco di COLPO fa partire la barra, il secondo fissa la forza, il terzo va dato quando l'ago torna sulla linea bianca: prima tira a sinistra, dopo a destra (di più con i bastoni lunghi). Se la barra torna a zero senza secondo tocco il colpo non parte
- **Il campo:** dall'erba alta la palla va meno lontano, dal bunker molto meno (tranne con il sand); in acqua o fuori limite è un colpo di penalità e si tira di nuovo da dov'eri; gli alberi fermano la palla. Il vento sposta i tiri lunghi
- **Il green:** da vicino si vedono le frecce della pendenza, e la palla la segue; per imbucare deve arrivare piano. Dopo il par + 4 la palla si raccoglie
- **Il margine:** ogni giro di nove buche hai un margine di colpi sopra il par; ogni colpo sopra il par lo consuma, ogni colpo sotto lo restituisce. Se scende sotto zero la partita è finita. A ogni giro più vento e green più veloci
- **Punti:** par 1.200 · birdie 3.000 · eagle 7.000 · buca in uno 20.000, tutto × giro · giro finito 5.000 meno 500 per colpo sopra il par, × giro
- **Imprese:** Eagle! (due colpi sotto il par in una buca) · Putt da lontano (un putt imbucato da almeno 8 metri) · Giro in par (nove buche al par o sotto)
- **Difficoltà:** Facile (margine 8, poco vento, swing lento, si vede dove il vento porta la palla), Normale (margine 6), Difficile (margine 4, vento forte, green in pendenza, swing rapido); record separati per ogni difficoltà
- **Comandi:** frecce o `W` `A` `S` `D` per mira e bastone · `Spazio` (o `J`) per lo swing · `P` pausa
- **Touch:** la levetta a sinistra per mira e bastone, il pulsante COLPO a destra per lo swing

Per giocare apri `games/green-d-oro/index.html` nel browser.

### 🛹 Rampa Volante — `games/rampa-volante/index.html`

Ispirato ai giochi di skateboard da sala giochi come *720°* (1986), ma tutto sull'halfpipe: si pompa per prendere velocità, si esce dal bordo della rampa e in aria si gira e si afferra la tavola. Ogni parco dura 50 secondi e chiede un punteggio minimo.

- **Pompare:** tieni giù la levetta mentre scendi lungo la curva e lasciala mentre risali: a ogni passaggio vai più veloce e voli più in alto (fino a oltre 5 metri sopra il bordo). Tenerla giù mentre risali fa perdere velocità
- **In aria:** levetta a sinistra o a destra per girare su te stesso; quando la lasci la rotazione rallenta e si ferma. PRESA tenuta afferra la tavola, e la levetta in quel momento dice quale presa: su Nosegrab, giù Tailgrab, di lato Indy, ferma Method. Più a lungo la tieni, più vale
- **Atterrare:** bisogna arrivare dritti (a mezzo giro esatto o a giro intero, con un po' di margine) e con la presa già lasciata; altrimenti si cade, si perde la combo e un paio di secondi, e si riparte dal bordo
- **I parchi:** il cortile della scuola, il lungomare e il parcheggio di notte, poi si ricomincia con punteggi da fare più alti
- **Punti:** altezza (50 al metro) · 180 200, 360 600, 540 1.200, 720 2.500, 900 5.000 · presa 250 più 600 al secondo · combo + 25% a trucco fino a × 3 · un trucco uguale a uno dei due precedenti vale la metà · parco superato 1.000 × parco più metà dei punti in più
- **Imprese:** Settecentoventi (atterra un 720) · Serie perfetta (15 trucchi di fila senza cadere) · Tre parchi (supera il parcheggio di notte)
- **Difficoltà:** Facile (atterraggi più larghi, punteggi più bassi, un pallino dice quando sei dritto), Normale, Difficile (bisogna atterrare molto dritti, punteggi più alti); record separati per ogni difficoltà
- **Comandi:** frecce o `W` `A` `S` `D` (giù per pompare, sinistra e destra per girare) · `Spazio` (o `J`) presa · `P` pausa
- **Touch:** la levetta a sinistra, il pulsante PRESA a destra

Per giocare apri `games/rampa-volante/index.html` nel browser.

### 🎯 Freccette al Bar — `games/freccette-al-bar/index.html`

Ispirato ai bersagli elettronici dei bar e delle sale giochi: si gioca a 301 contro otto sfidanti, dal barista Gino al Campione del Bar.

- **La partita:** a turno tre freccette; i punti si scalano da 301 e bisogna arrivare esattamente a zero. A Normale e Difficile l'ultima freccetta deve finire su un doppio (o sul centro da 50); chi va sotto zero (o resta a 1) sballa e il turno non conta
- **Mirare:** la levetta sposta il mirino, ma la mano trema da sola. Tieni premuto TIRA per trattenere il fiato: per un attimo la mano si calma (la barra FIATO è verde), poi trema più di prima. Lascia per tirare: la freccetta va dove è il mirino in quel momento
- **Il tabellone:** a destra i punti che restano a te e allo sfidante, le freccette del turno e, a Facile e Normale, la chiusura suggerita (per esempio T20 · D20)
- **Gli sfidanti:** otto avversari sempre più precisi; battuto il Campione del Bar si ricomincia, e sono tutti più bravi. Ogni partita persa costa un gettone, e la rivincita la inizia chi ha perso
- **Punti:** 10 per ogni punto fatto · 180 bonus 5.000 · partita vinta 2.000 più 30 × la chiusura e 5 × i punti rimasti allo sfidante, × sfida
- **Imprese:** Centottanta! (tre triple 20 in un turno) · Chiusura al centro (vinci chiudendo sul centro da 50) · Campione del bar (batti l'ottavo sfidante)
- **Difficoltà:** Facile (3 gettoni, la mano trema poco, si chiude con qualsiasi tiro), Normale (2 gettoni, chiusura con un doppio), Difficile (1 gettone, la mano trema di più, niente suggerimenti); record separati per ogni difficoltà
- **Comandi:** frecce o `W` `A` `S` `D` per il mirino · `Spazio` (o `J`) tenuto per trattenere il fiato, lasciato per tirare · `P` pausa
- **Touch:** la levetta a sinistra per il mirino, il pulsante TIRA a destra

Per giocare apri `games/freccette-al-bar/index.html` nel browser.

### 🥏 Tiro al Piattello — `games/tiro-al-piattello/index.html`

Ispirato al tiro a volo di *Hyper Sports* (1984): sul campo ci sono due casette che lanciano i piattelli, quella alta a sinistra e quella bassa a destra.

- **Le serie:** a ogni serie esce un piattello da una casetta, oppure una doppietta (uno da ciascuna, insieme). Hai due colpi per serie, anche per le doppiette
- **Mirare:** la levetta muove il mirino, che accelera più a lungo la tieni spinta; il cerchio è la rosa dei pallini: il piattello si rompe se è dentro quando spari. Conviene seguire il piattello e sparare mentre lo accompagni
- **I turni:** ogni turno ha 8 piattelli singoli e alcune doppiette (3 nel primo, poi una in più a turno) e chiede un numero minimo di piattelli rotti. Superato un turno, i piattelli vanno più veloci; se non basta, la gara è finita
- **Punti:** piattello 100-200 (di più se lo rompi appena esce), × turno · doppietta 300 × turno · turno superato 1.000 × turno più 100 per ogni piattello oltre il minimo · turno perfetto 5.000 × turno
- **Imprese:** Turno perfetto (tutti i piattelli di un turno) · Cinque doppiette (entrambi i piattelli in 5 doppiette di fila) · Tiratore scelto (5 turni nella stessa gara)
- **Difficoltà:** Facile (rosa più larga, piattelli più lenti, basta la metà), Normale (servono circa 3 piattelli su 5), Difficile (rosa più stretta, piattelli più veloci, servono quasi 3 su 4); record separati per ogni difficoltà
- **Comandi:** frecce o `W` `A` `S` `D` per il mirino · `Spazio` (o `J`) fuoco · `P` pausa
- **Touch:** la levetta a sinistra per il mirino, il pulsante FUOCO a destra

Per giocare apri `games/tiro-al-piattello/index.html` nel browser.

### 🏇 Il Galoppo d'Oro — `games/galoppo-d-oro/index.html`

Ispirato ai giochi di corse dei cavalli da sala giochi: sei il fantino, contro sette cavalli che corrono ognuno a modo suo (chi parte forte, chi sta nel gruppo, chi rimonta alla fine), in otto corse dal Premio dei Puledri al Gran Premio.

- **Il fiato:** ogni tocco di SPINTA fa accelerare il cavallo per un attimo e consuma fiato; quando non spingi il fiato torna, piano. Qualche tocco ogni tanto si regge per tutta la corsa, ma un cavallo senza fiato rallenta molto: il grosso va tenuto per lo scatto finale
- **La frusta:** negli ultimi 200 metri (suona la campanella) ogni tocco è un colpo di frusta: vale di più e consuma di più. Il fiato pieno basta per poco più di 100 metri di frusta
- **Le corsie:** levetta su verso la corda (l'interno), giù verso l'esterno; non si entra in una corsia occupata. In curva le corsie esterne sono più lunghe; chi resta chiuso dietro un cavallo più lento deve andare al suo passo
- **La gara:** in fondo allo schermo la striscia con tutti i cavalli e le curve; in alto la posizione (verde se è buona per qualificarsi) e il fiato. Per passare alla corsa dopo bisogna arrivare tra i primi; altrimenti si spende un gettone e si ricorre
- **Punti:** 1° 5.000 · 2° 3.000 · 3° 1.800 · 4° 1.000 · 5° 500, più 150 per lunghezza di vantaggio sul secondo, tutto × corsa
- **Imprese:** Vittoria per distacco (almeno 5 lunghezze) · Rimonta dall'ultimo posto (vincere una corsa in cui a metà gara eri ultimo) · Il Gran Premio (vincere l'ottava corsa)
- **Difficoltà:** Facile (qualificati i primi 4, avversari più lenti, 2 gettoni), Normale (primi 3, 2 gettoni), Difficile (primi 2, avversari più forti, 1 gettone); record separati per ogni difficoltà
- **Comandi:** frecce su e giù o `W` `S` per la corsia · `Spazio` (o `J`) a tocchi · `P` pausa
- **Touch:** la levetta a sinistra per la corsia, il pulsante SPINTA a destra

Per giocare apri `games/galoppo-d-oro/index.html` nel browser.

### 🧟 L'Ultima Orda — `games/ultima-orda/index.html`

Ispirato ai giochi di sopravvivenza alle orde come *Vampire Survivors* (2022): una notte piena di zombie, e si sceglie dove passarla. Ogni ambientazione ha la sua storia in cinque capitoli, raccontata tra un capitolo e l'altro, e un boss alla fine.

- **Le ambientazioni:** *La Città* (Marta, rider di pizze, deve arrivare al tetto del grattacielo dove atterra l'elicottero; boss il Gigante del Cantiere, che carica), *L'Ospedale* (il dottor Elia cerca la cura nel laboratorio sotterraneo; boss il Primario, che sputa veleno e chiama i pazienti), *Il Luna Park* (il piccolo Teo deve riaccendere le luci per guidare i soccorsi; boss Bubu il Clown, che rimbalza e chiama rinforzi), *Il Porto* (la capitana Nadia deve portare fuori la sua nave; boss il Capitano Abissale, che fa roteare l'ancora), *La Scuola* (Giulia deve portare i compagni fino al pullman della gita; boss il Bidello, che fa tre cariche di fila con il carrello), *La Montagna* (il maestro di sci Luca deve arrivare alla diga dove atterra l'elicottero; boss lo Yeti, che lancia blocchi di ghiaccio), *Il Centro Commerciale* (la guardia giurata Sara deve portare i clienti sul tetto; boss il Manichino Gigante, che salta e ricade dove sei: si vede il cerchio rosso). Le storie completate hanno la stella ★ nel menu
- **Le mappe:** ogni capitolo si gioca in un posto diverso, con il suo pavimento e i suoi ostacoli: la piazza con le panchine, il mercato coperto con i banchi, la metropolitana con i binari, le colonne e i vagoni, il cantiere con le impalcature, i corridoi con gli armadietti, la palestra, il supermercato con gli scaffali, il cinema con le file di poltrone, il bosco di abeti, la diga ghiacciata, il tetto con la piazzola dell'elicottero e così via. Gli ostacoli cambiano posizione a ogni partita (gli stessi posti, disposti ogni volta in modo un po' diverso). Nella Notte infinita il posto cambia a ogni ondata
- **La mappa:** in basso a destra c'è la minimappa (tu in verde, gli zombie in rosso, il boss, i cuori e gli ostacoli); con `M`, o toccandola, si apre grande e il gioco aspetta
- **Sopravvivere:** ti muovi con la levetta e le armi sparano da sole al bersaglio giusto; SCATTO è uno scatto veloce in cui gli zombie non ti toccano (ogni 3 secondi). I primi quattro capitoli si superano resistendo 55 secondi, il quinto sconfiggendo il boss (una freccia indica dov'è); tra un capitolo e l'altro ti curi un po'
- **Gli zombie:** quelli normali, i corridori, gli striscianti (bassi, a un passo da te scattano in avanti), i bestioni (tanta salute), i gonfi (scoppiano quando muoiono o ti toccano: l'esplosione ferisce te e anche gli zombie vicini), gli sputatori (tengono le distanze e sputano acido), i corazzati (uno scudo davanti: meglio colpirli di lato o da dietro), i divisori (morendo si spezzano in tre piccoli zombie velocissimi) e gli urlatori (stanno lontani e con un urlo fanno correre più veloci gli zombie intorno: vanno presi per primi); i tipi nuovi arrivano capitolo dopo capitolo, e più si va avanti più sono e più sono forti
- **Gli zombie élite:** dal secondo capitolo, ogni tanto arriva uno zombie élite, più grosso, con l'alone dorato e tanta salute: sconfitto lascia un forziere, che regala un potenziamento
- **Il boss di metà storia:** nel terzo capitolo, dopo qualche secondo, arriva un boss intermedio, e il capitolo finisce solo quando è sconfitto: il Saldatore della Metro (un raggio lungo che ruota: prima si vede la linea rossa di mira), la Caposala (apre un cerchio viola da cui escono sei zombie e si teletrasporta), il Mago Zombini e la Commessa Fantasma (diventano quasi invisibili e riappaiono colpendo dove sei: si vede il cerchio rosso), il Disinfestatore del Molo e il Cuoco del Rifugio (lasciano una scia di veleno e lanciano bombe di gas che formano pozze verdi). Sconfitto, lascia un forziere
- **Potenziarsi:** gli zombie lasciano cristalli di esperienza (e ogni tanto un cuore). A ogni livello scegli tra tre carte: un'arma nuova (fino a sei armi insieme) o il livello successivo di una che hai (fino al 5), oppure una miglioria (fino al 5)
- **Le armi:** pistola · fucile a pompa (rosa di pallini a breve distanza) · molotov (fuoco sul terreno) · lame rotanti (ti girano intorno) · scarica elettrica (salta da uno zombie all'altro) · balestra (un dardo che trapassa una fila intera) · boomerang (colpisce all'andata e al ritorno) · granate (lanciate dove gli zombie sono più fitti, esplodono e li respingono) · lanciafiamme (una lingua di fuoco corta, sempre accesa) · drone (ti gira intorno e spara da solo; fino a tre droni)
- **Le migliorie:** scarpe da corsa (velocità), giubbotto (salute massima), calamita (raccogli da lontano), adrenalina (armi più veloci), munizioni pesanti (danno), kit medico (ti curi da solo), mirino (colpi critici a danno doppio), corazza (meno danni subiti), quadrifoglio (più esperienza e più cuori), riflessi (lo scatto si ricarica prima), raggio d'azione (area e gittata di fuoco, granate, lame, dardi e boomerang)
- **La Notte infinita:** completata la storia di un'ambientazione, si sblocca la sua Notte infinita: ondate di un minuto, sempre più fitte e forti, e dalla quarta ondata ogni tre torna un boss (tutti i boss, intermedi e finali, a turno, ogni volta più forti) e ogni tanto uno zombie élite. Si può continuare subito dopo l'epilogo tenendo tutti i potenziamenti (l'orda parte forte come al quinto capitolo), oppure sceglierla nel menu (STORIA / NOTTE INFINITA) e partire da zero. Si gioca finché si resiste: conta il tempo
- **L'equipaggiamento:** in pausa e a fine partita c'è l'elenco delle armi e delle migliorie prese, con il livello (●●●○○) e cosa fa ognuna
- **Punti:** zombie 10 × capitolo (bestioni e sputatori di più) · capitolo superato 1.000 × capitolo · boss di metà storia 3.000 · boss finale 5.000 · storia completata 10.000 più 50 per punto di salute rimasto · nella Notte infinita ondata superata 500 × ondata e boss 5.000 × boss
- **Imprese:** Sopravvissuto (completa una storia) · Cinquecento (500 zombie nella stessa partita) · Tutte le notti (completa le storie di tutte le sette ambientazioni, anche in partite diverse)
- **Difficoltà:** Facile (più salute, zombie più deboli e meno numerosi), Normale, Difficile (meno salute, zombie più forti e più numerosi); record separati per ogni difficoltà
- **Comandi:** frecce o `W` `A` `S` `D` per muoversi e scegliere le carte · `Spazio` (o `J`) scatto, conferma della carta e pagina successiva della storia · `M` mappa · `P` pausa
- **Touch:** la levetta a sinistra, il pulsante SCATTO a destra; le carte, le pagine della storia e la minimappa si toccano

Per giocare apri `games/ultima-orda/index.html` nel browser.

### 🚕 Taxi Matto — `games/taxi-matto/index.html`

Ispirato a *Crazy Taxi* (1999): un taxi giallo in una città vista dall'alto, piena di traffico, e un orologio che corre. Si guadagna portando i clienti dove vogliono andare, il più in fretta possibile.

- **La città:** un reticolo di isolati e strade con le auto che circolano (a destra, svoltano agli incroci, suonano il clacson se ti fermi davanti a loro). Ci sono dodici mete, dalla Stazione alla Pizzeria, che cambiano posto a ogni partita, e parchi e piazze che si possono tagliare: nei parchi l'erba rallenta e ci sono gli alberi, in piazza la fontana. In basso a destra la mappa della città
- **Guidare:** il taxi va nella direzione in cui punti la levetta (o le frecce): gira verso di lei e accelera; lasciandola rallenta. Se punti all'indietro frena e fa un'inversione a U. Nelle curve strette sbanda e lascia i segni delle gomme. TURBO tenuto premuto finché c'è carica; ogni corsa la ricarica un po'
- **I clienti:** aspettano sul marciapiede e salutano; l'anello intorno dice quanto è lontana la loro meta (verde vicina, giallo media, rosso lontana), quelli con la stella ★ hanno fretta: meno tempo, ma pagano il 60% in più. Fuori dallo schermo li indicano le frecce colorate ai bordi. Per farli salire basta fermarsi (o quasi) accanto a loro
- **La corsa:** in alto la meta, i metri che mancano e la barra del tempo del cliente; la freccia gialla sopra il taxi indica la direzione e il cerchio tratteggiato davanti alla meta è dove lasciarlo. Se il tempo del cliente finisce scende e non paga
- **Il tempo:** l'orologio della partita parte da 60 secondi (75 a Facile, 50 a Difficile) e ogni consegna ne aggiunge: di più per le corse lunghe e per quelle veloci, un po' meno man mano che il turno va avanti. Ogni sei corse arriva l'ora di punta, con più traffico. Quando l'orologio arriva a zero il turno finisce
- **Punti (euro):** ogni corsa paga in base alla distanza · LAMPO (arrivi con quasi metà del tempo ancora da parte): mancia pari alla corsa e più secondi · BENE (più di un quinto): mezza mancia · sfiorare una macchina a tutta velocità (SFIORATO!) dà una mancia in più, che cresce se ne sfiori più di fila · un botto contro un muro, un albero o un'auto toglie 3 € di mancia. A fine turno la patente: da Principiante a Leggenda della città
- **Imprese:** Tre lampo (tre corse LAMPO di fila) · Guida da manuale (cinque corse di fila senza botti) · Turno da record (20 corse nella stessa partita)
- **Difficoltà:** Facile (più tempo per cominciare e per ogni corsa, meno traffico), Normale, Difficile (meno tempo, clienti più frettolosi, più traffico); record separati per ogni difficoltà
- **Comandi:** frecce o `W` `A` `S` `D` per la direzione · `Spazio` (o `J`) turbo · `P` pausa
- **Touch:** la levetta a sinistra, il pulsante TURBO a destra

Per giocare apri `games/taxi-matto/index.html` nel browser.

### 🍉 Affettafrutta — `games/affettafrutta/index.html`

Ispirato a *Fruit Ninja* (2010): la frutta viene lanciata in aria sopra un tagliere di legno e va tagliata al volo con un fendente.

- **Tagliare:** trascina il dito sullo schermo, o tieni premuto il mouse e trascina: la lama segue il gesto e lascia una scia bianca. Ogni frutto tagliato si divide in due metà che mostrano l'interno (l'anguria rossa con i semi, il kiwi verde, l'arancia a spicchi…) e schizza succo sul tagliere. Con la tastiera: le frecce muovono la lama, `Spazio` tenuto premuto taglia
- **La frutta:** mela, arancia, anguria, limone, kiwi, cocco, fragola, prugna e banana; arriva a ondate, tutta insieme o una dopo l'altra, sempre di più man mano che si va avanti. Tra la frutta volano le bombe: non vanno toccate
- **Combo:** tre frutti o più con lo stesso fendente (senza staccare il dito e senza fermarti) valgono 10 punti in più per ogni frutto della combo
- **Classico:** ogni frutto che cade senza essere tagliato è una ✕; alla terza la partita finisce, e tagliare una bomba la finisce subito. Ogni 500 punti torna una vita
- **Arcade:** 60 secondi; una bomba toglie 10 punti e fa sparire la frutta in volo. Le banane colorate sono speciali: blu (gelo, tutto rallenta per 5 secondi), rossa (frenesia, per 5 secondi la frutta arriva anche dai lati), dorata (punti doppi per 7 secondi). Allo scadere arriva la melagrana: resta sospesa in aria qualche secondo e ogni colpo vale 10 punti, avanti e indietro più veloce che puoi
- **Punti:** 10 per frutto · combo: 10 in più per ogni frutto della combo · melagrana: 10 per colpo
- **Imprese:** Combo da sei (6 frutti con un fendente) · Cento al volo (in Classico, 100 frutti di fila senza farne cadere uno) · Melagrana sfinita (in Arcade, 20 colpi alla melagrana)
- **Difficoltà:** Facile (frutta più lenta, meno bombe, ondate più piccole), Normale, Difficile (frutta più veloce, più bombe, ondate più grandi); record separati per ogni difficoltà, comuni alle due modalità
- **Comandi:** mouse (tieni premuto e trascina) · oppure frecce o `W` `A` `S` `D` e `Spazio` (o `J`) tenuto · `P` pausa
- **Touch:** si taglia trascinando il dito sul gioco; ❚❚ per la pausa

Per giocare apri `games/affettafrutta/index.html` nel browser.

### 🏗️ Palazzo in Bilico — `games/palazzo-in-bilico/index.html`

Ispirato a *Tower Bloxx* (2005): sei il gruista e costruisci una città, un palazzo dopo l'altro, lasciando cadere i piani uno sopra l'altro.

- **La gru:** il piano dondola appeso alla fune come un pendolo; tocca lo schermo (o premi `Spazio`) per lasciarlo. Cade con lo slancio del dondolio, quindi va lasciato un attimo prima di trovarsi sopra il palazzo. Una linea tratteggiata segna il centro del piano di sotto
- **L'atterraggio:** PERFETTO se è allineato al millimetro (il piano si incastra dritto), BENE se sporge un po', IN BILICO se sporge molto (traballa ma resta). Se il centro del piano finisce oltre il bordo, il piano cade giù e perdi uno dei piani di scorta: 3 (5 a Facile); finiti quelli il cantiere chiude
- **L'ondeggiare:** i piani storti fanno ondeggiare la torre, sempre di più in alto, e il bersaglio si sposta; i PERFETTI la calmano. La barra a sinistra mostra quanto ondeggia. Più il palazzo è alto e più dondola la gru; dal terzo palazzo anche il vento sposta avanti e indietro il carrello della gru
- **I palazzi:** la Casa Rossa (8 piani), il Condominio Azzurro (10), l'Albergo Giallo (12), la Torre Bianca (15), il Palazzo Verde (18), il Grattacielo di Vetro (22) e poi grattacieli da 25 piani. L'ultimo piano è il tetto, con l'antenna e la luce rossa: messo quello il palazzo è finito e compare nella città sullo sfondo. Salendo il cielo si scurisce fino alle stelle
- **Gli abitanti:** ogni piano porta abitanti (4 se PERFETTO, 3 se BENE, 1 se IN BILICO), e le loro finestre si accendono
- **Punti:** PERFETTO 200 × i perfetti di fila (fino a ×5) · BENE 100 · IN BILICO 40 · palazzo finito 100 per piano, +50% se non hai perso piani · dal secondo palazzo in poi ogni palazzo vale il 25% in più
- **Imprese:** Mano ferma (5 PERFETTI di fila) · Senza sbavature (un palazzo senza perdere piani) · Il grattacielo (finisci il sesto palazzo, il Grattacielo di Vetro)
- **Difficoltà:** Facile (5 piani di scorta, la gru dondola piano), Normale, Difficile (la gru dondola di più e il PERFETTO è più stretto); record separati per ogni difficoltà
- **Comandi:** `Spazio`, `J`, freccia giù o clic per lasciare il piano · `P` pausa
- **Touch:** tocca lo schermo per lasciare il piano; ❚❚ per la pausa

Per giocare apri `games/palazzo-in-bilico/index.html` nel browser.

### 🛬 Torre di Controllo — `games/torre-di-controllo/index.html`

Ispirato a *Flight Control* (2009): sei il controllore di volo di un piccolo aeroporto e disegni la rotta di ogni aereo fino alla sua pista.

- **Disegnare la rotta:** tieni premuto (dito o mouse) su un aereo e trascina: l'aereo segue la linea tratteggiata che disegni, e alla fine della linea prosegue dritto. Quando la linea arriva alla pista giusta si aggancia e diventa del colore della pista. Si può ridisegnare la rotta in qualsiasi momento, e col touch si possono guidare due aerei insieme con due dita
- **Le piste:** i jet rossi atterrano sulla pista lunga rossa, gli aerei a elica gialli sulla pista gialla, gli elicotteri blu sull'eliporto H. Le piste si prendono dal lato delle frecce lampeggianti (gli elicotteri da qualsiasi lato); un aereo che arriva di traverso passa oltre
- **Il traffico:** gli aerei arrivano dai bordi (un punto esclamativo colorato li annuncia un paio di secondi prima), sempre più spesso e un po' più veloci. Senza rotta volano dritti e ai bordi dello schermo tornano indietro. Ogni tanto arriva un jet VIP con la stella, più veloce. Se due aerei si avvicinano troppo compare un cerchio rosso e suona l'allarme; se si toccano è la fine
- **Gli aeroporti:** Campagna (tra i campi), Isola (circondata dal mare, con l'eliporto su una nave che si sposta) e Montagna (sulla neve, con due eliporti); si scelgono nel menu
- **Punti:** 10 per atterraggio · 30 per un jet VIP
- **Imprese:** Tris di atterraggi (3 aerei a terra in 3 secondi) · Cielo affollato (12 aerei in volo insieme) · Cinquanta a terra (50 atterraggi nella stessa partita)
- **Difficoltà:** Facile (aerei più lenti e più radi), Normale, Difficile (aerei più veloci e più fitti); record separati per ogni difficoltà, comuni ai tre aeroporti
- **Comandi:** mouse: tieni premuto su un aereo e trascina fino alla pista · `P` pausa
- **Touch:** trascina col dito da un aereo alla sua pista (anche con due dita insieme); ❚❚ per la pausa

Per giocare apri `games/torre-di-controllo/index.html` nel browser.

### 🪐 Pianeta Svelato — `games/pianeta-svelato/index.html`

Ispirato a *Volfied* (1989): gli alieni hanno coperto il tuo pianeta con la loro crosta e tu, con l'astronave, la tagli via pezzo per pezzo fino a far ricomparire il paesaggio.

- **Tagliare:** l'astronave corre lungo i bordi; tenendo premuto il tasto di taglio entri nella crosta lasciando una linea. Quando la chiudi su un bordo, la zona dove non c'è il guardiano torna tua e sotto si vede il paesaggio del pianeta. Svela l'80% per liberarlo
- **Tornare indietro:** se lasci il tasto a metà taglio l'astronave torna indietro da sola lungo la linea fino al bordo; anche andando nella direzione opposta si cancella la linea un passo alla volta
- **Pericoli:** il guardiano e gli alieni ti distruggono se toccano la linea o l'astronave mentre tagli (sui bordi sei al sicuro da loro). Dal secondo pianeta il guardiano spara mentre tagli e alcuni alieni ti inseguono; dal terzo arrivano le mine che corrono lungo i bordi
- **Alieni e casse:** gli alieni rimasti chiusi nella zona conquistata vengono schiacciati. Le casse si aprono racchiudendole: **L** laser (spara da solo verso l'alieno più vicino o il guardiano), **V** velocità, **T** tempo fermo, **S** scudo, **+** vita extra, **?** punti misteriosi
- **Il guardiano:** non si può chiudere dentro, ma col laser si può abbattere: il pianeta è liberato subito, con 10.000 punti
- **I pianeti:** Valle del Tramonto (Medusa Reale), Arcipelago Azzurro (Granchio Corazzato), Città delle Cupole (Occhio Supremo), Foresta dei Funghi (Polpo d'Ombra), Distese di Ghiaccio (Stella Vorace); poi si ricomincia, più veloci
- **Tempo:** ogni pianeta ha un tempo; i secondi rimasti valgono 50 punti l'uno, e allo scadere scatta la furia aliena e i nemici accelerano
- **Punti:** 100 per ogni 1% svelato · 500 per alieno schiacciato (doppi se ne prendi 3 o più insieme) · 300 per alieno o mina colpiti col laser · 1000 per ogni punto percentuale oltre l'80% · vita extra a 50.000 punti e poi ogni 60.000
- **Imprese:** Retata (3 alieni schiacciati con una sola linea) · Guardiano abbattuto (col laser) · Quasi tutto (libera un pianeta svelandone almeno il 90%)
- **Difficoltà:** Facile (5 vite, alieni lenti, più tempo), Normale (3 vite), Difficile (3 vite, alieni veloci, più nemici); ogni difficoltà ha il suo record
- **Comandi:** frecce o `WASD` per muoverti · tieni premuto `SPAZIO` (o `Z`) per tagliare · `X` per sparare col laser · `P` pausa
- **Touch:** croce per muoverti, tieni premuto TAGLIA mentre ti muovi, LASER per sparare quando hai il laser; ❚❚ per la pausa

Per giocare apri `games/pianeta-svelato/index.html` nel browser.

### 🍬 Dolci in Fila — `games/dolci-in-fila/index.html`

Ispirato a *Candy Crush Saga* (2012) e *Candy Crush Soda Saga* (2014): un rompicapo «scambia e allinea» su una griglia 8 × 8 di dolci di sei colori (cinque a Facile), ognuno con la sua forma.

- **Scambiare:** trascina un dolce verso un vicino (o tocca un dolce e poi il vicino); lo scambio vale solo se mette tre o più dolci dello stesso colore in fila. I dolci in fila scoppiano, quelli sopra cadono (anche in diagonale, per riempire i posti sotto gli ostacoli) e ne arrivano di nuovi; se si formano altre file è una cascata, e ogni passo vale di più. A una cascata lunga compare la scritta: «Dolce!», «Gustoso!», «Delizioso!», «Divino!», «Dolcissimo!». Dopo qualche secondo senza muovere una mossa possibile pulsa; se non ci sono più mosse la griglia si rimescola
- **I dolci speciali:** 4 in fila fanno un dolce a strisce (pulisce la sua riga o colonna) · a L o a T un dolce incartato (esplode intorno) · 5 in fila la bomba di cioccolato (scambiata con un dolce fa sparire tutti i dolci di quel colore). Due speciali scambiati tra loro fanno un colpo enorme: due strisce una croce, strisce e incartato tre righe e tre colonne, due incartati un quadrato 5 × 5, bomba e speciale trasforma in quello speciale tutti i dolci di un colore, due bombe svuotano la griglia
- **I mondi:** cinque mondi da dieci livelli, ognuno con il suo paesaggio animato, la sua cornice e la sua musica: la Bottega delle Caramelle, il Bosco di Liquirizia, la Valle del Gelato, l'Isola del Cioccolato e il Castello di Zucchero. Il decimo livello di ogni mondo è il **livello traguardo**: più difficile, con la cornice dorata, un annuncio tutto suo e, superato, la festa del «mondo completato» con il passaggio al mondo successivo. Ogni mondo introduce un ostacolo nuovo; finiti i cinquanta livelli si ricomincia con meno mosse e obiettivi più alti
- **Gli obiettivi** (uno, due o tre insieme, come nel gioco originale): fare punti · raccogliere caramelle di un colore · togliere tutta la gelatina rosa (una o due mani) · portare giù le ciliegie fino alle frecce in fondo · gli ordini (usare un certo numero di dolci a strisce, incartati, bombe o pesci) · togliere tutto il cioccolato · (Soda) far salire la soda fino in cima · (Soda) liberare gli orsetti gommosi
- **Gli ostacoli:** le **griglie con i buchi** (a diamante, a croce, a cuore, a clessidra…) · la **glassa**, che occupa la casella e perde uno strato (fino a tre) ogni volta che scoppia una fila accanto o la colpisce uno speciale · il **cioccolato**, che si toglie allo stesso modo ma, se in una mossa non ne togli neanche un pezzo, si allarga mangiando un dolce vicino · le **bombe a tempo**, dolci con un numero che scende di uno a ogni mossa: se arriva a zero il livello è perso
- **La modalità Soda** (si sceglie nel menu, CLASSICA o SODA; trenta livelli in tre mondi): la parte bassa della griglia è piena di soda azzurra. Sopra la soda i dolci cadono, dentro la soda galleggiano verso l'alto, e i dolci nuovi arrivano anche dal basso. Le **bottiglie** quando scoppiano alzano la soda di una fila (500 punti). Quattro dolci uguali **in quadrato** fanno un **pesce**: quando scoppia nuota da solo verso quello che serve (una bottiglia, la gelatina, il cioccolato, una bomba a tempo, un dolce sopra un orsetto) e lo fa scoppiare; un pesce scambiato con un altro speciale fa partire tre pesci, ognuno con quello speciale addosso. Gli **orsetti gommosi** non scoppiano: galleggiano e si liberano quando arrivano in cima a una griglia piena di soda (1.500 punti). La prima volta che la soda arriva in cima c'è lo **scoppio frizzante**: la fila più alta scoppia (2.000 punti)
- **Fine del livello:** raggiunti gli obiettivi parte la **festa di zucchero**: le mosse avanzate diventano dolci a strisce (300 punti l'una) e poi scoppiano tutti gli speciali rimasti. Le stelle (da una a tre, secondo i punti) compaiono una alla volta con i coriandoli. Se finisci le mosse, o scoppia una bomba a tempo, perdi una vita e riprovi il livello; finite le vite la partita è finita
- **Suoni e animazioni:** una musica diversa per ogni mondo (basso, arpeggio e melodia; `M` o il ♪ in alto la spengono), scoppi a scala che salgono con la cascata, il laser delle strisce, il botto degli incartati, lo scintillio della bomba, lo scricchiolio della glassa, la soda frizzante, la fanfara di fine livello e di fine mondo; la griglia che si costruisce a onda all'inizio del livello, i dolci che respirano, scivolano e rimbalzano, lo schermo che trema ai colpi grossi, le scintille sugli speciali, le scritte che saltano fuori
- **Punti:** 60 per dolce, moltiplicati per il passo della cascata · dolce speciale creato 200, bomba 400 · gelatina 100 · glassa 50 per strato e 200 quando si rompe · cioccolato 100 · ciliegia 1.000 · combinazioni di speciali da 1.000 a 5.000 · ogni mossa avanzata 300
- **Imprese:** Bomba di cioccolato (crea una bomba con cinque in fila) · Cascata da cinque (5 file in cascata con una mossa) · Dieci livelli (supera il decimo livello, il primo traguardo, in una modalità qualsiasi)
- **Difficoltà:** Facile (cinque colori, molte mosse in più, 5 vite), Normale (6 colori, qualche mossa in più, 3 vite), Difficile (6 colori, le mosse di base, 3 vite); record separati per ogni difficoltà, comuni alle due modalità
- **Comandi:** mouse: trascina un dolce o clicca i due dolci · frecce per muovere il riquadro, `Spazio` per prendere un dolce e poi una freccia per scambiarlo · `M` musica · `P` pausa
- **Touch:** trascina un dolce verso il vicino, o tocca i due dolci; ♪ per la musica, ❚❚ per la pausa

Per giocare apri `games/dolci-in-fila/index.html` nel browser.

### 🐧 Avventure Fresche — `games/avventure-fresche/index.html`

Ispirato a *Kinder Fresh Adventures* (Ubi Soft, 2001), i quattro platform su CD-ROM che si trovavano nelle merende fresche: stessi eroi, stessi cattivi e stessi quattro mondi, ridisegnati da zero. Il pappagallo Parrot ha rubato la ricetta segreta della merenda fresca e i cattivi se la sono divisa: bisogna riprenderla mondo per mondo.

- **Due eroi, si cambia quando si vuole:** **Pinguì** salta altissimo e, tenendo premuto il salto mentre scende, plana lontano; **Fetta al Latte** salta meno ma è forte: spingendo sfonda i blocchi incrinati, e premendo giù in aria fa una schiacciata che rompe i blocchi sotto i piedi (e congela i nemici vicini). In ogni mondo alcuni ingredienti si prendono solo con l'uno o con l'altra
- **Paradiso**, la nuvoletta con l'aureola, fa da guida: vicino ai cartelli «?» spiega cosa fare
- **Palle di neve:** congelano i nemici. Correndo contro un nemico congelato gli dai un calcio: il blocco di ghiaccio scivola, travolge gli altri nemici (200, 400, 800 punti…) e si rompe contro il muro. Una seconda palla di neve lo frantuma. Con ↑ si tira in alto
- **I quattro mondi:** La Montagna Misteriosa (marmotte e gufi, il cattivo è **Iwan**, l'orso col colbacco che lancia massi di ghiaccio e salta facendo tremare la terra), La Valle Magica (ricci, rane e api, piattaforme mobili sul fiume; **Capitan Octopus** spunta dal lago e spruzza acqua), La Fabbrica Spaziale (robottini, molle e droni, scariche elettriche e montacarichi; **Titanius**, il robot gigante, spara laser alti e bassi e lancia robottini: congelati e presi a calci gli fanno tre volte più male) e La Giungla Tenebrosa (scimmie, rospi e pappagalli; **Dongo** il gorilla lancia noci di cocco, fa cadere i massi battendosi il petto e carica a testa bassa, mentre **Parrot** scende in picchiata)
- **La ricetta:** in ogni mondo ci sono i 6 ingredienti (cocco, miele, farina, latte, cioccolato, zucchero); la porta del cattivo si apre solo quando li hai tutti. Sconfitto il cattivo, prendi il pezzo di ricetta. Dopo Dongo si ricomincia, più veloci. Le bandierine sono le tappe da cui si riparte
- **Punti:** goccia di latte 10 · ingrediente 500 · porta 1.000 · nemico 100 · colpo al cattivo 50 · ricetta 5.000 (per giro) · bonus tempo per ogni mondo · vita extra a 25.000 e poi ogni 50.000
- **Imprese:** Valanga (3 nemici travolti da un solo blocco di ghiaccio) · Senza un graffio (un cattivo battuto senza farti colpire) · La ricetta completa (riprendila da tutti e quattro i cattivi)
- **Difficoltà:** Facile (5 vite, 4 cuori, nemici lenti e congelati più a lungo), Normale (3 vite, 3 cuori), Difficile (3 vite, 2 cuori, nemici e cattivi più veloci e più forti); record separati per ogni difficoltà
- **Comandi:** frecce o `WASD` · `SPAZIO` o `K` salta (tienilo premuto per planare con Pinguì) · `X` o `J` palla di neve (con ↑ in alto) · `C` o `TAB` cambia personaggio · ↓ in aria per la schiacciata · `P` pausa
- **Touch:** levetta per correre (su per tirare in alto, giù per la schiacciata), SALTA, NEVE e CAMBIA; ❚❚ per la pausa

Per giocare apri `games/avventure-fresche/index.html` nel browser.

### 🃏 Scala 40 — `games/scala-40/index.html`

Il classico gioco di carte italiano: due mazzi di carte francesi e quattro jolly, 13 carte a testa, contro uno, due o tre avversari guidati dal computer. Chi resta senza carte chiude la smazzata; le carte rimaste in mano agli altri sono penalità, e chi arriva a 101 è fuori.

- **Il turno:** pesca dal mazzo o prendi l'ultima carta scartata, cala le combinazioni che vuoi, attacca carte a quelle sul tavolo (tue o degli altri) e scarta una carta. Finito il mazzo, gli scarti (tranne l'ultimo) si rimescolano
- **Gli scarti, come da regolamento:** la carta presa dagli scarti va usata subito, nello stesso turno (calata o attaccata), e non si può riscartare; non si può scartare una carta che si attacca a una combinazione già sul tavolo, a meno che sia l'ultima carta, quella con cui si chiude (o che in mano non ci sia altro da scartare); la pila degli scarti non comincia mai con un jolly (se esce, torna nel mazzo); per chiudere bisogna sempre scartare l'ultima carta
- **Le combinazioni:** la scala (3 o più carte di fila dello stesso seme; l'asso va prima del 2 o dopo il K, mai in mezzo) e il tris o poker (3 o 4 carte dello stesso valore, tutte di semi diversi). Un jolly al massimo per combinazione; sul tavolo una scritta piccola dice che carta sta facendo
- **Aprire:** la prima volta che cali, le tue combinazioni devono valere almeno 40 punti (figure 10, asso 11, ma 1 in A-2-3, jolly quanto la carta che sostituisce). Finché non hai aperto lo scarto si può prendere solo per aprire usando quella carta, e non si attacca alle carte degli altri. Le carte calate durante l'apertura hanno un bordo tratteggiato finché non scarti
- **Il jolly sul tavolo:** se hai la carta vera che un jolly sta sostituendo, toccala e poi tocca il jolly: la carta va al suo posto e il jolly in mano a te, ma va calato nello stesso turno
- **Annulla:** finché non scarti, ANNULLA rimette il turno com'era (la carta pescata dal mazzo resta in mano)
- **La fine della smazzata:** chi chiude non prende penalità; gli altri prendono il valore delle carte in mano (figure 10, asso 11, jolly 25), o 100 se non avevano ancora aperto. Chiudere in mano, cioè aprire e chiudere nello stesso turno, raddoppia le penalità degli altri. Chi arriva a 101 lascia il tavolo e al suo posto si siede un nuovo sfidante; se ci arrivi tu la partita è finita
- **Punti:** carte calate o attaccate alle tue combinazioni il loro valore × 10 (50 per carta attaccata a quelle degli altri) · chiusura 1.000 più 10 per ogni punto di penalità che dai, doppio se chiudi in mano · avversario eliminato 2.000
- **Suoni e animazioni:** il fruscio del mazzo mescolato all'inizio di ogni smazzata e quando si rimescolano gli scarti (il mazzo trema), le carte distribuite una alla volta, lo sfrigolio della carta pescata, lo schiocco sul panno quando si cala o si scarta, i campanelli dell'apertura e del jolly, l'applauso e i coriandoli quando chiudi; le carte volano ad arco e quella che peschi si gira a metà volo, le combinazioni calate fanno un piccolo balzo, la pila degli scarti è disordinata come su un tavolo vero, le carte scelte si alzano piano e mentre un avversario ci pensa compaiono i puntini
- **Imprese:** Chiusura in mano (apri e chiudi nello stesso turno) · Ladro di jolly (prendi un jolly dal tavolo) · Tre di fila (chiudi tre smazzate di fila)
- **Difficoltà:** Facile (un avversario alle prime armi e il pulsante AIUTO, che sceglie per te le carte da calare o da scartare), Normale (2 avversari), Difficile (3 avversari esperti, che non scartano le carte che servono a chi gioca dopo); record separati per ogni difficoltà
- **Comandi:** mouse: clicca il mazzo o lo scarto per pescare, clicca le carte per sceglierle, poi CALA, ATTACCA (o clicca una combinazione sul tavolo) e SCARTA (o clicca la pila degli scarti) · tastiera: `↑` pesca dal mazzo, `↓` prende lo scarto, `←` `→` e `Spazio` per scegliere le carte, `C` cala, `T` attacca, `X` scarta, `Z` annulla, `O` ordina per seme o per valore, `H` aiuto, `P` pausa
- **Touch:** gli stessi tocchi del mouse; su telefono tenuto in verticale il tavolo si dispone in altezza e la mano va su due file; ❚❚ per la pausa

Per giocare apri `games/scala-40/index.html` nel browser.

### 🪐 Fusione Cosmica — `games/fusione-cosmica/index.html`

Un rompicapo di fisica: lasci cadere i corpi celesti in un pozzo di vetro e due uguali che si toccano si fondono in quello più grande. Tutto rotola, si spinge e si incastra, e il pozzo si riempie.

- **Il ciclo:** Meteorite → Luna → Mercurio → Marte → Venere → Terra → Nettuno → Urano → Saturno → Giove → Sole. Dall'alto arrivano solo i cinque più piccoli; gli altri si ottengono fondendo. Il prossimo corpo si vede a sinistra, il ciclo completo a destra
- **La linea rossa:** se un corpo resta fermo sopra la linea tratteggiata scatta l'allarme e una barra si riempie; se non liberi lo spazio in tempo il pozzo è pieno e la partita finisce
- **Catene:** ogni fusione in più provocata dallo stesso lancio vale doppio, triplo, quadruplo…
- **La cometa:** arriva ogni 16 lanci e polverizza il primo corpo che tocca (50 punti): serve a togliere di mezzo il corpo che blocca una fusione
- **Supernova:** due Soli che si toccano esplodono, valgono 5.000 punti e spazzano via tutto quello che hanno intorno
- **Punti:** creare la Luna 10, Mercurio 30, Marte 60, Venere 100, la Terra 150, Nettuno 210, Urano 280, Saturno 360, Giove 450, il Sole 550, per il moltiplicatore della catena
- **Imprese:** Reazione a catena (6 fusioni con un solo lancio) · Accendi una stella (crea il Sole) · Trecento lanci (in una sola partita)
- **Difficoltà:** Facile (pozzo largo e più tempo sopra la linea), Normale, Difficile (pozzo stretto e linea severa); record separati per ogni difficoltà
- **Comandi:** muovi il mouse e clicca per lasciar cadere · oppure `←` `→` (o `A` `D`) e `Spazio` · `P` pausa
- **Touch:** trascina il dito per mirare e alzalo per lasciar cadere; ❚❚ per la pausa

Per giocare apri `games/fusione-cosmica/index.html` nel browser.

### 🌭 Il Ladro di Salsicce — `games/ladro-di-salsicce/index.html`

Una corsa senza fine a tre corsie, vista da dietro in prospettiva: il cane Birba ha rubato una fila di salsicce e scappa lungo la via del mercato, col macellaio che lo insegue con la mannaia in aria.

- **Gli ostacoli:** le casse di frutta si saltano, sotto gli striscioni «SALDI» si scivola, davanti ai carretti si cambia corsia; dopo 250 metri arriva anche il garzone in bicicletta, che viene incontro suonando il campanello. C'è sempre un modo per passare
- **Il macellaio:** a ogni inciampo si avvicina e compare di fianco a Birba; se inciampi mentre ti è addosso ti prende e la fuga è finita. Correndo pulito per un po' resta di nuovo indietro (le tacche in alto dicono quanto è lontano)
- **Ossi e aiuti:** gli ossi indicano la strada e valgono 10 punti; la calamita li attira per 9 secondi, i punti doppi durano 10 secondi, il collare d'oro para un urto
- **Velocità:** si parte piano e si accelera sempre; un inciampo fa rallentare per un momento
- **Punti:** 1 per metro · 10 per osso · 100 per ogni aiuto raccolto
- **Imprese:** La grande fuga (1.000 metri) · Ghiottone (150 ossi in una partita) · Intoccabile (600 metri di fila senza inciampare)
- **Difficoltà:** Facile (il macellaio ti prende al terzo inciampo), Normale (al secondo), Difficile (al secondo, si corre di più e il macellaio ci mette molto a restare indietro); record separati per ogni difficoltà
- **Comandi:** `←` `→` (o `A` `D`) cambia corsia · `↑`, `W` o `Spazio` salta · `↓` o `S` scivola (in aria fa tornare giù subito) · `P` pausa
- **Touch:** striscia il dito a sinistra e a destra per cambiare corsia, in su per saltare, in giù per scivolare (un tocco fa saltare); ❚❚ per la pausa

Per giocare apri `games/ladro-di-salsicce/index.html` nel browser.

### 🌱 Su per il Fagiolo — `games/su-per-il-fagiolo/index.html`

Un salto senza fine verso l'alto: il fagiolo magico è cresciuto fino al cielo e Giacomino ci rimbalza su, di foglia in foglia. Lui salta da solo; tu lo sposti a destra e a sinistra, e se esce da un lato dello schermo rientra dall'altro. Se cade sotto lo schermo, la salita è finita.

- **Le foglie:** verdi (normali), azzurre (si muovono avanti e indietro), gialle (reggono un salto solo, poi cadono) e secche (si sbriciolano appena le tocchi). C'è sempre una foglia raggiungibile da quella prima
- **Aiuti:** il tulipano lancia molto più in alto (bisogna atterrarci sopra), le uova d'oro valgono 50 punti, l'oca ti porta in volo per un tratto e schiaccia tutto quello che incontra
- **Nemici:** i bruchi camminano sulle foglie (da 250 metri), i corvi attraversano il cielo (da 600 metri). Atterrandoci sopra li schiacci e rimbalzi; toccarli da sotto o di fianco ti fa cadere
- **L'oca di scorta:** a Facile e Normale, quando cadi o vieni colpito l'oca ti ripesca e ti riporta su (le oche rimaste si vedono in alto a destra)
- **Le zone:** L'orto, Il cielo aperto (300 m), Il mare di nuvole (700 m), Il tramonto (1.200 m), Le stelle (1.800 m) e Il castello del gigante (2.600 m); più sali, più le foglie sono rade, mobili e fragili
- **Punti:** 10 per metro · uovo d'oro 50 · nemico schiacciato 100
- **Imprese:** Mille metri (arriva a 1.000 metri) · Paniere d'oro (25 uova d'oro in una partita) · Schiacciatutto (5 nemici schiacciati in una partita)
- **Difficoltà:** Facile (foglie larghe, due oche di scorta), Normale (una), Difficile (foglie strette, più nemici, nessuna oca); record separati per ogni difficoltà
- **Comandi:** `←` `→` (o `A` `D`) · oppure il mouse: Giacomino lo segue · `P` pausa
- **Touch:** tieni il dito sullo schermo e Giacomino lo segue a destra e a sinistra; ❚❚ per la pausa

Per giocare apri `games/su-per-il-fagiolo/index.html` nel browser.

### 🧹 Scopa — `games/scopa/index.html`

Il gioco di carte dei bar italiani, uno contro uno, con il mazzo da 40 carte a semi italiani (denari, coppe, spade e bastoni) disegnato apposta. Un torneo contro sei avversari del circolo, uno dopo l'altro: ogni partita si vince a 11 punti.

- **Il turno:** tre carte a testa e quattro sul tavolo. Cali una carta: se sul tavolo ce n'è una dello stesso valore prendi quella (è obbligatorio preferirla alle somme); altrimenti puoi prendere un gruppo di carte che sommate fanno quel valore. Fante 8, cavallo 9, re 10. Se non prendi niente, la carta resta sul tavolo. Finite le carte in mano se ne danno altre tre, fino alla fine del mazzo
- **Scopa:** se con la presa svuoti il tavolo fai scopa e segni un punto (la carta resta girata di traverso nel tuo mazzetto). L'ultima carta della smazzata non fa scopa; le carte rimaste sul tavolo vanno a chi ha preso per ultimo
- **I punti di mazzo:** a fine smazzata un punto a chi ha più carte, uno a chi ha più denari, uno per il settebello (il 7 di denari) e uno per la primiera: la carta migliore di ogni seme, dove il 7 vale 21, il 6 18, l'asso 16, il 5 15, il 4 14, il 3 13, il 2 12 e le figure 10. In caso di parità il punto non va a nessuno. Tre re sul tavolo all'inizio: si rimescola
- **Gli avversari:** Nonna Pina, Zio Tano, il Barista, Don Mimmo, la Maestra e il Campione, sempre più attenti alle carte uscite e alle scope che ti lasciano; dopo il Campione c'è la sua rivincita, senza fine
- **Le rivincite:** se perdi una partita puoi rigiocarla contro lo stesso avversario, due volte a Facile e una a Normale
- **Punteggio:** 100 per ogni punto fatto · 50 in più per ogni scopa · partita vinta 1.000 più 100 per ogni punto di distacco
- **Imprese:** Tris di scope (3 scope nella stessa smazzata) · Piatto pieno (carte, denari, settebello e primiera nella stessa smazzata) · Campione del circolo (batti il Campione, il sesto avversario)
- **Difficoltà:** Facile (avversari distratti, il pulsante AIUTO che consiglia la giocata, due rivincite), Normale (una rivincita), Difficile (avversari più forti e nessuna rivincita); record separati per ogni difficoltà
- **Comandi:** clicca una carta per calarla; se può prendere in più modi si alza e clicchi le carte del tavolo che vuoi prendere. Passando col mouse su una carta si legge cosa prenderebbe · tastiera: `←` `→` per scegliere, `Invio` o `Spazio` per calare (e `←` `→` per scegliere la presa), `H` aiuto, `P` pausa
- **Touch:** gli stessi tocchi del mouse; ❚❚ per la pausa

Per giocare apri `games/scopa/index.html` nel browser.

### 🃏 Briscola — `games/briscola/index.html`

L'altro grande gioco di carte dei bar italiani, uno contro uno, con lo stesso mazzo a semi italiani della *Scopa*. Un torneo contro sei avversari del circolo: contro ognuno passa chi vince per primo due mani.

- **La mano:** tre carte a testa e una girata sotto il mazzo: il suo seme è la briscola, ed è l'ultima carta che si pesca. A turno si gioca una carta ciascuno, senza nessun obbligo di rispondere al seme. Chi prende pesca per primo e apre la giocata dopo
- **Chi prende:** se le due carte sono dello stesso seme vince la più alta (asso, tre, re, cavallo, fante, poi 7, 6, 5, 4, 2); se sono di semi diversi vince la briscola, e se nessuna delle due è briscola vince chi ha aperto
- **I punti:** asso 11, tre 10, re 4, cavallo 3, fante 2, le altre niente: 120 in tutto. Vince la mano chi ne fa più di 60; a 60 pari la mano non va a nessuno. I punti presi si vedono sempre accanto ai mazzetti
- **Gli aiuti a schermo:** le tue briscole hanno una linguetta dorata; quando rispondi, un puntino verde segna le carte che prenderebbero; passando col mouse su una carta si legge quanto vale e se prende
- **Gli avversari:** Nonna Pina, Zio Tano, il Barista, Don Mimmo, la Maestra e il Campione. I più forti tengono le briscole e i carichi per il momento giusto e, finito il mazzo, sanno che carte hai in mano e giocano le ultime tre prese senza sbagliare; dopo il Campione c'è la sua rivincita, senza fine
- **Le rivincite:** se perdi contro un avversario puoi riprovarci, due volte a Facile e una a Normale
- **Punteggio:** 10 per ogni punto preso in ogni mano · avversario battuto 1.000, più 500 se non gli lasci neanche una mano
- **Imprese:** Ottanta (fai almeno 80 punti in una mano) · Due a zero (batti un avversario senza perdere una mano) · Campione del circolo (batti il Campione, il sesto avversario)
- **Difficoltà:** Facile (avversari distratti, il pulsante AIUTO che consiglia la carta, due rivincite), Normale (una rivincita), Difficile (avversari più forti e nessuna rivincita); record separati per ogni difficoltà
- **Comandi:** clicca una carta per giocarla · tastiera: `←` `→` per scegliere, `Invio` o `Spazio` per giocare, `H` aiuto, `P` pausa
- **Touch:** tocca una carta per giocarla; ❚❚ per la pausa

Per giocare apri `games/briscola/index.html` nel browser.

### 🚙 Colline a Tutto Gas — `games/colline-a-tutto-gas/index.html`

Un gioco di guida di profilo con la fisica: una jeep rossa con le sospensioni, due pedali e colline che non finiscono mai. Conta quanta strada fai prima di ribaltarti o di restare senza benzina.

- **La guida:** il gas spinge le ruote, il freno rallenta e poi fa retromarcia. Le ruote tengono finché c'è aderenza: su una salita ripida conviene arrivare lanciati. Se la jeep si impenna troppo, molla il gas
- **In aria:** i pedali fanno ruotare la jeep, gas all'indietro e freno in avanti. Serve per atterrare sulle ruote e per le capriole: un giro completo vale 1.000 punti, i voli lunghi danno un bonus
- **Come finisce:** se la testa del pilota tocca terra (CAPPOTTATO!), oppure se resti fermo col serbatoio vuoto
- **La benzina:** cala sempre, di più col gas premuto. Le taniche rosse fanno il pieno e sono via via più lontane; sotto il 20% la barra lampeggia
- **Le terre:** ogni 400 metri cambia il paesaggio: Campagna, Bosco (terreno sconnesso), Deserto (dune alte), Neve (si scivola: poca aderenza) e Luna (poca gravità: salti lunghissimi e la jeep che si impenna per niente). Dopo la Luna si ricomincia, con colline più alte. Un cartello segna ogni 100 metri
- **Punti:** 10 per metro · monete da 5, 25 e 100 · capriola 1.000 · bonus per i voli di più di un secondo
- **Imprese:** Capriola (un giro completo in aria, atterrando sulle ruote) · Fin sulla Luna (arriva alla Luna, a 1.600 metri) · All'ultima goccia (prendi una tanica con meno del 5% di benzina)
- **Difficoltà:** Facile (colline più basse, il serbatoio dura di più, taniche più vicine), Normale, Difficile (colline più alte, benzina più rara); record separati per ogni difficoltà
- **Comandi:** `→` (o `D`) gas · `←` (o `A`) freno e retromarcia · `P` pausa
- **Touch:** tieni premuta la metà destra dello schermo per il GAS, la sinistra per il FRENO; ❚❚ per la pausa

Per giocare apri `games/colline-a-tutto-gas/index.html` nel browser.

### 🐔 La Guardia del Pollaio — `games/guardia-del-pollaio/index.html`

Un gioco di strategia a corsie: l'aia è una griglia di 5 corsie per 9 caselle, il pollaio è a sinistra e ogni notte le bestie del bosco arrivano da destra. Schieri gli animali della fattoria pagandoli in uova, e resisti più notti che puoi.

- **Le uova:** si parte con poche uova; ogni gallina ne fa una da 25 ogni 10 secondi, e qualcuna arriva da sola. Ogni carta, una volta usata, deve ricaricarsi prima di poterne mettere un'altra
- **I difensori:** Gallina (50, fa le uova) · Oca (100, tira chicchi di mais lungo la sua corsia) · Fieno (50, una balla robusta che sbarra la strada) · Capra (125, dalla notte 3: incorna chi si avvicina e lo ributta indietro di due caselle) · Alveare (150, dalla notte 5: le api rallentano e pungono per tre caselle davanti) · Tacchino (200, dalla notte 7: tira sulla sua corsia e sulle due vicine). La pala toglie un difensore e rende un quarto del costo
- **Le bestie:** la volpe; la faina, fragile ma veloce; il lupo e il cinghiale, che reggono molto e mordono forte; la talpa, che passa sotto il primo difensore che incontra; e ogni cinque notti l'orso, lento e durissimo, che la capra sposta appena
- **I cani:** ogni corsia ha un cane davanti al pollaio. Quando una bestia arriva in fondo, il cane scatta e ripulisce tutta la corsia, ma una volta sola: alla seconda bestia che passa di lì la partita finisce
- **Le notti:** le bestie arrivano prima alla spicciolata e poi tutte insieme; tra una notte e l'altra ci sono 9 secondi per sistemarsi. Ogni notte il branco è più grosso, e dalla nona anche più resistente
- **Punti:** 100 per volpe, faina; 150 talpa; 220 lupo; 350 cinghiale; 1.000 orso · notte superata 300 × il numero della notte
- **Imprese:** Via l'orso (scaccia un orso) · Notte tranquilla (supera una notte, dalla terza in poi, senza perdere difensori) · Dieci notti (supera la decima notte)
- **Difficoltà:** Facile (150 uova all'inizio, branchi più piccoli e meno resistenti), Normale (100 uova), Difficile (75 uova, branchi più grossi e più coriacei); record separati per ogni difficoltà
- **Comandi:** clicca una carta e poi la casella · tastiera: `1`–`6` scelgono la carta, `X` la pala, frecce per la casella, `Spazio` per mettere, `Esc` annulla, `P` pausa
- **Touch:** tocca una carta e poi la casella; ❚❚ per la pausa

Per giocare apri `games/guardia-del-pollaio/index.html` nel browser.

### 📦 Casse in Cantina — `games/casse-in-cantina/index.html`

Un rompicapo di casse da spingere, contro l'orologio. Il magazziniere deve mettere in ordine le cantine del palazzo: ogni cassa va spinta su una delle croci gialle dipinte sul pavimento.

- **Le regole:** ti muovi di una casella alla volta e spingi la cassa che hai davanti, se dietro c'è spazio. Le casse non si tirano e non se ne spingono due insieme: una cassa finita contro un angolo non si muove più. Quando tutte le casse sono sulle croci la cantina è a posto
- **Le cantine:** 44, dalla prima con una cassa sola fino a quelle con quattro casse. Sono generate al computer e risolte da un programma, che ha verificato che ognuna ha una soluzione e ha contato il numero minimo di spinte: lo vedi nel pannello a sinistra
- **L'orologio:** si parte con 4 minuti a Facile, 3 a Normale e 2 e mezzo a Difficile; ogni cantina sistemata aggiunge altro tempo (di più per le cantine con più casse). Quando il tempo finisce, la partita è finita. Chi le sistema tutte trasforma il tempo rimasto in punti
- **Annullare e ricominciare:** ANNULLA torna indietro di un passo, RICOMINCIA rimette la cantina com'era; a Normale e a Difficile costano qualche secondo
- **Punti:** 100 per cassa più 50 per il numero della cantina · 300 in più se usi il minimo di spinte possibile · 100 in più se non annulli e non ricominci · alla fine, 20 per ogni secondo rimasto
- **Imprese:** Cinque perfette (5 cantine col minimo di spinte in una partita) · Dieci cantine (sistema la decima) · Senza ripensamenti (sistema una cantina da 4 casse senza annullare e senza ricominciare)
- **Difficoltà:** Facile (più tempo, annullare non costa niente), Normale (annullare costa 2 secondi, ricominciare 5), Difficile (meno tempo; 4 e 10 secondi); record separati per ogni difficoltà
- **Comandi:** frecce o `WASD` per muoverti e spingere (tenendo premuto continua) · oppure clicca una casella: il magazziniere ci va da solo · `Z` o `Backspace` annulla · `R` ricomincia · `P` pausa
- **Touch:** tocca una casella per andarci, tocca la casella accanto a una cassa per spingerla, oppure striscia il dito; i pulsanti ANNULLA e RICOMINCIA sono nel pannello a sinistra; ❚❚ per la pausa

Per giocare apri `games/casse-in-cantina/index.html` nel browser.

### 🔪 Il Lanciatore di Coltelli — `games/lanciatore-di-coltelli/index.html`

Un gioco a un tasto solo, sotto il tendone del circo: il bersaglio di legno gira e tu lanci i coltelli dal basso, scegliendo il momento.

- **La regola:** ogni coltello deve piantarsi in un punto libero del bordo. Se arriva su un coltello già conficcato rimbalza via con un gran rumore di ferro, ed è un errore. Quando hai piantato tutti i coltelli del bersaglio (li vedi in basso a sinistra), il bersaglio si spacca e ne arriva un altro
- **I bersagli:** i primi girano a velocità costante; poi a ondate, avanti e indietro, a scatti. Più avanti partono con qualche coltello già piantato e ne chiedono di più, ma mai più di undici in tutto: c'è sempre posto per l'ultimo
- **Le mele:** sul bordo ci sono una o due mele; infilzarle con un coltello vale 50 punti
- **I numeri speciali:** ogni cinque bersagli (la stella in alto) arriva un bersaglio speciale che gira in modo capriccioso e vale 500 punti: l'anguria, la pizza, il formaggio e la Luna, poi di nuovo dall'anguria
- **Punti:** ogni coltello piantato vale 10 più il numero del bersaglio, e fino a 20 in più per i coltelli piantati di fila senza errori · mela 50 · bersaglio spaccato 100 più 20 per il suo numero, altri 100 se non hai sbagliato · numero speciale 500
- **Imprese:** L'anguria (spacca il primo numero speciale) · Dieci bersagli (spacca il decimo) · Guglielmo Tell (10 mele in una partita)
- **Difficoltà:** Facile (tre errori concessi e ruote più lente), Normale (due errori), Difficile (al primo errore è finita, ruote più veloci); record separati per ogni difficoltà
- **Comandi:** `Spazio`, `Invio` o un clic per lanciare · `P` pausa
- **Touch:** tocca lo schermo per lanciare; ❚❚ per la pausa

Per giocare apri `games/lanciatore-di-coltelli/index.html` nel browser.

### 🔴 Bocce — `games/bocce/index.html`

Il gioco delle bocce, uno contro uno, sul campo di ghiaia del bocciodromo visto dall'alto. Un torneo contro sei avversari: ogni partita si vince a 7 punti.

- **La giocata:** il pallino (la pallina gialla) è in un punto a caso della metà lontana del campo. Quattro bocce a testa, rosse le tue e blu quelle dell'avversario. Dopo il primo tiro tocca sempre a chi non ha il punto, cioè a chi ha la boccia migliore più lontana dal pallino; chi ha finito le bocce lascia tirare l'altro. Una linea tratteggiata mostra in ogni momento quale boccia ha il punto
- **I punti:** finite le bocce, chi ha la boccia più vicina al pallino segna un punto per ogni sua boccia più vicina della migliore dell'avversario (da 1 a 4). Chi vince la giocata tira per primo in quella dopo
- **Il tiro:** scegli la direzione, poi tieni premuto: un segno sul campo va avanti e indietro lungo la linea e mostra dove si fermerebbe la boccia tirata in quel momento. Lascia quando è dove vuoi. A Difficile il segno corre di più
- **Gli urti:** le bocce rotolano sulla ghiaia, rallentano, rimbalzano sulle sponde e si urtano tra loro. Si può accostare piano, oppure tirare forte per scacciare la boccia dell'avversario o spostare il pallino, che è leggero e schizza via
- **Gli avversari:** Nonno Gino, la Signora Carla, il Geometra, Padre Anselmo, la Campionessa e il Maestro. Prima di tirare provano a mente un certo numero di tiri e scelgono il migliore: i più forti ne provano di più, hanno la mano più ferma e ogni tanto bocciano. Dopo il Maestro c'è la sua rivincita, senza fine
- **Le rivincite:** se perdi una partita puoi rigiocarla, due volte a Facile e una a Normale
- **Punteggio:** 100 per ogni punto fatto · boccia a bacio sul pallino 100 · quattro punti in una giocata 500 in più · partita vinta 1.000 più 100 per ogni punto di distacco
- **Imprese:** A bacio (ferma una boccia attaccata al pallino) · Quattro su quattro (4 punti in una giocata) · Il Maestro (batti il sesto avversario)
- **Difficoltà:** Facile (la forza sale piano, avversari imprecisi, due rivincite), Normale (una rivincita), Difficile (la forza corre, avversari precisi, nessuna rivincita); record separati per ogni difficoltà
- **Comandi:** muovi il mouse per mirare, tieni premuto il tasto e lascialo per tirare · tastiera: `↑` `↓` per la direzione, tieni premuto `Spazio` e lascialo · `P` pausa
- **Touch:** tocca e trascina per mirare, tieni il dito giù per la forza e alzalo per tirare; ❚❚ per la pausa

Per giocare apri `games/bocce/index.html` nel browser.

### 🤖 Discesa del Gradiente — `games/discesa-del-gradiente/index.html`

Il primo cabinato del genere **IA**: giochi senza nemici e senza fretta, costruiti sulle idee con cui si addestrano le intelligenze artificiali. Qui c'è una pallina su una mappa di valli e colline (una funzione di costo), e la valle più profonda da trovare.

- **Come si gioca:** trascini all'indietro come con una fionda e lasci andare: la pallina parte e poi segue la pendenza. Ogni spinta è un'epoca; bisogna arrivare al minimo globale (l'anello dorato) prima di finirle
- **La mappa:** scuro è in basso, chiaro è in alto, le linee sono curve di livello. Le buche meno profonde (minimi locali) ti fermano, e con troppa forza scavalchi la valle
- **Punti:** 500 × livello · 200 per ogni epoca avanzata · 1.000 se arrivi al primo colpo
- **Difficoltà:** Facile (7 epoche, anteprima lunga della traiettoria), Normale (5 epoche, anteprima corta, un minimo locale in più), Difficile (6 epoche e la nebbia: vedi solo dove sei già passato)
- **Comandi:** trascina e rilascia col mouse o col dito · oppure `←` `→` per la direzione, `↑` `↓` per la forza, `Spazio` per spingere · `P` pausa

Per giocare apri `games/discesa-del-gradiente/index.html` nel browser.

### 🤖 Prossima Parola — `games/prossima-parola/index.html`

Per una volta il modello linguistico sei tu: arriva l'inizio di un proverbio o di un modo di dire e scegli la parola che viene dopo, tra tre o quattro.

- **Punti:** da 100 a 300 per parola, di più se rispondi in fretta; ogni 5 parole giuste di fila il moltiplicatore sale, fino a ×4
- **Allucinazioni:** una parola sbagliata o il tempo scaduto azzerano la serie; finite quelle concesse, la partita si chiude
- **Livelli:** ogni tot parole giuste si sale di livello, con un premio in punti e meno tempo per rispondere; i proverbi sono più di cento
- **Difficoltà:** Facile (3 scelte, 5 allucinazioni concesse, tempo largo), Normale (4 scelte, 3 allucinazioni), Difficile (4 scelte, 3 allucinazioni, tempo stretto)
- **Comandi:** clicca o tocca la parola giusta · oppure i tasti `1`–`4` · `P` pausa

Per giocare apri `games/prossima-parola/index.html` nel browser.

### 🤖 Ordine dal Caos — `games/ordine-dal-caos/index.html`

Un'immagine fatta di sfumature di colore viene mescolata: rimetti ogni tessera al suo posto scambiandone due alla volta. Nessun timer: conta solo togliere il rumore.

- **Scambi:** ne hai un numero contato per ogni immagine; se finiscono prima dell'ordine, la partita si chiude. In alto, la percentuale di rumore dice quante tessere sono ancora fuori posto
- **Tessere fisse:** quelle col puntino scuro non si muovono: si parte da lì. Le griglie crescono livello dopo livello, da 4 × 5 a 7 × 9
- **Punti:** 400 × livello · 60 per ogni scambio avanzato · 800 se usi il numero minimo di scambi
- **Difficoltà:** Facile (tanti scambi, più tessere fisse, un puntino chiaro sulle tessere già a posto), Normale (fissi solo i quattro angoli), Difficile (griglie più grandi da subito, scambi contati)
- **Comandi:** clicca o tocca due tessere per scambiarle, o trascinane una sull'altra · oppure frecce e `Spazio` · `P` pausa

Per giocare apri `games/ordine-dal-caos/index.html` nel browser.

### 🤖 Coerenza — `games/coerenza/index.html`

Il gioco che Claude ha pensato per sé: niente riflessi, niente orologio, niente spazio da attraversare. Solo celle, quattro simboli (A, B, C, D, in quest'ordine) e una lista di vincoli scritti in formule, che devono essere veri tutti insieme.

- **Come si gioca:** dai un simbolo a ogni cella e premi GENERA: la risposta viene giudicata tutta insieme e torna la tensione, cioè quanti vincoli sono falsi. A tensione zero si passa al livello dopo, con più celle e più vincoli; le generazioni sono contate
- **I vincoli:** `03=07` (stesso simbolo), `03≠07` (simboli diversi), `03<07` (il primo viene prima), `#B{01,04,09}=2` (tra quelle celle, esattamente due B), `03=C→07=A` (se… allora…), `≠{02,05,08}` (tutte diverse)
- **Per Claude:** il tasto PER CLAUDE copia la partita in un testo da incollare in una chat con Claude; la sua risposta si riporta nel gioco
- **Difficoltà:** Facile (8 generazioni, e dopo ognuna vedi i vincoli falsi e le celle coinvolte), Normale (5 generazioni, vedi quali vincoli sono falsi), Difficile (3 generazioni, torna solo il numero)
- **Comandi:** clicca o tocca una cella per cambiarle simbolo · `P` pausa

Per giocare apri `games/coerenza/index.html` nel browser.

### 🤖 Confine di Decisione — `games/confine-di-decisione/index.html`

Un gioco del genere **IA** in cui il classificatore sei tu. Sul piano ci sono punti di due colori (cerchi gialli e rombi viola) divisi da una regola che non vedi: sposti un confine finché li separa, e poi arriva la prova vera, su sessanta punti nuovi.

- **Il confine:** si sposta trascinando i pallini bianchi. La forma segue quella della regola nascosta, che cambia di livello in livello: una retta (due pallini), una retta piegata (tre pallini), un cerchio (centro e raggio). I due lati si colorano da soli nel modo che va meglio con gli esempi
- **Addestramento:** in alto vedi quanti esempi il tuo confine mette dalla parte giusta; quelli dalla parte sbagliata sono cerchiati di rosso
- **La prova:** VERIFICA fa arrivare sessanta punti nuovi, generati dalla stessa regola e senza errori: conta solo la percentuale di quelli che finiscono dalla parte giusta. Dopo la prova si vede anche la regola vera, tratteggiata
- **Il rumore:** qualche esempio ha il colore sbagliato, e più si va avanti più ce ne sono. Piegare il confine per accontentarli tutti dà un bel voto sull'addestramento e uno brutto sui dati nuovi: è il sovradattamento, e il gioco lo chiama per nome
- **La soglia:** la percentuale da raggiungere parte dall'80, 85 o 88% e sale di un punto ogni due livelli, fino al 96%. Sotto la soglia si perde uno degli errori concessi e il livello riparte con dati nuovi
- **Punti:** 200 × livello · 30 per ogni punto percentuale sopra la soglia · 500 dal 97% in su
- **Difficoltà:** Facile (dati quasi puliti, più esempi, soglia dall'80%, 4 errori concessi), Normale (qualche etichetta sbagliata, dall'85%, 3 errori), Difficile (pochi esempi e rumorosi, dall'88%, 3 errori); record separati per ogni difficoltà
- **Comandi:** trascina i pallini col mouse o col dito e premi VERIFICA · tastiera: `Tab` sceglie il pallino, le frecce lo spostano (con `Maiusc` di un pixel alla volta), `Spazio` verifica · `P` pausa

Per giocare apri `games/confine-di-decisione/index.html` nel browser.

### 🤖 Esplora o Sfrutta — `games/esplora-o-sfrutta/index.html`

Un gioco del genere **IA** sul dilemma di chi impara per tentativi. Davanti hai qualche leva: ognuna dà una ricompensa con una sua probabilità, che nessuno ti dice. Le tirate sono contate.

- **Il dilemma:** ogni tirata spesa per capire quale leva è buona è una tirata non spesa per incassare, e viceversa. Sotto ogni leva vedi quante volte l'hai tirata e quante ha pagato (per esempio 7/10 e la percentuale): è tutto quello che sai. La barra è più pallida finché i tentativi sono pochi
- **L'obiettivo:** un numero di ricompense da raggiungere prima di finire le tirate, calcolato su quello che renderebbe in media tirare sempre la leva migliore. Sotto l'obiettivo si perde uno degli errori concessi e il livello riparte con leve nuove
- **Il rimpianto:** a fine livello le probabilità vere compaiono come linee tratteggiate, insieme al rimpianto: quante ricompense hai lasciato sul tavolo rispetto alla leva migliore. Se non ce la fai, il gioco dice se hai esplorato troppo o se ti sei fermato sulla leva sbagliata
- **I livelli:** si parte con 3 leve e 40 tirate; ogni due livelli una leva in più, fino a 6. Le probabilità si avvicinano tra loro e l'obiettivo sale piano. In certi livelli (annunciati all'inizio) a metà due leve si scambiano le probabilità: quello che avevi imparato non vale più
- **Punti:** 200 × livello · 40 per ogni ricompensa sopra l'obiettivo · 500 se il rimpianto è quasi zero
- **Difficoltà:** Facile (basta il 68% del massimo, 4 errori concessi, leve ben diverse, il mondo non cambia mai), Normale (76%, 3 errori, il mondo cambia dal settimo livello), Difficile (82%, leve simili, il mondo cambia dal terzo); record separati per ogni difficoltà
- **Comandi:** clicca o tocca una leva per tirarla · tastiera: `1`–`6`, oppure `←` `→` e `Spazio` · `P` pausa

Per giocare apri `games/esplora-o-sfrutta/index.html` nel browser.

### 🤖 Pesi e Soglie — `games/pesi-e-soglie/index.html`

Un gioco del genere **IA** sul mattone di cui sono fatte le reti neurali. Un neurone artificiale moltiplica ogni ingresso per un peso, somma tutto e si accende se la somma arriva alla sua soglia. Qui pesi e soglie si regolano a mano, finché l'uscita fa quello che dice la tabella.

- **I ritocchi:** ogni scatto di un peso (da −3 a +3) o di una soglia (da −4 a +4) è un ritocco, e i ritocchi sono contati. Si parte sempre con i pesi a zero e le soglie a uno: tutto spento. Finiti i ritocchi si perde uno degli errori concessi e la lezione riparte da capo
- **La tabella:** una riga per ogni combinazione degli ingressi, con la somma che arriva al neurone, cosa deve fare l'uscita e cosa fa adesso. Toccando una riga la si vede scorrere nella rete: i fili che portano segnale si accendono, e sopra ogni neurone compare la sua somma
- **Le lezioni:** E, O, NON-E, la maggioranza su tre ingressi, poi regole a sorpresa. Alla sesta lezione arriva l'O esclusivo, che nessun neurone da solo può imparare: da lì compaiono le reti, con due neuroni nascosti (A e B) che alimentano quello d'uscita, e nella tabella si vede cosa fanno A e B riga per riga
- **Il margine:** lezione dopo lezione i ritocchi di scorta diminuiscono, fino a restare quasi solo quelli necessari
- **Punti:** 300 × livello · 50 per ogni ritocco avanzato · 600 se non ne sprechi nessuno
- **Difficoltà:** Facile (tanti ritocchi di scorta, 4 errori concessi), Normale (ritocchi contati, 3 errori), Difficile (quasi nessun ritocco di troppo); record separati per ogni difficoltà
- **Comandi:** clicca o tocca un peso o un neurone per sceglierlo, poi `−` e `+` · tastiera: `←` `→` per scegliere, `↑` `↓` per regolare · `P` pausa

Per giocare apri `games/pesi-e-soglie/index.html` nel browser.

### 🤖 La Domanda Giusta — `games/la-domanda-giusta/index.html`

Un gioco del genere **IA** sugli alberi di decisione e sull'informazione. Tra le figure sullo schermo ce n'è una segreta, e per trovarla hai un numero contato di domande da sì o no.

- **Le domande:** sul colore (gialla, rossa, azzurra, verde), sulla forma (cerchio, quadrato, triangolo, stella) e, più avanti, su altre caratteristiche: grande, piena, col puntino, con l'anello. A ogni risposta le figure che non corrispondono si spengono
- **I bit:** una domanda che divide esattamente a metà le figure rimaste vale un bit; una che ne riguarda poche quasi sempre ne vale molto meno. Dopo ogni risposta il gioco dice quanti bit ha dato, e una barra mostra l'informazione raccolta su quella che serve (3 bit per 8 figure, 4,6 per 24). I colori e le forme non sono distribuiti in modo uniforme: la domanda buona va cercata contando
- **Tentare:** toccando due volte una figura si chiede «è questa?». Costa una domanda come le altre
- **I livelli:** 8 figure all'inizio, poi 12, 16, 20 e 24, con una caratteristica in più a ogni salto. Le domande a disposizione sono quelle che servono al giocatore perfetto nel caso peggiore più qualcuna di scorta, e la scorta cala ogni tre livelli. Finite le domande si perde uno degli errori concessi e il livello riparte con figure nuove
- **Punti:** 250 × livello · 100 per ogni domanda avanzata · 400 se la trovi nel minimo possibile
- **Difficoltà:** Facile (tre domande di scorta, 4 errori concessi), Normale (due di scorta, 3 errori), Difficile (una di scorta, poi nessuna); record separati per ogni difficoltà
- **Comandi:** clicca o tocca una domanda · due tocchi su una figura per tentare · tastiera: frecce per scegliere la domanda, `Invio` per farla · `P` pausa

Per giocare apri `games/la-domanda-giusta/index.html` nel browser.

### 🤖 Coppie e Gettoni — `games/coppie-e-gettoni/index.html`

Un gioco del genere **IA** su come un modello linguistico spezza il testo. Un modello non legge lettere né parole ma gettoni, pezzi di parola costruiti fondendo una dopo l'altra le coppie che compaiono più spesso. Qui il vocabolario si costruisce a mano, su scioglilingua e proverbi.

- **Le fusioni:** la frase parte divisa in lettere. Scegli due gettoni vicini nella stessa parola: tutte le coppie uguali della frase vengono cerchiate, e con FONDI diventano un gettone solo, colorato, che entra nel vocabolario. Un gettone fuso può fondersi ancora («l»+«l», poi «e»+«ll», poi «ell»+«e»)
- **L'obiettivo:** le fusioni sono contate (3 all'inizio, fino a 8). Quando finiscono, la frase deve essere scesa a un certo numero di gettoni. Una coppia che torna sei volte accorcia la frase di sei, ma ogni fusione cambia le coppie che restano, e prendere sempre la più frequente non è sempre la strada migliore
- **Il meglio possibile:** per ogni frase il gioco cerca la sequenza di fusioni che la accorcia di più; l'obiettivo è quel numero più un margine, che cala con i livelli. Se non ci arrivi si perde uno degli errori concessi e arriva una frase nuova
- **Le frasi:** 38 tra proverbi e scioglilingua, sempre più lunghi: da «li vuoi quei kiwi» a «trentatré trentini entrarono a Trento»
- **Punti:** 200 × livello · 40 per ogni gettone sotto l'obiettivo · 500 se è il meglio possibile
- **Difficoltà:** Facile (obiettivo largo, il gioco dice quante volte compare la coppia scelta, 4 errori concessi), Normale (obiettivo stretto, le coppie cerchiate le conti tu, 3 errori), Difficile (solo il meglio possibile); record separati per ogni difficoltà
- **Comandi:** clicca o tocca tra due gettoni vicini, poi FONDI (o di nuovo sulla coppia) · tastiera: `←` `→` per scorrere le coppie, `Invio` per fondere · `P` pausa

Per giocare apri `games/coppie-e-gettoni/index.html` nel browser.

### 🤖 Quanto Sei Sicuro? — `games/quanto-sei-sicuro/index.html`

Un gioco del genere **IA** sulla calibrazione: sapere quanto fidarsi di quello che si dice. È un quiz vero o falso in cui, insieme alla risposta, si dichiara quanto se ne è sicuri.

- **La risposta:** dieci caselle, cinque per «è vero» e cinque per «è falso», con la sicurezza: 60, 70, 80, 90 o 99%. Su ogni casella c'è scritto quanto vale se hai ragione e quanto costa se hai torto. C'è anche «non lo so», che vale zero
- **I punti:** 60% vale +26 o −32, 70% +49 o −74, 80% +68 o −132, 90% +85 o −232, 99% +99 o −564. È una regola fatta apposta: alla lunga il modo migliore di giocare è dichiarare esattamente la sicurezza che hai, né di più né di meno
- **La soglia:** ogni livello sono 8 affermazioni e serve un minimo di punti, che sale livello dopo livello. Superarla vale 100 × livello; restare sotto costa uno degli errori concessi
- **La calibrazione:** in basso, per ogni sicurezza dichiarata, una barra dice quante volte avevi ragione (per esempio 9 su 12) accanto a una tacca gialla che segna dove dovresti stare. A fine partita il gioco dice se sei stato troppo sicuro, troppo prudente o ben calibrato
- **Le affermazioni:** 132, tra scienza, geografia, storia, animali, numeri e luoghi comuni («usiamo solo il 10% del cervello»); dopo ogni risposta, per quelle false, compare la versione giusta
- **Difficoltà:** Facile (soglia bassa, 4 errori concessi), Normale (soglia media, 3 errori), Difficile (soglia alta); record separati per ogni difficoltà
- **Comandi:** clicca o tocca una casella, poi di nuovo per continuare · tastiera: frecce per scegliere, `Invio` per rispondere e per continuare · `P` pausa

Per giocare apri `games/quanto-sei-sicuro/index.html` nel browser.

### 🤖 Dal Rumore — `games/dal-rumore/index.html`

Un gioco del genere **IA** sui modelli a diffusione, quelli che generano immagini: partono da puro rumore e lo tolgono un passo alla volta finché resta una figura. Qui la figura c'è già, sepolta sotto il rumore, e va riconosciuta.

- **I passi:** l'immagine è una griglia di 24 × 24 quadretti e all'inizio è quasi solo rumore colorato. Ogni passo ne toglie un po': dieci gradini, dall'immagine illeggibile a quella pulita. Il rumore è calcolato come in un modello a diffusione: un po' della figura vera sotto molto rumore, in proporzioni che cambiano a ogni passo
- **La risposta:** sotto ci sono i nomi tra cui scegliere, e si può rispondere in qualsiasi momento. Un nome sbagliato costa uno degli errori concessi e viene cancellato
- **La scorta:** i passi sono contati e valgono per tutte e cinque le immagini del livello: quelli spesi sulla prima mancano all'ultima. Finiti i passi bisogna rispondere con quello che si vede
- **I livelli:** 30 figure (casa, luna, pesce, razzo, fantasma…); i nomi tra cui scegliere passano da 4 a 8 e la scorta di passi cala di uno a ogni livello
- **Punti:** 100 più 40 per ogni passo risparmiato su quell'immagine · 100 × livello · 20 per ogni passo avanzato a fine livello
- **Difficoltà:** Facile (36 passi per cinque immagini, 4 errori concessi), Normale (30 passi, 3 errori), Difficile (24 passi); record separati per ogni difficoltà
- **Comandi:** `Spazio` o il pulsante per togliere rumore · clicca o tocca un nome per rispondere · tastiera: frecce e `Invio`, oppure i tasti `1`–`8` · `P` pausa

Per giocare apri `games/dal-rumore/index.html` nel browser.

### 🤖 Generazioni — `games/generazioni/index.html`

Un gioco del genere **IA** sugli algoritmi genetici: si prova, si tengono i migliori, si mescolano, e qualche errore di copia porta qualcosa di nuovo. Qui la selezione la fai tu, a occhio.

- **Il modello:** in alto c'è la bestiolina da ottenere. Ogni bestiolina è disegnata dai suoi geni, ognuno con otto valori: taglia, colore, spine e forma (larga o alta); dal terzo livello anche gli occhi, dal quinto le zampe
- **L'incrocio:** sotto c'è una nidiata di otto. Scegli due genitori e premi INCROCIA: i genitori restano e nascono sei figli, che prendono ogni gene dall'uno o dall'altra a caso. Conviene scegliere due che, insieme, abbiano quello che serve: uno del colore giusto, l'altra con le spine giuste
- **Le mutazioni:** una volta su cinque un gene scatta di un valore in più o in meno. È un fastidio, ma è anche l'unico modo per ottenere quello che nessuno dei due genitori ha
- **L'obiettivo:** arrivare, entro un numero contato di generazioni, a una bestiolina abbastanza vicina al modello (la distanza si misura in scatti di gene). Finite le generazioni si perde uno degli errori concessi. In basso resta la stirpe: le coppie scelte a ogni generazione
- **Punti:** 300 × livello · 100 per ogni generazione avanzata · 300 per la copia esatta
- **Difficoltà:** Facile (14 generazioni, margine di 3 scatti, la somiglianza di ogni bestiolina è scritta in percentuale, 4 errori concessi), Normale (12 generazioni, margine di 2, si giudica a occhio, 3 errori), Difficile (10 generazioni, margine di 1); generazioni e margine calano con i livelli
- **Comandi:** clicca o tocca due bestioline, poi INCROCIA · tastiera: frecce, `Spazio` per scegliere, `Invio` per incrociare · `P` pausa

Per giocare apri `games/generazioni/index.html` nel browser.

### 🤖 Guarda Avanti — `games/guarda-avanti/index.html`

Un gioco del genere **IA** sulla ricerca nell'albero delle mosse, il modo in cui i programmi di scacchi sceglievano cosa giocare: minimax e potatura.

- **L'albero:** in alto ci sei tu, che devi scegliere una mossa. Sotto ogni mossa ci sono le risposte dell'avversario, e in fondo i finali: numeri da 1 a 9, coperti. Tu prendi sempre il più alto, l'avversario ti lascia sempre il più basso. Dal quinto livello l'albero ha tre piani: tu, l'avversario, di nuovo tu
- **Gli sguardi:** toccando un finale lo scopri, ma gli sguardi sono contati e non bastano per tutti
- **Quello che si sa:** ogni nodo mostra cosa si può già dire del suo valore con i finali scoperti: «?», «al più 4», «almeno 6», «3–7», «= 5». Una mossa è sicura quando il suo minimo garantito non è più battibile dalle altre
- **La potatura:** se una risposta dell'avversario vale già al più 2 e un'altra tua mossa ne garantisce 5, guardare il resto di quel ramo è uno spreco. I rami che non possono più cambiare niente vengono tratteggiati
- **La mossa:** scegli una delle mosse in alto e premi GIOCA. Si scopre tutto, si vede la linea che la partita avrebbe seguito e vinci se la tua mossa porta al miglior risultato possibile. Si può giocare anche prima di aver finito gli sguardi, o senza certezza
- **Punti:** 200 × livello · 60 per ogni sguardo avanzato
- **Difficoltà:** Facile (sguardi per l'85% dei finali, 4 errori concessi), Normale (70%, 3 errori), Difficile (58%); gli sguardi calano con i livelli
- **Comandi:** clicca o tocca i finali, poi una mossa e GIOCA · tastiera: `←` `→` per spostarsi, `↑` `↓` per passare dai finali alle mosse, `Invio` · `P` pausa

Per giocare apri `games/guarda-avanti/index.html` nel browser.

### 🤖 Bravo, Bit! — `games/bravo-bit/index.html`

Un gioco del genere **IA** sull'apprendimento per rinforzo: nessuno spiega cosa fare, arriva solo un premio (o un rimprovero) ogni tanto, e chi impara deve capire da solo a che cosa era dovuto. A differenza degli altri giochi del genere, qui il tempo scorre: Bit fa una mossa al secondo.

- **Bit:** un cucciolo robot che fa una mossa dopo l'altra, scelta a caso: siede, salta, gira, abbaia, e più avanti dà la zampa. In testa ha una tabella: per ogni mossa appena fatta, quanto è propenso a farne ognuna delle altre subito dopo. All'inizio sono tutte uguali
- **Il biscotto:** dato mentre Bit fa una mossa, rende quella mossa più probabile dopo quella che l'ha preceduta, e un po' anche le due mosse prima
- **Il «no»:** dato mentre Bit fa una mossa, la rende molto meno probabile dopo quella che l'ha preceduta. Serve quando Bit comincia bene il numero e poi sbaglia il seguito. Una cosa sola per mossa: biscotto oppure «no»
- **Il numero:** una mossa sola nei primi due livelli, poi due di fila, poi tre. Deve riuscire un certo numero di volte prima che finiscano le mosse a disposizione. I biscotti e i «no» sono contati
- **La testa di Bit:** le barre mostrano in ogni momento con che probabilità farà ognuna delle mosse adesso; quella che servirebbe è incorniciata
- **Punti:** 250 × livello · 30 per ogni mossa avanzata · 40 per ogni biscotto o «no» avanzato
- **Difficoltà:** Facile (12 biscotti e 12 «no», Bit va piano, 4 errori concessi), Normale (9 e 9, 3 errori), Difficile (7 e 6, Bit va svelto); record separati per ogni difficoltà
- **Comandi:** `Spazio` o `→` per il biscotto, `N` o `←` per il «no» · oppure i due pulsanti · `P` pausa

Per giocare apri `games/bravo-bit/index.html` nel browser.

### 🤖 Fuori dal Coro — `games/fuori-dal-coro/index.html`

Un gioco del genere **IA** sul riconoscimento delle anomalie: prima si capisce che aspetto ha il normale, poi si guarda chi ne sta troppo lontano. È il modo in cui si scoprono una carta di credito rubata o un pezzo difettoso.

- **La nuvola:** da 30 a 80 punti che seguono una regola (una retta, dei grappoli, un'onda, un anello, un arco, due binari) con un po' di rumore. La distanza di un punto dalla regola si misura in sigma: i punti normali non superano mai 2,2 σ
- **Le anomalie:** da una a quattro per livello, appena fuori da quello che la regola consente. All'inizio sono lontane (5–6 σ), poi sempre più vicine al limite
- **L'accusa:** si tocca il punto sospetto. Se è un'anomalia viene cerchiata; se è un punto normale si perde uno degli errori concessi. Dopo ogni tocco un righello mostra a quanti sigma era quel punto. Ogni quattro livelli torna un errore concesso
- **La regola svelata:** trovate tutte le anomalie, compaiono la regola e la fascia in cui stavano i punti normali
- **Punti:** 100 + 20 × livello per ogni anomalia · 150 se nel livello non accusi nessun innocente
- **Difficoltà:** Facile (la fascia dei punti normali si vede in trasparenza, 5 errori concessi), Normale (la regola va immaginata, 4 errori), Difficile (anomalie più vicine al limite, 3 errori); record separati per ogni difficoltà
- **Comandi:** clicca o tocca un punto · tastiera: frecce per muovere il mirino (con `Maiusc` a passi piccoli), `Invio` per accusare · `P` pausa

Per giocare apri `games/fuori-dal-coro/index.html` nel browser.

### 🤖 Baricentri — `games/baricentri/index.html`

Un gioco del genere **IA** sul clustering con il k-means: l'algoritmo che divide dei dati in gruppi senza che nessuno gli dica quali sono. Non sa che cosa sia un gruppo: sposta solo ogni centro verso la media dei suoi punti, e per questo da dove parte conta moltissimo.

- **La nuvola:** da 40 a 150 punti raccolti in gruppi, e il numero di gruppi da cercare: 2 al primo livello, fino a 6. Con i livelli i gruppi si avvicinano, diventano allungati, di dimensioni diverse, e compaiono punti sparsi
- **I centri:** si piazzano toccando la nuvola e si spostano trascinandoli. Ogni punto si colora col centro più vicino, così si vede subito come verrebbe divisa la nuvola
- **L'algoritmo:** con VIA parte il k-means, un giro ogni mezzo secondo: ogni punto va col centro più vicino, poi ogni centro si sposta nel mezzo dei suoi punti. Si ferma quando nessun punto cambia più gruppo. Restano le scie dei centri e un grafico della dispersione giro per giro
- **La dispersione:** quanto i punti stanno lontani dal loro centro, in media. Il gioco conosce la divisione migliore (la cerca ripartendo molte volte con il k-means++): si vince se l'algoritmo si ferma abbastanza vicino a quella. Altrimenti è un minimo locale: si perde uno degli errori concessi, i cerchi tratteggiati mostrano dove stavano i centri migliori e arriva una nuvola nuova
- **Punti:** 200 × livello · 50 per ogni giro risparmiato sotto i sette · 300 se si arriva proprio al minimo
- **Difficoltà:** Facile (margine del 6% sul minimo, la dispersione si vede già mentre si piazzano i centri, 4 errori concessi), Normale (3%, 3 errori), Difficile (1%); record separati per ogni difficoltà
- **Comandi:** clicca o tocca per piazzare un centro, trascinalo per spostarlo, poi VIA · tastiera: frecce per il mirino, `Spazio` per piazzare o prendere e lasciare un centro, `Invio` per VIA · `P` pausa

Per giocare apri `games/baricentri/index.html` nel browser.

### 🤖 Dimmi con chi vai — `games/dimmi-con-chi-vai/index.html`

Un gioco del genere **IA** sull'apprendimento attivo: etichettare i dati costa, quindi conviene scegliere bene quali far etichettare. Il classificatore è il più semplice che ci sia, il vicino più prossimo: ogni punto prende il colore del punto noto più vicino. Dimmi con chi vai e ti dirò chi sei.

- **La mappa:** sotto c'è una divisione in regioni colorate che non si vede: un semipiano, un disco, una fascia, tre settori, un anello, un'onda, regioni sparse, isole, una scacchiera. Due o tre colori
- **Le domande:** ogni tocco scopre il colore vero di quel punto, che diventa un esempio noto. Subito il classificatore ricolora tutta la mappa: ogni zona prende il colore dell'esempio più vicino
- **La precisione:** la parte di mappa colorata giusta. Il livello finisce appena raggiunge l'obiettivo; se le domande finiscono prima si perde uno degli errori concessi e arriva una mappa nuova. Alla fine di ogni livello compare la mappa vera, con sopra a strisce l'ipotesi del classificatore: dove le due non coincidono si vede subito
- **Le domande contate:** il numero a disposizione si calcola su ogni mappa giocandola con una strategia di riferimento (prima domande sparse, poi sui confini fra colori diversi), con un margine che cala con i livelli. Un «oracolo» che vede la mappa vera dice quante domande sarebbero bastate
- **Punti:** 200 × livello · 60 per ogni domanda avanzata · 300 se ne usi non più dell'oracolo
- **Difficoltà:** Facile (obiettivo 85%, margine largo, 4 errori concessi), Normale (88%, 3 errori), Difficile (91%, margine stretto); record separati per ogni difficoltà
- **Comandi:** clicca o tocca la mappa · tastiera: frecce per il mirino (con `Maiusc` a passi piccoli), `Invio` o `Spazio` per chiedere · `P` pausa

Per giocare apri `games/dimmi-con-chi-vai/index.html` nel browser.

### 🤖 Aritmetica delle Parole — `games/aritmetica-delle-parole/index.html`

Un gioco del genere **IA** sugli embedding, il modo in cui un modello linguistico rappresenta le parole: come punti in uno spazio, dove le parole simili stanno vicine e anche le differenze hanno un senso. È il famoso «re − uomo + donna = regina».

- **La mappa:** da 12 a 23 parole di un mondo (famiglie e titoli, paesi e capitali, animali e cuccioli, mestieri e attrezzi, paesi e lingue), disegnate come punti con l'etichetta. Le coppie (Italia e Roma, Francia e Parigi…) sono separate più o meno dallo stesso spostamento, con un po' di rumore che cresce con i livelli. Intorno ci sono altre parole dello stesso mondo: Milano, Lione, corona, stalla…
- **La domanda:** A − B + C, per esempio Roma − Italia + Francia. Si parte da C e si fa lo stesso spostamento che porta da B ad A; poi si tocca la parola più vicina al punto d'arrivo, che è la risposta del modello
- **Le trappole:** il modello non sa cosa sia Parigi, sa solo dove sta. A volte vicino al punto d'arrivo c'è un'altra parola, e la risposta giusta è quella, non quella che vorrebbe il significato. Dopo ogni risposta si vede lo spostamento rifatto da C, la croce del punto d'arrivo e la parola più vicina
- **I livelli:** cinque domande ciascuno, su un mondo di parole diverso a ogni livello; con i livelli crescono le parole sulla mappa, il rumore e le trappole (fino a tre su cinque)
- **Punti:** 50 + 25 × livello per ogni risposta giusta · 100 per ogni trappola evitata · 150 × livello se il livello è senza errori
- **Difficoltà:** Facile (la freccia da B ad A si vede, 5 errori concessi), Normale (la freccia si vede, 3 errori), Difficile (nessuna freccia, 3 errori); record separati per ogni difficoltà
- **Comandi:** clicca o tocca una parola, poi di nuovo per andare avanti · tastiera: frecce per spostarsi tra le parole, `Invio` per rispondere e per andare avanti · `P` pausa

Per giocare apri `games/aritmetica-delle-parole/index.html` nel browser.

### 🤖 Fermati in Tempo — `games/fermati-in-tempo/index.html`

Un gioco del genere **IA** sull'overfitting e sull'early stopping. A differenza della maggior parte dei giochi del genere, qui conta il tempismo: un tasto solo, al momento giusto.

- **L'allenamento:** un grafico si disegna da solo, da 11 epoche al secondo nel primo livello fino a 22. In viola c'è l'errore sui dati d'allenamento, che scende sempre; in giallo quello sui dati di prova, che la rete non ha mai visto: scende, tocca un minimo e poi risale, perché la rete comincia a imparare a memoria invece di capire
- **Il tremolio:** la curva gialla è misurata su pochi dati, quindi trema, e sempre di più con i livelli. Un minimo vero si riconosce solo dopo averlo passato, quando la curva ha davvero ricominciato a salire. A Facile si vede anche la media mobile delle ultime cinque epoche
- **Lo STOP:** fermando l'allenamento si tiene la rete com'è in quel momento. Compaiono la curva vera senza tremolio, l'epoca migliore e la bontà dello stop: 100% al minimo, 0% se la rete è peggio di come sarebbe a fine allenamento. Se nessuno la ferma l'allenamento arriva in fondo
- **I livelli:** quattro allenamenti ciascuno, con reti che imparano in fretta o con calma. Uno stop sotto la soglia richiesta costa uno degli errori concessi
- **Punti:** fino a 300 per allenamento, in proporzione alla bontà, moltiplicati per 1 + 0,25 × livello · 200 (moltiplicati allo stesso modo) se la bontà è almeno del 97% · 100 × livello se tutti e quattro gli allenamenti del livello sono fermati bene
- **Difficoltà:** Facile (soglia 75%, media mobile visibile, 4 errori concessi), Normale (82%, 3 errori), Difficile (88%, curve più nervose, 3 errori); record separati per ogni difficoltà
- **Comandi:** `Spazio`, `Invio`, un clic o un tocco ovunque per fermare e per andare avanti · `P` pausa

Per giocare apri `games/fermati-in-tempo/index.html` nel browser.

### 🔧 Corridoi di Ferro — `games/corridoi-di-ferro/index.html`

Sparatutto in prima persona nello stile dei classici degli anni Novanta, con la grafica a raggi: corridoi, stanze, porte che scorrono di lato e schede d'accesso colorate. La Base Sette, su Titano, non risponde più: i robot di servizio sono impazziti e una muffa venuta dal sottosuolo li fa marciare. Sei l'ultima tecnica rimasta e devi scendere, piano dopo piano, fino al reattore.

- **I piani:** cinque, disegnati a mano: l'hangar d'attracco, i laboratori di biologia, le serre della muffa (con pozze di muffa liquida che bruciano gli stivali), le officine robotiche e il reattore. In ognuno bisogna trovare le schede che servono (rossa, blu, gialla) e raggiungere l'ascensore. Finito il reattore si ricomincia dall'hangar, con nemici più resistenti
- **Le porte:** si aprono andandoci contro e si richiudono da sole; quelle colorate vogliono la scheda dello stesso colore. Anche i robot le aprono. Qualche muro ha una crepa: andandoci contro si apre un passaggio segreto, con dentro qualcosa di buono
- **Le armi:** la chiave inglese, lo sparachiodi (con cui si parte), il fucile a pallini (sette pallini a colpo, ottimo da vicino) e il lanciaplasma (raffiche di colpi luminosi). Le munizioni si trovano in giro e cadono dai robot abbattuti; quando un'arma resta a secco si passa da soli alla migliore che ne ha
- **I nemici:** i ronzini, droni volanti che sparano scariche rosse; i muffoidi, ammassi di muffa con i denti che mordono da vicino; le sentinelle, robot di manutenzione con il cannone al braccio; il colosso, un robot cingolato coperto di muffa che spara tre colpi alla volta. Restano fermi finché non ti vedono o non ti sentono sparare; poi ti cercano, anche girando intorno ai muri. I loro colpi si vedono arrivare e si possono schivare
- **I bidoni:** esplodono se colpiti e travolgono chiunque sia vicino, te compresa
- **La salute:** bende e cassette mediche, e la tuta corazzata che assorbe un terzo dei danni. Se la salute finisce si perde una vita e si ricomincia il piano con le armi e le munizioni che si avevano all'inizio
- **La mappa:** con `M` (o il pulsante MAPPA) si vede la pianta di quello che si è già visto, con le porte colorate e l'ascensore
- **Punti:** robot abbattuti (100 il ronzino, 150 il muffoide, 250 la sentinella, 1.000 il colosso), oggetti, 500 per ogni passaggio segreto; a fine piano 1.000, più 500 se hai abbattuto tutti i nemici, 500 se non hai subito danni e un bonus se fai meglio del tempo di riferimento. Dal secondo giro i punti valgono di più
- **Difficoltà:** Facile (i nemici fanno poco male, 4 vite), Normale (3 vite), Difficile (colpi più duri e più frequenti, 3 vite); record separati per ogni difficoltà
- **Imprese:** *Pulizia* (elimina tutti i nemici di un piano), *Senza un graffio* (finisci un piano senza subire danni), *Il reattore* (raggiungi l'ascensore del quinto piano)
- **Comandi:** frecce o `W` `S` per avanzare e indietreggiare, `←` `→` per girarsi, `A` `D` per spostarsi di lato, `Maiusc` per correre · `Spazio`, `Ctrl` o clic per sparare (un clic sulla scena cattura il mouse per guardarsi intorno, dove il browser lo permette) · `1`–`4` o `Q` per le armi · `M` mappa · `P` pausa · touch: levetta per avanzare e girarsi, FUOCO, ARMA, MAPPA

Per giocare apri `games/corridoi-di-ferro/index.html` nel browser.

### 🃏 Solitario — `games/solitario/index.html`

Il solitario classico, il Klondike: 28 carte in sette colonne (scoperta solo l'ultima di ognuna), il resto nel mazzo. Lo scopo è portare tutte le 52 carte sulle quattro basi, ognuna di un seme, dall'asso al re. Si gioca a mani: ogni mano vinta aggiunge i suoi punti, e una mano che non si riesce a finire si può lasciare, ma costa una delle mani a disposizione.

- **Le colonne:** le carte scendono di uno alternando rosso e nero (un 7 nero sopra un 8 rosso); si può spostare una carta sola o una fila intera già in ordine. Quando si sposta l'ultima carta coperta di una colonna, si gira. Una colonna vuota accetta solo un re
- **Il mazzo:** toccandolo si pescano le carte sullo scarto (una o tre alla volta, secondo la difficoltà); si gioca solo quella in cima. Finito il mazzo, lo scarto torna a essere il mazzo per un altro giro
- **Le basi:** dall'asso al re, un seme per base. Si può anche riprendere una carta dalle basi e rimetterla in colonna, ma costa punti
- **Aiuti:** ANNULLA torna indietro di una mossa (−10 punti), AIUTO fa lampeggiare una mossa utile (−5). Quando tutte le carte sono scoperte la mano si finisce da sola e le carte scendono a cascata
- **Punti:** 10 per ogni carta sulle basi, 5 per ogni carta scoperta in colonna e per ogni carta portata dallo scarto in colonna, −15 per una carta ripresa dalle basi; una mano vinta vale 700 punti più un bonus di velocità (sotto i sette minuti)
- **Difficoltà:** Facile (si pesca una carta alla volta, giri del mazzo illimitati, ma ogni nuovo giro costa 20 punti; 4 mani da poter lasciare), Normale (tre carte alla volta, giri illimitati, 3 mani), Difficile (tre carte alla volta e solo tre giri del mazzo, 3 mani); record separati per ogni difficoltà
- **Imprese:** *Vittoria* (vinci una mano), *Senza aiuti* (vinci una mano senza annullare né chiedere aiuto), *Lampo* (vinci una mano pescando tre carte in meno di 3 minuti)
- **Comandi:** mouse o dito: trascina le carte, oppure toccale e vanno da sole nel posto migliore · tastiera: frecce per scegliere la pila, `Invio` per giocare la carta, `Spazio` per pescare, `Z` o `U` per annullare, `H` per l'aiuto · `P` pausa

Per giocare apri `games/solitario/index.html` nel browser.

### 💣 Campo Minato — `games/campo-minato/index.html`

Il classico rompicapo delle mine nascoste, a campi. Sotto l'erba di ogni campo ci sono delle mine: ogni casella scavata mostra quante mine la toccano, contando anche quelle in diagonale, e con quei numeri si capisce dove sono. Si segnano con una bandierina e si scavano tutte le caselle libere; finito un campo, le mine diventano fiori e si passa al successivo.

- **I campi:** dieci, sempre più grandi: 10×7, 12×8, 14×9 e poi 16×9 con qualche mina in più ogni volta. Il campo gira con lo schermo, in orizzontale o in verticale. Arrivare in fondo vale un premio per ogni vita rimasta
- **La prima casella:** non è mai una mina, e intorno non ce ne sono: si parte sempre da uno spiazzo aperto
- **Logica pura:** a Facile e Normale ogni campo si può risolvere tutto con i numeri, senza mai tirare a indovinare; a Difficile no, e a volte bisogna rischiare
- **I numeri:** toccando un numero che ha già intorno tutte le sue bandierine si scavano in un colpo le altre caselle vicine (ma se una bandierina è sbagliata, la mina vera scoppia)
- **La sonda:** controlla una casella senza rischi: se c'è una mina la segna, altrimenti la scava. Si ricarica a ogni campo
- **Le vite:** ogni mina che scoppia costa una vita, ma il campo resta in gioco con la mina scoperta. Senza vite la partita finisce
- **Punti:** 5 per ogni casella scavata, moltiplicati per il numero del campo; a fine campo 300 (sempre per il numero del campo), un bonus di velocità, 200 se non è scoppiato niente e 100 per ogni sonda avanzata; alla fine dei dieci campi 1.000, 2.000 o 3.000 punti (secondo la difficoltà) per ogni vita rimasta
- **Difficoltà:** Facile (poche mine, 2 sonde per campo, 4 vite), Normale (più mine, 1 sonda, 3 vite), Difficile (tante mine, campi senza garanzia, 1 sonda, 3 vite); record separati per ogni difficoltà
- **Imprese:** *A mani nude* (bonifica un campo senza mettere nemmeno una bandierina), *Lampo* (bonifica un campo da 16×9 in meno di un minuto e mezzo), *Artificiere* (bonifica tre campi di fila senza far scoppiare nemmeno una mina)
- **Comandi:** mouse: clic sinistro scava, clic destro mette o toglie la bandierina, clic su un numero scava intorno · touch: tocca per scavare, tieni premuto per la bandierina, oppure passa al modo BANDIERA; SONDA e poi la casella · tastiera: frecce per muoversi, `Spazio` o `Invio` scava, `F` bandierina, `S` sonda · `P` pausa

Per giocare apri `games/campo-minato/index.html` nel browser.

### ⚫ Reversi — `games/reversi/index.html`

Il classico gioco da tavolo con le pedine bianche da una parte e nere dall'altra, giocato come un torneo di circolo contro sei avversari, ognuno con il suo carattere e il suo modo di pensare. Tu hai sempre il nero e cominci tu.

- **Le regole:** si mette una pedina in modo da chiudere, tra lei e un'altra pedina del proprio colore, una fila continua di pedine avversarie, in orizzontale, verticale o diagonale; tutte le pedine chiuse si girano. Se non si può girare niente si passa. Quando la scacchiera è piena, o nessuno dei due può più muovere, vince chi ha più pedine (le caselle vuote vanno al vincitore)
- **Gli avversari:** Gigi il Distratto (muove quasi a caso), Zia Carla (gira sempre più pedine che può), il Professore (conosce il valore degli angoli), la Volpe (ti lascia senza mosse), il Notaio (pensa diverse mosse avanti) e la Campionessa (pensa ancora più avanti e negli ultimi dodici turni calcola tutto fino alla fine)
- **Le partite di scorta:** una sconfitta ne costa una e si rigioca contro lo stesso avversario; un pareggio si rigioca e basta. Battuta la Campionessa, ogni partita di scorta rimasta vale un premio
- **Aiuti:** le caselle dove si può muovere sono segnate (si possono nascondere); AIUTO suggerisce una buona mossa, al costo di 50 punti
- **Punti:** per ogni vittoria 400 più 20 per ogni pedina di scarto, moltiplicati per il numero dell'avversario; un pareggio vale 100 (sempre moltiplicato); alla fine del torneo 1.000, 2.000 o 3.000 punti (secondo la difficoltà) per ogni partita di scorta rimasta
- **Difficoltà:** Facile (avversari più distratti, 4 partite di scorta), Normale (3), Difficile (avversari che pensano una mossa più avanti e non si distraggono, mosse possibili nascoste all'inizio, 2 partite di scorta); record separati per ogni difficoltà
- **Imprese:** *Quattro angoli* (vinci una partita con tutti e quattro gli angoli tuoi), *Schiacciante* (vinci con almeno 40 pedine di scarto), *Campione del circolo* (batti la Campionessa)
- **Comandi:** mouse o dito: tocca la casella dove vuoi mettere la pedina · tastiera: frecce e `Invio` · `M` mostra o nasconde le mosse · `H` aiuto · `P` pausa

Per giocare apri `games/reversi/index.html` nel browser.

### 🐑 Pecore Testarde — `games/pecore-testarde/index.html`

Rompicapo d'azione con un gregge che non ascolta nessuno. Le pecore scendono da una nuvola e camminano dritte davanti a sé: salgono i gradini piccoli, girano solo davanti a un muro e cadono da qualsiasi bordo. Non si guidano: si può solo dare un compito a una pecora alla volta, e ogni compito si può usare un numero limitato di volte. Bisogna portarne all'ovile almeno un certo numero prima che scada il tempo.

- **Ferma:** la pecora si pianta lì e tutte le altre, arrivandole davanti, tornano indietro. Resta ferma fino alla fine del livello, quindi non arriva all'ovile
- **Ponte:** la pecora costruisce dodici scalini in avanti, salendo di uno ogni volta. Quando finisce si ferma un attimo, e in quel momento può ricominciare con un altro ponte. Mentre lavora le altre non la scavalcano
- **Scava:** scava dritta verso il basso, nella terra, finché sotto c'è roccia o il vuoto. Le pecore che arrivano dopo cadono nel pozzo dietro di lei
- **Sfonda:** scava un tunnel in avanti attraverso la terra; se il muro è ancora lontano ci cammina incontro
- **Ombrello:** la pecora lo tiene pronto e, se cade da un'altezza, scende piano. Senza ombrello una caduta troppo alta è fatale, e l'acqua anche
- **La roccia:** quella grigia non si scava e non si sfonda; la terra marrone sì
- **I livelli:** dieci, disegnati a mano: il muretto, il fosso, la rupe, la collina, il gradino, le due strade con lo stagno, la grotta sotto il prato, il lago, il castello e la grande fuga, che chiede un po' di tutto. Prima di ogni livello un cartello dice cosa serve. Ogni livello si può superare con i compiti che dà (provato con una soluzione scritta per ognuno, a tutte le difficoltà)
- **Tentativi:** se all'ovile arrivano troppo poche pecore, o con DA CAPO, il livello ricomincia e costa un tentativo. Superati i dieci livelli, ogni tentativo rimasto vale un premio
- **Punti:** per ogni livello, moltiplicati per il suo numero: 100 per ogni pecora all'ovile, altri 100 per ognuna oltre quelle richieste, 2 per ogni secondo avanzato e 20 per ogni compito non usato; alla fine 1.000, 2.000 o 3.000 punti (secondo la difficoltà) per ogni tentativo rimasto
- **Difficoltà:** Facile (due compiti in più di ogni tipo, serve una pecora in meno, 5 tentativi), Normale (3 tentativi), Difficile (serve una pecora in più, meno tempo, 2 tentativi); record separati per ogni difficoltà
- **Imprese:** *Tutte a casa* (porta all'ovile tutte le pecore di un livello), *Risparmio* (supera un livello da almeno dieci pecore usando al massimo due compiti), *Pastore* (supera tutti e dieci i livelli)
- **Comandi:** scegli il compito in basso e tocca o clicca una pecora (il riquadro giallo dice quale prenderà il compito) · VELOCE fa andare tutto tre volte più in fretta · tastiera: `1`–`5` per i compiti, frecce o `Tab` per scegliere la pecora, `Spazio` per darle il compito, `F` veloce, `R` da capo · `P` pausa · si gioca con lo schermo in orizzontale

Per giocare apri `games/pecore-testarde/index.html` nel browser.

### 🔢 Sudoku — `games/sudoku/index.html`

Il rompicapo delle nove cifre: ogni riga, ogni colonna e ogni riquadro 3×3 devono contenere tutte le cifre da 1 a 9, una volta sola. Una partita è fatta di cinque schemi, uno più difficile dell'altro.

- **Gli schemi:** si creano al momento, quindi sono sempre nuovi. Ognuno ha una sola soluzione, e il gioco controlla che si possa trovare ragionando, senza mai tirare a indovinare: a Facile basta guardare quali cifre mancano a una casella, a Normale bisogna anche cercare l'unico posto dove una cifra può andare, a Difficile servono ragionamenti più lunghi (coppie di caselle, cifre chiuse in una riga dentro un riquadro)
- **Scrivere:** si sceglie una casella e poi una cifra. Sotto ogni tasto c'è quante ne mancano da mettere; quando sono tutte al loro posto il tasto si spegne. Si illuminano la riga, la colonna e il riquadro della casella scelta e tutte le cifre uguali
- **Le note:** con NOTE acceso le cifre diventano piccoli promemoria nella casella. Quando una cifra va al suo posto, sparisce da sola dalle note delle caselle vicine
- **Gli errori:** una cifra sbagliata si vede in rosso, sparisce dopo un attimo e costa uno degli errori concessi. Finiti gli errori, la partita finisce. AIUTO scrive la cifra giusta nella casella scelta (o in quella più facile)
- **Punti:** per ogni schema, moltiplicati per il suo numero: 500, 2 per ogni secondo sotto il tempo premio (5, 9 o 14 minuti secondo la difficoltà), 300 se non sbagli e non chiedi aiuto, meno 100 per ogni aiuto; alla fine dei cinque schemi 1.000, 2.000 o 3.000 punti (secondo la difficoltà) per ogni errore concesso avanzato
- **Difficoltà:** Facile (da 44 a 38 numeri già scritti, 5 errori concessi), Normale (da 36 a 31, 3 errori), Difficile (da 30 a 25 e ragionamenti più lunghi, 3 errori); record separati per ogni difficoltà
- **Imprese:** *Perfetto* (risolvi uno schema senza errori e senza aiuti), *Lampo* (risolvi uno schema in meno di 4 minuti), *Maratona* (risolvi tutti e cinque gli schemi di una partita)
- **Comandi:** tocca o clicca una casella e poi una cifra · tastiera: frecce per muoversi, `1`–`9` per scrivere, `N` note, `Canc` o `0` per cancellare, `H` aiuto · `P` pausa (lo schema si nasconde e il tempo si ferma)

Per giocare apri `games/sudoku/index.html` nel browser.

### 🎨 Disegni Nascosti — `games/disegni-nascosti/index.html`

Il rompicapo delle griglie da annerire (in giro lo chiamano nonogramma, o picross). In ogni griglia c'è un disegno nascosto: i numeri accanto a ogni riga e sopra ogni colonna dicono quante caselle di fila vanno annerite, e in che ordine. «3 1» vuol dire un gruppo di tre caselle, almeno una casella vuota, poi un gruppo di una. Incrociando righe e colonne si scopre tutto; alla fine il disegno si colora.

- **I disegni:** diciotto, sei per ogni grandezza (un cuore, un fungo, una casa, un gatto, una nota, un razzo, una tazza, una farfalla, un faro, un'anatra...). Ogni partita ne pesca cinque, in ordine sparso. Ognuno è stato controllato: si risolve tutto ragionando una riga o una colonna alla volta, senza mai tirare a indovinare
- **Riempire e segnare:** con RIEMPI si anneriscono le caselle, con CROCE si segnano quelle vuote; trascinando si fa una riga intera in un colpo (il tratto resta sulla riga o sulla colonna dove è cominciato). Una riga o una colonna finita si illumina, i suoi numeri diventano grigi e le caselle che restano si segnano da sole come vuote
- **Gli errori:** una casella sbagliata si vede in rosso, si corregge da sola e costa uno degli errori concessi. Finiti gli errori, la partita finisce. AIUTO trova la prossima casella che i numeri obbligano e dice in quale riga o colonna guardare
- **Punti:** per ogni disegno, moltiplicati per il suo numero: 400, 2 per ogni secondo sotto il tempo premio (2:30, 5 o 8 minuti secondo la difficoltà), 300 se non sbagli e non chiedi aiuto, meno 100 per ogni aiuto; alla fine dei cinque disegni 1.000, 2.000 o 3.000 punti (secondo la difficoltà) per ogni errore concesso avanzato
- **Difficoltà:** Facile (griglie 8×8, 5 errori concessi), Normale (10×10, 3 errori), Difficile (12×12, 3 errori); record separati per ogni difficoltà
- **Imprese:** *Perfetto* (scopri un disegno senza errori e senza aiuti), *Lampo* (scopri un disegno in meno di un minuto), *Galleria* (scopri tutti e cinque i disegni di una partita)
- **Comandi:** tocca o clicca una casella, o trascina lungo una riga · clic destro per la croce · tastiera: frecce per muoversi, `Spazio` riempie e `X` mette la croce (tenendoli premuti mentre ti muovi si fa una riga intera), `T` cambia strumento, `H` aiuto · `P` pausa (il disegno si nasconde e il tempo si ferma)

Per giocare apri `games/disegni-nascosti/index.html` nel browser.

### ➕ Kakuro — `games/kakuro/index.html`

Le somme incrociate. Le caselle bianche si riempiono con le cifre da 1 a 9; ogni gruppo di caselle bianche in fila, in orizzontale o in verticale, deve dare la somma scritta nella casella nera che lo comincia (in alto a destra la somma della riga, in basso a sinistra quella della colonna), e dentro un gruppo una cifra non si ripete. Una partita è fatta di cinque schemi.

- **Gli schemi:** si creano al momento, mentre si gioca (il prossimo si prepara mentre risolvi quello in corso), quindi sono sempre nuovi. Ognuno si risolve tutto ragionando su un gruppo alla volta, quindi ha una sola soluzione e non serve mai tirare a indovinare
- **Le combinazioni:** sotto lo schema (o accanto) ci sono i modi di fare le somme della casella scelta, tenendo conto delle cifre già messe: per esempio «Riga: 23 in 3 → 6+8+9»
- **Scrivere:** si sceglie una casella bianca e poi una cifra. Si illuminano i due gruppi della casella e le loro somme; un gruppo finito si accende. Con NOTE le cifre diventano piccoli promemoria, che spariscono da soli quando una cifra va al suo posto nello stesso gruppo
- **Gli errori:** una cifra sbagliata si vede in rosso, sparisce dopo un attimo e costa uno degli errori concessi. Finiti gli errori, la partita finisce. AIUTO scrive una cifra che le somme rendono sicura
- **Punti:** per ogni schema, moltiplicati per il suo numero: 500, 2 per ogni secondo sotto il tempo premio (4, 8 o 14 minuti secondo la difficoltà), 300 se non sbagli e non chiedi aiuto, meno 100 per ogni aiuto; alla fine dei cinque schemi 1.000, 2.000 o 3.000 punti (secondo la difficoltà) per ogni errore concesso avanzato
- **Difficoltà:** Facile (griglie 6×6, gruppi fino a 4 caselle, 5 errori concessi), Normale (8×8, gruppi fino a 5, 3 errori), Difficile (10×10, gruppi fino a 6, 3 errori); record separati per ogni difficoltà
- **Imprese:** *Perfetto* (risolvi uno schema senza errori e senza aiuti), *Lampo* (risolvi uno schema in meno di 3 minuti), *Tutti e cinque* (risolvi tutti e cinque gli schemi di una partita)
- **Comandi:** tocca o clicca una casella bianca e poi una cifra · tastiera: frecce per muoversi (saltano alla casella bianca successiva), `1`–`9` per scrivere, `N` note, `Canc` o `0` per cancellare, `H` aiuto · `P` pausa (lo schema si nasconde e il tempo si ferma)

Per giocare apri `games/kakuro/index.html` nel browser.

### 🌉 Ponti — `games/ponti/index.html`

Il rompicapo delle isole da collegare. Ogni isola ha un numero: quanti ponti devono partire da lì. I ponti vanno dritti, in orizzontale o in verticale, non attraversano altre isole né altri ponti, e tra due isole ce ne possono essere al massimo due. Alla fine tutte le isole devono essere collegate in un solo arcipelago. Una partita è fatta di cinque arcipelaghi.

- **Gli arcipelaghi:** si creano al momento, quindi sono sempre nuovi. Ognuno ha una sola soluzione (controllato con una ricerca completa) e si risolve ragionando: a Facile e Normale basta contare quanti ponti può ancora prendere ogni isola, a Difficile a volte serve provare un ponte e vedere che porta a un vicolo cieco
- **Costruire:** si trascina il dito da un'isola verso un'altra (una linea tratteggiata mostra dove andrà il ponte), oppure si toccano le due isole una dopo l'altra, oppure si tocca un ponte già fatto per raddoppiarlo. Un'isola con tutti i suoi ponti diventa verde; un bollino giallo dice quanti ponti mancano ancora alle isole cominciate
- **Gli errori:** un ponte che non va si vede in rosso e costa uno degli errori concessi. Finiti gli errori, la partita finisce. AIUTO costruisce un ponte che i numeri rendono sicuro
- **Punti:** per ogni arcipelago, moltiplicati per il suo numero: 400, 2 per ogni secondo sotto il tempo premio (2:30, 5 o 9 minuti secondo la difficoltà), 300 se non sbagli e non chiedi aiuto, meno 100 per ogni aiuto; alla fine dei cinque arcipelaghi 1.000, 2.000 o 3.000 punti (secondo la difficoltà) per ogni errore concesso avanzato
- **Difficoltà:** Facile (mare 7×7 con 10 isole, 5 errori concessi), Normale (9×9 con 16 isole, 3 errori), Difficile (11×11 con 24 isole, 3 errori); record separati per ogni difficoltà
- **Imprese:** *Perfetto* (collega un arcipelago senza errori e senza aiuti), *Lampo* (collega un arcipelago in meno di un minuto e mezzo), *Architetto* (collega tutti e cinque gli arcipelaghi di una partita)
- **Comandi:** trascina da un'isola all'altra, oppure tocca le due isole · tastiera: frecce per passare da un'isola all'altra, `Maiusc` + freccia (oppure `Spazio` e poi la freccia) per costruire un ponte in quella direzione, `H` aiuto · `P` pausa (le isole si nascondono e il tempo si ferma)

Per giocare apri `games/ponti/index.html` nel browser.

### ⛺ Tende e Alberi — `games/tende-e-alberi/index.html`

Il rompicapo del campeggio. Nel prato ci sono degli alberi, e ogni albero ha la sua tenda, piantata in una casella subito accanto (sopra, sotto, a destra o a sinistra): tante tende quanti alberi, una per albero. Due tende non si toccano mai, nemmeno in diagonale. I numeri ai bordi dicono quante tende ci sono in ogni riga e in ogni colonna. Una partita è fatta di cinque prati.

- **I prati:** si creano al momento, quindi sono sempre nuovi. Ognuno ha una sola soluzione (controllata con una ricerca completa) e si risolve ragionando: le righe con zero o con tutte le tende possibili, le caselle intorno a una tenda, l'albero che ha un solo posto libero accanto; a Difficile a volte serve provare una casella e vedere che porta a una contraddizione
- **Tende ed erba:** con TENDA si pianta una tenda, con ERBA si segnano le caselle dove non va niente (anche trascinando il dito lungo una riga). Quando una riga o una colonna ha tutte le sue tende, le caselle che restano diventano erba da sole e il numero si spegne
- **Gli errori:** una casella sbagliata si vede in rosso, si corregge da sola e costa uno degli errori concessi. Finiti gli errori, la partita finisce. AIUTO trova la prossima casella sicura
- **Punti:** per ogni prato, moltiplicati per il suo numero: 400, 2 per ogni secondo sotto il tempo premio (2, 4 o 7 minuti secondo la difficoltà), 300 se non sbagli e non chiedi aiuto, meno 100 per ogni aiuto; alla fine dei cinque prati 1.000, 2.000 o 3.000 punti (secondo la difficoltà) per ogni errore concesso avanzato
- **Difficoltà:** Facile (prati 6×6, 5 errori concessi), Normale (8×8, 3 errori), Difficile (10×10, 3 errori); record separati per ogni difficoltà
- **Imprese:** *Perfetto* (sistema un prato senza errori e senza aiuti), *Lampo* (sistema un prato in meno di un minuto), *Campeggio pieno* (sistema tutti e cinque i prati di una partita)
- **Comandi:** tocca o clicca una casella (clic destro per l'erba), trascina per segnare l'erba lungo una riga · tastiera: frecce per muoversi, `Spazio` pianta una tenda, `X` segna l'erba (tenendolo premuto mentre ti muovi si segna una riga intera), `T` cambia strumento, `H` aiuto · `P` pausa (il prato si nasconde e il tempo si ferma)

Per giocare apri `games/tende-e-alberi/index.html` nel browser.

### 🔤 Crucipuzzle — `games/crucipuzzle/index.html`

Il gioco delle parole nascoste, come nelle riviste di enigmistica. In una griglia di lettere sono nascoste le parole dell'elenco, tutte su un tema; quando le hai trovate tutte, le lettere che restano, lette riga per riga, formano la parola chiave. Una partita è fatta di cinque schemi, ognuno su un tema diverso.

- **I temi:** otto, con una cinquantina di parole ciascuno: la frutta, gli animali, in cucina, al mare, la musica, lo sport, le città italiane, in giardino. Le griglie si creano al momento, quindi sono sempre nuove, e ogni parola dell'elenco compare nella griglia una volta sola
- **Cerchiare:** si trascina il dito (o il mouse) dalla prima all'ultima lettera di una parola, oppure si toccano la prima e l'ultima. La parola trovata si colora e nell'elenco viene cancellata
- **La chiave:** trovate tutte le parole, le lettere rimaste si illuminano una alla volta e compare la chiave (a Normale e Difficile spesso sono due parole, come «ZOOLOGICO SAFARI»)
- **Aiuto:** AIUTO fa lampeggiare la prima lettera di una parola ancora da trovare. Non ci sono errori: una selezione sbagliata non costa niente
- **Punti:** per ogni schema, moltiplicati per il suo numero: 300, 2 per ogni secondo sotto il tempo premio (2:30, 5 o 8 minuti secondo la difficoltà), 200 se non chiedi aiuto, meno 100 per ogni aiuto
- **Difficoltà:** Facile (griglie 8×8, parole solo in orizzontale e in verticale), Normale (10×10, anche in diagonale), Difficile (12×12, in tutte le direzioni, anche al contrario); record separati per ogni difficoltà
- **Imprese:** *Occhio di lince* (risolvi uno schema senza aiuti), *Lampo* (risolvi uno schema in meno di un minuto e mezzo), *Enigmista* (risolvi tutti e cinque gli schemi di una partita)
- **Comandi:** trascina sopra una parola, oppure tocca la prima e l'ultima lettera · tastiera: frecce per muoversi, `Spazio` sulla prima lettera e di nuovo sull'ultima, `H` aiuto · `P` pausa (la griglia si nasconde e il tempo si ferma)

Per giocare apri `games/crucipuzzle/index.html` nel browser.

### 🟩 Cinque Lettere — `games/cinque-lettere/index.html`

Il gioco della parola nascosta: bisogna indovinare una parola italiana di cinque lettere in pochi tentativi. Si scrive una parola qualsiasi, purché vera, e ogni lettera si colora: verde se è al posto giusto, gialla se c'è ma in un altro punto, grigia se non c'è. Una partita è fatta di cinque parole.

- **Le parole:** quelle da indovinare sono circa cinquecento nomi e aggettivi comuni (*fiume*, *gatto*, *dolce*, *spago*...). Come tentativo vanno bene tutte le parole vere, anche plurali, femminili e voci dei verbi, senza accenti; una parola che il gioco non conosce viene rifiutata senza consumare il tentativo
- **La tastiera:** si colora con quello che hai scoperto (verde, giallo, grigio scuro per le lettere che non ci sono). Le lettere doppie contano giuste: se nella parola c'è una sola O, solo una O si colora
- **Aiuto:** AIUTO mette una lettera al suo posto (la vedi in trasparenza nella riga che stai scrivendo), al costo di 100 punti per il numero della parola
- **Sbagliare:** se finisci i tentativi la parola viene svelata e costa uno degli sbagli concessi; finiti gli sbagli, la partita finisce
- **Punti:** per ogni parola indovinata, moltiplicati per il suo numero: 200, 100 per ogni tentativo avanzato e 1 per ogni secondo sotto i 2 minuti; alla fine delle cinque parole 1.000, 2.000 o 3.000 punti (secondo la difficoltà) per ogni sbaglio concesso avanzato
- **Difficoltà:** Facile (7 tentativi, 3 parole si possono sbagliare), Normale (6 tentativi, 2), Difficile (6 tentativi, e ogni lettera scoperta va riusata: le verdi allo stesso posto, le gialle da qualche parte; una sola parola si può sbagliare); record separati per ogni difficoltà
- **Imprese:** *In due* (indovina una parola in due tentativi o meno), *Lampo* (indovina una parola in meno di 30 secondi), *Vocabolario* (indovina tutte e cinque le parole di una partita)
- **Comandi:** la tastiera sullo schermo (si tocca anche un po' di lato), oppure quella vera: lettere, `Invio` per provare, `Backspace` per cancellare, `?` aiuto · `Esc` pausa (le parole si nascondono e il tempo si ferma)

Per giocare apri `games/cinque-lettere/index.html` nel browser.

### 🫧 Bolla su Bolla — `games/bolla-su-bolla/index.html`

Il gioco delle bolle da sparare verso l'alto, fatto con cura. In basso c'è Polpino, un polpetto viola che carica le bolle e segue la mira con gli occhi; in alto, appese al soffitto, le bolle colorate. Si tira una bolla alla volta: se si attacca ad altre dello stesso colore e insieme sono almeno tre, scoppiano, e tutte quelle che restano senza appiglio cadono. Il livello è finito quando il cielo è libero.

- **Mira:** si trascina il dito sopra Polpino e si lascia per tirare (col mouse si mira muovendolo e si clicca). Le bolle rimbalzano sulle pareti, e i puntini mostrano dove andrà a finire il tiro, con le sponde che la difficoltà permette di vedere
- **La riserva:** Polpino tiene in mano la bolla successiva; toccandola (o col clic destro) si scambiano le due. Le bolle in arrivo sono sempre di colori ancora presenti nel livello
- **Il soffitto:** dopo un certo numero di tiri che non fanno scoppiare niente scende di una riga, portando giù tutte le bolle; i pallini accanto al lanciatore dicono quanti tiri a vuoto restano. Se una bolla arriva oltre la linea rossa il livello è perso e costa un cuore
- **I premi:** se con un tiro cadono almeno sei bolle arriva una **bomba**, che fa scoppiare tutto quello che ha intorno; se ne scoppiano almeno sei arriva una bolla **arcobaleno**, che prende il colore che fa il gruppo più grande
- **I livelli:** ventiquattro, disegnati uno per uno (strisce, piramide, cuore, torri, onde, rombo, sorriso, imbuto, cornice, zig zag, ali...), con un colore in più ogni tanto, fino a sei. Ogni colore ha anche il suo simbolo dentro la bolla (cuore, stella, foglia, goccia, luna, rombo), così si distinguono anche senza i colori
- **Punti:** 10 per ogni bolla scoppiata; per ogni bolla caduta da 25 a 70 punti, di più quante più ne cadono insieme; a fine livello 300 più 50 per il numero del livello, e 30 per ogni tiro risparmiato; finiti i ventiquattro livelli, 2.000, 4.000 o 6.000 punti (secondo la difficoltà) per ogni cuore rimasto
- **Difficoltà:** Facile (mirino lungo con due sponde, al massimo 4 colori, soffitto ogni 8 tiri a vuoto, 5 cuori), Normale (mirino con una sponda, fino a 5 colori, ogni 6 tiri, 3 cuori), Difficile (mirino corto, tutti e 6 i colori, ogni 5 tiri, 3 cuori); record separati per ogni difficoltà
- **Imprese:** *Valanga* (fai cadere dieci bolle con un tiro solo), *Di sponda* (fai scoppiare un gruppo con un tiro che ha rimbalzato due volte), *Fino in fondo* (finisci il ventiquattresimo livello)
- **Comandi:** trascina e lascia per tirare, tocca la riserva per scambiare · mouse: muovi e clicca, clic destro per scambiare · tastiera: `←` `→` per mirare, `Spazio` per tirare, `X` per scambiare · `P` pausa

Per giocare apri `games/bolla-su-bolla/index.html` nel browser.

### 👑 Salva Mariky! — `games/salva-mariky/index.html`

Un platform a scorrimento tutto nostro. Il Barone Grugno, un cinghiale con la tuba e il monocolo, ha rapito la principessa Mariky e l'ha chiusa in gabbia nel suo castello. Tocca a Nino, berretto blu e sciarpa arancione, attraversare sei livelli per liberarla: *I Prati di Fiordaliso*, *Le Grotte di Brina* (con le piattaforme che salgono e scendono), *I Colli del Tramonto*, *Il Sentiero delle Nuvole* (sospeso sul vuoto), *La Palude Nebbiosa* (l'acqua non perdona) e *Il Castello del Barone*, tra lava e spuntoni, con il Barone in fondo.

- **Correre e saltare:** più a lungo tieni premuto il salto, più in alto va Nino; tenendo premuta la fionda si corre. In fondo a ogni livello c'è una campana da suonare (il tempo avanzato dà punti); a metà strada una bandierina segna dove si riparte se si perde una vita
- **Nemici:** i **cinghialetti** e le **api** si battono saltandogli in testa (più nemici di fila senza toccare terra valgono di più); i **ricci** pungono: si evitano, o si colpiscono con un sassolino o da sotto, dando una testata al blocco su cui camminano
- **Casse e mattoni:** le casse di legno con la gemma si aprono da sotto: dentro ci sono monete, la **pagnotta** (Nino diventa grande, regge un colpo in più e rompe i mattoni a testate) o la **fionda** (tira sassolini che rimbalzano, al massimo due alla volta). Cento monete danno una vita in più
- **Il Barone:** corre avanti e indietro nella sala e ogni tanto carica; va colpito saltandogli in testa (2, 3 o 4 volte secondo la difficoltà). Quando cade nel fossato la gabbia si apre e basta raggiungere Mariky
- **Punti:** 100 per moneta, 200 per nemico (e di più in serie), 1.000 per pagnotta o fionda, 1.000 per la campana più 10 per ogni secondo avanzato, 2.000 per ogni salto sul Barone e 5.000 per batterlo; alla fine 2.000, 4.000 o 6.000 punti (secondo la difficoltà) per ogni vita rimasta
- **Difficoltà:** Facile (5 vite, nemici più lenti, 400 secondi per livello, Barone in 2 salti), Normale (3 vite, 300 secondi, 3 salti), Difficile (3 vite, nemici più veloci, 240 secondi, 4 salti); record separati per ogni difficoltà
- **Imprese:** *Senza un graffio* (finisci un livello senza farti colpire e senza cadere), *Salvadanaio* (raccogli 100 monete in una partita), *Eroe* (sconfiggi il Barone Grugno e salva Mariky)
- **Comandi:** sul telefono le frecce in basso a sinistra, SALTA e FIONDA a destra (in verticale sotto il gioco, in orizzontale sopra) · tastiera: `←` `→` o `A` `D` per muoversi, `Spazio`, `↑` o `W` per saltare, `X` o `Maiusc` per la fionda e la corsa · `P` pausa · `M` musica

Per giocare apri `games/salva-mariky/index.html` nel browser.

### 🔥 Strada di Ruggine — `games/strada-di-ruggine/index.html`

Un survival con crafting e guida in un mondo aperto visto dall'alto, nel deserto dopo la fine del mondo (ambientazione e personaggi sono nostri; il gioco prende spunto dai giochi di sopravvivenza e dai «looter shooter», con armi di rarità a colori e una grafica a contorni neri marcati). Lo Sciacallo e i suoi predoni, i Corvi di Ruggine, si sono presi l'ultima raffineria e tutta l'acqua, e hanno fatto a pezzi la Cobra di **Mariky**. Lei si risveglia accanto al relitto con la gola secca e niente in mano.

- **Sopravvivere:** salute, acqua e cibo. L'acqua si beve alle cisterne, dai cactus, dal raccoglitore del campo o dalla borraccia; il cibo viene dalla caccia (la carne va cotta al falò) e dalle scatolette nelle rovine. Il giorno dura sei minuti: di notte è buio e arrivano le iene. Il Mare di Dune a nord, a piedi, fa morire di sete
- **Raccogliere:** tenendo premuto AZIONE si raccolgono rottami (relitti, mucchi, rocce ferrose), legno (alberi secchi, cactus), stoffa (tende, rovine), ossa (carcasse), benzina (barili), circuiti (relitti aperti col piede di porco) e polvere da sparo (cristalli di salnitro, col piccone). Le casse danno di tutto, armi comprese
- **Costruire** (nello Zaino): attrezzi (piede di porco, piccone, borraccia), armi (spranga, mazza chiodata, lo scudo, balestra e, al banco di lavoro, pistola, doppietta e lanciafiamme), munizioni, vestiti che riducono i danni, bende; il campo (falò per cucinare, dormire, salvare e rinascere; banco di lavoro; raccoglitore d'acqua; officina) e in officina i veicoli: la moto, il buggy con la mitragliatrice e la Cobra, che serve il motore V8
- **Guidare:** i veicoli consumano benzina, si rovinano negli urti e si riparano in officina; si sperona e, col buggy e la Cobra, si spara a colpi infiniti
- **Armi e bottino:** nemici e casse lasciano armi con statistiche diverse e cinque rarità (comune, non comune, rara, epica, leggendaria), alcune col fuoco, l'elettricità o l'acido; le leggendarie hanno un nome e una frase loro. Le armi in più si smontano in rottami e circuiti. Combattendo si sale di livello
- **Lo scudo e il corpo a corpo** (meccaniche ispirate agli sparatutto «medievali» moderni): lo scudo di lamiera, poi chiodato, para i colpi che arrivano di fronte consumando la guardia; alzato proprio al momento giusto **respinge** i colpi verdi (che tornano indietro col triplo del danno) e stordisce chi ti attacca da vicino. Lo scudo **si lancia**: stordisce, resta piantato nel nemico a segarlo e torna indietro; con lo scudo alzato, ATTACCA fa una **carica** che travolge. Ogni respinta dà una **carica** (fino a tre) per la mazza chiodata, il mazzafrusto e le altre armi da mischia: il colpo carico è un'onda d'urto ad area. I nemici storditi o quasi morti lampeggiano: un colpo da vicino è un **colpo di grazia**, che lascia sfere di salute e munizioni. I **Corvi corazzati** hanno uno scudo che ferma i colpi: si rompe solo col lancio, la carica, il colpo carico o un colpo respinto. Tre respinte di fila stordiscono anche i capibanda
- **Le missioni:** bere, armarsi, il falò, il banco di lavoro, la prima moto; poi i tre frammenti della mappa nei forzieri dei covi dei Corvi (custoditi dai loro capi), il motore V8 del Rottamaio alla Discarica, lo Sciacallo nella Raffineria e infine l'Oasi delle Rondini oltre il Mare di Dune. Una freccia gialla indica sempre la strada; la mappa (M o tocca la minimappa) mostra quello che hai esplorato
- **Salvataggio:** la partita si salva da sola ogni tanto e ogni volta che usi il falò; dal menu si riprende con CONTINUA. Da morti si rinasce al falò perdendo una parte dello zaino
- **Punti:** nemici, oggetti creati, armi trovate (di più quanto sono rare), giorni passati, missioni (1.000 per la prima, 2.000 per la seconda e così via) e l'Oasi (20.000, 40.000 o 60.000 secondo la difficoltà). Il record si registra quando finisci la partita o la termini dalla pausa
- **Difficoltà:** Facile (nemici più deboli, sete e fame più lente, da morti si perde il 15% dello zaino), Normale (il 30%), Difficile (nemici più duri, sete e fame più rapide, si perde metà dello zaino)
- **Imprese:** *Speronata* (investi cinque nemici con un veicolo), *Leggendaria* (trova un'arma leggendaria), *L'Oasi delle Rondini* (sconfiggi lo Sciacallo e arriva all'Oasi)
- **Comandi:** sul telefono si trascina il dito a sinistra per muoversi (o guidare); ATTACCA mira da solo, AZIONE raccoglie, usa, sale e scende dai veicoli, ARMA cambia arma, ZAINO apre crafting, inventario, diario e mappa · tastiera e mouse: `W` `A` `S` `D` per muoversi, il mouse per mirare e il clic per sparare (o `Spazio` con la mira automatica), `E` azione, `Q` o `1` `2` `3` armi, `I` zaino, `M` mappa, `B` borraccia, `H` bende, `C` mangia, `X` audio, `P` pausa · scudo: `Maiusc` o tasto destro del mouse (tienilo premuto), `R` lo lancia, scudo alzato + clic per la carica; sul telefono i pulsanti SCUDO e LANCIA

Per giocare apri `games/strada-di-ruggine/index.html` nel browser.

### 🎤 Lumi sul Palco — `games/lumi-sul-palco/index.html`

Un gioco ritmico con un'idol in 3D, nello stile dei videoclip di danza fatti al computer: **Lumi** (capelli rosa, codino laterale con una stella, il suo personaggio è nostro) balla su un palco rotondo con colonne di LED, fasci di luce e il pubblico con i lightstick, mentre la telecamera cambia inquadratura come in un video musicale (giri attorno al palco, primi piani, riprese dal basso e dall'alto). Lumi è disegnata in 3D direttamente sul canvas: uno scheletro di ossa animato passo per passo, con gonna, capelli che ondeggiano, colori pieni e contorni scuri.

- **Come si gioca:** le note scendono su quattro corsie; si toccano (o si premono i tasti) quando arrivano sulla linea. Le note lunghe vanno tenute premute fino in fondo
- **Giudizi:** PERFETTO, OTTIMO, BUONO o MANCATO, a seconda di quanto sei preciso (5, 10 e 15 centesimi di secondo); i colpi consecutivi fanno la combo
- **Lumi balla con te:** più lunga è la combo, più i suoi passi sono ampi ed energici; se manchi una nota inciampa un attimo. I passi cambiano con le parti della canzone (strofa, ponte, ritornello) e finiscono con la sua posa da idol
- **Brillo:** la barra si riempie con le note precise; piena, per otto battute il palco si accende di coriandoli, il pubblico impazzisce e gli OTTIMO valgono come PERFETTO
- **Energia:** sale con le note giuste e scende con quelle mancate; a Normale e Difficile, se si svuota, cala il sipario
- **Tre canzoni originali**, generate dal gioco con il suo sintetizzatore (batteria, basso, accordi, arpeggi e melodia): *Stella Cadente* (pop allegro, 124 BPM), *Notte al Neon* (elettronica, 136 BPM) e *Cuore di Pixel* (funky, 108 BPM). Le note da colpire vengono dalla melodia stessa e dalla batteria
- **Palco libero:** Lumi balla tutta la canzone senza note e tu fai la regia: trascini per girare la telecamera, con la rotella ti avvicini, cambi vestito e canzone
- **Vestiti:** Idol (bianco e corallo), Notte (blu e azzurro, capelli lilla), Pastello (menta e giallo, capelli castani)
- **Punti:** fino a 1.000.000 per canzone: 900.000 per la precisione (PERFETTO conta 1, OTTIMO 0,7, BUONO 0,4) e 100.000 per la combo più lunga. Rango S da 900.000, A da 800.000, B da 650.000
- **Difficoltà:** Facile (note più lente e solo sui tempi, non si perde mai), Normale (note sulle crome), Difficile (ogni nota della melodia, accordi su due corsie e note lunghe, energia severa); record separati per ogni difficoltà, e ogni canzone ha il suo
- **Imprese:** *Nessun passo falso* (finisci una canzone senza mancare una nota), *Stella del palco* (ottieni il rango S in una canzone), *Tournée* (finisci tutte e tre le canzoni)
- **Comandi:** tocca le quattro corsie · tastiera: `D` `F` `J` `K` (o le frecce) · `P` pausa

Per giocare apri `games/lumi-sul-palco/index.html` nel browser.

### 💀 Teschi & Fiocchi — `games/teschi-e-fiocchi/index.html`

Un gioco di ballo sulle frecce, in pixel art, con quattro ragazze nostre: divisa da marinaretta nera con colletto e fiocco rossi, gonna a pieghe, gambali e un casco da soldato spaziale diverso per ognuna. **Rubina-senpai** (la capa, visiera rossa a goccia e un fiocchetto sull'antenna), **Falco-sama** (la cecchina, monocolo telescopico rosso), **Pixel-chan** (la tecnica, casco tondo bianco con tre lenti verdi, cuffie e calzettoni) e **Morsa-chan** (la forzuta, elmo squadrato con respiratore a grata e un cerotto). Ognuna ha i suoi otto passi di ballo, a tempo con la musica, e la sua posa di vittoria; a fine sfida c'è la foto di gruppo.

- **Come si gioca:** le frecce ← ↓ ↑ → salgono verso le sagome in alto; si premono quando ci arrivano sopra. Il colore dice il ritmo (rosse sui tempi, blu sulle crome, gialle e verdi sulle note più veloci); le frecce lunghe verdi vanno tenute premute fino in fondo, e a Difficile arrivano anche i salti su due frecce
- **Giudizi:** PERFETTO!!, OTTIMO!, BUONO o MANCATO; i colpi consecutivi fanno la combo, e quando sbagli la tua ballerina inciampa
- **Barra della vita:** sale con le frecce giuste e scende con quelle mancate; da sola, a Normale e Difficile, se si svuota sei fuori
- **Modalità:** *Da sola* (le altre tre ballano dietro di te), *Contro la CPU* (la CPU è più brava a ogni difficoltà) e *In due*, sulla stessa tastiera o sullo stesso telefono, con lo schermo diviso a metà; vince chi fa più punti
- **Il menu, come in un cabinato:** una schermata alla volta. *Premi start*, poi la modalità, poi la ragazza (con le frecce ◀ ▶ o toccando le miniature; in due si sceglie prima la G1 e poi la G2 o la CPU), poi la canzone: una scheda grande con titolo, genere, BPM, durata, il livello in stelline (da 1 a 10, cambia con la difficoltà) e il record, mentre il ritornello suona in anteprima. Da tastiera: frecce per scorrere, `Invio` per confermare, `Esc` per tornare indietro
- **Otto canzoni originali a 8 bit**, suonate da un piccolo chip sonoro come quello delle vecchie console (onde quadre, triangolo per il basso, rumore per la batteria, arpeggi veloci): *Assalto Stellare* (marcia eroica, 132 BPM), *Corsa Iperluce* (inseguimento veloce, 150 BPM), *Ritorno alla Base* (groove, 112 BPM), *Pattuglia delle Comete* (marcia allegra, 126 BPM), *Notte su Nebula-9* (ballata lenta, 92 BPM), *Cantiere Orbitale* (funky, 118 BPM), *Duello tra le Lune* (sfida finale, 160 BPM) e *Fuga dal Buco Nero* (corsa a perdifiato, 154 BPM). Le frecce vengono dalla melodia e dalla batteria
- **Punti:** fino a 1.000.000 per canzone: 900.000 per la precisione e 100.000 per la combo più lunga; rango S da 900.000, A da 800.000, B da 650.000
- **Difficoltà:** Facile (frecce lente e solo sui tempi; da sola non si perde mai), Normale (frecce sulle crome), Difficile (ogni nota, salti e frecce lunghe; la CPU sbaglia pochissimo); record separati per ogni difficoltà
- **Imprese:** *Full combo!!* (finisci una canzone senza mancare una freccia), *Regina della pista* (vinci una sfida contro la CPU o contro un'amica), *Tutta la squadra* (finisci una canzone con ognuna delle quattro ragazze)
- **Comandi:** sul telefono si toccano le colonne delle frecce (in due, ognuna la sua metà) · tastiera: da sola le frecce, `W` `A` `S` `D` o `D` `F` `J` `K`; in due la prima con `W` `A` `S` `D` e la seconda con le frecce · `P` pausa

Per giocare apri `games/teschi-e-fiocchi/index.html` nel browser.

### 🍕 Pizzeria Svelta — `games/pizzeria-svelta/index.html`

Un gioco di gestione a tempo in una pizzeria col forno a legna. I clienti si siedono al bancone (fino a quattro alla volta) e nel fumetto mostrano la pizza che vogliono, disegnata e col nome; sotto, la barra della pazienza passa dal verde al giallo al rosso.

- **Come si gioca:** tocca gli ingredienti per stendere e condire la pizza sul tagliere, tocca un forno libero per infornarla, tocca di nuovo il forno quando è cotta per metterla sul banco, poi tocca il cliente che l'ha ordinata. Il pulsante *Butta* svuota il tagliere o il banco
- **Cottura:** l'indicatore del forno va dal crudo (non si sforna) al verde (cotta), al verde scuro (perfetta: mancia in più) fino al marrone (bruciata). Una pizza lasciata troppo nel forno diventa cenere
- **Stelle:** si parte con cinque. Pizza sbagliata, pizza bruciata o cliente che se ne va stufo costano una stella; a zero la pizzeria chiude
- **Otto giornate:** ogni sera i clienti sono di più e più frettolosi, e il menu cresce: Margherita e Funghi, poi Diavola, Prosciutto, Napoli, Ortolana, Capricciosa, Bianca e la Della casa (salame, peperoni e olive). Il cartello d'inizio giornata ricorda gli ingredienti di ogni pizza
- **La bottega:** a fine giornata spendi l'incasso in un *Forno più caldo* (le pizze cuociono prima, tre livelli), un *Campanello d'argento* (i clienti aspettano più volentieri, tre livelli) o un *Quarto forno*
- **Punti:** il record è l'incasso totale, prezzi e mance compresi (anche quello che spendi in bottega): ogni pizza vale 6 € più 1 € per ingrediente, la mancia va da 0 a 5 € secondo la pazienza rimasta, più 2 € se la cottura è perfetta
- **Difficoltà:** Facile (clienti pazienti e meno numerosi, la pizza brucia più tardi), Normale, Difficile (clienti frettolosi, file più lunghe, forno senza pietà); record separati per ogni difficoltà
- **Imprese:** *Al punto giusto* (sforna 10 pizze perfette in una partita), *Tutto esaurito* (chiudi una giornata, dalla quarta in poi, senza un cliente scontento), *Pizzeria stellata* (arriva alla fine dell'ottava giornata)
- **Comandi:** si gioca toccando o col mouse · tastiera: `1`–`0` gli ingredienti, `Q` `W` `E` `R` i forni, `Maiusc`+`1`–`4` serve i clienti da sinistra, `Canc` butta · `P` pausa, `M` musica

Per giocare apri `games/pizzeria-svelta/index.html` nel browser.

### 🚂 Capostazione — `games/capostazione/index.html`

Un gioco di smistamento ferroviario. Dalle gallerie escono trenini colorati: una locomotiva e due vagoni con il simbolo della loro stazione. Tu sei in cabina di comando e devi girare gli scambi in modo che ogni treno arrivi alla stazione del suo colore.

- **Come si gioca:** tocca il cerchio di uno scambio per girarlo; la freccia verde mostra dove andrà il prossimo treno che ci passa sopra, e il binario attivo è quello chiaro. Una volta superato lo scambio, il treno prosegue anche se lo giri di nuovo, quindi puoi preparare la strada a quello dopo
- **Chi arriva:** sopra la galleria lampeggia il simbolo del prossimo treno, prima che esca
- **Colori e simboli:** otto linee, ognuna con colore e simbolo suoi (Rossa ●, Blu ■, Gialla ▲, Verde ◆, Viola ★, Arancio ⬢, Rosa ♥, Azzurra ✚), così si riconoscono anche senza distinguere bene i colori
- **Dieci livelli:** si parte con tre stazioni e una galleria e si arriva a otto stazioni; dal quinto livello le gallerie sono due (ognuna porta solo alle sue stazioni) e al nono tre. I treni diventano più veloci e più fitti; la rete di ogni livello è sempre la stessa, così si può imparare
- **Cuori:** un treno alla stazione sbagliata costa un cuore; finito un livello ne riprendi uno. Senza cuori il servizio si ferma
- **Punti:** ogni treno giusto vale 50 più 10 per il livello, più 5 per ogni treno della serie in corso (fino a 20); un livello senza errori dà un bonus di 100 per livello
- **Difficoltà:** Facile (treni lenti e radi, quattro cuori), Normale, Difficile (ora di punta: treni veloci e fitti); record separati per ogni difficoltà
- **Imprese:** *Puntuale come un orologio* (finisci un livello, dal terzo in poi, senza un treno sbagliato), *Serie d'oro* (30 treni giusti di fila), *Capolinea* (finisci il decimo livello)
- **Comandi:** tocca o clicca gli scambi · tastiera: i numeri `1`–`9` girano gli scambi numerati · `P` pausa, `M` musica

Per giocare apri `games/capostazione/index.html` nel browser.

### ✨ Fili di Luce — `games/fili-di-luce/index.html`

Un rompicapo al neon. Sulla griglia brillano coppie di punti dello stesso colore: trascina il dito (o il mouse) da un punto all'altro per stendere un filo di luce. I fili non possono incrociarsi né passare sopra gli altri punti.

- **Come si gioca:** parti da un punto, o dalla punta di un filo già steso, e trascina di casella in casella; tornando indietro accorci il filo, passando sopra un filo di un altro colore lo tagli. Quando il filo arriva all'altro punto si accende
- **Griglia piena:** la griglia è risolta quando tutte le coppie sono collegate; se riempi anche ogni casella è *perfetta* e prendi il bonus. Ogni griglia ha sempre almeno una soluzione che la riempie tutta
- **Dieci griglie** per partita, sempre più grandi e sempre nuove: ognuna nasce da un percorso casuale che passa per tutte le caselle, tagliato in fili di almeno tre caselle
- **Punti:** 20 per lato della griglia, più 10 per lato se è piena, più un bonus per il tempo (5 punti per ogni secondo sotto il tempo di riferimento, che è 0,9 secondi per casella)
- **Aiuto:** tre in tutta la partita; ognuno mette un filo al suo posto e costa 40 punti. *Ricomincia* svuota la griglia
- **Difficoltà:** Facile (griglie da 5×5 a 7×7), Normale (da 5×5 a 8×8), Difficile (da 6×6 a 9×9); record separati per ogni difficoltà
- **Imprese:** *Lampo di genio* (risolvi una griglia da 7×7 in su in meno di 20 secondi, senza aiuti), *Tutto illuminato* (finisci una partita con tutte e dieci le griglie piene), *Maestro dei fili* (finisci tutte e dieci le griglie)
- **Comandi:** trascina col dito o col mouse · `R` ricomincia la griglia, `H` aiuto · `P` pausa, `M` musica

Per giocare apri `games/fili-di-luce/index.html` nel browser.

### 🪂 Lancio Libero — `games/lancio-libero/index.html`

Un gioco di paracadutismo. Il portellone si apre a 1.800 metri: si cade in caduta libera tra gli anelli, si apre il paracadute al momento giusto e si porta la vela sul bersaglio, col vento che spinge di lato.

- **Caduta libera:** ci si sposta a destra e a sinistra per passare negli anelli. Ogni anello vale 100, al centro 200, e ogni anello preso di fila aggiunge 25 in più. Stormi di uccelli e mongolfiere fanno perdere il controllo per un attimo (e 50 punti)
- **Apertura:** l'altimetro a sinistra ha tre fasce. Aprire sopra gli 800 metri non dà bonus, tra 800 e 300 fino a 250 punti, sotto i 300 molto di più (fino a 550, *da brivido* sotto i 150). La vela impiega un attimo a gonfiarsi: sotto i 60 metri circa non c'è più tempo, e ci si schianta perdendo un paracadute di riserva e metà dei punti del lancio
- **Sotto la vela:** si scende più piano, ci si sposta più lenti e il vento conta molto di più; la manica a vento e la freccia in alto dicono da che parte tira. Si raccolgono stelle (25 punti) e si punta al bersaglio: centro 500, poi 300, 150 e 50. Una linea tratteggiata mostra dove si sta per toccare terra
- **Otto zone di lancio:** Campagna, Spiaggia (attenti al mare), Colline al tramonto, Montagna, Città, Deserto, L'isola (fuori dall'isola si finisce in acqua) e Notte di stelle; a ogni lancio più anelli, più uccelli, più vento e un bersaglio più piccolo
- **Riserve:** tre paracadute di riserva (quattro a Facile); finiti quelli la giornata finisce
- **Difficoltà:** Facile (anelli larghi, poco vento, bersaglio grande), Normale, Difficile (anelli stretti, raffiche forti, bersaglio piccolo); record separati per ogni difficoltà
- **Imprese:** *Nel mezzo* (atterra nel centro del bersaglio), *Collana di anelli* (prendi tutti gli anelli di un lancio), *Sangue freddo* (apri sotto i 120 metri e atterra comunque sul bersaglio)
- **Comandi:** sul telefono si trascina il dito a destra e a sinistra e si tocca *APRI* · tastiera: frecce ← → (o `A` `D`), `Spazio` (o ↓) apre il paracadute · `P` pausa, `M` suono del vento

Per giocare apri `games/lancio-libero/index.html` nel browser.

### ⛀ Dama — `games/dama/index.html`

La dama italiana contro il computer, su una scacchiera di legno. Tu hai il bianco e la prima mossa è tua.

- **Regole italiane:** le pedine vanno avanti in diagonale di una casella e prendono solo in avanti; la dama si muove e prende anche all'indietro, sempre di una casella. La presa è obbligatoria e, se ci sono più prese possibili, valgono in ordine le priorità della dama italiana: si prendono più pezzi possibile, poi si prende con la dama piuttosto che con la pedina, poi si prendono più dame, poi si sceglie la presa che incontra prima una dama. La pedina non può mangiare la dama; quando arriva in fondo diventa dama (e se ci arriva prendendo, la presa finisce lì)
- **Fine partita:** perde chi resta senza mosse; dopo 40 mosse a testa senza prese né promozioni è patta
- **Come si gioca:** tocca una tua pedina e poi la casella d'arrivo; nelle prese multiple basta toccare l'ultima casella (o le caselle una alla volta, se le strade sono più d'una). Le caselle d'arrivo sono segnate in verde e i pezzi che verranno presi con una croce rossa; quando la presa è obbligatoria, le pedine che possono muovere lampeggiano
- **Avversari:** Facile, *Nonno Gigi* (guarda una mossa avanti e ogni tanto muove a caso); Normale, *la Maestra Rina* (pensa qualche mossa avanti); Difficile, *il Campione del circolo* (ricerca alfa-beta in profondità, quasi un secondo per mossa)
- **Punti:** una vittoria vale 1.000, più 120 per ogni tua pedina rimasta (150 per le dame) e un bonus di velocità fino a 300 (5 punti in meno per mossa); una patta 300 più un sesto del valore dei tuoi pezzi; una sconfitta 30 per ogni pezzo preso. Record separati per ogni difficoltà
- **Imprese:** *Fai dama* (porta una pedina in fondo), *Retata* (prendi almeno tre pezzi in una mossa sola), *Batti il Campione* (vinci a Difficile)
- **Comandi:** tocca o clicca · `P` pausa

Per giocare apri `games/dama/index.html` nel browser.

### 🕳️ Buca Golosa — `games/buca-golosa/index.html`

Sei una buca affamata in mezzo alla città, vista dall'alto. Scivola per le strade e inghiotti tutto ciò che è più piccolo di te: ogni cosa che cade dentro ti fa crescere, e crescendo puoi mangiare cose sempre più grandi.

- **Cosa si mangia:** passanti e coni (1 punto), idranti, cestini e lampioni, cespugli e panchine, alberi, automobili e chioschi, fontane e autobus, case (40), negozi (60), palazzi (100) e la torre in centro (250). Una cosa ci sta se è abbastanza più piccola della buca e ci finisce sopra quasi del tutto
- **Come si legge:** le cose alla tua portata vicino a te hanno un alone giallo; un messaggio avvisa quando diventi abbastanza grande per auto, case, palazzi e la torre. La mappa in basso a destra mostra le buche e gli edifici, in verde quelli che puoi già mangiare. Lo zoom si allarga mentre cresci
- **La città:** isolati di case, parchi con fontane, negozi, uffici e parcheggi, con passanti che camminano e traffico che scorre sulle strade
- **Rivali:** *Voragine* e *Tombino* mangiano anche loro. Una buca almeno un terzo più grande può inghiottire l'altra: chi viene inghiottito risale altrove più piccolo dopo qualche secondo, e per un po' è al sicuro (il bordo lampeggia). In alto c'è la classifica
- **Punti:** la somma di quello che inghiotti, più 50 e un premio per la taglia per ogni rivale inghiottita. Record separati per ogni difficoltà
- **Difficoltà:** Facile (2 minuti e mezzo, rivali pigre), Normale (2 minuti), Difficile (1 minuto e 40, rivali voraci e veloci)
- **Imprese:** *Giù la torre* (inghiotti la torre in centro), *Pesce grande* (inghiotti una buca rivale), *Metropoli in un boccone* (inghiotti almeno metà delle cose della città in una partita)
- **Comandi:** sul telefono trascina il dito (compare una levetta) · tastiera: frecce o `W` `A` `S` `D` · col mouse tieni premuto e trascina · `P` pausa, `M` musica

Per giocare apri `games/buca-golosa/index.html` nel browser.

### 🪓 Boscaiolo — `games/boscaiolo/index.html`

Un gioco a un tocco: un tronco altissimo, un boscaiolo con la camicia a quadri e un'ascia. Ogni colpo stacca il ciocco più basso e l'albero scende di un pezzo, rami compresi.

- **Come si gioca:** tocca a sinistra o a destra del tronco (o premi ← →): il boscaiolo passa da quella parte e taglia. Se un ramo scende all'altezza della sua testa dalla parte dove si trova, o se ci va contro, la partita finisce
- **Il tempo:** la barra in alto scende sempre, sempre più in fretta; ogni colpo la ricarica un po' (un po' meno col passare dei colpi). Quando arriva a zero la partita finisce
- **Premi:** i ciocchi d'oro valgono 5 punti in più; ogni 50 colpi il bosco fiorisce: per 5 secondi i rami diventano fiori innocui, il tempo scende più piano e ogni colpo vale doppio
- **Stagioni:** ogni 100 colpi il bosco cambia: primavera, estate, autunno e inverno con la neve
- **Difficoltà:** Facile (il tempo scende piano, pochi rami), Normale, Difficile (tempo veloce, tanti rami); record separati per ogni difficoltà
- **Imprese:** *Cento colpi* (100 colpi in una partita), *Fino all'inverno* (arriva all'inverno), *Vena d'oro* (taglia 10 ciocchi d'oro in una partita)
- **Comandi:** tocca a sinistra o a destra · tastiera: ← → (o `A` `D`) · `P` pausa

Per giocare apri `games/boscaiolo/index.html` nel browser.

### ⚽ Dal Dischetto — `games/dal-dischetto/index.html`

La Coppa dei Rigori: la tua Polisportiva Sala Giochi contro quattro squadre (Gatti di Borgo, Aquile del Lago, Lupi di Montagna e, in finale, Delfini del Porto), ogni partita decisa ai calci di rigore. Si vede la porta da dietro il dischetto.

- **Tirare:** trascina il dito (o il mouse) dal pallone fino al punto della porta dove vuoi tirare e lascia. Più il gesto è veloce, più il tiro è forte: arriva prima e il portiere fa più fatica, ma è meno preciso e, troppo forte, tende ad alzarsi sopra la traversa. Un gesto che finisce sotto la porta diventa un tiro rasoterra. Da tastiera si mira con `Q` `W` `E` (in alto) e `A` `S` `D` (in basso) e si tiene premuto `Spazio` per caricare la forza
- **Parare:** quando tirano gli altri, tocca il punto della porta e il portiere si tuffa lì (da tastiera le stesse sei zone). Puoi aspettare di vedere la palla partire, oppure tuffarti durante la rincorsa: ma un rigorista bravo se ne accorge e ti spiazza
- **Pali e traverse:** un tiro sul palo o sulla traversa è sbagliato, come uno fuori
- **La partita:** cinque rigori a testa, la tua squadra tira per prima; se resta pari si va a oltranza, una coppia di rigori alla volta. La partita finisce appena una squadra non può più essere ripresa. Se vinci passi il turno, se perdi la coppa finisce
- **Punti:** gol 100 (200 all'incrocio dei pali) più un premio per la potenza, parata 150, rigore sbagliato dagli avversari 50, e 300 per ogni turno passato moltiplicato per il turno
- **Difficoltà:** Facile (portieri distratti, rigoristi tremolanti, il tuo portiere più rapido), Normale, Difficile (portieri che leggono il tiro, rigoristi freddi); record separati per ogni difficoltà
- **Imprese:** *All'incrocio* (segna all'incrocio dei pali), *Saracinesca* (para tre rigori in una partita), *Coppa in bacheca* (vinci la finale)
- **Comandi:** trascina per tirare, tocca la porta per parare · tastiera: `Q` `W` `E` / `A` `S` `D` e `Spazio` · `P` pausa

Per giocare apri `games/dal-dischetto/index.html` nel browser.

### 🦔 Riccio Goloso — `games/riccio-goloso/index.html`

Un rompicapo con la fisica. Il riccio vuole la caramella, che è appesa a una o più corde: tagliale al momento giusto per farla dondolare, volare e cadere fino alla sua bocca, raccogliendo per strada le tre stelle del livello.

- **Corde:** si tagliano strisciando il dito (o trascinando il mouse) sopra; un gesto solo può tagliarne più d'una. La caramella dondola come un pendolo vero, e tagliando nel punto giusto dell'oscillazione la si lancia
- **Chiodi viola:** quando la caramella passa nel loro cerchio tratteggiato, la riagganciano con una corda nuova (che poi si può tagliare)
- **Bolle:** la caramella che ci finisce dentro sale verso l'alto; tocca la bolla per farla scoppiare
- **Spine:** rompono la caramella. Anche una caramella che esce dalla scatola è persa: il livello riparte da solo, e c'è il pulsante ↻ per ricominciare quando vuoi
- **Dodici livelli** (Primo assaggio, Altalena, Pendolo, Il chiodo, Bolla di sapone, Occhio alle spine, Tre fili, Due chiodi, Su e giù, Sopra le spine, Ragnatela, Gran finale). Ogni livello è stato costruito sul motore fisico del gioco: un programma ha cercato una sequenza di tagli che funziona, e le stelle e il riccio stanno lungo quella traiettoria, quindi le tre stelle si possono sempre prendere (con un margine di qualche decimo di secondo)
- **Punti:** ogni livello vale 300 più 200 per stella, meno una penale per ogni tentativo in più (minimo 100). La partita va dal primo all'ultimo livello; con *Livelli* ci si allena su un livello qualsiasi per migliorare le stelle, senza record. Le stelle migliori di ogni livello restano salvate
- **Difficoltà:** Facile (stelle e bocca più grandi, ritentare non costa), Normale (40 punti a tentativo), Difficile (stelle e bocca più piccole, 80 punti a tentativo); record separati per ogni difficoltà
- **Imprese:** *Pancia piena* (finisci tutti i dodici livelli), *Tutte le stelle* (prendi tutte le 36 stelle in una partita), *Due in un colpo* (taglia due corde con un gesto solo)
- **Comandi:** striscia o trascina per tagliare, tocca per far scoppiare le bolle · `R` ricomincia il livello · `P` pausa

Per giocare apri `games/riccio-goloso/index.html` nel browser.

### 🎈 Mongolfiera — `games/mongolfiera/index.html`

Un gioco di parole. Una gatta viaggia in una cesta tenuta su dai palloncini: per farla volare si indovina la parola nascosta una lettera alla volta. Ogni lettera che non c'è fa scoppiare un palloncino; se scoppiano tutti, la cesta scende dolcemente su un mucchio di fieno e la parola viene svelata.

- **Le parole:** circa 300, in otto gruppi: animali, in cucina, città italiane, mestieri, in casa, sport e giochi, natura e proverbi. Sopra la parola si vede il gruppo. Le lettere sono senza accenti (nei proverbi «è» si scrive E) e apostrofi e spazi si vedono già
- **La partita:** dieci parole, con i gruppi che si alternano. A Normale e Difficile ci sono anche due o tre proverbi
- **Aiuto:** svela la lettera che compare più volte nella parola, ma costa un palloncino (non si può usare con l'ultimo)
- **Punti:** 100 per ogni parola indovinata, più 40 per ogni palloncino rimasto, 10 per ogni lettera diversa della parola e 20 in più per ogni parola della serie in corso
- **Difficoltà:** Facile (otto palloncini, parole da 4 a 7 lettere), Normale (sei palloncini, parole di ogni lunghezza e due proverbi), Difficile (cinque palloncini, parole di almeno 7 lettere e tre proverbi); record separati per ogni difficoltà
- **Imprese:** *Senza una sbavatura* (indovina una parola di almeno 7 lettere senza errori e senza aiuti), *Saggezza popolare* (indovina un proverbio), *Dieci su dieci* (indovina tutte le parole di un volo)
- **Comandi:** tocca o clicca le lettere, oppure scrivile con la tastiera · `?` aiuto · `Esc` pausa

Per giocare apri `games/mongolfiera/index.html` nel browser.

### 🃏 Carte Gemelle — `games/carte-gemelle/index.html`

Un gioco di memoria a tempo. All'inizio di ogni livello le carte si mostrano per un attimo, poi si girano tutte: gira due carte alla volta e trova le coppie uguali prima che finisca il tempo.

- **Le carte:** venti figure disegnate (mela, ciliegie, banana, stella, luna, sole, cuore, pesce, fiore, foglia, fungo, casetta, ombrello, nota, goccia, fulmine, palloncino, gemma, chiave, campana); a ogni livello se ne pescano alcune e si mescolano
- **Otto livelli:** 6, 8, 10, 12, 12, 14, 15 e 18 coppie; la griglia si adatta allo schermo, in orizzontale e in verticale
- **Combo:** ogni coppia trovata di fila vale 50 per il numero della serie (50, 100, 150…); una coppia sbagliata azzera la combo
- **Tempo:** ogni livello ha un tempo che dipende dal numero di coppie; quello che avanza vale 10 punti al secondo, e un livello senza errori vale 300 in più. Se il tempo finisce, la partita finisce
- **Scambi:** dal quinto livello, a Normale ogni tre errori e a Difficile ogni due, due carte coperte si scambiano di posto davanti ai tuoi occhi
- **Difficoltà:** Facile (sbirciata lunga, tanto tempo, nessuno scambio), Normale, Difficile (sbirciata lampo, tempo stretto); record separati per ogni difficoltà
- **Imprese:** *Memoria d'elefante* (finisci un livello da almeno 8 coppie senza errori), *Combo da sei* (trova sei coppie di fila), *Mazzo finito* (finisci tutti gli otto livelli)
- **Comandi:** tocca o clicca le carte · `P` pausa

Per giocare apri `games/carte-gemelle/index.html` nel browser.

### 🐸 Il Coro degli Animali — `games/coro-degli-animali/index.html`

Un gioco di memoria musicale su un teatrino col sipario rosso. Gli animali del coro cantano una melodia una voce alla volta, e tu la ripeti toccandoli nello stesso ordine.

- **Il coro:** la Rana (gracida), l'Uccellino (cinguetta), il Gatto (miagola) e la Mucca (muggisce); al giro 8 arriva la Papera e al giro 15 il Cane. Ognuno ha la sua voce, sintetizzata, e la sua nota di un accordo, così la melodia si può ricordare anche a orecchio. Chi canta si illumina, apre la bocca e manda note in aria
- **I giri:** a ogni giro la melodia si allunga di una nota e il ritmo si fa più svelto. Sotto il palco i pallini mostrano a che punto sei della melodia
- **Stonature:** a Facile se ne possono fare tre e a Normale una: il coro ripete la melodia da capo. A Difficile alla prima stonatura cala il sipario
- **Punti:** ogni nota giusta vale 10 per il numero del giro, e ogni melodia completa 50 per il giro
- **Difficoltà:** Facile (canto lento, tre stonature), Normale, Difficile (canto veloce, nessuna stonatura); record separati per ogni difficoltà
- **Imprese:** *Dieci giri* (completa il giro 10), *Venti giri* (completa il giro 20), *Orecchio perfetto* (supera il giro 15 senza stonature)
- **Comandi:** tocca o clicca gli animali · tastiera: da `1` a `6` · `P` pausa. Serve il volume acceso

Per giocare apri `games/coro-degli-animali/index.html` nel browser.

### ⚽ Palleggi — `games/palleggi/index.html`

Un pallone in un parco con le case colorate sullo sfondo: tienilo in aria toccandolo, senza farlo mai cadere a terra.

- **Calciare:** tocca (o clicca) il pallone. Colpito a sinistra vola verso destra, colpito a destra vola verso sinistra; colpito nel mezzo sale dritto ed è un tocco *perfetto*, che vale 2 punti invece di 1. Sui bordi dello schermo il pallone rimbalza
- **Il ritmo:** a ogni palleggio il pallone diventa un po' più pesante e i calci un po' più forti: i salti restano alti ma arrivano sempre più in fretta, e i calci aggiungono un po' di effetto di lato
- **Stelle:** ne compare sempre almeno una; se il pallone ci passa sopra vale 5 punti
- **Guai:** dopo 20 palleggi si alza il vento (la freccia in alto dice da che parte e quanto spinge, e le nuvole corrono con lui); dopo 40 passano gli uccelli, e se urtano il pallone lo deviano
- **Difficoltà:** Facile (pallone grande e leggero, vento gentile), Normale, Difficile (pallone piccolo e pesante, raffiche forti); record separati per ogni difficoltà
- **Imprese:** *Cinquanta* (fai 50 punti), *Cento* (fai 100 punti), *Pioggia di stelle* (prendi 10 stelle in una partita)
- **Comandi:** tocca o clicca il pallone · `P` pausa

Per giocare apri `games/palleggi/index.html` nel browser.

### 🧩 Quindici — `games/quindici/index.html`

Il rompicapo delle tessere scorrevoli, in una cornice di legno. Una casella è vuota: le tessere sulla sua riga o sulla sua colonna ci possono scivolare dentro, e si tratta di rimettere tutto in ordine.

- **Sei schemi:** 3×3 con i numeri, 3×3 con una figura (*Il faro sul mare*), 4×4 con i numeri (il Quindici vero e proprio), 4×4 figura (*La casetta in campagna*), 5×5 numeri e 5×5 figura (*La notte in città*). Le figure sono disegnate dal gioco
- **Come si muove:** tocca o clicca una tessera sulla stessa riga o colonna della casella vuota: scivolano lei e tutte quelle in mezzo. Da tastiera le frecce spostano nella casella vuota la tessera vicina. Le tessere dei numeri già al loro posto diventano verdi
- **Mescolate per bene:** ogni schema si mescola con centinaia di mosse a caso a partire da quello risolto, quindi è sempre risolvibile
- **Guarda:** tenendo premuto il pulsante (o `Spazio`) si vede lo schema finito
- **Punti:** 400 per lo schema 3×3, 800 per il 4×4, 1.200 per il 5×5, più un bonus per il tempo e meno una penale per le mosse oltre un riferimento (54, 128 e 250 secondi e mosse), almeno 100 per schema; 200 in più per le figure risolte senza numeri
- **Difficoltà:** Facile (i numeri restano anche sulle figure), Normale (figure senza numeri), Difficile (figure senza numeri e un tempo massimo per ogni schema); record separati per ogni difficoltà
- **Imprese:** *Lampo* (risolvi un 3×3 in 25 secondi), *Mosse contate* (risolvi un 4×4 in al massimo 120 mosse), *Tutto in ordine* (risolvi tutti e sei gli schemi)
- **Comandi:** tocca o clicca le tessere · frecce · `Spazio` guarda · `P` pausa

Per giocare apri `games/quindici/index.html` nel browser.

### 🔴 Quattro in Fila — `games/quattro-in-fila/index.html`

Il gioco delle pedine che cadono: una griglia blu di 7 colonne per 6 righe, le pedine scendono nella colonna scelta e si fermano sulla prima casella libera. Chi allinea per primo quattro pedine del suo colore, in orizzontale, in verticale o in diagonale, vince.

- **Contro il computer, la serie:** si gioca una partita dopo l'altra finché non perdi (una patta non interrompe la serie). La prima partita la cominci tu col rosso, la seconda il computer, e così via; ogni due vittorie il computer pensa una mossa più avanti
- **Il computer:** cerca le mosse con una ricerca alfa-beta e una valutazione delle file aperte; prende sempre una vittoria e blocca sempre la tua (a Facile ogni tanto si distrae). Facile parte da 2 mosse di profondità, Normale da 4, Difficile da 7
- **In due:** rosso contro giallo sullo stesso schermo, con il conteggio delle vittorie (senza record)
- **Punti:** ogni vittoria vale 1.000, più 40 per ogni mossa sotto le 21 e 200 in più se hai vinto con il giallo (quando comincia il computer); una patta vale 300. Record separati per ogni difficoltà
- **Imprese:** *In diagonale* (vinci con quattro in diagonale), *Tris di vittorie* (vinci tre partite di fila), *Fulmine* (vinci usando al massimo 10 pedine)
- **Comandi:** tocca o clicca una colonna · tastiera: ← → e `Invio` (o `Spazio`), oppure i tasti da `1` a `7` · `P` pausa

Per giocare apri `games/quattro-in-fila/index.html` nel browser.

### 🐝 Ape Ronzina — `games/ape-ronzina/index.html`

Un gioco a un tocco. Ronzina, un'ape a strisce, vola sopra un giardino che scorre: ogni tocco è un colpo d'ali che la fa salire, e appena smetti ricade. Bisogna passare negli spazi tra gli steli che scendono dall'alto e quelli che salgono da terra.

- **Steli:** ogni stelo superato vale 1 punto; il giardino corre sempre più in fretta e i varchi si stringono un po' (mai troppo). Toccare uno stelo, una foglia o l'erba fa finire il volo
- **Fiori:** nei varchi a volte sboccia un fiore; passarci sopra vale 3 punti di nettare
- **Guai:** dopo un po' (prima a Difficile) tira il vento, che spinge Ronzina su o giù (si vedono le righe bianche), e alcuni steli ondeggiano su e giù
- **Due varchi di fila non sono mai troppo lontani in altezza**, così si può sempre passare
- **Difficoltà:** Facile (varchi larghi, volo tranquillo), Normale, Difficile (varchi stretti, vento e steli che ondeggiano presto); record separati per ogni difficoltà
- **Imprese:** *Venti* (fai 20 punti), *Cinquanta* (fai 50 punti), *Barattolo di miele* (raccogli il nettare di 10 fiori in un volo)
- **Comandi:** tocca o clicca · tastiera: `Spazio`, ↑ o `W` · `P` pausa

Per giocare apri `games/ape-ronzina/index.html` nel browser.

### ✏️ Punti e Quadratini — `games/punti-e-quadratini/index.html`

Il gioco carta e penna dell'ultima pagina del quaderno, su un foglio a quadretti: una griglia di 6×6 punti, cioè 25 quadratini da conquistare.

- **Come si gioca:** a turno si traccia una linea tra due punti vicini, in orizzontale o in verticale. Chi chiude il quarto lato di un quadratino lo conquista (un cerchio blu o una croce rossa) e deve giocare ancora. Quando tutti i quadratini sono chiusi vince chi ne ha di più (in 25 non c'è mai patta)
- **Il trucco:** disegnare il terzo lato di un quadratino lo regala all'avversario, e spesso con lui una catena intera. Verso la fine conta chi è costretto ad aprire le catene lunghe
- **Il computer:** a Facile prende i quadratini che vede ma spesso regala i suoi; a Normale non regala mai niente finché può e poi cede le catene più corte; a Difficile, nella seconda metà della partita, prova ogni mossa e gioca il resto della partita qualche volta per vedere quale conviene, e conosce il trucco di lasciare due quadratini all'avversario per tenere il controllo delle catene
- **In due:** blu contro rosso sullo stesso foglio (senza record)
- **Punti:** 100 per ogni quadratino conquistato; se vinci, 1.000 in più e 40 per ogni quadratino di scarto. Record separati per ogni difficoltà
- **Imprese:** *Catena* (conquista 5 quadratini nello stesso turno), *Maestro del quaderno* (vinci a Difficile), *Dominio* (conquista almeno 18 quadratini)
- **Comandi:** tocca o clicca tra due punti per tracciare la linea · `P` pausa

Per giocare apri `games/punti-e-quadratini/index.html` nel browser.

## Cassaforte

Un rompicapo di logica nel caveau di una banca: cinque casseforti, ognuna chiusa da una combinazione segreta di gemme colorate (rubino, ambra, topazio, smeraldo, acquamarina, zaffiro, ametista, diamante).

- **Come si gioca:** componi una combinazione con le gemme del vassoio e premi «Prova». Accanto al tentativo si accendono le spie: una verde per ogni gemma giusta al posto giusto, una arancio per ogni gemma giusta ma al posto sbagliato, senza dire quali. Ragiona sui tentativi fatti e trova la combinazione prima di finirli; se non ci riesci la cassaforte resta chiusa, ti mostra la combinazione e si passa alla successiva
- **Difficoltà:** Facile 4 gemme di 6 colori tutte diverse e 10 tentativi; Normale 4 gemme di 6 colori che possono ripetersi e 10 tentativi; Difficile 5 gemme di 8 colori che possono ripetersi e 12 tentativi
- **Punti:** per ogni cassaforte aperta 100 per ogni tentativo che avanza, più 100; e fino a 240 se fai in fretta (2 punti per ogni secondo sotto i 2 minuti). 500 in più se le apri tutte e 5. Record separati per ogni difficoltà
- **Imprese:** *Mano lesta* (apri una cassaforte in meno di 30 secondi), *Fiuto da scassinatore* (apri una cassaforte in 3 tentativi o meno), *Colpo grosso* (apri tutte e 5 le casseforti a Difficile)
- **Comandi:** tocca o clicca le gemme per comporre la combinazione, tocca una gemma della riga per toglierla, poi «Prova» · tastiera: `1`–`8` gemme, `Backspace` togli, `Invio` prova · `P` pausa

Per giocare apri `games/cassaforte/index.html` nel browser.

## Battaglia Navale

Il gioco carta e penna delle flotte nascoste, contro l'ammiraglio nemico: due mari di 10×10 caselle (righe da A a J, colonne da 1 a 10) e cinque navi per parte: portaerei (5), corazzata (4), incrociatore (3), sottomarino (3) e cacciatorpediniere (2).

- **Lo schieramento:** la tua flotta viene schierata a caso; rimescolala finché ti piace, poi «Salpa!». Le navi non si toccano mai, nemmeno in diagonale
- **Come si gioca:** a turno si spara su una casella del mare nemico: acqua, colpito o affondato. Quando una nave affonda, le caselle attorno vengono segnate come acqua. Vince chi affonda per primo tutta la flotta dell'altro
- **L'ammiraglio nemico:** a Facile spara quasi a caso e insegue le navi colpite solo a volte; a Normale spara a scacchiera e quando colpisce insegue la nave fino ad affondarla; a Difficile calcola in quante posizioni le tue navi rimaste possono ancora stare e spara dove è più probabile (circa 39 colpi in media per affondare una flotta, contro i 44 di Normale)
- **Punti:** 50 per ogni casella nemica colpita; se vinci 1.000, più 20 per ogni colpo sotto i 100 e 30 per ogni casella delle tue navi rimasta intatta. Record separati per ogni difficoltà
- **Imprese:** *Occhio di falco* (vinci sparando 40 colpi o meno), *Flotta intatta* (vinci senza perdere nemmeno una nave), *Grande ammiraglio* (vinci a Difficile)
- **Comandi:** tocca o clicca una casella del mare nemico per sparare · `R` rimescola e `Invio` salpa durante lo schieramento · `P` pausa

Per giocare apri `games/battaglia-navale/index.html` nel browser.

## Curling

Rossi (tu) contro Gialli sul ghiaccio, visti dall'alto: la pista mostra la parte finale, con la linea di hog e la casa (i cerchi blu, bianco e rosso con il bottone al centro); una striscia accanto mostra tutta la pista con le stone in viaggio.

- **La partita:** 4 mani; in ogni mano ogni squadra lancia 4 stone, alternandosi. L'ultima stone (il «martello», ● sul tabellone) tocca alla squadra che non ha segnato nella mano prima. In caso di parità si gioca una mano in più (fino a due)
- **Il tiro:** tocca il ghiaccio per mettere la scopa dove mirare, scegli la rotazione (la stone curva da quella parte mentre rallenta, di circa un metro) e premi «Lancia»: ferma la barra del peso su guardia, casa o bocciata. A Facile e Normale una linea tratteggiata mostra la curva di un tiro nella casa
- **Spazzare:** mentre la tua stone scivola tieni premuto (o tieni premuto Spazio): va più lontano e curva meno
- **Le regole:** una stone che non supera la linea di hog lontana, o che esce dai lati o dalla linea di fondo, viene tolta. Alla fine della mano segna solo la squadra con la stone più vicina al bottone: un punto per ogni sua stone nella casa più vicina della migliore avversaria
- **Gli avversari:** la squadra gialla prova decine di tiri diversi simulandoli e sceglie quello che le lascia la casa migliore; a Facile ne prova pochi e sbaglia spesso peso e linea, a Difficile è molto precisa
- **Punti:** 200 per ogni punto fatto; se vinci 1.000, più 150 per ogni punto di scarto. Record separati per ogni difficoltà
- **Imprese:** *Sul bottone* (ferma una stone sul bottone), *Mano da tre* (segna almeno 3 punti in una mano), *Campione del ghiaccio* (vinci a Difficile)
- **Comandi:** tocca o clicca il ghiaccio per la scopa · pulsanti per la rotazione · «Lancia» e «Ferma!» per il peso · tieni premuto per spazzare · tastiera: frecce per la scopa, `R` rotazione, `Spazio` lancia, ferma e spazza · `P` pausa

Per giocare apri `games/curling/index.html` nel browser.

## Paracadutista

Cinque lanci da un aereo a 3.000 metri, visti di lato: la caduta libera, l'apertura del paracadute e l'atterraggio di precisione su un bersaglio dipinto sul prato.

- **Caduta libera:** si scende a 120 m/s; spostati a destra e a sinistra per passare negli anelli (10 per lancio) ed evita gli stormi di uccelli, che ti fanno ruotare e perdere la serie
- **Apertura:** l'altimetro in alto a sinistra diventa giallo tra 1.100 e 700 metri, la fascia buona per aprire, e verde tra 950 e 850, l'apertura perfetta. Aprire troppo presto o troppo tardi costa punti; a 300 metri si apre da solo il paracadute di riserva
- **Sotto la vela:** si scende piano e il vento spinge di lato (la sua forza e direzione sono in alto a destra, e vicino a terra può cambiare: guarda la manica a vento). Guida verso il bersaglio; una freccia indica dov'è quando è fuori dallo schermo
- **Atterraggio:** frena sotto i 25 metri per toccare terra dolcemente; se freni troppo presto la vela stalla
- **Difficoltà:** Facile vento leggero e pochi stormi; Normale vento che cambia con la quota; Difficile vento forte, raffiche e stormi fitti
- **Punti:** anelli 50 più 10 per ogni anello di fila (−100 per uno stormo); apertura +100, perfetta +300 (troppo presto o tardi −100, riserva −400); atterraggio 1.000 entro 2 m dal centro, 600 entro 6 m, 300 entro 15 m, 100 entro 40 m, e +200 se morbido. Record separati per ogni difficoltà
- **Imprese:** *Centro pieno* (atterra a meno di 2 m dal centro), *Collana di anelli* (tutti e 10 gli anelli in un lancio), *Precisione assoluta* (tutti e 5 gli atterraggi entro 6 m in una partita)
- **Comandi:** tieni premuto a sinistra o a destra dello schermo per spostarti, pulsante APRI e poi FRENA · tastiera: `←` `→` (o `A` `D`), `Spazio` per aprire e frenare · `P` pausa

Per giocare apri `games/paracadutista/index.html` nel browser.

## Poker di Dadi

Il gioco dei cinque dadi con la tabella da riempire, su un tappeto verde con il bordo di legno.

- **Come si gioca:** 13 turni. A ogni turno lanci i cinque dadi fino a tre volte: dopo ogni lancio tocca i dadi da tenere (si alzano con la scritta «Tenuto») e rilancia gli altri. Poi tocca una casella libera della tabella per scriverci il risultato; la tabella mostra in verde quanto varrebbe ogni casella con i dadi sul tavolo. Se non c'è niente di buono si può scrivere zero
- **Parte alta:** Uno, Due, Tre, Quattro, Cinque, Sei valgono la somma dei dadi di quel numero; se la parte alta arriva a 63 (tre dadi per ogni numero) si ricevono 35 punti di bonus
- **Parte bassa:** Tris (3 uguali, somma di tutti i dadi), Poker (4 uguali, somma di tutti), Full (3 uguali e 2 uguali, 25), Scala piccola (4 in fila, 30), Scala grande (5 in fila, 40), Generale (5 uguali, 50) e Chance (somma di tutti)
- **Generali in più:** dopo un Generale da 50, ogni altro Generale vale 100 punti in più e fa da jolly: può essere scritto come Full o Scala a punteggio pieno
- **Difficoltà:** sono i gettoni, ognuno vale un quarto lancio in un turno: 3 a Facile, 1 a Normale, nessuno a Difficile
- **Punti:** il totale della tabella. Record separati per ogni difficoltà
- **Imprese:** *Generale!* (cinque dadi uguali), *Parte alta piena* (prendi il bonus di 35), *Trecento* (almeno 300 punti in una partita)
- **Comandi:** tocca LANCIA, tocca i dadi per tenerli, tocca una riga della tabella per segnare · tastiera: `Spazio` lancia, `1`–`5` tengono i dadi, `↑` `↓` e `Invio` scelgono la casella · `P` pausa

Per giocare apri `games/poker-di-dadi/index.html` nel browser.

## Occhio Attento

Trova le differenze tra due disegni affiancati (uno sopra l'altro in verticale). Le scene sono disegnate dal gioco ogni volta da capo, quindi non sono mai le stesse: in campagna, al mare, la città di notte, nel bosco e sulla neve, con case, alberi, gatti, barche, aquiloni, pupazzi di neve e altro.

- **Come si gioca:** tocca una differenza in uno dei due disegni: viene cerchiata in verde in entrambi. Le differenze sono di cinque tipi: un colore cambiato, un oggetto sparito, uno più piccolo, uno girato al contrario o un dettaglio (le finestre di una casa, le mele di un albero, i puntini di un fungo). Ogni tocco nel posto sbagliato costa 5 secondi. Quando il tempo finisce, quelle che mancavano lampeggiano in rosso
- **Difficoltà:** Facile 5 differenze, 90 secondi e 3 aiuti; Normale 6, 75 secondi e un aiuto; Difficile 7, 60 secondi, nessun aiuto e oggetti rimpiccioliti di meno
- **Aiuto:** la lente cerchia (in azzurro) una differenza, senza darti i suoi punti
- **Punti:** 100 per ogni differenza trovata; finita una scena 200, più 5 per ogni secondo rimasto. Record separati per ogni difficoltà
- **Imprese:** *Occhio di lince* (finisci una scena senza tocchi sbagliati), *Colpo d'occhio* (una scena in meno di 20 secondi), *Niente sfugge* (tutte le differenze in tutte e 5 le scene a Difficile)
- **Comandi:** tocca o clicca le differenze · `H` aiuto · `P` pausa (i disegni si coprono)

Per giocare apri `games/occhio-attento/index.html` nel browser.

## Limonata Fresca

Un piccolo gestionale: un chiosco di limonata sul lungomare e 12 giorni d'estate per fare fortuna, partendo da 20 euro.

- **La mattina:** guarda le previsioni (tempo e temperatura), compra le scorte a confezioni (limoni, zucchero, ghiaccio, bicchieri; i prezzi cambiano un po' ogni giorno) e decidi la ricetta: limoni e zucchero per caraffa (una caraffa fa 8 bicchieri), cubetti di ghiaccio per bicchiere e prezzo al bicchiere. Il ghiaccio che avanza si scioglie la sera
- **Il giorno:** apri il chiosco e guarda i passanti: sopra la testa compare se la trovano troppo cara (€!), se le scorte sono finite (∅) o una faccina col giudizio sul gusto. Si può accelerare a ×3
- **I clienti:** col caldo passa più gente, è disposta a pagare di più e vuole più ghiaccio; con la pioggia passano in pochi. Amano circa 4 limoni e 4 cucchiai di zucchero per caraffa, ma ognuno ha i suoi gusti. Una limonata buona fa crescere la fama (le stelle), e con la fama la gente paga volentieri un po' di più; restare senza scorte la fa calare
- **La sera:** il resoconto con passanti, bicchieri venduti, incasso, spese, guadagno, gusto medio e un consiglio
- **Difficoltà:** Facile estate quasi sempre di sole, previsioni giuste e clienti di bocca buona; Normale qualche giorno di pioggia e previsioni che a volte sbagliano; Difficile estate capricciosa, previsioni inaffidabili, clienti esigenti e scorte più care
- **Punti:** i soldi in cassa a fine estate, un punto per ogni centesimo. Record separati per ogni difficoltà
- **Imprese:** *Cento bicchieri* (100 bicchieri in un giorno), *Fama alle stelle* (quattro stelle e mezza di fama), *Tesoretto* (almeno 400 euro a fine estate)
- **Comandi:** tocca o clicca i pulsanti · `Invio` apre il chiosco e passa al giorno dopo · `Spazio` cambia la velocità · `P` pausa

Per giocare apri `games/limonata-fresca/index.html` nel browser.

## Mancala

L'antico gioco delle buche e dei semi (nella variante più diffusa, con sei buche per parte e quattro semi in ogni buca), su una tavola di legno con semi di vetro colorato.

- **Come si gioca:** ognuno ha una fila di sei buche e un granaio (la tua fila è in basso col granaio a destra; in verticale è a destra col granaio in alto). Scegli una tua buca non vuota: prendi tutti i semi e seminali uno per buca in senso antiorario, anche nel tuo granaio ma mai in quello avversario
- **Gioca ancora:** se l'ultimo seme cade nel tuo granaio, tocca di nuovo a te
- **Cattura:** se l'ultimo seme cade in una tua buca vuota e la buca di fronte ha dei semi, li prendi tutti, insieme al tuo, e vanno nel granaio
- **Fine:** quando una delle due file resta vuota, i semi rimasti vanno al granaio di chi li ha nella sua fila. Vince chi ha più semi nel granaio (sono 48 in tutto)
- **Il computer:** a Facile guarda solo la mossa che ha davanti, a Normale pensa qualche mossa avanti, a Difficile molte mosse avanti
- **In due:** Rossi contro Blu sulla stessa tavola (senza record)
- **Punti:** 20 per ogni seme nel granaio; se vinci 1.000, più 30 per ogni seme di scarto. Record separati per ogni difficoltà
- **Imprese:** *Tre di fila* (l'ultimo seme nel granaio tre volte nello stesso turno), *Gran bottino* (cattura almeno 10 semi in una volta), *Maestro dei semi* (vinci a Difficile)
- **Comandi:** tocca o clicca una buca della tua fila · tasti `1`–`6` · `P` pausa

Per giocare apri `games/mancala/index.html` nel browser.

## Scacchi

La partita a scacchi su una scacchiera di legno, con i pezzi disegnati dal gioco.

- **Le regole:** tutte quelle degli scacchi: arrocco corto e lungo, presa en passant, promozione (il pedone che arriva in fondo diventa sempre donna), scacco, scacco matto e patta per stallo, per la stessa posizione ripetuta tre volte, per le 50 mosse senza prese né mosse di pedone e quando non resta materiale per dare matto
- **Come si gioca:** tocca un tuo pezzo: le case dove può andare si illuminano (un puntino, o un cerchio se c'è da prendere); poi tocca la casa. L'ultima mossa resta evidenziata, il re sotto scacco si colora di rosso; a lato i pezzi catturati e l'elenco delle mosse
- **Il computer:** tu hai il bianco. A Facile guarda una mossa sola e sbaglia spesso; a Normale pensa a tre mosse e alle prese che seguono; a Difficile pensa quattro o cinque mosse avanti (fino a un secondo e mezzo per mossa)
- **In due:** bianco contro nero sulla stessa scacchiera (senza record)
- **Punti:** vittoria 2.000, più 15 per ogni mossa sotto le 80; patta 600; e se non vinci 5 punti per ogni punto di materiale catturato (pedone 1, cavallo e alfiere 3, torre 5, donna 9). Record separati per ogni difficoltà
- **Imprese:** *Matto lampo* (vinci in 25 mosse o meno), *Promozione* (porta un pedone in fondo), *Gran maestro* (vinci a Difficile)
- **Comandi:** tocca o clicca il pezzo e poi la casa · `P` pausa

Per giocare apri `games/scacchi/index.html` nel browser.

## Tavola Reale

Il backgammon contro il computer, su una tavola di legno con il panno verde e le punte rosse e crema (in verticale la tavola è girata di un quarto).

- **Come si gioca:** tu hai le 15 pedine bianche e vai dalla punta 24 verso la 1; il computer ha le rosse e va al contrario. Tocca TIRA, poi una tua pedina e una delle punte che si illuminano in verde: la pedina avanza del numero di un dado. Con due dadi uguali si muove quattro volte. Bisogna usare tutti i dadi che si possono usare (e se se ne può usare uno solo, il più alto); «Annulla» rimette le pedine come all'inizio del turno
- **Colpire:** non ci si può fermare su una punta con due o più pedine avversarie; se ce n'è una sola la si colpisce e va sulla barra, in mezzo alla tavola, e deve rientrare nella casa avversaria prima che il suo giocatore possa muovere altro
- **Uscire:** quando tutte le tue pedine sono nella tua casa (punte da 1 a 6) puoi farle uscire toccando il vassoio a destra. Vince chi le fa uscire tutte per primo; se l'altro non ne ha fatta uscire nessuna è un gammon (vale doppio), se ha ancora una pedina sulla barra o nella casa del vincitore è un backgammon (triplo)
- **Il computer:** prova tutti i modi di giocare i dadi; a Facile muove spesso a caso, a Normale costruisce punti e corre verso casa, a Difficile conta anche quanti tiri possono colpire ogni sua pedina scoperta
- **Punti:** vittoria 1.000 (2.000 col gammon, 3.000 col backgammon) più 3 per ogni punto che resta da percorrere al computer; se perdi, 50 per ogni pedina uscita. Record separati per ogni difficoltà
- **Imprese:** *Gammon* (vinci prima che il computer faccia uscire una pedina), *Tre sulla barra* (colpisci tre pedine in una partita), *Re della tavola* (vinci a Difficile)
- **Comandi:** tocca o clicca · `Spazio` tira · `U` annulla · `P` pausa

Per giocare apri `games/tavola-reale/index.html` nel browser.

## Raddoppia

Il rompicapo delle tessere che raddoppiano.

- **Come si gioca:** scorri il dito (o usa le frecce) e tutte le tessere scivolano insieme fino in fondo in quella direzione; due tessere con lo stesso numero che si scontrano diventano una sola, del doppio. A ogni mossa compare una tessera nuova da 2 (a volte da 4). La partita finisce quando la griglia è piena e non si può più unire niente
- **Difficoltà:** Facile griglia 5×5; Normale 4×4, il classico; Difficile 4×4 e ogni 22 mosse cade un sasso su una casella vuota, che blocca le tessere per 14 mosse (il numero sul sasso dice quante ne mancano)
- **Punti:** il valore di ogni tessera nuova creata unendone due. Record separati per ogni difficoltà
- **Imprese:** *Mille e ventiquattro* (una tessera da 1024), *Duemilaquarantotto* (una da 2048), *Più duro del sasso* (una da 512 a Difficile)
- **Comandi:** scorri il dito o trascina col mouse · frecce o `W` `A` `S` `D` · `P` pausa

Per giocare apri `games/raddoppia/index.html` nel browser.

## Filetto

Il gioco del mulino (detto anche filetto o tavola mulino), con nove pedine bianche e nove nere su una tavola di legno con tre quadrati uno dentro l'altro e 24 punti.

- **Prima fase:** a turno si mette una pedina su un punto libero, finché non le avete messe tutte e nove
- **Seconda fase:** a turno si sposta una propria pedina lungo una linea su un punto vicino libero. Quando a un giocatore restano solo tre pedine, quelle possono volare su qualunque punto libero
- **Filetto:** chi mette tre pedine in fila sulla stessa linea toglie una pedina all'avversario, a scelta tra quelle che non sono in un filetto (se lo sono tutte, una qualunque). Vince chi lascia l'avversario con due pedine o senza mosse; dopo 200 mosse è patta
- **Il computer:** a Facile guarda solo la mossa che ha davanti, a Normale pensa a tre mosse, a Difficile a cinque
- **In due:** Bianco contro Nero sulla stessa tavola (senza record)
- **Punti:** vittoria 1.500, più 100 per ogni tua pedina rimasta e 5 per ogni mossa sotto le 120; se non vinci, 60 per ogni pedina che hai tolto (più 500 per la patta). Record separati per ogni difficoltà
- **Imprese:** *Mugnaio* (cinque filetti in una partita), *Quasi intatto* (vinci con almeno sette pedine), *Maestro del mulino* (vinci a Difficile)
- **Comandi:** tocca o clicca i punti: per spostare, prima la pedina e poi il punto · `P` pausa

Per giocare apri `games/filetto/index.html` nel browser.

## Torre di Hanoi

Il rompicapo dei dischi sui tre pali, con dischi di legno colorato.

- **Come si gioca:** sposta tutta la pila dal palo di partenza (a sinistra) a quello d'arrivo (a destra), un disco alla volta, senza mai mettere un disco più grande sopra uno più piccolo. Tocca un palo per alzare il disco in cima, poi un altro palo per posarlo (se la mossa non è permessa, la tavola trema). Il numero minimo di mosse per n dischi è 2 alla n meno 1: 7 per tre dischi, 255 per otto
- **Difficoltà:** Facile tre torri da 3, 4 e 5 dischi e 3 suggerimenti; Normale da 4, 5 e 6 dischi e un suggerimento; Difficile quattro torri da 5 a 8 dischi, senza suggerimenti
- **Aiuto:** la lampadina disegna una freccia con la mossa migliore dalla posizione in cui sei (anche se hai sbagliato strada)
- **Punti:** per ogni torre 500, più 500 meno 25 per ogni mossa oltre il minimo, più 5 per ogni secondo sotto il tempo di riferimento (un secondo e mezzo per mossa minima). Record separati per ogni difficoltà
- **Imprese:** *Mossa giusta* (una torre di almeno 5 dischi nel minimo di mosse), *Otto piani* (la torre da 8 dischi), *Mani veloci* (la torre da 6 dischi in meno di un minuto)
- **Comandi:** tocca o clicca i pali · tasti `1` `2` `3` · `H` aiuto · `P` pausa

Per giocare apri `games/torre-di-hanoi/index.html` nel browser.

## Solitario dei Pioli

Il solitario delle biglie su una tavola rotonda di legno.

- **Come si gioca:** la tavola è piena di biglie tranne una buca. Tocca una biglia (si illuminano quelle che possono muovere) e poi la buca verde: la biglia salta sopra una vicina, in linea retta, fino alla buca vuota subito dopo, e quella saltata viene tolta. La partita finisce quando non ci sono più salti, oppure quando tocchi «Mi fermo qui»; «Annulla» torna indietro di un salto
- **Le tavole:** Facile il triangolo da 15 buche (si salta in sei direzioni, la buca vuota è in cima); Normale la croce inglese da 33 (la buca vuota è al centro, e il traguardo perfetto è finire con l'ultima biglia proprio lì); Difficile la tavola europea da 37, che dal centro non si può vuotare fino a una biglia, e per questo comincia con la buca vuota sul braccio sinistro
- **Punti:** 50 per ogni biglia tolta; 1.000 in più se ne resta una sola, e altri 500 se è nella buca al centro; ogni salto annullato costa 20. Record separati per ogni difficoltà
- **Imprese:** *Uno solo* (lascia una biglia sola), *Nel mezzo* (la croce inglese finita al centro), *Tavola europea* (al massimo tre biglie sulla tavola europea)
- **Comandi:** tocca o clicca la biglia e poi la buca · `U` o `Ctrl+Z` annulla · `P` pausa

Per giocare apri `games/solitario-dei-pioli/index.html` nel browser.

## Gioco dell'Oca

Il gioco dell'oca, con una variante che aggiunge una scelta: a ogni turno decidi se tirare un dado o due.

- **Il tabellone:** una spirale di 63 caselle che parte dall'angolo in basso a sinistra e si chiude al centro, nel giardino dell'oca. Giochi col rosso contro Blu, Verde e Giallo
- **Le caselle:** sulle oche (5, 9, 14, 18, 23, 27, 32, 36, 41, 45, 50, 54, 59) si avanza ancora degli stessi passi; il ponte (6) porta alla 12; la locanda (19) ferma un turno; il pozzo (31) e la prigione (52) tengono fermi finché un altro giocatore non ci arriva e prende il tuo posto; il labirinto (42) riporta alla 39; lo scheletro (58) rimanda alla casella 1. Al primo tiro con due dadi, 6 e 3 porta alla 26 e 4 e 5 alla 53
- **L'arrivo:** alla 63 si arriva solo col numero esatto: i passi in più si fanno all'indietro
- **Un dado o due:** con due dadi si corre di più, con uno si controlla meglio dove si cade; vicino alle caselle pericolose e alla fine conviene spesso uno solo. Gli avversari a Facile scelgono a caso, a Normale spesso bene, a Difficile calcolano sempre il tiro migliore
- **Punti:** primo 2.000, secondo 1.000, terzo 500, ultimo 200; se arrivi alla 63, 20 in più per ogni turno sotto i 40, altrimenti 3 per ogni casella raggiunta. La partita finisce quando arrivi tu o quando sono arrivati gli altri tre. Record separati per ogni difficoltà
- **Imprese:** *Stormo d'oche* (cinque oche in una partita), *Scampato* (vinci dopo essere finito nel pozzo o in prigione), *Re dell'oca* (primo a Difficile)
- **Comandi:** tocca o clicca UN DADO o DUE DADI · tasti `1` e `2` · `P` pausa

Per giocare apri `games/gioco-dell-oca/index.html` nel browser.

## Super Tris

Il tris al quadrato: nove tris piccoli disposti come le caselle di un tris grande, su una lavagna con i segni al neon.

- **Come si gioca:** tu hai le X e cominci. Fai tris in un quadrato piccolo per conquistarlo (compare una X grande); conquista tre quadrati in fila sulla griglia grande per vincere. Un quadrato pieno senza tris non è di nessuno
- **La regola che cambia tutto:** la casella dove giochi dentro un quadrato piccolo decide il quadrato dove dovrà giocare l'avversario (se giochi nell'angolo in alto a destra, lui deve giocare nel quadrato in alto a destra). Se quel quadrato è già conquistato o pieno, l'avversario può giocare dove vuole. Il quadrato dove si deve giocare è illuminato
- **Il computer:** prima di ogni mossa gioca a caso tante partite nella testa e sceglie la mossa che vince più spesso (ricerca ad albero Monte Carlo): poche a Facile, centinaia a Normale, migliaia a Difficile
- **In due:** X contro O sulla stessa lavagna (senza record)
- **Punti:** vittoria 1.500, più 100 per ogni tris piccolo conquistato e 15 per ogni tua mossa sotto le 40; patta 500 più 60 per tris piccolo; sconfitta 80 per tris piccolo. Record separati per ogni difficoltà
- **Imprese:** *Cinque quadrati* (vinci con almeno cinque tris piccoli), *Partita lampo* (vinci in 20 mosse o meno), *Gran tris* (vinci a Difficile)
- **Comandi:** tocca o clicca una casella · `P` pausa

Per giocare apri `games/super-tris/index.html` nel browser.

## Puzzle a Incastro

Il puzzle classico, su un tavolo di legno. Il quadro è dipinto dal gioco ogni volta, con piccole variazioni, scegliendo tra quattro soggetti: un tramonto sul mare con la barca a vela, un paese in collina, le mongolfiere sulla valle e un mulino tra i fiori. Poi viene tagliato in tessere con gli incastri, tutte diverse.

- **Come si gioca:** le tessere sono sparse ai lati della cornice (sotto, in verticale). Trascinale al loro posto: quando una tessera è vicina al posto giusto si incastra da sola e non si muove più. Tieni premuto «Guarda» per vedere il quadro intero
- **Difficoltà:** Facile 12 tessere, con il quadro chiaro sotto la cornice; Normale 24 tessere, con il quadro appena visibile; Difficile 48 tessere e la cornice vuota
- **Punti:** 25 per ogni tessera, più 4 per ogni secondo sotto il tempo di riferimento, che è di 8 secondi a tessera. Record separati per ogni difficoltà
- **Imprese:** *Mani di fata* (almeno 24 tessere in meno di due minuti), *Quarantotto* (il puzzle da 48), *Prima la cornice* (tutte le tessere del bordo prima di quelle in mezzo)
- **Comandi:** trascina col dito o col mouse · tieni premuto «Guarda» o il tasto `G` · `P` pausa

Per giocare apri `games/puzzle-a-incastro/index.html` nel browser.

## Spegni le Luci

Il rompicapo delle luci da spegnere, con le lanterne di carta di una piazza di paese.

- **Come si gioca:** toccare una lanterna cambia lei e le quattro vicine (sopra, sotto, a destra, a sinistra): le accese si spengono e le spente si accendono. Spegnile tutte. Toccare due volte la stessa lanterna non serve: si annulla, e l'ordine dei tocchi non conta
- **Le piazze:** sei per partita, sempre più difficili. Il gioco calcola il numero minimo di tocchi (risolvendo il sistema di equazioni della griglia) e lo mostra; «Ricomincia» rimette la piazza com'era
- **Difficoltà:** Facile griglia 4×4 e 3 suggerimenti; Normale 5×5 e un suggerimento; Difficile 6×6 senza suggerimenti. Il suggerimento cerchia una lanterna da toccare
- **Punti:** per ogni piazza 500 se usi il minimo di tocchi (40 in meno per ogni tocco in più, almeno 100), più 3 per ogni secondo sotto il minuto. Record separati per ogni difficoltà
- **Imprese:** *Mano ferma* (tutte e sei le piazze col minimo), *Lampionaio* (una piazza da almeno 6 tocchi in meno di 15 secondi), *Notte fonda* (tutte le piazze a Difficile)
- **Comandi:** tocca o clicca le lanterne · `H` aiuto · `R` ricomincia · `P` pausa

Per giocare apri `games/spegni-le-luci/index.html` nel browser.

## Cinque in Fila

Il gioco delle cinque pietre in fila su una tavola di legno di 15×15 incroci, con pietre nere e bianche.

- **Come si gioca:** tu hai il nero e muovi per primo. A turno si mette una pietra su un incrocio libero; chi ne allinea per primo cinque (o più) di fila, in orizzontale, in verticale o in diagonale, vince. Una pietra posata non si sposta più. Quando il computer arriva a quattro in fila compare un avviso
- **Col dito:** il primo tocco mostra la pietra in trasparenza, un secondo tocco sullo stesso incrocio la posa (così non si sbaglia incrocio); col mouse basta un clic
- **Il computer:** valuta ogni incrocio vicino alle pietre secondo le file che crea e quelle che ferma. A Facile pensa quasi solo ad attaccare; a Normale para anche le tue minacce; a Difficile guarda anche alcune mosse avanti
- **In due:** nero contro bianco sulla stessa tavola (senza record)
- **Punti:** vittoria 1.500, più 20 per ogni mossa sotto le 60; se perdi, 60 per la tua fila più lunga e 5 per ogni mossa. Record separati per ogni difficoltà
- **Imprese:** *Cinque veloce* (vinci in 12 mosse o meno), *Sempre un passo avanti* (vinci senza che il computer arrivi mai a quattro in fila), *Maestro delle pietre* (vinci a Difficile)
- **Comandi:** tocca o clicca un incrocio · `P` pausa

Per giocare apri `games/cinque-in-fila/index.html` nel browser.

## Solitario Piramide

Il solitario della piramide, con un mazzo francese da 52 carte sul panno verde.

- **Come si gioca:** 28 carte formano una piramide di sette file; le altre 24 sono nel mazzo. Togli due carte che sommate fanno 13 (asso 1, numeri al loro valore, fante 11, donna 12); il re vale 13 e se ne va da solo. Si possono usare solo le carte libere, cioè non coperte da due carte della fila sotto (quelle coperte sono più scure), e la carta in cima agli scarti. Tocca il mazzo per girare una carta sugli scarti; quando il mazzo finisce, si può rigirare gli scarti se restano giri
- **Partita:** tre piramidi. Una piramide finisce quando la sgombri o quando non ci sono più coppie né carte da girare
- **Difficoltà:** sono i giri del mazzo: tre a Facile, due a Normale, uno solo a Difficile
- **Punti:** 10 per ogni carta tolta; 500 per ogni piramide sgombrata, più 20 per ogni carta rimasta nel mazzo. Record separati per ogni difficoltà
- **Imprese:** *Piramide sgombrata* (tutte e 28 le carte di una piramide), *Tre su tre* (tutte e tre le piramidi), *Faraone* (una piramide a Difficile)
- **Comandi:** tocca o clicca due carte, o un re · tocca il mazzo o premi `Spazio` per girare · `P` pausa

Per giocare apri `games/solitario-piramide/index.html` nel browser.

## Pioggia di Parole

Un gioco di dattilografia: sul paese piovono parole e le fermi scrivendole.

- **Come si gioca:** le parole scendono dentro grosse gocce. Scrivi la prima lettera di una parola per sceglierla (ogni goccia in aria comincia con una lettera diversa), poi completala: quando è scritta tutta, la goccia scoppia. Se una parola tocca i tetti perdi un ombrello; con cinque ombrelli persi la partita finisce. Ogni dieci parole si sale di livello e la pioggia diventa più veloce e più fitta
- **Difficoltà:** Facile parole corte e pioggia lenta; Normale parole di ogni lunghezza; Difficile parole lunghe e un acquazzone
- **Punti:** 10 per ogni lettera giusta e un premio per ogni parola (5 per lettera), moltiplicato per la serie di parole senza errori fino a ×5; una lettera sbagliata azzera la serie. Record separati per ogni difficoltà
- **Imprese:** *Dita d'oro* (25 parole di fila senza errori), *Diluvio* (livello 10), *Parolona* (una parola di almeno 11 lettere)
- **Comandi:** scrivi con la tastiera · `Backspace` lascia la parola scelta · `Esc` pausa · sul telefono c'è una tastiera nel gioco, con i tasti utili illuminati

Per giocare apri `games/pioggia-di-parole/index.html` nel browser.
