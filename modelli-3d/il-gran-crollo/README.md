# Il Gran Crollo: modelli 3D e sprite

I modelli low-poly di [Il Gran Crollo](../../games/il-gran-crollo/) si fanno in Blender, usato come modulo Python (`pip install bpy`, versione 5.3), solo con Cycles su CPU. Il gioco non carica file 3D: usa gli sprite già renderizzati, che stanno dentro la sua pagina. Le tessere invece sono disegnate dal gioco.

| File | Cosa fa |
| --- | --- |
| `costruisci.py` | Costruisce i modelli, li esporta in `.glb` e fa `modelli.png` e `scena.png` |
| `sprite.py` | Li renderizza su sfondo trasparente, con ancore, punti e ombre a parte, e rende le quattro sale intere nei due orientamenti |
| `atlante.py` | Impacchetta in pagine WebP da al più 2048 × 2048 px, smorza gli arredi che non contano, scrive `sprite.json` e il foglio di controllo |
| `inserisci.py` | Mette tutto in base64 nel blocco `<script type="text/plain" id="grancrollo-sprite">` di `games/il-gran-crollo/index.html` |

```sh
python modelli-3d/il-gran-crollo/sprite.py        # le sale sono la parte lenta: un paio di minuti l'una
python3 modelli-3d/il-gran-crollo/atlante.py      # serve Pillow, non Blender
python3 modelli-3d/il-gran-crollo/inserisci.py    # avvisa sopra 1,3 MB
```

`sprite.py` accetta i gruppi `bersagli`, `ostacoli`, `topo`, `mano`, `gente`, `sale`, anche filtrati (`sale:mappe-o`) e lanciati insieme. Le immagini intermedie vanno in `.prove/grancrollo-sprite/`: dopo ogni modifica guarda `foglio.png`. Variabili: `CAMPIONI` (36), `USCITA`, `GREZZI`, `Q_ATLANTE` (92), `Q_ALFA` (92), `Q_SALE` (91).

Peso: 99 sprite in nove pagine, circa **0,96 MB** incorporati.

## L'inquadratura

Ortografica, 70 gradi dall'alto, con la pianta allungata di 1/sen 70: un punto (x, y) del tavolo cade esattamente dove dice il motore, e un'altezza `z` sale di `0,342 z`. Un'unità del modello è 60 punti del canvas. La luce viene da sinistra: le ombre vanno a destra e un poco in su.

Il tavolo misura 328 × 350 punti. In verticale (360×640) il punto (x, y) è in (16 + x, 78 + y); in orizzontale (640×360) in (14 + 350 − y, 16 + x). In orizzontale il tavolo è girato, ma gli oggetti restano dritti: per questo `ponte`, `libro`, `cartone` e `scalino` hanno le versioni `-v` e `-o`.

## Il blocco `#grancrollo-sprite`

```
{ animazioni, atlanti: [{ w, h, src }],
  sprite: { nome: { x, y, w, h, a?, ancoraX, ancoraY, u, punti?, lungo? } } }
```

`animazioni` = nome senza numero e i suoi fotogrammi in fila; `a` = pagina dell'atlante (0 se manca; 1-8 = le sale, una per orientamento: si decodifica solo quella che serve); `ancoraX/Y` in px dell'immagine; `u` = px per punto del canvas; `punti` in punti dall'ancora; `lungo` = lunghezza nominale del volume o della scatola, per metterli in fila.

| Sprite | Ancora | Note |
| --- | --- | --- |
| `gong/campanella/grammofono-fermo/suona` | centro della base | contorno chiaro: sono i bersagli |
| `mappamondo-1…6` | centro della base | la rotazione; fermo = 1 |
| `ponte-v/o` | centro a terra | piano a 24 punti, capi a 12; sotto passa il topo |
| `libro-v/o-1…7`, `cartone-v/o-1…2` | centro a terra | i muri; `cartone` nell'Archivio |
| `scalino-v/o-1…3` | centro a terra | 62 × 22, alto 8: si stira sulla misura del tavolo |
| `feltro` | centro | 90 × 60,9: si stira e, in orizzontale, si gira |
| `pila`, `tazza`, `calamaio`, `telescopio`, `scatola` | centro della base | arredi, smorzati |
| `topo-dx/sx/su/giu-1/2`, `topo-sorpreso`, `topo-dorme`, `orma` | centro del corpo | |
| `mano-posa/aperta` | punta delle dita | si gira attorno alle dita |
| `medusa-silenzio/concentrata/soffia/orecchie/esulta/disperata` | vita | va tagliata dal bordo del tavolo |
| `intera-silenzio/esulta`, `direttore-sorpreso/severo` | piedi | per le schermate |
| `lampada-1…3` | base | 3 = piena; `punti.luce` = centro dell'alone |
| `timbro-buono/rotto`, `stella` | centro | |
| `soffio` | a sinistra, dove nasce | |
| `ombra-<nome>` | come lo sprite | a bassa risoluzione, da disegnare sotto |
| `sala-<lettura/mappe/osservatorio/archivio>-<v/o>` | angolo del canvas | 14 punti di scorta per lato, per lo scossone |

## Le sale

Pareti, pavimento, tavolo e mobili sono **un'immagine sola** per sala e orientamento, senza giunte. In verticale il terzo basso resta libero per i pulsanti, in orizzontale la fascia destra.

## Le tessere

Sono prismi di 16,2 × 5,1 × 31 punti disegnati nel canvas: tre facce preparate una volta sola per serie e livello di luce, e deformate con una trasformazione. L'angolo di caduta è continuo e si ferma dove la tessera tocca la successiva. Le serie sono `legno`, `avorio`, `libro` e `pianoforte`, più l'oro.
