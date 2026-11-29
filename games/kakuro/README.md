# ➕ Kakuro

Le somme incrociate. Le caselle bianche si riempiono con le cifre da 1 a 9; ogni gruppo di caselle bianche in fila, in orizzontale o in verticale, deve dare la somma scritta nella casella nera che lo comincia (in alto a destra la somma della riga, in basso a sinistra quella della colonna), e dentro un gruppo una cifra non si ripete. Una partita è fatta di cinque schemi.

- **Gli schemi:** si creano al momento, mentre si gioca (il prossimo si prepara mentre risolvi quello in corso), quindi sono sempre nuovi. Ognuno si risolve tutto ragionando su un gruppo alla volta, quindi ha una sola soluzione e non serve mai tirare a indovinare
- **Le combinazioni:** sotto lo schema (o accanto) ci sono i modi di fare le somme della casella scelta, tenendo conto delle cifre già messe: per esempio «Riga: 23 in 3 → 6+8+9»
- **Scrivere:** si sceglie una casella bianca e poi una cifra. Si illuminano i due gruppi della casella e le loro somme; un gruppo finito si accende. Con NOTE le cifre diventano piccoli promemoria, che spariscono da soli quando una cifra va al suo posto nello stesso gruppo
- **Gli errori:** una cifra sbagliata si vede in rosso, sparisce dopo un attimo e costa uno degli errori concessi. Finiti gli errori, la partita finisce. AIUTO scrive una cifra che le somme rendono sicura
- **Punti:** per ogni schema, moltiplicati per il suo numero: 500, 2 per ogni secondo sotto il tempo premio (4, 8 o 14 minuti secondo la difficoltà), 300 se non sbagli e non chiedi aiuto, meno 100 per ogni aiuto; alla fine dei cinque schemi 1.000, 2.000 o 3.000 punti (secondo la difficoltà) per ogni errore concesso avanzato
- **Difficoltà:** Facile (griglie 6×6, gruppi fino a 4 caselle, 5 errori concessi), Normale (8×8, gruppi fino a 5, 3 errori), Difficile (10×10, gruppi fino a 6, 3 errori); record separati per ogni difficoltà
- **Imprese:** *Perfetto* (risolvi uno schema senza errori e senza aiuti), *Lampo* (risolvi uno schema in meno di 3 minuti), *Tutti e cinque* (risolvi tutti e cinque gli schemi di una partita)
- **Comandi:** tocca o clicca una casella bianca e poi una cifra · tastiera: frecce per muoversi (saltano alla casella bianca successiva), `1`–`9` per scrivere, `N` note, `Canc` o `0` per cancellare, `H` aiuto · `P` pausa (lo schema si nasconde e il tempo si ferma)

Per giocare apri [`index.html`](index.html) nel browser, oppure scegli il gioco dalla Sala Giochi (`index.html` nella cartella principale).

[← Tutti i giochi](../../README.md)
