# 🤖 Baricentri

Un gioco del genere **IA** sul clustering con il k-means: l'algoritmo che divide dei dati in gruppi senza che nessuno gli dica quali sono. Non sa che cosa sia un gruppo: sposta solo ogni centro verso la media dei suoi punti, e per questo da dove parte conta moltissimo.

- **La nuvola:** da 40 a 150 punti raccolti in gruppi, e il numero di gruppi da cercare: 2 al primo livello, fino a 6. Con i livelli i gruppi si avvicinano, diventano allungati, di dimensioni diverse, e compaiono punti sparsi
- **I centri:** si piazzano toccando la nuvola e si spostano trascinandoli. Ogni punto si colora col centro più vicino, così si vede subito come verrebbe divisa la nuvola
- **L'algoritmo:** con VIA parte il k-means, un giro ogni mezzo secondo: ogni punto va col centro più vicino, poi ogni centro si sposta nel mezzo dei suoi punti. Si ferma quando nessun punto cambia più gruppo. Restano le scie dei centri e un grafico della dispersione giro per giro
- **La dispersione:** quanto i punti stanno lontani dal loro centro, in media. Il gioco conosce la divisione migliore (la cerca ripartendo molte volte con il k-means++): si vince se l'algoritmo si ferma abbastanza vicino a quella. Altrimenti è un minimo locale: si perde uno degli errori concessi, i cerchi tratteggiati mostrano dove stavano i centri migliori e arriva una nuvola nuova
- **Punti:** 200 × livello · 50 per ogni giro risparmiato sotto i sette · 300 se si arriva proprio al minimo
- **Difficoltà:** Facile (margine del 6% sul minimo, la dispersione si vede già mentre si piazzano i centri, 4 errori concessi), Normale (3%, 3 errori), Difficile (1%); record separati per ogni difficoltà
- **Comandi:** clicca o tocca per piazzare un centro, trascinalo per spostarlo, poi VIA · tastiera: frecce per il mirino, `Spazio` per piazzare o prendere e lasciare un centro, `Invio` per VIA · `P` pausa

Per giocare apri [`index.html`](index.html) nel browser, oppure scegli il gioco dalla Sala Giochi (`index.html` nella cartella principale).

[← Tutti i giochi](../../README.md)
