# Tieni l'Ombrello!: modelli 3D e sprite

I modelli low-poly di [Tieni l'Ombrello!](../../games/tieni-l-ombrello/) si fanno in Blender, usato come modulo Python (`pip install bpy`, versione 5.3), solo con Cycles su CPU. Il gioco non carica file 3D: usa gli sprite già renderizzati, che stanno dentro la sua pagina. Cielo, case lontane, aria calda, vento, scie, anello, stelline, piume, petali, schizzi, frutta, lancette dell'orologio, corda del cesto e numeri li disegna il modulo `Scena` della pagina.

| File | Cosa fa |
| --- | --- |
| `costruisci.py` | Costruisce i modelli, li esporta in `.glb` e fa `modelli.png` e `scena.png` |
| `sprite.py` | Li renderizza su sfondo trasparente con ancore e punti, e fa i moduli opachi delle facciate |
| `atlante.py` | Impacchetta in pagine WebP da al più 2048 × 2048 px, misura il contrasto delle facciate e scrive `sprite.json` e il foglio di controllo |
| `inserisci.py` | Mette tutto in base64 nel blocco `<script type="text/plain" id="tieniombr-sprite">` di `games/tieni-l-ombrello/index.html` |

```sh
python modelli-3d/tieni-l-ombrello/sprite.py        # i gruppi si possono lanciare insieme
python3 modelli-3d/tieni-l-ombrello/atlante.py      # serve Pillow, non Blender
python3 modelli-3d/tieni-l-ombrello/inserisci.py    # avvisa sopra 1,3 MB
```

`sprite.py` accetta i gruppi `ermengarda`, `ombrelli`, `ostacoli`, `vicini`, `piazza`, `facciate`, anche filtrati (`ombrelli:pizzo`). Le immagini intermedie vanno in `.prove/ombrello-sprite/`: dopo ogni modifica guarda `foglio.png`. Variabili: `CAMPIONI` (40), `FILI` (processori per lancio), `USCITA`, `GREZZI`, `Q_ATLANTE` (88), `Q_ALFA` (80), `Q_FONDI` (82). `atlante.py` segnala `selciato` come sprite che tocca il bordo: è voluto, perché si affianca a sé stesso.

## L'inquadratura

Sempre ortografica e di fronte: camera 4 gradi sopra l'orizzonte per i pezzi, dritta per facciate e finestre. I «punti» sono quelli del mondo del gioco: facciata larga 360, piano alto 108.

| Cosa | Punti per unità del modello |
| --- | --- |
| Ermengarda, ombrelli, ostacoli, piazza | 76,5 |
| Facciate, finestre, vicini, selciato, terrazzo | 90 |
| Cose da prendere | 96 |
| Lancetta (150 punti dal perno alla punta) | 150 / 2,2 |

I contorni degli ostacoli nel motore sono misurati sui modelli a 76,5: se cambia la scala o un modello, vanno rimisurati. I muri sono schiacciati in profondità, così le ombre restano corte e chiare; ogni piano è renderizzato fra due piani di solo muro, quindi può stare accanto a qualunque altro.

## Il blocco `#tieniombr-sprite`

```
{ pezzi, perno, atlanti: [{ w, h, src }],
  sprite: { nome: { x, y, w, h, a?, ancoraX, ancoraY, u, punti?, gradi?, spezzata?, conCappello? } } }
```

`a` = pagina (0 se manca). Le prime `pezzi` pagine hanno la trasparenza; le altre sono i muri, una per quartiere: si decodificano solo quelle della partita. `ancoraX/Y` in px dell'immagine; `u` = px per punto; `punti` in punti dall'ancora; `gradi` = angoli già presenti nella posa. `perno` è la distanza verticale fra il centro del corpo nel motore e l'ancora del corpo.

| Sprite | Ancora | Note |
| --- | --- | --- |
| `corpo-<plana/sporta/sporta-sx/picchiata/tulipano/capitombolo/atterrata/fontana>` | vita | `punti.mano`, `borsa`, `cappello`, `testa`, `ancaS`, `ancaD`; `spezzata` = senza gambe, `conCappello` = cappello già in testa |
| `gambaS-` e `gambaD-<plana/sporta/sporta-sx/picchiata/tulipano>` | anca | da far scalciare |
| `cappello`, `cappello-vento`, `borsetta` | attacco | |
| `ombrello-<magenta/arancia/coccinella/pizzo>-<chiuso/quarto/mezzo/trequarti/aperto/ribalta/tulipano>` | impugnatura | `punti.cima` |
| `ombrello-arancio`, `ombrello-rosso` | impugnatura | uguali per tutte le fantasie, con doppio bordo e forma più gonfia |
| `filo-<lenzuolo/calzini/mutandoni>`, con `-piega` | quella del motore | la piega è verso destra: per la sinistra si specchia |
| `vaso-piccolo/-grande`, `piccioni`, `posatoio`, `camino`, `tenda` | quella del motore | `camino` ha `punti.bocca` |
| `lancetta`, `quadrante` | perno | lancetta in alto a 0 gradi |
| `piccione-volo-0/1`, `brioche`, `giornale`, `lettera`, `geranio` | centro | |
| `finestra-<quartiere>`, `vicino-<bigodini/barbiere/bambino/violinista>-<offre/esulta>` | davanzale | la stessa per i due; `punti.mano` |
| `muro-<balconi/panni/tetti/torre>-<finestra/balcone/liscio/nudo>` | angolo in alto a sinistra | opachi, 360 × 108 punti; `nudo` sta dietro a vicini, quadranti e terrazzo |
| `selciato`, `panchina`, `sagramoro-<aspetta/applaude/si-ripara>`, `fontana`, `fontana-davanti`, `orologio`, `terrazzo` | base | `orologio` è senza lancette, `punti.quadrante` |
| `bancarella`, `tendone`, `tendone-sfondato`, `cesto` | base; per i tendoni, l'attacco | `bancarella` ha `punti.tendone`; `cesto` ha `punti.corda`, `orlo`, `fondo` |
| `paese` | base | profilo dei tetti lontani |
