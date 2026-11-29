# 🤖 Generazioni

Un gioco del genere **IA** sugli algoritmi genetici: si prova, si tengono i migliori, si mescolano, e qualche errore di copia porta qualcosa di nuovo. Qui la selezione la fai tu, a occhio.

- **Il modello:** in alto c'è la bestiolina da ottenere. Ogni bestiolina è disegnata dai suoi geni, ognuno con otto valori: taglia, colore, spine e forma (larga o alta); dal terzo livello anche gli occhi, dal quinto le zampe
- **L'incrocio:** sotto c'è una nidiata di otto. Scegli due genitori e premi INCROCIA: i genitori restano e nascono sei figli, che prendono ogni gene dall'uno o dall'altra a caso. Conviene scegliere due che, insieme, abbiano quello che serve: uno del colore giusto, l'altra con le spine giuste
- **Le mutazioni:** una volta su cinque un gene scatta di un valore in più o in meno. È un fastidio, ma è anche l'unico modo per ottenere quello che nessuno dei due genitori ha
- **L'obiettivo:** arrivare, entro un numero contato di generazioni, a una bestiolina abbastanza vicina al modello (la distanza si misura in scatti di gene). Finite le generazioni si perde uno degli errori concessi. In basso resta la stirpe: le coppie scelte a ogni generazione
- **Punti:** 300 × livello · 100 per ogni generazione avanzata · 300 per la copia esatta
- **Difficoltà:** Facile (14 generazioni, margine di 3 scatti, la somiglianza di ogni bestiolina è scritta in percentuale, 4 errori concessi), Normale (12 generazioni, margine di 2, si giudica a occhio, 3 errori), Difficile (10 generazioni, margine di 1); generazioni e margine calano con i livelli
- **Comandi:** clicca o tocca due bestioline, poi INCROCIA · tastiera: frecce, `Spazio` per scegliere, `Invio` per incrociare · `P` pausa

Per giocare apri [`index.html`](index.html) nel browser, oppure scegli il gioco dalla Sala Giochi (`index.html` nella cartella principale).

[← Tutti i giochi](../../README.md)
