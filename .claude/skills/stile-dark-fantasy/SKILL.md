---
name: stile-dark-fantasy
description: Regole estetiche e codice Canvas 2D collaudato per giochi dark fantasy nel browser (dungeon isometrici, cripte, mostri, bottino colorato per rarità, luce di torce nel buio). Da usare quando si crea o si ritocca un gioco della Sala Giochi in stile dark fantasy, gotico o "action RPG"; il primo gioco che la usa è games/abisso-di-cenere.
---

# Stile dark fantasy (giochi nel browser, Canvas 2D)

Questa skill raccoglie le scelte estetiche e il codice che funzionano per un gioco dark fantasy disegnato col codice, senza immagini esterne. Tutto il codice citato è nel primo gioco che la usa, `games/abisso-di-cenere/index.html`: copialo da lì e adattalo, non riscriverlo da zero.

Ispirazione, mai copia: il genere (dungeon, bottino, classi, abilità) si può usare; nomi, personaggi, mostri riconoscibili, interfacce iconiche (per esempio le sfere rossa e blu della vita e del mana) e grafica di giochi esistenti no. Vita e mana si mostrano con barre incorniciate, non con sfere.

Per gli stili più morbidi (cieli dipinti, luce calda, natura) c'è `stile-anime-ghibli`; per il nero pieno a macchie, `stile-mignola`. Non mescolare gli stili nello stesso gioco.

## 1. Le regole

1. **Il buio è il colore principale.** Si disegna tutto con colori di pietra (marroni e grigi caldi, `#4a403a` → `#2c2522` per il pavimento, `#4e443e` / `#362e2a` per le facce dei muri), poi si copre la scena con uno strato quasi nero (alfa 0,94) e si bucano solo le luci. Quello che non è illuminato non si vede: è questo a fare paura, non i dettagli.
2. **La luce viene da fonti che si vedono.** L'eroe porta una luce (raggio circa 200 px), le torce sui muri (circa 115 px, che tremolano), gli incantesimi, i santuari, gli oggetti rari a terra. Ogni luce ha un colore: le torce arancio `#ff9a40`, il ghiaccio azzurro `#9ad8ff`, la magia viola `#a080ff`. Dopo il buio si aggiunge un velo di colore in modalità `lighter` (alfa 0,16): le torce scaldano, la magia raffredda.
3. **Un solo accento caldo.** Rosso e arancio per fuoco, sangue, danni e oggetti leggendari; tutto il resto desaturato. Gli occhi dei mostri sono punti luminosi (rossi, gialli o verdi) con `shadowBlur`, visibili anche nel buio.
4. **Sagome prima dei dettagli.** Le figure sono piccole (25–35 px): conta la sagoma (testa, spalle, arma) e il colore pieno; i dettagli si limitano a 2–3 tratti (costole dello scheletro, cappuccio dell'accolito). Ombra a due toni: metà figura più scura sul lato opposto alla luce.
5. **Rim light delle torce.** Un filo arancio semitrasparente (1–1,5 px, `rgba(255,170,90,.55)`) sul bordo della figura, come se la torcia la sfiorasse da dietro. È la stessa tecnica del controluce anime, in versione calda e sporca.
6. **Il bottino parla con il colore.** Comune `#d8d2c4`, magico `#7c98ff`, raro `#f0d050`, leggendario `#ff8a30`. Il colore va sul nome a terra (etichetta su fondo scuro), sul bordo della casella nello zaino, sul bagliore dell'arma impugnata; un leggendario a terra ha anche una colonna di luce. Questi quattro colori sono una convenzione di genere, non di un gioco solo.
7. **Interfaccia incisa, non di plastica.** Cornici marrone scuro `#5a3a28` su fondo quasi nero, testo in serif (Georgia) per titoli e nomi, maiuscole spaziate per i titoli di menu, oro `#e8b860` per i pulsanti principali. Niente angoli molto arrotondati né colori pastello.
8. **Vignetta sempre, rosso quando si muore.** Una vignetta nera ai bordi; sotto il 30% di vita diventa rossa e pulsa.

## 2. Vista isometrica

- Tessere a rombo 48×24, muri alti 30 (con 40 i muri coprono troppo). Proiezione:

```js
const TW = 48, TH = 24, WH = 30;
const isoX = (x, y) => (x - y) * TW / 2 + camX;
const isoY = (x, y) => (x + y) * TH / 2 + camY;
const unIso = (sx, sy) => { const a = (sx - camX) / (TW / 2), b = (sy - camY) / (TH / 2); return { x: (a + b) / 2, y: (b - a) / 2 }; };
```

- **Ricalcola la posizione dell'eroe sullo schermo dopo aver spostato la camera** (un errore già fatto: con la posizione calcolata prima l'eroe spariva).
- Le tessere si pre-disegnano una volta in canvas piccoli (4 varianti di pavimento, 3 di muro, alla risoluzione del dispositivo) e si copiano con `drawImage`: centinaia di tessere a fotogramma restano leggere. Non pre-disegnare l'intera mappa in un canvas unico: su telefono supera i limiti di memoria.
- Del muro si vedono tre facce: la faccia verso +y (sinistra, più chiara), verso +x (destra, più scura) e il cappello (quasi nero). Mattoni con 4–5 file e giunti sfalsati; qualche macchia scura a caso.
- Si disegnano solo i muri vicini a un pavimento già esplorato; gli altri sono buio pieno.
- **Ordine di disegno:** prima i pavimenti, poi a terra (scale, cadaveri, cerchi), poi tutto il resto in ordine di profondità `x + y` (muri con `i + j + 1`, figure con la loro posizione), poi proiettili ed effetti in `lighter`, poi il buio, infine etichette, barre e numeri sopra il buio.
- **I muri davanti all'eroe sbiadiscono** (alfa 0,28) se coprono la sua zona sullo schermo: l'eroe non deve mai sparire dietro un muro.

## 3. Il buio con le luci

```js
// dk: canvas grande come lo schermo; lights: [{x, y, r, col, a}]
dkx.fillStyle = "rgba(3,1,2,0.94)"; dkx.fillRect(0, 0, dk.width, dk.height);
dkx.globalCompositeOperation = "destination-out";
for (const L of lights) {
  const g = dkx.createRadialGradient(sx, sy, 0, sx, sy, r);
  g.addColorStop(0, `rgba(0,0,0,${L.a})`); g.addColorStop(0.45, `rgba(0,0,0,${L.a * 0.75})`); g.addColorStop(1, "rgba(0,0,0,0)");
  dkx.fillStyle = g; dkx.fillRect(sx - r, sy - r, r * 2, r * 2);
}
ctx.drawImage(dk, 0, 0);
// poi un velo colorato per ogni luce (tranne quella dell'eroe) in "lighter", alfa ~0,16
```

- Le luci si raccolgono durante il disegno (torce visibili, proiettili, esplosioni, oggetti rari) e si usano tutte insieme alla fine.
- Il tremolio delle torce: `r + Math.sin(clock * 9 + fase) * 6`, e la fiamma con due ellissi (arancio e giallo chiaro) in `lighter`.
- La nebbia della mappa: una cella diventa esplorata entro 8 caselle dall'eroe; quelle mai viste non si disegnano.

## 4. Figure e mostri

- Ogni figura è una funzione che disegna intorno ai piedi `(sx, sy)`: ombra ellittica, gambe che oscillano con `sin(tempo * 11)` quando cammina, busto, testa, arma che ruota durante il colpo (`P.swing`).
- L'equipaggiamento si vede: l'armatura tinge il busto in base alla rarità, l'elmo compare sulla testa, l'arma rara brilla del suo colore.
- Mostri collaudati (in `drawMon`): scheletro (linee color osso, cranio con occhi rossi), divoratore (corpo curvo verde-grigio), pipistrello (ali con `sin` veloce), accolito (tunica rossa, cappuccio con il volto nero e occhi gialli, mano che si accende prima del colpo), ragno (8 zampe animate), demone (rosso scuro, corna color osso).
- Campioni: anello blu ai piedi e nome «campione»; guardiani: scala 1,8, anello del loro colore che pulsa, barra della vita in alto con il nome.
- Colpito: `ctx.filter = "brightness(2.2)"` per un istante; rallentato: alone azzurro; stordito: tre puntini che girano sopra la testa.
- Morti: la figura si schiaccia (`scale(1, 0.45)`), ruota e sbiadisce in qualche secondo.

## 5. Effetti

- Proiettili: frecce come linee chiare, magie come gradienti radiali bianco → colore → trasparente con una scia, tutto in `lighter`, ognuno con la sua luce.
- Esplosioni: gradiente radiale che si allarga e una luce forte che si spegne; anelli (gelo, salire di livello) come ellissi isometriche che crescono (`rx`, `ry = rx / 2`).
- Attacchi forti dei guardiani: prima un cerchio rosso a terra che si riempie (1,1 s), poi il colpo. Così il giocatore può spostarsi: è giusto e si legge bene.
- Numeri dei danni: bianchi, critici gialli e più grandi, quelli subiti rossi; contorno nero di 3 px, salgono e svaniscono.

## 6. Interfaccia (telefono e computer)

- In orizzontale (640×360): barre vita/mana in basso a sinistra, pulsante della pozione e tre abilità in basso a destra, zaino e mappa in alto a destra (lasciando 56 px al pulsante di pausa quando si gioca col tocco).
- In verticale (360×640): stessi elementi più grandi, le barre sopra i pulsanti.
- Le icone di abilità e oggetti si disegnano una volta in canvas da 64 px e si salvano come data URL (`iconURL`): servono sia nel canvas sia nell'inventario HTML.
- L'inventario è HTML sopra il canvas (griglia di caselle bordate col colore della rarità, scheda dell'oggetto con il confronto in verde e rosso rispetto a quello indossato). Il gioco va in pausa mentre è aperto.

## 7. Dinamiche di genere che funzionano (action RPG)

- Dungeon generato a ogni piano: stanze rettangolari, ognuna collegata alla più vicina già collegata con corridoi larghi 2, più due collegamenti in più per fare anelli. Le scale nella stanza più lontana (distanza a passi, non in linea d'aria).
- Movimento: tocco o clic sul pavimento, percorso con distanze a passi dalla meta (8 direzioni senza tagliare gli angoli) e scorciatoie in linea retta. **Le scorciatoie vanno controllate con la larghezza del corpo** (tre linee parallele), altrimenti l'eroe si incastra negli spigoli.
- Mostri: un campo di distanze calcolato dalla casella dell'eroe quando cambia casella; ogni mostro scende verso la distanza minore, o va dritto se la via è libera. Il branco si sveglia tutto insieme.
- Oggetti a terra: mai dentro un muro (`nearestFloor`).
- Bottino: rarità (comune 60%, magico 29%, raro 9%, leggendario 2%) con proprietà casuali che crescono con il piano; i nomi senza aggettivi da accordare («Elmo della Roccia», «Morso del Corvo»), i leggendari con un potere scritto in arancio.
- Si tara tutto con un bot che gioca da solo dentro la pagina (vedi la sezione trofei di `tools/README.md`): cammina, combatte, usa abilità e pozioni, indossa gli oggetti migliori, vende il resto, scende.
