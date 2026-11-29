# Super Tris

Il tris al quadrato: nove tris piccoli disposti come le caselle di un tris grande, su una lavagna con i segni al neon.

- **Come si gioca:** tu hai le X e cominci. Fai tris in un quadrato piccolo per conquistarlo (compare una X grande); conquista tre quadrati in fila sulla griglia grande per vincere. Un quadrato pieno senza tris non è di nessuno
- **La regola che cambia tutto:** la casella dove giochi dentro un quadrato piccolo decide il quadrato dove dovrà giocare l'avversario (se giochi nell'angolo in alto a destra, lui deve giocare nel quadrato in alto a destra). Se quel quadrato è già conquistato o pieno, l'avversario può giocare dove vuole. Il quadrato dove si deve giocare è illuminato
- **Il computer:** prima di ogni mossa gioca a caso tante partite nella testa e sceglie la mossa che vince più spesso (ricerca ad albero Monte Carlo): poche a Facile, centinaia a Normale, migliaia a Difficile
- **In due:** X contro O sulla stessa lavagna (senza record)
- **Punti:** vittoria 1.500, più 100 per ogni tris piccolo conquistato e 15 per ogni tua mossa sotto le 40; patta 500 più 60 per tris piccolo; sconfitta 80 per tris piccolo. Record separati per ogni difficoltà
- **Imprese:** *Cinque quadrati* (vinci con almeno cinque tris piccoli), *Partita lampo* (vinci in 20 mosse o meno), *Gran tris* (vinci a Difficile)
- **Comandi:** tocca o clicca una casella · `P` pausa

Per giocare apri [`index.html`](index.html) nel browser, oppure scegli il gioco dalla Sala Giochi (`index.html` nella cartella principale).

[← Tutti i giochi](../../README.md)
