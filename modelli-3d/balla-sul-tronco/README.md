# Balla sul Tronco: modelli 3D e sprite

I modelli low-poly di [Balla sul Tronco](../../games/balla-sul-tronco/) si fanno in Blender, usato come modulo Python (`pip install bpy`, versione 5.3), solo con Cycles su CPU. Il gioco non carica file 3D: usa gli sprite già renderizzati, che stanno dentro la sua pagina. Cielo, acqua, onde, schiuma, ombre, gocce, cerchi, stelline, trattini di movimento e numeri li disegna il canvas.

| File | Cosa fa |
| --- | --- |
| `costruisci.py` | Costruisce i modelli, li esporta in `.glb` e fa `modelli.png` e `scena.png` |
| `sprite.py` | Li renderizza su sfondo trasparente con ancore e punti, e srotola la corteccia del tronco |
| `atlante.py` | Impacchetta in pagine WebP da al più 2048 × 2048 px, misura il contrasto e scrive `sprite.json` e il foglio di controllo |
| `inserisci.py` | Mette tutto in base64 nel blocco `<script type="text/plain" id="ballatronco-sprite">` di `games/balla-sul-tronco/index.html` |

```sh
python modelli-3d/balla-sul-tronco/sprite.py        # i gruppi si possono lanciare insieme
python3 modelli-3d/balla-sul-tronco/atlante.py      # serve Pillow, non Blender
python3 modelli-3d/balla-sul-tronco/inserisci.py    # avvisa sopra 1,4 MB
```

`sprite.py` accetta i gruppi `berengario`, `avversari`, `tronco`, `oggetti`, `rive`, anche filtrati (`avversari:orsa`). Le immagini intermedie vanno in `.prove/tronco-sprite/`: dopo ogni modifica guarda `foglio.png`. Variabili: `CAMPIONI` (40), `FILI` (processori per lancio), `PX` (2,4 px per punto dei personaggi), `USCITA`, `GREZZI`, `Q_ATLANTE`, `Q_ALFA`, `Q_FONDI`. Ognuno scrive il suo `meta-*.json`: se cambi un nome, cancella prima i grezzi vecchi.

## L'inquadratura

Ortografica, dall'alto di 40 gradi, come in `scena.png`; rive e pubblico a 14 gradi, cartelli e medaglia a 18. I «punti» sono quelli del canvas verticale (360 × 640); in orizzontale tronco e personaggi si ingrandiscono di 1,36.

| Cosa | Punti per unità del modello |
| --- | --- |
| Tronco, freccia, ghiaccio, spruzzi, papera, boe, scaglie | 73,2 |
| Personaggi e bottoni | 65,1 (73,2 × 0,89) |
| Rive e pubblico (larghi 650 punti) | 62,5 |
| Barchetta e pontile | 61,5 |

## Le pose

Quelle di `costruisci.py`, ritoccate in `sprite.py` perché si leggano a misura di telefono:

- **mano di fuori in aria = saluta**, e nient'altro. Chi sta per spingere indica col braccio di **dentro**, verso la freccia sul tronco, con le ginocchia piegate; nel mulinello le braccia sono larghe;
- chi pende **verso di noi** è schiacciato e basso, chi pende **verso il fondo** è lungo, con le punte dei piedi alzate;
- in più ci sono `saluta-noi`, `saluta-fondo` (saluta già storto), `saluta-molto-fondo` (saluta ancora, ma con un piede per aria e gli occhi sbarrati) e `mulinello-fondo` (`mulinello` da solo è verso di noi).

## Il tronco non ha fotogrammi

`corteccia-srotolata-grosso` e `-sottile` sono 120 gradi di superficie, poi il disegno si ripete. L'angolo cresce verso l'alto dell'immagine. Il canvas la riavvolge a strisce orizzontali (22 bastano) all'angolo che vuole, così il giro è continuo a ogni velocità; il chiaroscuro è una sfumatura fissa sopra. Le file di corteccia sono larghe 20 gradi e il tronco fa al più 240 gradi al secondo: l'effetto ruota al contrario comparirebbe solo sotto i 24 fotogrammi al secondo. `assi` sono i rettangoli `[x, y, w, h]` (in px della striscia; `y` può uscire e va ripreso dall'altro capo) delle assi di corteccia da staccare una alla volta per scoprire il legno chiaro.

## Il blocco `#ballatronco-sprite`

```
{ atlanti: [{ w, h, src }],
  sprite: { nome: { x, y, w, h, a?, ancoraX, ancoraY, u, punti?, bottoni?, lean?, fasce?, gradi?, assi? } } }
```

`a` = pagina (0 se manca). `ancoraX/Y` in px dell'immagine; `u` = px per punto; `punti` in punti dall'ancora; `lean` = gradi di inclinazione già nella posa.

| Sprite | Ancora | Note |
| --- | --- | --- |
| `berengario-<passo-a/passo-b/pende-noi/molto-noi/pende-fondo/molto-fondo/tuffo/trionfo>` | punto del tronco sotto i piedi | mutandoni rossi; `punti.testa`, `vita`, `manoS`, `manoD`; `bottoni`: tre `[x, y, schiacciamento]` dal basso |
| lo stesso più `-righe`, `-stelle`, `-dorati` | la stessa | **solo la differenza** dai rossi: si disegna sopra |
| `bottone-acceso`, `bottone-spento` | centro | |
| `<castoro/gemelli/orsa/fornaia/postino/nonna>-<guarda-piedi/saluta/saluta-noi/saluta-fondo/saluta-molto-fondo/spinge-fondo/spinge-noi/pende-noi/pende-fondo/mulinello/mulinello-fondo/tuffo>` | piedi | `punti` come sopra; `manoD` è quella che saluta |
| `corteccia-srotolata-grosso/-sottile` | in alto, al centro | opache, stessa scala |
| `punta-sx`, `punta-dx` | fine della corteccia, a pelo d'acqua | tagliate al pelo dell'acqua; si scalano col raggio |
| `freccia-su`, `freccia-giu` | asse del tronco | l'unico bianco pieno con gli spruzzi |
| `ghiaccio` | centro | lastra srotolata, 47 gradi per parte, da avvolgere sul tronco |
| `spruzzo-0/1/2`, `scaglia-0/1/2` | centro alla base | |
| `papera-curiosa/-spaventata`, `boa-tonda/-alta`, `barchetta-attesa/-gong`, `pontile` | pelo dell'acqua | già tagliati al pelo; `barchetta` ha `punti.gong`, `pontile` ha `punti.posto` e `punti.cartello` |
| `cartello-<avversario>`, `medaglia` | base del palo; centro | |
| `riva-<sagra/segheria/ghiaccio/lanterne>` | centro della riva a pelo d'acqua | strati lontano e medio insieme: il cielo lo mette il canvas |
| `sponda-<acqua>`, `pubblico-<fermo/su>` (`-notte`) | la stessa | ordine: riva, pubblico, sponda |
