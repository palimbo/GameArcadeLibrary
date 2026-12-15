# I personaggi di Approdo su Vesper, in Blender

L'astronauta, i cinque nemici (sciamino, corazzato, sputa-acido, nido, volante), la Madre dello Sciame, gli oggetti (navetta intera e precipitata, drone minatore, faro, pilone, i quattro pezzi della navetta, cassa, porta, iscrizione, pedana e braciere delle rovine) e la scenografia (rocce, cristalli, piante, funghi giganti, punte di ghiaccio, colonne, mura, portale e alberi delle rovine) di [Approdo su Vesper](../../games/approdo-su-vesper/) sono modellati con Blender, usato come modulo Python (`pip install bpy`, versione 5.3), senza finestre e senza plugin. I modelli finiscono dentro la pagina del gioco: nessun file esterno.

## Come sono fatti

- **Forma.** Ogni personaggio è costruito con lo script: tubi organici col modificatore Skin (tuta, zampe, ali), ellissoidi con un po' di rilievo (corazze, sacche), scatole smussate (zaino, blaster, scudi). Un tetto di triangoli per modello (`target`) riduce i pezzi grandi con Decimate; gli anelli sottili restano interi, già leggeri.
- **Scheletro.** Le ossa sono le articolazioni che il gioco già anima (anche, ginocchia, spalle, gomiti, testa, zampe, ali): `ossa.json` contiene la loro posa di riposo, presa dal codice del gioco. Ogni vertice segue uno o due ossi, con pesi sfumati vicino ai giunti (l'astronauta piega davvero ginocchia e gomiti). Le animazioni restano quelle del gioco: camminata, corsa, mira, rinculo, colpo, scatto e morte.
- **Colore e luce.** Colori piatti per materiale, con l'emissione per occhi e luci; l'occlusione ambientale è calcolata in Blender e salvata in ogni vertice.
- **Oggetti e scenografia.** Non hanno scheletro: sono pezzi unici che il gioco mette nei suoi buffer con `MB.model()`, ruotati, scalati e allungati (fusti di colonne e funghi, punte di ghiaccio). Le parti **bianche** prendono un colore scelto dal gioco (la roccia della zona, il cappello di un fungo, il verde di una felce) e quelle **magenta** un secondo colore (gli strati scuri delle rocce, le lamelle dei funghi). La scenografia è ripetuta centinaia di volte, quindi ogni pezzo è leggero (da 40 a 800 triangoli).
- **Pezzi a parte.** Visiera (lucida), lampada del casco, blaster, punto debole del corazzato, sacche e nucleo della Madre sono pezzi separati, perché il gioco li colora o li fa brillare da soli.

## Come si rigenerano

Dalla cartella principale del repository:

```sh
pip install bpy                        # una volta sola
python3 tools/vesper-modelli/astronauta.py
for c in swarm armor spit nest fly boss; do python3 tools/vesper-modelli/creature.py $c; done
python3 tools/vesper-modelli/oggetti.py
python3 tools/vesper-modelli/scenario.py
node tools/vesper-modelli/impacchetta.mjs astro visor lamp gun swarm armor weak spit nest fly boss bsac bcore \
  ship shipK drone beacon pylon piece0 piece1 piece2 piece3 crate door tablet pedestal brazier \
  rock0 rock1 rock2 rock3 crys0 crys1 tube shroomS shroomC mush fern bulb stal colB colS colT colX wall block gate tree
python3 tools/vesper-modelli/inserisci.py
```

I file intermedi vanno in `.prove/vesper-modelli/` (fuori dal repository). Con `preview` dopo il nome (`astronauta.py preview`, `creature.py swarm preview`, `oggetti.py ship preview`, `scenario.py tree preview`) si ottengono invece le anteprime renderizzate con Cycles nella stessa cartella. `inserisci.py` sostituisce il blocco `<script type="text/plain" id="vesper-modelli">` nella pagina del gioco.

| File | A cosa serve |
| --- | --- |
| `vlib.py` | piccola libreria: primitive, Skin, tubi leggeri lungo una curva, materiali, riduzione dei poligoni, pesi delle ossa, occlusione ambientale, esportazione e anteprime |
| `astronauta.py` | l'astronauta (tuta con pieghe a ginocchia e gomiti, guanti, tubi, cintura, computer da polso), la visiera, la lampada e il blaster; con `closeup <nome>` fa i primi piani renderizzati |
| `creature.py` | i nemici e la Madre dello Sciame (addome a segmenti, torace corazzato con la bocca del nucleo, sei occhi, mandibole seghettate, antenne, ali ripiegate, zampe con spine; a parte punto debole, sacche e nucleo); con `boss preview closeup <nome>` fa i primi piani della Madre e con `armor preview closeup <nome>` quelli del corazzato (piastre embricate come un onisco, scudo frontale curvo con crepe luminose, corna ricurve, gobba di carne con vene intorno al punto debole) |
| `oggetti.py` | navetta (intera e precipitata), drone, faro, pilone, i quattro pezzi della navetta, cassa e oggetti delle rovine |
| `scenario.py` | rocce, cristalli, piante, funghi, punte di ghiaccio, colonne, mura, portale e alberi |
| `ossa.json` | la posa di riposo delle ossa di ogni personaggio |
| `impacchetta.mjs` | comprime i modelli in base64 (posizioni a 16 bit, normali a 8 bit, tavolozza di colori) |
| `inserisci.py` | mette i modelli compressi nella pagina del gioco |

Licenza: i modelli sono originali e fanno parte della raccolta, alle sue stesse condizioni (vedi [LICENSE](../../LICENSE)). Blender è software libero (GPL): la licenza riguarda il programma, non i modelli che si creano con esso.
