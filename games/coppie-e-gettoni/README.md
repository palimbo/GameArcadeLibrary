# 🤖 Coppie e Gettoni

Un gioco del genere **IA** su come un modello linguistico spezza il testo. Un modello non legge lettere né parole ma gettoni, pezzi di parola costruiti fondendo una dopo l'altra le coppie che compaiono più spesso. Qui il vocabolario si costruisce a mano, su scioglilingua e proverbi.

- **Le fusioni:** la frase parte divisa in lettere. Scegli due gettoni vicini nella stessa parola: tutte le coppie uguali della frase vengono cerchiate, e con FONDI diventano un gettone solo, colorato, che entra nel vocabolario. Un gettone fuso può fondersi ancora («l»+«l», poi «e»+«ll», poi «ell»+«e»)
- **L'obiettivo:** le fusioni sono contate (3 all'inizio, fino a 8). Quando finiscono, la frase deve essere scesa a un certo numero di gettoni. Una coppia che torna sei volte accorcia la frase di sei, ma ogni fusione cambia le coppie che restano, e prendere sempre la più frequente non è sempre la strada migliore
- **Il meglio possibile:** per ogni frase il gioco cerca la sequenza di fusioni che la accorcia di più; l'obiettivo è quel numero più un margine, che cala con i livelli. Se non ci arrivi si perde uno degli errori concessi e arriva una frase nuova
- **Le frasi:** 38 tra proverbi e scioglilingua, sempre più lunghi: da «li vuoi quei kiwi» a «trentatré trentini entrarono a Trento»
- **Punti:** 200 × livello · 40 per ogni gettone sotto l'obiettivo · 500 se è il meglio possibile
- **Difficoltà:** Facile (obiettivo largo, il gioco dice quante volte compare la coppia scelta, 4 errori concessi), Normale (obiettivo stretto, le coppie cerchiate le conti tu, 3 errori), Difficile (solo il meglio possibile); record separati per ogni difficoltà
- **Comandi:** clicca o tocca tra due gettoni vicini, poi FONDI (o di nuovo sulla coppia) · tastiera: `←` `→` per scorrere le coppie, `Invio` per fondere · `P` pausa

Per giocare apri [`index.html`](index.html) nel browser, oppure scegli il gioco dalla Sala Giochi (`index.html` nella cartella principale).

[← Tutti i giochi](../../README.md)
