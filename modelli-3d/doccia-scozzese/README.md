# Doccia Scozzese: modelli 3D e sprite

I modelli low-poly di [Doccia Scozzese](../../games/doccia-scozzese/) si fanno in Blender, usato come modulo Python (`pip install bpy`, versione 5.3), solo con Cycles su CPU. Il gioco non carica file 3D: usa gli sprite già renderizzati, che stanno dentro la sua pagina. Acqua, vetro del tubo, getto, schiuma, vapore, ghiaccioli, note, termometro, scala colorata, conto alla rovescia del robot e fascia sul cartello li disegna il modulo `Scena` della pagina.

| File | Cosa fa |
| --- | --- |
| `costruisci.py` | Costruisce i modelli, li esporta in `.glb` e fa `modelli.png` e `scena.png` |
| `sprite.py` | Li renderizza su sfondo trasparente con ancore e punti, e fa i quattro bagni a tutto schermo nei due versi |
| `atlante.py` | Impacchetta in pagine WebP da al più 2048 × 2048 px, mette il filo scuro, misura il contrasto delle fughe e scrive `sprite.json` e il foglio di controllo |
| `inserisci.py` | Mette tutto in base64 nel blocco `<script type="text/plain" id="docciascoz-sprite">` di `games/doccia-scozzese/index.html` |

```sh
python modelli-3d/doccia-scozzese/sprite.py        # i gruppi si possono lanciare insieme
python3 modelli-3d/doccia-scozzese/atlante.py      # serve Pillow, non Blender
python3 modelli-3d/doccia-scozzese/inserisci.py    # avvisa sopra 1,3 MB
```

`sprite.py` accetta i gruppi `clienti`, `fila`, `ottoni`, `aggeggi`, `bagni`, `fondi`, anche filtrati (`fondi:nave-o`). Le immagini intermedie vanno in `.prove/doccia-sprite/`: dopo ogni modifica guarda `foglio.png`. Variabili: `CAMPIONI` (40), `FILI` (processori per lancio), `USCITA`, `GREZZI`, `Q_ATLANTE` (88), `Q_ALFA` (80), `Q_FONDI` (82).

## L'inquadratura

Sempre ortografica e di fronte, con la camera 4 gradi sopra l'orizzonte. Il canvas è 360 × 640 in verticale e 640 × 360 in orizzontale; i fondi sono a 2 px per punto. `VERSI` in `sprite.py` dice dove cadono vasca, soffione e corridoio: deve restare d'accordo con `POSTI` nel modulo `Scena`, quindi se si cambia una si cambia anche l'altra.

Rispetto ai modelli: le pareti sono più calme (contrasto fra piastrella e fuga sotto il 15%, lo misura `atlante.py`), la vasca c'è due volte, intera nel fondo e a metà davanti per coprire il cliente, la freccia del girasole sta su un petalo bianco, e per le terme c'è un braciere al posto della caldaia.

## Il blocco `#docciascoz-sprite`

```
{ pezzi, atlanti: [{ w, h, src }],
  sprite: { nome: { x, y, w, h, a?, ancoraX, ancoraY, u, punti? } } }
```

`a` = pagina (0 se manca); la prima pagina ha la trasparenza, le altre sono un fondo ciascuna: si decodifica solo quella che serve. `ancoraX/Y` in px dell'immagine; `u` = px per punto; `punti` in punti dall'ancora.

| Sprite | Ancora | Note |
| --- | --- | --- |
| `corpo-<pinguino/cuoca/cantante/vichingo/nonna/pecora/robot/sub>`, `corpo-pecora-gonfia` | base | senza faccia; `punti.occhi`, `bocca`, `orlo` (della cuffia), `cima`, `guancia`, `petto` |
| `faccia-<cliente>-<gelata/beata/bollente/urla>`, `faccia-sub-occhi-chiusi` | la stessa del corpo | si posa sopra il corpo senza spostarla |
| `fila-<cliente>` | piedi | in accappatoio e senza faccia; `punti.testa`, `cartello`; la faccia si riusa a scala 0,92 · 88/105 |
| `cartello` | centro | bianco: scala e fascia le disegna il canvas |
| `manopola-<ottone/timone/ciambella/girasole/volante>` | mozzo | indice in alto a 0 gradi, da girare nel canvas; ombra e punta colorata sono a parte |
| `piastra`, `raccordo-v/o`, `valvola`, `volantino` | centro | `valvola` è per un tratto orizzontale, il volantino gira sopra |
| `caldaia-0/1/2`, `braciere-0/1/2` | base | quieta, avviso, in azione; `punti.cima`, `bocca` |
| `lavatrice-0/1/2` | base della finestra | compresa la finestra; `punti.cima`, `oblo` |
| `padrona-0/1/2` | piedi | braccia conserte, chiude il rubinetto, applaude |
| `paperella`, `saponetta`, `spugna`, `asciugamano` | base | |
| `vasca-<bagno>` | base | solo la metà davanti; `punti` sull'orlo |
| `telo-<bagno>` | centro in alto | tenda chiusa |
| `fondo-<pensione/palestra/nave/terme>-<v/o>` | angolo del canvas | opaco; comprende vasca intera, anello, tenda raccolta, soffione, corridoio e pavimento |
