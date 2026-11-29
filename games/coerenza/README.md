# 🤖 Coerenza

Il gioco che Claude ha pensato per sé: niente riflessi, niente orologio, niente spazio da attraversare. Solo celle, quattro simboli (A, B, C, D, in quest'ordine) e una lista di vincoli scritti in formule, che devono essere veri tutti insieme.

- **Come si gioca:** dai un simbolo a ogni cella e premi GENERA: la risposta viene giudicata tutta insieme e torna la tensione, cioè quanti vincoli sono falsi. A tensione zero si passa al livello dopo, con più celle e più vincoli; le generazioni sono contate
- **I vincoli:** `03=07` (stesso simbolo), `03≠07` (simboli diversi), `03<07` (il primo viene prima), `#B{01,04,09}=2` (tra quelle celle, esattamente due B), `03=C→07=A` (se… allora…), `≠{02,05,08}` (tutte diverse)
- **Per Claude:** il tasto PER CLAUDE copia la partita in un testo da incollare in una chat con Claude; la sua risposta si riporta nel gioco
- **Difficoltà:** Facile (8 generazioni, e dopo ognuna vedi i vincoli falsi e le celle coinvolte), Normale (5 generazioni, vedi quali vincoli sono falsi), Difficile (3 generazioni, torna solo il numero)
- **Comandi:** clicca o tocca una cella per cambiarle simbolo · `P` pausa

Per giocare apri [`index.html`](index.html) nel browser, oppure scegli il gioco dalla Sala Giochi (`index.html` nella cartella principale).

[← Tutti i giochi](../../README.md)
