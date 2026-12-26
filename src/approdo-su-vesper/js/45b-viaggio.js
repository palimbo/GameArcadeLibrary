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
  function travelHere() { return !!Z.ship && (Z.open || Z.seq === 1) && (OW.reach || 0) >= 1 && !LIFT.on && !ROV.on; }
  function travelBusy() {
    if (EN.some((e) => e.on && !e.dead && e.type !== "nest" && Math.hypot(e.x - P.x, e.z - P.z) < 18)) return "Prima scaccia lo sciame qui intorno: non si decolla sotto attacco.";
    if (Object.values(CRT).some((c) => c.mode === "follow")) return "Prima porta alla base chi ti segue: non lo lasciamo qui.";
    return "";
  }
  function openTravel() {
    const busy = travelBusy(); if (busy) { say(busy, true); return; }
    state = "shop"; keysUp(); if (document.pointerLockElement) document.exitPointerLock();
    menu = () => {
      const here = plIdx(ZI), list = [];
      for (let k = 0; k <= Math.min(OW.reach || 0, PLANETS.length - 1); k++) {
        const pl = PLANETS[k], z = travelZone(k);
        const what = k === 0 ? "il pianeta aperto, con la base e i superstiti" : `${ZONES[z].name}${OW.tro && OW.tro.includes("boss" + k) ? " · boss già sconfitto" : ""}`;
        list.push(`<button type="button" class="upg" data-travel="${k}" ${k === here ? "disabled" : ""}>${pl.name.toUpperCase()}${k === here ? " · SEI QUI" : ""}<span>${what}</span></button>`);
      }
      showOverlay(`<h2>VIAGGIO</h2><p>ORA: «Dove andiamo? Punti, potenziamenti e cristalli vengono con noi; la base e i campi restano dove li hai lasciati.»</p>
        <div class="upgs">${list.join("")}</div><p class="muted">Sui pianeti si riparte dalla prima zona.</p><button class="start" data-close>RESTA QUI</button>`, true);
    };
    menu(); syncControls();
  }
  function travelTo(k) {
    if (!(k >= 0 && k <= (OW.reach || 0)) || k === plIdx(ZI)) { closeShop(); return; }
    if (Z.open) { owKeep(); saveBase(); }
    if (k === 0) startZone(OWI, { got: OW.got, fl: OW.fl, b: -1, st: 0 });
    else startZone(travelZone(k), null);
    titleT = 0; zoneSave({}); SND.beacon();
    state = "play"; menu = null; overlay.classList.add("hidden"); keysUp(); lastT = performance.now(); syncControls();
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
