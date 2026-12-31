# Strumenti

Script per chi lavora sulla raccolta. Si lanciano dalla cartella principale del repository con Node; quelli che aprono un browser usano Playwright.

| Comando | A cosa serve |
| --- | --- |
| `node tools/verifica.mjs` | Controlla che la raccolta sia coerente; va lanciato prima di ogni commit. Verifica che ogni gioco abbia cartella, pagina, copertina 640×360, scheda, voce nella Sala Giochi e trofei, e che le chiavi dei record non si ripetano. Controlla anche che i numeri nella Sala Giochi e nel README tornino e che l'elenco dei giochi sia aggiornato |
| `node tools/sala-test.mjs` | Prova nel browser la pagina della Sala Giochi: ricerca, scheda di un gioco, schede e generi, preferiti, recenti, gioco a caso, sfida del giorno, copia dei progressi e profili di «Chi gioca?» (schermate in `.prove/`). Va lanciato dopo ogni modifica alla pagina |
| `node tools/indice-giochi.mjs` | Ricostruisce l'elenco dei giochi nel README a partire da `index.html` |
| `node tools/foto-sala.mjs` | Rifà `hall.png`, lo screenshot della Sala Giochi in cima al README |
| `node tools/artefatto.mjs` | Prepara in `.artefatto/` la copia della Sala Giochi da pubblicare come artefatto (vedi `CLAUDE.md`): copertine raccolte in fogli e giochi piccoli raccolti in pochi file |
| `node tools/artefatto.mjs --confronta <elenco>` | Confronta quella copia con l'elenco dei file dell'artefatto e dice che cosa pubblicare e che cosa togliere |
| `node tools/app-isola.mjs` | Rifà la versione installabile (app per telefono, funziona offline) di *L'Isola dei Gatti* in `app/isola-dei-gatti/`, dal gioco della sala: va lanciato dopo ogni modifica al gioco (`verifica.mjs` se ne accorge) |
| `node tools/vesper-unisci.mjs` | Rifà la pagina di *Approdo su Vesper* (`games/approdo-su-vesper/index.html`) dai suoi sorgenti in `src/approdo-su-vesper/`: `pagina.html` con una riga `@@ file` per ogni pezzo (stile, modelli, animazioni e il codice in `js/`, nell'ordine). Il gioco resta un solo file senza dipendenze; con `--controlla` dice solo se la pagina corrisponde ai sorgenti (`verifica.mjs` lo controlla) |
| `node tools/vesper-test.mjs [nomi] [--parte k/n]` | I test automatici di *Approdo su Vesper* (`tools/vesper-test/*.test.mjs`): aprono il gioco in un browser vero col gancio `#prova` e controllano avvio e zone, base, livelli, solaio, comodità, rover, campi e telefono. Con dei nomi lancia solo quei file (`base rover`). Su GitHub li lancia il workflow `.github/workflows/test-vesper.yml` a ogni pull request che tocca il gioco, divisi fra quattro macchine che lavorano insieme: con `--parte k/n` gira solo la k-esima delle n parti, e i file si dividono secondo i secondi che impiegano (in `tools/vesper-test/tempi.json`; un file nuovo che lì manca conta 15 secondi per test). Se i test crescono troppo, si aggiunge una macchina nel workflow |
| `node tools/vesper-bilancia.mjs [partite] [--senza-bottega]` | Partite simulate dell'economia di *Approdo su Vesper*: un bot raccoglie, fa missioni e incarichi, segue gli eventi, costruisce e sale di era con le regole vere della pagina (le legge con `VESPER.rules()`), e il tempo è contato a parte. Stampa a che minuto arriva ogni era, rispetto agli obiettivi in `OBIETTIVI`, dove va il tempo, cosa ha frenato e cosa avanza. Quando gli mancano titanio o ambra il bot li compra alla Bottega di ORA (con `--senza-bottega` no), e il resoconto dice quanti cristalli ci ha speso. Da lanciare quando si cambiano costi, requisiti delle ere o ricompense; il test `bilancia` controlla che le ere restino negli obiettivi |
| `node tools/app-vesper.mjs` | Rifà la versione installabile di *Approdo su Vesper* in `app/approdo-su-vesper/`, sempre dal gioco com'è adesso (le icone solo se mancano, o con `--icone`). Su GitHub la rifà da sola il workflow `.github/workflows/app-vesper.yml` a ogni modifica del gioco sul ramo principale; `verifica.mjs` se ne accorge se è rimasta indietro |
| `node tools/nuovo-gioco/crea.mjs <id> <prefisso> "<Titolo>" [sfondo] [colore] [ombra]` | Crea `games/<id>/index.html` dal modello |
| `node tools/nuovo-gioco/prova.mjs <id>` | Prova il gioco in un browser vero: al computer (Invio, pausa, «Termina partita»), sul telefono in verticale (tocchi, pulsante di pausa) e dalla Sala Giochi. Le schermate finiscono in `.prove/` |
| `node tools/nuovo-gioco/integra.mjs <scheda.json>` | Inserisce un gioco finito in Sala Giochi, trofei, imprese e README, e scrive la sua scheda `games/<id>/README.md` |
| `node tools/nuovo-gioco/rimuovi.mjs <id>` | Toglie un gioco da tutto (cartella compresa) |
| `tools/vesper-modelli/` | Gli script Blender (Python) che modellano e animano i personaggi di *Approdo su Vesper*, e quelli che li mettono nella pagina: vedi il suo [README](vesper-modelli/README.md) |

## Come nasce un gioco

1. `crea.mjs` copia `tools/nuovo-gioco/modello.html`. È un gioco piccolo ma completo («prendi le stelle con il cesto») che rispetta già tutte le regole della sala: difficoltà, record, menu, pausa, imprese, tocco, schermo verticale e orizzontale. Poi si riscrive il gioco tenendo quelle regole (sono in `CLAUDE.md`).
2. Si prova il gioco a mano e con `prova.mjs`. Il controllo sul cabinato passa solo dopo l'integrazione.
3. Si fa la copertina: `games/<id>/cover.jpg`, uno screenshot JPEG 640×360 di un momento di gioco.
4. Si scrive la scheda JSON, sul modello di `tools/nuovo-gioco/scheda-esempio.json`, e si lancia `integra.mjs`. Nella scheda, `trophies` sono le soglie di bronzo (qualsiasi difficoltà), argento (Normale o Difficile) e oro (Difficile); `feats` sono le tre imprese, nella forma `[id, nome, descrizione]`. Per un gioco da telefonino (scheda **Telefonino** della sala, per esempio un idle con salvataggio) si aggiunge `"phone": true`: il gioco va in quella scheda e i bollini «Nuovo» delle due schede restano separati.
5. Si rifà lo screenshot della sala con `foto-sala.mjs`, così il README mostra il gioco nuovo.
6. Si lancia `verifica.mjs` e poi si fa il commit.
