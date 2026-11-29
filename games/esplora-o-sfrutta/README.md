# 🤖 Esplora o Sfrutta

Un gioco del genere **IA** sul dilemma di chi impara per tentativi. Davanti hai qualche leva: ognuna dà una ricompensa con una sua probabilità, che nessuno ti dice. Le tirate sono contate.

- **Il dilemma:** ogni tirata spesa per capire quale leva è buona è una tirata non spesa per incassare, e viceversa. Sotto ogni leva vedi quante volte l'hai tirata e quante ha pagato (per esempio 7/10 e la percentuale): è tutto quello che sai. La barra è più pallida finché i tentativi sono pochi
- **L'obiettivo:** un numero di ricompense da raggiungere prima di finire le tirate, calcolato su quello che renderebbe in media tirare sempre la leva migliore. Sotto l'obiettivo si perde uno degli errori concessi e il livello riparte con leve nuove
- **Il rimpianto:** a fine livello le probabilità vere compaiono come linee tratteggiate, insieme al rimpianto: quante ricompense hai lasciato sul tavolo rispetto alla leva migliore. Se non ce la fai, il gioco dice se hai esplorato troppo o se ti sei fermato sulla leva sbagliata
- **I livelli:** si parte con 3 leve e 40 tirate; ogni due livelli una leva in più, fino a 6. Le probabilità si avvicinano tra loro e l'obiettivo sale piano. In certi livelli (annunciati all'inizio) a metà due leve si scambiano le probabilità: quello che avevi imparato non vale più
- **Punti:** 200 × livello · 40 per ogni ricompensa sopra l'obiettivo · 500 se il rimpianto è quasi zero
- **Difficoltà:** Facile (basta il 68% del massimo, 4 errori concessi, leve ben diverse, il mondo non cambia mai), Normale (76%, 3 errori, il mondo cambia dal settimo livello), Difficile (82%, leve simili, il mondo cambia dal terzo); record separati per ogni difficoltà
- **Comandi:** clicca o tocca una leva per tirarla · tastiera: `1`–`6`, oppure `←` `→` e `Spazio` · `P` pausa

Per giocare apri [`index.html`](index.html) nel browser, oppure scegli il gioco dalla Sala Giochi (`index.html` nella cartella principale).

[← Tutti i giochi](../../README.md)
