# 🤖 Dimmi con chi vai

Un gioco del genere **IA** sull'apprendimento attivo: etichettare i dati costa, quindi conviene scegliere bene quali far etichettare. Il classificatore è il più semplice che ci sia, il vicino più prossimo: ogni punto prende il colore del punto noto più vicino. Dimmi con chi vai e ti dirò chi sei.

- **La mappa:** sotto c'è una divisione in regioni colorate che non si vede: un semipiano, un disco, una fascia, tre settori, un anello, un'onda, regioni sparse, isole, una scacchiera. Due o tre colori
- **Le domande:** ogni tocco scopre il colore vero di quel punto, che diventa un esempio noto. Subito il classificatore ricolora tutta la mappa: ogni zona prende il colore dell'esempio più vicino
- **La precisione:** la parte di mappa colorata giusta. Il livello finisce appena raggiunge l'obiettivo; se le domande finiscono prima si perde uno degli errori concessi e arriva una mappa nuova. Alla fine di ogni livello compare la mappa vera, con sopra a strisce l'ipotesi del classificatore: dove le due non coincidono si vede subito
- **Le domande contate:** il numero a disposizione si calcola su ogni mappa giocandola con una strategia di riferimento (prima domande sparse, poi sui confini fra colori diversi), con un margine che cala con i livelli. Un «oracolo» che vede la mappa vera dice quante domande sarebbero bastate
- **Punti:** 200 × livello · 60 per ogni domanda avanzata · 300 se ne usi non più dell'oracolo
- **Difficoltà:** Facile (obiettivo 85%, margine largo, 4 errori concessi), Normale (88%, 3 errori), Difficile (91%, margine stretto); record separati per ogni difficoltà
- **Comandi:** clicca o tocca la mappa · tastiera: frecce per il mirino (con `Maiusc` a passi piccoli), `Invio` o `Spazio` per chiedere · `P` pausa

Per giocare apri [`index.html`](index.html) nel browser, oppure scegli il gioco dalla Sala Giochi (`index.html` nella cartella principale).

[← Tutti i giochi](../../README.md)
