# 🤖 La Domanda Giusta

Un gioco del genere **IA** sugli alberi di decisione e sull'informazione. Tra le figure sullo schermo ce n'è una segreta, e per trovarla hai un numero contato di domande da sì o no.

- **Le domande:** sul colore (gialla, rossa, azzurra, verde), sulla forma (cerchio, quadrato, triangolo, stella) e, più avanti, su altre caratteristiche: grande, piena, col puntino, con l'anello. A ogni risposta le figure che non corrispondono si spengono
- **I bit:** una domanda che divide esattamente a metà le figure rimaste vale un bit; una che ne riguarda poche quasi sempre ne vale molto meno. Dopo ogni risposta il gioco dice quanti bit ha dato, e una barra mostra l'informazione raccolta su quella che serve (3 bit per 8 figure, 4,6 per 24). I colori e le forme non sono distribuiti in modo uniforme: la domanda buona va cercata contando
- **Tentare:** toccando due volte una figura si chiede «è questa?». Costa una domanda come le altre
- **I livelli:** 8 figure all'inizio, poi 12, 16, 20 e 24, con una caratteristica in più a ogni salto. Le domande a disposizione sono quelle che servono al giocatore perfetto nel caso peggiore più qualcuna di scorta, e la scorta cala ogni tre livelli. Finite le domande si perde uno degli errori concessi e il livello riparte con figure nuove
- **Punti:** 250 × livello · 100 per ogni domanda avanzata · 400 se la trovi nel minimo possibile
- **Difficoltà:** Facile (tre domande di scorta, 4 errori concessi), Normale (due di scorta, 3 errori), Difficile (una di scorta, poi nessuna); record separati per ogni difficoltà
- **Comandi:** clicca o tocca una domanda · due tocchi su una figura per tentare · tastiera: frecce per scegliere la domanda, `Invio` per farla · `P` pausa

Per giocare apri [`index.html`](index.html) nel browser, oppure scegli il gioco dalla Sala Giochi (`index.html` nella cartella principale).

[← Tutti i giochi](../../README.md)
