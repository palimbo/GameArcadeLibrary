# Cinque idee per giochi da telefono, con i modelli 3D

Cinque giochi per la scheda Telefonino: si giocano in verticale con una mano, in partite brevi. Ognuno ha i suoi modelli 3D low-poly costruiti in Blender, in `modelli-3d/<id>/`: `costruisci.py` li rifà da zero (`python costruisci.py` con il modulo `bpy` di Blender 5.3, rendering Cycles), i `.glb` sono pronti per un gioco web, `modelli.png` e `scena.png` sono le anteprime.

![Le cinque scene e i modelli](modelli-3d/anteprima.jpg)

Quando uno diventa un gioco della raccolta, qui resta la sua scheda di progetto con il link al gioco, e il gioco si aggiunge ai «Fatti» in [IDEE.md](IDEE.md). Già fatti: *Rimbalzello sul Lago*, *Polpo Ventosa*, *Svita e Smonta*, *Il Campanaro Matto* e *Rodeo dei Carrelli*.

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
