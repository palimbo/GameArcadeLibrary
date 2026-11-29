# 🤖 Fuori dal Coro

Un gioco del genere **IA** sul riconoscimento delle anomalie: prima si capisce che aspetto ha il normale, poi si guarda chi ne sta troppo lontano. È il modo in cui si scoprono una carta di credito rubata o un pezzo difettoso.

- **La nuvola:** da 30 a 80 punti che seguono una regola (una retta, dei grappoli, un'onda, un anello, un arco, due binari) con un po' di rumore. La distanza di un punto dalla regola si misura in sigma: i punti normali non superano mai 2,2 σ
- **Le anomalie:** da una a quattro per livello, appena fuori da quello che la regola consente. All'inizio sono lontane (5–6 σ), poi sempre più vicine al limite
- **L'accusa:** si tocca il punto sospetto. Se è un'anomalia viene cerchiata; se è un punto normale si perde uno degli errori concessi. Dopo ogni tocco un righello mostra a quanti sigma era quel punto. Ogni quattro livelli torna un errore concesso
- **La regola svelata:** trovate tutte le anomalie, compaiono la regola e la fascia in cui stavano i punti normali
- **Punti:** 100 + 20 × livello per ogni anomalia · 150 se nel livello non accusi nessun innocente
- **Difficoltà:** Facile (la fascia dei punti normali si vede in trasparenza, 5 errori concessi), Normale (la regola va immaginata, 4 errori), Difficile (anomalie più vicine al limite, 3 errori); record separati per ogni difficoltà
- **Comandi:** clicca o tocca un punto · tastiera: frecce per muovere il mirino (con `Maiusc` a passi piccoli), `Invio` per accusare · `P` pausa

Per giocare apri [`index.html`](index.html) nel browser, oppure scegli il gioco dalla Sala Giochi (`index.html` nella cartella principale).

[← Tutti i giochi](../../README.md)
