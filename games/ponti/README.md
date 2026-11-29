# 🌉 Ponti

Il rompicapo delle isole da collegare. Ogni isola ha un numero: quanti ponti devono partire da lì. I ponti vanno dritti, in orizzontale o in verticale, non attraversano altre isole né altri ponti, e tra due isole ce ne possono essere al massimo due. Alla fine tutte le isole devono essere collegate in un solo arcipelago. Una partita è fatta di cinque arcipelaghi.

- **Gli arcipelaghi:** si creano al momento, quindi sono sempre nuovi. Ognuno ha una sola soluzione (controllato con una ricerca completa) e si risolve ragionando: a Facile e Normale basta contare quanti ponti può ancora prendere ogni isola, a Difficile a volte serve provare un ponte e vedere che porta a un vicolo cieco
- **Costruire:** si trascina il dito da un'isola verso un'altra (una linea tratteggiata mostra dove andrà il ponte), oppure si toccano le due isole una dopo l'altra, oppure si tocca un ponte già fatto per raddoppiarlo. Un'isola con tutti i suoi ponti diventa verde; un bollino giallo dice quanti ponti mancano ancora alle isole cominciate
- **Gli errori:** un ponte che non va si vede in rosso e costa uno degli errori concessi. Finiti gli errori, la partita finisce. AIUTO costruisce un ponte che i numeri rendono sicuro
- **Punti:** per ogni arcipelago, moltiplicati per il suo numero: 400, 2 per ogni secondo sotto il tempo premio (2:30, 5 o 9 minuti secondo la difficoltà), 300 se non sbagli e non chiedi aiuto, meno 100 per ogni aiuto; alla fine dei cinque arcipelaghi 1.000, 2.000 o 3.000 punti (secondo la difficoltà) per ogni errore concesso avanzato
- **Difficoltà:** Facile (mare 7×7 con 10 isole, 5 errori concessi), Normale (9×9 con 16 isole, 3 errori), Difficile (11×11 con 24 isole, 3 errori); record separati per ogni difficoltà
- **Imprese:** *Perfetto* (collega un arcipelago senza errori e senza aiuti), *Lampo* (collega un arcipelago in meno di un minuto e mezzo), *Architetto* (collega tutti e cinque gli arcipelaghi di una partita)
- **Comandi:** trascina da un'isola all'altra, oppure tocca le due isole · tastiera: frecce per passare da un'isola all'altra, `Maiusc` + freccia (oppure `Spazio` e poi la freccia) per costruire un ponte in quella direzione, `H` aiuto · `P` pausa (le isole si nascondono e il tempo si ferma)

Per giocare apri [`index.html`](index.html) nel browser, oppure scegli il gioco dalla Sala Giochi (`index.html` nella cartella principale).

[← Tutti i giochi](../../README.md)
