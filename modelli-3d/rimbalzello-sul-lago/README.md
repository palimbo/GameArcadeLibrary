# Rimbalzello sul Lago: modelli 3D e sprite

I modelli low-poly di [Rimbalzello sul Lago](../../games/rimbalzello-sul-lago/) si fanno in Blender, che qui si usa come modulo Python (`pip install bpy`, versione 5.3). Si renderizza solo con Cycles su CPU. Il gioco non carica file 3D: usa sprite e sfondi già renderizzati, che stanno dentro la sua pagina.

| File | Cosa fa |
| --- | --- |
| `costruisci.py` | Costruisce tutti i modelli in modo procedurale, li esporta in `.glb` e fa i render `modelli.png` e `scena.png` |
| `sprite.py` | Riusa le funzioni di `costruisci.py` e renderizza gli sprite (sfondo trasparente, camera di gioco a 35° dall'alto, sole basso da sinistra) e gli sfondi dei cinque laghi, al doppio della risoluzione del canvas |
| `atlante.py` | Ritaglia gli sprite e li impacchetta in un atlante WebP, comprime gli sfondi in WebP e scrive `sprite.json` (nome → `x, y, w, h, ancoraX, ancoraY`) e il foglio di controllo |
| `inserisci.py` | Mette atlante, sfondi e JSON (in base64) nel blocco `<script type="text/plain" id="rimbalzello-sprite">` di `games/rimbalzello-sul-lago/index.html`, e sostituisce il blocco se c'è già |

## Come si rigenerano

Dalla cartella principale del repository:

```sh
python modelli-3d/rimbalzello-sul-lago/costruisci.py          # modelli .glb, modelli.png e scena.png (glb, modelli, scena per farne solo una parte)
python modelli-3d/rimbalzello-sul-lago/sprite.py              # tutti gli sprite e gli sfondi (circa 3 minuti)
python3 modelli-3d/rimbalzello-sul-lago/atlante.py            # serve Pillow, non Blender
python3 modelli-3d/rimbalzello-sul-lago/inserisci.py
```

`sprite.py` accetta anche i nomi dei gruppi: `sprite`, `sfondi`, `sfondi:lava,fiordo`, oppure `sasso`, `anatra`, `barchetta`, `ninfea`, `anello`, `pesce`, `schizzo`, `pontile`, `canneto`, `pino`, `bandierina`. Se rifai un gruppo solo, le altre immagini restano quelle di prima: `meta.json` si aggiorna voce per voce. Le immagini intermedie vanno in `.prove/rimbalzello-sprite/`, che non entra nel repository:

- `grezzi/` con i render e `meta.json`, cioè le ancore in pixel del render;
- `pacco/` con quello che finisce nella pagina;
- `foglio.png` con tutti gli sprite alla misura del canvas e a quella dell'atlante (la croce rossa è l'ancora), più gli sfondi orizzontali;
- `sfondi-verticali.png` con gli sfondi verticali.

Dopo ogni modifica guarda il foglio di controllo. `atlante.py` ti avvisa anche se uno sprite tocca il bordo del suo render, cioè se rischia di essere tagliato.

Le variabili d'ambiente `CAMPIONI` (sprite, 64) e `CAMPIONI_SFONDI` (40) scelgono i campioni di Cycles. `Q_ATLANTE` (92) e `Q_SFONDI` (88) scelgono la qualità WebP.
