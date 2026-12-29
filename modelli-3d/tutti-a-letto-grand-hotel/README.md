# Tutti a Letto al Grand Hotel: modelli 3D e sprite

I modelli low-poly di [Tutti a Letto al Grand Hotel](../../games/tutti-a-letto-grand-hotel/) si fanno in Blender, usato come modulo Python (`pip install bpy`, versione 5.3), solo con Cycles su CPU. Il gioco non carica file 3D: usa gli sprite già renderizzati, che stanno dentro la sua pagina. Tappeto, onde, lembo, ombre, tacche, rombi della cresta e lancette dell'orologio li disegna il gioco.

| File | Cosa fa |
| --- | --- |
| `costruisci.py` | Costruisce i modelli, li esporta in `.glb` e fa `modelli.png` e `scena.png` |
| `sprite.py` | Li renderizza su sfondo trasparente con ancore e punti, e fa le quattro ali intere nei due versi |
| `atlante.py` | Impacchetta in pagine WebP da al più 2048 × 2048 px, mette il bordo scuro e avorio alle frecce e un filo chiaro agli ospiti, scrive `sprite.json` e il foglio di controllo |
| `inserisci.py` | Mette tutto in base64 nel blocco `<script type="text/plain" id="tappetone-sprite">` di `games/tutti-a-letto-grand-hotel/index.html` |

```sh
python modelli-3d/tutti-a-letto-grand-hotel/sprite.py        # i gruppi si possono lanciare insieme
python3 modelli-3d/tutti-a-letto-grand-hotel/atlante.py      # serve Pillow, non Blender
python3 modelli-3d/tutti-a-letto-grand-hotel/inserisci.py    # avvisa sopra 1,3 MB
```

`sprite.py` accetta i gruppi `ospiti`, `ambrogio`, `porte`, `oggetti`, `segni`, `ali`, anche filtrati (`ali:terme-o`). Le immagini intermedie vanno in `.prove/letto-sprite/`: dopo ogni modifica guarda `foglio.png`. Variabili: `CAMPIONI` (40), `FILI` (processori per lancio), `USCITA`, `GREZZI`, `Q_ATLANTE` (88), `Q_ALFA` (80), `Q_ALI` (88).

## L'inquadratura

Sempre 55 gradi sopra l'orizzonte. Gli sprite sciolti sono ortografici, a 62 punti del canvas per unità. Le ali usano la stessa proiezione del gioco (`VISTE` in `sprite.py`, uguale nel modulo `Scena` della pagina: se si cambia una, si cambia anche l'altra). Le coordinate del mondo sono `a` di traverso, `l` lungo il corridoio (fila × 1,35, il lembo è a 0) e `z` in altezza.

- **Verticale**: prospettiva leggera, `d = 28 + l·cos55 − z·sin55`, `k = 64·28/d`, `x = 180 + a·k`, `y = 516 − (l·sin55 + z·cos55)·k`. L'ultima fila è all'86% della prima.
- **Orizzontale**: ortografica, `k = 53`, `x = 96 + l·k`, `y = 194 + (a·sin55 − z·cos55)·k`. Non è l'immagine girata: porte, luci e personaggi restano dritti, e le porte di sotto guardano anche loro la camera.

Rispetto ai modelli: tappeto largo 3,8 invece di 3,2, pareti e pavimenti più chiari (`CHIARE`), Ambrogio in sette pose continue invece di tre, una posa «schiena» per gli ospiti che rotolano e una «furioso», l'unica a occhi aperti, per il risveglio generale, quadro del portiere largo e senza spie fisse (da 4 a 7), orologio senza lancette.

## Il blocco `#tappetone-sprite`

```
{ pezzi, atlanti: [{ w, h, src }],
  sprite: { nome: { x, y, w, h, a?, ancoraX, ancoraY, u, punti? } } }
```

`a` = pagina (0 se manca); le prime `pezzi` pagine hanno la trasparenza, le altre sono un'ala ciascuna: si decodifica solo quella che serve. `ancoraX/Y` in px dell'immagine; `u` = px per punto; `punti` in punti dall'ancora.

| Sprite | Ancora | Note |
| --- | --- | --- |
| `<ospite>-disteso/schiena` | bordo davanti, sul tappeto | `punti.dist` = distintivo, `testa` = zeta |
| `<ospite>-in_volo` / `<ospite>-appeso` | centro / mani | da girare nel canvas |
| `<ospite>-furioso` | centro | in piedi, occhi aperti e pugni per aria: solo per il risveglio generale |
| `ambrogio-<v/o>-u0…u6`, `-colpo`, `-ribaltato`, `ambrogio-silenzio` | piedi | `u` = tacca × 2; `punti.mani` stanno alla quota del lembo, `testa` = berretto |
| `berretto-<tamburello/turbante/marinaio/elmo>-<v/o>-<u0/u2/u4/u6/colpo/ribaltato>`, `berretto-<…>-silenzio` | `testa` | già bucati dalla testa |
| `porta-<chiusa/aperta>-<sx/dx/fr>` | soglia | `punti.targa`, `dentro`; `sx` = parete di sinistra, `fr` = orizzontale |
| `piumone-<sx/dx/fr>` | base del piumone | `punti.porta` = soglia; gonfiarlo in altezza |
| `ascensore-chiuso/aperto` | soglia | `punti.a/b` = angoli delle ante |
| `lampadario-normale/piegato` | gancio | `punti.m0…m2` = mani degli appesi |
| `targa-<simbolo>`, `distintivo-<simbolo>` | centro | il distintivo ha 1, 2 o 3 bottoni d'avorio: è il peso |
| `freccia-<stanza/vuota/sbagliata/avanti/lampadario/scale/passa/gira/gira-scale>`, `esclama` | centro | `stanza` e `sbagliata` piegano a destra; `indietro` è `avanti` girata; il verde menta è solo in `stanza` |
| `quadro`, `spia-accesa/spenta`, `orologio`, `carrello`, `vapore`, `zeta` | centro (carrello: ruote davanti; vapore: base) | |
| `ala-<corridoio/terme/transatlantico/castello>-<v/o>` | angolo del canvas | 6 punti di scorta per lato; senza porte, ascensore né tappeto |
