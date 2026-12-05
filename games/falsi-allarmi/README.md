# Falsi Allarmi

Un gioco del genere **IA** sulla soglia di un classificatore e sul costo degli errori.

- **Come si gioca:** in ogni scenario ci sono 300 casi, tra veri (rossi) e normali (azzurri), ordinati per il punteggio che un classificatore ha dato loro. La linea gialla è la soglia: tutto quello a destra fa scattare l'allarme. Trascinala e osserva la tabella: *presi* (casi veri segnalati), *falsi allarmi*, *persi* (casi veri non segnalati) e *ok*. Poi FISSA LA SOGLIA
- **Cosa insegna:** un classificatore non è giusto o sbagliato: dà un punteggio, e la soglia decide quanti falsi allarmi accettare per non perdere i casi veri. La soglia giusta dipende da quanto costa ciascun errore e da quanto è raro quello che cerchi: con un incendio non visto che costa sei volte un falso allarme si abbassa la soglia; con lo spam raro e le mail vere che costano più dello spam che passa si alza
- **Il giudizio:** la vicinanza si misura sul costo atteso (non sui 300 casi di questa partita, che ballano), tra il costo minimo possibile e quello di segnalare tutto o niente. Il verdetto mostra la soglia migliore (tratteggio verde) e perché
- **Punti:** fino a 500 per scenario secondo la vicinanza (al quadrato), 150 oltre il 99%, per 1 più 0,1 a scenario, per 1, 1,3 o 1,7; sotto la soglia i punti calano e si perde una vita
- **Difficoltà:** Facile (tabella, costo e barra di vicinanza, basta l'80%), Normale (tabella e costo, serve il 90%), Difficile (solo la tabella, serve il 95%); record separati per ogni difficoltà
- **Comandi:** trascina la linea gialla · tastiera: `←` `→` per ritoccare (con `Maiusc` a passi più grandi), `Invio` per fissare · `P` pausa

Per giocare apri [`index.html`](index.html) nel browser, oppure scegli il gioco dalla Sala Giochi (`index.html` nella cartella principale).

[← Tutti i giochi](../../README.md)
