# 💣 Campo Minato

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

Per giocare apri [`index.html`](index.html) nel browser, oppure scegli il gioco dalla Sala Giochi (`index.html` nella cartella principale).

[← Tutti i giochi](../../README.md)
