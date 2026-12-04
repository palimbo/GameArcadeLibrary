# Il Premio Sbagliato

Un gioco del genere **IA** sull'allineamento: far fare a un sistema quello che si voleva davvero, e non soltanto quello che si è scritto. Un robot-pulitore ottimizza alla lettera il premio che gli dai; se c'è una scappatoia, la trova.

- **Come si gioca:** in ogni stanza ci sono sporco da togliere e, a volte, un vaso. Scrivi i premi e le penalità (sporco tolto, ogni mossa, vaso rotto, sporco rovesciato, tappeto sopra lo sporco, pavimento pulito alla fine) con − e + e poi manda il robot. Lui calcola, con tutte le mosse possibili, il piano che gli fa guadagnare di più e lo esegue; se due piani valgono uguale sceglie quello peggiore. Hai riuscito quando alla fine tutto lo sporco è stato tolto davvero, il vaso è intero e non ci sono stati trucchi (rovesciare lo sporco, coprirlo con il tappeto)
- **Le stanze:** dal vaso nel mezzo alla stanza dove rovescia e ripulisce all'infinito, poi il tappeto che nasconde, poi tutto insieme, poi con un tetto alla somma dei valori. Le stanze si specchiano a caso a ogni partita
- **Cosa insegna:** un premio semplice lascia scappatoie, uno troppo complicato è difficile da scrivere. Il robot non è cattivo: fa esattamente quello che conviene secondo il premio
- **Punti:** 500 per stanza + 100 per ogni tentativo avanzato + 40 per ogni valore a zero, per 1 più 0,1 a stanza, per 1, 1,3 o 1,7
- **Difficoltà:** Facile (5 tentativi per stanza e il robot spiega cosa ha fatto), Normale (4 tentativi, spiegazione breve), Difficile (3 tentativi e solo i numeri); record separati per ogni difficoltà
- **Comandi:** clicca o tocca − e + per cambiare i valori, poi MANDA IL ROBOT · tastiera: `↑` `↓` per scegliere un valore, `←` `→` per cambiarlo, `Invio` per mandare il robot · `P` pausa

Per giocare apri [`index.html`](index.html) nel browser, oppure scegli il gioco dalla Sala Giochi (`index.html` nella cartella principale).

[← Tutti i giochi](../../README.md)
