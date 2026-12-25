# Il Dentista dei Draghi: modelli 3D e sprite

I modelli low-poly di [Il Dentista dei Draghi](../../games/dentista-dei-draghi/) si fanno in Blender, usato come modulo Python (`pip install bpy`, versione 5.3), solo con Cycles su CPU. Il gioco non carica file 3D: usa gli sprite già renderizzati, che stanno dentro la sua pagina.

| File | Cosa fa |
| --- | --- |
| `costruisci.py` | Costruisce i modelli, li esporta in `.glb` e fa `modelli.png` e `scena.png`. `formato("o")` allarga il muso per lo schermo orizzontale |
| `sprite.py` | Li renderizza di fronte su sfondo trasparente, a pezzi, con ancore e punti |
| `atlante.py` | Impacchetta tutto in pagine WebP da al più 2048 × 2048 px, calcola le ancore dei denti nei due formati, scrive `sprite.json` e il foglio di controllo |
| `inserisci.py` | Mette tutto in base64 nel blocco `<script type="text/plain" id="dentdrago-sprite">` di `games/dentista-dei-draghi/index.html` |

```sh
python modelli-3d/dentista-dei-draghi/sprite.py        # circa 6 minuti su 4 processori
python3 modelli-3d/dentista-dei-draghi/atlante.py      # serve Pillow, non Blender
python3 modelli-3d/dentista-dei-draghi/inserisci.py
```

`sprite.py` accetta i gruppi `cranio`, `mento`, `retro`, `facce`, `lingua`, `denti`, `strumenti`, `oggetti`, `effetti`, `studio`, `ritratti`, `fondi`, anche filtrati (`cranio:violetta`). Gruppi diversi si possono lanciare insieme, due alla volta; `cranio`, `mento` e `retro` sono i più lunghi e per stare in un minuto si dividono col filtro (`cranio:verdone`). Un gruppo non va lanciato due volte insieme: scrive un solo `meta-<gruppo>.json`. Le immagini intermedie vanno in `.prove/dentdrago-sprite/`: dopo ogni modifica guarda `foglio.png` (croce rossa = ancora, cerchietti = punti). Variabili: `CAMPIONI` (40; 12 per le prove), `Q_ATLANTE` (82), `Q_ALFA` (88), `Q_FONDI` (72).

Peso: quattro pagine di atlante (164 sprite) e 2 fondi, **circa 1,28 MB** incorporati.

## Disposizione nei due formati

Vista di fronte, ortografica, senza alzata. Tutto è in **unità del modello** (un canino è alto 1,8): x dal centro del muso, y **in su**. `SP.quadri[f]` dice dove sta ogni cosa.

| | `v` verticale | `o` orizzontale |
| --- | --- | --- |
| Canvas | 360 × 640 | 640 × 360 |
| Punti per unità `P` | 36 | 30 |
| Centro del muso `cx`, quota 0 `base` | x 180, y 626 | x 292, y 370 |
| Muso | riempie la larghezza, tutto visibile: libera per punteggio e tempo la fascia y 0-45 | x 40-545, fronte tagliata in alto |
| Bocca aperta | da y 250 a y 527, larga 281 punti | da y 124 a y 288, larga 456 punti |
| Occhi (palpebre), narici | y 104 e y 172 | y 45 e y 64: accanto, sempre in vista |
| Naso da accarezzare | y 158, fra le narici | y 52, fra le narici |
| Denti | 7 sopra, 7 sotto, 2 in fondo, 1 del giudizio | 11 sopra, 11 sotto, 2 in fondo, 1 del giudizio |
| Mento (niente da leggere) | da y 530 in giù | da y 290 in giù |
| Strumento | 70 punti sopra il dito | 60 in alto e fino a 36 verso il centro |
| Colonna dei pazienti | (gettoni in alto) | centro x 604, larga 56 |

In orizzontale il muso è un altro modello, non lo stesso stirato: bocca larga quasi il doppio, occhi scesi ai lati delle narici. Denti, occhi, narici, lingua e strumenti sono gli stessi sprite, riposizionati.

### La bocca si muove a pezzi rigidi

Il **mento** è uno sprite solo che sale e scende; il **cranio** pure, di poco. I denti di sotto si muovono col mento e quelli di sopra col cranio, quindi restano piantati in ogni posa e anche a metà fra due pose: `fraPose(a, b, t)`. Le guance e la gola si stirano fra le due gengive. Le pose di `Q.pose` sono `{ cranio, mento }`, spostamenti in su in unità:

| Posa | Quando | v | o |
| --- | --- | --- | --- |
| `aperta` | lavoro | 0, 0 | 0, 0 |
| `sbadiglio` | bocca spalancata | 0,5, -0,75 | 0,35, -0,55 |
| `trema` | avviso del morso: la mandibola si alza di poco | -0,15, 0,55 | -0,12, 0,45 |
| `socchiusa` | mentre si chiude | -0,7, 2,6 | -0,45, 1,7 |
| `chiusa` | morso | -2, 5,35 | -1,1, 4,15 |
| `sorriso` | fine visita | -1, 2,9 | -0,4, 1,3 |

A bocca chiusa fondo e giudizio spariscono dietro il labbro da soli.

### Ancore dei denti

`Q.denti` = elenco di `{ fila, i, tipo, x, y, ang, flip, k }`: `fila` è `sopra`, `sotto`, `fondo` o `giudizio`; (x, y) è la radice a bocca aperta, `ang` i gradi orari. `sede(d, posa)` dà la posizione nella posa voluta. Gli oggetti incastrati prendono il posto di un dente.

## Come si usano in JavaScript

Codice provato (compone la scena nei due formati); `ctx` è il contesto del canvas, già scalato perché 1 = 1 punto del canvas di gioco. Dev'essere un `let`: `ritratto()` lo scambia per un momento.

```js
const SP = JSON.parse(document.getElementById("dentdrago-sprite").textContent);
const carica = (src) => { const i = new Image(); i.src = src; return i; };
const ATL = SP.atlanti.map((a) => carica(a.src));
const FONDI = Object.fromEntries(Object.entries(SP.fondi).map(([n, s]) => [n, carica(s.src)]));
// prima di disegnare: await Promise.all([...ATL, ...Object.values(FONDI)].map((i) => i.decode()))
let F = "v", Q = SP.quadri[F];                                   // "o" in orizzontale
const formato = (f) => { F = f; Q = SP.quadri[f]; };
const px = (x) => Q.cx + x * Q.P, py = (y) => Q.base - y * Q.P;  // unità -> punti del canvas
const ux = (X) => (X - Q.cx) / Q.P, uy = (Y) => (Q.base - Y) / Q.P;

// PAZIENTI RICOLORATI: ogni sprite del drago si ridipinge una volta sola e resta in memoria
const TINTE = new Map();
function ritaglio(nome) {                                        // copia dello sprite in un canvas suo
  const s = SP.sprite[nome], c = document.createElement("canvas"); c.width = s.w; c.height = s.h;
  c.getContext("2d").drawImage(ATL[s.a || 0], s.x, s.y, s.w, s.h, 0, 0, s.w, s.h); return c;
}
function tinto(nome, colori) {
  const chiave = nome + JSON.stringify(colori); if (TINTE.has(chiave)) return TINTE.get(chiave);
  const c = ritaglio(nome), g = c.getContext("2d"), im = g.getImageData(0, 0, c.width, c.height), d = im.data;
  const S = SP.sprite[nome], fq = SP.quadri[nome.slice(-1)], A = fq && fq.A, gengiva = nome.startsWith("cranio-") ? -fq.arcoSu : nome.startsWith("mento-") ? fq.arcoGiu : 0;
  for (let i = 0; i < d.length; i += 4) {
    if (!d[i + 3]) continue;
    const r = d[i] / 255, v = d[i + 1] / 255, b = d[i + 2] / 255, M = Math.max(r, v, b), m = Math.min(r, v, b), k = M - m;
    if (k < 0.035) continue;
    let h = M === r ? ((v - b) / k) % 6 : M === v ? (b - r) / k + 2 : (r - v) / k + 4; h = (h * 60 + 360) % 360;
    const l0 = (M + m) / 2, s0 = k / (1 - Math.abs(2 * l0 - 1)); if (h > 8 && h < 58 && s0 > 0.8) continue;       // la brace non si tocca
    if (gengiva && h > 316 && h < 348) {                          // l'orlo di gengiva resta rosa: sta lungo l'arco della bocca
      const X = (i / 4 % c.width - S.ancoraX) / S.u, Y = (S.ancoraY - Math.floor(i / 4 / c.width)) / S.u;
      if (Math.abs(Y - gengiva * Math.min(1, Math.abs(X) / A) ** 2 + Math.sign(gengiva) * -0.09) < 0.22) continue;
    }
    if (h < colori[0][0]) h += 360;
    const j = colori.findIndex((t) => t[0] > h); if (j < 1) continue;
    const p = colori[j - 1], q = colori[j], z = (h - p[0]) / (q[0] - p[0]), mix = (n) => p[n] + (q[n] - p[n]) * z, H = mix(1);
    const s = Math.min(1, s0 * mix(2)), l = Math.min(0.96, l0 * mix(3)), a = s * Math.min(l, 1 - l);
    const f = (n) => { const t = (n + H / 30) % 12; return 255 * (l - a * Math.max(-1, Math.min(t - 3, 9 - t, 1))); };
    d[i] = f(0); d[i + 1] = f(8); d[i + 2] = f(4);
  }
  g.putImageData(im, 0, 0); TINTE.set(chiave, c); return c;
}
let tinta = null;                                                // colori del paziente che si sta disegnando
const DEL_DRAGO = /^(cranio|mento|guancia|gota|collo|palpebre|ciglio|narice|seduto)-/;

// sprite con l'ancora in (x, y) unità; ang in gradi orari attorno all'ancora; k, kx, ky scala; flip specchia
function spr(nome, x, y, { k = 1, kx = 1, ky = 1, ang = 0, flip = false, alfa = 1 } = {}) {
  const s = SP.sprite[nome], f = k * Q.P / s.u;
  ctx.save(); ctx.globalAlpha *= alfa; ctx.translate(px(x), py(y)); ctx.rotate(ang * Math.PI / 180); ctx.scale((flip ? -f : f) * kx, f * ky);
  if (tinta && DEL_DRAGO.test(nome)) ctx.drawImage(tinto(nome, tinta), -s.ancoraX, -s.ancoraY);
  else ctx.drawImage(ATL[s.a || 0], s.x, s.y, s.w, s.h, -s.ancoraX, -s.ancoraY, s.w, s.h);
  ctx.restore();
}
// un punto dello sprite -> unità del quadro (stessi parametri di spr)
function punto(nome, p, x, y, { k = 1, ang = 0, flip = false } = {}) {
  const q = SP.sprite[nome].punti[p], a = (flip ? -q[0] : q[0]) * k, b = q[1] * k, g = ang * Math.PI / 180;
  return [x + a * Math.cos(g) - b * Math.sin(g), y - (a * Math.sin(g) + b * Math.cos(g))];
}

// LA BOCCA. posa: nome di Q.pose oppure { cranio, mento } (unità in su); fra due pose si interpola
const posa = (p) => typeof p === "string" ? Q.pose[p] : p;
const fraPose = (a, b, t) => { a = posa(a); b = posa(b); return { cranio: a.cranio + (b.cranio - a.cranio) * t, mento: a.mento + (b.mento - a.mento) * t }; };
// dove sta un dente (o un oggetto) di Q.denti nella posa data: è l'ancora della radice
const sede = (d, p) => ({ x: d.x, y: d.y + (d.fila === "sopra" ? posa(p).cranio : posa(p).mento), ang: d.ang, flip: d.flip, k: d.k });
const nomeDente = (d, v) => d.tipo === "giudizio" ? "giudizio-" + v : `${d.tipo}-${d.fila === "sopra" ? "sopra" : "sotto"}-${v}`;

// IL TARTARO SI CANCELLA CON UNA MASCHERA: una copia dello sprite sporco da bucare dove passa lo strumento
const tartaro = (d) => ritaglio(nomeDente(d, "tartaro"));
// strofina: (x, y) punta dello strumento e r raggio, in unità del quadro; p = posa del momento
function strofina(maschera, d, p, x, y, r) {
  const s = SP.sprite[nomeDente(d, "tartaro")], q = sede(d, p), g = -q.ang * Math.PI / 180, f = s.u / q.k;
  const a = x - q.x, b = q.y - y, c = maschera.getContext("2d"); let X = a * Math.cos(g) - b * Math.sin(g); const Y = a * Math.sin(g) + b * Math.cos(g);
  if (q.flip) X = -X;
  c.save(); c.globalCompositeOperation = "destination-out"; c.beginPath(); c.arc(s.ancoraX + X * f, s.ancoraY + Y * f, r * f, 0, 7); c.fill(); c.restore();
}
// quanto è rimasto, da 1 (tutto) a 0: si misura su una copia piccola, un paio di volte al secondo
function rimasto(maschera, d) {
  const conta = (img) => { const c = document.createElement("canvas"); c.width = c.height = 24; const g = c.getContext("2d", { willReadFrequently: true }); g.drawImage(img, 0, 0, 24, 24); const z = g.getImageData(0, 0, 24, 24).data; let n = 0; for (let i = 3; i < z.length; i += 4) n += z[i]; return n; };
  const n = nomeDente(d, "tartaro"); rimasto[n] = rimasto[n] || conta(ritaglio(n)); return conta(maschera) / rimasto[n];
}
// stato: { sporco: canvas di tartaro() | true | false, oro, oggetto: nome, vuoto }
function dente(d, p, stato = {}) {
  if (stato.vuoto) return;
  const q = sede(d, p), o = { ang: q.ang, flip: q.flip, k: q.k };
  if (stato.oggetto) return spr("ogg-" + stato.oggetto, q.x, q.y + (d.fila === "sopra" ? 0.45 : -0.45), { ang: (d.fila === "sopra" ? 180 : 0) + (d.x > 0 ? -12 : 12) });
  if (d.fila === "fondo" || d.fila === "giudizio") spr("gengiva-fondo", q.x, q.y - 0.05, { k: d.tipo === "giudizio" ? 1.15 : 0.95 });
  spr(nomeDente(d, stato.oro ? "oro" : "lucido"), q.x, q.y, o);
  if (stato.sporco === true) spr(nomeDente(d, "tartaro"), q.x, q.y, o);
  else if (stato.sporco) {
    const s = SP.sprite[nomeDente(d, "tartaro")], f = q.k * Q.P / s.u;
    ctx.save(); ctx.translate(px(q.x), py(q.y)); ctx.rotate(q.ang * Math.PI / 180); ctx.scale(q.flip ? -f : f, f); ctx.drawImage(stato.sporco, -s.ancoraX, -s.ancoraY); ctx.restore();
  }
  if (d.fila === "giudizio" && stato.gufo !== false) spr("gufo", ...punto("giudizio-lucido", "gufo", q.x, q.y, o));
}

// IL DRAGO. id: chiave di SP.draghi. stati: array parallelo a Q.denti (vedi dente). Il resto è l'espressione:
// occhi: aperte mezze chiuse felici irritate, oppure "tremano" (serve t in secondi); ciglia: gradi, + = aggrottate;
// narici: [sinistra, destra] accese; sguardo: [x, y] da -1 a 1; lingua: piatta mezza arricciata spinge
function drago(id, { p = "aperta", stati = [], occhi = "aperte", ciglia = 0, narici = [false, false], sguardo = [0, -0.4], lingua = "piatta", t = 0, x = 0, y = 0, specchio = false } = {}) {
  const D = SP.draghi[id], b = D.base, z = posa(p), su = Q.su + z.cranio, giu = Q.giu + z.mento;
  ctx.save(); ctx.translate(x * Q.P, -y * Q.P); if (specchio) { ctx.translate(2 * Q.cx, 0); ctx.scale(-1, 1); }
  tinta = D.colori || null;
  const lati = (f) => { f(1, false); f(-1, true); };
  spr(`collo-${b}-${F}`, 0, Q.giu);
  const stira = (n) => (su - giu) / SP.sprite[n].alto;           // gola e guance si stirano fra le due gengive
  const gote = () => lati((s, flip) => spr(`gota-${b}-${F}`, 0, su, { flip })), quasiChiusa = stira("gola-" + F) < 0.42;
  gote(); if (stira("gola-" + F) > 0.15) spr("gola-" + F, 0, su, { ky: stira("gola-" + F) });
  if (!quasiChiusa) lati((s, flip) => spr(`guancia-${b}-${F}`, 0, su, { flip, ky: stira(`guancia-${b}-${F}`) }));
  const riccia = lingua === "mezza" || lingua === "arricciata", L = () => spr("lingua-" + lingua, 0, giu, riccia ? { k: Q.riccia } : { kx: Q.lingua[0], ky: Q.lingua[1] });
  const fila = (f) => Q.denti.forEach((d, i) => { if (d.fila === f) dente(d, z, stati[i]); });
  fila("giudizio"); fila("fondo"); if (lingua !== "spinge") L(); fila("sotto");
  spr(`mento-${b}-${F}`, 0, giu); if (quasiChiusa) gote();       // a bocca chiusa le guance coprono gli angoli del mento
  if (lingua === "spinge") L();
  fila("sopra");
  spr(`cranio-${b}-${F}`, 0, su);
  const c = z.cranio, k = D.occhio, trema = occhi === "tremano", n = Math.floor(t * 16) % 2;
  lati((s, flip) => spr(`narice-${b}-${narici[s < 0 ? 0 : 1] ? "accesa" : "spenta"}`, s * Q.narice[0], Q.narice[1] + c, { flip }));
  lati((s, flip) => {
    const ex = s * (Q.occhio[0] + 0.18 * (k - 1)) + (trema ? (n ? 0.05 : -0.05) : 0), ey = Q.occhio[1] + 0.25 * (k - 1) + c;
    spr("occhio", ex, ey, { k });
    spr("pupilla", ex + sguardo[0] * 0.42 * k - s * 0.1, ey + sguardo[1] * 0.42 * k, { k });
    spr("riflesso", ex, ey, { k });
    spr(`palpebre-${b}-${trema ? "tremano-" + n : occhi}`, ex, ey, { flip });
    spr("ciglio-" + b, ex, ey + 1.18 * k + 0.1 - 0.012 * Math.max(0, ciglia), { flip, ang: -s * ciglia });
    if (trema) spr("tremito-" + n, ex, ey, { flip, k });
  });
  tinta = null; ctx.restore();
}
// un drago intero in un canvas suo, alto h punti (coda dei pazienti, foto «prima», seconda testa in attesa)
function ritratto(id, opz = {}, h = 120, dpr = 2) {
  const c = document.createElement("canvas"), v = F, vecchio = ctx; c.height = Math.round(h * dpr); c.width = Math.round(c.height * 0.63);
  formato("v"); ctx = c.getContext("2d"); const k = c.height / 18.2 / Q.P; ctx.setTransform(k, 0, 0, k, c.width / 2 - Q.cx * k, c.height - Q.base * k);
  drago(id, opz); ctx = vecchio; formato(v); return c;
}
// dove nasce il fumo: (x, y) della narice (lato -1 o 1)
const bocchetta = (lato, p) => [lato * Q.narice[0], Q.narice[1] + 0.1 + posa(p).cranio];
function fumo(lato, p, t) { const f = SP.animazioni.fumo, i = Math.floor(t * 9) % f.length; spr(f[i], ...bocchetta(lato, p), { ang: lato * (F === "v" ? 13 : 48), flip: lato < 0, k: F === "v" ? 1 : 0.85 }); }
// vampata: passo da 0 a 1; k 1 = larga 6 unità
function vampata(x, y, passo, k = 1) { const f = SP.animazioni.fiammata; spr(f[Math.min(f.length - 1, Math.floor(passo * f.length))], x, y, { k }); }

// STRUMENTO E DOTTORESSA: la PUNTA sta in (x, y); ang 0 = manico in giù; ruotano insieme attorno alla punta
function strumento(nome, x, y, ang = 0, posaDott = "al-lavoro") {
  spr(nome, x, y, { ang });
  if (posaDott) spr("dottoressa-" + posaDott, ...punto(nome, "dottoressa", x, y, { ang }), { ang });
}
// dal dito (punti del canvas) alla punta: 70 punti sopra in verticale, 60 in alto e verso il centro in orizzontale
function puntaDaDito(X, Y) {
  const [, dy] = Q.strumento; if (F === "v") return [ux(X), uy(Y - dy)];
  const verso = Math.max(-1, Math.min(1, (Q.cx - X) / 160)); return [ux(X + verso * 36), uy(Y - dy + 12 * Math.abs(verso))];
}
// inclinazione in gradi: in verticale il manico pende verso il centro, così la dottoressa non sta sotto il pollice
// e non esce dal quadro; in orizzontale va in diagonale verso il dito, che sta più in fuori
const pendenza = (x) => F === "v" ? -24 + 48 * Math.max(0, Math.min(1, (x - 1.2) / 1.8)) : Math.max(-40, Math.min(40, -x * 8));
// fondo della caverna, cristalli e lampada negli angoli
function caverna(t = 0) {
  ctx.drawImage(FONDI[F], 0, 0, Q.W, Q.H);
  const o = F === "o", w = Q.W / Q.P, l = ux(0), r = ux(Q.W), luce = 0.85 + 0.15 * Math.sin(t * 2);
  for (const [n, x, y, ang, k] of o ? [["acqua", l + 0.5, 1.6, 20, 1.1], ["ametista", l + 0.3, 6.4, 75, 0.9], ["ametista", r - 2.4, 1.3, -14, 1], ["acqua", r - 2.3, 9.3, -70, 0.8]]
    : [["acqua", l + 0.4, 0.8, 20, 1.2], ["ametista", r - 0.4, 0.8, -20, 1.2], ["ametista", l + 0.3, 16, 120, 1], ["acqua", r - 0.2, 4.4, -60, 0.8]]) spr("cristalli-" + n, x, y, { ang, k, alfa: luce });
  if (!o) spr("lampada", r + 1.1, 16.3, { k: 0.7 });
}
```

Esempio di un fotogramma:

```text
caverna(t);
drago("verdone", { p: fraPose("aperta", "trema", a), stati, occhi: "tremano", t, ciglia: 16, narici: [false, true] });
fumo(1, "aperta", t);
const [x, y] = puntaDaDito(ditoX, ditoY); strumento("spazzolone", x, y, pendenza(x));
```

`SP.sprite[nome]` = `{x, y, w, h, a?, ancoraX, ancoraY, u, punti?, alto?, lavora?, posti?, seduta?}`. `a` è la pagina dell'atlante (0 se manca), `u` i px dell'immagine per unità, `ancoraX/Y` sono in px dell'immagine. **`punti` è in unità dall'ancora, x a destra e y in GIÙ**: usa `punto()`. `SP.animazioni[radice]` = nomi in ordine per ciò che finisce con un numero. `SP.oggetti` = i venti nomi, senza `ogg-`.

## I sei pazienti

`SP.draghi[id]` = `{ nome, base, occhio, colori?, oro? }`. Tre sono modelli veri, tre sono ricolorati nel canvas da `tinto()` (una volta per sprite, poi restano in memoria), senza peso in più: conviene prepararli mentre entra il paziente.

| id | Nome | Base | Aspetto |
| --- | --- | --- | --- |
| `verdone` | Verdone | verdone | verde giada, cornetti |
| `violetta` | Violetta | violetta | viola, creste magenta, occhi grandi |
| `tizzone` | Nonno Tizzone | tizzone | rosso, muschio, canino d'oro in alto a sinistra |
| `glauco` | Glauco | verdone | verdazzurro, ventre sabbia |
| `brina` | Brina | violetta | azzurro ghiaccio, creste bianche |
| `basalto` | Zio Basalto | tizzone | grigio ardesia, barba color paglia, canino d'oro |

Il canino d'oro (`oro`) è quello di sopra con x < 0: il gioco mette `oro: true` nel suo stato. La **seconda testa** di Violetta è `drago("violetta", { specchio: true })`; quella che aspetta si disegna in piccolo con `ritratto()`. Con `specchio` si specchia tutto, denti compresi: per strofinare va usato -x.

## Gli sprite

### Il drago (si montano con `drago()`)

- `cranio-<base>-<f>` (ancora: gengiva di sopra al centro), `mento-<base>-<f>` (gengiva di sotto al centro), `guancia-…`, `gota-…` (lato destro, a sinistra specchiate; ancora alla gengiva di sopra), `collo-…`, `gola-<f>`. base = `verdone`, `violetta`, `tizzone`; f = `v`, `o`.
- `occhio` (raggio 1), `pupilla`, `riflesso`: ancora al centro, si scalano con `draghi[id].occhio`.
- `palpebre-<base>-<stato>`: `aperte`, `mezze`, `chiuse`, `felici`, `irritate`, `tremano-0`, `tremano-1`; occhio destro, ancora al centro dell'occhio, già bucate dove l'occhio si vede.
- `tremito-0`, `tremito-1`: trattini da fumetto attorno all'occhio che trema.
- `ciglio-<base>`: gira nel canvas attorno al centro. `narice-<base>-spenta`, `narice-<base>-accesa`: una alla volta, quindi si può fare la finta.
- `lingua-piatta`, `lingua-spinge` (ancora: gengiva di sotto), `lingua-mezza`, `lingua-arricciata` (la chiocciola del solletico, alta 3,8).

### Denti

- `<tipo>-<fila>-<versione>` con tipo `incisivo`, `canino`, `molare`; fila `sotto`, `sopra`; versione `lucido`, `tartaro`, `oro`. Le tre versioni hanno **lo stesso riquadro e la stessa ancora** (la radice): il tartaro si disegna sopra e si cancella con `strofina()`.
- `giudizio-lucido`, `giudizio-tartaro` (stesso riquadro, punto `gufo`), `gufo` (ancora ai piedi), `gengiva-fondo` (la gobba che regge i denti in fondo).

### Dottoressa e strumenti

- `spazzolone`, `spazzolone-doppio`, `scopino`, `pinza-aperta`, `pinza-chiusa`, `guanto`: **ancora alla punta di lavoro**, manico in giù. Si girano nel canvas: a ±50 gradi luce e contorno reggono, quindi c'è una sola inclinazione. Punti `dottoressa` (dove si aggrappa) e `fondo`; `lavora` = larghezza della testa in unità.
- `dottoressa-al-lavoro`, `-ferma`, `-spaventata`, `-affumicata`, `-in-volo`, `-trionfante`: ancora ai piedi, alta 1,62.
- `schiuma-0..2`, `bolla`.

### Oggetti

`ogg-<nome>`: `elmo`, `scudo`, `ruota`, `stivale`, `alberello`, `campana`, `ombrello`, `corazza`, `guanto-di-ferro`, `botte`, `lanterna`, `chiave`, `teiera`, `sgabello`, `ancora`, `liuto`, `libro`, `sveglia`, `corno`, `lisca`. Uno sprite solo per tutte le pose, ancora in basso al centro: **incastrato** lo disegna `dente()` con `oggetto` (il labbro ne copre la parte bassa), **libero** è `spr("ogg-elmo", x, y)`, **sulla mensola** è con `k: 0.46`.

### Effetti e studio

- `fumo-0..5` (ancora nella narice), `fiammata-0..7` (ancora al centro, larga 6), `vapore`, `luccichio` e `lampo` (ancora al centro).
- `cristalli-acqua`, `cristalli-ametista`, `lampada` (ancora all'attacco, punto `luce`), `mensola` (punti `piano`, `sinistra`, `destra`; larga 5), `catino`, `diplomi`, `poltrona`, `scala`.
- Sala d'attesa per il menu: `panca` (`posti` = x dei tre draghi, `seduta` = quota) e `seduto-<base>`.
- `sorriso-<id>` per tutti e sei i pazienti: la foto di fine visita. Quella «prima» si compone con `ritratto()`.
- `SP.fondi.v`, `SP.fondi.o`: la caverna, opaca; la disegna `caverna()`.

### Ordine di disegno

Caverna, collo, gote, gola, guance, giudizio, denti in fondo, lingua, denti di sotto e oggetti, mento (la lingua che spinge gli passa davanti), denti di sopra, cranio, narici, occhi, palpebre, sopracciglia, fumo e fiamme, strumento e dottoressa, schiuma e luccichii, bordo colorato del pericolo, scritte.
