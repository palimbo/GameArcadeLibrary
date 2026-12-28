# Lecca Prima che Coli: modelli 3D e sprite

I modelli low-poly di [Lecca Prima che Coli](../../games/lecca-prima-che-coli/) si fanno in Blender, usato come modulo Python (`pip install bpy`, versione 5.3), solo con Cycles su CPU. Il gioco non carica file 3D: usa gli sprite già renderizzati, che stanno dentro la sua pagina. Gocce, colature, scavi delle leccate, nastro della lingua, macchie sulla mano, brina sugli occhiali del sole e anellino sono disegnati dal gioco.

| File | Cosa fa |
| --- | --- |
| `costruisci.py` | Costruisce i modelli, li esporta in `.glb` e fa `modelli.png` e `scena.png` |
| `sprite.py` | Li renderizza su sfondo trasparente con ancore e punti, fa i giri di cialda e palline e i quattro posti interi nei due orientamenti |
| `atlante.py` | Impacchetta in pagine WebP da al più 2048 × 2048 px, misura le rampe dei gusti e i colori della lingua, abbassa il contrasto dei fondali, scrive `sprite.json` e il foglio di controllo |
| `inserisci.py` | Mette tutto in base64 nel blocco `<script type="text/plain" id="leccacono-sprite">` di `games/lecca-prima-che-coli/index.html` |

```sh
python modelli-3d/lecca-prima-che-coli/sprite.py        # i gruppi si possono lanciare insieme
python3 modelli-3d/lecca-prima-che-coli/atlante.py      # serve Pillow, non Blender
python3 modelli-3d/lecca-prima-che-coli/inserisci.py    # avvisa sopra 1,3 MB
```

`sprite.py` accetta i gruppi `cono`, `palline`, `tinte`, `pezzetti`, `mano`, `lingua`, `ottavio`, `bestie`, `sole`, `segnali`, `posti`, anche filtrati (`posti:festa-o`). Le immagini intermedie vanno in `.prove/leccacono-sprite/`: dopo ogni modifica guarda `foglio.png`. Variabili: `CAMPIONI` (40), `USCITA`, `GREZZI`, `Q_ATLANTE` (88), `Q_ALFA` (88), `Q_POSTI` (88).

Peso: 110 sprite in undici pagine, circa **1,26 MB** incorporati.

## L'inquadratura

Ortografica, inclinata di 8 gradi, 1 unità del modello = 100 punti del canvas. L'origine del cono è il **centro dell'orlo**, la stessa di `Motore.posto(j, u)`: l'orlo ha raggio 62, la mano comincia 131 punti sotto con raggio 35. La luce viene sempre da destra in alto, anche quando il cono gira o il sole passa a sinistra (Luna park).

## Come gira il cono

Cialda e corpo delle palline si ripetono ogni 45 gradi, cioè ogni spicchio. Sedici fotogrammi da 2,8 gradi coprono uno spicchio e quindi tutto il giro; il gioco fonde i due vicini. Il corpo delle palline è neutro: uno liscio per cinque gusti e uno ruvido per la granita. Il gioco lo colora con la rampa del gusto (`rampe`: 17 tinte dalla luce 0 alla 255, misurate sui render colorati `tinta-*`). Scaglie, semini e cristalli non si ripetono: sono piccoli sprite `pezzo-*` che il gioco mette sulla superficie in tre dimensioni.

## Il blocco `#leccacono-sprite`

```
{ pezzi, rampe: { gusto: [17 colori] }, lingua: { mezza, colori: [12] },
  atlanti: [{ w, h, src }],
  sprite: { nome: { x, y, w, h, a?, ancoraX, ancoraY, u, punti? } } }
```

`a` = pagina (0 se manca); le prime `pezzi` pagine hanno la trasparenza, le altre sono un posto ciascuna: si decodifica solo quella che serve. `ancoraX/Y` in px dell'immagine; `u` = px per punto del canvas; `punti` in punti dall'ancora.

| Sprite | Ancora | Note |
| --- | --- | --- |
| `cono-00…15` | centro dell'orlo | `cono-NN` = giro di NN/16 di spicchio verso destra; tagliati sotto, dove copre la mano |
| `cono-morso` | centro dell'orlo | intero |
| `liscia-00…15`, `ruvida-00…15` | centro della base | neutri, da tingere |
| `pezzo-<gusto>-N` | centro | visti di faccia |
| `mano`, `mano-appiccicosa` | centro dell'orlo | già bucate dal cono: si disegnano **sopra** la cialda |
| `lingua-dritta/arricciata/gonfia` | attacco del nastro | sfumate in basso; `lingua.mezza` = mezza larghezza in punti |
| `ottavio-<posa>-dx/sx` | centro della base | `dx` = guarda a destra; `punti.bocca`, `punti.testa` |
| `cappello-dx/sx` | come `ottavio-pallina-in-testa` | neutro: la pallina caduta, del suo gusto |
| `vespa-1/2`, `gabbiano-appostato/volo/cono`, `gelataio-normale/applauso` | pancia, piedi o corpo, base | `punti.becco` |
| `sole-*`, `faro-*` (`rosa`, `freddo`, `congelato`) | centro | `punti.sx/dx` = centro delle lenti |
| `nuvola-1/2`, `stellina`, `scaglia`, `ombrellino`, `ciliegia`, `cialdina` | centro o base | |
| `spiaccicata`, `schizzo-1/2/3` | centro | neutri, da tingere |
| `posto-<lungomare/lunapark/rifugio/festa>-<v/o>` | angolo del canvas | 10 punti di scorta per lato, per lo scossone |

I posti sono **un'immagine sola** ciascuno, senza giunte. `atlante.py` stampa il contrasto (luminosità L fra il 2 e il 98 per cento dei pixel): sta sotto 28 su 100 ovunque, e alla festa viene compresso apposta perché lampadine e ringhiera non coprano le gocce.
