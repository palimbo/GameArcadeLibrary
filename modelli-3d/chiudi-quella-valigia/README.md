# Chiudi Quella Valigia!: modelli 3D e sprite

I modelli low-poly di [Chiudi Quella Valigia!](../../games/chiudi-quella-valigia/) si fanno in Blender, usato come modulo Python (`pip install bpy`, versione 5.3), solo con Cycles su CPU. Il gioco non carica file 3D: usa gli sprite già renderizzati, che stanno dentro la sua pagina.

| File | Cosa fa |
| --- | --- |
| `costruisci.py` | Costruisce i modelli, li esporta in `.glb` e fa `modelli.png` e `scena.png` |
| `sprite.py` | Li renderizza su sfondo trasparente, con ancore, punti e misure |
| `atlante.py` | Impacchetta in pagine WebP da al più 2048 × 2048 px, scrive `sprite.json` e il foglio di controllo |
| `inserisci.py` | Mette tutto in base64 nel blocco `<script type="text/plain" id="strabordi-sprite">` di `games/chiudi-quella-valigia/index.html` |

```sh
python modelli-3d/chiudi-quella-valigia/sprite.py        # 2-3 minuti su 4 processori
python3 modelli-3d/chiudi-quella-valigia/atlante.py      # serve Pillow, non Blender
python3 modelli-3d/chiudi-quella-valigia/inserisci.py
```

`sprite.py` accetta i gruppi `bagagli`, `roba`, `cursore`, `gente`, `stanza`, `effetti`, anche filtrati (`bagagli:trolley`). Le immagini intermedie vanno in `.prove/strabordi-sprite/`: dopo ogni modifica guarda `foglio.png`. Variabili: `CAMPIONI` (40), `USCITA`, `Q_ATLANTE` (86), `Q_ALFA` (92).

Peso: 64 sprite in due pagine, circa **0,99 MB** incorporati.

## Un bagaglio sono due strati

Ogni bagaglio ha due sprite con la stessa inquadratura (60 gradi, ortografica, la stessa di `Bagagli.proietta` nel motore) e la stessa ancora, l'origine del modello:

- `bag-<nome>-fondo`: la metà di sotto aperta, coi vestiti stipati;
- `bag-<nome>-coperchio`: il coperchio col suo bordo crema.

Chiuso è uno sopra l'altro, aperto è solo il fondo. **A metà** il coperchio è ritagliato lungo la curva della cerniera: dov'è già chiusa arriva alla curva, dov'è ancora aperta rientra di una fessura che si annulla sul cursore, e lì sotto si vede il fondo. Denti, cuciture e filo scuro li disegna il gioco sulla stessa curva. Il centro del bordo dello sprite sta a 1-2 punti di canvas dalla curva del motore, con tutti e sei i bagagli e nei due orientamenti.

I **tratti gonfi** non sono sprite: il gioco deforma il coperchio con una maglia di triangoli (cerniera ferma, pancia spinta in fuori, centro fermo) e lo ridipinge solo quando il gonfiore cambia.

**In orizzontale non c'è un'inquadratura girata.** Tutti i bagagli stanno nei 360 punti di altezza con la stessa vista, solo a una scala un po' diversa (`Bagagli.POSTO.o`). Una vista girata raddoppierebbe il peso dei bagagli e farebbe divergere la curva fra i due orientamenti.

## Le altre inquadrature

- **a piombo, con luce senza verso**: quello che il gioco ruota (roba, musi del cane, cursore, anello, nodo, nuvole, adesivi). L'ombra la fa il gioco, sempre dallo stesso lato;
- **26 gradi**: famiglia in piedi, comò, lampadario, partenze; **38** la nonna seduta; **18** parete, finestra, taxi e tassista; **30** il cane che salta;
- **60 gradi**: la trapunta, come i bagagli.

## Il blocco `#strabordi-sprite`

```
{ animazioni: { nuvola: [nomi] },
  atlanti: [{ w, h, src }],
  sprite: { nome: { x, y, w, h, a?, ancoraX, ancoraY, u, punti?, misura?, fuori?, dentro? } } }
```

`a` = pagina dell'atlante (0 se manca); `ancoraX/Y` in px dell'immagine; `u` = px per unità del modello; `punti` in unità dall'ancora, x a destra e y in giù; `misura` = lati di una mattonella in unità; `fuori` e `dentro` = quanto l'oggetto sporge oltre la cerniera e quanto resta sotto, in unità.

| Sprite | Ancora | Note |
| --- | --- | --- |
| `bag-<nome>-fondo`, `bag-<nome>-coperchio` | origine del modello | `beauty`, `trolley`, `baule`, `zaino`, `contrabbasso`, `borsone` |
| `roba-<nome>` | punto sulla cerniera quando è tutta fuori | esce verso l'alto dello sprite: si ruota verso l'esterno. `calzino`, `ciabatta`, `manica`, `costume`, `anatra`, `salame`, `mutande`, `phon`, `orsetto`, `cappello`, `spazzolone`, `racchetta` |
| `cane-annusa`, `cane-abbaia` | come la roba | |
| `cane-lingua`, `cane-salta` | testa, corpo | restano dritti |
| `cursore` | punto sulla cerniera | muso verso l'alto |
| `anello` | perno | `punti.laccio` = dove si lega la corda |
| `nodo` | attacco della corda | |
| `nonna-tranquilla/seduta/mani-in-testa/saluta`, `papa-orologio/dispera/pollice`, `bambina-tranquilla/ride/copre-occhi`, `tassista-aspetta/suona` | base | |
| `finestra` | base | `punti.a` e `punti.b` = angoli del buco |
| `taxi`, `como`, `partenza-mare/montagna/matrimonio/capodanno` | base | |
| `lampadario`, `lampadario-mutande` | base | l'ancora è in basso: per farlo dondolare si ruota attorno al suo bordo alto |
| `trapunta`, `parete` | angolo in alto a sinistra | mattonelle da ripetere, con 4 px di orlo |
| `nuvola-0` … `nuvola-3` | centro | i quattro fotogrammi dello scoppio |
| `adesivo-mare/montagna/matrimonio/capodanno/aereo/ancora` | centro | |

## Ordine di disegno

Stanza (tela preparata una volta) → taxi e tassista, poi la finestra → famiglia e lampadario → roba sparsa → bagaglio → nuvola, solo nello scoppio, altrimenti cursore → laccio con anello e nodo.

Dentro il bagaglio: ombra e fondo → fessura → denti e cuciture di fuori → roba → coperchio ritagliato → denti di dentro → denti chiusi → cuciture di dentro → nonna seduta.
