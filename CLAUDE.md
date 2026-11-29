# Game Arcade Library

## Dopo ogni merge: aggiornare l'artefatto «Sala Giochi»

La raccolta è pubblicata anche come artefatto: https://claude.ai/artifact/BjDqW2MPpLWZ93fVhS7i3h
Il merge di una pull request aggiorna solo GitHub, non l'artefatto. Ogni volta che fai il merge di una pull request:

1. porta il checkout locale allo stato del ramo principale dopo il merge (`git fetch` e checkout della versione unita);
2. leggi l'artefatto con l'Artifact tool (`action: "read"` sull'URL) prima di ripubblicarlo;
3. prepara la copia pubblicata con `node tools/artefatto.mjs` (scrive in `.artefatto/`, che non va nel repository): la pagina con le copertine prese da `covers.js` (piccole, subito visibili) e da `covers-hd-1.js`…`covers-hd-4.js` (le originali, che le sostituiscono appena arrivano). L'artefatto accetta circa 500 file per versione, quindi i `cover.jpg` dei giochi non si pubblicano più uno per uno;
4. ripubblicalo sullo stesso URL con `root` = la cartella del repository, `file_path` = `.artefatto/index.html` e in `files`: `covers.js` e i `covers-hd-N.js` cambiati (da `.artefatto/`), più tutti i file cambiati dalla pull request tranne i `cover.jpg` (per un gioco nuovo: `games/<id>/index.html`, `shared/trofei.js`, `shared/imprese.js`, e qualunque altro file toccato);
5. di' all'utente che l'artefatto è aggiornato.
