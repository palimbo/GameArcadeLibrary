# I personaggi di Approdo su Vesper, in Blender

L'astronauta, i cinque nemici (sciamino, corazzato, sputa-acido, nido, volante), la Madre dello Sciame, gli oggetti (navetta intera e precipitata, drone minatore, faro, pilone, i quattro pezzi della navetta, cassa, porta, iscrizione, pedana, braciere e portale a tre anelli delle rovine) e la scenografia (rocce, cristalli, piante, funghi giganti, punte di ghiaccio, colonne, mura, portale e alberi delle rovine) di [Approdo su Vesper](../../games/approdo-su-vesper/) sono modellati con Blender, usato come modulo Python (`pip install bpy`, versione 5.3), senza finestre e senza plugin. I modelli finiscono dentro la pagina del gioco: nessun file esterno.

## Come sono fatti

- **Forma.** Ogni personaggio è costruito con lo script: tubi organici col modificatore Skin (tuta, zampe, ali), ellissoidi con un po' di rilievo (corazze, sacche), scatole smussate (zaino, blaster, scudi). Un tetto di triangoli per modello (`target`) riduce i pezzi grandi con Decimate; gli anelli sottili restano interi, già leggeri.
- **Scheletro.** Le ossa sono le articolazioni che il gioco già anima (anche, ginocchia, spalle, gomiti, testa, zampe, ali): `ossa.json` contiene la loro posa di riposo, presa dal codice del gioco. Ogni vertice segue uno o due ossi, con pesi sfumati vicino ai giunti (l'astronauta piega davvero ginocchia e gomiti). Le animazioni sono fatte in Blender sullo stesso scheletro (vedi sotto).
- **Colore e luce.** Colori piatti per materiale, con l'emissione per occhi e luci; l'occlusione ambientale è calcolata in Blender e salvata in ogni vertice.
- **Oggetti e scenografia.** Non hanno scheletro: sono pezzi unici che il gioco mette nei suoi buffer con `MB.model()`, ruotati, scalati e allungati (fusti di colonne e funghi, punte di ghiaccio). Le parti **bianche** prendono un colore scelto dal gioco (la roccia della zona, il cappello di un fungo, il verde di una felce) e quelle **magenta** un secondo colore (gli strati scuri delle rocce, le lamelle dei funghi). La scenografia è ripetuta centinaia di volte, quindi ogni pezzo è leggero (da 40 a 800 triangoli).
- **Animazioni.** `animazioni.py` costruisce in Blender un'armatura per ogni personaggio, con le stesse articolazioni del gioco, e anima le clip con i fotogrammi chiave: per l'astronauta riposo, camminata, corsa, scatto, salto, volo, atterraggio, colpo e morte; per le creature le andature a treppiede, l'affondo dello sciamino, la carica e lo stordimento del corazzato, lo sputo, il battito d'ali e la picchiata del volante, la camminata, la carica e il ruggito della Madre. Ogni clip è campionata fotogramma per fotogramma in canali (un angolo o un sollevamento per osso). Il gioco le riproduce e le fonde (riposo, camminata e corsa secondo la velocità; salto, atterraggio, scatto, colpo e morte sopra; un breve passaggio quando una creatura cambia mossa) e aggiunge a mano solo quello che dipende dal momento: la mira, il rinculo, il gonfiarsi prima di un attacco, l'impennata della Madre.
- **Pezzi a parte.** Visiera (lucida), lampada del casco, blaster, punto debole del corazzato, sacche e nucleo della Madre sono pezzi separati, perché il gioco li colora o li fa brillare da soli.

## Come si rigenerano

Dalla cartella principale del repository:

```sh
pip install bpy                        # una volta sola
python3 tools/vesper-modelli/astronauta.py
for c in swarm armor spit nest fly boss; do python3 tools/vesper-modelli/creature.py $c; done
python3 tools/vesper-modelli/oggetti.py
python3 tools/vesper-modelli/scenario.py
python3 tools/vesper-modelli/base.py
python3 tools/vesper-modelli/animali.py grazer; python3 tools/vesper-modelli/animali.py jelly
python3 tools/vesper-modelli/nerea.py
python3 tools/vesper-modelli/storm.py
python3 tools/vesper-modelli/swamp.py
python3 tools/vesper-modelli/sky.py
python3 tools/vesper-modelli/dune.py
python3 tools/vesper-modelli/cristallo.py
node tools/vesper-modelli/impacchetta.mjs astro visor lamp gun swarm armor weak spit nest fly boss bsac bcore \
  ship shipK drone beacon pylon piece0 piece1 piece2 piece3 crate door tablet pedestal brazier portal portalR0 portalR1 portalR2 \
  rock0 rock1 rock2 rock3 crys0 crys1 tube shroomS shroomC mush fern bulb stal colB colS colT colX wall block gate tree vein0 vein1 \
  b_floor b_wall b_lamp b_solar b_gen b_store b_refin b_bench b_extr b_green b_turret b_turretH b_radar b_radarD b_tele b_flag \
  b_door b_doorP b_bed b_table b_crates b_plant b_batt b_battL b_pen b_shop b_frost b_frostH b_laser b_laserH b_trap \
  b_rug b_flamp b_paint b_troph b_ant b_bruno b_cmd b_maps b_lab b_cook \
  b_garage b_rover b_wheel b_stilt b_tide b_brod b_filter b_still b_wanchor b_wind b_windR b_roof b_stairs b_lvl b_eraS b_eraT grazer jelly \
  crab eelH eelS levH levS levG levC kelp coral0 coral1 palm shellB shellL \
  beetle spark rod rodC shelter spire coilT plate puff nemC \
  plantH plantS toad bulb pod deadT reeds lily spore log gorH gorJ gorS \
  ray rayW puffer anchor vent sailT windF skyRk velB velW velC velL \
  wormH wormS scorp scorpT mirror mirrorP hoodoo dplant rib skull dvH dvJ dvS dvSac dvC b_tent b_smirror \
  gspider gShard gmoth gmothW prism prismC lens ctree geode coT coH coA coL coP coC b_damper b_clamp
python3 tools/vesper-modelli/animazioni.py
python3 tools/vesper-modelli/inserisci.py
node tools/app-vesper.mjs
```

I file intermedi vanno in `.prove/vesper-modelli/` (fuori dal repository). Con `preview` dopo il nome (`astronauta.py preview`, `creature.py swarm preview`, `oggetti.py ship preview`, `scenario.py tree preview`, `animazioni.py preview` per i fogli con 8 fotogrammi di ogni clip) si ottengono invece le anteprime renderizzate con Cycles nella stessa cartella. `inserisci.py` scrive i modelli e le animazioni nei sorgenti della pagina (`src/approdo-su-vesper/modelli.json` e `animazioni.json`, che nella pagina sono i blocchi `<script type="text/plain" id="vesper-modelli">` e `id="vesper-animazioni"`) e poi rifà la pagina con `tools/vesper-unisci.mjs`; l'ultimo passo, `node tools/app-vesper.mjs`, rifà la versione installabile in `app/approdo-su-vesper/` dalla pagina nuova (altrimenti `verifica.mjs` la trova rimasta indietro); con `inserisci.py aggiungi` i modelli impacchettati e le animazioni si aggiungono a quelli già nei sorgenti (o sostituiscono quelli con lo stesso nome), così per un modello nuovo basta impacchettare solo quello e per un personaggio nuovo basta `animazioni.py <nome>`.

| File | A cosa serve |
| --- | --- |
| `vlib.py` | piccola libreria: primitive, Skin, tubi leggeri lungo una curva, materiali, riduzione dei poligoni, pesi delle ossa, occlusione ambientale, esportazione e anteprime |
| `astronauta.py` | l'astronauta (tuta con pieghe a ginocchia e gomiti, guanti, tubi, cintura, computer da polso), la visiera, la lampada e il blaster; con `closeup <nome>` fa i primi piani renderizzati |
| `creature.py` | i nemici (il volante è una libellula cacciatrice: occhi composti, mandibole, torace a piastre con sei zampe raccolte, addome a segmenti con strisce luminose e pungiglione, due paia di ali venate) e la Madre dello Sciame (addome a segmenti, torace corazzato con la bocca del nucleo, sei occhi, mandibole seghettate, antenne, ali ripiegate, zampe con spine; a parte punto debole, sacche e nucleo); con `boss preview closeup <nome>` fa i primi piani della Madre e con `armor preview closeup <nome>` quelli del corazzato (piastre embricate come un onisco, scudo frontale curvo con crepe luminose, corna ricurve, gobba di carne con vene intorno al punto debole) |
| `oggetti.py` | navetta (intera e precipitata), drone, faro, pilone, i quattro pezzi della navetta, cassa e oggetti delle rovine (porta, iscrizione, pedana, braciere, portale e i suoi tre anelli) |
| `scenario.py` | rocce, cristalli, piante, funghi, punte di ghiaccio, colonne, mura, portale, alberi e le due vene di minerale del pianeta aperto (la parte colorata prende il colore del minerale nel gioco) |
| `base.py` | i pezzi della base: pavimento, muro, lampione, pannello solare, generatore, deposito, raffineria, banco di lavoro, estrattore, serra, torretta (con la testa a parte, che ruota), radar (con il piatto a parte), teletrasporto, bandiera, porta (con le due ante a parte, che scorrono), branda, tavolo, casse e pianta, batteria (con la barra della carica a parte), stalla, officina della navetta, torretta a gelo e torretta laser (con la testa a parte), trappola elettrica, tappeto, lampada, quadro dei pianeti, bacheca dei trofei e antenna di ORA, officina di Bruno (pressa per riciclare e banco con il braccio saldatore), le postazioni dell'equipaggio della scialuppa (posto di comando di Dario con schermi, radio e antenna; sala delle mappe di Livia con il tavolo stellare e le carte; laboratorio di Irene con microscopio, barattoli e vasca luminosa; cucina di Nico con fornello, camino e bancone), garage e rover (con la ruota a parte, che gira), e i pezzi dei campi sugli altri pianeti: palafitta e pompa delle maree (Nerea), parafulmine del campo (Brontea), filtro dell'aria e distillatore di gas (Limora), ancora del vento e turbina del vento (Zefira, con le pale a parte, che girano); con `preview` le anteprime `base_*.png` |
| `animali.py` | gli animali del pianeta aperto, con lo scheletro: il brucatore (quattro zampe a due articolazioni, collo e coda) e la lanterna del cielo (campana e quattro tentacoli); le loro clip (camminata, corsa, pascolo, riposo; nuoto) sono in `animazioni.py` |
| `nerea.py` | il pianeta Nerea: granchio corazzato (scheletro dello sciamino, chele sulla testa), anguilla (testa e segmento), Leviatano delle Maree (testa, segmento del collo, branchie, perla del nucleo), alghe, coralli, palma e conchiglia gigante (valva e coperchio) |
| `storm.py` | il pianeta Brontea: scarabeo voltaico (scheletro dello sciamino, bobine di rame sul dorso), scintilla, parafulmine (con la bobina a parte, che si accende), tettoia, guglia di metallo, albero-antenna, lastra di metallo, sbuffo di nuvola e nucleo del Nembo |
| `swamp.py` | il pianeta Limora: pianta carnivora (testa e segmento dello stelo), rospo sputaveleno, bulbo del miasma, pianta con la bolla d'aria, albero morto, canne, ninfea, funghi di spore, tronco marcio e il Gorgo (testa e gobba, mascella a parte, sacca di gas) |
| `sky.py` | il pianeta Zefira: razza del cielo (corpo e ala, che il gioco specchia e fa battere), soffione, ancora del cielo, bocca del vento, albero a vele, fiori a girandola, isoletta volante e la Velàra (corpo, ala, cuore di cristallo e lanterna) |
| `dune.py` | il pianeta Arenia: verme delle sabbie (testa e segmento), scorpione delle dune (scheletro dello sciamino, con la coda a parte che si alza e punge), specchio solare (supporto e parabola, che il gioco gira verso il sole), roccia a ombrello, pianta a barile, costola e cranio di un verme antico, il Divoradune (testa, una delle tre mascelle, segmento, sacca d'ambra, gola) e i pezzi del campo (tenda d'ombra e specchio solare) |
| `cristallo.py` | il pianeta Ialina: ragno di vetro (scheletro dello sciamino) e la sua scheggia, falena di vetro (corpo e ala), prisma (base e cristallo che gira), lente del pozzo di luce, albero di cristallo, geode, il Colosso di Cristallo (torso, testa, braccio, gamba, piastra, cuore) e i pezzi del campo (smorzatore e lanterna di cristallo) |
| `animazioni.py` | lo scheletro in Blender e le clip animate di astronauta, creature e Madre dello Sciame |
| `ossa.json` | la posa di riposo delle ossa di ogni personaggio |
| `impacchetta.mjs` | comprime i modelli in base64 (posizioni a 16 bit, normali a 8 bit, tavolozza di colori) |
| `inserisci.py` | mette i modelli compressi e le animazioni nei sorgenti della pagina e la rifà |

Licenza: i modelli sono originali e fanno parte della raccolta, alle sue stesse condizioni (vedi [LICENSE](../../LICENSE)). Blender è software libero (GPL): la licenza riguarda il programma, non i modelli che si creano con esso.
