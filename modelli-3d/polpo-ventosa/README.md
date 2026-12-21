# Polpo Ventosa: modelli 3D e sprite

I modelli low-poly di [Polpo Ventosa](../../games/polpo-ventosa/) si fanno in Blender, che qui si usa come modulo Python (`pip install bpy`, versione 5.3). Si renderizza solo con Cycles su CPU. Il gioco non carica file 3D: usa sprite e pareti già renderizzati, che stanno dentro la sua pagina.

| File | Cosa fa |
| --- | --- |
| `costruisci.py` | Costruisce tutti i modelli in modo procedurale, li esporta in `.glb` (con le pose come shape key) e fa i render `modelli.png` e `scena.png` |
| `sprite.py` | Riusa le funzioni di `costruisci.py` e renderizza gli sprite (sfondo trasparente, camera ortografica frontale alzata di 8°, luce calda dall'alto a destra come in `scena.png`, ombra sul muro con uno *shadow catcher*), le tessere delle pareti, le fasce di passaggio fra le zone e il cielo, al doppio della misura del canvas |
| `atlante.py` | Ritaglia gli sprite e li impacchetta in un atlante WebP, comprime tessere, fasce e cielo in WebP e scrive `sprite.json`, il foglio di controllo e la prova delle giunte |
| `inserisci.py` | Mette tutto (in base64) nel blocco `<script type="text/plain" id="polpoventosa-sprite">` di `games/polpo-ventosa/index.html`, e sostituisce il blocco se c'è già |

## Come si rigenerano

Dalla cartella principale del repository:

```sh
python modelli-3d/polpo-ventosa/costruisci.py      # modelli .glb, modelli.png e scena.png
python modelli-3d/polpo-ventosa/sprite.py          # sprite, tessere, fasce e cielo (circa 4 minuti)
python3 modelli-3d/polpo-ventosa/atlante.py        # serve Pillow, non Blender
python3 modelli-3d/polpo-ventosa/inserisci.py
```

`sprite.py` accetta anche i nomi dei gruppi: `sprite`, `sfondi`, oppure `otto`, `spugna`, `ugello`, `cartello`, `gabbiano`, `raccolta`, `effetti`, `arredi` (sprite) e `tessere`, `fasce`, `cielo` (sfondi). Se rifai un gruppo solo, le altre immagini restano quelle di prima: `meta.json` si aggiorna voce per voce. Le immagini intermedie vanno in `.prove/polpo-sprite/`, che non entra nel repository:

- `grezzi/` con i render e `meta.json` (ancore in pixel del render);
- `pacco/` con quello che finisce nella pagina;
- `foglio.png` con tutti gli sprite alla misura del canvas, sopra le pareti (croce rossa = ancora, cerchietti = punti), e accanto alla misura dell'atlante;
- `giunte.png` con ogni tessera ripetuta 3 volte in verticale e 2 in orizzontale, il montante ripetuto, e una colonna di gioco intera (vetro, piastrelle, mattoni, tegole, cielo con le fasce sui passaggi).

Dopo ogni modifica guarda i due fogli. `atlante.py` avvisa se uno sprite tocca il bordo del suo render, cioè se rischia di essere tagliato.

Variabili d'ambiente: `CAMPIONI` (sprite, 48) e `CAMPIONI_TESSERE` (32) per Cycles; `Q_ATLANTE` (88), `Q_TESSERE` (82) e `Q_CIELO` (80) per il WebP; `OMBRA` (0,8) schiarisce le ombre sul muro.

## Scala e punto di vista

- La parete è larga **9 unità = 360 px** del canvas verticale: **40 px per unità**. Tutte le immagini sono al doppio (`densita: 2`: 2 px dell'immagine per 1 px del canvas).
- Otto è a 38 px per unità: circa 80 px con i tentacoli (il mantello è largo 38 px). Ostacoli a 52 px per unità, gabbiano a 56, raccolte a 74-96 (25-33 px sul canvas), arredi del muro a 40 come la parete.
- La luce viene dall'alto a destra: le ombre sul muro, dentro gli sprite, cadono in basso a sinistra come quelle delle tessere. Non specchiare gli sprite che hanno l'ombra (Otto ha già le pose per i due lati); il gabbiano, che non ne ha, si può specchiare per farlo volare a sinistra.

## Come si usano in JavaScript

```js
const SP = JSON.parse(document.getElementById("polpoventosa-sprite").textContent);
const D = SP.densita;                          // 2
const img = (src) => { const i = new Image(); i.src = src; return i; };
const ATL = img(SP.atlante.src);
const TES = {}; for (const k in SP.tessere) TES[k] = img(SP.tessere[k].src);
const FAS = {}; for (const k in SP.fasce) FAS[k] = img(SP.fasce[k].src);
const CIE = {}; for (const k in SP.cielo) CIE[k] = img(SP.cielo[k].src);
const anim = (n) => SP.animazioni[n] || [n];   // "otto-riposo" -> ["otto-riposo-0", ...]

// sprite con l'ancora in (x, y), scala k (1 = misura giusta sul canvas)
function spr(nome, x, y, k = 1, flip = false) {
  const s = SP.sprite[nome]; if (!s) return;
  ctx.save(); ctx.translate(x, y); if (flip) ctx.scale(-1, 1);
  ctx.drawImage(ATL, s.x, s.y, s.w, s.h, -s.ancoraX / D * k, -s.ancoraY / D * k, s.w / D * k, s.h / D * k);
  ctx.restore();
}
// un punto dello sprite (s.punti) in coordinate del canvas, se l'ancora è in (x, y)
const punto = (nome, p, x, y, k = 1) => { const s = SP.sprite[nome], q = s.punti[p];
  return [x + (q[0] - s.ancoraX) / D * k, y + (q[1] - s.ancoraY) / D * k]; };

// tessera ripetuta: copre la fascia [y0, y1) del canvas, con lo scorrimento della camera
function parete(nome, x0, larg, y0, y1, scorri) {
  const t = SP.tessere[nome], w = t.canvas[0], h = t.canvas[1];
  const inizio = y0 - ((((y0 + scorri) % h) + h) % h);
  for (let y = inizio; y < y1; y += h)
    for (let x = x0 - (((x0 % w) + w) % w); x < x0 + larg; x += w)   // ripetuta anche di lato
      ctx.drawImage(TES[nome], x, y, w, h);
}
```

Le tessere si ripetono senza giunte **sia in verticale sia in orizzontale**: sul canvas orizzontale (640 px) si affiancano (una intera al centro e due spezzoni ai lati, come fa `parete()` sopra), oppure la colonna di gioco resta larga 360 px e ai lati si mostra il cielo `o`.

## Che cosa c'è

**Otto** (ancora: il centro del mantello fra gli occhi, lo stesso punto in tutte le pose; `punti.puntaSx` e `punti.puntaDx` sono le punte dei due tentacoli attivi, dove mettere la ventosa della presa):

| Sprite | Quando |
| --- | --- |
| `otto-riposo-0..2` (animazione `otto-riposo`) | attaccato al muro: 0 normale, 1 respiro (un filo schiacciato), 2 occhi chiusi (batter di ciglia) |
| `otto-allungo-sx`, `otto-allungo-dx` | il tentacolo di quel lato si allunga verso l'alto (140%), il corpo s'inclina di 15° |
| `otto-presa-sx`, `otto-presa-dx` | il tentacolo ha preso e tira su il corpo, un po' schiacciato |
| `otto-carica` | tocco tenuto premuto: tutti e due i tentacoli tesi in alto, corpo stirato |
| `otto-balzo` | in volo verso l'alto: corpo stirato al 130%, tentacoli raccolti |
| `otto-scivolata` | perde la presa: spalmato al 70%, occhi a X |
| `otto-caduta` | cade: tentacoli che sventolano in su, bocca a O |
| `otto-squish` | atterra spiaccicato sul davanzale o sul pavimento |
| `otto-inchiostro` | sbuffo d'inchiostro: guance gonfie |
| `otto-seduto` | game over, seduto offeso |
| `otto-festa` | record, «Vista mare»: tentacoli in alto |

**Ostacoli**: `spugna`, `spugna-strizza` (ancora: il centro della spugna; `punti.asta` è la fine dell'asta, a destra: per una spugna che arriva da sinistra va specchiata, ombra compresa, oppure si disegna l'asta che esce dal bordo destro); `ugello` e `getto-0..3` (animazione `getto`: 0 il getto che parte, 1 a metà, 2 e 3 pieno, che si alternano) con la stessa ancora (il centro della flangia sul muro) e `punti.bocca`; `cartello` (ancora al centro); `gabbiano-volo-0..2` (animazione `gabbiano-volo`, ali su, in mezzo, giù), `gabbiano-picchiata`, `gabbiano-spennacchiato` (ancora: il corpo; `punti.becco`). Il gabbiano guarda a destra.

**Raccolte** (ancora al centro, 12 fotogrammi di un giro, 30° l'uno): `conchiglia-0..11`, `stella-0..11`, `perla-0..11`; più `goccia` (un fotogramma: si fa ondeggiare nel gioco).

**Effetti**: `inchiostro-0..2` (la nuvola che si apre), `ventosa` (il segno rosa della presa sul muro).

**Arredi del muro** (a 40 px per unità come la parete, camera frontale): `finestra` (finestra con il davanzale e i gerani, ancora sul bordo davanti del davanzale; `punti.pozzanghera` è dove va `pozzanghera`, la pozza che ricarica il fiato e che il gioco toglie quando è stata bevuta); `antenna` e `banderuola` (ancora alla base, da piantare sul colmo del tetto).

**Tessere** (`SP.tessere`, `canvas` = misura sul canvas):

| Nome | Misura sul canvas | Zona |
| --- | --- | --- |
| `vetro` | 360 × 320 | vetro dell'acquario, con alghe e bolle dietro |
| `piastrelle` | 360 × 320 | piastrelle dei bagni |
| `mattoni` | 360 × 160 | mattoni della facciata (righe da 20 px) |
| `tegole` | 360 × 280 | grondaia e tetto (file da 28 px) |
| `montante` | 32 × 80 | la cornice blu della vasca, da ripetere in verticale ai due lati della zona del vetro (il montante è centrato nella sua immagine; specchiala per il lato destro) |

**Fasce** (`SP.fasce`, larghe 360, si ripetono in orizzontale, sfondo trasparente): `acquario` (bordo alto della vasca, fra vetro e piastrelle), `cornicione` (fra piastrelle e mattoni), `grondaia` (fra mattoni e tegole), `colmo` (in cima alle tegole, sotto il cielo). `giunta` è la riga della fascia (px del canvas dal suo bordo alto) da mettere sul confine fra le due zone: la si disegna a `yConfine - giunta`, sopra le due tessere.

**Cielo** (`SP.cielo`): `v` 360 × 640 e `o` 640 × 360, il tramonto sul mare con la città lontana; `orizzonte` è la riga del mare (px del canvas dall'alto). Si mette sopra il colmo, e ai lati sul canvas orizzontale.

Peso: circa 515 kB incorporati nella pagina (atlante ~280 kB, il resto pareti, fasce, cielo e JSON).
