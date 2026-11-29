# 🤖 Pesi e Soglie

Un gioco del genere **IA** sul mattone di cui sono fatte le reti neurali. Un neurone artificiale moltiplica ogni ingresso per un peso, somma tutto e si accende se la somma arriva alla sua soglia. Qui pesi e soglie si regolano a mano, finché l'uscita fa quello che dice la tabella.

- **I ritocchi:** ogni scatto di un peso (da −3 a +3) o di una soglia (da −4 a +4) è un ritocco, e i ritocchi sono contati. Si parte sempre con i pesi a zero e le soglie a uno: tutto spento. Finiti i ritocchi si perde uno degli errori concessi e la lezione riparte da capo
- **La tabella:** una riga per ogni combinazione degli ingressi, con la somma che arriva al neurone, cosa deve fare l'uscita e cosa fa adesso. Toccando una riga la si vede scorrere nella rete: i fili che portano segnale si accendono, e sopra ogni neurone compare la sua somma
- **Le lezioni:** E, O, NON-E, la maggioranza su tre ingressi, poi regole a sorpresa. Alla sesta lezione arriva l'O esclusivo, che nessun neurone da solo può imparare: da lì compaiono le reti, con due neuroni nascosti (A e B) che alimentano quello d'uscita, e nella tabella si vede cosa fanno A e B riga per riga
- **Il margine:** lezione dopo lezione i ritocchi di scorta diminuiscono, fino a restare quasi solo quelli necessari
- **Punti:** 300 × livello · 50 per ogni ritocco avanzato · 600 se non ne sprechi nessuno
- **Difficoltà:** Facile (tanti ritocchi di scorta, 4 errori concessi), Normale (ritocchi contati, 3 errori), Difficile (quasi nessun ritocco di troppo); record separati per ogni difficoltà
- **Comandi:** clicca o tocca un peso o un neurone per sceglierlo, poi `−` e `+` · tastiera: `←` `→` per scegliere, `↑` `↓` per regolare · `P` pausa

Per giocare apri [`index.html`](index.html) nel browser, oppure scegli il gioco dalla Sala Giochi (`index.html` nella cartella principale).

[← Tutti i giochi](../../README.md)
