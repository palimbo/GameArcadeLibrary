# Il Passo Giusto

Un gioco del genere **IA** sull'ottimizzazione: come si allena una rete scendendo lungo la pendenza dell'errore, e perché il passo conta.

- **Come si gioca:** una mappa a colori dell'errore (verde e scuro è basso, viola è alto), un punto di partenza e un bersaglio sul fondo. Regola il **passo** (learning rate, su scala logaritmica) e, dalla terza valle, il **momentum**, poi premi VIA: il robot scende per quaranta passi e ne vedi il percorso, a pallini. Se arriva al bersaglio hai riuscito
- **Le sei valli:** la ciotola tonda (quasi tutto va bene), la valle stretta (un passo lungo rimbalza, uno corto non arriva), la gola (serve il momentum), la banana (una valle curva dove la pendenza non punta mai al fondo), le buche (minimi locali, serve slancio) e il vento (gradiente rumoroso come con pochi dati: serve prudenza)
- **Cosa insegna:** il passo decide tutto: troppo corto e non arrivi, troppo lungo e rimbalzi o esplodi. Il momentum, una spinta che ricorda la direzione presa, accelera nelle valli strette e scavalca le buche. I dati rumorosi chiedono passi prudenti
- **Punti:** 300 per valle, fino a 250 in più se arrivi in pochi passi, 80 per ogni tentativo avanzato, per 1 più 0,1 a valle, per 1, 1,3 o 1,7
- **Difficoltà:** Facile (5 tentativi e il robot spiega perché è andata male), Normale (4 tentativi, una riga), Difficile (3 tentativi, nessuna spiegazione); record separati per ogni difficoltà
- **Comandi:** trascina le barre o tocca − e + · tastiera: `←` `→` per il passo, `↑` `↓` per il momentum, `Invio` per partire · `P` pausa

Per giocare apri [`index.html`](index.html) nel browser, oppure scegli il gioco dalla Sala Giochi (`index.html` nella cartella principale).

[← Tutti i giochi](../../README.md)
