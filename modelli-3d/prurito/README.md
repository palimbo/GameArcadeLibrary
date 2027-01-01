# Prurito!: modelli 3D e sprite

I modelli low-poly di [Prurito!](../../games/prurito/) si fanno in Blender, usato come modulo Python (`pip install bpy`, versione 5.3), solo con Cycles su CPU. Il gioco non carica file 3D: usa gli sprite già renderizzati, che stanno dentro la sua pagina. Gli invitati sono marionette: il canvas monta i pezzi attorno alle giunture. Movimenti, scie, cerchietto, archi dell'anteprima, tendaggi, festoni e carta del giornale li fa il canvas.

| File | Cosa fa |
| --- | --- |
| `costruisci.py` | Costruisce i modelli, li esporta in `.glb` e fa `modelli.png` e `scena.png` |
| `sprite.py` | Li renderizza su sfondo trasparente, con le ancore e le misure delle giunture |
| `atlante.py` | Fa le toppe di facce e occhi, impacchetta in pagine WebP da al più 2048 × 2048 px, avvisa se uno sprite è tagliato o se il rosso del prurito compare altrove, e fa il foglio di controllo |
| `inserisci.py` | Mette tutto in base64 nel blocco `<script type="text/plain" id="prurito-sprite">` di `games/prurito/index.html` |

```sh
python modelli-3d/prurito/sprite.py        # con il Python di Blender; i gruppi si possono lanciare insieme
python3 modelli-3d/prurito/atlante.py      # serve Pillow, non Blender
python3 modelli-3d/prurito/inserisci.py    # avvisa sopra 1,4 MB
```

`sprite.py` accetta i gruppi `corpi`, `teste` (o `teste1` e `teste2`, metà per uno), `braccia`, `prurito`, `oggetti`, `valletto`, `giraffa`, `sala`, `cerimonie`, `giornale`, anche filtrati (`teste:contessa`). Le immagini intermedie vanno in `.prove/prurito-sprite/`: dopo ogni modifica guarda `foglio.png`. Variabili: `CAMPIONI` (36), `FILI`, `USCITA`; per l'atlante `Q_ATLANTE` (84) e `Q_ALFA` (80).

## Misure

La vista è di fronte, con un invitato ogni 1,30 unità. Un'unità è alta 92 punti in verticale (360 × 640, piedi a y = 512, si vedono tre invitati) e 78 in orizzontale (640 × 360, piedi a y = 334, si vedono tutti). Fianchi, nasi e spalle sono gli stessi numeri del motore: se cambiano, cambiano insieme.

## Giunture senza gradini

- Il collo fa parte del busto e la testa ci si appoggia sopra: può inclinarsi senza aprire un buco.
- Le gonne sono renderizzate con il busto come sagoma che buca (`is_holdout`) e si disegnano sopra il busto; i pantaloni invece sotto.
- Il braccio c'è in tre versioni: `braccio-` intero, dietro al corpo; `davanti-` senza contorno alla spalla, sopra al corpo; `polpa-` senza contorno esterno, per ultimo, che copre la linea del gomito.
- La luce è simmetrica: braccio e testa si specchiano senza che si noti.
- Facce e occhi sono toppe: contengono solo i pixel diversi dalla testa composta e hanno la stessa ancora.

Ordine di una figura: velo della sposa, `braccio-` dei due lati, gambe e busto (con la gonna: busto e gambe), borsa o medaglie, schizzi, braccio sinistro specchiato, `spallina-` o impermeabile, parrucca della contessa, testa, toppa, corona. Quando i corpi di tutta la fila sono fatti, si disegna il braccio destro di ciascuno: `davanti-`, oggetto, mano, avambraccio, `polpa-`, `spallina-`. Se l'avambraccio è nudo o ha il guanto lungo va fra `davanti-` e oggetto.

## Il blocco `#prurito-sprite`

```
{ atlanti: [{ w, h, src }],
  misure:  { invitati: { chi: { anca, collo, sx, sz, kb, kt, w, naso, fianco, mano, nuda, gonna, ... } }, L1, L2, ... },
  sprite:  { nome: { x, y, w, h, a?, q, ax, ay } } }
```

`a` = pagina (0 se manca); `q` = pixel per unità del modello; `ax`, `ay` = ancora in pixel dell'immagine. `anca` è l'altezza della giuntura dei fianchi; `collo` e (`sx`, `sz`) partono da lì; `L1` e `L2` (moltiplicati per `kb`) sono braccio e avambraccio.

`chi` è `generale`, `contessa`, `vescovo`, `soprano`, `marchese`, `sposa`, `direttrice`, `guardia`, `paggetto`, `zia`; gli oggetti sono `brocca`, `calice`, `vaso`, `torta`, `calamaio`, `budino`, `tromba`, `petardo`, `ventaglio`, `piumino`.

| Sprite | Ancora | Note |
| --- | --- | --- |
| `busto-<chi>`, `gambe-<chi>` | giuntura dei fianchi; terra | |
| `testa-<chi>` | giuntura del collo | di tre quarti verso destra: si specchia |
| `faccia-<chi>-<colpito/furioso/ridente>`, `occhi-<chi>-<avanti/dietro/giu/naso/chiusi>` | come la testa | toppe |
| `coda-contessa`, `coda-sposa` | `perno` sopra il collo | ciondolano in ritardo |
| `medaglie`, `borsa` | dove sono appese | `misure.medaglie` e `misure.borsa` |
| `braccio-<chi>`, `davanti-<chi>`, `polpa-<chi>`, `spallina-<generale/guardia>` | spalla | pendono in giù |
| `avambraccio-<chi>`, `guanto-<chi>` | gomito | |
| `mano-<regge/gratta>-<tinta>` | polso | la tinta è `misure.invitati.<chi>.mano`; coi guanti `avorio_4` |
| `impermeabile` | giuntura dei fianchi | uno per tutti: si allarga con `w` e si allunga con `collo` |
| `prurito-<corre/aspetta/spaventato>-<1..4>` | centro | tutti larghi circa un'unità |
| `oggetto-<oggetto>` | base | `presa` = dove lo stringe la mano, `centro` = attorno a cosa gira in volo |
| `mini-<oggetto>` | centro | contorno grosso, per la striscia |
| `schizzo-<bagnato/sporco/spavento/solletico>`, `corona`, `paletta` | centro; base; manico | |
| `valletto-<porta/porge>` | fra i piedi | di spalle; `vassoio` = dove poggia l'oggetto |
| `giraffa-corpo`, `giraffa-collo`, `testa-giraffa`, `faccia-giraffa-<faccia>` | terra; base del collo; collo | |
| `parete`, `pavimento` | centro, a terra | moduli da 2,60 unità; la parete parte a 0,595 |
| `cornice`, `pedana` | centro, a terra | solo la metà sinistra: l'altra si specchia |
| `banco`, `arco`, `trono`, `leggio`, `macchina-foto`, `applique` | base | `banco.piano` ed `espone` = dove sta il pezzo all'asta |
| `giornale-testata`, `giornale-foto` | centro | `foto` = misura del riquadro |
