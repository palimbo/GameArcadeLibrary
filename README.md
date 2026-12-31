# Game Arcade Library

Raccolta di giochi arcade per il browser. Ogni gioco è un singolo file HTML senza dipendenze: basta aprirlo.

![La Sala Giochi: l'intestazione con trofei, ricerca e generi, e i primi cabinati](hall.png)

## 🕹️ Sala Giochi — `index.html`

Apri `index.html` nella cartella principale per la pagina di raccolta: mostra tutti i 522 giochi. In cima ci sono la ricerca e i generi, poi poche strisce (quelli da riprendere, i preferiti, le novità, la sfida del giorno, i bambini piccoli e dodici giochi mai provati, diversi ogni giorno) e infine l'elenco completo, 48 giochi alla volta. ▶ avvia subito un gioco; un tocco sulla copertina apre la sua scheda, con descrizione, comandi, trofei, imprese e i tuoi record per ogni difficoltà (Facile, Normale, Difficile); in ogni gioco il pulsante «← Sala Giochi» in alto a sinistra (visibile nei menu) riporta alla raccolta.

**Iniziali del record:** quando batti un record compare la schermata da sala giochi per inserire le tue tre iniziali (frecce ↑ ↓ per cambiare lettera, ← → per spostarti, oppure scrivile direttamente; su telefono i tasti ▲ ▼ e OK). Le iniziali vengono salvate insieme al record e compaiono nei menu del gioco e nella Sala Giochi. Il codice è condiviso da tutti i giochi in `shared/iniziali.js`.

**Menu di pausa:** in ogni gioco la pausa offre, oltre a «Continua», anche «Termina partita» (chiude la partita come un normale game over, quindi il punteggio viene conteggiato e, se è un nuovo record, ti chiede le iniziali) ed «Esci alla Sala Giochi» (termina la partita, fa inserire le iniziali se hai battuto un record e poi torna alla raccolta). Anche il pulsante «← Sala Giochi» premuto durante la pausa salva il record prima di uscire.

**Comandi touch: levetta o frecce:** in «⚙️ Opzioni» nella Sala Giochi e nel menu di pausa di ogni gioco con la levetta si sceglie se usare la levetta analogica o una croce di frecce. Con le frecce il tocco viene agganciato a una delle otto direzioni (le quattro principali hanno la zona più larga, così le diagonali si prendono solo di proposito) e spinto fino in fondo; la scelta vale per tutti i giochi e resta memorizzata. Funziona anche nei giochi con due levette (la sfida a due di *Pugni di Fuoco*, muovi e spara di *Assalto Robotico*).

**Trofei:** ogni gioco ha tre trofei a punteggio: 🥉 **Bronzo** (la soglia in qualsiasi difficoltà), 🥈 **Argento** (a Normale o Difficile) e 🥇 **Oro** (a Difficile); nei giochi a tempo (*Corsa al Tramonto*, *Crystal Wars*) conta finire entro un certo tempo. I trofei si calcolano dai record salvati, quindi quelli già fatti si sbloccano da soli; quando un record nuovo ne conquista uno compare un avviso in alto. Le soglie sono nella schermata iniziale, in pausa e a fine partita di ogni gioco; in Sala Giochi i trofei di un gioco sono nella sua scheda, quelli presi si vedono anche sotto la copertina, in cima c'è il totale (su 1566) con il numero di giochi giocati e il filtro **Già giocati** mostra solo i giochi con almeno un record. Le soglie vengono dalle partite di prova di un bot per circa un terzo dei giochi e sono stimate sulle regole di punteggio per gli altri (`shared/trofei.js`).

**Imprese:** i traguardi della sala sono pensati in tre livelli. Il **livello 1** sono i trofei di punteggio qui sopra, per tutti i giochi. Il **livello 2** (traguardi di progresso come «arriva al livello 5») abbiamo scelto di non farlo: lo coprono già in parte i trofei e, dove conta, le imprese. Il **livello 3** sono le **imprese** 🏅: due o tre prodezze caratteristiche di ogni gioco, come atterrare sulla piazzola più piccola in *Soccorso Lunare* o seppellire il capo rosso in *Trappola Aliena*. Le imprese di un gioco sono elencate nella sua schermata iniziale, in pausa e a fine partita (tocca un nome per leggere cosa chiede); quando ne fai una compare un avviso azzurro in alto. In Sala Giochi la scheda di ogni gioco mostra le sue (🏅 1/3 imprese) e in cima c'è il totale. Si aggiungono a gruppi di giochi: per ora ci sono le 1141 imprese di 365 giochi (i 50 da *Re della Giungla* a *Bocce*, più *Corridoi di Ferro*, *Solitario*, *Campo Minato*, *Reversi*, *Pecore Testarde*, *Sudoku*, *Disegni Nascosti*, *Kakuro*, *Ponti*, *Tende e Alberi*, *Crucipuzzle*, *Cinque Lettere*, *Bolla su Bolla*, *Salva Mariky!*, *Strada di Ruggine*, *Lumi sul Palco*, *Teschi & Fiocchi*, *Pizzeria Svelta*, *Capostazione*, *Fili di Luce*, *Lancio Libero*, *Dama*, *Buca Golosa*, *Boscaiolo*, *Dal Dischetto*, *Riccio Goloso*, *Mongolfiera*, *Carte Gemelle*, *Il Coro degli Animali*, *Palleggi*, *Quindici*, *Quattro in Fila*, *Ape Ronzina*, *Punti e Quadratini*, *Cassaforte*, *Battaglia Navale*, *Curling*, *Poker di Dadi*, *Occhio Attento*, *Limonata Fresca*, *Mancala*, *Scacchi*, *Tavola Reale*, *Raddoppia*, *Filetto*, *Torre di Hanoi*, *Solitario dei Pioli*, *Gioco dell'Oca*, *Super Tris*, *Puzzle a Incastro*, *Spegni le Luci*, *Cinque in Fila*, *Solitario Piramide*, *Pioggia di Parole*, *Formazione in Volo*, *Domino*, *Labirinto di Legno*, *Sette e Mezzo*, *Giocoliere in Piazza*, *Ingorgo*, *Regata*, *Tiro ai Barattoli*, *Biliardino*, *Perle degli Abissi*, *Pista delle Macchinine*, *Notte dei Fuochi*, *Il Ragno Tessitore*, *Lampadine*, *Scacciaspiriti*, *Tombola*, *Gara di Tuffi*, *Onda Perfetta*, *Tiro alla Fune*, *Tangram*, *Esagoni*, *Specchi e Raggi*, *Matassa Ingarbugliata*, *Orto di Nonna*, *Biglie in Cortile*, *Filo di Lana*, *Sopra e Sotto*, *Vigile Urbano*, *Domatore di Pulci*, *Ancora Io*, *Eco di Pipistrello*, *Funambolo*, *Caso Chiuso*, *Sabbia Magica*, *Fionda Cosmica*, *Teatro d'Ombre*, *Tavolozza Matta*, *Mongolfiere al Vento*, *Aggancio Orbitale*, *Lucciole nel Bosco*, *Ingranaggi*, *Calamita Matta*, *Pendolo Matto*, *Rabdomante*, *Uomo Cannone*, *Telegrafista*, *Il Boomerang*, *Torta a Piani*, *Gatto Ladro*, *Gara di Nuoto*, *Tratto Unico*, *Trottole in Arena*, *La Moneta Falsa*, *Aquilone nel Vento*, *Slittino sul Ghiaccio*, *Sillabe in Disordine*, *Pesce Vorace*, *Carillon*, *Origami*, *Il Vasaio*, *Il Traghettatore*, *Il Sarto*, *Argine di Lava*, *La Funivia*, *Il Centralinista*, *Radici Assetate*, *Il Guardiano del Faro*, *Safari Fotografico*, *Radio Notturna*, *Bussola e Nebbia*, *Il Topiario*, *Il Giro dell'Ape*, *Il Tosaerba*, *Fuoco nel Bosco*, *Sushi Girevole*, *Autoscontri*, *Discesa in Canoa*, *La Ruspa*, *Bassa Marea*, *Frittelle in Pila*, *Il Fabbro*, *Pattinaggio Artistico*, *La Maratona*, *Costellazioni*, *La Diga*, *Cordata sul Ghiacciaio*, *Pozioni a Misura*, *Trattore in Retromarcia*, *Sassolini Zen*, *Il Camaleonte*, *Il Soffiatore di Vetro*, *L'Astrofotografo*, *Piatti Roteanti*, *Il Recinto*, *Il Mercante di Spezie*, *L'Ascensorista*, *Maggiore o Minore*, *Vampiro all'Ombra*, *Muri di Siepe*, *Il Tesoro di Barbaverde*, *Il Collo del Brontosauro*, *Gnomi alla Carica*, *Regni in Guerra*, *Gabbie di Numeri*, *Sonar nel Buio*, *Direttore d'Orchestra*, *Rubamazzo*, *Stendi il Bucato*, *L'Isola dei Gatti*, *Abisso di Cenere*, *Frecce e Rune*, *Il Mazzo del Viandante*, *La Ruota dei Saperi*, *Sfide a Due*, *Il Fuoco di Valfonda*, *Trattoria di Corsa*, *Il Mio Cucciolo*, *La Compagnia del Crepuscolo*, *Il Borgo in Collina*, *Quadri a Colori*, *Panchina d'Oro*, *Delitto a Villa Glicine*, *La Stanza Chiusa*, *Bottega del Mosaico*, *Il Compositore*, *Il Guardiano Notturno*, *Tabelline in Volo*, *La Casa sulla Collina*, *L'Italia a Pezzi*, *Il Paroliere del Borgo*, *Il Giardino Zen*, *Dama Cinese*, *Bolle e Pinne*, *Catena di Parole*, *Go: Pietre e Territori*, *Oltre la Nebulosa*, *Approdo su Vesper*, *Il Treno di Mezzanotte*, *Messaggi Cifrati*, *Il Faro di Notte*, *Il Ladro di Quadri*, *Il Pasticcere*, *Ore e Minuti*, *Bandiere al Vento*, *Il Vetraio*, *Puzzle di Nuvole*, *L'Anagramma del Postino*, *Rime Baciate*, *Corsa delle Pedine*, *Dita Veloci*, *Nove Buche*, *Rimbalzello sul Lago*, *Morra a Carte*, *Il Tranviere*, *I Versi della Fattoria*, *Il Fornaio del Borgo*, *Il Frantoio*, *Polpo Ventosa*, *Il Cruciverba*, *Lettere dal Faro*, *Svita e Smonta*, *L'Apicoltore*, *Il Quiz dei Proverbi*, *Che Campanile È?*, *Il Teatrino dei Burattini*, *La Soffitta della Zia*, *Impronte nella Neve*, *Il Campanaro Matto*, *La Banda del Paese*, *Cucù*, *L'Organetto di Barberia*, *Rodeo dei Carrelli*, *Braccio di Ferro*, *Tressette*, *Battaglia di Cuscini*, *Pizze a Fette*, *Note sul Pentagramma*, *Lanterne sul Fiume*, *Il Secchiello delle Forme*, *Fumetto in Quattro Vignette*, *Colora la Fattoria*, *Il Fantasma Timido*, *Via la Tovaglia!*, *L'Identikit*, *La Corriera delle Sei*, *Il Falsario*, *Etciù, Zenzero!*, *Il Rigattiere*, *Pronto, Radio Paese*, *Il Formicaio*, *Il Diario Strappato*, *La Palla di Zia Berta*, *Il Cinema di Carta*, *Il Telaio*, *Burraco*, *Il Dentista dei Draghi*, *Chiudi la Scatola*, *La Bottega delle Maschere*, *Scopone Scientifico*, *La Bilancia dell'Erborista*, *Il Divano non Passa*, *Il Resto Giusto*, *Parole in Valigia*, *I Pianeti in Cortile*, *Il Gomitolo*, *La Baita al Buio*, *Il Metro del Falegname*, *Leve e Carrucole*, *Il Viaggio di un Boccone*, *Chiudi Quella Valigia!*, *Lo Scalpellino di Roma*, *Il Capotreno dei Verbi*, *Biscotti col Bungee*, *La Virgola del Re*, *Il Film al Rovescio*, *La Corda la Giri Tu*, *Posta Pneumatica*, *Lo Scavo*, *Coda di Mucca*, *Il Piastrellista*, *Lo Spazzaneve*, *Il Gran Crollo*, *Lo Stagno in Equilibrio*, *L'Assemblea di Condominio*, *La Linea del Tempo*, *La Casa di Cent'Anni*, *Il Gatto in Grembo*, *L'Arena d'Estate*, *A Occhio e Croce*, *La Pensione Miramare*, *Lecca Prima che Coli*, *Vero, Falso o Quasi*, *L'Ufficio Oggetti Smarriti*, *L'Idrante Imbizzarrito*, *Il Cane del Capitano*, *Il Giro dei Piatti*, *Tutti a Letto al Grand Hotel*, *La Meteorologa del Paese*, *La Goccia che Torna*, *Doccia Scozzese*, *I Piselli del Convento*, *L'Officina delle Parole*, *Tieni l'Ombrello!*, *La Chiave di Volta*, *Il Sismografo della Maestra*, *Balla sul Tronco*, *Il Trenino Conta*, *Il Bagnetto*, *Sottile, per Favore!*, *Pozzanghere!*, *Buonanotte, Bosco*, *Incarta e Rotola*, *Di Chi È la Coda?*, *I Calzini Spaiati*, *La Banda dei Barattoli*, *La Coperta è Corta*, *L'Interprete*, *Ruote Buffe*, *Che Faccia Fai?*, *Toc Toc, Sei Sveglio?* e *Prurito!*): i giochi nuovi nascono con le loro, tranne quelli del genere IA, che hanno solo i trofei. Come i record, restano salvate in questo browser (`shared/imprese.js`).

**Generi:** ogni gioco appartiene a una o più famiglie di generi (🚀 Sparatutto, 🪜 Piattaforme, 🎯 Azione e riflessi, 🌀 Labirinti, ⚽ Sport, 🧩 Rompicapo, 🏁 Corse e veicoli, 🏰 Strategia e difesa, 🥊 Picchiaduro, 🗝️ Avventura, 🎵 Ritmo e musica, 🤖 IA, ⏳ Idle e gestione, 🃏 Carte, 🧠 Quiz, 👥 Sfide a due, 📖 Storie): per esempio *Cripta degli Eroi* è avventura, sparatutto e labirinto. Le famiglie sono le etichette colorate nella scheda di ogni gioco. Sotto la ricerca una fila di pulsanti, con il numero di giochi di ciascuna famiglia, mostra solo quel genere (toccandolo di nuovo si torna a *Tutti i generi*); anche toccare un'etichetta nella scheda di un gioco mostra tutta quella famiglia. Un gioco con più famiglie compare in ognuna. La scelta resta memorizzata e si combina con *Già giocati* e *Preferiti*. Su telefono la fila scorre di lato.

**Tutti, Arcade, Telefonino:** la sala mostra tutti i giochi insieme; due pulsanti la restringono a 🕹️ *Arcade*, i cabinati classici, o a 📱 *Telefonino*, i giochi pensati per il telefono, da giocare a puntate, anche pochi minuti alla volta, con i progressi salvati nel browser. Ci sono *L'Isola dei Gatti*, un gioco idle in cui i gatti continuano a pescare anche quando non ci sei, *Abisso di Cenere*, un'avventura con bottino nelle cripte con l'eroe salvato, *Frecce e Rune*, un arciere che attraversa stanze di mostri scegliendo una runa a ogni livello, *Il Mazzo del Viandante*, un gioco di carte a mazzo da costruire lungo un sentiero verso il drago, *La Ruota dei Saperi*, un quiz di cultura generale con la ruota delle categorie, *Sfide a Due*, sei sfide lampo per due giocatori sullo stesso telefono (o contro il telefono), *Il Fuoco di Valfonda*, una storia illustrata a bivi con dadi, oggetti e sette finali, *Trattoria di Corsa*, la gestione a tempo di una trattoria, giorno dopo giorno, *Il Mio Cucciolo*, un animaletto virtuale che cresce con le tue cure, *La Compagnia del Crepuscolo*, tattica a turni con quattro eroi in dieci missioni, *Il Borgo in Collina*, un borgo da costruire a puntate fino al castello, *Quadri a Colori*, nonogrammi a colori in un album di diciotto quadri, e *Panchina d'Oro*, un gestionale di calcio con squadre inventate. La scheda scelta resta ricordata. *L'Isola dei Gatti* esiste anche come app da installare sul telefono (cartella `app/isola-dei-gatti/`, pubblicata con GitHub Pages su https://palimbo.github.io/GameArcadeLibrary/app/isola-dei-gatti/). Anche *Approdo su Vesper* si può installare come app (cartella `app/approdo-su-vesper/`, su https://palimbo.github.io/GameArcadeLibrary/app/approdo-su-vesper/): si rifà da sola dall'ultima versione del gioco a ogni modifica unita.

**Preferiti, recenti e gioco a caso:** la stella ☆ nella scheda di un gioco (o sulla copertina, col mouse) lo mette fra i preferiti, che hanno la loro striscia e si vedono da soli con il filtro **⭐ Preferiti**; «Riprendi» è la striscia degli ultimi dodici giochi aperti. «🎲 Scegli tu per me» apre un gioco a caso fra quelli mostrati in quel momento (scheda, genere, ricerca e filtro contano), evitando i più recenti.

**Sfida del giorno:** ogni giorno un gioco scelto dalla data. È riuscita quando migliori un tuo record, ne segni uno a una difficoltà nuova o fai un'impresa che ti mancava; i giorni di fila formano una serie. Il gioco si può cambiare una volta al giorno.

**Sfida della settimana:** ogni lunedì un genere, a turno, uguale per tutti. È riuscita quando tre giochi diversi di quel genere migliorano rispetto all'inizio della settimana, con un record o con un'impresa, e lascia il timbro del genere sulla tessera. Il genere si può cambiare una volta, prima di cominciare.

**Bacheca:** si apre dalla riga dei trofei in cima alla sala. Raccoglie i totali, «Ti manca poco» (per ogni gioco già provato il trofeo più vicino ai tuoi record, o l'ultima impresa che manca; i primi sono anche in una striscia all'ingresso), la tessera dei generi con i timbri, le ultime imprese e l'album di trofei e imprese, genere per genere. 👑 è un gioco con tutti i trofei e tutte le imprese. La scheda di ogni gioco dice che cosa chiede ciascun traguardo.

**Filtri:** «🎚️ Filtri», all'inizio della fila dei generi, sceglie i giochi in base al momento: quanto tempo c'è (3 minuti, 10 minuti, mezz'ora o più), con chi si gioca (2-6 anni, 8-10 anni), senza audio, con una mano sola sul telefono. Si sommano fra loro, con il genere e con «Scegli tu», e restano finché la pagina è aperta. La scheda di ogni gioco dice le stesse cose. Durata ed età sono stime indicative.

**Suono e movimento:** in «⚙️ Opzioni» si sceglie una volta per tutti i giochi il volume (silenzio, basso, medio, pieno), che si cambia anche dal menu di pausa, e «Meno movimento», che ferma lo schermo quando trema e calma le animazioni nei giochi che lo prevedono. Senza una scelta vale quella del dispositivo. Se un gioco ha un suo tasto dell'audio, continua a funzionare.

**Com'era?** Dopo almeno un minuto di gioco la sala chiede com'era: 👍 o 👎 e, se si vuole, una riga di commento. Lo chiede una volta sola per gioco, si spegne nelle Opzioni e ai bambini piccoli non lo chiede mai. Il pollice e la nota si cambiano anche dalla scheda del gioco; il pollice si vede sotto la copertina, e «Scegli tu» salta i giochi con 👎. «⚙️ Opzioni › I tuoi giudizi» li elenca e li copia come testo da incollare in un messaggio. Stanno solo nel browser, ognuno ha i suoi, ed entrano nella copia dei progressi.

**Chi gioca?** Con il pulsante «👤 Chi gioca?» ogni persona di casa (fino a otto) ha un nome, una faccia e le sue cose: record, trofei, imprese, preferiti, partite salvate, sfida del giorno. I progressi fatti prima restano a chi c'era già. Chi è segnato come «bambino piccolo» entra da una porta tutta sua: solo i giochi dai 2 ai 6 anni, in grande, e per uscire bisogna tenere premuto «Per i grandi». Serve a evitare le uscite per sbaglio, non è un controllo parentale. I giochi non sanno niente delle persone: le chiavi di chi gioca stanno al loro posto, quelle degli altri aspettano sotto `chi:<persona>:`, e cambiando persona si scambiano. Si spostano solo le chiavi che cominciano con `sala-` o con il prefisso di un gioco: per questo ogni chiave di un gioco nuovo deve cominciare con il suo prefisso. Finché un gioco è aperto in un'altra scheda non si può cambiare.

**Copia dei progressi:** record, imprese, preferiti e partite salvate stanno solo nel browser. «⚙️ Opzioni › Copia dei progressi» li salva in un file (o come testo) e li riprende su un altro dispositivo: fra due record resta il migliore, le imprese si sommano e le partite già presenti si sostituiscono solo se lo chiedi. Dentro ci sono tutte le persone di casa, e ognuna ritrova le sue cose in base al nome. Le prove di tutto questo sono in `tools/sala-test.mjs`.

**Cerca:** la casella in cima cerca in tutta la sala, qualunque scheda, genere o filtro sia scelto: nei nomi, nei generi e nelle descrizioni, dal risultato più vicino. Maiuscole e accenti non contano, «treni» trova anche «treno», e se una parola non esiste prova con quella più simile («telao» → «telaio») e lo dice. Durante la ricerca i generi mostrano quanti giochi trovati hanno, e restringono i risultati; svuotando la casella torna la scelta di prima. Con Invio si apre il primo gioco trovato, con Esc si svuota.

## Giochi

Ecco tutti i giochi, divisi per famiglia di genere (un gioco con più famiglie compare sotto la prima). Ogni nome porta alla cartella del gioco, dove la sua scheda spiega come si gioca, le difficoltà, i punti, le imprese e i comandi.

<!-- elenco-giochi: generato da tools/indice-giochi.mjs, non modificare a mano -->

### 🚀 Sparatutto (41)

| Gioco | Genere |
| --- | --- |
| [Assalto Robotico](games/assalto-robotico/) | Sparatutto a due levette |
| [Asso dei Cieli](games/asso-dei-cieli/) | Sparatutto a scorrimento |
| [Asteroidi](games/asteroidi/) | Sparatutto vettoriale |
| [Basi Stellari](games/basi-stellari/) | Sparatutto spaziale con radar |
| [Biplano Ribelle](games/biplano-ribelle/) | Sparatutto a scorrimento |
| [Caccia su Strada](games/caccia-su-strada/) | Inseguimento armato |
| [Campanelle Volanti](games/campanelle-volanti/) | Sparatutto buffo |
| [Capsule Galattiche](games/capsule-galattiche/) | Sparatutto a scorrimento con barra delle armi |
| [Carri di Latta](games/carri-di-latta/) | Carri armati nel labirinto |
| [Cittadella Stellare](games/cittadella-stellare/) | Sparatutto contro la fortezza |
| [Corridoi di Ferro](games/corridoi-di-ferro/) | Sparatutto in prima persona |
| [Cresta Lunare](games/cresta-lunare/) | Sparatutto con il razzo a stadi |
| [Difensore Stellare](games/difensore-stellare/) | Sparatutto a scorrimento |
| [Elisoccorso](games/elisoccorso/) | Salvataggio in elicottero |
| [Fenice Spaziale](games/fenice-spaziale/) | Sparatutto con lo scudo |
| [Fortezza Spaziale](games/fortezza-spaziale/) | Sparatutto isometrico |
| [Incursione](games/incursione/) | Sparatutto a scorrimento |
| [Invasori dallo Spazio](games/invasori-dallo-spazio/) | Sparatutto a formazione classico |
| [L'Ultima Orda](games/ultima-orda/) | Sopravvivenza alle orde |
| [Labirinto Elettrico](games/labirinto-elettrico/) | Sparatutto nel labirinto |
| [Ladri di Carburante](games/ladri-di-carburante/) | Difesa vettoriale |
| [Millepiedi](games/millepiedi/) | Sparatutto |
| [Mirino Stellare](games/mirino-stellare/) | Sparatutto aria-terra |
| [Oltre la Nebulosa](games/oltre-la-nebulosa/) | Sparatutto spaziale a scorrimento verticale |
| [Operazione Tuono](games/operazione-tuono/) | Spionaggio a due piani tra le porte |
| [Orizzonte di Fuoco](games/orizzonte-di-fuoco/) | Sparatutto in prospettiva |
| [Pattuglia Lunare](games/pattuglia-lunare/) | Corsa e spari a scorrimento |
| [Pilota del Tempo](games/pilota-del-tempo/) | Duelli aerei nel tempo |
| [Polvere e Pistole](games/polvere-e-pistole/) | Sparatutto western a scorrimento |
| [Raggio Traente](games/raggio-traente/) | Astronave a gravità |
| [Raid sul Fiume](games/raid-sul-fiume/) | Sparatutto sul fiume |
| [Sciame Galattico](games/sciame-galattico/) | Sparatutto a formazione |
| [Scoppia Palloni](games/scoppia-palloni/) | Sparatutto a palloni |
| [Sergente di Ferro](games/sergente-di-ferro/) | Sparatutto a piedi |
| [Soccorso Lunare](games/soccorso-lunare/) | Salvataggio spaziale |
| [Space Defender](games/space-defender/) | Sparatutto spaziale |
| [Spirale Galattica](games/spirale-galattica/) | Sparatutto circolare |
| [Stella Maligna](games/stella-maligna/) | Caccia nello spazio |
| [Volo Fantastico](games/volo-fantastico/) | Sparatutto in 3D |
| [Vortice](games/vortice/) | Sparatutto vettoriale a tunnel |
| [Zona di Battaglia](games/zona-di-battaglia/) | Carri armati in 3D vettoriale |

### 🪜 Piattaforme (26)

| Gioco | Genere |
| --- | --- |
| [Agente Segreto](games/agente-segreto/) | Azione e ascensori |
| [Avventure Fresche](games/avventure-fresche/) | Piattaforme in quattro mondi |
| [Bolle di Drago](games/bolle-di-drago/) | Piattaforme e bolle |
| [Capitan Miccia](games/capitan-miccia/) | Piattaforme a salti |
| [Cavaliere in Mutande](games/cavaliere-in-mutande/) | Piattaforme e mostri |
| [Clown del Circo](games/clown-del-circo/) | Acrobazie al circo |
| [Colpo da Sotto](games/colpo-da-sotto/) | Piattaforme: colpisci da sotto |
| [Cuori dal Cielo](games/cuori-dal-cielo/) | Pontili e scale |
| [Giostra Volante](games/giostra-volante/) | Duelli in volo |
| [Il Gomitolo](games/il-gomitolo/) | Piattaforme d'ingegno: il filo che usi lo togli a te stesso |
| [Il Viaggio di Pallino](games/il-viaggio-di-pallino/) | Corsa a ostacoli |
| [Isola della Frutta](games/isola-della-frutta/) | Corsa a piattaforme |
| [Mamma Canguro](games/mamma-canguro/) | Piattaforme e pugni |
| [Mastro Panino](games/mastro-panino/) | Piattaforme e scale |
| [Palle di Neve](games/palle-di-neve/) | Piattaforme a schermo fisso |
| [Panico Spaziale](games/panico-spaziale/) | Scava e intrappola |
| [Salta e Sperona](games/salta-e-sperona/) | Corsa a salti e spintoni |
| [Saltacubi](games/saltacubi/) | Piattaforme isometrico |
| [Salva Mariky!](games/salva-mariky/) | Platform a scorrimento |
| [Scalagrattacieli](games/scalagrattacieli/) | Arrampicata |
| [Scimmione](games/scimmione/) | Piattaforme |
| [Su per il Fagiolo](games/su-per-il-fagiolo/) | Salta sempre più in alto |
| [Torre dell'Arcobaleno](games/torre-arcobaleno/) | Piattaforme in verticale con arcobaleni |
| [Vetta Ghiacciata](games/vetta-ghiacciata/) | Arrampicata sul ghiaccio |
| [Villa dei Gatti](games/villa-dei-gatti/) | Piattaforme e trampolini |
| [Volpe Saltante](games/volpe-saltante/) | Piattaforme |

### 🎯 Azione e riflessi (97)

| Gioco | Genere |
| --- | --- |
| [Acchiappabombe](games/acchiappabombe/) | Acchiappa al volo |
| [Acrobati in Altalena](games/acrobati-in-altalena/) | Altalena e palloncini |
| [Affettafrutta](games/affettafrutta/) | Taglia la frutta al volo |
| [Aggancio Orbitale](games/aggancio-orbitale/) | Aggancia la stazione senza freni nello spazio |
| [Ape Ronzina](games/ape-ronzina/) | Vola tra gli steli del giardino |
| [Aquilone nel Vento](games/aquilone-nel-vento/) | Corri e lascia filo per portare l'aquilone sulle stelle |
| [Autoscontri](games/autoscontri/) | Spingi gli avversari fuori dalla pista |
| [Balla sul Tronco](games/balla-sul-tronco/) | Fai girare il tronco sotto i piedi dell'altro quando non guarda, e vagli dietro quando spinge lui |
| [Banca del West](games/banca-del-west/) | Riflessi nel Far West |
| [Bassa Marea](games/bassa-marea/) | Raccogli tesori sulla spiaggia tra un'onda e l'altra |
| [Biglia Pazza](games/biglia-pazza/) | Percorsi nel vuoto |
| [Biscotti col Bungee](games/biscotti-col-bungee/) | Tuffa i biscotti nel cappuccino con l'elastico, giù fino alla cintura |
| [Bolla Pulita](games/bolla-pulita/) | Cresci e schiaccia |
| [Boscaiolo](games/boscaiolo/) | Taglia il tronco, schiva i rami |
| [Buca Golosa](games/buca-golosa/) | Inghiotti la città e cresci |
| [Bussola e Nebbia](games/bussola-e-nebbia/) | Orienteering nella nebbia con mappa e bussola |
| [Calamita Matta](games/calamita-matta/) | Guida le palline d'acciaio con una calamita |
| [Capostazione](games/capostazione/) | Gira gli scambi, ogni treno alla sua stazione |
| [Cascata di Monete](games/cascata-di-monete/) | Spingi-monete |
| [Chiudi Quella Valigia!](games/chiudi-quella-valigia/) | Tira la cerniera di una valigia strapiena prima che parta il taxi |
| [Coda di Mucca](games/coda-di-mucca/) | Sei la coda: schiocca al momento giusto e scaccia le mosche |
| [Conquista](games/conquista/) | Territorio |
| [Corsa al Gelato](games/corsa-al-gelato/) | Battaglia di cibo |
| [Discesa in Canoa](games/discesa-in-canoa/) | Scendi il fiume con una pagaia a due pale |
| [Doccia Scozzese](games/doccia-scozzese/) | Gira la manopola adesso: l'acqua calda arriverà soltanto fra due secondi |
| [Domatore di Pulci](games/domatore-di-pulci/) | Salti a carica sotto il tendone del circo |
| [Etciù, Zenzero!](games/etciu-zenzero/) | Volo a rinculo di un elefantino raffreddato, uno starnuto alla volta |
| [Formazione in Volo](games/formazione-in-volo/) | Paracadutismo in formazione |
| [Frecce e Rune](games/frecce-e-rune/) | Arciere a stanze: muoviti per schivare, fermati per tirare |
| [Funambolo](games/funambolo/) | Equilibrio su un filo, con il vento |
| [Fuoco nel Bosco](games/fuoco-nel-bosco/) | Elicottero antincendio contro le fiamme |
| [Gatto Ladro](games/gatto-ladro/) | Svaligia il museo senza farti illuminare |
| [Gnomi alla Carica](games/gnomi-alla-carica/) | Corsa di una folla di gnomi tra cancelli e battaglie |
| [Guardiano dello Zoo](games/guardiano-dello-zoo/) | Corri e ripara il recinto |
| [Il Boomerang](games/il-boomerang/) | Lancia, curva e riprendi al volo |
| [Il Camaleonte](games/il-camaleonte/) | Prendi gli insetti e mimetizzati dal falco |
| [Il Centralinista](games/il-centralinista/) | Collega le chiamate con i cavi prima che riattacchino |
| [Il Collo del Brontosauro](games/il-collo-del-brontosauro/) | Allunga il collo per mangiare i frutti, schiva i pterodattili |
| [Il Dentista dei Draghi](games/dentista-dei-draghi/) | Pulizia dei denti a draghi che starnutiscono fuoco |
| [Il Gatto in Grembo](games/il-gatto-in-grembo/) | Allunga un braccio di gomma per tutta la stanza senza svegliare il gatto |
| [Il Giro dell'Ape](games/il-giro-dell-ape/) | Impollina i fiori e schiva le vespe |
| [Il Gran Crollo](games/il-gran-crollo/) | Disegna una fila di tessere in piedi e falla cadere fino al gong |
| [Il Guardiano del Faro](games/il-guardiano-del-faro/) | Il fascio guida le navi tra gli scogli |
| [Il Ladro di Salsicce](games/ladro-di-salsicce/) | Corsa a tre corsie |
| [Il Lanciatore di Coltelli](games/lanciatore-di-coltelli/) | Un tasto solo, al momento giusto |
| [Il Ragno Tessitore](games/ragno-tessitore/) | Dondola sui fili di seta, un tocco solo |
| [Il Sarto](games/il-sarto/) | Ritaglia la stoffa lungo il gesso |
| [Il Tosaerba](games/il-tosaerba/) | Taglia tutto il prato senza ripassare |
| [Il Vasaio](games/il-vasaio/) | Modella l'argilla sul tornio |
| [L'Astrofotografo](games/astrofotografo/) | Fotografa il cielo notturno col telescopio |
| [L'Idrante Imbizzarrito](games/idrante-imbizzarrito/) | Agguanta la manichetta impazzita e spegni i guai della piazza |
| [La Coperta è Corta](games/la-coperta-e-corta/) | Una coperta sola per tutto il lettone: spostala, girala e fa' dormire tutti fino all'alba |
| [La Corda la Giri Tu](games/la-corda-la-giri-tu/) | Gira la corda col dito e falla passare quando saltano tutti insieme |
| [La Funivia](games/la-funivia/) | Guida la cabina senza far dondolare nessuno |
| [La Palla di Zia Berta](games/la-palla-di-zia-berta/) | Demolizioni a pendolo con una gru, spingendo a tempo |
| [La Ruspa](games/la-ruspa/) | Scava la terra e riempi i camion |
| [Lancio Libero](games/lancio-libero/) | Caduta libera, paracadute e bersaglio |
| [Lecca Prima che Coli](games/lecca-prima-che-coli/) | Gira il cono e lecca le gocce prima che arrivino alla mano |
| [Lucciole nel Bosco](games/lucciole-nel-bosco/) | Guida lo sciame con la lanterna |
| [Martella la Talpa](games/martella-la-talpa/) | Acchiappa la talpa |
| [Mattoni e Bombe](games/mattoni-e-bombe/) | Battaglia a bombe |
| [Mongolfiere al Vento](games/mongolfiere-al-vento/) | Sali e scendi per cercare il vento giusto |
| [Monociclo Matto](games/monociclo-matto/) | Acchiappa e impila |
| [Pachinko della Fortuna](games/pachinko-della-fortuna/) | Pachinko |
| [Palazzo in Bilico](games/palazzo-in-bilico/) | Costruisci la torre con la gru |
| [Pendolo Matto](games/pendolo-matto/) | Dondola di gancio in gancio sopra la lava |
| [Pesce Vorace](games/pesce-vorace/) | Mangia i più piccoli, scappa dai più grossi |
| [Pianeta Svelato](games/pianeta-svelato/) | Territorio in stile Volfied |
| [Piatti Roteanti](games/piatti-roteanti/) | Tieni in rotazione i piatti sui pali |
| [Pinza Fortunata](games/pinza-fortunata/) | Macchina acchiappa-peluche |
| [Pioggia di Parole](games/pioggia-di-parole/) | Scrivi le parole prima che tocchino i tetti |
| [Pizzeria Svelta](games/pizzeria-svelta/) | Sforna pizze prima che i clienti si stufino |
| [Porcellina Arciera](games/porcellina-arciera/) | Tiro con l'arco |
| [Prurito!](games/prurito/) | Sei un prurito fra gente impettita: fatti grattare, scappa e fai volare le torte |
| [Radici Assetate](games/radici-assetate/) | Guida le radici fino alla falda |
| [Rana in Fuga](games/rana-in-fuga/) | Attraversamento |
| [Safari Fotografico](games/safari-fotografico/) | Insegui, inquadra e scatta nella savana |
| [Saloon](games/saloon/) | Barista frenetico |
| [Scacciaspiriti](games/scacciaspiriti/) | Disegna il sigillo, scaccia lo spiritello |
| [Sonar nel Buio](games/sonar-nel-buio/) | Esplora la grotta sommersa a colpi di sonar |
| [Sottile, per Favore!](games/sottile-per-favore/) | Il salame scende sempre: taglia presto per un velo, aspetta per una bistecca |
| [Spaccamattoni](games/spaccamattoni/) | Rompi-mattoni |
| [Stendi il Bucato](games/stendi-il-bucato/) | Stendi, fissa con le mollette e raccogli prima del vento |
| [Strada di Ruggine](games/strada-di-ruggine/) | Sopravvivi, costruisci, guida |
| [Sushi Girevole](games/sushi-girevole/) | Servi i piatti giusti dal nastro del sushi |
| [Tieni l'Ombrello!](games/tieni-l-ombrello/) | Tieni premuto per planare, lascia per tuffarti, riapri prima che l'ombrello si rovesci |
| [Tiro a Segno](games/tiro-a-segno/) | Tiro al bersaglio |
| [Tiro ai Barattoli](games/tiro-ai-barattoli/) | Il banco della fiera, con la fionda |
| [Torre di Controllo](games/torre-di-controllo/) | Fai atterrare gli aerei |
| [Torta a Piani](games/torta-a-piani/) | Impila i piani della torta nuziale |
| [Trattore in Retromarcia](games/trattore-in-retromarcia/) | Parcheggia il rimorchio in retromarcia |
| [Trottole in Arena](games/trottole-in-arena/) | Spingi le trottole fuori dalla scodella |
| [Tubi e Topi](games/tubi-e-topi/) | Idraulico contro topi |
| [Uomo Cannone](games/uomo-cannone/) | Sparato dal cannone del circo nella rete |
| [Vampiro all'Ombra](games/vampiro-all-ombra/) | Resta nell'ombra e arriva vivo al tramonto |
| [Via la Tovaglia!](games/via-la-tovaglia/) | Lo strappo secco della tovaglia sotto la tavola apparecchiata |
| [Vigile Urbano](games/vigile-urbano/) | Comanda i semafori di un incrocio |

### 🌀 Labirinti (14)

| Gioco | Genere |
| --- | --- |
| [Castelli di Cristallo](games/castelli-di-cristallo/) | Gemme isometriche |
| [Ciliegie e Mele](games/ciliegie-e-mele/) | Scava e schiaccia nel frutteto |
| [Coccinella](games/coccinella/) | Labirinto con cancelletti |
| [Labirinto di Legno](games/labirinto-di-legno/) | Inclina la tavola, evita i buchi |
| [Pennello Svelto](games/pennello-svelto/) | Dipingi la griglia |
| [Pinguino di Ghiaccio](games/pinguino/) | Labirinto di ghiaccio |
| [Rally delle Bandiere](games/rally-bandiere/) | Labirinto in auto |
| [Rocce e Diamanti](games/rocce-e-diamanti/) | Scava e raccogli |
| [Scavatore](games/scavatore/) | Scava e pompa |
| [Serpentone](games/serpentone/) | Serpente |
| [Sotterranei del Mago](games/sotterranei-del-mago/) | Caccia nel labirinto |
| [Tomba del Faraone](games/tomba-del-faraone/) | Labirinto a scorrimento |
| [Topo Goloso](games/topo-goloso/) | Labirinto |
| [Trappola Aliena](games/trappola-aliena/) | Scava e seppellisci |

### ⚽ Sport (39)

| Gioco | Genere |
| --- | --- |
| [Biglie in Cortile](games/biglie-in-cortile/) | Fionda di biglie nel cerchio col gesso |
| [Biliardino](games/biliardino/) | Il calcio balilla del bar |
| [Bocce](games/bocce/) | Bocce al bocciodromo |
| [Bowling Strike](games/bowling-strike/) | Bowling |
| [Braccio di Ferro](games/braccio-di-ferro/) | Un dito a testa: spingi a ritmo, reggi, strappa. In due sullo stesso telefono, o il torneo della sagra |
| [Calcetto Arcade](games/calcetto-arcade/) | Calcio a cinque |
| [Campioni d'Atletica](games/campioni-atletica/) | Gare a pulsanti |
| [Canestro Pazzo](games/canestro-pazzo/) | Tiri a canestro |
| [Colpo di Stecca](games/colpo-di-stecca/) | Biliardo a buche |
| [Coppa delle Nevi](games/coppa-delle-nevi/) | Sci: discesa, slalom e salto |
| [Curling](games/curling/) | Stone sul ghiaccio |
| [Dal Dischetto](games/dal-dischetto/) | Coppa ai calci di rigore |
| [Flipper](games/flipper/) | Flipper |
| [Freccette al Bar](games/freccette-al-bar/) | Freccette a 301 |
| [Fuoricampo](games/fuoricampo/) | Baseball in battuta |
| [Gara di Nuoto](games/gara-di-nuoto/) | Bracciate a ritmo, respiro e virate |
| [Gara di Pesca](games/gara-di-pesca/) | Pesca a chi tira su di più |
| [Gara di Tuffi](games/gara-di-tuffi/) | Tuffi dal trampolino e dalla piattaforma |
| [Green d'Oro](games/green-d-oro/) | Golf a nove buche |
| [Guerra dei Pinguini](games/guerra-dei-pinguini/) | Lancio di palle |
| [Hockey a Manopole](games/hockey-a-manopole/) | Hockey da tavolo |
| [Hockey da Tavolo](games/hockey-da-tavolo/) | Air hockey |
| [Il Galoppo d'Oro](games/galoppo-d-oro/) | Corse dei cavalli |
| [La Maratona](games/la-maratona/) | Gestisci lo sforzo e vinci la gara di 42 km |
| [Minigolf Pazzo](games/minigolf-pazzo/) | Minigolf |
| [Nove Buche](games/nove-buche/) | Il gioco della rana d'ottone nel cortile dell'osteria |
| [Onda Perfetta](games/onda-perfetta/) | Surf sulle onde, un tasto solo |
| [Pallavolo da Spiaggia](games/pallavolo-da-spiaggia/) | Beach volley uno contro uno |
| [Palleggi](games/palleggi/) | Tieni il pallone in aria |
| [Panchina d'Oro](games/panchina-d-oro/) | Gestionale di calcio: allena il Borgo Rosso stagione dopo stagione |
| [Ping Elettronico](games/ping-elettronico/) | Tennis elettronico |
| [Pugno da Record](games/pugno-da-record/) | Macchina del pugno |
| [Rampa Volante](games/rampa-volante/) | Skateboard sull'halfpipe |
| [Regata](games/regata/) | Vela tra le boe, col vento che gira |
| [Rimbalzello sul Lago](games/rimbalzello-sul-lago/) | Sassi piatti sul lago al tramonto, un tocco a ogni rimbalzo |
| [Rotola e Centra](games/rotola-e-centra/) | Skee-ball |
| [Set e Match](games/set-e-match/) | Tennis |
| [Tiro al Piattello](games/tiro-al-piattello/) | Tiro a volo |
| [Tiro alla Fune](games/tiro-alla-fune/) | La sagra del paese, a tempo di tiro |

### 🧩 Rompicapo (83)

| Gioco | Genere |
| --- | --- |
| [Ancora Io](games/ancora-io/) | Rompicapo a ricordi: aiuta te stesso |
| [Blocchi Cadenti](games/blocchi-cadenti/) | Puzzle |
| [Bolla su Bolla](games/bolla-su-bolla/) | Spara e fai scoppiare le bolle |
| [Briscola](games/briscola/) | Gioco di carte italiano |
| [Campo Minato](games/campo-minato/) | Scava, conta, segna le mine |
| [Carte Gemelle](games/carte-gemelle/) | Trova le coppie a memoria |
| [Caso Chiuso](games/caso-chiuso/) | Trova il colpevole fra i sospettati |
| [Cassaforte](games/cassaforte/) | Indovina la combinazione di gemme |
| [Casse in Cantina](games/casse-in-cantina/) | Spingi le casse sulle croci |
| [Cercatore d'Oro](games/cercatore-d-oro/) | Rompicapo d'azione |
| [Cinque Lettere](games/cinque-lettere/) | Indovina la parola |
| [Colonne di Gemme](games/colonne-di-gemme/) | Rompicapo di gemme |
| [Cordata sul Ghiacciaio](games/cordata-sul-ghiacciaio/) | Porta due alpinisti in vetta prima della valanga |
| [Costellazioni](games/costellazioni/) | Trova la costellazione nascosta nel cielo |
| [Crucipuzzle](games/crucipuzzle/) | Le parole nascoste |
| [Disegni Nascosti](games/disegni-nascosti/) | Annerisci la griglia con i numeri |
| [Dolci in Fila](games/dolci-in-fila/) | Scambia e allinea i dolci |
| [Fili di Luce](games/fili-di-luce/) | Collega i punti con fili al neon |
| [Filo di Lana](games/filo-di-lana/) | Un solo anello attorno ai numeri |
| [Fionda Cosmica](games/fionda-cosmica/) | Lancia la sonda e fatti curvare dalla gravità |
| [Formichine](games/formichine/) | Rompicapo alla Lemmings |
| [Frittelle in Pila](games/frittelle-in-pila/) | Riordina la pila girando con la spatola |
| [Fusione Cosmica](games/fusione-cosmica/) | Fai cadere e fondi i pianeti |
| [Gabbie di Numeri](games/gabbie-di-numeri/) | Riempi la griglia: somme, prodotti e differenze nelle gabbie |
| [Idraulico Lampo](games/idraulico-lampo/) | Rompicapo di tubi |
| [Il Divano non Passa](games/il-divano-non-passa/) | Trasloco a mano di mobili enormi su per pianerottoli strettissimi |
| [Il Film al Rovescio](games/il-film-al-rovescio/) | La scena è già finita: manda indietro la pellicola, un'azione alla volta, fino all'inizio |
| [Il Recinto](games/il-recinto/) | Traccia un unico recinto chiuso seguendo i numeri |
| [Il Soffiatore di Vetro](games/il-soffiatore-di-vetro/) | Modella il vetro caldo fino a fargli prendere la forma giusta |
| [Il Tesoro di Barbaverde](games/tesoro-di-barbaverde/) | Deduci dove scavare dagli indizi sulla mappa |
| [Il Topiario](games/il-topiario/) | Pota la siepe fino a ottenere la forma |
| [Incarta e Rotola](games/incarta-e-rotola/) | Rotola la scatola appiccicosa sui ritagli finché è incartata da tutti i lati |
| [Ingorgo](games/ingorgo/) | Libera l'uscita alla macchina rossa |
| [Ingranaggi](games/ingranaggi/) | Trova gli ingranaggi giusti per far girare la macchina |
| [Kakuro](games/kakuro/) | Le somme incrociate |
| [La Chiave del Mago](games/la-chiave-del-mago/) | Rompicapo magico |
| [La Moneta Falsa](games/moneta-falsa/) | Trova la moneta falsa con poche pesate |
| [Lampadine](games/lampadine/) | Illumina la griglia, una lampadina alla volta |
| [Le Tessere di Giada](games/tessere-di-giada/) | Solitario a tessere |
| [Maggiore o Minore](games/maggiore-o-minore/) | Riempi la griglia seguendo i segni di disuguaglianza |
| [Matassa Ingarbugliata](games/matassa/) | Sbroglia i fili, senza incroci |
| [Mongolfiera](games/mongolfiera/) | Indovina la parola prima che scoppino i palloncini |
| [Notte dei Fuochi](games/notte-dei-fuochi/) | Un razzo solo e una reazione a catena |
| [Occhio Attento](games/occhio-attento/) | Trova le differenze |
| [Origami](games/origami/) | Piega il foglio fino al disegno giusto |
| [Pecore Testarde](games/pecore-testarde/) | Porta il gregge all'ovile |
| [Pillole Pazze](games/pillole-pazze/) | Rompicapo di pillole |
| [Poker di Dadi](games/poker-di-dadi/) | Cinque dadi e tredici caselle |
| [Ponti](games/ponti/) | Collega tutte le isole |
| [Posta Pneumatica](games/posta-pneumatica/) | Tubi, valvole e scambi: prepari tutto, dai una spinta d'aria sola e ogni lettera arriva al suo piano |
| [Pozioni a Misura](games/pozioni-a-misura/) | Misura il liquido con ampolle senza tacche |
| [Puzzle a Incastro](games/puzzle-a-incastro/) | Il quadro tagliato in tessere |
| [Quadri a Colori](games/quadri-a-colori/) | Nonogrammi a colori: scopri i quadri con i numeri colorati |
| [Quindici](games/quindici/) | Le tessere scorrevoli |
| [Rabdomante](games/rabdomante/) | Trova l'oro sepolto con un rilevatore |
| [Raddoppia](games/raddoppia/) | Unisci le tessere uguali |
| [Radio Notturna](games/radio-notturna/) | Cerca le stazioni lontane tra il fruscio |
| [Rampa dei Colori](games/rampa-dei-colori/) | Puzzle d'azione: KLAX! |
| [Riccio Goloso](games/riccio-goloso/) | Taglia le corde, imbocca il riccio |
| [Sabbia Magica](games/sabbia-magica/) | Disegna rampe per far scorrere la sabbia |
| [Scala 40](games/scala-40/) | Gioco di carte |
| [Scopa](games/scopa/) | Gioco di carte italiano |
| [Sfida delle Gelatine](games/sfida-delle-gelatine/) | Puzzle a sfida |
| [Sillabe in Disordine](games/sillabe-in-disordine/) | Rimetti in fila le sillabe delle parole |
| [Solitario](games/solitario/) | Klondike, il solitario classico |
| [Solitario dei Pioli](games/solitario-dei-pioli/) | Salta e togli, fino all'ultimo |
| [Solitario Piramide](games/solitario-piramide/) | Coppie che fanno tredici |
| [Sopra e Sotto](games/sopra-e-sotto/) | Numeri in riga e in colonna, con i segni < e > |
| [Spara Bolle](games/spara-bolle/) | Puzzle |
| [Specchi e Raggi](games/specchi-e-raggi/) | Piega il raggio e accendi i cristalli |
| [Spegni le Luci](games/spegni-le-luci/) | Le lanterne della piazza |
| [Sudoku](games/sudoku/) | Nove cifre, una volta sola |
| [Svita e Smonta](games/svita-e-smonta/) | Smonta i giocattoli di legno vite per vite, ogni vite nella scatoletta del suo colore |
| [Tangram](games/tangram/) | Sette pezzi di legno e una sagoma da riempire |
| [Tavolozza Matta](games/tavolozza-matta/) | Mescola i colori come col vero colore |
| [Teatro d'Ombre](games/teatro-d-ombre/) | Sagome, lampadina e ombre sul telo |
| [Tende e Alberi](games/tende-e-alberi/) | Il campeggio da sistemare |
| [Toc Toc, Sei Sveglio?](games/toc-toc-sei-sveglio/) | Due pulcini in due uova inventano una lingua a colpetti, e un serpente cerca di impararla |
| [Tombola](games/tombola/) | Il gioco delle feste, con la smorfia |
| [Torre di Hanoi](games/torre-di-hanoi/) | Sposta la pila di dischi |
| [Tratto Unico](games/tratto-unico/) | Ricama ogni filo senza staccare l'ago |
| [Trivella Matta](games/trivella-matta/) | Scava tra i blocchi colorati |
| [Tutti a Letto al Grand Hotel](games/tutti-a-letto-grand-hotel/) | Scrolla il tappeto e lancia gli ospiti addormentati nei loro letti |

### 🏁 Corse e veicoli (12)

| Gioco | Genere |
| --- | --- |
| [Allunaggio](games/allunaggio/) | Simulatore di atterraggio |
| [Circuito Mini](games/circuito-mini/) | Corse vista dall'alto |
| [Colline a Tutto Gas](games/colline-a-tutto-gas/) | Guida su e giù per le colline |
| [Corsa al Tramonto](games/corsa-al-tramonto/) | Corse |
| [Giù per il Fiume](games/giu-per-il-fiume/) | Discesa in ciambella |
| [Lo Strillone](games/strillone/) | Consegne in bici |
| [Pista delle Macchinine](games/pista-delle-macchinine/) | La pista elettrica, con un pulsante solo |
| [Rampe e Fango](games/rampe-e-fango/) | Motocross a salti |
| [Rodeo dei Carrelli](games/rodeo-dei-carrelli/) | Discesa in carrello della spesa a prendere al volo la lista |
| [Scie di Luce](games/scie-di-luce/) | Duello di moto |
| [Slittino sul Ghiaccio](games/slittino-sul-ghiaccio/) | Discesa in bob lungo la pista di ghiaccio |
| [Taxi Matto](games/taxi-matto/) | Corse in taxi per la città |

### 🏰 Strategia e difesa (38)

| Gioco | Genere |
| --- | --- |
| [Argine di Lava](games/argine-di-lava/) | Devia la colata e salva il villaggio |
| [Battaglia Navale](games/battaglia-navale/) | Affonda la flotta nascosta |
| [Castelli e Cannoni](games/castelli-e-cannoni/) | Mura, cannoni e navi |
| [Cinque in Fila](games/cinque-in-fila/) | Pietre nere e bianche |
| [Dama](games/dama/) | La dama italiana contro il computer |
| [Difesa del Castello](games/difesa-del-castello/) | Tower defense |
| [Domino](games/domino/) | Il domino a punti, sui multipli di cinque |
| [Duello sulle Colline](games/duello-sulle-colline/) | Artiglieria a turni |
| [Esagoni](games/esagoni/) | Unisci i lati con una catena di pedine |
| [Filetto](games/filetto/) | Il gioco del mulino |
| [Gioco dell'Oca](games/gioco-dell-oca/) | La spirale delle 63 caselle |
| [Gocce in Battaglia](games/gocce-in-battaglia/) | Strategia a gocce |
| [Guerra dei Cristalli](games/crystal-wars/) | Strategia in tempo reale |
| [Il Mercante di Spezie](games/mercante-di-spezie/) | Compra dove costa poco, vendi dove costa tanto |
| [Il Traghettatore](games/il-traghettatore/) | Un traghetto, tanti moli, nessuna pazienza |
| [L'Ascensorista](games/ascensorista/) | Smista i clienti dell'albergo con l'ascensore |
| [L'Assemblea di Condominio](games/l-assemblea-di-condominio/) | Ascolta i vicini, scambia favori e scegli l'ordine dei voti: è l'ordine che decide |
| [La Compagnia del Crepuscolo](games/compagnia-del-crepuscolo/) | Tattica a turni: quattro eroi, dieci missioni nel buio |
| [La Diga](games/la-diga/) | Gestisci le paratoie e salva la valle |
| [La Guardia del Pollaio](games/guardia-del-pollaio/) | Difesa a corsie |
| [Limonata Fresca](games/limonata-fresca/) | Il chiosco sul lungomare |
| [Lo Spazzaneve](games/lo-spazzaneve/) | Una notte di neve, due mezzi e tutto il paese da aprire all'ora giusta |
| [Mancala](games/mancala/) | Semi e buche |
| [Muri di Siepe](games/muri-di-siepe/) | Corsa nel giardino piantando siepi in faccia alla volpe |
| [Orto di Nonna](games/orto-di-nonna/) | Semina, annaffia, raccogli: una giornata nell'orto |
| [Periscopio](games/periscopio/) | Battaglia navale |
| [Pioggia di Meteore](games/pioggia-di-meteore/) | Difesa |
| [Punti e Quadratini](games/punti-e-quadratini/) | Il gioco del quaderno a quadretti |
| [Quattro in Fila](games/quattro-in-fila/) | Allinea quattro pedine |
| [Quattro Re](games/quattro-re/) | Battaglia di castelli |
| [Regni in Guerra](games/regni-in-guerra/) | Strategia in tempo reale: Elfi o Nani contro i goblin |
| [Reversi](games/reversi/) | Il torneo del circolo |
| [Rubamazzo](games/rubamazzo/) | Il gioco di carte: prendi le carte o ruba la pila |
| [Sassolini Zen](games/sassolini-zen/) | Sfida il maestro al gioco dei mucchietti |
| [Scacchi](games/scacchi/) | La partita a scacchi |
| [Sette e Mezzo](games/sette-e-mezzo/) | Il gioco di carte delle feste, contro il banco |
| [Super Tris](games/super-tris/) | Nove tris dentro un tris |
| [Tavola Reale](games/tavola-reale/) | Backgammon contro il computer |

### 🥊 Picchiaduro (8)

| Gioco | Genere |
| --- | --- |
| [Botte da Strada](games/botte-da-strada/) | Picchiaduro di strada |
| [Guantoni d'Oro](games/guantoni-d-oro/) | Pugilato |
| [Lama d'Oro](games/lama-d-oro/) | Picchiaduro a scorrimento |
| [Mostro in Città](games/mostro-in-citta/) | Distruzione |
| [Pugni di Fuoco](games/pugni-di-fuoco/) | Picchiaduro |
| [Re del Ring](games/re-del-ring/) | Wrestling sul ring |
| [Torneo del Drago](games/torneo-del-drago/) | Picchiaduro contro gli otto maestri |
| [Torre del Kung Fu](games/torre-kung-fu/) | Picchiaduro a piani |

### 🗝️ Avventura (12)

| Gioco | Genere |
| --- | --- |
| [Abisso di Cenere](games/abisso-di-cenere/) | Avventura con bottino: scendi nelle cripte, piano dopo piano |
| [Approdo su Vesper](games/approdo-su-vesper/) | Avventura sparatutto in 3D in terza persona |
| [Cripta degli Eroi](games/cripta-degli-eroi/) | Avventura nei sotterranei |
| [Eco di Pipistrello](games/eco-di-pipistrello/) | Orientati al buio con l'eco |
| [Esploratore della Giungla](games/esploratore-giungla/) | Avventura a schermate |
| [Il Cavaliere Temerario](games/cavaliere-temerario/) | Avventura a riflessi |
| [Il Ninja dell'Ombra](games/il-ninja-dell-ombra/) | Avventura del ninja |
| [Le Scale del Demone](games/le-scale-del-demone/) | Avventura nella torre |
| [Perle degli Abissi](games/perle-degli-abissi/) | Immersioni con la bombola, a caccia di perle |
| [Re della Giungla](games/re-della-giungla/) | Avventura in quattro prove |
| [Stanze del Tesoro](games/stanze-del-tesoro/) | Avventura a stanze |
| [Terra dei Mostri](games/terra-dei-mostri/) | Avventura a piattaforme con bottega |

### 🎵 Ritmo e musica (18)

| Gioco | Genere |
| --- | --- |
| [Carillon](games/carillon/) | Rifai la melodia con le puntine |
| [Chitarra Infuocata](games/chitarra-infuocata/) | Chitarra a tempo |
| [Direttore d'Orchestra](games/direttore-d-orchestra/) | Dirigi quattro sezioni e tienile al volume giusto |
| [Giocoliere in Piazza](games/giocoliere-in-piazza/) | Ritmo a due mani, con i pomodori da schivare |
| [Il Campanaro Matto](games/campanaro-matto/) | Campane lente da tirare in anticipo, mentre in piazza si balla |
| [Il Coro degli Animali](games/coro-degli-animali/) | Ascolta la melodia e ripetila |
| [Il Fabbro](games/il-fabbro/) | Forgia il ferro a ritmo, al caldo giusto |
| [L'Organetto di Barberia](games/organetto-di-barberia/) | Gira la manovella: la musica va alla velocità della tua mano |
| [La Banda del Paese](games/la-banda-del-paese/) | In processione con la banda, tre strumenti e un maestro da guardare |
| [Lumi sul Palco](games/lumi-sul-palco/) | Balla a ritmo con un'idol in 3D |
| [Notte da DJ](games/notte-da-dj/) | DJ a tempo di musica |
| [Pattinaggio Artistico](games/pattinaggio-artistico/) | Salti, piroette e passi a tempo di musica |
| [Pista da Ballo](games/pista-da-ballo/) | Frecce a tempo di musica |
| [Polpo Ventosa](games/polpo-ventosa/) | Scalata a ritmo di un polpo gommoso, una ventosa alla volta |
| [Sedici Battiti](games/sedici-battiti/) | Ritmo a pannelli |
| [Tamburi del Festival](games/tamburi-del-festival/) | Ritmo sul grande tamburo |
| [Telegrafista](games/telegrafista/) | Ricevi e trasmetti messaggi in codice Morse |
| [Teschi & Fiocchi](games/teschi-e-fiocchi/) | Balla sulle frecce, da sola o in due |

### 🤖 IA (24)

| Gioco | Genere |
| --- | --- |
| [Aritmetica delle Parole](games/aritmetica-delle-parole/) | Re − uomo + donna = ? |
| [Baricentri](games/baricentri/) | Dividi la nuvola in gruppi |
| [Bravo, Bit!](games/bravo-bit/) | Addestra il cucciolo robot |
| [Coerenza](games/coerenza/) | Pensato da Claude, per Claude |
| [Confine di Decisione](games/confine-di-decisione/) | Separa i punti, poi la prova vera |
| [Coppie e Gettoni](games/coppie-e-gettoni/) | Fai a pezzi una frase |
| [Dal Rumore](games/dal-rumore/) | Riconosci la figura sepolta |
| [Dimmi con chi vai](games/dimmi-con-chi-vai/) | Poche domande, nei posti giusti |
| [Discesa del Gradiente](games/discesa-del-gradiente/) | Minigolf su una funzione di costo |
| [Esplora o Sfrutta](games/esplora-o-sfrutta/) | Leve, probabilità nascoste, tirate contate |
| [Falsi Allarmi](games/falsi-allarmi/) | Dove mettere la soglia di un classificatore |
| [Fermati in Tempo](games/fermati-in-tempo/) | Prima che impari a memoria |
| [Fuori dal Coro](games/fuori-dal-coro/) | Trova il punto che non c'entra |
| [Generazioni](games/generazioni/) | Incrocia, scegli, ripeti |
| [Guarda Avanti](games/guarda-avanti/) | La mossa migliore, con pochi sguardi |
| [Il Passo Giusto](games/il-passo-giusto/) | Learning rate e momentum in fondo alla valle |
| [Il Premio Sbagliato](games/il-premio-sbagliato/) | Scrivi il premio, il robot troverà la scappatoia |
| [L'Ombra Migliore](games/l-ombra-migliore/) | Proietta la nuvola sull'angolo giusto |
| [La Domanda Giusta](games/la-domanda-giusta/) | Una figura segreta, poche domande |
| [La Temperatura Giusta](games/la-temperatura-giusta/) | Quanto deve rischiare un modello linguistico |
| [Ordine dal Caos](games/ordine-dal-caos/) | Rimetti in ordine le sfumature |
| [Pesi e Soglie](games/pesi-e-soglie/) | Un neurone da regolare a mano |
| [Prossima Parola](games/prossima-parola/) | Indovina la parola che segue |
| [Quanto Sei Sicuro?](games/quanto-sei-sicuro/) | Vero o falso, e quanto ci credi |

### ⏳ Idle e gestione (6)

| Gioco | Genere |
| --- | --- |
| [Il Borgo in Collina](games/borgo-in-collina/) | Costruisci un borgo a puntate, dal primo campo al castello |
| [Il Formicaio](games/il-formicaio/) | Una colonia vista in sezione, dalla regina sola al volo nuziale |
| [Il Mio Cucciolo](games/il-mio-cucciolo/) | Animaletto virtuale: fallo nascere, curalo e guardalo crescere |
| [L'Apicoltore](games/l-apicoltore/) | Un anno di api, fiori e miele su un prato di collina |
| [L'Isola dei Gatti](games/isola-dei-gatti/) | Idle: una colonia di gatti pescatori che non si ferma mai |
| [Trattoria di Corsa](games/trattoria-di-corsa/) | Gestione a tempo: fai il cameriere, giorno dopo giorno |

### 🃏 Carte (5)

| Gioco | Genere |
| --- | --- |
| [Burraco](games/burraco/) | In coppia: cala i giochi, prendi il pozzetto, fai burraco e chiudi |
| [Cucù](games/cucu/) | Una carta sola: la tieni o la scambi col vicino? All'osteria, contro facce da leggere |
| [Il Mazzo del Viandante](games/mazzo-del-viandante/) | Combatti con le carte e costruisci il tuo mazzo lungo il sentiero |
| [Scopone Scientifico](games/scopone-scientifico/) | In coppia, tutte le carte in mano: conta quelle uscite e non regalare scope |
| [Tressette](games/tressette/) | Il classico in coppia: rispondi al seme, bussa al compagno, porta a casa gli assi |

### 🧠 Quiz (7)

| Gioco | Genere |
| --- | --- |
| [A Occhio e Croce](games/a-occhio-e-croce/) | Quanto pesa, quanto è lungo, quanti sono: alla fiera delle stime vince chi ci va più vicino |
| [Che Campanile È?](games/che-campanile-e/) | Quiz di sagome sui monumenti d'Italia |
| [Il Giro dei Piatti](games/il-giro-dei-piatti/) | Un piatto sotto il coperchio e una tovaglia a forma d'Italia: dal profumo e dagli ingredienti, sai dire da dove viene? |
| [Il Quiz dei Proverbi](games/quiz-dei-proverbi/) | Quiz sui proverbi italiani e dialettali |
| [La Linea del Tempo](games/la-linea-del-tempo/) | Un filo del bucato lungo i secoli: appendi ogni cartolina prima o dopo le altre |
| [La Ruota dei Saperi](games/ruota-dei-saperi/) | Quiz di cultura generale: gira la ruota e rispondi in tempo |
| [Vero, Falso o Quasi](games/vero-falso-o-quasi/) | Il museo dei cartellini scritti di fretta: è tutto vero, è falso, o c'è una sola parola di troppo? |

### 👥 Sfide a due (2)

| Gioco | Genere |
| --- | --- |
| [Battaglia di Cuscini](games/battaglia-di-cuscini/) | Pigiama party sul lettone: colpisci, abbassati, salta. Da soli o in due sullo stesso telefono |
| [Sfide a Due](games/sfide-a-due/) | Sei sfide lampo per due giocatori sullo stesso telefono |

### 📖 Storie (12)

| Gioco | Genere |
| --- | --- |
| [Il Cane del Capitano](games/il-cane-del-capitano/) | Segui gli odori, impara le parole degli uomini e decidi accanto a chi sederti |
| [Il Diario Strappato](games/il-diario-strappato/) | Rompicapo da leggere: rimetti in ordine le pagine staccate di un diario, e la storia cambia a seconda di dove le metti |
| [Il Fuoco di Valfonda](games/fuoco-di-valfonda/) | Storia illustrata a bivi: scegli la strada, tira i dadi, scopri i finali |
| [Il Teatrino dei Burattini](games/il-teatrino-dei-burattini/) | Storie a bivi con i burattini |
| [L'Arena d'Estate](games/l-arena-d-estate/) | Scegli il film, sistemi le sedie, e chi non si parlava si parla |
| [L'Interprete](games/l-interprete/) | Due villaggi, due lingue: decidi tu come passa ogni pezzo di frase |
| [L'Ufficio Oggetti Smarriti](games/l-ufficio-oggetti-smarriti/) | Guarda le cose, poi le persone, e decidi chi se le riporta a casa |
| [La Casa di Cent'Anni](games/la-casa-di-cent-anni/) | Nascondi, pianta e ripara nel 1920: chi abita la casa dopo ne trova le conseguenze |
| [La Corriera delle Sei](games/la-corriera-delle-sei/) | Racconto a bivi su una corriera di montagna: scegli i posti, rispondi, guida piano |
| [La Pensione Miramare](games/la-pensione-miramare/) | Dai le chiavi giuste, e di notte la casa fa il resto |
| [Lettere dal Faro](games/lettere-dal-faro/) | Racconto per lettere: leggi, rispondi, imbuca |
| [Pronto, Radio Paese](games/pronto-radio-paese/) | Racconto a bivi alla radio: scegli chi passare, che cosa dire e se tutto il paese deve sentirlo |

### 🔎 Gialli e misteri (7)

| Gioco | Genere |
| --- | --- |
| [Delitto a Villa Glicine](games/villa-glicine/) | Giallo a deduzione: trova chi mente sugli orari |
| [Il Falsario](games/il-falsario/) | Giallo da perito calligrafo: confronti scritture, carte, inchiostri e timbri, trovi il foglio falso e poi chi l'ha scritto |
| [Il Ladro di Quadri](games/ladro-di-quadri/) | Indagine nei musei: sala, falso e colpevole |
| [Impronte nella Neve](games/impronte-nella-neve/) | Giallo in montagna: leggi le piste, smaschera chi mente |
| [L'Identikit](games/l-identikit/) | Giallo da disegnare: i testimoni raccontano un volto, ognuno con il suo sbaglio, e tu lo ricostruisci a matita |
| [La Stanza Chiusa](games/stanza-chiusa/) | Escape room punta-e-tocca |
| [Messaggi Cifrati](games/messaggi-cifrati/) | Decifra i biglietti di una spia degli anni '60 |

### 🎨 Crea e disegna (8)

| Gioco | Genere |
| --- | --- |
| [Bottega del Mosaico](games/bottega-del-mosaico/) | Mosaici di vetro su ordinazione |
| [Fumetto in Quattro Vignette](games/fumetto-in-quattro-vignette/) | Disegna la striscia e fai succedere la trama |
| [Il Cinema di Carta](games/il-cinema-di-carta/) | Blocchetto da sfogliare: disegna o ritaglia pochi fogli, falli correre col pollice e proiettali al cinema del paese |
| [Il Compositore](games/il-compositore/) | Componi brani su richiesta per un complesso di animali |
| [Il Pasticcere](games/il-pasticcere/) | Decora torte su ordinazione |
| [Il Telaio](games/il-telaio/) | Tessitura a licci: premi i pedali, lancia la navetta e guarda il motivo nascere una riga alla volta |
| [Il Vetraio](games/il-vetraio/) | Vetrate colorate e luce del sole |
| [La Bottega delle Maschere](games/la-bottega-delle-maschere/) | Laboratorio di carnevale: modella la creta, stendi la cartapesta, dipingi e attacca le piume, poi guarda la maschera sfilare in piazza |

### 📚 Impara giocando (27)

| Gioco | Genere |
| --- | --- |
| [Bandiere al Vento](games/bandiere-al-vento/) | Le bandiere del mondo su una mappa |
| [Dita Veloci](games/dita-veloci/) | Corso di dattilografia a dieci dita in corriera |
| [I Pianeti in Cortile](games/pianeti-in-cortile/) | Il sistema solare in scala con semi, biglie e passi: lo costruisci, poi lo fai girare |
| [I Piselli del Convento](games/i-piselli-del-convento/) | Incrocia i fiori, conta le figlie e scopri che cosa una pianta nasconde |
| [Il Capotreno dei Verbi](games/il-capotreno-dei-verbi/) | Verbi in carrozza: ogni vagone è un tempo, ogni passeggero una persona, e il racconto va da ieri a domani |
| [Il Metro del Falegname](games/il-metro-del-falegname/) | Misura, segna, sega e monta: costruisci mobili veri, al millimetro |
| [Il Piastrellista](games/il-piastrellista/) | Misura, taglia e posa: ogni stanza è un problema di aree, giri e angoli |
| [Il Resto Giusto](games/il-resto-giusto/) | Alla cassa della bottega: fai il conto, guarda quanto ti danno e conta il resto coi pezzi del cassetto |
| [Il Sismografo della Maestra](games/il-sismografo-della-maestra/) | Leggi le onde, traccia tre cerchi e trova dove è partita la scossa |
| [Il Viaggio di un Boccone](games/il-viaggio-di-un-boccone/) | Otto organi, otto mestieri: accompagna un pezzo di pane dalla bocca all'uscita |
| [L'Italia a Pezzi](games/italia-a-pezzi/) | Puzzle di geografia dell'Italia |
| [L'Officina delle Parole](games/l-officina-delle-parole/) | Monta le parole a pezzi: cambi un pezzo e cambia la cosa sul banco |
| [La Baita al Buio](games/la-baita-al-buio/) | Pile, fili e lampadine: costruisci circuiti veri e riaccendi una baita, stanza per stanza |
| [La Bilancia dell'Erborista](games/la-bilancia-dell-erborista/) | Le equazioni con le mani: togli la stessa cosa dai due piatti e scopri quanto pesa il sacchetto |
| [La Chiave di Volta](games/la-chiave-di-volta/) | Archi e ponti di pietra, senza un filo di malta |
| [La Goccia che Torna](games/la-goccia-che-torna/) | Scaldi, raffreddi e scegli la strada di una goccia nel ciclo dell'acqua |
| [La Meteorologa del Paese](games/la-meteorologa-del-paese/) | Leggi il cielo, scrivi una percentuale e scopri se il tuo 70 vuol dire 70 |
| [La Virgola del Re](games/la-virgola-del-re/) | Proclami e punteggiatura: il banditore legge proprio quello che c'è scritto, e in piazza succede davvero |
| [Leve e Carrucole](games/leve-e-carrucole/) | Leve, paranchi, rampe e verricelli: monta la macchina giusta e solleva tutto un porticciolo |
| [Lo Scalpellino di Roma](games/lo-scalpellino-di-roma/) | Numeri romani e conti: leggi l'ordine, traccia i segni col pennello rosso e incidili nel marmo |
| [Lo Scavo](games/lo-scavo/) | Un campo, tanti strati: scava, disegna, metti in ordine e scopri chi ci abitava |
| [Lo Stagno in Equilibrio](games/lo-stagno-in-equilibrio/) | Tocca un abitante dello stagno e indovina chi se ne accorgerà, un filo dopo l'altro |
| [Note sul Pentagramma](games/note-sul-pentagramma/) | Impara a leggere le note suonando un carillon: ogni nota giusta è un passo della ballerina |
| [Ore e Minuti](games/ore-e-minuti/) | Impara a leggere l'orologio a lancette |
| [Parole in Valigia](games/parole-in-valigia/) | L'inglese di tutti i giorni imparato in viaggio, con le mani e senza crocette |
| [Pizze a Fette](games/pizze-a-fette/) | Le frazioni con le mani: scegli in quante parti tagliare e servi la fetta giusta |
| [Tabelline in Volo](games/tabelline-in-volo/) | Ripassa le tabelline in volo tra gli anelli |

### 👻 Brividi (5)

| Gioco | Genere |
| --- | --- |
| [Il Fantasma Timido](games/il-fantasma-timido/) | Strategia furtiva in una casa di notte: sei il fantasma, e gli scocciatori devono andarsene prima dell'alba |
| [Il Guardiano Notturno](games/guardiano-notturno/) | Trova le stranezze sulle telecamere del museo |
| [Il Treno di Mezzanotte](games/treno-di-mezzanotte/) | Avventura gialla su un treno notturno |
| [La Casa sulla Collina](games/casa-sulla-collina/) | Esplorazione al buio con la torcia |
| [La Soffitta della Zia](games/la-soffitta-della-zia/) | Rompicapo dello sguardo, con brivido gentile |

### 🌱 Relax (5)

| Gioco | Genere |
| --- | --- |
| [Bolle e Pinne](games/bolle-e-pinne/) | Cura con calma una vasca di pesci, una giornata alla volta |
| [Il Faro di Notte](games/faro-di-notte/) | Rompicapo rilassante di luci nel porto |
| [Il Giardino Zen](games/giardino-zen/) | Rastrella, posa le pietre, ascolta i visitatori |
| [Lanterne sul Fiume](games/lanterne-sul-fiume/) | Decora lanterne di carta e guidale con le onde fino alle anse del paese |
| [Puzzle di Nuvole](games/puzzle-di-nuvole/) | Puzzle rilassante: ricomponi le nuvole e scopri le figure |

### 🔤 Parole (5)

| Gioco | Genere |
| --- | --- |
| [Catena di Parole](games/catena-di-parole/) | Il gioco della catena di sillabe |
| [Il Cruciverba](games/il-cruciverba/) | Parole crociate al tavolino del bar |
| [Il Paroliere del Borgo](games/paroliere-del-borgo/) | Parole sui dadi di legno, contro la clessidra |
| [L'Anagramma del Postino](games/anagramma-del-postino/) | Anagrammi in bicicletta per le vie del paese |
| [Rime Baciate](games/rime-baciate/) | Completa i versi del cantastorie con la parola in rima |

### ♟️ Giochi da tavolo (5)

| Gioco | Genere |
| --- | --- |
| [Chiudi la Scatola](games/chiudi-la-scatola/) | Due dadi e nove sportelli da abbassare, uno schiocco alla volta |
| [Corsa delle Pedine](games/corsa-delle-pedine/) | Il gioco di percorso con quattro pedine e un dado |
| [Dama Cinese](games/dama-cinese/) | Gara di biglie sulla stella a sei punte |
| [Go: Pietre e Territori](games/go-pietre-e-territori/) | Il Go sul goban piccolo contro l'IA |
| [Morra a Carte](games/morra-a-carte/) | La morra cinese con le carte contate, alla fiera del paese |

### 🚋 Simulazione (4)

| Gioco | Genere |
| --- | --- |
| [Il Fornaio del Borgo](games/fornaio-del-borgo/) | La notte di un fornaio di paese, dalle due all'alba |
| [Il Frantoio](games/il-frantoio/) | Simulazione di un frantoio di collina |
| [Il Rigattiere](games/il-rigattiere/) | Mercatini, restauri e una bottega di cose vecchie |
| [Il Tranviere](games/il-tranviere/) | Guida il tram storico, fermate al centimetro e orario |

### 🧸 Bambini piccoli (12)

| Gioco | Genere |
| --- | --- |
| [Buonanotte, Bosco](games/buonanotte-bosco/) | Animali del bosco da mettere a letto, una luce alla volta |
| [Che Faccia Fai?](games/che-faccia-fai/) | Tira la faccia di pasta e scopri che smorfia è |
| [Colora la Fattoria](games/colora-la-fattoria/) | Un album da colorare che prende vita con i colori del bambino |
| [Di Chi È la Coda?](games/di-chi-e-la-coda/) | Un pezzetto spunta dal cespuglio: chi si nasconde? |
| [I Calzini Spaiati](games/i-calzini-spaiati/) | Trova i calzini gemelli, e guardali ballare insieme |
| [I Versi della Fattoria](games/versi-della-fattoria/) | Riconosci i versi degli animali |
| [Il Bagnetto](games/il-bagnetto/) | Animali infangati da lavare, insaponare, asciugare e pettinare |
| [Il Secchiello delle Forme](games/il-secchiello-delle-forme/) | Infila ogni forma nel suo buco |
| [Il Trenino Conta](games/il-trenino-conta/) | Carica, fischia e conta in galleria |
| [La Banda dei Barattoli](games/la-banda-dei-barattoli/) | Si suona la cucina, e l'orsetto rifà il tuo ritmo |
| [Pozzanghere!](games/pozzanghere/) | Salti nelle pozze sotto la pioggia, fino all'arcobaleno |
| [Ruote Buffe](games/ruote-buffe/) | L'autobus parte anche con le ruote a ciambella |

<!-- fine elenco-giochi -->

## Per chi sviluppa

Gli strumenti per creare un gioco nuovo, controllare che la raccolta sia coerente e pubblicare l'artefatto sono in [`tools/`](tools/README.md).

## Diritti

© 2026 Gigimbo. Tutti i diritti riservati: i giochi si possono giocare e il codice si può leggere, ma non copiare o ripubblicare senza permesso (vedi [`LICENSE`](LICENSE)).
