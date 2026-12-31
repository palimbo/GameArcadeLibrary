# La Coperta è Corta: modelli 3D e sprite

I modelli low-poly di [La Coperta è Corta](../../games/la-coperta-e-corta/) si fanno in Blender, usato come modulo Python (`pip install bpy`, versione 5.3), solo con Cycles su CPU. Il gioco non carica file 3D: usa gli sprite già renderizzati, che stanno dentro la sua pagina. L'orlo della coperta, le pieghe, le ombre, i gradi di freddo, i bordini, i brividi e le sagome tratteggiate li fa il canvas.

| File | Cosa fa |
| --- | --- |
| `costruisci.py` | Costruisce i modelli, li esporta in `.glb` e fa `modelli.png` e `scena.png` |
| `sprite.py` | Li renderizza su sfondo trasparente, con le ancore, e scrive le ancore delle pose |
| `atlante.py` | Impacchetta in pagine WebP da al più 2048 × 2048 px, ricava i contorni, confronta in grigio gli stati di freddo e fa il foglio di controllo |
| `inserisci.py` | Mette tutto in base64 nel blocco `<script type="text/plain" id="copertacorta-sprite">` di `games/la-coperta-e-corta/index.html` |

```sh
python modelli-3d/la-coperta-e-corta/sprite.py        # con il Python di Blender; i gruppi si possono lanciare insieme
python3 modelli-3d/la-coperta-e-corta/atlante.py      # serve Pillow, non Blender
python3 modelli-3d/la-coperta-e-corta/inserisci.py    # avvisa sopra 1,3 MB
```

`sprite.py` accetta i gruppi `coperta`, `corpi`, `parti`, `braccia`, `teste`, `segnali`, `fondi`, `oggetti`, anche filtrati (`fondi:nave`). Le immagini intermedie vanno in `.prove/coperta-sprite/`: dopo ogni modifica guarda `foglio.png`. Variabili: `CAMPIONI` (40), `FILI`, `USCITA`.

## Misure

La vista è a piombo e 1 unità vale 100 punti del canvas. Il letto è 300 × 360 punti con l'origine al centro del materasso e y verso i piedi; le spalle stanno a y = −105. Sono le stesse misure del motore: se cambiano, cambiano insieme.

## Due luci

Quello che nel gioco gira o si specchia (coperta, dormienti, chi arriva, mani) è illuminato a piombo, così resta giusto a ogni angolo; l'ombra, sempre verso il basso a destra, la disegna il canvas. Le stanze sono renderizzate due volte, `v` in piedi e `o` col letto di traverso e i cuscini a sinistra, con la luna sempre da in alto a sinistra: in orizzontale non si gira lo sprite verticale.

## Il freddo

Spalle, braccia e piedi hanno tre stati con la stessa sagoma: `-0` caldo, `-1` lilla, `-2` azzurro coi cristalli di brina. Il canvas sfuma dall'uno all'altro in nove gradi. Gli stati si distinguono anche in grigio: `atlante.py` stampa il contrasto di ognuno.

## Il blocco `#copertacorta-sprite`

```
{ atlanti: [{ w, h, src }],
  sprite: { nome: { x, y, w, h, a?, ancoraX, ancoraY, u } },
  pose: { chi: { posa: { spalle: [x, y, gradi], piedi: [...], testa: [...] } } },
  contorni: { nome: [[x, y], …] } }
```

`a` = pagina (0 se manca); `ancoraX/Y` in px dell'immagine; `u` = px per unità, quindi un punto vale `u / 100` px. `pose` è in punti del letto e gradi del canvas, per la posa dritta; `contorni` è in punti dall'ancora: `figura-<chi>-<posa>`, `spalle-<chi>`, `piedi-<chi>`.

`chi` è `nonno`, `zia`, `papa`, `bambina`, `cane`; `posa` è `disteso`, `rannicchiato`, `traverso`; `posto` è `baita`, `tenda`, `nave`, `castello`.

| Sprite | Ancora | Note |
| --- | --- | --- |
| `coperta-<patchwork/rombi/quadri/pecore/agrumi>` | centro | senza orlo: lo disegna il canvas sul bordo esatto |
| `nappa` | angolo della coperta | punta in su |
| `lembo` | metà dell'orlo | in su = verso la coperta |
| `tronco-<chi>-<posa>`, `braccia-<chi>-<posa>-<0..2>` | il posto, all'altezza delle spalle | il cane non ha `braccia` |
| `spalle-<chi>-<0..2>`, `piedi-<chi>-<0..2>` | centro della parte | il punto che il motore controlla |
| `testa-<chi>-<dorme/brivido/offeso>` | centro del viso | |
| `arrivo-<chi>` | centro | visto da dietro, cammina in su |
| `mano-<prende/tira>-<chi>` | il palmo | con la manica del suo pigiama; il cane ha la zampa |
| `sogno-<pecora/dolce/barca/osso>`, `starnuto-<1/2>` | centro | la scritta la mette il canvas |
| `spiffero` | in alto al centro | |
| `fondo-<posto>-<v/o>` | centro del letto | di notte, con il letto, senza finestra |
| `finestra-<posto>-<notte/alba>` | metà del davanzale | per `nave` anche `-<0..2>`, le onde |
| `lume-<0/1>`, `lanterna-<0/1>` | base | spento, acceso |
