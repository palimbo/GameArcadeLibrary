# Sotto il Pollice: modelli 3D e sprite

I modelli low-poly di [Sotto il Pollice](../../games/sotto-il-pollice/) si fanno in Blender, usato come modulo Python (`pip install bpy`, versione 5.3), solo con Cycles su CPU. Il gioco non carica file 3D: usa gli sprite già renderizzati, che stanno dentro la sua pagina. Anelli, aloni dei segni, tacche e medaglioni del disco, sabbia, cartelli, tempo sulla pietra e sagome li disegna il canvas.

| File | Cosa fa |
| --- | --- |
| `costruisci.py` | Costruisce i modelli, li esporta in `.glb` e fa `modelli.png` e `scena.png` |
| `sprite.py` | Li renderizza su sfondo trasparente: corpi, ali, fiamme, fumo, sguardi, ombre, disco, scene, cassetti |
| `atlante.py` | Ritaglia le toppe degli occhi, sfuma le ombre, impacchetta in pagine WebP da al più 2048 × 2048 px, avvisa se uno sprite è tagliato e fa il foglio di controllo |
| `inserisci.py` | Mette tutto in base64 nel blocco `<script type="text/plain" id="pollice-sprite">` di `games/sotto-il-pollice/index.html` |

```sh
python modelli-3d/sotto-il-pollice/sprite.py        # con il Python di Blender; i gruppi si possono lanciare insieme
python3 modelli-3d/sotto-il-pollice/atlante.py      # serve Pillow, non Blender
python3 modelli-3d/sotto-il-pollice/inserisci.py    # avvisa sopra 1,2 MB
```

`sprite.py` accetta i gruppi `cose1`, `cose2`, `cose3`, `cose4`, `disco`, `scene`, `casa`, `cassetti`, `sfondi`, anche filtrati (`cose4:gufo`). Le immagini intermedie vanno in `.prove/pollice-sprite/`: dopo ogni modifica guarda `foglio.png`. Variabili: `CAMPIONI`, `FILI`, `USCITA`. Gli sprite della pagina sono fatti con 32 campioni le cose e 20 il resto.

## Misure

La vista è dall'alto a tre quarti, 52° sull'orizzonte. Un'unità è 100 punti del canvas nei due orientamenti. I piattini stanno dove li mette il motore:

| | piattino `i` | fondo | cassetto |
| --- | --- | --- | --- |
| verticale, 360 × 640 | x = 75 + 105 · (i mod 3), y = 186 + 92 · ⌊i/3⌋ | finestra in alto, fino a y = 92 | in basso, da y = 516 |
| orizzontale, 640 × 360 | x = 160 + 102 · ⌊i/3⌋, y = 108 + 100 · (i mod 3) | finestra a sinistra, fino a x = 104 | a destra, da x = 532 |

Se questi numeri cambiano nel motore, si rifanno `scene`, `casa`, `cassetti` e `sfondi`: i piattini vuoti sono già dipinti nel fondo. Nessuna cosa sale più di 78 punti sopra il centro del suo piattino (`SCALA` in `sprite.py`), così non copre la fila di dietro.

## Il blocco `#pollice-sprite`

```
{ atlanti: [{ w, h, src }],
  sprite:  { nome: { x, y, w, h, a?, q, ax, ay, scintille?, profilo?, rett?, cima? } } }
```

`a` = pagina (0 se manca); `q` = pixel per unità; `ax`, `ay` = ancora in pixel dell'immagine: lo sprite si disegna in `X - ax * 100 / q`, largo `w * 100 / q` punti.

| Sprite | Ancora | Note |
| --- | --- | --- |
| `cosa-<nome>` | centro del piattino | le 46 cose, senza ombra |
| `ombra-<nome>` | centro del piattino | resta a terra quando la cosa salta |
| `ali-<falena/farfalla/ape/lucciola/draghetto/fenice>` | come la cosa | si disegnano dietro al corpo e battono stringendosi in orizzontale |
| `fiamma-candela`, `fumo-<mozzicone/cenere>` | come la cosa | sopra al corpo; ondeggiano dalla base |
| `occhi-<nome>-<chiusi/sx/dx>` | come la cosa | toppe, sopra al corpo. `gallina-sazia` non le ha: dorme in piedi |
| `piattino`, `piattino-acceso` | centro | quello acceso va sopra a quello del fondo |
| `velluto`, `ghiera`, `ghiera-rossa` | centro del disco | la ghiera gira da sola a ogni scatto |
| `pezzetto-<piuma/foglia/petalo/ala/fumo/goccia/baffo/scintilla>` | punto da cui spunta | prima del disco, dietro al bordo |
| `segno-<tiepido/dolce/bagnato>`, `scintilla` | centro | |
| `clessidra` | centro della base | vetro vuoto; `profilo` = mezza sagoma del vetro, `[raggio, altezza]` in unità |
| `pollice` | polpastrello | per spiegare il gesto |
| `scena-<v/o>`, `casa-<v/o>` | intera tela | con i piattini; i vetri sono trasparenti |
| `sfondo-<sole/pioggia/nebbia/gelo>-<v/o>` | striscia della finestra | si dipinge sotto alla scena |
| `cassetto-<v4/v3/o4/o3>` | riquadro del cassetto | quattro o tre scomparti |
| `casa-<gerani/gomitolo/nido>`, `ombra-casa-<…>` | base | |

`scintille` (`[[x, y, raggio], …]` in unità, y verso l'alto) dice dove luccicano bozzolo d'oro e uovo d'oro.

Ordine di disegno: sulla tela di sotto `sfondo`, `scena`, `cassetto`, tempo, cartelli e, quando cambia qualcosa, piattini accesi, anelli, ombre e aloni; su quella di sopra le cose dalla fila più lontana alla più vicina, poi segni, numeri e scintille fra vicini, cassetto, clessidra, cosa in mano e, per ultimo, il disco.
