# 🤖 Confine di Decisione

Un gioco del genere **IA** in cui il classificatore sei tu. Sul piano ci sono punti di due colori (cerchi gialli e rombi viola) divisi da una regola che non vedi: sposti un confine finché li separa, e poi arriva la prova vera, su sessanta punti nuovi.

- **Il confine:** si sposta trascinando i pallini bianchi. La forma segue quella della regola nascosta, che cambia di livello in livello: una retta (due pallini), una retta piegata (tre pallini), un cerchio (centro e raggio). I due lati si colorano da soli nel modo che va meglio con gli esempi
- **Addestramento:** in alto vedi quanti esempi il tuo confine mette dalla parte giusta; quelli dalla parte sbagliata sono cerchiati di rosso
- **La prova:** VERIFICA fa arrivare sessanta punti nuovi, generati dalla stessa regola e senza errori: conta solo la percentuale di quelli che finiscono dalla parte giusta. Dopo la prova si vede anche la regola vera, tratteggiata
- **Il rumore:** qualche esempio ha il colore sbagliato, e più si va avanti più ce ne sono. Piegare il confine per accontentarli tutti dà un bel voto sull'addestramento e uno brutto sui dati nuovi: è il sovradattamento, e il gioco lo chiama per nome
- **La soglia:** la percentuale da raggiungere parte dall'80, 85 o 88% e sale di un punto ogni due livelli, fino al 96%. Sotto la soglia si perde uno degli errori concessi e il livello riparte con dati nuovi
- **Punti:** 200 × livello · 30 per ogni punto percentuale sopra la soglia · 500 dal 97% in su
- **Difficoltà:** Facile (dati quasi puliti, più esempi, soglia dall'80%, 4 errori concessi), Normale (qualche etichetta sbagliata, dall'85%, 3 errori), Difficile (pochi esempi e rumorosi, dall'88%, 3 errori); record separati per ogni difficoltà
- **Comandi:** trascina i pallini col mouse o col dito e premi VERIFICA · tastiera: `Tab` sceglie il pallino, le frecce lo spostano (con `Maiusc` di un pixel alla volta), `Spazio` verifica · `P` pausa

Per giocare apri [`index.html`](index.html) nel browser, oppure scegli il gioco dalla Sala Giochi (`index.html` nella cartella principale).

[← Tutti i giochi](../../README.md)
