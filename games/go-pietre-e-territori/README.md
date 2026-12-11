# Go: Pietre e Territori

Il gioco tradizionale del Go su un goban piccolo, contro il computer: pietre di ardesia e di conchiglia su un goban di legno con le venature e i punti hoshi.

- **Come si gioca:** tu hai il nero e muovi per primo. A turno si posa una pietra su un incrocio libero. I punti vuoti accanto a un gruppo di pietre sono le sue libertà: un gruppo che le perde tutte viene catturato e tolto dal goban. È vietato il suicidio (mettere una pietra che resta senza libertà senza catturare nulla) e vale il ko semplice: non si può riprendere subito una sola pietra appena catturata in un ko. Si può passare; dopo due passi di fila la partita finisce
- **Primo avvio:** cinque problemini interattivi (libertà, cattura di un gruppo, atari, due occhi, ko) e una pagina su come si conta; si possono saltare e ripetere dal menu con «Come si gioca»
- **Fine e conteggio:** l'IA propone quali pietre sono morte (con partite simulate dalla posizione finale); tocca un gruppo per correggere, poi «Conta». Si usa il conteggio cinese (area): pietre vive sul goban più incroci vuoti circondati da un solo colore. Il bianco riceve il komi
- **Col dito:** il primo tocco mostra la pietra in trasparenza, il secondo sullo stesso incrocio (o «Posa qui») la mette; col mouse basta un clic
- **Il computer:** Monte Carlo Tree Search con RAVE e partite simulate leggere (non riempie i propri occhi, cattura e salva i gruppi in atari, pattern 3×3 vicino all'ultima mossa), in un Web Worker. Passa quando la partita è decisa o quando passi tu e lui è in vantaggio
- **Difficoltà:** Facile goban 7×7 (o 9×9 a scelta), komi 0,5, l'IA pensa pochissimo e ogni tanto sceglie apposta una mossa più debole; Normale goban 9×9, komi 7,5, fino a 0,7 s per mossa; Difficile goban 9×9, komi 7,5, l'IA usa tutto il tempo che ha (circa 1,3 s per mossa)
- **Punti:** se vinci, (200 + 10 × punti di margine, arrotondati per difetto) × moltiplicatore; se perdi o abbandoni, 2 punti per ogni pietra catturata (al massimo 40) × moltiplicatore. Moltiplicatore: Facile ×1, Normale ×2, Difficile ×3. «Termina partita» durante il gioco vale come abbandono (durante il conteggio, invece, conta la partita). Record separati per ogni difficoltà
- **Imprese:** *Mani svelte* (cattura 10 pietre in una partita), *Il maestro s'inchina* (vinci a Difficile), *Territorio sconfinato* (vinci con almeno 20 punti di margine)
- **Comandi:** tocca o clicca un incrocio · «Passa» · `P` o `Esc` pausa

Per giocare apri [`index.html`](index.html) nel browser, oppure scegli il gioco dalla Sala Giochi (`index.html` nella cartella principale).

[← Tutti i giochi](../../README.md)
