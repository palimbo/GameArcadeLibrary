# Biscotti col Bungee: modelli 3D e sprite

I modelli low-poly di [Biscotti col Bungee](../../games/biscotti-col-bungee/) si fanno in Blender, usato come modulo Python (`pip install bpy`, versione 5.3), solo con Cycles su CPU. Il gioco non carica file 3D: usa gli sprite già renderizzati, che stanno dentro la sua pagina.

| File | Cosa fa |
| --- | --- |
| `costruisci.py` | Costruisce i modelli, li esporta in `.glb` e fa `modelli.png` e `scena.png` |
| `sprite.py` | Li renderizza su sfondo trasparente, con ancore, punti e misure |
| `atlante.py` | Impacchetta in pagine WebP da al più 2048 × 2048 px, scrive `sprite.json` e il foglio di controllo |
| `inserisci.py` | Mette tutto in base64 nel blocco `<script type="text/plain" id="biscbungee-sprite">` di `games/biscotti-col-bungee/index.html` |

```sh
python modelli-3d/biscotti-col-bungee/sprite.py        # 2-3 minuti coi gruppi lanciati insieme su 4 processori
python3 modelli-3d/biscotti-col-bungee/atlante.py      # serve Pillow, non Blender
python3 modelli-3d/biscotti-col-bungee/inserisci.py    # si ferma sopra 1,3 MB
```

`sprite.py` accetta i gruppi `biscotti`, `maschere`, `tazze`, `effetti`, `gente`, `bar`, `fondali`, anche filtrati (`tazze:te`). Le immagini intermedie vanno in `.prove/biscbungee-sprite/`: dopo ogni modifica guarda `foglio.png`. Variabili: `CAMPIONI` (36), `USCITA`, `Q_ATLANTE` (86), `Q_ALFA` (92).

Peso: 92 sprite in due pagine, circa **1,12 MB** incorporati.

## L'inquadratura

Ortografica, 7 gradi dall'alto. Il render è stirato in verticale di `1/cos 7°`: ciò che sta sul piano del tuffo cade esattamente dove lo mette il motore. In verticale un'unità vale 74 punti per i biscotti, 106 per le tazze, 60 per la panna, 80 per il carrello; in orizzontale tutto è a 0,92.

## Una tazza sono due strati

`<tazza>-dietro` (parete di fondo, piattino, manico) e `<tazza>-davanti` (parete in sezione, vetro e mezzo bordo), con la stessa ancora: il centro della base. In mezzo il gioco disegna il liquido e il biscotto. `misure` dà `livello`, `dentro` e `fuori`. Ordine:

carrello e ombra → dietro → tacca → schizzo di dietro → corda e biscotto → velo del liquido → strati, alone, crepe, briciole → bolle → schizzo davanti → davanti → vapore → perlina.

Se il biscotto è fuori dalla tazza, corda e biscotto vanno dopo la parete davanti.

## L'ammollo non è uno sprite

Le maschere `<biscotto>-<posa>-pasta` (a metà risoluzione) dicono dov'è la pasta, senza cintura, occhialini, braccia e gambe. Con queste il gioco prepara una volta sola, quando annuncia il biscotto, le versioni caramello e bruna, le crepe e l'alone; poi le ritaglia al livello giusto, senza filtri né `getImageData` a ogni fotogramma.

Il colore sale dalla punta e tocca la **cintura rossa** proprio quando comincia il caramello; se la supera è troppo. Più l'alone con tre stelle nel caramello e le crepe bianche col filo scuro dopo: si legge anche senza distinguere i colori.

## I fondali

Sono 72 punti per unità, più scuri delle tazze e un po' sfocati. In orizzontale si ripetono **specchiati** ai lati, con un punto di sovrapposizione: nessuna giunta e nessuna immagine in più. In altezza avanzano sopra e sotto, per la telecamera che scende.

## Il blocco `#biscbungee-sprite`

```
{ animazioni, atlanti: [{ w, h, src }],
  sprite: { nome: { x, y, w, h, a?, ancoraX, ancoraY, u, punti?, misura?, misure?, corpo?, sopra?, alto?, raggio? } } }
```

`a` = pagina dell'atlante (0 se manca); `ancoraX/Y` in px dell'immagine; `u` = px per unità del modello; `punti` in unità dall'ancora, x a destra e y in giù.

| Sprite | Ancora | Note |
| --- | --- | --- |
| `<biscotto>-pronto/tuffo/felice/molle` | base; in `tuffo` la punta, in basso | `savoiardo`, `frollino`, `cantuccio`, `wafer`, `zenzero`, `occhio-di-bue`; `punti.attacco` = elastico, `punti.cintura` |
| `<biscotto>-tuffo/felice/molle-pasta` | come sopra | maschere |
| `<tazza>-dietro`, `<tazza>-davanti` | centro della base | `tazza-cappuccino`, `tazza-te`, `bicchiere-latte`, `tazzona-cioccolata`, `tazza-treno` |
| `schizzo-dietro-0…3`, `schizzo-davanti-0…3` | pelo del liquido | color latte: li tinge il gioco |
| `panna-bassa/media/alta`, `schiuma` | pelo del liquido | |
| `cucchiaino`, `vapore`, `lapide` | base | |
| `carrellino` | base | `punti.piano` = dove poggia la tazza |
| `zuccheriera` | base | `punti.dentro` |
| `signora/vigile/ragazzina/nonno-chiusa/aperta/soddisfatto` | base | `punti.bocca` |
| `medardo-lucida/applaude/cappello` | base | |
| `mensola`, `asta` | sul piano | `punti.p0…p5` = posti; `punti.punta` = gancio |
| `banco` | angolo in alto a sinistra | mattonella da ripetere, larga `misura[0]`; `sopra` = quanto sta sopra la linea del bancone |
| `vetrina` | base | solo in orizzontale |
| `fondale-bar/te/rifugio/treno` | angolo in alto a sinistra | `misura` in unità |
