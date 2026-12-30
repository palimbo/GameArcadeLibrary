  // =====================================================================
  // 20. Menus
  // =====================================================================
  const overlay = document.getElementById("overlay"), pauseBtn = document.getElementById("pauseBtn"), touchEl = document.getElementById("touch");
  const actBtn = touchEl.querySelector("[data-btn=act]");
  mapWire();
  function showOverlay(html, see = false) { overlay.innerHTML = html; overlay.classList.remove("hidden"); overlay.classList.toggle("see", see); }
  function difficultyHTML() {
    const buttons = DIFF_IDS.map((id) => { const d = DIFFICULTIES[id]; return `<button type="button" data-diff="${id}" class="${id === difficulty ? "on" : ""}" style="--c:${d.color}">${d.label}</button>`; }).join("");
    const best = parseInt(load(bestKey(difficulty)), 10);
    return `<div class="diff">${buttons}</div><p class="muted">${diff.desc}${best ? ` · Record: ${nf(best)}` : ""}</p>`;
  }
  function setDifficulty(id) { if (!DIFFICULTIES[id]) return; difficulty = id; diff = DIFFICULTIES[id]; store(DIFF_KEY, id); if (menu) menu(); }
  const controlsHTML = () => touchMode
    ? `<div class="menuList help"><span><b>levetta sinistra</b> cammina</span><span><b>levetta destra</b> mira e spara</span><span><b>SCATTO</b> schiva</span><span><b>GRANATA</b> tieni e lascia</span><span><b>AZIONE</b> fari, piloni, pezzi</span><span><b>RAGGIO</b> estrae i minerali (su Vesper)</span><span><b>BASE</b> costruisci (su Vesper)</span><span><b>trascina altrove</b> gira la visuale</span><span><b>tocca la minimappa</b> mappa grande e filtri</span></div>`
    : `<div class="menuList help"><span><b>W A S D</b> muoviti</span><span><b>mouse</b> mira</span><span><b>tasto destro</b> trascina: gira la visuale (anche ai bordi)</span><span><b>rotellina</b> avvicina e allontana</span><span><b>clic</b> spara</span><span><b>Spazio</b> scatto</span><span><b>Q</b> granata (tieni)</span><span><b>E</b> interagisci</span><span><b>M</b> mappa e filtri</span><span><b>F</b> raggio minerario (su Vesper)</span><span><b>B</b> costruisci la base (su Vesper)</span><span><b>J</b> diario della base</span><span><b>C</b> visuale col mouse bloccato</span><span><b>P</b> pausa</span></div>`;
  function showTitle() {
    menu = showTitle; state = "menu";
    const sv = readSave();
    const save = sv ? `<p class="muted">Salvataggio: <b style="color:var(--gold)">${ZONES[sv.z].name}</b> · ◆ ${sv.cr || 0}${sv.sc ? ` · ${nf(sv.sc)} punti` : ""}</p>
       <div class="row"><button class="start" data-start data-mode="resume">RIPRENDI</button><button class="alt" type="button" data-start data-mode="new">NUOVA PARTITA</button></div>`
      : `<button class="start" data-start data-mode="new">COMINCIA</button>`;
    showOverlay(
      `<h1><small>APPRODO SU</small>VESPER</h1>
       <p>La tua navetta è precipitata su un pianeta alieno. ORA, la voce di bordo, ti guida via radio: ritrova i quattro pezzi sparsi in quattro zone e riparti. Lo sciame che vive quaggiù non sarà d'accordo.</p>
       ${gl ? "" : `<p class="warn">${glWhy} Prova con un browser aggiornato (Chrome, Firefox, Safari o Edge) o con un altro dispositivo.</p>`}
       ${controlsHTML()}
       ${difficultyHTML()}
       ${gl ? save : ""}
       ${gl ? `<p class="muted">Nuovo pianeta: <b style="color:#7ef0ff">Nerea</b>, isole su un mare luminoso dove la marea va e viene. Ci arrivi dopo Vesper, o subito da qui.</p><div class="row"><button class="alt" type="button" data-start data-mode="nerea">VAI SU NEREA</button><button class="alt" type="button" data-worlds>SCEGLI IL MONDO</button></div>` : ""}
       ${soundButtons()}`, true);
    syncControls();
  }
  // pick any zone to play it straight away (no save is touched until the zone starts)
  function showWorlds() {
    menu = showWorlds; state = "menu";
    const btn = (z) => `<button class="alt" type="button" data-zone="${z}">${ZONES[z].name.toUpperCase()}${z === OWI ? " · APERTO" : ""}</button>`;
    showOverlay(
      `<h1><small>SCEGLI</small>IL MONDO</h1>
       <p>Parti da una zona qualsiasi, con qualche potenziamento già preso per le zone più avanti.</p>
       <div class="worlds">${PLANETS.map((pl) => `<b style="color:${pl.col}">${pl.name.toUpperCase()}</b>${pl.zones.map(btn).join("")}`).join("")}<b style="color:${AR_PL.col}">ARENA DELLE ECO</b><button class="alt" type="button" data-arena-trial>PROVA L'ARENA</button></div>
       <p class="muted">La prova dell'arena non tocca la partita salvata, e non salva record né trofei.</p>
       <p class="muted">Difficoltà: <b>${difficulty.toUpperCase()}</b> (si cambia nel menu)</p>
       <button class="start" type="button" data-back>INDIETRO</button>`, true);
    syncControls();
  }
  function showPause() {
    showOverlay(`<h2>PAUSA</h2><p class="muted">${Z.name} · ${OBJ.label || ""}</p>${controlsHTML()}<div class="row"><button class="alt" type="button" data-map>MAPPA</button><button class="start" data-resume>CONTINUA</button></div>${soundButtons()}`);
  }
  function togglePause() {
    if (MAP.open) { closeMap(); return; }
    if (state === "play") { state = "paused"; keysUp(); mapSave(); showPause(); if (document.pointerLockElement) document.exitPointerLock(); }
    else if (state === "paused") { state = "play"; overlay.classList.add("hidden"); lastT = performance.now(); }
    else if (state === "shop") closeShop();
    syncControls();
  }
  let shopB = 0, shopTab = "up";
  function openShop(bi) { state = "shop"; shopB = bi; shopTab = "up"; keysUp(); if (document.pointerLockElement) document.exitPointerLock(); menu = shopMenu; shopMenu(); syncControls(); }
  function shopMenu() {
    const tab = (id, label) => `<button type="button" data-shop-tab="${id}" class="${shopTab === id ? "on" : ""}" style="--c:var(--gold)">${label}</button>`;
    const head = `<h2>FARO</h2><div class="diff">${tab("up", "POTENZIAMENTI")}${tab("bot", "BOTTEGA DI ORA")}</div>`;
    if (shopTab === "bot") { showOverlay(head + oraShopHTML() + `<button class="start" data-close>TORNA ALL'AVVENTURA</button>`, true); return; }
    const items = UPG.map((u) => {
      const lv = up[u.id], maxed = lv >= u.max, cost = maxed ? 0 : upCost(u, lv), can = !maxed && cur >= cost;
      const dots = "●".repeat(lv) + "○".repeat(u.max - lv);
      return `<button type="button" class="upg" data-upg="${u.id}" ${can ? "" : "disabled"}>${u.name.toUpperCase()} <i>${dots}</i><span>${u.desc} · ${maxed ? "al massimo" : "◆ " + cost}</span></button>`;
    }).join("");
    showOverlay(`${head}<p>Cristalli: <b style="color:var(--gold)">◆ ${cur}</b> · i potenziamenti restano per tutta la partita${baseN("bench") ? " · il banco di lavoro della base li fa costare meno" : ""}.</p><div class="upgs">${items}</div><button class="start" data-close>TORNA ALL'AVVENTURA</button>`, true);
  }
  // ORA's shop: a reserve back, rare minerals (only on the open planet, where the minerals are), the suits
  function oraShopHTML() {
    const btn = (attr, ok, title, sub) => `<button type="button" class="upg" ${attr} ${ok ? "" : "disabled"}>${title}<span>${sub}</span></button>`;
    const lifeMax = diff.lives, lifeOk = lives < lifeMax && cur >= LIFE_COST;
    let h = btn("data-life", lifeOk, `RISERVA <i>${"●".repeat(Math.min(lives, lifeMax))}${"○".repeat(Math.max(0, lifeMax - lives))}</i>`, lives >= lifeMax ? "riserve al completo" : `torna una riserva persa · ◆ ${LIFE_COST}`);
    if (Z.open) for (const m of SHOP_MIN) {
      const mn = MIN.find((q) => q.id === m.id), full = (OW.inv[m.id] || 0) + m.n > cap();
      h += btn(`data-shop-min="${m.id}"`, !full && cur >= m.cost, `${m.n} ${mn.name.toUpperCase()}`, full ? "lo zaino è pieno" : `ne hai ${OW.inv[m.id] || 0} · ◆ ${m.cost}`);
    }
    const suits = SUITS.map((t) => {
      const got = suitHas(t.id), on = suitOf().id === t.id;
      return btn(`data-suit="${t.id}"`, !on && (got || cur >= t.cost), `${t.name.toUpperCase()} <i style="color:${t.c}">●</i>`, on ? "la indossi" : got ? "indossala" : `tuta nuova · ◆ ${t.cost}`);
    }).join("");
    return `<p>Cristalli: <b style="color:var(--gold)">◆ ${cur}</b> · ORA: «Hai i potenziamenti? Allora ti procuro il resto.»</p><div class="upgs">${h}</div>
      <p class="muted">Tute: le compri una volta, poi le cambi quando vuoi.</p><div class="upgs">${suits}</div>`;
  }
  function shopBuy(kind, id) {
    if (kind === "life") { if (lives >= diff.lives || cur < LIFE_COST) return; cur -= LIFE_COST; lives++; say("ORA: «Riserva pronta. Cerca di non usarla subito.»"); }
    else if (kind === "min") {
      const m = SHOP_MIN.find((q) => q.id === id); if (!m || !Z.open || cur < m.cost || (OW.inv[m.id] || 0) + m.n > cap()) return;
      cur -= m.cost; OW.inv[m.id] = (OW.inv[m.id] || 0) + m.n;
    } else if (kind === "suit") {
      const t = SUITS.find((q) => q.id === id); if (!t) return;
      if (!suitHas(t.id)) { if (cur < t.cost) return; cur -= t.cost; OW.suits = (OW.suits || []).concat(t.id); logDiary("suit:" + t.id, `Tuta nuova dalla bottega di ORA: ${t.name}.`); }
      OW.suit = t.id;
    } else return;
    SND.beacon(); zoneSave({}); shopMenu();
  }
  function buy(id) {
    const u = UPG.find((q) => q.id === id); if (!u) return; const lv = up[id]; if (lv >= u.max || cur < upCost(u, lv)) return;
    cur -= upCost(u, lv); up[id]++; SND.beacon();
    if (id === "hp") P.hp = maxHp(); if (id === "gren") P.gren = grenMax(); if (id === "sh") P.sh = shMax();
    zoneSave({}); shopMenu();
  }
  function closeShop() { state = "play"; menu = null; overlay.classList.add("hidden"); lastT = performance.now(); syncControls(); }
  let tally = null;
  function zoneComplete() {
    if (Z.seq) { seqComplete(); return; }
    if (ZI === 0 && !zoneHurt) feat("intatto");
    msgQ.length = 0; msgCur = "";
    const before = score;
    const tb = Math.max(0, Math.round((Z.par - zoneT) * 2)), hb = Math.round((P.hp / maxHp()) * 300);
    addScore(tb); addScore(hb);
    tally = { kills: zoneKills, cr: zoneCr, sec: secrets, secT: secretsTot, time: zoneT, tb: Math.round(tb * diff.mul), hb: Math.round(hb * diff.mul), add: score - before };
    if (!OW.done.includes(ZI)) { OW.done.push(ZI); logDiary("m:" + ZI, `Missione compiuta: ${Z.name}. ${PIECES[ZI] ? "A bordo c'è " + PIECES[ZI] + "." : ""}`); }
    store(SAVE_KEY, JSON.stringify({ z: OWI, up, cr: cur, sc: score, lv: lives, b: OW.b, st: 0, d: difficulty, ow: OW, got: OW.got, fl: OW.fl, from: ZI }));
    state = "tally"; keysUp(); if (document.pointerLockElement) document.exitPointerLock();
    menu = showTally; setTimeout(() => { if (state === "tally") showTally(); }, 900);
    syncControls();
  }
  // after Vesper the zones of a planet are played one after the other (on Nerea: the islands, then the lagoon)
  function seqComplete() {
    msgQ.length = 0; msgCur = "";
    const before = score, tb = Math.max(0, Math.round((Z.par - zoneT) * 2)), hb = Math.round((P.hp / maxHp()) * 300);
    addScore(tb); addScore(hb);
    tally = { kills: zoneKills, cr: zoneCr, sec: secrets, secT: secretsTot, time: zoneT, tb: Math.round(tb * diff.mul), hb: Math.round(hb * diff.mul), add: score - before };
    store(SAVE_KEY, JSON.stringify({ z: ZI + 1, up, cr: cur, sc: score, lv: lives, b: -1, st: 0, d: difficulty, ow: OW }));
    state = "tally"; keysUp(); if (document.pointerLockElement) document.exitPointerLock();
    menu = showTally; setTimeout(() => { if (state === "tally") showTally(); }, 900);
    syncControls();
  }
  const mmss = (t) => `${Math.floor(t / 60)}:${String(Math.floor(t % 60)).padStart(2, "0")}`;
  function showTally() {
    const t = tally;
    showOverlay(`<h3>${Z.seq ? planetOf(ZI).name.toUpperCase() + " · ZONA " + Z.seq : "ZONA " + (ZI + 1)} COMPLETATA</h3><h2>${Z.name.toUpperCase()}</h2>
      <p>${Z.seq ? planetOf(ZI).done[ZI] : `Hai recuperato ${PIECES[ZI]}. ${ZI < 3 ? "ORA: «Un pezzo in più. Torniamo fuori, su Vesper.»" : "ORA: «Tutti e quattro! Torniamo alla navetta.»"}`}</p>
      <div class="tally"><span>Nemici sconfitti</span><b>${t.kills}</b><span>Cristalli raccolti</span><b>◆ ${t.cr}</b><span>Segreti</span><b>${t.sec} / ${t.secT}</b>
      <span>Tempo</span><b>${mmss(t.time)}</b><span>Bonus tempo</span><b>+${nf(t.tb)}</b><span>Bonus salute</span><b>+${nf(t.hb)}</b><span>Punti totali</span><b>${nf(score)}</b></div>
      <button class="start" data-next>PROSEGUI</button>`, true);
  }
  function nextZone() {
    if (state !== "tally") return;
    if (Z.seq) { startZone(ZI + 1, null); titleT = 0; zoneSave({}); state = "play"; menu = null; overlay.classList.add("hidden"); lastT = performance.now(); syncControls(); return; }
    startZone(OWI, { got: OW.got, fl: OW.fl, b: OW.b, st: 0, from: ZI }); titleT = 0; zoneSave({});
    state = "play"; menu = null; overlay.classList.add("hidden"); lastT = performance.now(); syncControls();
  }
  function saveRecord() {
    const prev = parseInt(load(bestKey(difficulty)), 10) || 0, record = score > prev;
    if (record) store(bestKey(difficulty), String(score));
    return record;
  }
  function gameOver(quit) {
    if (state === "over" || state === "end") return;
    if (TRIAL) { state = "play"; P.dead = false; arenaOver(); return; } // the trial of the arena ends with its own page, and saves nothing
    state = "over"; keysUp(); if (document.pointerLockElement) document.exitPointerLock();
    arenaLeave(); // the points made in the arena do not count
    // a quit game ("Termina partita") still counts its score, like a normal game over
    const final = score, record = saveRecord();
    // the next game can start again from this zone, with the upgrades (points from zero)
    owKeep(); store(SAVE_KEY, JSON.stringify({ z: ZI, up, cr: cur, sc: 0, lv: DIFFICULTIES[difficulty].lives, b: -1, st: 0, d: difficulty, fresh: true, ow: OW }));
    menu = () => showOverlay(
      `<h2 class="lose">${quit ? "PARTITA FINITA" : "SEGNALE PERSO"}</h2>
       <p>${quit ? "Hai chiuso la missione." : "Le riserve sono finite."} Eri arrivato a: <b>${Z.name}</b>.</p>
       <p>Punti: <b>${nf(final)}</b> · ${diff.label}</p>
       ${record ? "<p style='color:var(--gold)'>★ NUOVO RECORD! ★</p>" : ""}
       ${difficultyHTML()}
       <div class="row"><button class="start" data-start data-mode="resume">RIPRENDI DA QUI</button><button class="alt" type="button" data-start data-mode="new">DA CAPO</button></div>
       <p class="muted">Riprendendo tieni zona e potenziamenti; i punti ripartono da zero.</p>`);
    menu(); syncControls();
  }
  function finishAdventure() {
    if (state !== "play") return;
    ending = 0;
    if (Z.secret !== undefined) { secretDone(); return; }
    if (Z.finale) { finaleDone(); return; }
    const astWas = astOpen();
    const pl0 = planetOf(ZI), bossNew = !(OW.tro || []).includes("boss" + PLANETS.indexOf(pl0));
    if (bossNew) addScore(lives * 400); // the reserves count once, the first time the planet is won
    if (ZI === 4 && !OW.done.includes(4)) OW.done.push(4);
    state = "end"; keysUp(); if (document.pointerLockElement) document.exitPointerLock();
    const record = saveRecord();
    const pl = planetOf(ZI), next = PLANETS[PLANETS.indexOf(pl) + 1];
    { const id = "boss" + PLANETS.indexOf(pl); OW.tro = OW.tro || []; if (!OW.tro.includes(id)) OW.tro.push(id); } // a trophy for the case
    const S = SECRET[PLANETS.indexOf(pl)], open = bossNew && S && !secretWon(PLANETS.indexOf(pl))
      ? `<p class="muted">Nel menu del viaggio della navetta si è aperta una zona segreta: <b>${S.name}</b>, con ${S.boss}.</p>` : "";
    // the seventh boss opens the route of the stars, to Astrea (and the end of Ialina says where it leads)
    const ast = !astWas && astOpen() ? `<p style="color:#ffe6a0">Tea ha capito dove finisce la rotta delle stelle: <b>Astrea</b>, il faro dei custodi. Si parte dalla navetta, dal menu del viaggio.</p>`
      : !next && !astOpen() ? `<p class="muted">La rotta delle stelle va oltre Ialina, fino ad Astrea: si apre quando hai battuto il boss di tutti e sette i pianeti.</p>` : "";
    if (!next) {
      // the end of the journey: the save goes back to Vesper, base and all, so the adventure can go on from there
      OW.reach = Math.max(OW.reach || 0, PLANETS.indexOf(pl));
      store(SAVE_KEY, JSON.stringify({ z: OWI, up, cr: cur, sc: score, lv: diff.lives, b: -1, st: 0, d: difficulty, ow: OW, got: OW.got, fl: OW.fl }));
      menu = () => showOverlay(
        `<h3>${pl.bye.h3}</h3><h2>${pl.bye.h2}</h2>
         <p>${pl.bye.text}</p>
         <p>Punti finali: <b>${nf(score)}</b> · ${diff.label} (con ${lives} riserve rimaste)</p>
         ${record ? "<p style='color:var(--gold)'>★ NUOVO RECORD! ★</p>" : ""}
         ${difficultyHTML()}
         <div class="row"><button class="start" data-start data-mode="resume">TORNA SU VESPER</button><button class="alt" type="button" data-start data-mode="new">NUOVA AVVENTURA</button></div>
         ${ast}${open}<p class="muted">La base ti aspetta. Dalla navetta puoi tornare su ogni pianeta che hai visitato.</p>`);
    } else {
      // the journey goes on to the next planet, with the points, upgrades and crystals (and fresh reserves)
      store(SAVE_KEY, JSON.stringify({ z: next.zones[0], up, cr: cur, sc: score, lv: diff.lives, b: -1, st: 0, d: difficulty, ow: OW }));
      menu = () => showOverlay(
        `<h3>${pl.bye.h3}</h3><h2>${pl.bye.h2}</h2>
         <p>${pl.bye.text}</p>
         <p>Punti finora: <b>${nf(score)}</b> · ${diff.label}</p>
         ${record ? "<p style='color:var(--gold)'>★ NUOVO RECORD! ★</p>" : ""}
         <div class="row"><button class="start" data-start data-mode="resume">VERSO ${next.name.toUpperCase()}</button><button class="alt" type="button" data-start data-mode="new">NUOVA AVVENTURA</button></div>
         ${ast}${open}<p class="muted">Su ${next.name} porti punti, potenziamenti e cristalli; le riserve tornano piene.</p>`);
    }
    menu(); syncControls();
  }
  // "Termina partita" in the pause menu: end the game the usual way
  window.addEventListener("sala:termina", () => { if (state !== "paused") return; overlay.classList.add("hidden"); gameOver(true); });
  function syncControls() {
    const playing = state === "play" && !LIFT.on;
    pauseBtn.style.display = playing && touchMode ? "block" : "none";
    touchEl.classList.toggle("on", playing && touchMode); touchEl.classList.toggle("ow", !!Z.open); touchEl.classList.toggle("camp", !Z.open && !!campZ()); touchEl.classList.toggle("rov", ROV.on); touchEl.classList.toggle("nos", !!rovS("nos"));
    mineBtn.classList.toggle("hot", mining && !placing);
    actBtn2.textContent = placing ? "POSA" : "AZIONE"; mineBtn.textContent = placing ? "RUOTA" : "RAGGIO"; grenBtn2.textContent = placing ? "ANNULLA" : "GRANATA"; buildBtn.textContent = placing ? "ANNULLA" : "BASE";
    if (!playing) { resetSticks(); }
    resize();
  }
  const mineBtn = touchEl.querySelector("[data-btn=mine]"), buildBtn = touchEl.querySelector("[data-btn=build]");
  const actBtn2 = touchEl.querySelector("[data-btn=act]"), grenBtn2 = touchEl.querySelector("[data-btn=gren]");
  pauseBtn.addEventListener("click", () => togglePause());
  overlay.addEventListener("click", (e) => {
    const q = (s) => e.target.closest(s); let el;
    if ((el = q("[data-diff]"))) { setDifficulty(el.dataset.diff); return; }
    if ((el = q("[data-start]"))) { const md = el.dataset.mode || "new"; if (md === "new" && saveHasBase()) confirmNew(); else startGame(md === "new!" ? "new" : md); return; }
    if (q("[data-keep]")) { keepJourney(); return; }
    if ((el = q("[data-travel]"))) { travelTo(+el.dataset.travel); return; }
    if ((el = q("[data-secret]"))) { travelSecret(+el.dataset.secret); return; }
    if (q("[data-astrea]")) { travelAstrea(); return; }
    if (q("[data-arena]")) { travelArena(); return; }
    if (q("[data-arena-again]")) { arenaAgain(); return; }
    if ((el = q("[data-arbonus]"))) { arPick(+el.dataset.arbonus); return; }
    if (q("[data-resume]")) { togglePause(); return; }
    if (q("[data-music]") || q("[data-sfx]")) { if (q("[data-music]")) setMusic(!musicOn); else setSfx(!sfxOn); if (state === "paused") showPause(); else if (menu) menu(); return; }
    if ((el = q("[data-upg]"))) { buy(el.dataset.upg); return; }
    if ((el = q("[data-shop-tab]"))) { shopTab = el.dataset.shopTab; shopMenu(); return; }
    if (q("[data-life]")) { shopBuy("life"); return; }
    if ((el = q("[data-shop-min]"))) { shopBuy("min", el.dataset.shopMin); return; }
    if ((el = q("[data-suit]"))) { shopBuy("suit", el.dataset.suit); return; }
    if (q("[data-close]")) { closeShop(); return; }
    if ((el = q("[data-build]"))) { chooseBuild(el.dataset.build); return; }
    if (q("[data-dismantle]")) { dismantle(); return; }
    if (q("[data-upgrade]")) { upgrade(); return; }
    if (q("[data-era]")) { advanceEra(); return; }
    if (q("[data-diary]")) { openDiary(); return; }
    if (q("[data-build-menu]")) { menu = buildMenu; buildMenu(); return; }
    if ((el = q("[data-rov]"))) { rovUpgrade(el.dataset.rov); return; }
    if ((el = q("[data-ricicla]"))) { recycle(el.dataset.ricicla); return; }
    if ((el = q("[data-bru]"))) { bruUpgrade(el.dataset.bru); return; }
    if (q("[data-bru-fix]")) { bruRepair(); return; }
    if ((el = q("[data-meal]"))) { cookMeal(el.dataset.meal); return; }
    if ((el = q("[data-tp]"))) { teleport(+el.dataset.tp); return; }
    if (q("[data-next]")) { nextZone(); return; }
    if (q("[data-worlds]")) { showWorlds(); return; }
    if ((el = q("[data-zone]"))) { startGame("z" + el.dataset.zone); return; }
    if (q("[data-arena-trial]")) { startGame("arena"); return; }
    if (q("[data-back]")) { showTitle(); return; }
  });
  // the world picker and "VAI SU NEREA" start a new run of points, but keep the journey of the save: the base, the
  // camps, the side missions, the trophies and the planets reached (and the upgrades, if they were better)
  function keepSaved(sv) {
    if (!sv || !sv.ow) return;
    const done = OW.done; OW = Object.assign({}, sv.ow, { done: [...new Set([...(sv.ow.done || []), ...done])], got: [], fl: null, b: -1 });
    if (sv.up) for (const k in up) up[k] = Math.max(up[k], sv.up[k] || 0);
    cur = Math.max(cur, sv.cr || 0);
  }
  function startGame(mode) {
    if (!gl) return;
    audioOn();
    const sv = readSave();
    seen = {}; ending = 0; kills = 0; LIFT.on = false; TRIAL = mode === "arena";
    if (mode === "resume" && sv) {
      up = Object.assign({ dmg: 0, rate: 0, hp: 0, gren: 0, sh: 0 }, sv.up || {}); cur = sv.cr || 0; score = sv.sc || 0; lives = sv.lv || diff.lives;
      // saves from before the open planet: the missions before the saved one count as done
      OW = Object.assign({ done: [], day: 0.2, got: [], fl: null, b: -1 }, sv.ow || { done: [0, 1, 2, 3].filter((k) => k < sv.z && sv.z < OWI) });
      startZone(sv.z, sv.fresh || sv.st === 0 && sv.b === -1 && !sv.got ? null : sv);
      if (sv.fresh) zoneSave({});
    } else if (/^z\d+$/.test(mode) && ZONES[+mode.slice(1)]) {
      // from the world picker: a kit that grows with how far along the zone is
      const z = +mode.slice(1), pl = planetOf(z), kit = (pl && pl.kit[z]) || [1, 1, 1, 0];
      up = { dmg: kit[0], rate: kit[1], hp: kit[2], gren: kit[3], sh: 0 }; cur = z ? 30 : 0; score = 0; lives = diff.lives;
      OW = { done: z === 4 || z === OWI ? [0, 1, 2, 3].filter((k) => z === 4 || k < 1) : [], day: 0.2, got: [], fl: null, b: -1 };
      keepSaved(sv);
      startZone(z, null); zoneSave({});
    } else if (mode === "arena") {
      // the trial of the arena: a kit like the Crater's, all the planets, the base of the save left alone (OW is a copy)
      up = { dmg: 2, rate: 1, hp: 2, gren: 1, sh: 0 }; cur = 0; score = 0; lives = diff.lives;
      OW = Object.assign({ done: [], day: 0.2, got: [], fl: null, b: -1 }, sv && sv.ow ? structuredClone(sv.ow) : {}, { reach: PLANETS.length - 1 });
      startZone(AR_Z, null);
    } else if (mode === "nerea") {
      // straight to Nerea from the title: a little kit to make up for the upgrades of Vesper
      up = { dmg: 1, rate: 0, hp: 1, gren: 0, sh: 0 }; cur = 30; score = 0; lives = diff.lives;
      OW = { done: [], day: 0.2, got: [], fl: null, b: -1 };
      keepSaved(sv);
      startZone(NEI, null); zoneSave({});
    } else {
      up = { dmg: 0, rate: 0, hp: 0, gren: 0, sh: 0 }; cur = 0; score = 0; lives = diff.lives;
      OW = { done: [], day: 0.2, got: [], fl: null, b: -1 };
      MAP.fog = null; mapForget();
      startZone(0, null); zoneSave({});
    }
    titleT = 0; state = "play"; menu = null; overlay.classList.add("hidden"); keysUp(); lastT = performance.now(); syncControls();
  }

