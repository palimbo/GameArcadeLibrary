# Rodeo dei Carrelli: modelli 3D e sprite

I modelli low-poly di [Rodeo dei Carrelli](../../games/rodeo-dei-carrelli/) si fanno in Blender, che qui si usa come modulo Python (`pip install bpy`, versione 5.3). Si renderizza solo con Cycles su CPU. Il gioco non carica file 3D: usa sprite e strisce della via già renderizzati, che stanno dentro la sua pagina.

| File | Cosa fa |
| --- | --- |
| `costruisci.py` | Costruisce tutti i modelli in modo procedurale (carrello col pilota in 8 pose, prodotti, ostacoli, vigile, piccione, bancarelle, i sei moduli della via), li esporta in `.glb` e fa i render `modelli.png` e `scena.png` |
| `sprite.py` | Riusa le funzioni di `costruisci.py` e renderizza con lo sfondo trasparente, dalla camera di gioco: il carrello col pilota (9 pose, più la coda della sciarpa in 3 fotogrammi per posa), i prodotti (8 fotogrammi in volo, a terra, icone), ostacoli, vigile, piccioni, bancarelle col braccio del venditore a parte, e le **8 strisce della via** con i loro pezzi alti (festoni, striscione, gong) |
| `atlante.py` | Ritaglia gli sprite e li impacchetta in pagine WebP da al più 2048 × 2048 px, comprime le strisce in WebP, scrive `sprite.json`, il foglio di controllo, la prova delle giunte e due schermate di prova |
| `inserisci.py` | Mette tutto (in base64) nel blocco `<script type="text/plain" id="rodeo-sprite">` di `games/rodeo-dei-carrelli/index.html`, e sostituisce il blocco se c'è già |

## Come si rigenerano

Dalla cartella principale del repository:

```sh
python modelli-3d/rodeo-dei-carrelli/costruisci.py      # modelli .glb, modelli.png e scena.png
python modelli-3d/rodeo-dei-carrelli/sprite.py          # sprite (circa 3 minuti) e strisce (circa 8) su 4 processori
python3 modelli-3d/rodeo-dei-carrelli/atlante.py        # serve Pillow, non Blender
python3 modelli-3d/rodeo-dei-carrelli/inserisci.py
```

`sprite.py` accetta i nomi dei gruppi: `sprite`, `via`, oppure `carrello`, `prodotti`, `ostacoli`, `vigile`, `piccione`, `bancarelle` (sprite) e `via:<strisce>` (per esempio `via:molo,arrivo`). Se rifai un gruppo solo, le altre immagini restano quelle di prima: `meta.json` si aggiorna voce per voce. Le immagini intermedie vanno in `.prove/rodeo-sprite/`, che non entra nel repository:

- `grezzi/` con i render e `meta.json` (ancore e punti in pixel del render);
- `pacco/` con quello che finisce nella pagina;
- `foglio.png`: ogni sprite alla misura del canvas su un pezzo di lastricato chiaro o in ombra (croce rossa = ancora, cerchietti azzurri = punti), e accanto alla misura dell'atlante;
- `giunte.png`: ogni striscia due volte di seguito, come la monta il gioco (si deve vedere una via sola, senza righe);
- `prova-v.png`, `prova-o.png`: una schermata ricomposta a densità 2 (come la vede un telefono), in verticale e in orizzontale.

Dopo ogni modifica guarda i fogli. `atlante.py` avvisa se uno sprite tocca il bordo del suo render, cioè se rischia di essere tagliato.

Variabili d'ambiente: `CAMPIONI` (40) e `CAMPIONI_VIA` (32) per Cycles; `Q_ATLANTE` (88), `Q_ALFA` (90) e `Q_VIA` (78) per il WebP; `DENSITA_VIA` (1,5) è la densità delle strisce; `OMBRA` (0,6) schiarisce le ombre a terra degli sprite.

Peso: atlante 2048 × 930 (~380 kB) e 8 strisce (~475 kB): **~1,16 MB** incorporati in base64 (blocco di 1157 kB).

## Punto di vista, luce e scala

- **Camera** ortografica, quella di `scena.png` senza la prospettiva: guarda in avanti (+Y, la direzione della discesa) e in basso di **55°**. Sullo schermo la discesa va **verso l'alto**: un metro in avanti sale di `ppu · ky` px (ky = sin 55° = 0,819), un metro d'altezza sale di `ppu · kz` px (kz = cos 55° = 0,574).
- **Luce** di mattina tersa: il sole alto da sinistra di `scena.png` (ombre corte e nette verso destra, un po' in avanti) e il cielo azzurro. Le cose che stanno a terra hanno la loro ombra dentro lo sprite (pixel blu scuro semitrasparenti): non specchiarle, l'ombra andrebbe a sinistra. Le cose in volo (prodotti, piccioni in volo, carrello nel salto) non hanno ombra: il gioco disegna sotto un'ellisse scura (`ombra-carrello` per il carrello).
- **Densità 2** per gli sprite (2 px dell'immagine per 1 px del canvas); **1,5** per le strisce.
- **Scala**: la via è a **ppu = 36,013 px del canvas per metro** (`SP.proiezione.ppu`): la carreggiata (6,6 m) è larga 238 px, con i marciapiedi 9 m = 324 px, e un blocco di 16 m è lungo **472 px esatti**. Gli sprite sono ingranditi per leggersi bene sul telefono (`SP.scale`): carrello ×1,25 (alto ~140 px), prodotti ×1,5 (~40 px in volo), vigile ×1,15, piccioni ×2,2 (il modello è di 30 cm), ostacoli, bancarelle, festoni, striscione e gong ×1 (come la via, perché ci si attaccano).
- **Canvas orizzontale**: tutto (strisce e sprite) si disegna con **k = `SP.proiezione.ko` = 0,8**.

## Disposizione

**Verticale (360 × 640)**: la via centrata, `x` della linea mediana = 180 (meno lo scarto delle curve, vedi sotto): carreggiata da 61 a 299 px, marciapiedi fino a 18 e 342 px, e ai lati si vedono solo le facciate colorate al piano terra. Il carrello sta nel terzo basso (ancora a y ≈ 500): davanti si vedono ~1 blocco (16 m). La camera segue la linea mediana in x, non il carrello.

**Orizzontale (640 × 360)**: la stessa via a scala 0,8, al centro (carreggiata larga 190 px, x 225-415), e ai lati le due file di case con i tetti e le facciate (le strisce sono larghe 22,4 m = 645 px a scala 0,8: coprono il canvas). Il carrello va più in basso (ancora a y ≈ 290), così davanti si vedono ancora ~12 m. Le bancarelle stanno sui marciapiedi come in verticale; nelle file di case non ci sono altri oggetti.

## Come si usano in JavaScript

```js
const SP = JSON.parse(document.getElementById("rodeo-sprite").textContent);
const D = SP.densita;                                  // 2
const P = SP.proiezione;                               // {ppu: 36.013, ky: 0.819, kz: 0.574, ko: 0.8}
const img = (src) => { const i = new Image(); i.src = src; return i; };
const ATL = SP.atlanti.map((a) => img(a.src));          // una pagina, 2048 x 930
const VIA = {}; for (const n in SP.strisce) VIA[n] = img(SP.strisce[n].src);
const anim = (n) => SP.animazioni[n] || [n];           // "sciarpa-dritto" -> ["sciarpa-dritto-0", ...-1, ...-2]
let K = 1;                                             // 1 in verticale, P.ko in orizzontale

// sprite con l'ancora in (x, y), scala k (1 = la misura giusta sul canvas verticale)
function spr(nome, x, y, k = 1, flip = false, alfa = 1) {
  const s = SP.sprite[nome]; if (!s) return;
  k *= K;
  ctx.save(); ctx.globalAlpha = alfa; ctx.translate(x, y); if (flip) ctx.scale(-1, 1);
  ctx.drawImage(ATL[s.a || 0], s.x, s.y, s.w, s.h, -s.ancoraX / D * k, -s.ancoraY / D * k, s.w / D * k, s.h / D * k);
  ctx.restore();
}
// un punto dello sprite (s.punti) in coordinate del canvas, se l'ancora è in (x, y)
const punto = (nome, p, x, y, k = 1) => { const s = SP.sprite[nome], q = s.punti[p];
  return [x + (q[0] - s.ancoraX) / D * k * K, y + (q[1] - s.ancoraY) / D * k * K]; };
```

### Le strisce della via

Una striscia è un blocco di via visto dalla camera di gioco: in basso il lastricato comincia al bordo dell'immagine, sale per `passo` px (472, la scalinata 431) e sopra c'è una fascia trasparente dove sporgono i tetti delle case della fine del blocco, che coprono l'inizio del blocco seguente. Campi (tutti in **px del canvas a scala 1**, misurati dal **bordo sinistro** e dal **bordo basso** dell'immagine):

| Campo | Che cos'è |
| --- | --- |
| `w`, `h`, `densita` | misura dell'immagine WebP e px dell'immagine per px del canvas (1,5) |
| `canvas` | `[larghezza, altezza]` sul canvas (`w / densita`, `h / densita`) |
| `passo` | lunghezza del blocco: la striscia seguente ha il bordo basso `passo` px più su |
| `x0` | x della linea mediana al bordo basso |
| `dx` | di quanto si sposta la linea mediana dal basso all'alto (0 nei rettilinei, ±90 nelle curve, ±216 nei gomiti): la striscia seguente va spostata di `dx` |
| `centro` | la linea mediana ogni 0,5 m: `[[su, x], ...]` (su = px dal bordo basso, x = px dal bordo sinistro); fra due punti si interpola. Serve per sapere dov'è la via (carreggiata ± 119 px dalla linea, perpendicolare alla direzione; marciapiede fino a ± 162) |
| `gradoni` | solo scalinata: `su` degli 8 spigoli dei gradoni (per i salti) |
| `punti`, `sprite` | dove vanno i pezzi alti (`[x, su]`) e il nome del loro sprite: `festoni` (rettilineo e curve), `striscione` e `gong` (arrivo) |

```js
// monta le strisce dal basso: blocchi = [{nome, su, x}] con su e x del bordo basso / della linea
// mediana in px "del mondo" (su cresce verso l'alto), poi disegna dalla più lontana alla più vicina
function aggiungiBlocco(blocchi, nome) {
  const u = blocchi[blocchi.length - 1];
  blocchi.push(u ? { nome, su: u.su + SP.strisce[u.nome].passo, x: u.x + SP.strisce[u.nome].dx } : { nome, su: 0, x: 0 });
}
// camera: suCam = "su" del mondo che sta al bordo basso del canvas, xCam = x del mondo al centro
const schermo = (x, su) => [W / 2 + (x - xCam) * K, H - (su - suCam) * K];
function disegnaVia(blocchi) {
  for (let i = blocchi.length - 1; i >= 0; i--) {         // prima le lontane: le case delle vicine le coprono
    const b = blocchi[i], st = SP.strisce[b.nome];
    const [xb, yb] = schermo(b.x, b.su);
    if (yb - st.canvas[1] * K > H || yb < 0) continue;     // fuori dallo schermo
    ctx.drawImage(VIA[b.nome], Math.round(xb - st.x0 * K), Math.round(yb - st.canvas[1] * K),
                  Math.round(st.canvas[0] * K), Math.round(st.canvas[1] * K));
  }
}
// dopo il carrello e gli oggetti: i pezzi alti (festoni, striscione, gong) sopra a tutto
function disegnaPezziAlti(blocchi) {
  for (const b of blocchi) { const st = SP.strisce[b.nome];
    for (const parte in st.sprite || {}) { const [px, pv] = st.punti[parte];
      spr(st.sprite[parte], ...schermo(b.x + px - st.x0, b.su + pv)); } }
}
// un oggetto a xm metri dalla linea mediana, a "su" px dal bordo basso del blocco b, alto z metri
const posa = (b, su, xm, z = 0) => schermo(b.x + lineaX(b, su) + xm * P.ppu, b.su + su + z * P.ppu * P.kz);
// lineaX(b, su): x della linea mediana (px dalla linea in basso) interpolando SP.strisce[b.nome].centro
```

Strisce (8): `rettilineo`, `curva-dx` e `curva-sx` (la «esse» di `costruisci.py`: la via si sposta di 2,5 m a destra o a sinistra in 16 m, inclinata al massimo di 17°), `gomito-dx` e `gomito-sx` (una chicane stretta al posto del gomito a 90° di `costruisci.py`, che non si potrebbe scendere verso l'alto: due curve di raggio 5 m che girano di 50° con un tratto dritto fra le due, la via si sposta di 6 m; si prende col freno a mano), `scalinata` (8 gradoni da 0,25 m: comincia 2 m più in alto e per questo è più corta sullo schermo, `passo` 431), `molo` (assi sopra l'acqua turchese, bitte e casse di pesce, niente case: va bene per il Porto) e `arrivo` (la linea a scacchi a 10 m dall'inizio; striscione e gong sono sprite). Ogni striscia si attacca senza giunte a sé stessa e a tutte le altre (bordo basso e alto sono lo stesso lastricato con i marciapiedi a filo; il molo comincia con le sue assi); le curve dopo un rettilineo continuano dritte perché entrano ed escono in direzione +Y. Le varianti `-sx` sono le `-dx` specchiate nella geometria, quindi con le ombre sempre verso destra.

Curve più dolci o più lunghe si possono fare anche col codice: si disegna un rettilineo a fette orizzontali di pochi px, ciascuna spostata in x della linea mediana voluta (le case si piegano un po', ma sotto il carrello non si nota).

Le strisce hanno due **finte prospettive**: le case fuori dalla carreggiata pendono verso l'esterno (0,22 m per m d'altezza) e sono abbassate (×0,72), così con la camera ortografica si vedono le facciate colorate e i tetti non coprono troppo. Ai lati della prima fila di case ce n'è una seconda (per il canvas orizzontale), e fra le case un cortile lastricato.

### Che cosa c'è

**Carrello col pilota** (ancora: a terra sotto il centro del carrello, lo stesso punto in tutte le pose; `punti.cesto` è il bordo del cesto dove cadono i prodotti presi; nelle pose su due ruote `punti.mano` è la mano tesa che prende al volo). Per ogni posa si disegna prima `carrello-<posa>` e poi, con la stessa ancora, la coda della sciarpa `sciarpa-<posa>-<n>` (`anim("sciarpa-<posa>")`, 3 fotogrammi, uno ogni ~80 ms):

| Posa | Quando |
| --- | --- |
| `sx2`, `sx1`, `dritto`, `dx1`, `dx2` | le 5 inclinazioni da −2 a +2 (pilota piegato di −40°, −20°, 0, +20°, +40°) |
| `dueruote-sx`, `dueruote-dx` | oltre il segno rosso: carrello su due ruote, braccio teso dal lato della curva |
| `salto` | lo scavalcamento (ginocchia raccolte, ruote staccate di 0,4 m); niente ombra: sotto si disegna `ombra-carrello` (più piccola e chiara quanto più è alto) |
| `carrello-ribaltone` | carrello sul fianco e pilota a stella (senza sciarpa a parte) |
| `ombra-carrello` | l'ombra del carrello da sola |

**Prodotti** (×1,5): `<prodotto>-volo-0..7` per `anguria`, `baguette`, `formaggio`, `ananas`, `uova` (un giro su due assi in 8 fotogrammi; ancora = il centro del prodotto: si mette a `z` metri sopra il punto dell'ombra, cioè `ppu·kz·z` px più su); `<prodotto>-terra` (a terra, con l'ombra: dopo il ribaltone o in attesa), `anguria-spaccata` e `uova-rotte` (a terra); «appena preso» si fa scalando lo sprite da 1,2 a 1 con un rimbalzo. **Icone** per la lista e lo scontrino: `icona-anguria`, `icona-baguette`, `icona-formaggio`, `icona-ananas`, `icona-uova`, `icona-uova-rotte` (26 px sul lato lungo, ancora al centro della base).

**Ostacoli** (×1, ombra): `tombino` (0,8 m), `cassetta` (0,7 × 0,5 con le arance), `gradino` (largo 9 m come la via con i marciapiedi: ancora al centro, si mette sulla linea mediana).

**Vigile** (×1,15, guarda verso il carrello): `vigile-fermo`, `vigile-alt` (braccio teso), `vigile-fischia` (guance gonfie), `vigile-salta` (salta di lato verso sinistra: l'ancora resta dove stava; per saltare a destra si specchia). `punti.testa` dove mettere il fumetto del fischio.

**Piccioni** (×2,2): `piccione-terra-0` (guarda la camera) e `piccione-terra-1` (di fianco, si può specchiare), con l'ombra; `piccione-volo-0/1` (ali su e giù, di schiena verso l'alto dello schermo; ancora = il centro del corpo, si mette all'altezza del volo; specchiato vola a sinistra).

**Bancarelle** (×1): `bancarella-corallo-sx`, `bancarella-turchese-sx` (sul marciapiede di sinistra, guardano a destra) e `-dx` (a destra, guardano a sinistra). Ancora: il centro del banco a terra; si mettono a **±3,55 m** dalla linea mediana, sul marciapiede (alto 0,14 m: `ppu·kz·0,14` = 3 px più su). Sopra, con la stessa ancora, il braccio del venditore `braccio-<colore>-<lato>-<n>`: 0 a riposo, 1 carica (braccio alzato all'indietro, si vede bene), 2 lancio (il braccio è sotto il tendone e quasi non si vede: lo sprite è piccolo). `punti.mano` è la mano: il prodotto lanciato parte da lì (nel lancio, dal bordo del tendone verso la via).

**Pezzi alti delle strisce** (×1, senza ombra: l'ombra è già sulla via): `festoni-rettilineo`, `festoni-curva-dx`, `festoni-curva-sx` (filo coi panni attraverso la via, legato alle facciate), `striscione` (pali e striscione a scacchi dell'arrivo), `gong` (telaio, disco d'ottone, mazzuolo; `punti.disco` è il centro del disco, da far vibrare quando lo si colpisce).
