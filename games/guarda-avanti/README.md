# 🤖 Guarda Avanti

Un gioco del genere **IA** sulla ricerca nell'albero delle mosse, il modo in cui i programmi di scacchi sceglievano cosa giocare: minimax e potatura.

- **L'albero:** in alto ci sei tu, che devi scegliere una mossa. Sotto ogni mossa ci sono le risposte dell'avversario, e in fondo i finali: numeri da 1 a 9, coperti. Tu prendi sempre il più alto, l'avversario ti lascia sempre il più basso. Dal quinto livello l'albero ha tre piani: tu, l'avversario, di nuovo tu
- **Gli sguardi:** toccando un finale lo scopri, ma gli sguardi sono contati e non bastano per tutti
- **Quello che si sa:** ogni nodo mostra cosa si può già dire del suo valore con i finali scoperti: «?», «al più 4», «almeno 6», «3–7», «= 5». Una mossa è sicura quando il suo minimo garantito non è più battibile dalle altre
- **La potatura:** se una risposta dell'avversario vale già al più 2 e un'altra tua mossa ne garantisce 5, guardare il resto di quel ramo è uno spreco. I rami che non possono più cambiare niente vengono tratteggiati
- **La mossa:** scegli una delle mosse in alto e premi GIOCA. Si scopre tutto, si vede la linea che la partita avrebbe seguito e vinci se la tua mossa porta al miglior risultato possibile. Si può giocare anche prima di aver finito gli sguardi, o senza certezza
- **Punti:** 200 × livello · 60 per ogni sguardo avanzato
- **Difficoltà:** Facile (sguardi per l'85% dei finali, 4 errori concessi), Normale (70%, 3 errori), Difficile (58%); gli sguardi calano con i livelli
- **Comandi:** clicca o tocca i finali, poi una mossa e GIOCA · tastiera: `←` `→` per spostarsi, `↑` `↓` per passare dai finali alle mosse, `Invio` · `P` pausa

Per giocare apri [`index.html`](index.html) nel browser, oppure scegli il gioco dalla Sala Giochi (`index.html` nella cartella principale).

[← Tutti i giochi](../../README.md)
