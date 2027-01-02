# Tutto Cade sul Pancione: modelli 3D e sprite

I modelli low-poly di [Tutto Cade sul Pancione](../../games/tutto-cade-sul-pancione/) si fanno in Blender, usato come modulo Python (`pip install bpy`, versione 5.3), solo con Cycles su CPU. Il gioco non carica file 3D: usa gli sprite già renderizzati, che stanno dentro la sua pagina. Cielo, nuvole, aloni, scie, numeri, pupille, palpebre, contorno delle pance e frecce li disegna il canvas.

| File | Cosa fa |
| --- | --- |
| `costruisci.py` | Costruisce i modelli, li esporta in `.glb` e fa `modelli.png` e `scena.png` |
| `sprite.py` | Li renderizza su sfondo trasparente, a pezzi. Qui ci sono anche i modelli che servono solo agli sprite: luna park lontano, festone, quattordici regali, interno della tana |
| `atlante.py` | Ritaglia, impacchetta in pagine WebP da al più 2048 × 2048 px, avvisa se uno sprite è tagliato e fa il foglio di controllo |
| `inserisci.py` | Mette tutto in base64 nel blocco `<script type="text/plain" id="pancione-sprite">` di `games/tutto-cade-sul-pancione/index.html` |

```sh
python modelli-3d/tutto-cade-sul-pancione/sprite.py        # con il Python di Blender; i gruppi si possono lanciare insieme
python3 modelli-3d/tutto-cade-sul-pancione/atlante.py      # servono Pillow e numpy, non Blender
python3 modelli-3d/tutto-cade-sul-pancione/inserisci.py    # avvisa sopra 1,2 MB
```

`sprite.py` accetta i gruppi `corpi`, `teste1`, `teste2`, `ghiro`, `cose`, `cielo`, `regali`, `casa`, anche filtrati (`teste1:orsa`). Le immagini intermedie vanno in `.prove/pancione-sprite/`: dopo ogni modifica guarda `foglio.png`. Variabili: `CAMPIONI` (gli sprite della pagina ne hanno 36), `FILI`, `USCITA`.

## Misure

La vista è di fronte; chi sta seduto è inclinato di 12° verso la camera. Nel gioco un'unità vale 43,9 punti del canvas (`Motore.UNITA`) nei due orientamenti. Il posto di un animale nel motore è il centro della sua pancia a peso 20: il piede del cuscino sta 47 punti sotto. A peso 20, cuscino e segni compresi, ogni animale sta in 43 punti per lato, 76 sopra e 51 sotto il suo posto (il colibrì, quando frulla, sporge di altri due punti).

L'interno della tana è disegnato a misura di schermo, 100 punti per unità: se cambiano i posti delle nicchie (`CASA` in `sprite.py`) si rifà il gruppo `casa`.

## Il blocco `#pancione-sprite`

```
{ atlanti: [{ w, h, src }],
  sprite:  { nome: { x, y, w, h, a?, q, ax, ay, ... } } }
```

`a` = pagina (0 se manca); `q` = pixel per unità; `ax`, `ay` = ancora in pixel dell'immagine: lo sprite si disegna in `X - ax * U / q`, largo `w * U / q` punti. Le coordinate nei campi in più sono in unità, con y verso l'alto.

| Sprite | Ancora | Note |
| --- | --- | --- |
| `corpo-<animale>` | dove si siede | il canvas lo allarga e lo allunga col peso |
| `pancia-<animale>` | centro | raggio 1, senza contorno: il contorno è un'ellisse disegnata sotto, così resta sottile a ogni peso |
| `mano-<orsa/oca/tricheco/elefantina>`, `piede-<tutti tranne pitone>`, `ala-colibri` | centro, base, spalla | quelli di destra; i sinistri si specchiano |
| `testa-<animale>-<calma/fame/sazio/dorme/sorpresa>` | centro della testa | `calma`, `fame` e `sorpresa` non hanno le pupille: `occhi` = `[x, y, raggio]` (l'altro occhio è a -x), `pelle` = colore delle palpebre |
| `gobba`, `proboscide-<giu/alzata>`, `linguetta` | base della gobba, centro della testa | |
| `ghiro-<planata/palla/seduto/gonfio>`, `ghiro-planata-<felice/fiero>` | punto di rotazione (planata, palla), base (seduto, gonfio) | in planata il muso punta in basso; `coda` = `[x, y, gradi]` dell'attaccatura |
| `coda-<0…3>` | attaccatura | da dritta a piegata di 92°; dall'altra parte si specchia |
| `guance-<planata/seduto>-<1/2/3>`, `guance-gonfio-3` | come il ghiro di quella posa | già ritagliate dietro a muso e zampe |
| `cosa-<ghianda/calda/riccio/biscotto/goccia/uovo/sedia/ombrellone/teiera/tazza/stellina>` | centro | `calda` è la ghianda dorata |
| `cuscino-<0/1/2>`, `cuscino-bersaglio`, `lucine` | centro della base | `lucine` va sopra al cuscino di chi è il giù; `lampade` = i posti dei bagliori |
| `impronta` | centro | chi è stato il giù per ultimo |
| `tana` | centro | `lampade`, `finestra`, `porta` |
| `luna-<assonnata/sveglia/sorride>` | centro | |
| `lontano-<ruota/tendone/giostra>`, `festone` | base, capo di sinistra | `lampade` = `[x, y, colore]` |
| `regalo-<animale>-<1/2>`, `petali` | base, centro | i petali girano sopra a `regalo-colibri-2` |
| `casa-<v/o>` | intera tela | in punti del canvas, y verso il basso: `nicchie` (centro e altezza della mensola), `nw`, `nh`, `tappeto`, `lampade` |

Ordine di un animale: cuscino, lucine, impronta o biscotto, gobba, ali, corpo, contorno della pancia, pancia, numero, piedi, mani, testa, occhi, linguetta, proboscide. Ordine della scena: sulla tela di sotto cielo, nuvole, luna park e festoni; su quella di sopra luna, alone del giù, tana, animali, anello e mucchio, strade, cose che cadono, biscotti lanciati, ghiro, avviso, schegge, targhette.
