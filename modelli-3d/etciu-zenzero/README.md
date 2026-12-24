# Etciù, Zenzero!: modelli 3D e sprite

I modelli low-poly di [Etciù, Zenzero!](../../games/etciu-zenzero/) si fanno in Blender, usato come modulo Python (`pip install bpy`, versione 5.3), solo con Cycles su CPU. Il gioco non carica file 3D: usa gli sprite già renderizzati, che stanno dentro la sua pagina.

| File | Cosa fa |
| --- | --- |
| `costruisci.py` | Costruisce i modelli, li esporta in `.glb` e fa `modelli.png` e `scena.png` |
| `sprite.py` | Li renderizza dalla camera di gioco su sfondo trasparente, con ancore, punti e linee d'appoggio; e le strisce di sfondo |
| `atlante.py` | Scurisce i fondi, impacchetta tutto in pagine WebP da al più 2048 × 2048 px, scrive `sprite.json` e i fogli di controllo |
| `inserisci.py` | Mette tutto in base64 nel blocco `<script type="text/plain" id="etciu-sprite">` di `games/etciu-zenzero/index.html` |

```sh
python modelli-3d/etciu-zenzero/sprite.py        # circa 6 minuti su 4 processori
python3 modelli-3d/etciu-zenzero/atlante.py      # serve Pillow, non Blender
python3 modelli-3d/etciu-zenzero/inserisci.py
```

`sprite.py` accetta i gruppi `zenzero`, `volo`, `tende`, `cose`, `nuvole`, `appoggi`, `abitanti`, `arredi`, `sfondi`, anche filtrati (`appoggi:cassa`). Ogni gruppo scrive il suo `meta-<gruppo>.json`: gruppi diversi si possono lanciare insieme (quattro alla volta: circa 2 minuti). Le immagini intermedie vanno in `.prove/etciu-sprite/`: dopo ogni modifica guarda `foglio.png` (croce rossa = ancora, linea verde = appoggio, cerchietti = punti) e `giunte.png`. Variabili: `CAMPIONI` (40), `CAMPIONI_FONDI` (48), `Q_ATLANTE` (86), `Q_ALFA` (88), `Q_SFONDI` (86), `VELO` (0,40: quanto si spengono i muri).

Peso: 2 pagine e 5 strisce, **circa 0,87 MB** incorporati.

## Disposizione e scala

Vista di fronte, ortografica, alzata di 10°. Tutto è in **metri di gioco già sullo schermo** (niente formule di prospettiva): x dal centro della corte, y in su. La corte è larga **8 m**, da x = -4 a 4.

| | Canvas | P (punti per metro) | Corte | Metri visibili in altezza | Ai lati |
| --- | --- | --- | --- | --- | --- |
| `v` | 360 × 640 | 45 | tutta la larghezza | 14,2 | niente |
| `o` | 640 × 360 | 56,25 | 450 punti, x 95-545 | 6,4 | due colonne da 95 punti per l'interfaccia (le disegna il gioco) |

Zenzero è alto 1,5 m: 67 punti in verticale, 84 in orizzontale. I personaggi e le raccolte sono più grandi dei modelli `.glb` (dizionario `K` di `sprite.py`): la scala è già dentro lo sprite, `k = 1` è la misura giusta. La striscia di sfondo si ripete ogni **64/9 = 7,111 m** (`SP.passo`): 320 punti in verticale, 400 in orizzontale.

## Come si usano in JavaScript

Codice provato (compone la scena nei due orientamenti); `ctx` è il contesto del canvas, già scalato perché 1 = 1 punto del canvas di gioco.

```js
const SP = JSON.parse(document.getElementById("etciu-sprite").textContent);
const carica = (src) => { const i = new Image(); i.src = src; return i; };
const ATL = SP.atlanti.map((a) => carica(a.src));
const FONDI = Object.fromEntries(Object.entries(SP.sfondi).map(([n, s]) => [n, carica(s.src)]));
// prima di disegnare: await Promise.all([...ATL, ...Object.values(FONDI)].map((i) => i.decode()))
let V = "v", W = 360, H = 640, P = 45, x0 = 180, cam = 0;   // "o": W 640, H 360, P 56.25, x0 320. cam = quota (m) del bordo basso
const px = (x) => x0 + x * P, py = (y) => H - (y - cam) * P;  // metri (x dal centro della corte, y in su) -> canvas
// sprite con l'ancora in (x, y) metri; ang in radianti (orario, attorno all'ancora); k scala; flip specchia
function spr(nome, x, y, { k = 1, kx = 1, ky = 1, ang = 0, flip = false, alfa = 1, img = null, g = ctx } = {}) {
  const s = SP.sprite[nome], f = k * P / s.u;
  g.save(); g.globalAlpha *= alfa; g.translate(px(x), py(y)); g.rotate(ang); g.scale((flip ? -f : f) * kx, f * ky);
  if (img) g.drawImage(img, -s.ancoraX, -s.ancoraY); else g.drawImage(ATL[s.a || 0], s.x, s.y, s.w, s.h, -s.ancoraX, -s.ancoraY, s.w, s.h);
  g.restore();
}
// un punto dello sprite -> metri del mondo (stessi parametri di spr)
function punto(nome, p, x, y, { k = 1, ang = 0, flip = false } = {}) {
  const q = typeof p === "string" ? SP.sprite[nome].punti[p] : p, a = (flip ? -q[0] : q[0]) * k, b = q[1] * k;
  return [x + a * Math.cos(ang) - b * Math.sin(ang), y - (a * Math.sin(ang) + b * Math.cos(ang))];
}
// quota (m) a cui si posano i piedi su un appoggio disegnato in (x, y); null se xp è fuori dal bordo
function quota(nome, x, y, xp, k = 1) {
  const l = SP.sprite[nome].linea, d = (xp - x) / k;
  for (let i = 1; i < l.length; i++) if (d >= l[i - 1][0] && d <= l[i][0]) { const t = (d - l[i - 1][0]) / (l[i][0] - l[i - 1][0] || 1); return y - (l[i - 1][1] + (l[i][1] - l[i - 1][1]) * t) * k; }
  return null;
}
// copia colorata di uno sprite neutro (nuvole): si prepara una volta e si passa a spr come img
const TINTE = {};
function tinta(nome, colore) {
  const c0 = TINTE[nome + colore]; if (c0) return c0;
  const s = SP.sprite[nome], c = document.createElement("canvas"); c.width = s.w; c.height = s.h; const g = c.getContext("2d");
  const im = [ATL[s.a || 0], s.x, s.y, s.w, s.h, 0, 0, s.w, s.h];
  g.drawImage(...im); g.globalCompositeOperation = "multiply"; g.fillStyle = colore; g.fillRect(0, 0, s.w, s.h);
  g.globalCompositeOperation = "destination-in"; g.drawImage(...im);
  return (TINTE[nome + colore] = c);
}
// la sciarpa di un altro colore: cambia la tinta ai soli pixel zafferano (sprite zenzero-*); tonalità in gradi
const SCIARPE = {};
function sciarpa(nome, tono) {
  const c0 = SCIARPE[nome + tono]; if (c0) return c0;
  const s = SP.sprite[nome], c = document.createElement("canvas"); c.width = s.w; c.height = s.h; const g = c.getContext("2d", { willReadFrequently: true });
  g.drawImage(ATL[s.a || 0], s.x, s.y, s.w, s.h, 0, 0, s.w, s.h); const d = g.getImageData(0, 0, s.w, s.h), a = d.data;
  const f = (n, l, q) => { const k = (n + tono / 30) % 12; return 255 * (l - q * Math.max(-1, Math.min(k - 3, 9 - k, 1))); };
  for (let i = 0; i < a.length; i += 4) {
    const r = a[i], v = a[i + 1], b = a[i + 2], M = Math.max(r, v, b), m = Math.min(r, v, b), h = r === M && v >= b ? 60 * (v - b) / (M - m || 1) : 999;
    if (h > 19 && h < 50 && (M - m) / (M || 1) > 0.55) { const l = (M + m) / 510 * 0.95, q = 0.75 * Math.min(l, 1 - l); a[i] = f(0, l, q); a[i + 1] = f(8, l, q); a[i + 2] = f(4, l, q); }
  }
  g.putImageData(d, 0, 0); return (SCIARPE[nome + tono] = c);
}
const FAZZ = ["fazzoletto-magenta", "fazzoletto-turchese", "fazzoletto-zafferano", "fazzoletto-blu"];
// Zenzero intero. mira = direzione della proboscide sullo schermo in gradi (0 destra, 90 su, -90 giù);
// null = quella della posa. soffio 1 = normale, > 1 = proboscide tesa. Ritorna la punta del naso (metri).
function zenzero(posa, x, y, { mira = null, fazzoletti = 2, compagno = null, cappello = null, soffio = 1, img = null, t = 0, ...o } = {}) {
  const n = "zenzero-" + posa, s = SP.sprite[n], v = posa.startsWith("volo");
  spr(n, x, y, { ...o, img });
  for (let i = 0; i < fazzoletti; i++) { const q = punto(n, "coda" + (i + 1), x, y, o); spr(FAZZ[i], q[0], q[1], { k: o.k, ang: 0.12 * Math.sin(t * 5 + i * 2) }); }
  const giro = (o.ang || 0) + (o.flip ? -1 : 1) * s.giro * Math.PI / 180, q = punto(n, "testa", x, y, o);
  if (cappello) spr(cappello, q[0], q[1], { k: 0.66 * (o.k || 1), ang: giro });
  if (compagno) spr(compagno + (v ? "-volo" : "-seduto"), q[0], q[1], { ang: giro });
  const p = punto(n, "perno", x, y, o), kt = s.scalaTesta * (o.k || 1);
  if (mira === null && s.proboscide === "rilassata") { spr("proboscide-rilassata", p[0], p[1], { k: kt, ang: giro, flip: o.flip }); return punto("proboscide-rilassata", "punta", p[0], p[1], { k: kt, ang: giro, flip: o.flip }); }
  const gr = mira === null ? (o.flip ? 180 - s.angolo : s.angolo) - (o.ang || 0) * 180 / Math.PI : mira, a = -gr * Math.PI / 180;
  spr("proboscide-puntata", p[0], p[1], { k: kt, kx: soffio, ang: a, ky: Math.cos(a) < 0 ? -1 : 1 });   // a sinistra si specchia: la luce resta in alto
  return punto("proboscide-puntata", [SP.sprite["proboscide-puntata"].punti.punta[0] * soffio, 0], p[0], p[1], { k: kt, ang: a });
}
// volo: l'inclinazione più vicina (0 = in su, orario) più il resto ruotato nel canvas
function volo(gradi, x, y, o = {}) {
  const g = ((gradi % 360) + 360) % 360, i = Math.round(g / 45) % 8, r = ((g - i * 45 + 540) % 360) - 180;
  return zenzero("volo-" + i, x, y, { ...o, ang: r * Math.PI / 180 });
}
// una posa «in piedi» (gonfio-0..4, starnuto, impolverato) a mezz'aria: (x, y) è il centro, gradi come in volo()
function aMezzaria(posa, gradi, x, y, o = {}) {
  const ang = gradi * Math.PI / 180, q = punto("zenzero-" + posa, "centro", 0, 0, { ...o, ang });
  return zenzero(posa, x - q[0], y - q[1], { ...o, ang });
}
// striscia di sfondo da y1 a y2 (metri): la corte comincia in y1
function sfondo(nome, y1, y2) {
  const s = SP.sfondi[nome], q = P / SP.uSfondo, l = SP.larga * P, a = Math.max(y1, cam), b = Math.min(y2, cam + H / P); if (b <= a) return;
  ctx.save(); ctx.beginPath(); ctx.rect(x0 - l / 2, py(b), l, py(a) - py(b)); ctx.clip();
  for (let i = Math.floor((a - y1) / SP.passo); y1 + i * SP.passo < b; i++) ctx.drawImage(FONDI[nome], x0 - l / 2, py(y1 + (i + 1) * SP.passo) - s.margine * q, l, s.h * q);
  ctx.restore();
}
// il fronte di pepe: tre file sfalsate, la quota y è il pelo (dove Zenzero viene preso)
function pepe(y, t = 0) {
  const s = SP.sprite["fronte-pepe"], l = SP.larga * P;
  ctx.save(); ctx.beginPath(); ctx.rect(x0 - l / 2, 0, l, H); ctx.clip();
  for (let r = 0; r < 3; r++) {
    const q = y - 1.05 - 0.75 * r + 0.07 * Math.sin(t * 1.7 + r * 2), dx = ((r * 1.7 + t * (r % 2 ? 0.25 : -0.2)) % s.passo + s.passo) % s.passo;
    for (let x = -SP.larga / 2 - dx; x < SP.larga / 2; x += s.passo) spr("fronte-pepe", x, q);
  }
  ctx.fillStyle = SP.pepe; ctx.fillRect(x0 - l / 2, py(y - 3.05), l, H); ctx.restore();
}
function alone(x, y, r, colore, alfa = 0.35) {         // luce delle lampade
  const g = ctx.createRadialGradient(px(x), py(y), 0, px(x), py(y), r * P); g.addColorStop(0, colore); g.addColorStop(1, "transparent");
  ctx.save(); ctx.globalCompositeOperation = "lighter"; ctx.globalAlpha = alfa; ctx.fillStyle = g; ctx.fillRect(px(x - r), py(y + r), 2 * r * P, 2 * r * P); ctx.restore();
}
```

`SP.sprite[nome]` = `{x, y, w, h, a?, ancoraX, ancoraY, u, punti?, linea?, larga?, rimbalza?, giro?, proboscide?, angolo?, scalaTesta?, passo?, margine?}`. `a` è la pagina dell'atlante (0 se manca), `u` i px dell'immagine per metro, `ancoraX/Y` sono in px dell'immagine. **`punti` e `linea` sono in metri dall'ancora, x a destra e y in GIÙ** (come il canvas): usa `punto()` e `quota()`.

## Gli sprite

### Zenzero (`zenzero-<posa>`): senza proboscide e senza fazzoletti

| Posa | Ancora | Note |
| --- | --- | --- |
| `gonfio-0` … `gonfio-4` | piedi | da riposo a pieno: `gonfio-0` è anche la posa in piedi |
| `seduto`, `starnuto`, `atterraggio`, `stordito`, `impolverato`, `felice` | piedi | `seduto` e `stordito` hanno la proboscide rilassata; `stordito` ha già le stelline; `felice` ha già la tazza |
| `volo-0` … `volo-7` | **centro del corpo** | 0 = in su, poi 45° in senso orario; la luce resta giusta |

Punti: `perno` (dove si attacca la proboscide), `centro`, `testa` (cappello o compagno), `coda1` … `coda4` (nodi dei fazzoletti, in ordine di riempimento). `giro` = gradi di rotazione della testa, `scalaTesta` = quanto cresce la proboscide, `angolo` = direzione della proboscide nella posa (0 destra, 90 su). La coda è a destra: con `flip: true` passa a sinistra insieme a tutti i punti.

`proboscide-puntata` è dritta verso destra con l'ancora nel perno (punto `punta` = narici, a 0,96 m): si disegna sempre **dopo** il corpo. `proboscide-rilassata` pende. `fazzoletto-magenta`, `-turchese`, `-zafferano`, `-blu` hanno l'ancora nel nodo. Fra un'inclinazione di volo e l'altra il resto (al più 22,5°) si ruota nel canvas: lo fa `volo()`. Per mirare a mezz'aria mentre si gonfia: `aMezzaria("gonfio-3", gradi, x, y)`.

La direzione di volo è opposta alla mira: con `mira` = m il corpo va verso m + 180, quindi l'inclinazione è `gradi = -90 - m`: `volo(-90 - m, x, y, { mira: m })`.

### Appoggi: ancora sulla linea dei piedi, al centro

| Sprite | Larghezza utile (m) | x | Linea (y in giù) |
| --- | --- | --- | --- |
| `balcone` | 2.66 | da -1.33 a 1.33 | piatto, y 0 |
| `mensola-vasi` | 2.26 | da -1.13 a 1.13 | piatto, y 0 |
| `cassa` | 1.04 | da -0.52 a 0.52 | piatto, y 0 |
| `tettoia-canne` | 2.44 | da -1.22 a 1.22 | piatto, y 0 |
| `cupoletta` | 1.24 | da -0.62 a 0.62 | piatto, y 0 |
| `cuscino` | 1.26 | da -0.63 a 0.63 | piatto, y 0 |
| `tappeto-teso` | 2.60 | da -1.30 a 1.30 | curvo: estremi y -0.20, centro y 0.00 |
| `girandola-pedana` | 1.75 | da -0.87 a 0.87 | piatto, y 0 |
| `terrazzo-nonna` | 5.52 | da -2.76 a 2.76 | piatto, y 0 |
| `tenda-magenta-0` | 2.40 | da -1.20 a 1.20 | curvo: estremi y -0.44, centro y -0.26 |
| `tenda-magenta-1` | 2.41 | da -1.21 a 1.21 | curvo: estremi y -0.44, centro y -0.56 |
| `tenda-magenta-2` | 2.44 | da -1.22 a 1.22 | curvo: estremi y -0.42, centro y -0.92 |
| `tenda-magenta-3` | 2.47 | da -1.24 a 1.24 | curvo: estremi y -0.41, centro y -1.21 |

Il bordo chiaro è #FFD98A pieno, senza ombre, e sta appena sotto la linea dei piedi. `quota(nome, x, y, xp)` dà l'altezza a cui si posano i piedi. Le tende (`tenda-magenta-0..3`, `tenda-turchese-0..3`: sgonfia, due fasi intermedie, gonfia) hanno **la stessa ancora in tutte le fasi**, il centro del bordo davanti: la linea sale mentre si gonfiano; la 3 ha `rimbalza`. Le altre misure della turchese sono uguali. `tappeto-teso` ha il punto `ganci` (a destra; a sinistra è specchiato). `terrazzo-nonna` ha `nonna`, `arrivo`, `pentola`. Il cuscino è lo stesso che tira il mercante, ingrandito. Il traforo del balcone e i piedi degli appoggi non sono appoggio.

### Cose da soffiare e da raccogliere

- `girandola-sostegno` (ancora = mozzo; punti `mozzo`, `carrucola`), `girandola-ruota` (ancora = mozzo, si ruota con `ang`), `girandola-ruota-veloce` (scia, quando gira forte), `girandola-pedana` (appoggio; punto `corda` = anello: da lì alla carrucola la corda la disegna il gioco, #D8B98A spessa 0,05 m).
- `cesto`, `pila-cesti` (alta 1,6 m), `cesto-pezzi`, `spezia-curcuma`, `spezia-paprica`, `spezia-indaco` (punto `cima`), `pepe-rosa` (punto `centro`): ancora alla base.
- `candita-arancia`, `-ciliegia`, `-dattero`, `-cedro`: ancora al centro.
- `sbuffo-0..5`: nuvola dello starnuto, ancora alla punta del naso, parte verso destra: `spr("sbuffo-2", px, py, { ang: -mira in radianti })`.
- `spezia-nuvola-0..7`: ancora al centro, neutra: `img: tinta(nome, "#F9C22E")` (curcuma), `"#E4461F"` (paprica), `"#5B74F0"` (indaco, schiarito perché si veda sul muro).
- `turbante`: ancora alla base; vola via dal mercante e serve da cappello.

### Abitanti

- `nonna-affacciata`, `-saluta`, `-corda` (punto `corda` = capo della corda calata), `-abbraccio`; `testa`. Ancora ai piedi.
- `mercante-dorme-0`, `-dorme-1` (respiro), `-sveglio` (il turbante è già in volo), `-tira` (ha il cuscino in mano; punto `mano`). Ancora alla base del suo tappeto.
- `tessitrice-tesse`, `-saluta`: col suo balconcino, senza bordo chiaro: non ci si atterra.
- `scimmietta-appesa` (ancora = la mano che si regge), `-corre`, `-corre-ladra` (col fazzoletto rubato), `-sorpresa` (punto `mano`).
- `topolino`, `upupa`, `tartaruga` con `-seduto` e `-volo`.

### Fondo

- Strisce `cesti`, `tintori`, `lampade`, `tetti`, `cielo`: `sfondo(nome, y1, y2)`. Ogni immagine ha 4 px ripetuti sopra e sotto (`margine`), così le giunte non si vedono anche a posizioni frazionarie.
- `cimasa` (ancora = cima del muro) chiude una corte sul cielo; `base-corte` (ancora = piede del muro) comincia quella dopo.
- `case-lontane` (larga 8 m, ancora alla base), `luna` (ancora al centro), `corda-stoffe` (ancora in alto al centro), `vasca-tintori`, `scala-pioli`: arredi spenti, non sono appoggi.
- `lampada-blu`, `-magenta`, `-zafferano`, `-turchese`, `lampada-spenta`: ancora al gancio, punto `luce`; l'alone lo fa `alone()`.
- `fronte-pepe`: passo 4,5 m; `pepe(y, t)` ne disegna tre file sfalsate con il pelo in y e riempie sotto con `SP.pepe`.

### Ordine di disegno

Cielo, luna, case; `sfondo` della corte, cimasa e base; arredi e lampade; appoggi; cose e abitanti; frutta; Zenzero; nuvole; fronte di pepe; colonne laterali e interfaccia.
