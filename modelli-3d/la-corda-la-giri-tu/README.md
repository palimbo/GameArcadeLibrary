# La Corda la Giri Tu: modelli 3D e sprite

I modelli low-poly di [La Corda la Giri Tu](../../games/la-corda-la-giri-tu/) si fanno in Blender, usato come modulo Python (`pip install bpy`, versione 5.3), solo con Cycles su CPU. Il gioco non carica file 3D: usa gli sprite già renderizzati, che stanno dentro la sua pagina.

| File | Cosa fa |
| --- | --- |
| `costruisci.py` | Costruisce i modelli, li esporta in `.glb` e fa `modelli.png` e `scena.png` |
| `sprite.py` | Li renderizza su sfondo trasparente, con ancore e punti, e rende i quattro cortili interi |
| `atlante.py` | Impacchetta in due pagine WebP da al più 2048 × 2048 px, scrive `sprite.json` e il foglio di controllo |
| `inserisci.py` | Mette tutto in base64 nel blocco `<script type="text/plain" id="saltacorda-sprite">` di `games/la-corda-la-giri-tu/index.html` |

```sh
python modelli-3d/la-corda-la-giri-tu/sprite.py        # 3-4 minuti coi gruppi lanciati insieme su 4 processori
python3 modelli-3d/la-corda-la-giri-tu/atlante.py      # serve Pillow, non Blender
python3 modelli-3d/la-corda-la-giri-tu/inserisci.py    # avvisa sopra 1,3 MB
```

`sprite.py` accetta i gruppi `saltatori`, `bettolina`, `paletto`, `effetti`, `roba`, `mamma`, `cortili`, anche filtrati (`saltatori:papera`). Le immagini intermedie vanno in `.prove/saltacorda-sprite/`: dopo ogni modifica guarda `foglio.png`. Variabili: `CAMPIONI` (40), `USCITA`, `Q_ATLANTE` (92), `Q_ALFA` (96), `Q_CORTILI` (88).

Peso: 58 sprite in due pagine, circa **0,71 MB** incorporati.

## L'inquadratura

È quella di `scena.png`: di fronte, 23,9 gradi dall'alto, 68 punti per unità sulla linea della fila. Le misure del motore (mano, palo, terra) vengono da lì, quindi combaciano: con i piedi a terra il pugno di Bettolina e l'anello del paletto cadono sui capi della corda. Gli sprite sono ortografici; quelli in aria hanno i piedi sull'ancora, l'altezza del salto la mette il gioco.

## I cortili

Terreno e palazzo sono **un'immagine sola**, in prospettiva: non c'è nessuna giunta. L'immagine è quadrata, 664 × 664 punti attorno all'ancora (il punto a terra a metà della corda): da lì si ritagliano sia 360×640 sia 640×360, con 12 punti di scorta per lo scossone. `atlante.py` li sfoca appena e ne abbassa il contrasto. L'arco giallo della fetta di terra non c'è: lo disegna il canvas. Il palazzo è un po' rimpicciolito (`SCALA_FONDO`) perché si vedano panni stesi, orologio e luna.

## Il blocco `#saltacorda-sprite`

```
{ animazioni, atlanti: [{ w, h, src }],
  sprite: { nome: { x, y, w, h, a?, ancoraX, ancoraY, u, punti? } } }
```

`a` = pagina dell'atlante (0 se manca, 1 = cortili); `ancoraX/Y` in px dell'immagine; `u` = px per unità del modello (nei cortili px per punto del canvas); `punti` in unità dall'ancora, x a destra e y in giù.

| Sprite | Ancora | Note |
| --- | --- | --- |
| `<animale>-fermo/accucciato/in_aria/gambe_aria` | a terra, a metà del corpo | `rana`, `papera`, `coniglio`, `capra`, `ippopotamo`, `tartaruga`; `punti.testa` = in mezzo agli occhi, `punti.cima` |
| `papera-saltino`, `coniglio-orecchie_dritte` | come sopra | saltino falso a becco chiuso; stavolta parte in ritardo |
| `bettolina-attenta/esulta/bocca_coperta/annodata` | a terra | senza il braccio destro; `punti.spalla` = perno, `punti.testa` |
| `braccio` | sulla spalla, steso verso destra | `punti.pugno`; il canvas lo ruota e lo allunga fino alla mano |
| `paletto-dritto/storto` | a terra | `punti.anello` = capo della corda |
| `ombra`, `ombra-oro` | centro | diametro 1 unità |
| `spruzzo-0…2`, `polvere`, `stelline` | base | |
| `mamma-chiama/mestolo` | davanzale, al centro | finestra con le persiane |
| `pane-marmellata`, `borraccia`, `cartella-rosso/turchese/viola`, `gessi`, `campana`, `disegni` | base | |
| `testa-legno/lana/salsicce/bandierine` | base | le quattro corde, per il menu |
| `cortile-casa/scuola/spiaggia/tetto` | a terra a metà della corda | |

## La corda

Non è uno sprite: la disegna il canvas lungo la curva del motore, con strisce attaccate alla corda, contorno scuro e bordo chiaro (si vede sia sulla sabbia sia sul tetto di sera). Sta **dietro** la fila mentre scende (fra π e 2π) e **davanti** mentre sale; quando è dietro la si intravede attraverso gli animali.
