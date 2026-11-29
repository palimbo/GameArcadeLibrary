# 🤖 Fermati in Tempo

Un gioco del genere **IA** sull'overfitting e sull'early stopping. A differenza della maggior parte dei giochi del genere, qui conta il tempismo: un tasto solo, al momento giusto.

- **L'allenamento:** un grafico si disegna da solo, da 11 epoche al secondo nel primo livello fino a 22. In viola c'è l'errore sui dati d'allenamento, che scende sempre; in giallo quello sui dati di prova, che la rete non ha mai visto: scende, tocca un minimo e poi risale, perché la rete comincia a imparare a memoria invece di capire
- **Il tremolio:** la curva gialla è misurata su pochi dati, quindi trema, e sempre di più con i livelli. Un minimo vero si riconosce solo dopo averlo passato, quando la curva ha davvero ricominciato a salire. A Facile si vede anche la media mobile delle ultime cinque epoche
- **Lo STOP:** fermando l'allenamento si tiene la rete com'è in quel momento. Compaiono la curva vera senza tremolio, l'epoca migliore e la bontà dello stop: 100% al minimo, 0% se la rete è peggio di come sarebbe a fine allenamento. Se nessuno la ferma l'allenamento arriva in fondo
- **I livelli:** quattro allenamenti ciascuno, con reti che imparano in fretta o con calma. Uno stop sotto la soglia richiesta costa uno degli errori concessi
- **Punti:** fino a 300 per allenamento, in proporzione alla bontà, moltiplicati per 1 + 0,25 × livello · 200 (moltiplicati allo stesso modo) se la bontà è almeno del 97% · 100 × livello se tutti e quattro gli allenamenti del livello sono fermati bene
- **Difficoltà:** Facile (soglia 75%, media mobile visibile, 4 errori concessi), Normale (82%, 3 errori), Difficile (88%, curve più nervose, 3 errori); record separati per ogni difficoltà
- **Comandi:** `Spazio`, `Invio`, un clic o un tocco ovunque per fermare e per andare avanti · `P` pausa

Per giocare apri [`index.html`](index.html) nel browser, oppure scegli il gioco dalla Sala Giochi (`index.html` nella cartella principale).

[← Tutti i giochi](../../README.md)
