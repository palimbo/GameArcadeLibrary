# Game Arcade Library

## Dopo ogni merge: aggiornare l'artefatto «Sala Giochi»

La raccolta è pubblicata anche come artefatto: https://claude.ai/artifact/BjDqW2MPpLWZ93fVhS7i3h
Il merge di una pull request aggiorna solo GitHub, non l'artefatto. Ogni volta che fai il merge di una pull request:

1. porta il checkout locale allo stato del ramo principale dopo il merge (`git fetch` e checkout della versione unita);
2. leggi l'artefatto con l'Artifact tool (`action: "read"` sull'URL) prima di ripubblicarlo;
3. prepara la copia pubblicata con `node tools/artefatto.mjs` (scrive in `.artefatto/`, che non va nel repository): la pagina con le copertine raccolte in fogli, che il browser scarica solo quando servono (`copertine/NNN.jpg` quelle piccole, 20 per foglio; `copertine/grandi/NNN.jpg` quelle intere, 12 per foglio), e i giochi sotto i 100 KB raccolti in `giochi/000.json`…`giochi/149.json`. L'artefatto accetta circa 500 file per versione: così ne servono circa 350, e un gioco nuovo cambia solo gli ultimi fogli;
4. chiedi l'elenco dei file dell'artefatto (`list_files`), salvalo in un file così com'è e lancia `node tools/artefatto.mjs --confronta <file>`: rifà la copia e stampa, chiamata per chiamata, i file da pubblicare (`files`, con il percorso su disco) e quelli da togliere (`remove`). Ripubblica sullo stesso URL proprio quelli, una chiamata alla volta e nell'ordine stampato, mettendo `files` e `remove` nella stessa chiamata (256 percorsi al massimo in tutto) e come `base_version` la versione restituita da quella prima: i giochi piccoli **non** si pubblicano più come `games/<id>/index.html`, e `cover.jpg` e `README.md` non si pubblicano mai. Se segnala file che non conosce, guardali prima di toccarli;
5. di' all'utente che l'artefatto è aggiornato.

## Prima di ogni commit

Lancia `node tools/verifica.mjs`: deve rispondere «tutto in ordine». Non lasciare file di prova nelle cartelle dei giochi; le schermate di `tools/nuovo-gioco/prova.mjs` vanno in `.prove/`, che non entra nel repository.

## Approdo su Vesper si scrive in `src/`

Il gioco più grande, `games/approdo-su-vesper/index.html`, si fa dai sorgenti in `src/approdo-su-vesper/` (codice diviso in file sotto `js/`, stile, modelli, animazioni): si modificano quelli e poi si lancia `node tools/vesper-unisci.mjs`, mai la pagina a mano (`verifica.mjs` se ne accorge). Prima di aprire una pull request che lo tocca, `node tools/vesper-test.mjs` deve passare tutto; per una funzione nuova si aggiunge il suo test in `tools/vesper-test/`. Se cambi costi, requisiti delle ere o ricompense, lancia anche `node tools/vesper-bilancia.mjs`: le partite simulate dicono se le ere arrivano ancora nei tempi giusti.

## Creare un gioco nuovo

Il procedimento e gli script sono in `tools/README.md`: si parte da `tools/nuovo-gioco/crea.mjs` e si finisce con `integra.mjs`. Prima di scegliere un gioco, guarda l'elenco completo in `index.html` per non farne un doppione. I giochi sono originali: generi e meccaniche note vanno bene, nomi, personaggi e grafica di giochi esistenti no.

Per la grafica ci sono skill di stile: `.claude/skills/stile-dark-fantasy/` (nel repository: dungeon, torce, bottino) e, fra quelle dell'account, `stile-anime-ghibli`; i giochi da telefonino vanno nella scheda Telefonino con `"phone": true` nella scheda JSON.

Ogni gioco è un unico `games/<id>/index.html` senza dipendenze esterne, in italiano, e segue queste regole (il modello le rispetta già tutte):

- **record** in `localStorage` con la chiave `<prefisso>-best-<difficoltà>`, e `shared/iniziali.js` caricato in fondo con `data-record="<prefisso>-best-"`. Il prefisso non deve essere usato da nessun altro gioco, e lo stesso vale per le altre chiavi, come `<prefisso>-difficulty`;
- **difficoltà** `facile`, `normale` e `difficile`, con un record per ciascuna;
- **menu** in `#overlay`: il pulsante `[data-start]` comincia, `[data-resume]` riprende dopo la pausa. `iniziali.js` aggiunge al menu di pausa «Termina partita» ed «Esci alla Sala Giochi», poi manda l'evento `sala:termina`: il gioco lo ascolta e chiude la partita come un normale game over;
- **imprese**: `window.dispatchEvent(new CustomEvent("sala:impresa", { detail: "<id>" }))` nel momento in cui il giocatore ci riesce;
- **schermo**: canvas 640×360 in orizzontale e 360×640 in verticale. Il gioco va provato in entrambi i modi, con il mouse e con il tocco. Il pulsante di pausa compare solo quando si gioca col tocco, e il testo in alto a destra gli lascia spazio;
- **trofei**: le soglie vengono da partite simulate con un bot quando si può, altrimenti da una stima sulle regole del punteggio; il bronzo dev'essere il più facile da prendere.
