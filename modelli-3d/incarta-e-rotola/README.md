# Incarta e Rotola: modelli 3D e sprite

I modelli low-poly di [Incarta e Rotola](../../games/incarta-e-rotola/) si fanno in Blender, usato come modulo Python (`pip install bpy`, versione 5.3), solo con Cycles su CPU. Il gioco non carica file 3D: usa gli sprite già renderizzati, che stanno dentro la sua pagina. La scatola, le capriole, i fogli che si alzano, tutte le ombre a terra, il pulsante e le orme li disegna il canvas.

| File | Cosa fa |
| --- | --- |
| `costruisci.py` | Costruisce i modelli, li esporta in `.glb` e fa `modelli.png` e `scena.png` |
| `sprite.py` | Li renderizza su sfondo trasparente, con ancore e punti |
| `atlante.py` | Impacchetta in pagine WebP da al più 2048 × 2048 px, vela le pareti, confronta in grigio le fantasie e fa il foglio di controllo |
| `inserisci.py` | Mette tutto in base64 nel blocco `<script type="text/plain" id="incarotola-sprite">` di `games/incarta-e-rotola/index.html` |

```sh
python modelli-3d/incarta-e-rotola/sprite.py        # con il Python di Blender; i gruppi si possono lanciare insieme
python3 modelli-3d/incarta-e-rotola/atlante.py      # serve Pillow, non Blender
python3 modelli-3d/incarta-e-rotola/inserisci.py    # avvisa sopra 1,3 MB
```

`sprite.py` accetta i gruppi `trame`, `cose`, `banconi`, `pareti`, `gente`, `oggetti`, anche filtrati (`gente:sposa`). Le immagini intermedie vanno in `.prove/incarta-sprite/`: dopo ogni modifica guarda `foglio.png`. Variabili: `CAMPIONI` (40), `FILI`, `USCITA`.

## La vista del bancone

Un punto (x, y, z) in caselle, con x a destra, y che si allontana e z in alto, finisce sullo schermo in

```
X = X0 + u (x − 0,22 z)        Y = Y0 − u (0,88 y + 0,475 z)        u = punti per casella
```

È la vista obliqua di `scena.png`, ma più ripida (61,6 gradi invece di 55) e con la scatola larga 0,90 invece di 0,96: così la scatola copre il 43% della casella che ha dietro invece del 65%. Gli stessi quattro numeri sono in `sprite.py` e nel codice del gioco: se cambiano, cambiano insieme. Gente, pareti e oggetti sono visti di fronte, da 6 gradi più in alto.

## La scatola non ha fotogrammi

`faccia-<fantasia>` è la trama quadrata di una faccia, vista a piombo e senza una direzione della luce. Il canvas la stende con un'affinità sulle facce visibili del cubo, girate come dice il motore: in una vista senza prospettiva è esatto, quindi niente trame storte o a specchio.

## I banconi sono 3 × 3

`bancone-<posto>` ha nove caselle. `colonne` e `righe` sono le larghezze in pixel delle tre strisce: ripetendo quella di mezzo si compone qualunque misura. Va composto a pixel interi e poi rimpicciolito tutto insieme, altrimenti si vedono le giunte.

## Il blocco `#incarotola-sprite`

```
{ atlanti: [{ w, h, src }],
  sprite: { nome: { x, y, w, h, a?, ancoraX, ancoraY, u, punti?, colonne?, righe?, raggio?, alto? } } }
```

`a` = pagina (0 se manca); `ancoraX/Y` in px dell'immagine; `u` = px per unità del modello (una casella per le cose del bancone); `punti` in unità dall'ancora, x a destra e y in giù.

| Sprite | Ancora | Note |
| --- | --- | --- |
| `faccia-<cartone/righe/pallini/stelle/foglie/quadri/oro>` | nessuna | quadrata, arriva al bordo |
| `cartellino-<le stesse>` | centro | fantasia ingrandita, lato 1: si disegna largo 0,32 caselle |
| `ritaglio-<fantasia>`, `marmellata-<1/2>`, `tappetino-<orario/antiorario>` | centro della casella | |
| `trasportatore-<0-3>-<0/1>` | centro della casella | 0 su, 1 destra, 2 giù, 3 sinistra; due fotogrammi |
| `barattolo-<colla/matite/spago/forbici>` | centro della base | `raggio` e `alto` servono all'ombra |
| `fiocco-<spento/acceso>`, `oro-in-su` | centro | `oro-in-su` sta accanto al fiocco a Difficile |
| `fiocco-scatola` | centro della base della scatola | già bucato dalla scatola larga 0,90 |
| `bancone-<bottega/mercatino/posta/soffitta>` | centro | vedi sopra |
| `parete-<posto>` | centro in basso | un periodo di 360 punti, si ripete senza giunte |
| `calogera-<guarda/indica/esulta/mani-nei-capelli>`, `corriere-<aspetta/suona/parte>` | base | `corriere-suona` non ha il campanello: `punti.mano` |
| `campanello` | la mano | lo scuote il canvas |
| `cliente-<marinaio/sposa/bambino/professore/cuoco/signora>` | base | `volto-<cliente>-<attesa/meraviglia>` ha la stessa ancora e va disegnato sopra |
| `rocchetto-<0-3>` | mozzo | 0 pieno, 3 vuoto |
| `carrellino` | base | `punti.piano` |
| `sorpresa-<nome>`, `mensola` | base | `mensola.punti.posto0…15` |
