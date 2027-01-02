# Un Mattone alla Volta

Un acquedotto di sei archi deve portare l'acqua dalla sorgente al paese. Ogni arco ha due pile, e alla base di ciascuna c'è una parola: bisogna andare dall'una all'altra cambiando una lettera per volta.

- **Posare una pietra:** si tocca una lettera della parola in cima, poi quella che deve prendere il suo posto. Se viene una parola vera la pietra si posa, altrimenti si crepa
- **Due pile:** si lavora da una parte, dall'altra o da tutte e due. Quando le due cime differiscono per una lettera sola, l'arco si chiude
- **Il progetto:** dice quante pietre bastano usando solo parole comuni. In più di metà delle strade una parola rara permette di farne di meno
- **Togli e Aiuto:** l'ultima pietra si può sempre togliere, gratis. L'aiuto indica la lettera da cambiare e, chiedendo ancora, quella da metterci; costa 30 punti
- **Punti di un arco:** da 65 a 155 secondo la lunghezza, fino a 80 per le pietre (140 se sono meno del progetto), fino a 40 per il tempo; ogni pietra crepata toglie 5 punti, 25 al massimo
- **Difficoltà:** Facile, strade corte, le lettere giuste si accendono e si sa quante pietre mancano; Normale, strade medie e la capomastra dice se ci si avvicina; Difficile, strade lunghe e nessun commento
- **Le parole** sono quasi 7.000, di quattro e cinque lettere, scritte senza accento. Vengono dal dizionario del Paroliere del Borgo: l'elenco [an-array-of-italian-words](https://github.com/hexapode/an-array-of-italian-words) (licenza MIT), ripulito e completato; le parole «comuni» sono quelle che compaiono anche nell'elenco di frequenza di OpenSubtitles 2024 (OPUS, licenza ODC-BY), come distribuito in @zxcvbn-ts/language-it (MIT)
- **Comandi:** mouse o tocco; la lettera si può anche trascinare nella casella
- **Tastiera:** frecce a destra e sinistra (o 1–5) per la casella, su e giù per cambiare pila, lettere per scrivere, Canc toglie, Spazio chiede aiuto, Esc mette in pausa
- **Trofei:** bronzo a 700 punti, argento a 1.200 (Normale o Difficile), oro a 1.750 (Difficile)

Per giocare apri [`index.html`](index.html) nel browser, oppure scegli il gioco dalla Sala Giochi (`index.html` nella cartella principale).

[← Tutti i giochi](../../README.md)
