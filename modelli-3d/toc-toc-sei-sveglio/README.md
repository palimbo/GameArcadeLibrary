# Toc Toc, Sei Sveglio?: modelli 3D e sprite

I modelli low-poly di [Toc Toc, Sei Sveglio?](../../games/toc-toc-sei-sveglio/) si fanno in Blender, usato come modulo Python (`pip install bpy`, versione 5.3), solo con Cycles su CPU. Il gioco non carica file 3D: usa gli sprite già renderizzati, che stanno dentro la sua pagina. La luce del guscio, il suo orlo, i segni dei quattro colpi, il cartello, il cielo dell'alba e tutti i movimenti li fa il canvas.

| File | Cosa fa |
| --- | --- |
| `costruisci.py` | Costruisce i modelli, li esporta in `.glb` e fa `modelli.png` e `scena.png` |
| `sprite.py` | Li renderizza su sfondo trasparente, con le ancore |
| `atlante.py` | Impacchetta in pagine WebP da al più 2048 × 2048 px, stampa quanto si somigliano le ombre e fa il foglio di controllo |
| `inserisci.py` | Mette tutto in base64 nel blocco `<script type="text/plain" id="toctoc-sprite">` di `games/toc-toc-sei-sveglio/index.html` |

```sh
python modelli-3d/toc-toc-sei-sveglio/sprite.py        # con il Python di Blender; i gruppi si possono lanciare insieme
python3 modelli-3d/toc-toc-sei-sveglio/atlante.py      # serve Pillow, non Blender
python3 modelli-3d/toc-toc-sei-sveglio/inserisci.py    # avvisa sopra 1,2 MB
```

`sprite.py` accetta i gruppi `guscio`, `ombre`, `figurine`, `io`, `fratello`, `uova`, `serpente`, `nuvole`, `legni`, `alba`, `albero`, `uccellini`, anche filtrati (`alba:nido`). Le immagini intermedie vanno in `.prove/toctoc-sprite/`: dopo ogni modifica guarda `foglio.png`. Variabili: `CAMPIONI` (40), `FILI`, `USCITA`.

## Misure

La vista è di fronte. Ogni sprite ha una misura naturale in punti del canvas (360 × 640 o 640 × 360): protagonista alto 82, fratello 80 col ciuffo dritto, 58 punti per unità il primo e 70 il secondo, 46 il serpente, 78 l'albero. Il guscio in cui si gioca è 500 × 600 con il centro in (180, 396) in verticale e 620 × 430 con il centro in (250, 220) in orizzontale. Sono le stesse misure del motore: se cambiano, cambiano insieme.

## Pezzi che si montano senza gradini

Ciuffo e carattere del fratello, e il serpente sul ramo, sono renderizzati con davanti il corpo (o il ramo) come sagoma che buca (`is_holdout`), dalla stessa vista: si disegnano sopra, con la stessa ancora, e il bordo coincide. Il ramo si allunga tagliandolo dal basso; le tacche sono sprite a parte, una per gradino della difficoltà.

Le ombre sono sfocate già nello sprite e di un colore solo, perché nel gioco non si usano né `shadowBlur` né filtri. Falco e gatto, i pericoli, hanno le punte attorno: si riconoscono anche senza colori. Nelle caselle (`mini-`) le punte diventano una stella piena dietro la sagoma, che si legge anche a 24 punti.

## Il blocco `#toctoc-sprite`

```
{ atlanti: [{ w, h, src }],
  sprite: { nome: { x, y, w, h, a?, q, ax, ay } } }
```

`a` = pagina (0 se manca); `q` = pixel per punto; `ax`, `ay` = ancora in pixel dell'immagine. Uno sprite si disegna largo `w / q` punti con l'ancora nel punto voluto.

`chi` è `falco`, `gatto`, `mamma`, `pioggia`, `luna`; `faccia` è `sicuro`, `dubbioso`, `confuso`, `spaventato`, `felice`, `dorme`; `ciuffo` è `dritto`, `storto`, `floscio`.

| Sprite | Ancora | Note |
| --- | --- | --- |
| `vene-<v/o>`; `nido-notte`; `fronda` | centro; base; attaccatura | fondo fermo, sopra la luce fatta dal canvas |
| `crepa-<1..5>` | dove parte, sul guscio | se ne aggiunge una alla volta |
| `ombra-<chi>`, `ombra-civetta` | centro | |
| `figura-<chi>`, `mini-<chi>` | centro | per la nuvoletta e per la tavoletta |
| `dove-<sinistra/sopra/destra>`, `minidove-…` | centro | l'ovetto col lato scuro |
| `io-<fermo/becco/ala/zampa/schiena>` | fra le zampe | di schiena, una posa per colpo |
| `fratello-<faccia>`, `fratello-ciglia` | fra le zampe | `ciglia` è il battito |
| `ciuffo-<ciuffo>`, `ciuffo-<ciuffo>-fifone` | attaccatura | 54,25 punti sopra le zampe |
| `carattere-<fifone/chiacchierone/poeta>`, `sognatore-<faccia>`, `testardo-<faccia>`, `cuculo` | fra le zampe | sopra la faccia |
| `uovo-<fratello/cuculo>-<retro/fronte>` | base | il pulcino va in mezzo |
| `mezzo-<fratello/mio/cuculo>-<sotto/sopra>` | base; metà dell'orlo rotto | |
| `ramo`, `tacca`, `tacca-viva`, `nidino`, `fogliolina`, `rondella` | asse del ramo o centro | |
| `serpente-<ascolta/sale/scivola/dorme>` | asse del ramo, alla tacca | |
| `nuvola-<v/o/verde>`, `bolla-<1/2>`, `bolla-verde-<1/2>` | centro | |
| `tavoletta`, `casella`, `casella-viva`, `zona`, `zona-viva` | | in nove pezzi: bordo di 13, 11 e 17 punti |
| `parte-<becco/ala/zampa/schiena>`, `uovetto-<intero/rotto>` | centro | |
| `nido-alba-<retro/fronte>`, `abbraccio` | centro del nido | i due pulcini vanno fra retro e fronte |
| `tronco`, `radici`, `ramo-nato-<1..3>` | asse del tronco | una pagina di tronco è alta 561,6 punti e porta 12 rami |
| `uccellino-<cannella/miele/ruggine/crema/celeste/pesca>-<zitto/canta>` | fra le zampe | |
