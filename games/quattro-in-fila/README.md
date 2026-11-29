# 🔴 Quattro in Fila

Il gioco delle pedine che cadono: una griglia blu di 7 colonne per 6 righe, le pedine scendono nella colonna scelta e si fermano sulla prima casella libera. Chi allinea per primo quattro pedine del suo colore, in orizzontale, in verticale o in diagonale, vince.

- **Contro il computer, la serie:** si gioca una partita dopo l'altra finché non perdi (una patta non interrompe la serie). La prima partita la cominci tu col rosso, la seconda il computer, e così via; ogni due vittorie il computer pensa una mossa più avanti
- **Il computer:** cerca le mosse con una ricerca alfa-beta e una valutazione delle file aperte; prende sempre una vittoria e blocca sempre la tua (a Facile ogni tanto si distrae). Facile parte da 2 mosse di profondità, Normale da 4, Difficile da 7
- **In due:** rosso contro giallo sullo stesso schermo, con il conteggio delle vittorie (senza record)
- **Punti:** ogni vittoria vale 1.000, più 40 per ogni mossa sotto le 21 e 200 in più se hai vinto con il giallo (quando comincia il computer); una patta vale 300. Record separati per ogni difficoltà
- **Imprese:** *In diagonale* (vinci con quattro in diagonale), *Tris di vittorie* (vinci tre partite di fila), *Fulmine* (vinci usando al massimo 10 pedine)
- **Comandi:** tocca o clicca una colonna · tastiera: ← → e `Invio` (o `Spazio`), oppure i tasti da `1` a `7` · `P` pausa

Per giocare apri [`index.html`](index.html) nel browser, oppure scegli il gioco dalla Sala Giochi (`index.html` nella cartella principale).

[← Tutti i giochi](../../README.md)
