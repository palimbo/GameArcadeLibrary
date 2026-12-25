# Il Divano non Passa: modelli 3D e sprite

I modelli low-poly di [Il Divano non Passa](../../games/il-divano-non-passa/) si fanno in Blender, usato come modulo Python (`pip install bpy`, versione 5.3), solo con Cycles su CPU. Il gioco non carica file 3D: usa gli sprite già renderizzati, che stanno dentro la sua pagina.

| File | Cosa fa |
| --- | --- |
| `costruisci.py` | Costruisce i modelli, li esporta in `.glb` e fa `modelli.png` e `scena.png` |
| `sprite.py` | Li renderizza su sfondo trasparente, con ancore, punti e sagome di collisione |
| `atlante.py` | Separa la luce dal colore dei mobili, ripassa il contorno sulla collisione, impacchetta in pagine WebP da al più 2048 × 2048 px, scrive `sprite.json` e il foglio di controllo |
| `inserisci.py` | Mette tutto in base64 nel blocco `<script type="text/plain" id="divano-sprite">` di `games/il-divano-non-passa/index.html` |

```sh
python modelli-3d/il-divano-non-passa/sprite.py        # circa 4 minuti su 4 processori
python3 modelli-3d/il-divano-non-passa/atlante.py      # servono Pillow e numpy, non Blender
python3 modelli-3d/il-divano-non-passa/inserisci.py
```

`sprite.py` accetta i gruppi `mobili`, `gente`, `vicini`, `gatto`, `soprammobili`, `oggetti`, `pavimenti`, `menu`, anche filtrati (`mobili:divano`). Gruppi diversi si possono lanciare insieme; `mobili` è il più lungo (quattro render per sprite) e per stare in un minuto si divide col filtro, un filtro alla volta perché scrive un solo `meta-mobili.json`. Le immagini intermedie vanno in `.prove/divano-sprite/`: dopo ogni modifica guarda `foglio.png` (croce rossa = ancora, cerchietti = punti). Variabili: `CAMPIONI` (40; 16 per le prove), `SOLO_META=1` (aggiorna solo i dati), `Q_ATLANTE` (90), `Q_ALFA` (95), `Q_LUCI` (70).

Peso: 90 sprite, circa **0,73 MB** incorporati.

## Perché i mobili sono a piombo e non a 80 gradi

Il gioco ruota i mobili a qualunque angolo. A 80 gradi un mobile alto due metri sporgerebbe di 35 cm oltre la sua pianta, e sempre dallo stesso lato dello sprite, quindi girerebbe col mobile. Perciò:

- **quello che ruota è a piombo** (mobili, traslocatori, vicini, gatto, porte, mano): la sagoma è la pianta a ogni angolo. Il profondo lo danno l'ombra lunga quanto il mobile è alto e la luce;
- **quello che resta dritto sullo schermo è a 80 gradi**: i soprammobili;
- **i muri hanno il loro filo di fronte**, disegnato dal gioco: 14 cm di parete e zoccolo, solo *fuori* dalla zona libera.

Il contorno scuro di ogni mobile è ripassato da `atlante.py` sul poligono di collisione: il disegno lo supera di circa 2 cm, lo spessore del filo. Dove la collisione è più piena del modello c'è una base che la riempie (`BASI` in `sprite.py`): il fondo del divano in piedi, la coperta del pianoforte, la plastica a bolle della lampada.

**La luce non gira col mobile.** Ogni mobile è renderizzato col sole da quattro lati; `atlante.py` ne ricava la media (senza verso) e due veli, «luce da +X» e «luce da +Y». Il gioco disegna la media e sopra i veli, dosati col seno e il coseno dell'angolo.

## Il blocco `#divano-sprite`

```
{ animazioni: { "gino-cammina": [nomi], "lungone-cammina", "gatto-cammina", "polvere", "graffio" },
  atlanti: [{ w, h, src }], paginaLuci: { w, h, src },
  sprite: { nome: { x, y, w, h, a?, ancoraX, ancoraY, u, punti?, misura? } },
  luci: { "nome/x", "nome/y": { x, y, w, h, ancoraX, ancoraY, u } } }
```

`a` = pagina dell'atlante (0 se manca); `ancoraX/Y` in px dell'immagine; `u` = px per metro; `punti` in metri dall'ancora, x a destra e y in giù. Nei veli: rosso 255 = luce e 0 = ombra, verde = dose della luce, alfa = forza. Il canvas ha 64 punti al metro.

| Sprite | Ancora | Note |
| --- | --- | --- |
| `<mobile>-coricato`, `<mobile>-in_piedi` | origine della collisione | `divano`, `divano-elle`, `pianoforte`, `materasso`, `armadio`, `lampada`. Hanno i veli |
| `materasso-piegato` | come sopra | coricato e premuto (`q` = 1, largo 0,89): si sovrappone a quello dritto. In piedi la piega la fa il gioco a fettine |
| `anta-davanti`, `anta-dietro` | cardine | chiusa scende di 0,62 m, ribaltata sale di 0,62; il cardine è 0,33 m sopra il centro dell'armadio. `armadio-coricato` è senz'anta |
| `gino-…`, `lungone-…` + `tira`, `spinge` | centro fra le due mani | guardano in su (+Y del modello) |
| `…-cammina-0…3`, `…-asciuga`, `…-esulta`, `…-incastrato` | centro del corpo | `incastrato` è a gambe in aria |
| `pina-…`, `professore-…`, `bambino-…` + `curioso`, `indica`, `arrabbiato` | corpo | `indica` ha il punto `dito` |
| `gatto-dorme`, `gatto-stira`, `gatto-cammina-0…5` | corpo | |
| `vaso`, `ombrelliera`, `bottiglie`, `airone`, `triciclo` (e `-rotto`), `quadretto`, `quadretto-storto` | base | sempre dritti |
| `mano`, `anello`, `tacca-rossa/gialla/verde` | palmo, centro, base | la tacca è una freccia verso destra |
| `porta`, `stipiti` | cardine | chiusa verso destra, casa in su |
| `zerbino-senape/ottanio/mattone/oliva`, `tavolo`, `fornelli`, `oblo`, `bucato`, `lanterna`, `polvere-0…2`, `graffio-0…1` | centro | `fornelli` ha lo schienale a sinistra |
| `pav-graniglia`, `-esagoni`, `-pietre`, `-assi`, `-piastrelle`, `-parquet` | | mattonelle senza giunte; `misura` = metri. Nell'atlante hanno un orlo di 4 px che continua dal lato opposto |
| `menu-divano` | centro della base | i due seduti, di fronte |

## Come il gioco li compone

Pavimenti, muri, scale, spicchi, tappeto, travi e ringhiera sono disegnati nel canvas dai poligoni della collisione, coi motivi presi dai render: così il bordo del muro è esattamente quello contro cui si struscia, senza giunte e nei due orientamenti. I quattro palazzi (`condominio`, `ringhiera`, `torre`, `faro`) cambiano colori, pavimento e panorama fra i muri. Il filo scuro lungo il pavimento comincia proprio sulla linea di collisione, verso l'esterno.

Ordine di disegno: fondo, porta della nicchia, tacche, soprammobili, gatto, ombra del mobile (tagliata sulla zona libera), mobile, traslocatori, travi, polvere, vicino, anello e mano.

Il codice sta nel modulo `Disegno`, da incorporare nella pagina del gioco dopo `Motore` e `Piani`:

```js
await Disegno.prepara(JSON.parse(document.getElementById("divano-sprite").textContent));
const F = Disegno.fondo(S.piano, orizzontale, { palazzo: "torre", scala: pixelPerPunto, seme });   // una volta per piano
squadra = Disegno.squadra(S, squadra);                                                             // a ogni fotogramma
Disegno.scena(ctx, S, F, { t: secondi, squadra, pose: { gino: "tira", lungone: "spinge" } });
```
