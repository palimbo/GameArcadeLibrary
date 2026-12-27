# Il Gatto in Grembo: modelli 3D e sprite

I modelli low-poly di [Il Gatto in Grembo](../../games/il-gatto-in-grembo/) si fanno in Blender, usato come modulo Python (`pip install bpy`, versione 5.3), solo con Cycles su CPU. Il gioco non carica file 3D: usa gli sprite già renderizzati, che stanno dentro la sua pagina. Manica, cerchi del rumore, ombre larghe degli ostacoli, filo del telefono, orme del topo e saetta sono disegnati dal gioco.

| File | Cosa fa |
| --- | --- |
| `costruisci.py` | Costruisce i modelli, li esporta in `.glb` e fa `modelli.png` e `scena.png` |
| `sprite.py` | Li renderizza su sfondo trasparente, con ancore, punti e ombre a parte, e rende le quattro stanze intere nei due orientamenti |
| `atlante.py` | Impacchetta in pagine WebP da al più 2048 × 2048 px, smorza i mobili, scalda Budino, scrive `sprite.json` e il foglio di controllo |
| `inserisci.py` | Mette tutto in base64 nel blocco `<script type="text/plain" id="gattogrembo-sprite">` di `games/il-gatto-in-grembo/index.html` |

```sh
python modelli-3d/il-gatto-in-grembo/sprite.py        # le stanze sono la parte lenta: mezzo minuto l'una
python3 modelli-3d/il-gatto-in-grembo/atlante.py      # serve Pillow, non Blender
python3 modelli-3d/il-gatto-in-grembo/inserisci.py    # avvisa sopra 1,3 MB
```

`sprite.py` accetta i gruppi `budino`, `poltrona`, `mano`, `oggetti`, `ostacoli`, `mobili`, `stanze`, anche filtrati (`stanze:baita-o`) e lanciati insieme. Le immagini intermedie vanno in `.prove/gattogrembo-sprite/`: dopo ogni modifica guarda `foglio.png`. Variabili: `CAMPIONI` (32), `USCITA`, `GREZZI`, `Q_ATLANTE` (91), `Q_ALFA` (90), `Q_STANZE` (93).

Peso: 105 sprite in nove pagine, circa **1,17 MB** incorporati.

## L'inquadratura

Ortografica, 55 gradi dall'alto, 1 unità del modello = 70 punti del canvas. Pavimenti e mobili hanno la pianta allungata di 1/sen 55: un punto della stanza cade esattamente dove dice il motore e i cerchi restano cerchi; un'altezza `z` sale di `0,574 z`. La luce viene da sinistra. Mano e topo sono visti quasi a piombo (78 gradi) e l'orecchio di faccia, perché si girano sul canvas.

La stanza del motore misura 300 di traverso (`a`) × 380 in profondità (`p`). In verticale (360×640) il punto sta in (30 + a, 452 − p), in orizzontale (640×360) in (172 + p, 52 + a). In orizzontale la stanza è girata di 90 gradi: per questo `poltrona`, `braccio`, `divanetto` e `tavolo-te` hanno le versioni `-v` e `-o`. Budino è lo stesso, col muso sempre verso chi guarda.

## Il blocco `#gattogrembo-sprite`

```
{ animazioni, atlanti: [{ w, h, src }],
  sprite: { nome: { x, y, w, h, a?, ancoraX, ancoraY, u, punti? } } }
```

`a` = pagina dell'atlante (0 se manca; 1-8 = le stanze, una per orientamento: si decodifica solo quella che serve); `ancoraX/Y` in px dell'immagine; `u` = px per punto del canvas; `punti` in punti dall'ancora.

| Sprite | Ancora | Note |
| --- | --- | --- |
| `corpo-dorme`, `corpo-sogna-1…4` | origine del gatto | senza testa; nel sogno le zampe corrono |
| `testa-chiusi/fessura/mezzi/tondi/sogna` | origine del gatto | i gradi del risveglio; `punti.orecchio`, `punti.muso` |
| `orecchio`, `orecchio-dritto` | attaccatura | va fra corpo e testa; il secondo è grande il doppio e ha l'orlo chiaro |
| `sveglio`, `zampata-1/2`, `beato`, `offeso` | origine del gatto | interi, orecchi compresi; `beato` ha già la coperta |
| `poltrona-v/o` | la spalla di gomma: a 215, p 0 | con la persona; `punti.grembo` = origine del gatto, `punti.spalla` = braccio sinistro |
| `braccio-v/o-1/2` | spalla sinistra | 1 = sul bracciolo, 2 = accarezza: si fa oscillare attorno all'ancora |
| `poltrona-vuota` | base | `punti.seduta`: ci va `offeso` |
| `mano-aperta/stringe/silenzio` | centro del palmo | dita in su; `punti.polso` = dove finisce la manica |
| `tazza`, `bollitore`, `bollitore-fischia`, `telecomando`, `telefono`, `biscotti`, `occhiali`, `gomitolo`, `libro`, `ombrello`, `ciotola`, `lettera`, `coperta` | centro della base | filo di luce ambra: sono le faccende |
| `vaso`, `libri`, `pianta`, `campanello`, `giradischi`, `pentole` e `-caduto` | centro della base | contorno scuro |
| `topo-1/2` | centro del corpo | muso in su |
| `divanetto-v/o`, `tavolo-te-v/o`, `pouf`, `attaccapanni` | centro della base | con gli ingombri del motore |
| `tavolino`, `lampada` | centro della base | `punti.piano`, `punti.luce` |
| `ombra-<nome>` | come lo sprite | a bassa risoluzione, da disegnare sotto |
| `stanza-<salotto/cucina/veranda/baita>-<v/o>` | angolo del canvas | 14 punti di scorta per lato, per lo scossone |

Le stanze sono **un'immagine sola** ciascuna, senza giunte: pavimento, muro di fondo e mobili bassi lungo il muro. In orizzontale la fascia destra (oltre x 566) è vuota, per la lista e i pulsanti.
