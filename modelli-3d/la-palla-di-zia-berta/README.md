# La Palla di Zia Berta: modelli 3D e sprite

I modelli low-poly di [La Palla di Zia Berta](../../games/la-palla-di-zia-berta/) si fanno in Blender, usato come modulo Python (`pip install bpy`, versione 5.3), solo con Cycles su CPU. Il gioco non carica file 3D: usa gli sprite già renderizzati, che stanno dentro la sua pagina.

| File | Cosa fa |
| --- | --- |
| `costruisci.py` | Costruisce i modelli, li esporta in `.glb` e fa `modelli.png` e `scena.png` |
| `sprite.py` | Li renderizza dalla camera di gioco su sfondo trasparente, con ancore, punti e ingombri |
| `atlante.py` | Aggiunge il bordo turchese alle cose da salvare, impacchetta tutto in pagine WebP da al più 2048 × 2048 px, scrive `sprite.json` e il foglio di controllo |
| `inserisci.py` | Mette tutto in base64 nel blocco `<script type="text/plain" id="zberta-sprite">` di `games/la-palla-di-zia-berta/index.html` |

```sh
python modelli-3d/la-palla-di-zia-berta/sprite.py        # circa 4 minuti su 4 processori
python3 modelli-3d/la-palla-di-zia-berta/atlante.py      # serve Pillow, non Blender
python3 modelli-3d/la-palla-di-zia-berta/inserisci.py
```

`sprite.py` accetta i gruppi `gru`, `cabina`, `berta`, `palle`, `blocchi`, `speciali`, `salva`, `cantiere`, `abitanti`, `effetti`, `polvere`, `fondali`, anche filtrati (`blocchi:vetro`). Ogni gruppo scrive il suo `meta-<gruppo>.json`: gruppi diversi si possono lanciare insieme, tre alla volta, e ognuno finisce in meno di un minuto. Le immagini intermedie vanno in `.prove/zberta-sprite/`: dopo ogni modifica guarda `foglio.png` (croce rossa = ancora, cerchietti = punti). Variabili: `CAMPIONI` (40), `Q_ATLANTE` (86), `Q_ALFA` (88), `Q_FONDI` (80).

Peso: una pagina di atlante (2048 × 1968 px, 219 sprite) e 8 fondali, **circa 1,04 MB** incorporati.

## Disposizione e scala

Vista di lato, ortografica, alzata di 10°. Tutto è in **blocchi già sullo schermo**: una casella dell'edificio è larga 1 e alta 1 esatti (i modelli sono allungati dell'1,5% per compensare l'alzata). Il mondo ha x dal bordo sinistro del canvas, verso destra, e y in su dalla linea di terra (il filo davanti dei blocchi).

| `SP.quadri` | Canvas | P (punti per blocco) | Griglia massima | Linea di terra | Rotaia | Fascia |
| --- | --- | --- | --- | --- | --- | --- |
| `v` | 360 × 640 | 30 | **6 colonne × 10 righe** (x 172-352) | y 490 | y 104,5 | 130 punti, da y 510 |
| `o` | 640 × 360 | 26 | **10 colonne × 7 righe** (x 368-628) | y 282 | y 41,5 | 80 punti, da y 280, semitrasparente |

In 360 punti 8 colonne verrebbero larghe 22 punti e la palla non avrebbe spazio per dondolare, quindi in verticale l'edificio è stretto e alto, in orizzontale largo e basso: 60 e 70 caselle. Le righe massime **comprendono** i pezzi in cima (il serbatoio ne occupa 2): così la palla accorciata del tutto passa sopra al tetto. Con il condominio accanto restano libere 4 colonne in verticale (spigolo a x 298) e 8 in orizzontale (spigolo a x 582): il resto del condominio esce dal quadro.

Il gancio scorre fra le x di `quadri.*.carrello` (punti) e arriva su tutte le colonne; il cavo va da `L` minimo 0,9 a terra (`L` = dal gancio al centro della palla). La palla è larga 1,2 blocchi, la riserva 0,8. Fra la gru e l'edificio ci sono 85 punti in verticale e 291 in orizzontale. La gru è fatta di sezioni da 0,9 blocchi: `torri` e `tratti` dicono quante.

## Come si usano in JavaScript

Codice provato (compone la scena nei due orientamenti); `ctx` è il contesto del canvas, già scalato perché 1 = 1 punto del canvas di gioco.

```js
const SP = JSON.parse(document.getElementById("zberta-sprite").textContent);
const carica = (src) => { const i = new Image(); i.src = src; return i; };
const ATL = SP.atlanti.map((a) => carica(a.src));
const FONDI = Object.fromEntries(Object.entries(SP.fondi).map(([n, s]) => [n, carica(s.src)]));
// prima di disegnare: await Promise.all([...ATL, ...Object.values(FONDI)].map((i) => i.decode()))
let Q = SP.quadri.v, P = Q.P;                                   // "o" in orizzontale
const px = (x) => x * P, py = (y) => Q.suolo - y * P;           // blocchi -> punti del canvas
// sprite con l'ancora in (x, y) blocchi; ang in radianti (orario, attorno all'ancora); k scala; flip specchia
function spr(nome, x, y, { k = 1, kx = 1, ky = 1, ang = 0, flip = false, alfa = 1 } = {}) {
  const s = SP.sprite[nome], f = k * P / s.u;
  ctx.save(); ctx.globalAlpha *= alfa; ctx.translate(px(x), py(y)); ctx.rotate(ang); ctx.scale((flip ? -f : f) * kx, f * ky);
  ctx.drawImage(ATL[s.a || 0], s.x, s.y, s.w, s.h, -s.ancoraX, -s.ancoraY, s.w, s.h); ctx.restore();
}
// un punto dello sprite -> blocchi del mondo (stessi parametri di spr)
function punto(nome, p, x, y, { k = 1, ang = 0, flip = false } = {}) {
  const q = SP.sprite[nome].punti[p], a = (flip ? -q[0] : q[0]) * k, b = q[1] * k;
  return [x + a * Math.cos(ang) - b * Math.sin(ang), y - (a * Math.sin(ang) + b * Math.cos(ang))];
}
// casella (colonna, riga) -> ancora del pezzo: in basso al centro; larga = celle[0]
const cella = (col, riga, larga = 1) => [Q.edificioX / P + col + larga / 2, riga];

// L'EDIFICIO: pezzi = [{ nome, x, y, ang?, parte? }] con x, y dell'ancora. Prima il bordo scuro di tutti, poi
// gli sprite dal basso: così il contorno gira attorno al muro e fra un blocco e l'altro non resta niente.
// parte 0|1|2 = solo un terzo della trave (x resta il centro di quel terzo)
function muro(pezzi) {
  const b = 0.045, tegola = (p) => /^blocco-.*(intero|crepato)$/.test(p.nome);
  ctx.fillStyle = "#2B2A2E";
  for (const p of pezzi) if (tegola(p)) {
    const l = p.parte === undefined ? SP.sprite[p.nome].celle[0] : 1;
    ctx.save(); ctx.translate(px(p.x), py(p.y)); ctx.rotate(p.ang || 0); ctx.fillRect((-l / 2 - b) * P, (-1.18 - b) * P, (l + 2 * b) * P, (1.18 + 2 * b) * P); ctx.restore();
  }
  for (const p of [...pezzi].sort((a, c) => a.y - c.y)) {
    if (p.parte === undefined) { spr(p.nome, p.x, p.y, { ang: p.ang }); continue; }
    ctx.save(); ctx.translate(px(p.x), py(p.y)); ctx.rotate(p.ang || 0); ctx.beginPath(); ctx.rect(-0.5 * P, -1.4 * P, P, 1.5 * P); ctx.clip();
    const s = SP.sprite[p.nome], f = P / s.u; ctx.scale(f, f);
    ctx.drawImage(ATL[s.a || 0], s.x, s.y, s.w, s.h, -s.ancoraX - (p.parte - 1) * s.u, -s.ancoraY, s.w, s.h); ctx.restore();
  }
}

// LA GRU. misure() dà asse, quota della rotaia, quota del gancio e x della punta (blocchi)
function misure() {
  const t = SP.sprite["gru-torre"].passo, base = -0.12, x = Q.gruX / P, piede = base - SP.sprite["gru-base"].punti.torre[1], rotaia = piede + Q.torri * t;
  return { x, base, piede, rotaia, gancio: rotaia - SP.sprite["gru-carrello"].alto, punta: x + Q.tratti * t, passo: t };
}
// xg = x del gancio; giro 0..8 (frazionario va bene) = giravolta in ottavi, null = ferma con Berta nella posa data
function gru(xg, { posa = "guida", vestaglia = "", giro = null } = {}) {
  const m = misure(), linea = (a, b) => { ctx.beginPath(); ctx.moveTo(px(a[0]), py(a[1])); ctx.lineTo(px(b[0]), py(b[1])); ctx.stroke(); };
  for (let i = 0; i < Q.torri; i++) spr("gru-torre", m.x, m.piede + i * m.passo);
  const cima = punto("gru-braccio-testa", "cima", m.x, m.rotaia), coda = punto("gru-braccio-testa", "coda", m.x, m.rotaia);
  ctx.strokeStyle = "#3B4048"; ctx.lineWidth = 0.05 * P;
  linea(cima, coda); for (const f of [0.38, 0.75]) linea(cima, [m.x + Q.tratti * m.passo * f, coda[1]]);
  for (let i = 1; i < Q.tratti - 1; i++) spr("gru-braccio-tratto", m.x + i * m.passo, m.rotaia);
  spr("gru-braccio-punta", m.x + (Q.tratti - 1) * m.passo, m.rotaia);
  spr("gru-braccio-testa", m.x, m.rotaia);
  spr("gru-carrello", xg, m.gancio);
  spr("gru-base", m.x, m.base);
  const [cx, cy] = punto("gru-base", "cabina", m.x, m.base), g = giro === null ? 0 : Math.round(giro) % 8;
  if (g) return spr("cabina-giro-" + g, cx, cy);
  spr("cabina", cx, cy); spr("berta-" + (giro === null ? posa : "si-aggrappa") + (vestaglia && "-" + vestaglia), cx, cy);
}
// catena da (x0, y0) a (x1, y1): maglie di taglio e di fronte, alternate
function catena(x0, y0, x1, y1) {
  const l = Math.hypot(x1 - x0, y1 - y0), n = Math.max(1, Math.round(l / SP.sprite["maglia-a"].passo)), ang = Math.atan2(x0 - x1, y0 - y1);
  for (let i = 0; i < n; i++) { const t = (i + 0.5) / n; spr(i % 2 ? "maglia-a" : "maglia-b", x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, { ang }); }
}
// palla col centro in (x, y), girata di rot radianti in senso orario (0 = occhiello in su): il fotogramma più
// vicino più il resto ruotato, così la luce resta ferma. k = 2/3 per la riserva
function palla(tipo, x, y, rot = 0, k = 1) {
  const p = Math.PI / 6, i = Math.round(rot / p);
  spr(`palla-${tipo}-${((i % 12) + 12) % 12}`, x, y, { ang: rot - i * p, k });
}
// pendolo: gancio in x = xg, cavo lungo L fino al centro della palla, ang positivo verso destra. Ritorna il centro
function pendolo(tipo, xg, L, ang, k = 1) {
  const y0 = misure().gancio, s = Math.sin(ang), c = Math.cos(ang), o = L - 0.72 * k, x = xg + s * L, y = y0 - c * L;
  catena(xg, y0, xg + s * o, y0 - c * o); palla(tipo, x, y, -ang, k); return [x, y];
}
// insegna appesa: (x, y) = bullone di destra. ang 0 = intera; se cede il bullone 1 la freccia gira attorno a quello
// di destra (ang da 0 a -1); se cedono tutti e due si disegna la sola freccia che cade (mensola: false)
function insegna(x, y, { ang = 0, bulloni = 2, mensola = true } = {}) {
  if (mensola) spr("insegna-mensola", x, y);
  spr("insegna-freccia", x, y, { ang });
  if (bulloni > 0) spr("insegna-bullone", x, y);
  if (bulloni > 1) spr("insegna-bullone", ...punto("insegna-mensola", "bullone1", x, y));
}

// IL CANTIERE
function cielo() {
  SP.cielo.forEach(([y, c], i) => { const su = SP.cielo[i + 1]; ctx.fillStyle = c; const a = su ? py(su[0]) : 0; ctx.fillRect(0, a, Q.W, py(y) - a + 1); });
  ctx.fillStyle = SP.cielo[0][1]; ctx.fillRect(0, py(0) - 1, Q.W, Q.H);
}
// zona: periferia, porto, luna-park, fabbrica-di-gelati. sposta in blocchi: in verticale da -7 a 7, in orizzontale da -0.3 a 0.3
function fondo(zona, sposta = 0) {
  for (const [strato, par] of [["lontano", 0.6], ["vicino", 1]]) {
    const s = SP.fondi[zona + "-" + strato], f = Q.fondoK * P / s.u, w = s.w * f, h = s.h * f;
    ctx.drawImage(FONDI[zona + "-" + strato], (Q.W - w) / 2 + sposta * par * P, py(0.45) - h, w, h);
  }
  ctx.fillStyle = "#BCC9AE"; ctx.fillRect(0, py(0.47), Q.W, 0.5 * P);
}
function striscia(nome, y, x0 = 0) { const p = SP.sprite[nome].passo; for (let x = p / 2 - ((x0 % p) + p) % p; x - p / 2 < Q.W / P; x += p) spr(nome, x, y); }
function terreno() { striscia("recinzione", 0.42, 1); striscia("terreno", 0); ctx.fillStyle = SP.sottosuolo; ctx.fillRect(0, py(-3.55), Q.W, Q.H); }
// cartello con la percentuale; k 1 = 60 punti in verticale
function cartello(x, y, testo, k = 1) {
  spr("cartello", x, y, { k });
  const a = punto("cartello", "campo0", x, y, { k }), b = punto("cartello", "campo1", x, y, { k });
  ctx.fillStyle = "#3B4048"; ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.font = `800 ${0.62 * k * P}px system-ui, sans-serif`;
  ctx.fillText(testo, px((a[0] + b[0]) / 2), py((a[1] + b[1]) / 2) + 0.03 * P, px(b[0]) - px(a[0]));
}
function condominio(x, y, arrabbiata = false) { spr("condominio", x, y); spr("signora-" + (arrabbiata ? "arrabbiata" : "tranquilla"), ...punto("condominio", "finestra", x, y)); }
// pericolo: sprite da salvare che lampeggia (t in secondi); l'alone turchese è già nello sprite, qui si accende
function pericolo(nome, x, y, t) { ctx.save(); ctx.shadowColor = "#2EC4C6"; ctx.shadowBlur = 10 * (0.5 + 0.5 * Math.sin(t * 14)) * (ctx.getTransform().a || 1); spr(nome, x, y); spr(nome, x, y); ctx.restore(); }
```

`SP.sprite[nome]` = `{x, y, w, h, a?, ancoraX, ancoraY, u, punti?, celle?, passo?, raggio?, alto?}`. `a` è la pagina dell'atlante (0 se manca), `u` i px dell'immagine per blocco, `ancoraX/Y` sono in px dell'immagine. **`punti` è in blocchi dall'ancora, x a destra e y in GIÙ** (come il canvas): usa `punto()`. `celle` = ingombro [colonne, righe]. `SP.animazioni[radice]` = nomi in ordine per tutto ciò che finisce con un numero.

## Gli sprite

### Zia Berta e la gru

| Sprite | Ancora | Punti e note |
| --- | --- | --- |
| `gru-base` | dove i cingoli davanti toccano terra | `cabina`, `torre`; larga 2,7 |
| `cabina` | centro della ralla | senza Berta; `lampeggiante`; fronte larga 1,85, alta 1,8 |
| `berta-<posa>` | **la stessa della cabina** | `guida`, `attesa`, `esulta`, `si-aggrappa`, `mani-in-faccia`; già ritagliata da davanzale, montanti e leve: si disegna subito dopo `cabina` |
| `berta-<posa>-<vestaglia>` | come sopra | `petrolio`, `crema`, `ocra` (senza suffisso: corallo) |
| `cabina-giro-1..7` | la stessa della cabina | giravolta a 45° per volta (0 = `cabina` + `si-aggrappa`), Berta già dentro in vestaglia corallo |
| `gru-torre` | in basso al centro | si impila ogni `passo` 0,9 |
| `gru-braccio-testa` | asse della torre, quota della rotaia | copre da -1,1 a +0,9; `cima` (tiranti), `coda` |
| `gru-braccio-tratto` | inizio del tratto, rotaia | si ripete ogni `passo` 0,9 |
| `gru-braccio-punta` | inizio dell'ultimo tratto | col respingente |
| `gru-carrello` | **perno della catena** | `rotaia`; `alto` = 0,495 dal perno alla rotaia |
| `berta-intera-esulta`, `berta-intera-mani-in-faccia` | piedi | figura intera, alta 3,2 blocchi, per menu e fine partita |

### Palle e catena

`palla-<tipo>-0..11` con tipo `acciaio`, `pois`, `gomitolo`, `zucca`, `specchi`: ancora al centro, `raggio` 0,6, punto `occhiello` (a 0,72 dal centro). Il fotogramma i è girato di 30·i gradi in senso orario. **Rotolamento**: fotogrammi più il resto (al più 15°) ruotato nel canvas, perché facce lucide e contorno in ombra restino dalla parte giusta; per rotolare senza strisciare `rot = spostamento / 0,6`. La **riserva** è la stessa palla con k = 2/3. `maglia-a` (di fronte) e `maglia-b` (di taglio): ancora al centro, `passo` 0,3.

### Blocchi e pezzi speciali: ancora in basso al centro della facciata

| Sprite | Stati | Ingombro |
| --- | --- | --- |
| `blocco-mattone`, `-cemento`, `-vetro`, `-legno`, `-lamiera` | `-intero`, `-crepato`, `-spezzato` | 1 × 1 |
| `blocco-trave` | `-intero`, `-crepato`, `-spezzato` | 3 × 1; con `parte` 0, 1, 2 si disegna un terzo |
| `serbatoio` | `-intero`, `-bucato` (punto `buco`), `-spezzato` | 1 × 2 |
| `ciminiera` | `-intero`, `-crepato`, `-spezzato`, `-cima` (punto `fumo`) | 1 × 1 a sezione: tre sezioni e la cima |
| `silo` | `-intero`, `-crepato`, `-spezzato` | 2 × 3 |
| `insegna-freccia`, `-mensola`, `-bullone`, `-spezzata` | si monta con `insegna()` | 2 × 1, davanti alla facciata |

`intero` e `crepato` dei blocchi sono tessere esatte con 0,02 di abbondanza ai lati e sotto, senza contorno: vanno disegnate con `muro()`, che mette il bordo scuro attorno all'edificio. Sopra hanno 0,18 di faccia superiore, coperta dal blocco che ci sta sopra. `spezzato` è una sagoma libera, più larga della casella, col suo contorno: è il blocco che ha ceduto e cade. Un blocco che cade ancora intero si passa a `muro()` con `ang`.

### Da salvare (bordo turchese) e abitanti

- `cuccia-cane`, `cuccia-vuota`, `cuccia-schiacciata`; `pianoforte`, `pianoforte-schiacciato`; `nano`, `nano-schiacciato`; `statua`, `statua-schiacciata`: 1 × 1, ancora in basso al centro. Le schiacciate non hanno più il bordo turchese.
- `bassotto-seduto`, `bassotto-corsa-0..3`: ancora ai piedi, corre verso destra (`flip` per l'altro verso).
- `piccione-fermo` (ancora alle zampe), `piccione-volo-0..3` (ancora al corpo): verso destra.
- `condominio`: ancora in basso al centro, 3 piani, punti `finestra` (dalla parte dell'edificio) e `spigolo` (il muro da non sfiorare). `signora-tranquilla`, `signora-arrabbiata`: ancora al davanzale.

### Cantiere ed effetti

- `terreno` (ancora sulla linea di terra) e `recinzione` (ancora alla base): si ripetono ogni 4 blocchi. Sotto il terreno continua il colore `SP.sottosuolo`.
- `cartello`: ancora ai piedi; `campo0` e `campo1` sono gli angoli in alto a sinistra e in basso a destra del rettangolo libero (1,58 × 0,89 blocchi).
- `cono`, `erbaccia`, `camioncino` (lungo 2,7, muso a destra).
- `coccio-<materiale>-0..5` (mattone, cemento, vetro, legno, lamiera, trave) e `scheggia` di vetro: ancora al centro, si ruotano nel canvas.
- `polvere-tonda-0..5`, `polvere-bassa-0..5`, `polvere-alta-0..5`: ancora in basso al centro.
- `scintilla-0..2`: ancora al centro. `getto-0..2`: ancora nel buco, spruzza verso destra (`flip` per l'altro verso); ciclo a circa 10 fotogrammi al secondo.
- `SP.fondi["<zona>-lontano"]`, `["<zona>-vicino"]`: sagome larghe 24 blocchi, le disegna `fondo()`. Il cielo sono tre fasce piene, le disegna `cielo()`.

### Ordine di disegno

Cielo, fondo, recinzione e terreno, condominio, gru (torre, braccio, carrello, base, cabina, Berta), cartello e camioncino, cose da salvare dietro o sotto i muri, `muro()`, pezzi speciali, insegna, piccioni, pendolo, cocci, scintille, polvere, coni, fascia di comando.
