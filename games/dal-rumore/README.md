# 🤖 Dal Rumore

Un gioco del genere **IA** sui modelli a diffusione, quelli che generano immagini: partono da puro rumore e lo tolgono un passo alla volta finché resta una figura. Qui la figura c'è già, sepolta sotto il rumore, e va riconosciuta.

- **I passi:** l'immagine è una griglia di 24 × 24 quadretti e all'inizio è quasi solo rumore colorato. Ogni passo ne toglie un po': dieci gradini, dall'immagine illeggibile a quella pulita. Il rumore è calcolato come in un modello a diffusione: un po' della figura vera sotto molto rumore, in proporzioni che cambiano a ogni passo
- **La risposta:** sotto ci sono i nomi tra cui scegliere, e si può rispondere in qualsiasi momento. Un nome sbagliato costa uno degli errori concessi e viene cancellato
- **La scorta:** i passi sono contati e valgono per tutte e cinque le immagini del livello: quelli spesi sulla prima mancano all'ultima. Finiti i passi bisogna rispondere con quello che si vede
- **I livelli:** 30 figure (casa, luna, pesce, razzo, fantasma…); i nomi tra cui scegliere passano da 4 a 8 e la scorta di passi cala di uno a ogni livello
- **Punti:** 100 più 40 per ogni passo risparmiato su quell'immagine · 100 × livello · 20 per ogni passo avanzato a fine livello
- **Difficoltà:** Facile (36 passi per cinque immagini, 4 errori concessi), Normale (30 passi, 3 errori), Difficile (24 passi); record separati per ogni difficoltà
- **Comandi:** `Spazio` o il pulsante per togliere rumore · clicca o tocca un nome per rispondere · tastiera: frecce e `Invio`, oppure i tasti `1`–`8` · `P` pausa

Per giocare apri [`index.html`](index.html) nel browser, oppure scegli il gioco dalla Sala Giochi (`index.html` nella cartella principale).

[← Tutti i giochi](../../README.md)
