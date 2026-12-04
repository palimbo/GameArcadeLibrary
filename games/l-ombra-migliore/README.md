# L'Ombra Migliore

Un gioco del genere **IA** sulla riduzione di dimensioni: com'è possibile guardare dati con troppe dimensioni, e cosa si perde schiacciandoli.

- **Come si gioca:** una nuvola di punti e una retta che passa dal centro. Ruotala trascinando una delle due estremità: ogni punto proietta la sua ombra sulla retta (i quadratini). Quando l'angolo ti convince, FISSA L'ANGOLO. Il verdetto mostra l'angolo migliore (tratteggiato verde) e quanto ci sei andato vicino
- **I tre obiettivi:** *varianza* (le ombre devono restare più sparse possibile: conservano più informazione, è l'idea della PCA), *separazione* (due o tre gruppi colorati devono restare distinti sulla retta) e un *compromesso* tra i due. Nei livelli con le anomalie e con i gruppi che stanno uno sopra l'altro si vede che la direzione con più varianza non è sempre quella più utile
- **Punti:** fino a 500 per nuvola secondo la vicinanza al massimo (al quadrato), 150 oltre il 99%, per 1 più 0,1 a nuvola, per 1, 1,3 o 1,7; sotto la soglia i punti calano e si perde una vita
- **Difficoltà:** Facile (indicatore a barra dal massimo, basta l'80%), Normale (solo il valore, serve il 90%), Difficile (niente numeri, serve il 95%); record separati per ogni difficoltà
- **Comandi:** trascina un'estremità della retta · tastiera: `←` `→` per ritoccare (con `Maiusc` a passi più grandi), `Invio` per fissare · `P` pausa

Per giocare apri [`index.html`](index.html) nel browser, oppure scegli il gioco dalla Sala Giochi (`index.html` nella cartella principale).

[← Tutti i giochi](../../README.md)
