# L'Idrante Imbizzarrito: modelli 3D e sprite

I modelli low-poly di [L'Idrante Imbizzarrito](../../games/idrante-imbizzarrito/) si fanno in Blender, usato come modulo Python (`pip install bpy`, versione 5.3), solo con Cycles su CPU. Il gioco non carica file 3D: usa gli sprite già renderizzati, che stanno dentro la sua pagina. Tubo, tacche, getto, spruzzi, fumo, selciato bagnato, tempo sui fumetti, pupille e sopracciglia della bocca sono disegnati dal gioco.

| File | Cosa fa |
| --- | --- |
| `costruisci.py` | Costruisce i modelli, li esporta in `.glb` e fa `modelli.png` e `scena.png` |
| `sprite.py` | Li renderizza su sfondo trasparente con ancore, punti e ombre a terra, e fa le quattro piazze intere nei due orientamenti |
| `atlante.py` | Impacchetta in pagine WebP da al più 2048 × 2048 px, tinge le ombre di prugna, misura (e se serve abbassa) il contrasto del selciato, scrive `sprite.json` e il foglio di controllo |
| `inserisci.py` | Mette tutto in base64 nel blocco `<script type="text/plain" id="imbizzarrito-sprite">` di `games/idrante-imbizzarrito/index.html` |

```sh
python modelli-3d/idrante-imbizzarrito/sprite.py        # i gruppi si possono lanciare insieme
python3 modelli-3d/idrante-imbizzarrito/atlante.py      # serve Pillow, non Blender
python3 modelli-3d/idrante-imbizzarrito/inserisci.py    # avvisa sopra 1,3 MB
```

`sprite.py` accetta i gruppi `griglia`, `fontana`, `giostrina`, `campo`, `gente`, `gatto`, `tubo`, `segni`, `piazze`, anche filtrati (`piazze:falo-o`). Le immagini intermedie vanno in `.prove/idrante-sprite/`: dopo ogni modifica guarda `foglio.png`. Variabili: `CAMPIONI` (40), `FILI` (processori per lancio), `USCITA`, `GREZZI`, `Q_ATLANTE` (85), `Q_ALFA` (80), `Q_PIAZZE` (83).

## L'inquadratura

Ortografica, 50 gradi sopra l'orizzonte. Ogni modello ha la sua misura in punti per unità, scelta perché riempia la sagoma con cui il gioco decide se è bagnato (`Piazza.FORME`). L'ancora è il punto a terra più vicino a chi guarda: è la linea «piede» del gioco, che decide anche l'ordine di disegno. In orizzontale gli stessi sprite si disegnano a scala 0,92.

Bocche e guantoni sono visti di faccia, con l'asse del tubo in su e una luce simmetrica: il canvas li gira a qualunque angolo senza scatti. I contorni si aggiungono dopo aver girato il modello, perché quello bianco vale per una camera sola.

Rispetto ai modelli: i tendoni hanno le gambe più lunghe (il telo sta fra 36 e 76 punti dai piedi), il tettuccio della giostrina è un filo più alto, i tre cavallini sono uguali (così bastano 120 gradi di giro), il selciato è più grande e più tranquillo, e in verticale i pompieri mangiano su una terrazza che non sta nei modelli.

## Il blocco `#imbizzarrito-sprite`

```
{ pezzi, atlanti: [{ w, h, src }],
  sprite: { nome: { x, y, w, h, a?, ancoraX, ancoraY, u, punti? } } }
```

`a` = pagina (0 se manca); le prime `pezzi` pagine hanno la trasparenza, le altre sono una piazza ciascuna: si decodifica solo quella che serve. `ancoraX/Y` in px dell'immagine; `u` = px per punto del canvas; `punti` in punti dall'ancora (nelle piazze: coordinate del canvas).

| Sprite | Ancora | Note |
| --- | --- | --- |
| `griglia-fuma/fuoco/spenta`, `fiamme-0…2` | piedi davanti | senza fumo né vapore; le fiamme hanno la stessa ancora |
| `aiuola-secca/fiorita` | bordo davanti | |
| `fontana`, `acqua-1…5`, `zampillo` | bordo davanti | pelo dell'acqua a cinque altezze, già bucato da vasca e coppa |
| `giostrina-00…11`, `tettuccio-0…5` | bordo davanti | un fotogramma ogni 10 gradi; il tettuccio si ripete ogni 6 |
| `tendone-vermiglio/vite/senape` | gambe davanti | |
| `falo-0/1`, `falo-spento` | sassi davanti | contorno bianco da accesi |
| `contessa-dx/sx/voltata/zuppa` | orlo davanti | parrucca compresa, tranne da zuppa; `punti.testa` |
| `gelataio-dx/sx`, `gelataio-voltato-…`, `gelataio-zuppo-…` | piedi davanti | `dx` = va a destra |
| `sposi`, `sposi-voltati`, `sposi-zuppi` | orlo davanti | |
| `parrucca` | centro | senza contorno bianco, per il volo e la statua |
| `parroco-agitato/benedicente`, `sindaco-applaude/chiude`, `tavolata-<portata>` | piedi davanti | |
| `gatto-aggrappato` / `gatto-seduto`, `gatto-scrolla` | centro / base | |
| `bocca-<ottone/cobra/papera/drago/trombone>-<dispettosa/domata>` | attacco al tubo | `punti.punta`, `punti.sx/dx` = occhi; senza pupille né sopracciglia |
| `guanto-<stretti/scivolano>-sx/dx` | asse del tubo | già bucati dal tubo largo 18 punti |
| `idrante-0/1/2` | base | normale, a metà, gonfio |
| `fumetto-<richiesta>`, `sbuffo` | punta, centro | lo sbuffo è neutro: il gioco lo tinge da bianco a nero |
| `piazza-<sagra/mercato/matrimonio/falo>-<v/o>` | angolo del canvas | 10 punti di scorta per lato; `punti.testa/oca/mestolo` = dove si posano le parrucche, `tavolata` = piedi della tavola |

Le piazze sono **un'immagine sola** ciascuna, senza giunte: case, campanile, statua e arredi sono già dentro.
