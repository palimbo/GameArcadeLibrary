# Sottile, per Favore!: modelli 3D e sprite

I modelli low-poly di [Sottile, per Favore!](../../games/sottile-per-favore/) si fanno in Blender, usato come modulo Python (`pip install bpy`, versione 5.3), solo con Cycles su CPU. Il gioco non carica file 3D: usa gli sprite già renderizzati, che stanno dentro la sua pagina. Fascia, spago davanti, sagome dell'ordine, orlo della fetta, lancetta e scie li disegna il canvas.

| File | Cosa fa |
| --- | --- |
| `costruisci.py` | Costruisce i modelli, li esporta in `.glb` e fa `modelli.png` e `scena.png` |
| `sprite.py` | Li renderizza su sfondo trasparente, con ancore e punti |
| `atlante.py` | Impacchetta in pagine WebP da al più 2048 × 2048 px, misura il contrasto e fa il foglio di controllo |
| `inserisci.py` | Mette tutto in base64 nel blocco `<script type="text/plain" id="finefetta-sprite">` di `games/sottile-per-favore/index.html` |

```sh
python modelli-3d/sottile-per-favore/sprite.py        # con il Python di Blender; i gruppi si possono lanciare insieme
python3 modelli-3d/sottile-per-favore/atlante.py      # serve Pillow, non Blender
python3 modelli-3d/sottile-per-favore/inserisci.py    # avvisa sopra 1,3 MB
```

`sprite.py` accetta i gruppi `macchina`, `salumi`, `fette`, `clienti`, `scena`, `posti`, anche filtrati (`clienti:nonna`). Le immagini intermedie vanno in `.prove/fetta-sprite/`: dopo ogni modifica guarda `foglio.png`. Variabili: `CAMPIONI` (40), `FILI`, `USCITA`.

## L'inquadratura

Ortografica, di fronte, inclinata di 4 gradi come `scena.png`. I «punti» sono quelli del canvas e valgono uguali in verticale (360 × 640) e in orizzontale (640 × 360).

| Cosa | Punti per unità del modello |
| --- | --- |
| Macchina, lama, salumi, fette | 92,8 (un'unità di spessore del gioco = 4,63 punti) |
| Clienti | 97,6 |
| Posti (un periodo = 392 punti, si ripete senza giunte) | 80 |
| Etto, Orsolina, carta | 84, 100, 105 |

## Il salume non ha fotogrammi

`salume-<nome>` è un periodo che si ripete senza giunte (`periodo`, in punti; `mezzo` = metà larghezza). Il canvas ne fa una striscia lunga e ne disegna un pezzo, spostato di quanto è già stato tagliato: così la fetta che si stacca è lo stesso pezzo che si vedeva sotto la lama.

## Il blocco `#finefetta-sprite`

```
{ atlanti: [{ w, h, src }],
  sprite: { nome: { x, y, w, h, a?, ancoraX, ancoraY, u, punti?, periodo?, mezzo?, raggio?, raggioFetta? } } }
```

`a` = pagina (0 se manca); `ancoraX/Y` in px dell'immagine; `u` = px per punto; `punti` in punti dall'ancora.

| Sprite | Ancora | Note |
| --- | --- | --- |
| `macchina` | centro della base | `punti.taglio` (il piano di taglio), `volano`, `lama`, `pannelloA`, `pannelloB`, `sponda` |
| `lama-0…3`, `carrello` | centro della lama | |
| `volano-<rosso/ottone/margherita/pizza>` | centro | `punti.manopola`, da ruotare con il volano |
| `mano-<ferma/spinta>`, `manica` | manopola; polso | `punti.polso`; la manica si gira verso la spalla |
| `salume-<salame/mortadella/speck/coppa>`, `spago-<salume>` | orlo di sotto; centro | lo spago è solo la metà davanti |
| `fetta-<salume>-<piana/arricciata/volo-0/volo-1>`, `scarto-<salume>` | centro | |
| `cliente-<contessa/muratore/gemelle/bambino/farmacista/nonna/turista/vigile>` | base, sul banco | `punti.testa`, `fetta` (`fetta2` per le gemelle), `raggioFetta` |
| `faccia-<cliente>-<attesa/felice/offeso/broncio>` | la stessa del corpo | si disegna sopra; `offeso` ha un occhio coperto e vuole la fetta, `broncio` è senza fetta |
| `carta-<aperta/sfondata>`, `pacchetto` | centro del bordo di sotto | |
| `etto-<spera/salta/mastica/pancia>` | base | `punti.bocca` |
| `orsolina-<applauso/braccia-conserte/saracinesca>` | base | `punti.gancio` |
| `ventilatore-0…5`, `serranda`, `insegna` | centro delle pale; bordo di sotto; centro | la serranda è una striscia da allungare in largo |
| `muro-<posto>`, `alzata-<posto>`, `campagna`, `banco` | bordo della mensola o del banco | posti: `salumeria`, `mercato`, `sagra`, `vagone` |
