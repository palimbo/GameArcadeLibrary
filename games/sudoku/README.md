# 🔢 Sudoku

Il rompicapo delle nove cifre: ogni riga, ogni colonna e ogni riquadro 3×3 devono contenere tutte le cifre da 1 a 9, una volta sola. Una partita è fatta di cinque schemi, uno più difficile dell'altro.

- **Gli schemi:** si creano al momento, quindi sono sempre nuovi. Ognuno ha una sola soluzione, e il gioco controlla che si possa trovare ragionando, senza mai tirare a indovinare: a Facile basta guardare quali cifre mancano a una casella, a Normale bisogna anche cercare l'unico posto dove una cifra può andare, a Difficile servono ragionamenti più lunghi (coppie di caselle, cifre chiuse in una riga dentro un riquadro)
- **Scrivere:** si sceglie una casella e poi una cifra. Sotto ogni tasto c'è quante ne mancano da mettere; quando sono tutte al loro posto il tasto si spegne. Si illuminano la riga, la colonna e il riquadro della casella scelta e tutte le cifre uguali
- **Le note:** con NOTE acceso le cifre diventano piccoli promemoria nella casella. Quando una cifra va al suo posto, sparisce da sola dalle note delle caselle vicine
- **Gli errori:** una cifra sbagliata si vede in rosso, sparisce dopo un attimo e costa uno degli errori concessi. Finiti gli errori, la partita finisce. AIUTO scrive la cifra giusta nella casella scelta (o in quella più facile)
- **Punti:** per ogni schema, moltiplicati per il suo numero: 500, 2 per ogni secondo sotto il tempo premio (5, 9 o 14 minuti secondo la difficoltà), 300 se non sbagli e non chiedi aiuto, meno 100 per ogni aiuto; alla fine dei cinque schemi 1.000, 2.000 o 3.000 punti (secondo la difficoltà) per ogni errore concesso avanzato
- **Difficoltà:** Facile (da 44 a 38 numeri già scritti, 5 errori concessi), Normale (da 36 a 31, 3 errori), Difficile (da 30 a 25 e ragionamenti più lunghi, 3 errori); record separati per ogni difficoltà
- **Imprese:** *Perfetto* (risolvi uno schema senza errori e senza aiuti), *Lampo* (risolvi uno schema in meno di 4 minuti), *Maratona* (risolvi tutti e cinque gli schemi di una partita)
- **Comandi:** tocca o clicca una casella e poi una cifra · tastiera: frecce per muoversi, `1`–`9` per scrivere, `N` note, `Canc` o `0` per cancellare, `H` aiuto · `P` pausa (lo schema si nasconde e il tempo si ferma)

Per giocare apri [`index.html`](index.html) nel browser, oppure scegli il gioco dalla Sala Giochi (`index.html` nella cartella principale).

[← Tutti i giochi](../../README.md)
