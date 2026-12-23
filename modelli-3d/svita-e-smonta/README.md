# Svita e Smonta: modelli 3D e sprite

I modelli low-poly di [Svita e Smonta](../../games/svita-e-smonta/) si fanno in Blender, che qui si usa come modulo Python (`pip install bpy`, versione 5.3). Si renderizza solo con Cycles su CPU. Il gioco non carica file 3D: usa sprite e sfondi già renderizzati, che stanno dentro la sua pagina.

| File | Cosa fa |
| --- | --- |
| `costruisci.py` | Costruisce tutti i modelli in modo procedurale (i giocattoli sono assi separate e nominate, con le viti figlie dell'asse in cui sono avvitate), li esporta in `.glb`, scrive `viti.json` e fa i render `modelli.png` e `scena.png` |
| `sprite.py` | Riusa le funzioni di `costruisci.py` e renderizza, con lo sfondo trasparente: **ogni asse di ogni giocattolo da sola, senza viti, in 4 rotazioni**, con l'ombra del giocattolo sul banco; le teste delle viti per colore, posa e stato; scatolette e coperchi; il cassetto a pezzi; lampada, cacciavite, orologio con le lancette, mensola, trucioli, uccellino del cucù; e i due sfondi del banco. Calcola anche l'ordine di disegno delle assi e, per ogni vite e rotazione, dove sta, se si vede e chi la copre (`giocattoli.json`) |
| `atlante.py` | Ritaglia gli sprite e li impacchetta in pagine WebP da al più 2048 × 2048 px, taglia il cassetto nei pezzi da ripetere, comprime gli sfondi, scrive `sprite.json` e i fogli di controllo |
| `inserisci.py` | Mette tutto (in base64) nel blocco `<script type="text/plain" id="svita-sprite">` di `games/svita-e-smonta/index.html`, e sostituisce il blocco se c'è già |

## Come si rigenerano

Dalla cartella principale del repository:

```sh
python modelli-3d/svita-e-smonta/costruisci.py      # modelli .glb, viti.json, modelli.png e scena.png
python modelli-3d/svita-e-smonta/sprite.py          # tutto (circa 11 minuti su 4 processori)
python3 modelli-3d/svita-e-smonta/atlante.py        # serve Pillow, non Blender
python3 modelli-3d/svita-e-smonta/inserisci.py
```

`sprite.py` accetta i nomi dei gruppi: `giocattoli` (i quattro), oppure `casetta-uccelli`, `trenino`, `orologio-cucu`, `mulino`, `viti`, `scatolette`, `cassetto`, `attrezzi`, `sfondi`. Se rifai un gruppo solo, le altre immagini restano quelle di prima (`meta.json` e `giocattoli.json` si aggiornano voce per voce). `viti` va rifatto dopo i giocattoli se cambiano le pose delle teste che servono (le sceglie guardando `giocattoli.json`). Le immagini intermedie vanno in `.prove/svita-sprite/`, che non entra nel repository:

- `grezzi/` con i render, `meta.json` (ancore in pixel del render) e `giocattoli.json`;
- `pacco/` con quello che finisce nella pagina;
- `foglio.png`: ogni sprite alla misura del canvas (croce rossa = ancora, cerchietti = punti); delle assi solo la rotazione 0;
- `ricomposizione.png`: per ogni giocattolo e rotazione, a sinistra le assi sovrapposte nell'ordine esportato con l'ombra e le teste delle viti nei punti esportati, al centro il render intero (assi e viti renderizzate insieme), a destra lo stesso con le due assi più in alto già cadute e le viti bloccate in grigio;
- `dettaglio.png`: la rotazione 0 di ogni giocattolo ricomposta al doppio, per guardare le viti da vicino;
- `banco-v.png`, `banco-o.png`: una schermata di prova (360 × 640 e 640 × 360) con sfondo, mensola, giocattolo, lampada, orologio, scatolette con le viti, coda e cassetto da 5.

Dopo ogni modifica guarda i fogli. `atlante.py` avvisa se uno sprite tocca il bordo del suo render, cioè se rischia di essere tagliato.

Variabili d'ambiente: `CAMPIONI` (40) e `CAMPIONI_SFONDI` (64) per Cycles; `Q_ATLANTE` (80), `Q_ALFA` (60, la qualità del canale alfa dell'atlante 0), `Q_SFONDI` (80) per il WebP; `OMBRA` (0,75) schiarisce le ombre degli shadow catcher; `D_ASSI` (2) la densità delle assi (provato 1,5: l'atlante pesa di più, non di meno).

## Punto di vista, luce e scala

- **Camera**: ortografica, alzata di **30°** (quella di `scena.png`), sempre la stessa. I giocattoli si girano sotto la camera: la **rotazione k** è il giocattolo girato di **−45° + 90°·k** attorno all'asse verticale (`theta` nel JSON). In `r0` si vedono il davanti (a sinistra) e il fianco destro (a destra); passando da `r0` a `r1` il davanti va da sinistra a destra, quindi **scorrere verso destra = `r + 1`**, verso sinistra = `r + 3` (mod 4). Scatolette, cassetto, lampada, orologio e banco sono visti di fronte.
- **Luce**: un sole caldo da sinistra, alto e un po' davanti (le ombre cadono a destra e indietro), più un riempimento freddo. Il sole è diviso in due: il 35% fa ombra, il resto no. Così l'ombra che un'asse getta sulle altre si vede nel giocattolo intero, ma quando quell'asse cade resta solo un velo leggero. Gli sprite non vanno specchiati (la luce cambierebbe lato e le impronte si girerebbero).
- **Densità 2**: 2 px dell'immagine per 1 px del canvas. Le ombre dei giocattoli e il cono della lampada sono a densità 0,5 (`d: 0.5` nello sprite: sono sfumati) e stanno nell'ultima pagina dell'atlante, con l'alfa senza perdite. Le pagine sono al più 2048 × 2048 px (molte GPU di telefonino non accettano texture più alte di 4096 px, e da pagine piccole si disegna più in fretta): ogni sprite dice in `a` in quale pagina sta.
- **Scala dei giocattoli** (`ppu` = px del canvas per unità del modello, la stessa per tutte le assi e le rotazioni di un giocattolo; `testa` = diametro della testa di una vite sul canvas). Ogni giocattolo sta, in tutte e 4 le rotazioni, in circa 285 × 330 px del canvas verticale:

| Giocattolo | Assi | Viti | ppu | Testa | Ingombro (px, dall'ancora) |
| --- | --- | --- | --- | --- | --- |
| `casetta-uccelli` | 7 | 14 | 92,5 | 37 px | 285 × 290 |
| `trenino` | 15 | 22 | 50 | 20 px | 285 × 217 |
| `orologio-cucu` | 12 | 30 | 78 | 31 px | 194 × 328 |
| `mulino` | 17 | 34 | 65 | 26 px | 233 × 327 |

Le teste di tutte le viti sono toccabili: almeno 20 px (il trenino) e fino a 37. Per il tocco conviene un raggio di almeno 12 px anche se la testa è più piccola.

- **Viti**: renderizzate a `ppu` 70 (testa di 28 px). Sul giocattolo si disegnano con scala `G.ppu / SP.viti.ppu` (da 0,71 per il trenino a 1,32 per la casetta); nelle scatolette con `SP.scatolette.ppu / SP.viti.ppu`; nel cassetto con `SP.cassetto.ppu / SP.viti.ppu`.
- Scatolette a `ppu` 80 (larghe 72 px), cassetto a `ppu` 63,8 (uno scomparto = **50 px esatti**), banco, lampada e cacciavite a 67,9 (la scala di `scena.png`: 5,3 unità = 360 px), orologio a 80.

## Come si usano in JavaScript

```js
const SP = JSON.parse(document.getElementById("svita-sprite").textContent);
const D = SP.densita;                                   // 2
const img = (src) => { const i = new Image(); i.src = src; return i; };
const ATL = SP.atlanti.map((a) => img(a.src));          // le pagine dell'atlante (l'ultima: le cose sfumate)
const SFONDO = { v: img(SP.sfondi.v.src), o: img(SP.sfondi.o.src) };

// sprite con l'ancora in (x, y), scala k (1 = la misura giusta sul canvas), angolo, trasparenza
function spr(nome, x, y, k = 1, ang = 0, alfa = 1) {
  const s = SP.sprite[nome]; if (!s) return;
  const f = k / (s.d || D);
  ctx.save(); ctx.translate(x, y); if (ang) ctx.rotate(ang); if (alfa < 1) ctx.globalAlpha = alfa;
  ctx.drawImage(ATL[s.a || 0], s.x, s.y, s.w, s.h, -s.ancoraX * f, -s.ancoraY * f, s.w * f, s.h * f);
  ctx.restore();
}
// un punto dello sprite (s.punti[p]) in coordinate del canvas, se l'ancora è in (x, y)
function punto(nome, p, x, y, k = 1) {
  const s = SP.sprite[nome], q = s.punti[p], f = k / (s.d || D);
  return [x + (q[0] - s.ancoraX) * f, y + (q[1] - s.ancoraY) * f];
}
```

### Giocattoli: assi, viti, rotazioni

```js
SP.giocattoli["orologio-cucu"] = {
  ppu: 78, testa: 31.2,                    // scala e diametro della testa sul canvas (k = 1)
  assi: ["piede", "schienale", ...],        // tutte le assi
  vitiPerAsse: { piede: 2, ... },          // quante viti tengono ogni asse (0 = telaio, vedi sotto)
  viti: [                                   // le viti, sempre nello stesso ordine (indice i)
    { id: 1, colore: "sole", impronta: "taglio", arrugginita: false,
      asse: "piede",                        // l'asse in cui è avvitata (cade quando non ne ha più)
      coperta_da: null },                   // asse che la blocca finché non cade (regola del gioco)
    ...],
  rotazioni: [                              // 4, la k-esima girata di theta = -45 + 90k gradi
    { theta: -45,
      ordine: ["piede", "tetto-sinistro", "schienale", ...],   // ordine di disegno: dalla più lontana
      assi: { quadrante: { sprite: "orologio-cucu-r0-quadrante", centro: [-26, -129.1] }, ... },
      viti: [                               // stesso indice di G.viti
        { p: [48.4, -90.2],                 // dove si avvita (centro della base della testa), px dall'ancora
          testa: [51.7, -88.5],             // il centro della testa: il punto da toccare
          vista: true,                      // da disegnare: rivolta verso la camera e non dentro la sua asse
          toccabile: true,                  // abbastanza di fronte da toccarla (vista e faccia > 0,3)
          faccia: 0.61,                     // coseno fra la normale della vite e la camera
          orient: "dx",                     // quale testa usare (vedi sotto)
          copre: [] },                      // altre assi che da qui le stanno davanti
        ...],
      ombra: "orologio-cucu-r0-ombra",      // l'ombra del giocattolo intero sul banco
      uccellino: "orologio-cucu-r0-uccellino",   // solo l'orologio: l'uccellino fuori dalla porticina
      box: [-94.2, -286.1, 99.3, 37.7] }]  // ingombro delle assi, px dall'ancora (x0, y0, x1, y1)
};
```

**Ancora** di tutte le assi, dell'ombra e dell'uccellino di una rotazione: il centro della base del giocattolo (il punto dove tocca il banco). Tutti gli sprite di una rotazione sono stati renderizzati sulla stessa griglia di pixel: disegnati con l'ancora nello stesso punto si ricompongono esattamente nel giocattolo intero. `p`, `testa`, `centro` e `box` sono in px del canvas, rispetto all'ancora, a k = 1 (moltiplicali per k).

```js
// il giocattolo G alla rotazione r, ancora in (X, Y), scala k; cadute = Set di assi già cadute,
// tolte = Set di indici di viti già svitate
function giocattolo(G, r, X, Y, k, cadute, tolte) {
  const R = G.rotazioni[r], kv = G.ppu / SP.viti.ppu * k;
  spr(R.ombra, X, Y, k);
  for (const a of R.ordine) {
    if (cadute.has(a)) continue;
    spr(R.assi[a].sprite, X, Y, k);
    G.viti.forEach((v, i) => {                              // le viti subito dopo la loro asse
      const vr = R.viti[i];
      if (v.asse !== a || !vr.vista || tolte.has(i)) return;
      const libera = vr.toccabile && !(v.coperta_da && !cadute.has(v.coperta_da))
                     && vr.copre.every((c) => cadute.has(c));
      const stato = !libera ? "-grigia" : v.arrugginita ? "-ruggine" : "";
      spr(`vite-${v.colore}-${vr.orient}${stato}`, X + vr.p[0] * k, Y + vr.p[1] * k, kv);
    });
  }
}
```

- **Tocco**: si cercano le viti libere (come sopra) dall'ultima disegnata alla prima, e si prende la prima con il tocco entro `max(G.testa * k / 2, 12)` px da `testa`.
- **Una vite si blocca** se non è `toccabile` da questa rotazione, se c'è ancora la sua `coperta_da` o se c'è ancora una delle assi in `copre` (che da quel lato le sta davanti; girando il giocattolo la si può liberare). Le assi in `copre` sono quelle che coprono il centro della testa o almeno due punti del suo bordo.
- **Assi con 0 viti** (`vitiPerAsse`): la base della casetta e del mulino, i pianali dei vagoni, il perno del mulino. Sono il telaio: restano fino alla fine e cadono con l'ultima vite del giocattolo (o quando cade l'asse che le tiene, a scelta del gioco).
- **Asse che dondola** appesa all'ultima vite: si ruota lo sprite di ±20° attorno al punto `p` di quella vite (`ctx.translate(X + p[0]*k, Y + p[1]*k); ctx.rotate(a); ctx.translate(-(X + p[0]*k), -(Y + p[1]*k)); spr(...)`). **Asse che cade**: si sposta e si ruota attorno a `centro`.
- **Girare il giocattolo** (scorrimento orizzontale): si passa a un'altra rotazione; le viti hanno lo stesso indice in tutte. Per l'animazione basta schiacciare in orizzontale (scala x da 1 a 0 e poi da 0 a 1 con la rotazione nuova) o sfumare.
- **Martelletto** (far cadere un'asse a scelta): si prova dall'ultima asse disegnata alla prima, prima il rettangolo dello sprite e poi l'alfa del pixel (da una copia dell'atlante in una canvas, con `getImageData`: le immagini sono data URL, quindi si può leggere).
- **Fine dell'orologio**: quando non c'è più niente si disegna `R.uccellino` con la stessa ancora (si vede bene in `r0` e `r1`, dove la porticina è davanti).

### Teste delle viti

Sei colori (`SP.viti.colori`: `corallo` croce, `sole` taglio, `salvia` stella, `turchese` esagono, `viola` quadro, `rosa` cuore), ognuno in 7 pose della testa (`SP.viti.orientamenti`): `sx`, `fr`, `dx` (su una faccia verticale girata di 45° a sinistra, di fronte, a destra), `sx-su`, `fr-su`, `dx-su` (su una faccia inclinata di 45°, come i tetti) e `su` (faccia in alto). `orient` di ogni vite dice quale usare. L'**ancora** è il centro della base della testa, sulla superficie dell'asse: lo stesso punto di `p`. Gli sprite hanno la loro piccola ombra sull'asse.

| Sprite | Quando |
| --- | --- |
| `vite-<colore>-<orient>` | avvitata |
| `vite-<colore>-<orient>-grigia` | bloccata (coperta): testa grigia, l'impronta si vede ancora |
| `vite-<colore>-<orient>-ruggine` | arrugginita (Difficile: due tocchi) |
| `vite-<colore>-mezza-<orient>` e `...-mezza-<orient>-ruggine` | mezza svitata: girata di 180° e sollevata, si vede un pezzo di gambo (per l'animazione dei 0,4 s, e fra i due tocchi della arrugginita) |
| `vite-<colore>-volo`, `vite-<colore>-volo-ruggine` | in volo: la vite intera inclinata di 30°, ancora al centro della testa; si ruota con `ang` |
| `vite-<colore>-coricata` | sdraiata nel cassetto (ancora: dove tocca il fondo) |
| `scia` | la scia bianca del volo (ancora: dove si attacca alla vite; punta verso destra, da ruotare) |

Nelle scatolette si usa la testa `vite-<colore>-su` (il gambo resta dentro).

### Scatolette

`scatoletta-<colore>` è il corpo aperto (ancora: il centro della base; con l'ombra sul banco), con i punti `posto-1`, `posto-2`, `posto-3` (dove mettere le teste delle tre viti, con `vite-<colore>-su`) e `bocca` (il centro dell'apertura, dove arriva la vite in volo). `coperchio-<colore>-0..3` sono le pose del coperchio (`SP.scatolette.angoli`: −165° aperto e ribaltato indietro, −80°, 0° chiuso, −14° il rimbalzo), con la stessa ancora del corpo; sono già tagliati dove il corpo sta davanti, quindi **si disegnano sempre dopo il corpo e dopo le viti**. La chiusura con il *clac* e il rimbalzo è `SP.scatolette.chiusura` = `[0, 1, 2, 3, 2]` (anche in `SP.animazioni["coperchio-<colore>"]`). Le scatolette chiuse in coda: corpo + `coperchio-<colore>-2`, rimpicciolite (k ≈ 0,45).

### Cassetto di riserva

A pezzi, perché gli scomparti cambiano (6 in Facile, 5 in Normale, 4 in Difficile, più «+1 posto»). `X(i)` è il centro dello scomparto i, a `SP.cassetto.passo` = 50 px l'uno dall'altro; tutti i pezzi hanno l'ancora sul fondo del vassoio alla stessa altezza `y`:

```js
const N = 5, pc = SP.cassetto.passo * k, X = (i) => cx + (i - (N - 1) / 2) * pc;
spr("cassetto-sx", X(0), y, k);
for (let i = 0; i < N - 1; i++) spr("cassetto-scomparto", X(i), y, k);   // da X(i) a X(i+1)
spr("cassetto-dx", X(N - 1), y, k);
// luce negli scomparti pieni, quando restano 1 o 0 posti: spr("cassetto-luce", X(i), y, k)
// viti: spr(`vite-${c}-coricata`, X(i), y + SP.cassetto.fondo[1] * k, SP.cassetto.ppu / SP.viti.ppu * k)
spr("cassetto-fronte-sx", X(0), y, k);                                    // la sponda davanti, sopra le viti
for (let i = 0; i < N - 1; i++) spr("cassetto-fronte-scomparto", X(i), y, k);
spr("cassetto-fronte-dx", X(N - 1), y, k);
spr("cassetto-maniglia", cx, y, k);
// sopra la sponda il gioco aggiunge un riquadro corallo sugli scomparti pieni (con 1 o 0 posti liberi) e
// l'impronta di ogni vite, perché la sponda ne copre la testa
```

Con 7 scomparti il cassetto è largo 355 px da sponda a sponda a k = 1 (più una ventina di px d'ombra a destra, dentro `cassetto-dx`).

### Accessori

- `lampada` (ancora: il centro della base; `punti.testa` è il paralume) e `lampada-cono`, il cono di luce calda al 20%, con la stessa ancora: va disegnato sopra al resto, magari con `globalCompositeOperation = "lighter"` o `"screen"`.
- `cacciavite` coricato sul banco (ancora: sotto il centro), `cacciavite-su` in piedi con la punta in giù (ancora: la punta, da mettere sulla vite mentre si svita), più piccolo (scala 0,75).
- `orologio` è l'orologio da comodino senza lancette, girato verso la camera perché il quadrante si legga tondo. L'ancora è il perno delle lancette; `punti.base` è dove tocca il banco. `lancetta-ore` e `lancetta-minuti` sono a mezzogiorno con l'ancora sul perno: si disegnano nello stesso punto con `ang` = l'angolo della lancetta (0 in alto, in senso orario). È largo 95 px a k = 1.
- `mensola` per la collezione (ancora: il centro del bordo davanti del piano; `punti.piano`, `sx`, `dx` sono il centro e i due estremi del piano, dove appoggiare i giocattoli finiti rimpiccioliti, k ≈ 0,3). È larga 392 px: si centra e i bordi escono dallo schermo.
- `truciolo-0..2` (`SP.animazioni.truciolo`), ricci da far saltare quando un'asse cade sul banco.

### Sfondi

`SP.sfondi.v` (360 × 640, immagine 720 × 1280) e `SP.sfondi.o` (640 × 360, immagine 1280 × 720): il muro di perline e il banco con le assi, i segni d'usura, la morsa e i trucioli, con la luce calda della lampada a sinistra. Senza la lampada, l'orologio, la mensola e il giocattolo, che sono sprite. `ppu` è la scala del banco (67,9). `punti` (px del canvas) dice dove mettere le cose:

| Punto | Verticale | Orizzontale |
| --- | --- | --- |
| `giocattolo` (ancora del giocattolo) | 180, 425 | 225, 202 (k ≈ 0,7) |
| `scatolette` (la scatoletta di mezzo) | 180, 558 | 544, 222 |
| `cassetto` | 180, 586 | 544, 290 |
| `lampada`, `orologio`, `mensola` | −24, 408 · 336, 401 · 180, 93 | −33, 144 · 21, 277 · 320, 34 |
| `bordo` (lo spigolo davanti del banco) | 180, 600 | 320, 336 |

Sono i punti per cui gli sfondi sono stati renderizzati; il gioco li usa come punto di partenza. Il giocattolo, nel gioco, ha invece una zona per ogni orientamento (`LY.zona` in `layout()`) e ogni modello ci entra alla scala più grande possibile con le viti sopra i coperchi aperti delle scatolette (in verticale k da 1,07 a 1,17, in orizzontale da 0,83 a 0,95); l'orologio da comodino in verticale sta in basso a sinistra.

## Che cosa c'è e quanto pesa

502 sprite: 204 assi (51 assi × 4 rotazioni), 16 ombre, 4 uccellini, 228 viti (6 colori × 7 pose × avvitata, grigia, arrugginita, mezza svitata e mezza arrugginita, più volo, volo arrugginito e coricata), la scia, 6 scatolette e 24 coperchi, 8 pezzi del cassetto, lampada e cono, 2 cacciaviti, orologio e 2 lancette, mensola, 3 trucioli, scia. Tutti i giocattoli hanno tutte e 4 le rotazioni.

Peso: circa **1,29 MB incorporati** nella pagina (atlante in cinque pagine, 2048 × 1949, 2048 × 2012, 2048 × 2005, 2013 × 303 e quella delle cose sfumate 2048 × 233: ~870 kB; sfondi ~25 kB; JSON ~200 kB). Le assi dei giocattoli sono la parte più grossa (il mulino, con le pale a griglia, da solo ~250 kB). Per alleggerire: abbassare `Q_ATLANTE` o `Q_ALFA`, o togliere i giocattoli più pesanti; per aggiungerne uno basta una funzione in `costruisci.py` che usi `Giocattolo` (assi con `g.asse`/`g.pezzo` e viti) e una riga in `GIOCHI` di `sprite.py`.
