# ⛺ Tende e Alberi

Il rompicapo del campeggio. Nel prato ci sono degli alberi, e ogni albero ha la sua tenda, piantata in una casella subito accanto (sopra, sotto, a destra o a sinistra): tante tende quanti alberi, una per albero. Due tende non si toccano mai, nemmeno in diagonale. I numeri ai bordi dicono quante tende ci sono in ogni riga e in ogni colonna. Una partita è fatta di cinque prati.

- **I prati:** si creano al momento, quindi sono sempre nuovi. Ognuno ha una sola soluzione (controllata con una ricerca completa) e si risolve ragionando: le righe con zero o con tutte le tende possibili, le caselle intorno a una tenda, l'albero che ha un solo posto libero accanto; a Difficile a volte serve provare una casella e vedere che porta a una contraddizione
- **Tende ed erba:** con TENDA si pianta una tenda, con ERBA si segnano le caselle dove non va niente (anche trascinando il dito lungo una riga). Quando una riga o una colonna ha tutte le sue tende, le caselle che restano diventano erba da sole e il numero si spegne
- **Gli errori:** una casella sbagliata si vede in rosso, si corregge da sola e costa uno degli errori concessi. Finiti gli errori, la partita finisce. AIUTO trova la prossima casella sicura
- **Punti:** per ogni prato, moltiplicati per il suo numero: 400, 2 per ogni secondo sotto il tempo premio (2, 4 o 7 minuti secondo la difficoltà), 300 se non sbagli e non chiedi aiuto, meno 100 per ogni aiuto; alla fine dei cinque prati 1.000, 2.000 o 3.000 punti (secondo la difficoltà) per ogni errore concesso avanzato
- **Difficoltà:** Facile (prati 6×6, 5 errori concessi), Normale (8×8, 3 errori), Difficile (10×10, 3 errori); record separati per ogni difficoltà
- **Imprese:** *Perfetto* (sistema un prato senza errori e senza aiuti), *Lampo* (sistema un prato in meno di un minuto), *Campeggio pieno* (sistema tutti e cinque i prati di una partita)
- **Comandi:** tocca o clicca una casella (clic destro per l'erba), trascina per segnare l'erba lungo una riga · tastiera: frecce per muoversi, `Spazio` pianta una tenda, `X` segna l'erba (tenendolo premuto mentre ti muovi si segna una riga intera), `T` cambia strumento, `H` aiuto · `P` pausa (il prato si nasconde e il tempo si ferma)

Per giocare apri [`index.html`](index.html) nel browser, oppure scegli il gioco dalla Sala Giochi (`index.html` nella cartella principale).

[← Tutti i giochi](../../README.md)
