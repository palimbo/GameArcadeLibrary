# Idee da fare per Approdo su Vesper

Le idee per far crescere [Approdo su Vesper](games/approdo-su-vesper/), nell'ordine in cui farle. Quando un'idea è fatta, si sposta in «Fatte» in fondo.

## In ordine

1. **Lotta con la Madre dello Sciame.** Oggi la lotta ha due tempi (prima le sacche luminose, poi il nucleo che si apre dopo gli schianti): diventa una sfida in più fasi attorno al nuovo cuore di cristallo, con attacchi diversi a ogni fase e un'arena che cambia.
2. **Il drone come aiutante.** Il drone minatore delle Grotte di Ghiaccio accompagna l'astronauta anche nelle altre zone: scansiona i dintorni, indica i pezzi della navetta e i segreti, e nei momenti difficili difende l'astronauta.
3. **Riparare la navetta.** I quattro pezzi recuperati si vedono montati sulla navetta, che a ogni zona torna un po' più intera; alla fine una scena di decollo.
4. **Rovine con enigmi.** Oltre alle pedane e alle quattro luci di oggi, iscrizioni da decifrare, bracieri da accendere in un certo ordine e un portale che si apre solo con la soluzione giusta.
5. **Suoni e musica.** Passi diversi per ogni terreno, versi per ogni creatura e un tema musicale per ogni zona.

## Senza priorità

- **Ossigeno e risorse.** Una barra di ossigeno che scende piano e si ricarica ai fari o con le casse, per dare un po' di tensione all'esplorazione.

## Proposte nuove (dicembre 2026), da scegliere

### A. Grafica

Oggi il motore (WebGL scritto a mano) ha luce del sole, nebbia, quattro luci puntiformi, la torcia del casco e ombre a macchia sotto i personaggi; il terreno è a facce piatte con un colore per vertice. I passi, dal più utile:

1. **Ombre vere del sole.** Una mappa d'ombra attorno all'astronauta: rocce, colonne, funghi e creature proiettano ombre nette sul terreno e fra loro. Sui telefonini più deboli restano le ombre a macchia.
2. **Bagliore e colore da cinema.** Il disegno passa da un'immagine intermedia: cristalli, funghi, colpi del blaster e fari brillano con un alone (bloom), poi tone mapping e una correzione di colore per zona, con una leggera vignettatura.
3. **Terreno più ricco.** Pendii morbidi dove la roccia incontra la piana, venature e strati nella roccia, sabbia con piccole dune e sassolini disegnati nello shader, colore che cambia con la pendenza e con l'altezza; ombre di contatto (occlusione ambientale) cotte in Blender sui modelli e calcolate sul terreno.
4. **Vita nell'ambiente.** Erba aliena, felci e funghi che ondeggiano col vento, cristalli che pulsano, spore e polvere che vagano, raggi di luce fra le colonne delle Rovine, ghiaccio lucido che riflette la torcia, lava che ribolle nel Cratere.
5. **Cielo vivo.** Nuvole lente, ciclo giorno e notte (serve soprattutto al pianeta aperto), tempeste di sabbia ogni tanto.
6. **Dettagli d'azione.** Impronte sulla sabbia, segni bruciati dove esplode la granata, lampo bianco sulle creature colpite, una luce di contorno sui personaggi per staccarli dal fondo.

### B. Vesper aperto: esplorazione, minerali e base

L'idea: si atterra su Vesper e il pianeta si gira liberamente; le missioni di oggi restano, come luoghi sulla mappa.

1. **Il pianeta.** Una mappa grande (circa 16 volte una zona di oggi), fatta di biomi che sfumano l'uno nell'altro: piane di cristallo, giungla di funghi, ghiacciai con le grotte, altopiano delle rovine, crateri vulcanici. Il terreno si carica a pezzi attorno all'astronauta, con montagne lontane sempre visibili. Ciclo giorno e notte: di notte più creature, e la giungla si accende.
2. **Le missioni restano.** Le cinque zone di oggi diventano siti segnati sulla bussola: ci si entra e si gioca la missione com'è ora (pezzi della navetta, piloni, drone, enigma, Madre dello Sciame). Fuori, nel mondo aperto, ci sono sciami vaganti, nidi da ripulire e piccoli incarichi di ORA («porta 10 di rame alla base», «ripara il faro della cresta»).
3. **Minerali.** Vene nella roccia e cristalli da estrarre con un raggio minerario (un secondo modo del blaster): ferrite, rame, quarzo di Vesper, ghiaccio (acqua), titanio raro, ambra dello sciame (dai nidi). Ogni bioma ha i suoi; le vene si riformano col tempo; lo zaino ha una capienza che si può ampliare.
4. **La base.** Il cuore è la navetta precipitata. Dal menu di costruzione si mettono oggetti su una griglia, con un'anteprima trasparente prima di posarli: pavimenti, muri, porte, lampioni, pannelli solari e generatore, deposito, raffineria (minerale grezzo → lingotti), banco di lavoro (sblocca nuovi oggetti), estrattore automatico da posare su una vena, serra (ossigeno e salute), torretta difensiva, radar che mostra le vene vicine, faro di teletrasporto per tornare in fretta, oggetti d'arredo.
5. **Perché costruire.** Gli oggetti costruiti aiutano anche nelle missioni (potenziamenti migliori, più granate, scudo); ogni tanto lo sciame attacca la base e le torrette la difendono; l'ossigeno (idea già in elenco) si ricarica alla base e alla serra.
6. **Punti e record.** I punti continuano a contare come oggi (nemici, cristalli, missioni) più quelli per minerali raccolti e oggetti costruiti, con un record per ogni difficoltà. Mondo e base si salvano da soli.
7. **Modelli in Blender.** Vene di minerale, raggio minerario, tutti i pezzi della base e i nuovi animali del mondo aperto si fanno in Blender con script in `tools/vesper-modelli/`, come gli altri.

Ordine proposto: prima la grafica (A1–A3, si vede subito anche nelle missioni di oggi), poi il pianeta aperto con le missioni come siti (B1–B2), poi minerali (B3), poi la base con i primi oggetti (B4), infine attacchi alla base, ossigeno e teletrasporto (B5). Il drone aiutante (punto 2 sopra) si lega bene ai minerali: può segnalare le vene.

## Fatte

- Astronauta, creature, oggetti e scenografia modellati in Blender (pull request 5, 6, 7 e 8).
- Animazioni vere fatte in Blender: camminata, corsa, scatto, salto, atterraggio, colpo e morte dell'astronauta, andature e attacchi delle creature e della Madre ([`tools/vesper-modelli/animazioni.py`](tools/vesper-modelli/animazioni.py)).
