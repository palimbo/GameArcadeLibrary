# I Buchi non si Tappano: modelli 3D e sprite

I modelli low-poly di [I Buchi non si Tappano](../../games/i-buchi-non-si-tappano/) si fanno in Blender, usato come modulo Python (`pip install bpy`, versione 5.3), solo con Cycles su CPU. Il gioco non carica file 3D: usa gli sprite già renderizzati, che stanno dentro la sua pagina. Cielo, mare lontano, acqua nella stiva, getti, riga rossa del livello massimo, anelli, segni, figurine, pupille e tutto quello che cade dai buchi li disegna il canvas.

| File | Cosa fa |
| --- | --- |
| `costruisci.py` | Costruisce i modelli, li esporta in `.glb` e fa `modelli.png` e `scena.png` |
| `sprite.py` | Li renderizza su sfondo trasparente, a pezzi. Qui cambiano lo scafo (più panciuto), i colori degli interni (più calmi) e gli occhi aperti (bianchi: le pupille le mette il gioco) |
| `atlante.py` | Ritaglia, impacchetta in pagine WebP da al più 2048 × 2048 px, avvisa se uno sprite è tagliato e fa il foglio di controllo |
| `inserisci.py` | Mette tutto in base64 nel blocco `<script type="text/plain" id="navebuca-sprite">` di `games/i-buchi-non-si-tappano/index.html` |

```sh
python modelli-3d/i-buchi-non-si-tappano/sprite.py        # con il Python di Blender; i gruppi si possono lanciare insieme
python3 modelli-3d/i-buchi-non-si-tappano/atlante.py      # serve Pillow, non Blender
python3 modelli-3d/i-buchi-non-si-tappano/inserisci.py    # avvisa sopra 1,2 MB
```

`sprite.py` accetta i gruppi `nave`, `buchi`, `posti`, `gente`, `bestie`, `ospiti`, `mare`, `isole`, `carte`, anche filtrati (`nave:nave-o`, `posti:organetto`): tutto insieme, con quattro processi, prende tre minuti e mezzo; con `CAMPIONI=16`, per una bozza, la metà. Le immagini intermedie vanno in `.prove/navebuca-sprite/`: dopo ogni modifica guarda `foglio.png`. Variabili: `CAMPIONI` (gli sprite della pagina ne hanno 36), `FILI`, `USCITA`.

## Misure

La vista è di fronte, con la camera alzata di 11°. Un'unità del modello vale 100 × `k` punti del canvas. Le posizioni sono quelle del motore (`Motore.DISP`): la nave è disegnata perché ponti, posti e buchi dello scafo cadano lì. Se cambiano, vanno ritoccati `PROFILI`, `CHIGLIA` e i piani in `sprite.py`, e si rifà il gruppo `nave`. In orizzontale i posti si disegnano all'88% e la gente all'80%.

Il nero dei buchi (`#15100E`) è il più scuro dello schermo ed è riservato a loro: contorni, occhi e notte sono blu o verde scuro.

## Il blocco `#navebuca-sprite`

```
{ atlanti: [{ w, h, src }],
  sprite:  { nome: { x, y, w, h, a?, q, k, ax, ay, ... } } }
```

`a` = pagina (0 se manca); `q` = pixel per unità; `k` = grandezza nel gioco; `ax`, `ay` = ancora in pixel dell'immagine. Con `s = 100 * k / q` lo sprite si disegna in `X - ax * s`, `Y - ay * s`, largo `w * s` punti. Le coordinate nei campi in più sono in unità, relative all'ancora e con y verso l'alto.

| Sprite | Ancora | Note |
| --- | --- | --- |
| `nave-<v/o>` | `chiglia`, in punti del canvas | `stiva` = contorno interno della stiva, `ponti` = quote dei pavimenti, in punti del canvas con y verso il basso |
| `orlo-<legno/stoffa/metallo/nuvola/acqua/formaggio/roccia/mano>-<p/g>` | centro | buco piccolo o grande col bordo del materiale bucato; il nero è già dentro |
| `posto-<botte/giacca/pentolone/cannone/pavimento/vela/organetto>-<pieno/vuoto>` | dove sta il buco | `piedi` = punti dall'ancora al ponte, per schiacciarlo senza staccarlo da terra |
| `formaggio-<1/2>` | posto del formaggio | intero (tre buchi) o senza lo spicchio di destra (due) |
| `corpo-<m0/m1/m2>-…`, `corpo-cap-<comanda/monete/guance>` | fra i piedi | `collo` = dove va la testa. Tutti hanno `canta` e `conserte`, `m1` anche `pompa1` e `pompa2` |
| `testa-<m0/m1/m2>-<calma/canta/muso/paura>`, `testa-cap-<calma/felice/paura/muso>` | collo | `occhi` = `[x, y, rx, ry, pupilla]`; manca se gli occhi sono chiusi |
| `pompa-<1/2>` | base | 0,74 unità a destra del marinaio |
| `picchio-<fermo/becca>`, `topo-<1/2>`, `gallina`, `gabbiano` | zampe, centro il gabbiano | il picchio guarda a destra, la gallina a sinistra; `topo-2` dorme |
| `nuvola-<ferma/stupita>`, `balena-<ferma/contenta>`, `pirati-<ferma/smemorata>`, `scoglio-<ferma/sveglio>`, `mongolfiera` | posto dell'ospite | `foro` = dove va il buco |
| `gorgo`, `salvagente`, `cassa`, `stella`, `luna`, `nuvoletta` | centro o base | |
| `onda-<1/2/3>` | in alto a sinistra | strisce ripetibili larghe 360 punti |
| `bandierina-<rosso/giallo/verde/blu/rame/spenta>` | in alto al centro | |
| `mano` | punta del dito | per la mossa consigliata |
| `isola-<mulino/vulcanetto/mercato/campanile/porto/faro>` | base | |
| `carta-<v/o>` | centro | `largo`, `alto` in unità |

## Ordine di disegno

Tre tele: cielo e mare lontano (a bassa nitidezza, una decina di volte al secondo), nave (una volta sola, poi si sposta tutta la tela), e sopra tutto quello che si muove: ospiti e pioggia, vela, gallina, capitana, pompa e marinai, posti, formaggio, getti, acqua, riga rossa, topo, anelli, buchi, cose che cadono, onde davanti e gorgo, segni, isole del bivio, picchio, posti buoni e buco in mano.
