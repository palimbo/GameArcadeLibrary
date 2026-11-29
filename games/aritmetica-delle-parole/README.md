# 🤖 Aritmetica delle Parole

Un gioco del genere **IA** sugli embedding, il modo in cui un modello linguistico rappresenta le parole: come punti in uno spazio, dove le parole simili stanno vicine e anche le differenze hanno un senso. È il famoso «re − uomo + donna = regina».

- **La mappa:** da 12 a 23 parole di un mondo (famiglie e titoli, paesi e capitali, animali e cuccioli, mestieri e attrezzi, paesi e lingue), disegnate come punti con l'etichetta. Le coppie (Italia e Roma, Francia e Parigi…) sono separate più o meno dallo stesso spostamento, con un po' di rumore che cresce con i livelli. Intorno ci sono altre parole dello stesso mondo: Milano, Lione, corona, stalla…
- **La domanda:** A − B + C, per esempio Roma − Italia + Francia. Si parte da C e si fa lo stesso spostamento che porta da B ad A; poi si tocca la parola più vicina al punto d'arrivo, che è la risposta del modello
- **Le trappole:** il modello non sa cosa sia Parigi, sa solo dove sta. A volte vicino al punto d'arrivo c'è un'altra parola, e la risposta giusta è quella, non quella che vorrebbe il significato. Dopo ogni risposta si vede lo spostamento rifatto da C, la croce del punto d'arrivo e la parola più vicina
- **I livelli:** cinque domande ciascuno, su un mondo di parole diverso a ogni livello; con i livelli crescono le parole sulla mappa, il rumore e le trappole (fino a tre su cinque)
- **Punti:** 50 + 25 × livello per ogni risposta giusta · 100 per ogni trappola evitata · 150 × livello se il livello è senza errori
- **Difficoltà:** Facile (la freccia da B ad A si vede, 5 errori concessi), Normale (la freccia si vede, 3 errori), Difficile (nessuna freccia, 3 errori); record separati per ogni difficoltà
- **Comandi:** clicca o tocca una parola, poi di nuovo per andare avanti · tastiera: frecce per spostarsi tra le parole, `Invio` per rispondere e per andare avanti · `P` pausa

Per giocare apri [`index.html`](index.html) nel browser, oppure scegli il gioco dalla Sala Giochi (`index.html` nella cartella principale).

[← Tutti i giochi](../../README.md)
