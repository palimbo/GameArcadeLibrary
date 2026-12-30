  // ---------- the journey: back to Vesper, or to a planet already reached ----------
  // OW.reach is the farthest planet reached (its place in PLANETS). Once it is past Vesper, the ship of the open
  // planet and the ship in the first zone of every other planet open the journey menu: Vesper (the open planet, with
  // the base) or the first zone of a planet already reached. Points, upgrades, crystals and reserves go along; the
  // progress inside the zone that is left starts again next time (the base and the camps stay, they are in OW).
  const plIdx = (z) => PLANETS.indexOf(planetOf(z));
  function reachNote() {
    let k = Math.max(OW.reach || 0, plIdx(ZI));
    // saves from before the journey: the camps and the trophies of the bosses say where the player has been
    for (const z in OW.camps || {}) k = Math.max(k, plIdx(+z));
    for (const id of OW.tro || []) { const m = /^boss(\d+)$/.exec(id); if (m) k = Math.max(k, Math.min(PLANETS.length - 1, +m[1] + 1)); }
    OW.reach = k;
  }
  const travelZone = (k) => (k === 0 ? OWI : PLANETS[k].zones[0]);
  // from the ship of the open planet, of the first zone of a planet, or of a secret zone (to give up and go home)
  function travelHere() { return !TRIAL && !!Z.ship && (Z.open || Z.seq === 1 || Z.secret !== undefined || Z.arena) && (OW.reach || 0) >= 1 && !LIFT.on && !ROV.on; }
  const travelFrom = () => (Z.secret !== undefined || Z.finale || Z.arena ? -1 : plIdx(ZI)); // from Astrea every planet is a journey away // in a secret zone even its own planet is a journey away
  function travelBusy() {
    if (EN.some((e) => e.on && !e.dead && e.type !== "nest" && Math.hypot(e.x - P.x, e.z - P.z) < 18)) return "Prima scaccia lo sciame qui intorno: non si decolla sotto attacco.";
    if (Object.values(CRT).some((c) => c.mode === "follow")) return "Prima porta alla base chi ti segue: non lo lasciamo qui.";
    return "";
  }
  function openTravel() {
    const busy = travelBusy(); if (busy) { say(busy, true); return; }
    state = "shop"; keysUp(); if (document.pointerLockElement) document.exitPointerLock();
    menu = () => {
      const here = travelFrom(), list = [], secret = [];
      for (let k = 0; k <= Math.min(OW.reach || 0, PLANETS.length - 1); k++) {
        const pl = PLANETS[k], z = travelZone(k);
        const what = k === 0 ? "il pianeta aperto, con la base e i superstiti" : `${ZONES[z].name}${OW.tro && OW.tro.includes("boss" + k) ? " · boss già sconfitto" : ""}`;
        list.push(`<button type="button" class="upg" data-travel="${k}" ${k === here ? "disabled" : ""}>${pl.name.toUpperCase()}${k === here ? " · SEI QUI" : ""}<span>${what}</span></button>`);
        // the secret zone of the planet, once its boss is down
        const S = SECRET[k]; if (!S || !secretOpen(k)) continue;
        const now = ZI === S.z, won = secretWon(k);
        secret.push(`<button type="button" class="upg" data-secret="${k}" ${now ? "disabled" : ""}>${S.name.toUpperCase()}${now ? " · SEI QUI" : ""}<span>${pl.name}, zona segreta · ${S.boss}${won ? (S.f ? " già sconfitta" : " già sconfitto") : ", più forte"}</span></button>`);
      }
      const more = secret.length ? `<h3>ZONE SEGRETE</h3><div class="upgs">${secret.join("")}</div><p class="muted">Guardiani e boss sono più forti della difficoltà scelta.</p>` : "";
      // the end of the journey: Astrea, once the seven bosses are down
      const now = AST_Z.includes(ZI);
      const fin = astOpen() ? `<h3>LA ROTTA DELLE STELLE</h3><div class="upgs"><button type="button" class="upg" data-astrea ${now ? "disabled" : ""} style="--c:#ffe6a0">ASTREA${now ? " · SEI QUI" : ""}<span>il faro dei custodi, alla fine della rotta${astWon() ? " · l'equipaggio è già a casa" : ": la scialuppa del Pellicano è lì"}</span></button></div>` : "";
      showOverlay(`<h2>VIAGGIO</h2><p>ORA: «Dove andiamo? Punti, potenziamenti e cristalli vengono con noi; la base e i campi restano dove li hai lasciati.»</p>
        <div class="upgs">${list.join("")}</div><p class="muted">Sui pianeti si riparte dalla prima zona.</p>${fin}${arenaTravelHTML()}${more}<button class="start" data-close>RESTA QUI</button>`, true);
    };
    menu(); syncControls();
  }
  function travelGo(z, sv) {
    if (Z.open) { owKeep(); saveBase(); }
    startZone(z, sv);
    titleT = 0; zoneSave({}); SND.beacon();
    state = "play"; menu = null; overlay.classList.add("hidden"); keysUp(); lastT = performance.now(); syncControls();
  }
  function travelTo(k) {
    if (!(k >= 0 && k <= (OW.reach || 0)) || k === travelFrom()) { closeShop(); return; }
    if (k === 0) travelGo(OWI, { got: OW.got, fl: OW.fl, b: -1, st: 0 });
    else travelGo(travelZone(k), null);
  }
  function travelSecret(k) {
    const S = SECRET[k];
    if (!S || !secretOpen(k) || k > (OW.reach || 0) || ZI === S.z) { closeShop(); return; }
    travelGo(S.z, null);
  }
  function travelAstrea() {
    if (!astOpen() || AST_Z.includes(ZI)) { closeShop(); return; }
    travelGo(AST_Z[0], null);
  }
  // the stronger boss of a secret zone is down: a trophy, a feat, and home to Vesper
  function secretDone() {
    const k = Z.secret, S = SECRET[k], first = !secretWon(k);
    if (first) { addScore(2500 + lives * 400); cur += 60; }
    state = "end"; keysUp(); if (document.pointerLockElement) document.exitPointerLock();
    addTrophy("eco" + k); feat("eco");
    const all = SECRET.every((q, i) => secretWon(i)); if (all) feat("echi");
    const record = saveRecord();
    OW.reach = Math.max(OW.reach || 0, k);
    store(SAVE_KEY, JSON.stringify({ z: OWI, up, cr: cur, sc: score, lv: DIFFICULTIES[difficulty].lives, b: -1, st: 0, d: difficulty, ow: OW, got: OW.got, fl: OW.fl }));
    const n = SECRET.filter((q, i) => secretWon(i)).length;
    menu = () => showOverlay(
      `<h3>${PLANETS[k].name.toUpperCase()} · ZONA SEGRETA</h3><h2>${S.bar} ${S.f ? "È CADUTA" : "È CADUTO"}</h2>
       <p>${S.bye}</p>
       <p>${first ? "Premio: <b>◆ 60</b> cristalli e un trofeo nuovo per la bacheca. " : ""}Zone segrete vinte: <b>${n} su ${SECRET.length}</b>.</p>
       <p>Punti: <b>${nf(score)}</b> · ${DIFFICULTIES[difficulty].label}</p>
       ${record ? "<p style='color:var(--gold)'>★ NUOVO RECORD! ★</p>" : ""}
       <div class="row"><button class="start" data-start data-mode="resume">TORNA SU VESPER</button></div>`);
    menu(); syncControls();
  }
  // a new adventure throws away the base: ask first, when there is one
  const saveHasBase = () => { const sv = readSave(), o = sv && sv.ow; return !!(o && ((o.base && o.base.length) || (o.done && o.done.length) || (o.reach || 0) > 0)); };
  let newBack = null;
  function confirmNew() { newBack = menu; menu = confirmNewMenu; confirmNewMenu(); }
  function confirmNewMenu() {
    showOverlay(`<h2>DA CAPO?</h2><p>Una nuova avventura riparte dalla Piana dei Cristalli e <b>cancella la base</b>, i campi, i superstiti, le missioni e i trofei del viaggio salvato.</p>
      <div class="row"><button class="alt" type="button" data-start data-mode="new!">SÌ, RICOMINCIA</button><button class="start" type="button" data-keep>NO, TIENI IL VIAGGIO</button></div>`);
  }
  function keepJourney() { menu = newBack; newBack = null; if (menu) menu(); else showTitle(); }
