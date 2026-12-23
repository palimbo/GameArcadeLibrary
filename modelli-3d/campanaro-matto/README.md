# Il Campanaro Matto: modelli 3D e sprite

I modelli low-poly di [Il Campanaro Matto](../../games/campanaro-matto/) si fanno in Blender, che qui si usa come modulo Python (`pip install bpy`, versione 5.3). Si renderizza solo con Cycles su CPU. Il gioco non carica file 3D: usa sprite e sfondi già renderizzati, che stanno dentro la sua pagina.

| File | Cosa fa |
| --- | --- |
| `costruisci.py` | Costruisce tutti i modelli in modo procedurale (Fra' Tobia con le pose come shape key e 7 ossa, le quattro campane con l'oscillazione, il piccione, le pedine, il campanile in sezione, la piazza), li esporta in `.glb` e fa i render `modelli.png` e `scena.png` |
| `sprite.py` | Riusa le funzioni di `costruisci.py` e renderizza, con lo sfondo trasparente, Fra' Tobia in 12 pose, le campane (ferma, 6 fotogrammi d'oscillazione, stonata), il piccione e la piuma, la corda e le maniglie, le note, le onde, i coriandoli, i ballerini; poi i due sfondi (campanile senza corde e piazza senza festoni, persiane e ballerini) e, con la stessa camera, gli **strati** da sovrapporre: festoni, luci dei festoni, persiane aperte e chiuse |
| `atlante.py` | Ritaglia gli sprite e li impacchetta in pagine WebP da al più 2048 × 2048 px, comprime gli sfondi, scrive `sprite.json`, il foglio di controllo e due schermate di prova |
| `inserisci.py` | Mette tutto (in base64) nel blocco `<script type="text/plain" id="campanaro-sprite">` di `games/campanaro-matto/index.html`, e sostituisce il blocco se c'è già |

## Come si rigenerano

Dalla cartella principale del repository:

```sh
python modelli-3d/campanaro-matto/costruisci.py      # modelli .glb, modelli.png e scena.png
python modelli-3d/campanaro-matto/sprite.py          # sprite e sfondi (circa 3 minuti su 4 processori)
python3 modelli-3d/campanaro-matto/atlante.py        # serve Pillow, non Blender
python3 modelli-3d/campanaro-matto/inserisci.py
```

`sprite.py` accetta i nomi dei gruppi: `sprite`, `sfondi`, oppure `tobia`, `campane`, `piccione`, `corde`, `effetti`, `ballerini` (sprite) e `sfondo-v`, `sfondo-o` (ogni sfondo con i suoi strati). Se rifai un gruppo solo, le altre immagini restano quelle di prima: `meta.json` si aggiorna voce per voce. Le immagini intermedie vanno in `.prove/campanaro-sprite/`, che non entra nel repository:

- `grezzi/` con i render e `meta.json` (ancore e punti in pixel del render);
- `pacco/` con quello che finisce nella pagina;
- `foglio.png`: ogni sprite alla misura del canvas su un pezzo di muro chiaro o in ombra (croce rossa = ancora, cerchietti azzurri = punti), e accanto alla misura dell'atlante;
- `prova-v.png`, `prova-o.png`: una schermata di gioco ricomposta a densità 2 (come la vede un telefono) con le campane appese ai perni, le corde, le maniglie, Fra' Tobia appeso alla corda tirata, i piccioni, le note, i ballerini, i festoni accesi e le persiane.

Dopo ogni modifica guarda i fogli. `atlante.py` avvisa se uno sprite tocca il bordo del suo render, cioè se rischia di essere tagliato.

Variabili d'ambiente: `CAMPIONI` (40) e `CAMPIONI_SFONDI` (64) per Cycles; `Q_ATLANTE` (90), `Q_ALFA` (90) e `Q_SFONDI` (90) per il WebP.

## Punto di vista, luce e scala

- **Camera** ortografica frontale, quella di `scena.png`. Campane, corde, maniglie, onde e note sono riprese perfettamente di fronte (0°) come il campanile, così si appendono ai perni al pixel; Fra' Tobia a 5° e i piccioni a 8° (un filo dall'alto); i ballerini a 60°, come la piazza.
- **Luce** del tardo pomeriggio: sole caldo e basso da sinistra (le ombre vanno a destra e in basso), riempimento freddo, un controluce caldo; negli sfondi anche il bagliore delle due bifore e i fasci di luce. Gli sprite non hanno ombra propria sul muro: se serve, il gioco ne disegna una (lo sprite nero al 25%, spostato di qualche px a destra e in basso).
- **Densità 2**: 2 px dell'immagine per 1 px del canvas.
- **Scala** (canvas verticale, k = 1): campanile, campane, corda, maniglie e onde a **30 px per unità** (la torre larga 9 unità = 270 px); Fra' Tobia a 42 (1,4 volte, come in `scena.png`: alto ~75 px), piccioni a 45 (~30 px), ballerini a 60 (le pedine del plastico ingrandite 2 volte: ~22 px), note a 60 (~25 px). Sul **canvas orizzontale** il campanile è a 22 px per unità: tutto ciò che sta nella torre (campane, corde, maniglie, Tobia, piccioni, note, onde) si disegna con `k = SP.sfondi.o.kTorre` (0,733); i ballerini con `kBallerini` (1 in tutti e due).
- Gli sprite guardano a destra (il piccione, le onde): per l'altro verso si specchiano (la luce cambia lato, ma su sprite così piccoli non si nota). Fra' Tobia e le campane non vanno specchiati.

## Disposizione

**Verticale (360 × 640)**: il campanile in sezione occupa lo schermo, centrato, da `colmo` (y 10) alla base (y 490); le campane in alto appese alla trave (y 83), il solaio della cella a y 211, le quattro corde che scendono fino alle maniglie (y 340) e il pavimento a y 478. La piazza vista dall'alto è la fascia in basso, da y ~488 a 640: le case pastello, la fontana al centro, la finestra dell'oste a destra; ai lati della piazza e della torre si vedono il cielo del tramonto e le colline.

**Orizzontale (640 × 360)**: il campanile al centro (x 221-419, dal colmo a y 10 fino alla base, che sta appena sotto il bordo), più piccolo (22 px per unità); **la piazza ai lati**, divisa in due metà che escono da dietro la torre: a sinistra le case rosa e gialla con mezza fontana e l'alberello, a destra la verde e la crema con l'osteria e le botti, a destra in fondo; sopra le case il cielo con il sole basso a sinistra e le colline. I ballerini ballano in tutte e due le metà (`ballo-0..4` a sinistra, `ballo-5..9` a destra); i festoni partono dai pali agli angoli e vanno a nascondersi dietro la torre.

## Come si usano in JavaScript

```js
const SP = JSON.parse(document.getElementById("campanaro-sprite").textContent);
const D = SP.densita;                                    // 2
const img = (src) => { const i = new Image(); i.src = src; return i; };
const ATL = SP.atlanti.map((a) => img(a.src));            // le pagine dell'atlante (per ora una, 2046 x 1022)
const SFONDO = { v: img(SP.sfondi.v.src), o: img(SP.sfondi.o.src) };
const anim = (n) => SP.animazioni[n] || [n];             // "campanone" -> ["campanone-0", ..., "campanone-5"]

// sprite con l'ancora in (x, y), scala k (1 = la misura giusta sul canvas verticale), specchiato, trasparenza
function spr(nome, x, y, k = 1, flip = false, alfa = 1) {
  const s = SP.sprite[nome]; if (!s) return;
  const f = k / D;
  ctx.save(); ctx.translate(x, y); if (flip) ctx.scale(-1, 1); if (alfa < 1) ctx.globalAlpha = alfa;
  ctx.drawImage(ATL[s.a || 0], s.x, s.y, s.w, s.h, -s.ancoraX * f, -s.ancoraY * f, s.w * f, s.h * f);
  ctx.restore();
}
// un punto dello sprite (s.punti[p]) in coordinate del canvas, se l'ancora è in (x, y)
function punto(nome, p, x, y, k = 1, flip = false) {
  const s = SP.sprite[nome], q = s.punti[p], f = k / D;
  return [x + (flip ? -1 : 1) * (q[0] - s.ancoraX) * f, y + (q[1] - s.ancoraY) * f];
}
```

### Sfondi e punti

```js
const V = innerWidth < innerHeight ? "v" : "o", F = SP.sfondi[V], P = F.punti, kt = F.kTorre;
ctx.drawImage(SFONDO[V], 0, 0, F.canvas[0], F.canvas[1]);   // 360 x 640 oppure 640 x 360
```

`SP.sfondi.v` (immagine 720 × 1280) e `SP.sfondi.o` (1280 × 720): cielo, colline, campanile in sezione **senza corde e senza campane**, piazza **senza festoni, persiane e ballerini**. `ppu` è la scala del campanile (30 e 22), `kTorre` = ppu / 30, `kBallerini` la scala delle pedine. `punti` (px del canvas):

| Punto | Verticale | Orizzontale | Che cos'è |
| --- | --- | --- | --- |
| `perno-campanella`, `perno-mezzana`, `perno-campana-grande`, `perno-campanone` | 81,89 · 134,90 · 186,91 · 237,93 | 248,68 · 286,69 · 324,70 · 362,71 | dove appendere le campane (la loro ancora) |
| `maniglia-0..3` | x 94,5 · 151,5 · 208,5 · 265,5, y 340 | x 257,3 · 299,1 · 340,9 · 382,7, y 252 | la cima della maniglia a riposo (l'ancora della maniglia): **le x sono le quattro corsie** |
| `linea` | 180, 334 | 320, 248 | un'altezza buona per la linea del tiro (poco sopra le maniglie) |
| `trave`, `solaio`, `solaio-sotto`, `pavimento` | y 83 · 211 · 230 · 478 | y 64 · 157 · 171 · 353 | bordo basso della trave delle campane, piano e fondo delle travi del solaio, pavimento |
| `torre-sx`, `torre-dx` | 63 · 297 (y 478) | 234 · 406 (y 353) | i due muri interni (lo spazio di gioco) |
| `muro-sx`, `muro-dx`, `colmo` | 45 · 315 (y 490), colmo 180,10 | 221 · 419 (y 362), 320,10 | i bordi esterni del campanile e la punta del tetto |
| `bifora-0`, `bifora-1` | 118,151 · 241,151 | 275,113 · 365,113 | il centro delle due bifore (da lì entra la luce: la polvere dorata) |
| `ballo-0..8` (v), `ballo-0..9` (o) | attorno alla fontana | 5 a sinistra, 5 a destra | i posti dei ballerini (dove poggiano i piedi) |
| `oste` | 286,5, 540 | 591, 195 | il centro della finestra dell'oste (per il fumetto «basta!») |
| `fontana` | 180, 572 | – | la cima dello zampillo |

### Strati della piazza

`festoni-v`, `luci-v`, `oste-aperte-v`, `oste-chiuse-v` e gli stessi con `-o`: renderizzati con la camera dello sfondo, già tagliati dove qualcosa ci sta davanti. Si disegnano **con l'ancora nell'angolo (0, 0) del canvas**: `spr("festoni-" + V, 0, 0)`.

- `festoni` i fili con le bandierine (compaiono con una buona serie), `luci` le lampadine lungo gli stessi fili (accese: meglio con `globalCompositeOperation = "lighter"`, magari pulsando a tempo);
- `oste-aperte` le persiane verdi aperte ai lati della finestra illuminata, `oste-chiuse` chiuse sulla finestra: se ne disegna sempre una delle due (lo sfondo ha solo la finestra accesa).

### Campane

`SP.campane[nome]` = `{altezza, fascia, colore, ritardo, angoli, oscilla, ferma, stonata, maniglia}` per `campanella` (corallo `#FF6F59`, ritardo ¼ di battito), `mezzana` (giallo `#FFC93C`, ½), `campana-grande` (turchese `#2EC4B6`, ¾), `campanone` (viola `#6C4AB6`, 1). In ordine sono le corsie 0..3.

| Sprite | Quando |
| --- | --- |
| `<campana>-ferma` | a riposo |
| `<campana>-0..5` (animazione `<campana>`) | l'oscillazione: angoli `[-35, -21, -7, 7, 21, 35]` gradi (positivo = la bocca va a destra e la leva della corda **sale**). Un rintocco: 2, 1, 0, 1, 2, 3, 4, 5, 4, 3, poi ferma (o ping-pong smorzato) |
| `<campana>-stonata` | inclinata di 14° con le onde storte: col piccione sopra |

**Ancora: il perno** (si disegna in `P["perno-" + nome]` con `k = kt`). Le staffe di ferro arrivano fino alla trave. Punti (cambiano a ogni fotogramma): `leva` il fondo dell'anello della leva, **da dove pende la corda**; `posatoio` la cima del giogo, dove si posa il piccione; `labbro` il centro della bocca; `labbro-sx`, `labbro-dx` i due lati della bocca; `fianco` il fianco sinistro, dove far nascere le onde.

### Corde e maniglie

- `corda`: un pezzo di canapa a trefoli, largo 6 px e lungo `SP.corda.passo` = 15 px (k = 1), che si ripete in verticale senza giunte; ancora in alto al centro. Si disegna dalla `leva` della campana fino alla cima della maniglia, ruotato se serve:

```js
function corda(ax, ay, bx, by, k = 1) {         // da (ax, ay) a (bx, by)
  const s = SP.sprite.corda, w = s.w / D * k, h = s.h / D * k, L = Math.hypot(bx - ax, by - ay);
  ctx.save(); ctx.translate(ax, ay); ctx.rotate(Math.atan2(ax - bx, by - ay));
  for (let y = 0; y < L; y += h) { const t = Math.min(h, L - y);
    ctx.drawImage(ATL[s.a || 0], s.x, s.y, s.w, s.h * t / h, -w / 2, y, w, t); }
  ctx.restore();
}
```

- `maniglia-corallo`, `maniglia-sole`, `maniglia-turchese`, `maniglia-viola` (`SP.campane[n].maniglia`): un pezzo di corda, l'impugnatura colorata con due legature e l'asola in fondo. Ancora: la cima del pezzo di corda, da mettere in `P["maniglia-i"]` (più quanto è tirata giù); `punti.presa` il centro dell'impugnatura, `punti.fondo` il fondo dell'asola.

### Fra' Tobia

Ancora: i piedi (il centro della base, lo stesso punto in tutte le pose). Punti: `mani` (fra le due mani: dove sta la presa della maniglia), `mano-sx`, `mano-dx`, `testa` (il centro della testa). Per appenderlo: `spr(n, presa.x - (mani.x - ancoraX) / D * k, presa.y - (mani.y - ancoraY) / D * k, k)`. Nelle pose appese le mani stanno sopra la chierica: la maniglia va disegnata **dopo** Tobia, se no la copre la testa.

| Sprite | Quando |
| --- | --- |
| `tobia-pronto` | in attesa, le mani unite davanti al petto |
| `tobia-tira-0`, `tobia-tira-1` (animazione `tobia-tira`) | la tirata in due tempi: allungato al 112% e al 125%, braccia sopra la testa |
| `tobia-sollevato` | la corda di ritorno lo tira su: schiacciato all'85%, gambe all'aria |
| `tobia-rimbalzo` | il rimbalzo elastico dopo il ritorno (108%) |
| `tobia-appeso` | appeso alla corda, fermo (100%) |
| `tobia-scaccia-0`, `tobia-scaccia-1` | scaccia il piccione: braccio teso di lato, poi alzato |
| `tobia-esulta-0`, `tobia-esulta-1` | braccia al cielo; piegato (90%) prima del saltello |
| `tobia-sconsolato-0`, `tobia-sconsolato-1` | la mano sulla fronte, la testa che dondola |

Una tirata elastica: `pronto → tira-0 → tira-1 → (la campana parte) sollevato → rimbalzo → appeso` (o di nuovo `pronto`), con 60-90 ms a fotogramma.

### Piccione, piuma

Guarda a destra (girato di 3/4); ancora: i piedi; `punti.testa` il centro della testa (per il tocco, raggio di almeno 16 px). `piccione-atterraggio` (ali aperte), `piccione-tuba-0..2` (animazione `piccione-tuba`: appollaiato, a metà, testa avanti e petto gonfio: 0, 1, 2, 1, …), `piccione-decollo` (frullo con la piuma che si stacca), `piccione-volo-0..1` (animazione `piccione-volo`: ali su e giù), `piccione-offeso` (petto in fuori). `piuma` (ancora al centro, ~19 px): si fa cadere ondeggiando e ruotando.

### Note, onde, coriandoli, ballerini

- `nota` e `nota-accento` (con il bordo dorato): la campanella d'ombra che scende sulla corda, 25 × 30 px, ancora al centro; si disegnano semitrasparenti (60-70%). Il segno pieno e la tacca tratteggiata del tiro li disegna il gioco con i colori di `SP.campane[n].colore`.
- `onde`: tre archi crema verso destra, ancora al centro degli archi (`flip` per la sinistra): il rintocco buono, da mettere al `fianco` della campana e da far crescere e sfumare.
- `coriandolo-<colore>-0..2` (corallo, sole, turchese, viola, salvia; animazione `coriandolo-<colore>`: la capriola), 7 × 5 px. I fuochi della Notte di San Lorenzo e la polvere dorata (#FFF4E0) li disegna il gioco con le particelle.
- `ballerino-<colore>-0..2` per corallo, sole, turchese, viola, salvia, rosa, notte (animazione `ballerino-<colore>`: 0 fermo, 1 allungato per il salto, 2 schiacciato all'atterraggio). Ancora: dove poggia la base, da mettere in `P["ballo-i"]` con `k = F.kBallerini`; il saltello lo fa il gioco alzandolo di 4-8 px a tempo (0 → 1 in alto → 2 a terra → 0), con un'ombretta ellittica sotto.

## Peso

105 sprite in una pagina d'atlante 2046 × 1022 (~217 kB), i due sfondi (~54 e ~51 kB) e il JSON (~33 kB): **circa 450 kB incorporati** nella pagina.
