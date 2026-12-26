# Coda di Mucca: modelli 3D e sprite

I modelli low-poly di [Coda di Mucca](../../games/coda-di-mucca/) si fanno in Blender, usato come modulo Python (`pip install bpy`, versione 5.3), solo con Cycles su CPU. Il gioco non carica file 3D: usa gli sprite già renderizzati, che stanno dentro la sua pagina.

| File | Cosa fa |
| --- | --- |
| `costruisci.py` | Costruisce i modelli, li esporta in `.glb` e fa `modelli.png` e `scena.png` |
| `sprite.py` | Li renderizza su sfondo trasparente, con ancore e punti, e rende i quattro posti interi |
| `atlante.py` | Impacchetta in pagine WebP da al più 2048 × 2048 px, disegna le sagome bianche, scrive `sprite.json` e il foglio di controllo |
| `inserisci.py` | Mette tutto in base64 nel blocco `<script type="text/plain" id="codamucca-sprite">` di `games/coda-di-mucca/index.html` |

```sh
python modelli-3d/coda-di-mucca/sprite.py        # circa 4 minuti coi gruppi lanciati insieme su 4 processori
python3 modelli-3d/coda-di-mucca/atlante.py      # serve Pillow, non Blender
python3 modelli-3d/coda-di-mucca/inserisci.py    # avvisa sopra 1,3 MB
```

`sprite.py` accetta i gruppi `mucca`, `coda`, `insetti`, `firmino`, `roba`, `gatto`, `giuria`, `paglia`, `fondali`, anche filtrati (`insetti:mosca`). Le immagini intermedie vanno in `.prove/codamucca-sprite/`: dopo ogni modifica guarda `foglio.png`. Variabili: `CAMPIONI` (40), `USCITA`, `Q_ATLANTE` (90), `Q_ALFA` (92), `Q_POSTI` (86).

Peso: 99 sprite in sei pagine, circa **1,2 MB** incorporati.

## L'inquadratura

È quella di `scena.png`: 9 gradi dall'alto, **96 punti per unità**, con l'origine nell'attaccatura della coda, come nel motore. Gli sprite sono ortografici; i posti sono in prospettiva. Rispetto a `costruisci.py`, `sprite.py` alza un po' le due macchie dove si posano le mosche, abbassa la radice della coda (così la coda ne esce bene da ogni parte) e marca di più tre espressioni.

## Il blocco `#codamucca-sprite`

```
{ animazioni, atlanti: [{ w, h, src }],
  sprite: { nome: { x, y, w, h, a?, ancoraX, ancoraY, u, punti?, raggio?, cappello?, periodo? } } }
```

`a` = pagina dell'atlante (0 se manca; 2-5 = fiera, notte, prato, stalla, una per pagina); `ancoraX/Y` in px dell'immagine; `u` = px per unità del modello (nei posti px per punto del canvas); `punti` in unità dall'ancora, x a destra e y in giù; `cappello` = inclinazione del cappello in radianti; `raggio` = metà del corpo dell'insetto, in unità.

| Sprite | Ancora | Note |
| --- | --- | --- |
| `corpo` | attaccatura della coda | `punti`: `testa`, `anca-sx`, `anca-dx`, `terra`, `mammella` |
| `zampa-sx/dx-terra/calcio` | anca | già tagliate dove entrano nel corpo |
| `testa-rumina/infastidita/furiosa/offesa/beata` | base del collo | va dietro il corpo; `punti`: `orecchio-sx`, `orecchio-dx`, `campana`, `muso`, `fronte` |
| `orecchio-sx/dx`, `campanaccio-1…4` | il loro perno | si ruotano |
| `coda--120…120` | metà della base | pezzo dritto, sempre in verticale, con la luce di quando pende di quei gradi |
| `ciuffo-morbido/schiocco` | attacco alla coda | |
| `fiocco-1…4` | nodo | |
| `<insetto>-su/giu/stordito` | centro del corpo | `mosca`, `tafano`, `zanzara`, `oro`, `farfalla`, `lucciola`; lo stordito si fa girare |
| `firmino-<posa>` | a terra | senza cappello e senza sgabello, tranne `si_ripara` che il cappello lo tiene; `punti.cappello` |
| `cappello`, `sgabello` | base | `sgabello.punti.seduta` |
| `secchio-vuoto/mezzo/pieno`, `secchio-rovesciato` | base | il rovesciato ha la pozza |
| `gatto-seduto/seduto_bocca/scappa_1/scappa_2` | a terra | |
| `giurato-signora/professore/sindaco-tranquillo/schizzato` | base del busto | spuntano da dietro il `podio` |
| `podio`, `balle` | a terra | `punti.piano` = dove si sta in piedi |
| `coccarda-azzurro/rosso/panna` | centro | |
| `alone-<sprite>` | come lo sprite | sagoma bianca larga 2,8 punti, da disegnare sotto: segna ciò che non va colpito |
| `ombra` | centro | ellisse larga 1 unità |
| `bordo-paglia` | a sinistra, alla base | si ripete ogni `periodo` unità; serve in orizzontale |
| `posto-stalla/prato/fiera/notte` | attaccatura della coda | |

## I posti

Cielo, terreno, paglia e ombra della mucca sono **un'immagine sola**, senza giunte: 824 × 660 punti attorno all'attaccatura, da cui si ritagliano sia 360×640 (scala 1) sia 640×360 (scala 0,8), con la scorta per lo scossone. `atlante.py` li sfoca appena e ne abbassa il contrasto, tranne la paglia vicina. Legno della stalla e cielo della notte sono più chiari che in `modelli.png`: coda e mosche si devono staccare.

## La coda

Il canvas fa passare una curva liscia per i giunti del motore e la copre con fettine di `coda-<gradi>` larghe 4 punti e un po' accavallate, scegliendo per ognuna la luce più vicina alla sua inclinazione: niente buchi né spigoli. Sotto c'è la sagoma scura, con un filo color grano che la stacca da ogni fondale.
