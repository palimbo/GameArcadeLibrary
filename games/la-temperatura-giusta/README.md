# La Temperatura Giusta

Un gioco del genere **IA** sulla temperatura di campionamento dei modelli linguistici: quanto deve rischiare chi sceglie la prossima parola.

- **Come si gioca:** per ogni frase il modello dà una probabilità a ogni parola candidata (le barre). Tu regoli la **temperatura** (e, in alcune frasi, il **top-p**, che esclude le candidate meno probabili) e poi premi ESTRAI 10: il modello sceglie dieci volte a sorte secondo le probabilità. L'obiettivo cambia: o la risposta giusta (verde) almeno 9 volte su 10, o almeno 5 parole diverse e sensate (blu) con al massimo una parola strana (rossa, e a volte nessuna)
- **Cosa insegna:** la temperatura non rende il modello più intelligente: cambia solo quanto rischia. Bassa per i fatti e per il codice, più alta per le idee, ma con troppo calore escono anche le assurdità. Il top-p taglia la coda improbabile e permette di scaldare senza uscire dai binari
- **Punti:** 300 se l'estrazione riesce, più 300 volte la probabilità di riuscire con quelle impostazioni, più 60 per ogni estrazione avanzata, per 1 più 0,1 a frase, per 1, 1,3 o 1,7
- **Difficoltà:** Facile (6 estrazioni per frase e vedi la probabilità di riuscire), Normale (5 estrazioni, solo le barre), Difficile (4 estrazioni); record separati per ogni difficoltà
- **Comandi:** trascina o clicca le barre, oppure − e +; tastiera: `←` `→` per la temperatura, `↑` `↓` per il top-p, `Invio` per estrarre · `P` pausa

Per giocare apri [`index.html`](index.html) nel browser, oppure scegli il gioco dalla Sala Giochi (`index.html` nella cartella principale).

[← Tutti i giochi](../../README.md)
