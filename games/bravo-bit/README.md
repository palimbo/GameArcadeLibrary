# 🤖 Bravo, Bit!

Un gioco del genere **IA** sull'apprendimento per rinforzo: nessuno spiega cosa fare, arriva solo un premio (o un rimprovero) ogni tanto, e chi impara deve capire da solo a che cosa era dovuto. A differenza degli altri giochi del genere, qui il tempo scorre: Bit fa una mossa al secondo.

- **Bit:** un cucciolo robot che fa una mossa dopo l'altra, scelta a caso: siede, salta, gira, abbaia, e più avanti dà la zampa. In testa ha una tabella: per ogni mossa appena fatta, quanto è propenso a farne ognuna delle altre subito dopo. All'inizio sono tutte uguali
- **Il biscotto:** dato mentre Bit fa una mossa, rende quella mossa più probabile dopo quella che l'ha preceduta, e un po' anche le due mosse prima
- **Il «no»:** dato mentre Bit fa una mossa, la rende molto meno probabile dopo quella che l'ha preceduta. Serve quando Bit comincia bene il numero e poi sbaglia il seguito. Una cosa sola per mossa: biscotto oppure «no»
- **Il numero:** una mossa sola nei primi due livelli, poi due di fila, poi tre. Deve riuscire un certo numero di volte prima che finiscano le mosse a disposizione. I biscotti e i «no» sono contati
- **La testa di Bit:** le barre mostrano in ogni momento con che probabilità farà ognuna delle mosse adesso; quella che servirebbe è incorniciata
- **Punti:** 250 × livello · 30 per ogni mossa avanzata · 40 per ogni biscotto o «no» avanzato
- **Difficoltà:** Facile (12 biscotti e 12 «no», Bit va piano, 4 errori concessi), Normale (9 e 9, 3 errori), Difficile (7 e 6, Bit va svelto); record separati per ogni difficoltà
- **Comandi:** `Spazio` o `→` per il biscotto, `N` o `←` per il «no» · oppure i due pulsanti · `P` pausa

Per giocare apri [`index.html`](index.html) nel browser, oppure scegli il gioco dalla Sala Giochi (`index.html` nella cartella principale).

[← Tutti i giochi](../../README.md)
