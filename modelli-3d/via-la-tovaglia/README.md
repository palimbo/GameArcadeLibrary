# Via la Tovaglia!: modelli 3D e sprite

I modelli low-poly di [Via la Tovaglia!](../../games/via-la-tovaglia/) si fanno in Blender, usato come modulo Python (`pip install bpy`, versione 5.3), solo con Cycles su CPU. Il gioco non carica file 3D: usa gli sprite già renderizzati, che stanno dentro la sua pagina.

| File | Cosa fa |
| --- | --- |
| `costruisci.py` | Costruisce i modelli, li esporta in `.glb` e fa `modelli.png` e `scena.png` |
| `sprite.py` | Li renderizza dalla camera di gioco su sfondo trasparente, con ancore, punti, basi, griglie della stoffa e poligoni delle ombre; e i fondali a tutto schermo |
| `atlante.py` | Disegna le ombre, impacchetta tutto in pagine WebP da al più 2048 × 2048 px, scrive `sprite.json` e il foglio di controllo |
| `inserisci.py` | Mette tutto in base64 nel blocco `<script type="text/plain" id="tovaglia-sprite">` di `games/via-la-tovaglia/index.html` |

```sh
python modelli-3d/via-la-tovaglia/sprite.py        # circa 4 minuti su 4 processori
python3 modelli-3d/via-la-tovaglia/atlante.py      # serve Pillow, non Blender
python3 modelli-3d/via-la-tovaglia/inserisci.py
```

`sprite.py` accetta i gruppi `fosco`, `oggetti`, `rotti`, `gatto`, `invitati`, `nastri`, `tavoli`, `tovaglie`, `fondali`, anche filtrati (`tovaglie:lunga`, `fondali:lago`). Le immagini intermedie vanno in `.prove/tovaglia-sprite/` (`grezzi/`, `pacco/`, `foglio.png`): dopo ogni modifica guarda il foglio (croce rossa = ancora, ellisse rossa = base, cerchietti = punti). Variabili: `CAMPIONI` (48), `Q_ATLANTE` (84), `Q_ALFA` (85), `Q_FONDALI` (72), `VELO` (0,16: quanto si schiariscono i fondali).

Peso: 3 pagine e 8 fondali, **circa 1,2 MB** incorporati.

## Punto di vista e coordinate

Camera ortografica a **30°** dall'alto, luce di mattina dall'alto a sinistra (le ombre vanno a destra e un po' in su). Tutto è in **unità** (il tavolo tondo è largo 3, Fosco è alto circa 2,1). L'origine è **a terra sotto il centro del tavolo**, x verso destra, y verso il fondo, z in su. Con P px del canvas per unità:

    X = x0 + x·P        Y = y0 − (y·0,5 + z·0,866)·P

| `SP.scena` | Canvas | P | (x0, y0) | Tavolo | Centro del piano (`piano`) | Piano sullo schermo |
| --- | --- | --- | --- | --- | --- | --- |
| `v` | 360 × 640 | 100 | (180, 430) | `tondo` | (180, 352) | ellisse 300 × 150: x 30-330, y 277-427 |
| `o` | 640 × 360 | 116 | (320, 312) | `lungo` | (320, 221,6) | 580 × 116: x 30-610, y 164-280 |

**Disposizione.** In verticale la tavola con gli oggetti e gli invitati sta nei due terzi alti (fino a y = 427); il lembo pende da 427 a circa 498 e sotto, sul prato, ci sono Fosco (a sinistra) e i cocci: il pollice tira ovunque sotto y = 427. In orizzontale la tovaglia lunga occupa tutta la larghezza (x 2-638), il lembo va da y = 280 al bordo basso e in alto resta la striscia di fondale (y 0-72) sopra le teste degli invitati; Fosco spunta a mezzo busto dall'angolo in basso a sinistra.

**Il piano utile** (`SP.tavoli`, in unità): `tondo` cerchio di raggio `r` 1,5, fascia d'oro per raggi fra `oro[0]` 1,16 e `oro[1]` 1,44; `lungo` rettangolo di semilati `a` 2,5 e `b` 1,0 con angoli di raggio 0,35, fascia d'oro a una distanza dal bordo fra 0,06 e 0,34 (sul tondo è la stessa distanza). `dentro(x, y)` dà la distanza dal bordo per tutti e due: l'oggetto è nella fascia se il centro della base ha 0,06 ≤ d ≤ 0,34. `stoffa` = misure della tovaglia distesa (larghezza, profondità).

## Come si usano in JavaScript

Codice provato (compone tutte e due le inquadrature); `ctx` è il contesto del canvas, già scalato perché 1 = 1 px del canvas di gioco.

```js
const SP = JSON.parse(document.getElementById("tovaglia-sprite").textContent);
const carica = (src) => { const i = new Image(); i.src = src; return i; };
const ATL = SP.atlanti.map((a) => carica(a.src));
const FONDI = {};                                       // si decodifica solo il fondale che serve
const fondo = (nome) => FONDI[nome + V] || (FONDI[nome + V] = carica(SP.fondali[nome][V]));
let V = "v", S = SP.scena.v;                            // "v" 360x640, "o" 640x360: S = {W, H, P, x0, y0, tavolo, piano, fosco}
const anim = (n) => SP.animazioni[n] || [n];
// (x, y, z) in unità -> canvas; x verso destra, y verso il fondo, z in su; origine a terra sotto il centro del tavolo
const terra = (x, y, z = 0) => [S.x0 + x * S.P, S.y0 - (y * SP.ky + z * SP.kz) * S.P];
const sulPiano = (x, y, z = 0) => terra(x, y, SP.hTavolo + z);      // z = altezza sopra la tavola
const dalPiano = (X, Y) => [(X - S.piano[0]) / S.P, (S.piano[1] - Y) / (S.P * SP.ky)];
// sprite con l'ancora in (X, Y); k = scala; ang (radianti) lo ruota attorno al bordo della base verso cui pende
function spr(nome, X, Y, { k = 1, flip = false, alfa = 1, ang = 0, g = ctx } = {}) {
  const s = SP.sprite[nome], f = k * S.P / (s.u || SP.u), r = (s.base || 0) / 2 * S.P * k * Math.sign(ang);
  g.save(); g.globalAlpha *= alfa; g.translate(X + r, Y); g.rotate(ang); g.translate(-r, 0); if (flip) g.scale(-1, 1);
  g.drawImage(ATL[s.a || 0], s.x, s.y, s.w, s.h, -s.ancoraX * f, -s.ancoraY * f, s.w * f, s.h * f);
  g.restore();
}
const POSE = { brocca: 1, calice: 1, zuppiera: 1, candelabro: 1 };
// oggetto in piedi o che pende di `gradi` (> 0 a destra): sceglie la posa e ruota solo il resto
function oggetto(nome, X, Y, gradi = 0, o = {}) {
  const a = Math.abs(gradi), q = POSE[nome] ? (a < 7.5 ? 0 : a < 22.5 ? 15 : 30) : 0, sx = gradi < 0;
  const n = !q ? nome : nome === "brocca" && sx ? `brocca-sx${q}` : `${nome}-${q}`;
  spr(n, X, Y, { ...o, flip: !!q && sx && nome !== "brocca", ang: (gradi - Math.sign(gradi) * q) * Math.PI / 180 });
}
// ombra di un oggetto: si stacca (scivola via dalla luce, si allarga e sbiadisce) quando pende
function ombra(nome, X, Y, gradi = 0, o = {}) {
  const t = Math.min(1, Math.abs(gradi) / 35);
  spr("ombra-" + nome, X + gradi * 0.35, Y + t * 3, { ...o, k: 1 + 0.15 * t, alfa: 1 - 0.45 * t });
}
// contorno del piano ristretto di d unità (per le ombre: ctx.clip(); per la fascia d'oro: due contorni ed "evenodd")
function bordoTavolo(g, d = 0) {
  const t = SP.tavoli[S.tavolo], [X, Y] = S.piano, P = S.P;
  if (t.forma === "cerchio") { const r = (t.r - d) * P; g.moveTo(X + r, Y); g.ellipse(X, Y, r, r * SP.ky, 0, 0, 7); g.closePath(); return; }
  const a = (t.a - d) * P, b = (t.b - d) * P, r = Math.max(0.04, t.raggio - d) * P, e = SP.ky;
  g.moveTo(X + a, Y + (b - r) * e); g.ellipse(X + a - r, Y + (b - r) * e, r, r * e, 0, 0, Math.PI / 2);
  g.ellipse(X - a + r, Y + (b - r) * e, r, r * e, 0, Math.PI / 2, Math.PI); g.ellipse(X - a + r, Y - (b - r) * e, r, r * e, 0, Math.PI, Math.PI * 1.5);
  g.ellipse(X + a - r, Y - (b - r) * e, r, r * e, 0, Math.PI * 1.5, Math.PI * 2); g.closePath();
}
// distanza dal bordo della tavola (unità, > 0 dentro); fascia d'oro se 0.06 <= d <= 0.34
function dentro(x, y) {
  const t = SP.tavoli[S.tavolo]; if (t.forma === "cerchio") return t.r - Math.hypot(x, y);
  const qx = Math.abs(x) - t.a + t.raggio, qy = Math.abs(y) - t.b + t.raggio;
  return t.raggio - Math.hypot(Math.max(qx, 0), Math.max(qy, 0)) - Math.min(0, Math.max(qx, qy));
}
// --- tovaglia con la fantasia: si prepara una volta (canvas fuori schermo) e poi si disegna come uno sprite
const nodi = {};
function griglia(nome) {
  if (nodi[nome]) return nodi[nome];
  const g = SP.sprite[nome].griglia, b = Uint8Array.from(atob(g.p), (c) => c.charCodeAt(0));
  return (nodi[nome] = { nx: g.nx, ny: g.ny, p: new Int16Array(b.buffer) });
}
// tessuto = canvas quadrato con la stoffa distesa (riga in alto = lembo di dietro, in basso = lembo davanti)
function vesti(nome, tessuto) {
  const s = SP.sprite[nome], { nx, ny, p } = griglia(nome), u = s.u, T = tessuto.width;
  const c = document.createElement("canvas"); c.width = s.w; c.height = s.h; const g = c.getContext("2d");
  const N = (i, j) => { const q = 3 * (j * (nx + 1) + i); return [s.ancoraX + p[q] * u / 1000, s.ancoraY + p[q + 1] * u / 1000, p[q + 2]]; };
  const celle = [];
  for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const q = [N(i, j), N(i + 1, j), N(i + 1, j + 1), N(i, j + 1)]; celle.push([q[0][2] + q[1][2] + q[2][2] + q[3][2], i, j, q]); }
  celle.sort((a, b) => a[0] - b[0]);                    // prima le lontane
  const tri = (A, B, C, a, b, c3) => {                  // triangolo del tessuto (a, b, c3) sul triangolo (A, B, C)
    const d = (b[0] - a[0]) * (c3[1] - a[1]) - (c3[0] - a[0]) * (b[1] - a[1]);
    const m = (k) => { const e = ((B[k] - A[k]) * (c3[1] - a[1]) - (C[k] - A[k]) * (b[1] - a[1])) / d, f = ((C[k] - A[k]) * (b[0] - a[0]) - (B[k] - A[k]) * (c3[0] - a[0])) / d; return [e, f, A[k] - e * a[0] - f * a[1]]; };
    const X = m(0), Y = m(1), mx = (A[0] + B[0] + C[0]) / 3, my = (A[1] + B[1] + C[1]) / 3;
    const l = (q) => { const dx = q[0] - mx, dy = q[1] - my, L = Math.hypot(dx, dy) || 1; return [q[0] + dx / L * 1.2, q[1] + dy / L * 1.2]; };
    g.save(); g.beginPath(); g.moveTo(...l(A)); g.lineTo(...l(B)); g.lineTo(...l(C)); g.clip();
    g.transform(X[0], Y[0], X[1], Y[1], X[2], Y[2]); g.drawImage(tessuto, 0, 0); g.restore();
  };
  for (const [, i, j, q] of celle) {
    const a = [i / nx * T, (1 - j / ny) * T], b = [(i + 1) / nx * T, a[1]], c3 = [b[0], (1 - (j + 1) / ny) * T], d = [a[0], c3[1]];
    tri(q[0], q[1], q[2], a, b, c3); tri(q[0], q[2], q[3], a, c3, d);
  }
  const im = [ATL[s.a || 0], s.x, s.y, s.w, s.h, 0, 0, s.w, s.h];
  g.globalCompositeOperation = "multiply"; g.drawImage(...im);          // le ombre e l'orlo dello sprite neutro
  g.globalCompositeOperation = "destination-in"; g.drawImage(...im);    // e la sua sagoma
  return c;
}
// la tovaglia (vestita o neutra) va sempre con l'ancora in (S.x0, S.y0), tranne "-terra" che va dove si vuole
function tovaglia(nome, vestita, X = S.x0, Y = S.y0) {
  const s = SP.sprite[nome], f = S.P / s.u;
  if (!vestita) return spr(nome, X, Y);
  ctx.drawImage(vestita, X - s.ancoraX * f, Y - s.ancoraY * f, s.w * f, s.h * f);
}
// le quattro fantasie, sulla stoffa distesa di larg x prof unità
function tessuto(fantasia, [larg, prof]) {
  const T = 512, c = document.createElement("canvas"); c.width = c.height = T; const g = c.getContext("2d");
  g.scale(T / larg, T / prof); g.fillStyle = "#fffdf8"; g.fillRect(0, 0, larg, prof);
  if (fantasia === "quadretti") { g.fillStyle = "rgba(155,115,205,.45)"; for (let x = 0; x < larg; x += 0.5) g.fillRect(x, 0, 0.25, prof); for (let y = 0; y < prof; y += 0.5) g.fillRect(0, y, larg, 0.25); }
  if (fantasia === "righe") { for (let x = 0, k = 0; x < larg; x += 0.3, k++) { g.fillStyle = k % 2 ? "#fffdf8" : "#8ec5e8"; g.fillRect(x, 0, 0.3, prof); } }
  if (fantasia === "limoni") for (let j = 0, y = 0.25; y < prof; y += 0.5, j++) for (let x = j % 2 ? 0.55 : 0.25; x < larg; x += 0.6) {
    g.save(); g.translate(x, y); g.rotate(j % 2 ? 0.6 : -0.5); g.fillStyle = "#6fbf73"; g.beginPath(); g.ellipse(0.13, -0.1, 0.1, 0.045, -0.5, 0, 7); g.fill();
    g.fillStyle = "#f7d73e"; g.beginPath(); g.ellipse(0, 0, 0.15, 0.105, 0, 0, 7); g.fill(); g.beginPath(); g.ellipse(0.14, 0, 0.05, 0.04, 0, 0, 7); g.fill(); g.restore(); }
  if (fantasia === "pizzo") { g.fillStyle = "#f3b9c8"; g.fillRect(0, 0, larg, prof); g.fillStyle = "#fffdf8"; g.strokeStyle = "#fffdf8"; g.lineWidth = 0.03;
    for (let j = 0, y = 0.2; y < prof; y += 0.4, j++) for (let x = j % 2 ? 0.4 : 0.2; x < larg; x += 0.4) { for (let k = 0; k < 6; k++) { g.beginPath(); g.arc(x + 0.075 * Math.cos(k * 1.047), y + 0.075 * Math.sin(k * 1.047), 0.034, 0, 7); g.fill(); } g.beginPath(); g.arc(x, y, 0.15, 0, 7); g.stroke(); } }
  return c;
}
```

`SP.sprite[nome]` = `{x, y, w, h, a?, ancoraX, ancoraY, u?, base?, alto?, gradi?, punti?, griglia?}`: `a` pagina dell'atlante (0 se manca), `u` px dell'immagine per unità (`SP.u` = 200 se manca), `ancoraX/Y` e `punti` in px dell'immagine, `base` larghezza dell'appoggio e `alto` altezza in unità. `vesti()` costa qualche decina di ms: si preparano le fasi di una tovaglia mentre entra la tavola, non durante lo strappo. Prima di disegnare aspetta `Promise.all(ATL.map((i) => i.decode()))` e il fondale.

### Ordine di disegno

1. fondale `fondo(nome)` su tutto il canvas;
2. nastri del vento, poi `ombra-invitato` e invitati;
3. `ombra-tavolo-<t>-vestito` (o `ombra-tavolo-<t>` senza tovaglia) e `tavolo-<t>`, ancora (x0, y0);
4. tovaglia, stessa ancora (x0, y0) in tutte le fasi tranne `terra`: la parte coperta dal tavolo è già tolta, quindi tavolo e stoffa combaciano;
5. mentre si sistema, la fascia d'oro sopra la stoffa: `beginPath(); bordoTavolo(ctx, .06); bordoTavolo(ctx, .34); fill("evenodd")` con oro al 55%;
6. ombre degli oggetti dentro `clip()` di `bordoTavolo(ctx, 0)`;
7. oggetti dal più lontano (y grande) al più vicino, con `sulPiano(x, y)`. Il piano è lo stesso con e senza tovaglia: togliendola gli oggetti non si spostano;
8. macchie, cocci e tovaglia a terra, poi Fosco con la sua ombra.

Con la gamba corta basta ruotare di 1-2° attorno a `S.piano` i punti da 3 a 7. Con la doppia tovaglia si disegna sotto la `tesa` della seconda fantasia e sopra la prima che si sfila.

## Che cosa c'è

**Fosco** (ancora fra i piedi, `punti.mani`): `fosco-pronto`, `fosco-strappo`, `fosco-attesa`, `fosco-inchino-0/1`, `fosco-mani-nei-capelli`, `fosco-lavapiatti`; l'ombra è `ombra-` + nome (`ombra-fosco-inchino` per il fotogramma 0, `ombra-fosco-inchino-1` per l'altro). Mentre tira va in `S.fosco.pronto` (tovaglia tesa e tirata) o `S.fosco.strappo` (dalle altre fasi in poi) con `k = S.fosco.k` (1 e 0,8): così le mani stanno sulla stoffa. Le altre pose vanno dove si vuole, per esempio in verticale `terra(-0.8, -3.2)`.

**Oggetti** (ancora = centro della base; `base` in unità):

| Sprite | base | Pose inclinate | Rotto | Macchia |
| --- | --- | --- | --- | --- |
| `piatto` | 0,38 | | `piatto-rotto` | |
| `calice` | 0,30 | `calice-15`, `-30` | `calice-rotto` | `macchia-vino` |
| `bottiglia` | 0,25 | | `bottiglia-rotta` | `macchia-vino` |
| `brocca` | 0,30 | `brocca-15`, `-30`, `brocca-sx15`, `brocca-sx30` | `brocca-rotta` | `macchia-acqua` |
| `zuppiera` | 0,34 | `zuppiera-15`, `-30` | `zuppiera-rotta` | `macchia-minestra` |
| `candelabro` (e `candelabro-spento`) | 0,38 | `candelabro-15`, `-30` | `candelabro-caduto` | |
| `torta-1`, `torta-2`, `torta-3`, `sposini` | 0,80 · 0,60 · 0,40 · 0,26 | | `torta-spiaccicata` | |
| `piramide` (e `piramide-onda`, che traballa a destra) | 0,90 | | `piramide-rotta` | |
| `vassoio` | 0,76 | | `branzino` (il pesce che vola) | |

Le pose pendono a destra (a sinistra si specchiano; la brocca ha le sue `-sx`) e hanno già la rotazione attorno al bordo, con l'ancora dov'era il centro della base: `oggetto()` ruota solo la differenza. Gli strati della torta si impilano: ognuno sta `alto · P · 0,866` px sopra quello di sotto (0,22 · 0,20 · 0,18). Le ombre sono `ombra-<nome>` per gli oggetti dritti e per i rotti (`ombra-torta-1` è quella della torta intera; le macchie, `branzino`, `candelabro-spento` e `piramide-onda` non ne hanno).

**Gatto**: `anim("gatto-dorme")` (6 fotogrammi, il respiro), `gatto-occhio`, `anim("gatto-cammina")` (6, verso destra: si specchia), `gatto-stiracchia`; ombre `ombra-gatto-dorme`, `ombra-gatto-cammina`, `ombra-gatto-stiracchia`.

**Invitati** `sposa`, `sposo`, `zio`, `nonna`, `bambina`: `<chi>-tranquillo`, `<chi>-occhi`, `anim("<chi>-applauso")` (2); `zio-branzino`; `punti.testa`; ombra `ombra-invitato`. Posti provati, da passare a `terra()`:

```js
const POSTI = {
  v: { nonna: [-1.42, 1.75, .15], sposa: [-.74, 2.1, .15], sposo: [0, 2.15, .15], zio: [.78, 2.1, .15], bambina: [1.45, 1.7, .2] },
  o: { nonna: [-2, 1.25, .1], sposa: [-1.05, 1.35, .1], sposo: [-.1, 1.35, .1], zio: [.9, 1.35, .1], bambina: [1.95, 1.25, .2] } };
```

**Nastri del vento** (ancora ai piedi del palo): `nastri-0` calmi, `nastri-1` si alzano, `anim("nastri-vento")` (3). Posti provati: `terra(-1.68, 1.5)` con k 0,8 in verticale, `terra(1.4, 1.5)` con k 0,7 in orizzontale.

**Tavoli** `tavolo-tondo`, `tavolo-lungo`: senza tovaglia, con la fascia d'oro; ancora a terra sotto il centro.

**Tovaglie** neutre `tovaglia-<tonda|lunga>[-bagnata]-<fase>` con le fasi `tesa`, `tirata`, `arricciata`, `aria`, `via`; e `tovaglia-<tonda|lunga>-piega-<fase>` per le prime tre (poi si usano `aria` e `via` normali). A terra: `tovaglia-tonda-terra` e `tovaglia-tonda-bagnata-terra`, per tutti e due i tavoli, ancora al centro del mucchio (ombra `ombra-tovaglia-tonda-terra`). `punti.presa` = dove la stringono le mani. `griglia` = nodi della stoffa sullo schermo (Int16 in base64: x, y, vicinanza, in millesimi di unità dall'ancora; riga 0 = lembo davanti), con cui `vesti()` stende la fantasia seguendo le pieghe. La bagnata è già più scura: la fantasia ci si moltiplica sopra.

**Fondali** `giardino`, `lago`, `salone`, `veranda`: `SP.fondali[nome].v` e `.o`, a tutto schermo (1,5 px per px del canvas).
