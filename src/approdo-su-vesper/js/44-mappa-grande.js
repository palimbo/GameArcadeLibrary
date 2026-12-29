  // ---------- the big map: the whole zone, the filters, and a pin where you tap ----------
  function openMap(from) {
    if (state !== "play" && state !== "paused") return;
    MAP.from = from || (state === "paused" ? "pause" : "play");
    if (state === "play") { state = "paused"; keysUp(); if (document.pointerLockElement) { lockQuiet = true; document.exitPointerLock(); } }
    mapSee(); MAP.open = true; menu = mapMenu; mapMenu(); syncControls();
  }
  function closeMap() {
    MAP.open = false; menu = null;
    if (MAP.from === "pause") { showPause(); syncControls(); return; }
    state = "play"; overlay.classList.add("hidden"); lastT = performance.now(); syncControls();
  }
  function mapMenu() {
    const chip = (f) => `<button type="button" class="mf${MAP.f[f.id] ? " on" : ""}" data-mf="${f.id}" style="--c:${f.col}" aria-pressed="${MAP.f[f.id]}"><i></i>${f.name}</button>`;
    const pinTxt = MAP.pin ? `Segnaposto a ${Math.round(Math.hypot(MAP.pin.x - P.x, MAP.pin.z - P.z))} m · <button type="button" class="mlink" data-unpin>toglilo</button>` : (touchMode ? "Tocca" : "Clicca") + " la mappa per mettere un segnaposto";
    showOverlay(`<div class="mapbox">
      <div class="mapcol"><h3>MAPPA · ${Z.name.toUpperCase()}</h3><canvas id="bigMap"></canvas><p class="muted mapnote">${pinTxt}</p></div>
      <div class="mapcol mapside">
        <h3>MAPPA</h3><div class="mfs">${MAP_F.filter((f) => f.grp === 0).map(chip).join("")}</div>
        <h3>COSA MOSTRA</h3><div class="mfs">${MAP_F.filter((f) => f.grp === 1).map(chip).join("")}</div>
        <div class="row"><button type="button" class="mlink" data-mfall="1">tutto</button><button type="button" class="mlink" data-mfall="0">niente</button></div>
        <button class="start" type="button" data-mapclose>${MAP.from === "pause" ? "INDIETRO" : "CONTINUA"}</button>
        <p class="muted mapkeys">${touchMode ? "" : "M apre e chiude la mappa"}</p>
      </div></div>`);
    const c = overlay.querySelector("#bigMap");
    const land = window.innerWidth > window.innerHeight;
    const side = Math.max(160, Math.floor(Math.min(land ? window.innerHeight - 110 : window.innerWidth - 40, land ? window.innerWidth * 0.55 : window.innerHeight * 0.5, 620)));
    const dpr = Math.min(2, window.devicePixelRatio || 1);
    c.style.width = side + "px"; c.style.height = side + "px"; c.width = Math.round(side * dpr); c.height = Math.round(side * dpr);
    const g = c.getContext("2d"); g.setTransform(dpr, 0, 0, dpr, 0, 0);
    const s = (side - 8) / (HALF * 2);
    MAP.big = { side, s };
    mapDraw(g, { cx: side / 2, cy: side / 2, side, s, yaw: Math.PI, ox: 0, oz: 0, k: Math.max(1.3, Math.min(2, side / 260)) });
    g.font = "900 12px system-ui, sans-serif"; g.textAlign = "center"; g.textBaseline = "top"; g.fillStyle = "#ffb35a"; g.fillText("N", side / 2, 6);
  }
  function mapWire() { // called once the menus are set up
  overlay.addEventListener("click", (e) => {
    if (e.target.closest("[data-map]") && state === "paused") { openMap("pause"); return; }
    if (!MAP.open) return;
    const q = (sel) => e.target.closest(sel); let el;
    if ((el = q("[data-mf]"))) { MAP.f[el.dataset.mf] = !MAP.f[el.dataset.mf]; store(MAP_FKEY, JSON.stringify(MAP.f)); MAP.dirty = true; mapMenu(); return; }
    if ((el = q("[data-mfall]"))) { for (const f of MAP_F) if (f.grp === 1) MAP.f[f.id] = el.dataset.mfall === "1"; store(MAP_FKEY, JSON.stringify(MAP.f)); mapMenu(); return; }
    if (q("[data-unpin]")) { MAP.pin = null; mapMenu(); return; }
    if (q("[data-mapclose]")) { closeMap(); return; }
  });
  overlay.addEventListener("pointerdown", (e) => {
    if (!MAP.open || e.target.id !== "bigMap") return;
    const r = e.target.getBoundingClientRect(), b = MAP.big;
    const x = ((e.clientX - r.left) / r.width) * b.side - b.side / 2, y = ((e.clientY - r.top) / r.height) * b.side - b.side / 2;
    // north up: +x to the right, +z down (the same turn as the minimap facing north)
    const wx = x / b.s, wz = y / b.s;
    if (MAP.pin && Math.hypot(wx - MAP.pin.x, wz - MAP.pin.z) * b.s < 14) MAP.pin = null;
    else { MAP.pin = { x: clamp(wx, -HALF, HALF), z: clamp(wz, -HALF, HALF) }; MAP.f.pin = true; tone(900, 0.08, "sine", 0.02); }
    mapMenu();
  });
  mapBtn.addEventListener("click", () => openMap());
  }
  function drawHud() {
    hc.setTransform(hudScale, 0, 0, hudScale, 0, 0);
    hc.clearRect(0, 0, W, H);
    if (!gl) return;
    if (state !== "play" && state !== "paused" && state !== "shop") return;
    if (LIFT.on) { liftHud(); return; }
    const T = touchMode, right = W - (T ? 58 : 10);
    hc.textBaseline = "middle";
    // hurt flash and low health
    const low = P.hp < maxHp() * 0.3 && !P.dead ? (Math.sin(clock * 6) * 0.5 + 0.5) * 0.35 : 0;
    if (STORM.flash > 0 || STORM.sky > 0) { hc.fillStyle = `rgba(215,225,255,${Math.min(0.55, STORM.flash * 0.6 + STORM.sky * 0.12)})`; hc.fillRect(0, 0, W, H); }
    if (flashT > 0 || low > 0) {
      const g = hc.createRadialGradient(W / 2, H / 2, Math.min(W, H) * 0.3, W / 2, H / 2, Math.max(W, H) * 0.7);
      g.addColorStop(0, "rgba(255,40,40,0)"); g.addColorStop(1, `rgba(255,40,40,${Math.max(flashT * 1.4, low)})`); hc.fillStyle = g; hc.fillRect(0, 0, W, H);
    }
    // popups (points)
    hc.font = "800 12px system-ui, sans-serif"; hc.textAlign = "center";
    for (const p of POP) if (p.on && project(p.x, p.y, p.z)) { hc.globalAlpha = 1 - p.t / 1.1; textS(p.s, SP[0], SP[1], "#ffe08a"); }
    hc.globalAlpha = 1;
    // objective marker in the world
    if (OBJ.on && state === "play" && project(OBJ.x, heightAt(OBJ.x, OBJ.z) + 3.2, OBJ.z)) {
      const x = clamp(SP[0], 16, W - 16), y = clamp(SP[1], 60, H - 40), d = Math.hypot(OBJ.x - P.x, OBJ.z - P.z);
      if (d > 4) {
        const b = Math.sin(clock * 4) * 2;
        hc.save(); hc.translate(x, y + b); hc.rotate(Math.PI / 4); hc.fillStyle = "rgba(255,200,90,0.9)"; hc.strokeStyle = "rgba(40,20,0,0.8)"; hc.lineWidth = 1.5; hc.fillRect(-5, -5, 10, 10); hc.strokeRect(-5, -5, 10, 10); hc.restore();
        hc.font = "700 12px system-ui, sans-serif"; textS(`${Math.round(d)} m`, x, y + 16 + b, "#ffe0a0");
      }
    }
    if (Z.open && state === "play") for (const st of Z.sites) {
      const d = Math.hypot(st.x - P.x, st.zz - P.z); if (d > 70 || !project(st.x, heightAt(st.x, st.zz) + 6, st.zz)) continue;
      hc.globalAlpha = clamp((70 - d) / 20, 0, 1); hc.font = "800 12px system-ui, sans-serif"; hc.textAlign = "center";
      textS(ZONES[st.z].name + (OW.done.includes(st.z) ? " ✓" : ""), SP[0], SP[1], nextSite() === st ? "#ffd27a" : "#cfe3ff"); hc.globalAlpha = 1;
    }
    // --- top left: health, shield, heat, grenades
    let x = 10, y = 12;
    hc.textAlign = "left"; hc.font = "800 12px system-ui, sans-serif";
    const hw = T && portrait ? 112 : 140;
    bar(x, y, hw, 10, P.hp / maxHp(), P.hp < maxHp() * 0.3 ? "#ff5a4a" : "#7ee08a");
    if (shMax() > 0) bar(x, y - 5, hw, 4, P.sh / shMax(), "#7ad8ff", "rgba(0,0,0,0.3)");
    hc.fillStyle = "#fff"; hc.font = "800 10px system-ui, sans-serif"; hc.fillText("SALUTE", x + 5, y + 5.5);
    if (Z.swamp) { y += 14; bar(x, y, hw, 6, P.o2 / 100, P.o2 < 25 ? (Math.sin(clock * 10) > 0 ? "#ff5a4a" : "#b8e060") : "#b8e060"); hc.fillStyle = "#fff"; hc.font = "800 8px system-ui, sans-serif"; hc.fillText("MASCHERA", x + 4, y + 5); }
    else if (Z.resonance && RES.st !== "calm") { y += 14; bar(x, y, hw, 6, RES.st === "burst" ? RES.t / 9 : RES.k, Math.sin(clock * 10) > 0 ? "#ff9ae0" : "#c8a0ff"); hc.fillStyle = "#fff"; hc.font = "800 8px system-ui, sans-serif"; hc.fillText("RISONANZA", x + 4, y + 5); }
    else if (Z.dune) { y += 14; const hot = P.hot >= 100; bar(x, y, hw, 6, P.hot / 100, hot ? (Math.sin(clock * 10) > 0 ? "#ff5a4a" : "#ffb040") : P.hot > 70 ? "#ff8a3a" : "#ffc870"); hc.fillStyle = "#fff"; hc.font = "800 8px system-ui, sans-serif"; hc.fillText(inShade(P.x, P.z) ? "CALDO · OMBRA" : "CALDO", x + 4, y + 5); }
    else if (Z.sea) {
      y += 14; const tk = tideK(), up = SEA.rising || SEA.addK > 0.05;
      bar(x, y, hw, 6, tk, tk > 0.7 ? "#4aa8ff" : "#5ad8e8");
      hc.fillStyle = "#fff"; hc.font = "800 8px system-ui, sans-serif"; hc.fillText(`MAREA ${up ? "▲" : "▼"} ${tk > 0.66 ? "ALTA" : tk < 0.33 ? "BASSA" : ""}`, x + 4, y + 5);
    }
    if (Z.open) { y += 14; bar(x, y, hw, 6, P.o2 / 100, P.o2 < 25 ? (Math.sin(clock * 10) > 0 ? "#ff5a4a" : "#7ad8ff") : "#7ad8ff"); hc.fillStyle = "#fff"; hc.font = "800 8px system-ui, sans-serif"; hc.fillText("OSSIGENO", x + 4, y + 5); }
    if (ROV.on && rovS("nos")) { y += 14; const k = ROV.nos / rovS("nos").tank; bar(x, y, hw, 6, k, ROV.boost > 0 ? "#ffffff" : "#9ad8ff"); hc.fillStyle = "#fff"; hc.font = "800 8px system-ui, sans-serif"; hc.fillText("NOS", x + 4, y + 5); }
    y += 20;
    for (let i = 0; i < grenMax(); i++) { hc.beginPath(); hc.arc(x + 6 + i * 15, y + 2, 5, 0, TAU); hc.fillStyle = i < P.gren ? "#ffb040" : "rgba(255,255,255,0.18)"; hc.fill(); }
    if (P.dodgeCd > 0) bar(x + grenMax() * 15 + 6, y, 30, 4, 1 - P.dodgeCd / 0.7, "#7ef0d8");
    // --- the minimap: under the bars; in portrait low on the left, above the stick
    // up here, under the bars: far from the sticks and the thumbs
    { const R = portrait ? 34 : 40; drawMinimap(12 + R, y + (portrait ? 12 : 14) + R, R); hc.textAlign = "left"; hc.textBaseline = "middle"; }
    // --- top right: score, crystals, reserves
    hc.textAlign = "right";
    if (score !== lastScore) { lastScore = score; scoreStr = nf(score); }
    if (cur !== lastCur) { lastCur = cur; curStr = "◆ " + cur; }
    hc.font = "900 17px system-ui, sans-serif"; textS(scoreStr, right, 15, "#fff");
    hc.font = "800 13px system-ui, sans-serif"; textS(curStr, right, 34, "#7ef0d8");
    hc.font = "700 12px system-ui, sans-serif"; textS(livesStr(), right, 51, "#c8d0e0");
    if (placing && state === "play") {
      hc.textAlign = "center"; hc.font = "800 12px system-ui, sans-serif";
      textS(`${placing.name.toUpperCase()} · ${costStr(placing.cost)}`, W / 2, H - (portrait ? 168 : 82), "#cfe3ff");
      textS(GH.ok ? (touchMode ? "POSA · RUOTA · ANNULLA" : "clic: posa · R: ruota · B: annulla") : "Non qui: " + GH.why, W / 2, H - (portrait ? 150 : 64), GH.ok ? "#7ef0d8" : "#ff8a7a"); hc.textAlign = "right";
    }
    if (mining && !placing && state === "play") { hc.textAlign = "center"; hc.font = "800 12px system-ui, sans-serif"; textS(touchMode ? "RAGGIO MINERARIO" : "RAGGIO MINERARIO · F per il blaster", W / 2, H - (portrait ? 150 : 64), "#ffd27a"); hc.textAlign = "right"; }
    // --- top centre: compass and objective
    const cxm = W / 2, cw = portrait ? 150 : 210, cy0 = portrait ? 78 : 13;
    rr2(cxm - cw / 2, cy0 - 9, cw, 18, 9); hc.fillStyle = "rgba(10,12,24,0.55)"; hc.fill();
    hc.save(); hc.beginPath(); hc.rect(cxm - cw / 2 + 4, cy0 - 9, cw - 8, 18); hc.clip();
    hc.font = "800 11px system-ui, sans-serif"; hc.textAlign = "center";
    const pxPerRad = cw / 2.6;
    for (let k = 0; k < 8; k++) {
      const a = (k / 8) * TAU, rel = angDiff(cam.yaw, a + Math.PI), sx2 = cxm - rel * pxPerRad;
      if (Math.abs(rel) > 1.5) continue;
      if (k % 2 === 0) { hc.fillStyle = k === 0 ? "#ffb35a" : "rgba(255,255,255,0.75)"; hc.fillText("NESO"[k / 2], sx2, cy0 + 1); }
      else { hc.fillStyle = "rgba(255,255,255,0.35)"; hc.fillRect(sx2 - 0.5, cy0 - 3, 1, 6); }
    }
    for (const s of shrines) if (!s.done) { const rel = angDiff(cam.yaw, Math.atan2(s.x - P.x, s.z - P.z)), sx2 = cxm - rel * pxPerRad; if (Math.abs(rel) < 1.4) { hc.strokeStyle = "#e0b0ff"; hc.lineWidth = 1.5; hc.beginPath(); hc.moveTo(sx2, cy0 + 2); hc.lineTo(sx2 + 3.5, cy0 + 8); hc.lineTo(sx2 - 3.5, cy0 + 8); hc.closePath(); hc.stroke(); } }
    for (const b of beacons) if (!b.on) { const rel = angDiff(cam.yaw, Math.atan2(b.x - P.x, b.z - P.z)), sx2 = cxm - rel * pxPerRad; if (Math.abs(rel) < 1.4) { hc.fillStyle = "#7ad8ff"; hc.fillRect(sx2 - 2, cy0 + 4, 4, 4); } }
    if (MAP.pin && MAP.f.pin) { const rel = angDiff(cam.yaw, Math.atan2(MAP.pin.x - P.x, MAP.pin.z - P.z)), sx2 = cxm - rel * pxPerRad; if (Math.abs(rel) < 1.4) { hc.fillStyle = "#b6ff6a"; hc.beginPath(); hc.arc(sx2, cy0 + 5, 3, 0, TAU); hc.fill(); } }
    hc.restore(); hc.textAlign = "center";
    if (OBJ.on) {
      const rel = angDiff(cam.yaw, Math.atan2(OBJ.x - P.x, OBJ.z - P.z)), sx2 = cxm - clamp(rel, -1.25, 1.25) * pxPerRad;
      hc.fillStyle = "#ffc85a"; hc.beginPath();
      if (Math.abs(rel) > 1.25) { const sg = Math.sign(-rel); hc.moveTo(sx2 + sg * 7, cy0); hc.lineTo(sx2 - sg * 3, cy0 - 7); hc.lineTo(sx2 - sg * 3, cy0 + 7); }
      else { hc.moveTo(sx2, cy0 + 1); hc.lineTo(sx2 - 6, cy0 - 9); hc.lineTo(sx2 + 6, cy0 - 9); }
      hc.fill();
      if (OBJ.label !== lastObj) { lastObj = OBJ.label; objStr = "▸ " + OBJ.label; }
      if (Z.open && built.some((b) => b.d.id === "radar" && b.on)) { // the radar: the veins around, on the compass
        hc.save(); hc.beginPath(); hc.rect(cxm - cw / 2 + 4, cy0 - 9, cw - 8, 18); hc.clip();
        for (const v of veins) { if (v.hp <= 0) continue; const d = Math.hypot(v.x - P.x, v.z - P.z); if (d > 70) continue; const rel = angDiff(cam.yaw, Math.atan2(v.x - P.x, v.z - P.z)); if (Math.abs(rel) > 1.25) continue; hc.fillStyle = MIN[v.m].col; hc.globalAlpha = 1 - d / 80; hc.fillRect(cxm - rel * pxPerRad - 2, cy0 + 3, 4, 4); }
        hc.globalAlpha = 1; hc.restore();
      }
      hc.font = "800 12px system-ui, sans-serif"; textS(objStr, cxm, cy0 + 19, "#ffe0a0");
    }
    let yy = cy0 + 34;
    if (BUD.on && BUD.pings.length) {
      hc.save(); hc.beginPath(); hc.rect(cxm - cw / 2 + 4, cy0 - 9, cw - 8, 18); hc.clip();
      for (const q of BUD.pings) { const rel = angDiff(cam.yaw, Math.atan2(q.x - P.x, q.z - P.z)); if (Math.abs(rel) > 1.3) continue; hc.fillStyle = q.col; hc.save(); hc.translate(cxm - rel * pxPerRad, cy0 - 3); hc.rotate(Math.PI / 4); hc.fillRect(-3, -3, 6, 6); hc.restore(); }
      hc.restore();
    }
    if (Z.open && OW.task && state === "play") {
      if (TOBJ.on) {
        const rel = angDiff(cam.yaw, Math.atan2(TOBJ.x - P.x, TOBJ.z - P.z)), sx2 = cxm - clamp(rel, -1.25, 1.25) * pxPerRad;
        hc.fillStyle = "#7ae8ff"; hc.beginPath();
        if (Math.abs(rel) > 1.25) { const sg = Math.sign(-rel); hc.moveTo(sx2 + sg * 6, cy0 + 2); hc.lineTo(sx2 - sg * 2, cy0 - 4); hc.lineTo(sx2 - sg * 2, cy0 + 8); }
        else { hc.moveTo(sx2, cy0 - 1); hc.lineTo(sx2 - 5, cy0 + 8); hc.lineTo(sx2 + 5, cy0 + 8); }
        hc.fill();
      }
      hc.font = "700 11px system-ui, sans-serif"; textS("◇ " + taskLabel(), cxm, yy, "#9ef0ff"); yy += 16;
    }
    if (QOBJ.on && state === "play") { // the side mission: a green mark and its line
      const rel = angDiff(cam.yaw, Math.atan2(QOBJ.x - P.x, QOBJ.z - P.z)), sx2 = cxm - clamp(rel, -1.25, 1.25) * pxPerRad;
      hc.fillStyle = "#9cff7a"; hc.beginPath();
      if (Math.abs(rel) > 1.25) { const sg = Math.sign(-rel); hc.moveTo(sx2 + sg * 6, cy0 + 2); hc.lineTo(sx2 - sg * 2, cy0 - 4); hc.lineTo(sx2 - sg * 2, cy0 + 8); }
      else { hc.moveTo(sx2, cy0 - 1); hc.lineTo(sx2 - 5, cy0 + 8); hc.lineTo(sx2 + 5, cy0 + 8); }
      hc.fill();
      hc.font = "700 11px system-ui, sans-serif"; textS("❖ " + (portrait ? QOBJ.step : QOBJ.label), cxm, yy, "#bfffa8"); yy += 16;
    }
    if (Z.open && EV.k && state === "play") {
      if (EOBJ.on) {
        const rel = angDiff(cam.yaw, Math.atan2(EOBJ.x - P.x, EOBJ.z - P.z)), sx2 = cxm - clamp(rel, -1.25, 1.25) * pxPerRad;
        hc.fillStyle = "#ff9a3a"; hc.beginPath();
        if (Math.abs(rel) > 1.25) { const sg = Math.sign(-rel); hc.moveTo(sx2 + sg * 6, cy0 + 2); hc.lineTo(sx2 - sg * 2, cy0 - 4); hc.lineTo(sx2 - sg * 2, cy0 + 8); }
        else { hc.moveTo(sx2, cy0 - 1); hc.lineTo(sx2 - 5, cy0 + 8); hc.lineTo(sx2 + 5, cy0 + 8); }
        hc.fill();
      }
      const lb = EV.k === "carovana" ? ` (${EV.herd.filter((g) => g.hp > 0).length}/7)` : EV.k === "capsula" && EV.landed && !EV.open ? (capsuleGuard() ? ": libera il posto" : ": aprila") : "";
      hc.font = "700 11px system-ui, sans-serif"; textS("✦ " + EV_NAMES[EV.k] + lb, cxm, yy, "#ffc08a"); yy += 16;
    }
    // --- top right, under the reserves: the minerals in the backpack; in portrait the compass and its lines
    // sit right there, so the list starts under them
    if (Z.open && OW.inv) {
      let iy = portrait ? Math.max(68, yy + 4) : 68; hc.textAlign = "right"; hc.font = "800 11px system-ui, sans-serif";
      for (const m of MIN) { const n = OW.inv[m.id] || 0; if (!n) continue; textS(`${m.name} ${n}`, right - 12, iy, n >= cap() ? "#ffd27a" : "#e8eef8"); hc.fillStyle = m.col; hc.save(); hc.translate(right - 4, iy - 4); hc.rotate(Math.PI / 4); hc.fillRect(-3, -3, 6, 6); hc.restore(); iy += 14; }
      hc.textAlign = "center";
    }
    if (!Z.open && baseN("radar")) {
      hc.save(); hc.beginPath(); hc.rect(cxm - cw / 2 + 4, cy0 - 9, cw - 8, 18); hc.clip(); hc.fillStyle = "#e888ff";
      const mark = (x, z) => { const rel = angDiff(cam.yaw, Math.atan2(x - P.x, z - P.z)); if (Math.abs(rel) < 1.3) { hc.save(); hc.translate(cxm - rel * pxPerRad, cy0 + 5); hc.rotate(Math.PI / 4); hc.fillRect(-2.5, -2.5, 5, 5); hc.restore(); } };
      for (const p of PK) if (p.on && p.kind === "rare") mark(p.x, p.z);
      if (crate && !crate.open) mark(crate.x, crate.z);
      hc.restore();
    }
    for (const p of pylons) if (p.charging) { bar(cxm - 60, yy, 120, 6, p.charge, "#5ae8c8"); hc.font = "700 12px system-ui, sans-serif"; textS("pilone in carica", cxm, yy + 14, "#b0fff0"); yy += 28; }
    if (drone && drone.st !== "done") { bar(cxm - 50, yy, 100, 5, drone.st === "down" ? drone.t / 6 : drone.hp / drone.max, drone.st === "down" ? "#ffb35a" : "#7ad8ff"); hc.font = "700 12px system-ui, sans-serif"; textS(drone.st === "down" ? "drone: riavvio" : "drone", cxm, yy + 13, "#c8e8ff"); yy += 26; }
    if (boss.on && !boss.dead) {
      const bw = portrait ? 220 : 260; hc.font = "900 12px system-ui, sans-serif"; textS(`${bossBar("MADRE DELLO SCIAME")} · FASE ${boss.phase} DI 4`, cxm, yy + 2, "#ff9ac8");
      let tot = 0, mx = 0; for (const s of boss.sacs) { tot += Math.max(0, s.hp); mx += s.max; }
      const k = boss.phase === 1 ? 0.5 + 0.5 * (tot / mx) : 0.5 * (boss.core / boss.coreMax);
      bar(cxm - bw / 2, yy + 10, bw, 7, k, boss.phase >= 4 ? "#ff3a6a" : boss.phase === 3 ? "#ff7a4a" : "#ff5ab0");
      // where the next phases begin
      hc.fillStyle = "rgba(255,255,255,0.75)"; for (const q of [0.5, 0.5 * PH3, 0.5 * PH4]) hc.fillRect(Math.round(cxm - bw / 2 + bw * q) - 1, yy + 8, 2, 11);
      hc.font = "700 11px system-ui, sans-serif"; textS(PH_NAME[boss.phase], cxm, yy + 31, "#ffc8e4"); yy += 42;
    }
    if (LEV.on && !LEV.dead) {
      const bw = portrait ? 220 : 260; hc.font = "900 12px system-ui, sans-serif"; textS(`${bossBar("LEVIATANO DELLE MAREE")} · FASE ${LEV.phase} DI 3`, cxm, yy + 2, "#9ae8ff");
      let tot = 0, mx = 0; for (const g of LEV.gills) { tot += Math.max(0, g.hp); mx += g.max; }
      const k = LEV.phase === 1 ? 0.5 + 0.5 * (tot / mx) : 0.5 * (LEV.core / LEV.coreMax);
      bar(cxm - bw / 2, yy + 10, bw, 7, k, LEV.phase >= 3 ? "#3a8aff" : LEV.phase === 2 ? "#4ac0ff" : "#5ae8e0");
      hc.fillStyle = "rgba(255,255,255,0.75)"; for (const q of [0.5, 0.5 * LEV_PH3]) hc.fillRect(Math.round(cxm - bw / 2 + bw * q) - 1, yy + 8, 2, 11);
      hc.font = "700 11px system-ui, sans-serif"; textS(LEV_PH[LEV.phase], cxm, yy + 31, "#c8f4ff"); yy += 42;
    }
    if (VL.on && !VL.dead) {
      const bw = portrait ? 220 : 260; hc.font = "900 12px system-ui, sans-serif"; textS(`${bossBar("LA VELÀRA")} · FASE ${VL.phase} DI 3`, cxm, yy + 2, "#a8e8ff");
      let tot = 0, mx = 0; for (const q of VL.lan) { tot += Math.max(0, q.hp); mx += q.max; }
      const k = VL.phase === 1 ? 0.5 + 0.5 * (tot / mx) : 0.5 * (VL.heart / VL.heartMax);
      bar(cxm - bw / 2, yy + 10, bw, 7, k, VL.phase >= 3 ? "#e0a040" : VL.phase === 2 ? "#60b8ff" : "#80e8ff");
      hc.fillStyle = "rgba(255,255,255,0.75)"; for (const q of [0.5, 0.5 * VL_PH3]) hc.fillRect(Math.round(cxm - bw / 2 + bw * q) - 1, yy + 8, 2, 11);
      hc.font = "700 11px system-ui, sans-serif"; textS(VL.open > 0 ? "cuore scoperto!" : VL_PH[VL.phase], cxm, yy + 31, VL.open > 0 ? "#ffe0a0" : "#d8f4ff"); yy += 42;
    }
    if (DV.on && !DV.dead) {
      const bw = portrait ? 220 : 260; hc.font = "900 12px system-ui, sans-serif"; textS(`${bossBar("IL DIVORADUNE")} · FASE ${DV.phase} DI 3`, cxm, yy + 2, "#ffd090");
      let tot = 0, mx = 0; for (const q of DV.sacs) { tot += Math.max(0, q.hp); mx += q.max; }
      const k = DV.phase === 1 ? 0.5 + 0.5 * (tot / mx) : 0.5 * (DV.core / DV.coreMax);
      bar(cxm - bw / 2, yy + 10, bw, 7, k, DV.phase >= 3 ? "#ff6a3a" : DV.phase === 2 ? "#ff9a4a" : "#ffc060");
      hc.fillStyle = "rgba(255,255,255,0.75)"; for (const q of [0.5, 0.5 * DV_PH3]) hc.fillRect(Math.round(cxm - bw / 2 + bw * q) - 1, yy + 8, 2, 11);
      hc.font = "700 11px system-ui, sans-serif"; textS(DV.open > 0 ? "gola scoperta!" : DV_PH[DV.phase], cxm, yy + 31, DV.open > 0 ? "#ffe0a0" : "#fff0d8"); yy += 42;
    }
    if (FA.on && !FA.dead) {
      const bw = portrait ? 220 : 260; hc.font = "900 12px system-ui, sans-serif"; textS(`IL CUORE DEL FARO · FASE ${FA.phase} DI 3`, cxm, yy + 2, "#ffe6a0");
      let tot = 0, mx = 0; for (const q of FA.lens) { tot += Math.max(0, q.hp); mx += q.max; }
      const k = FA.phase < 3 ? 0.5 + 0.5 * (tot / mx) : 0.5 * (FA.heart / FA.heartMax);
      bar(cxm - bw / 2, yy + 10, bw, 7, k, FA.phase >= 3 ? "#ff9a5a" : FA.phase === 2 ? "#ffd070" : "#fff0b0");
      hc.font = "700 11px system-ui, sans-serif"; textS(FA.open > 0 ? "cuore scoperto!" : FA.phase < 3 ? `${FA_PH[FA.phase]}: ${lensLeft()} su 7` : FA_PH[3], cxm, yy + 24, FA.open > 0 ? "#ffe0a0" : "#f8f0e0"); yy += 36;
    }
    if (CO.on && !CO.dead) {
      const bw = portrait ? 220 : 260; hc.font = "900 12px system-ui, sans-serif"; textS(`${bossBar("IL COLOSSO DI CRISTALLO")} · FASE ${CO.phase} DI 3`, cxm, yy + 2, "#e0c8ff");
      let tot = 0, mx = 0; for (const q of CO.plates) { tot += Math.max(0, q.hp); mx += q.max; }
      const k = CO.phase === 1 ? 0.5 + 0.5 * (tot / mx) : 0.5 * (CO.heart / CO.heartMax);
      bar(cxm - bw / 2, yy + 10, bw, 7, k, CO.phase >= 3 ? "#ff6ad5" : CO.phase === 2 ? "#c890ff" : "#9ae8ff");
      hc.fillStyle = "rgba(255,255,255,0.75)"; for (const q of [0.5, 0.5 * CO_PH3]) hc.fillRect(Math.round(cxm - bw / 2 + bw * q) - 1, yy + 8, 2, 11);
      if (CO.charge > 0.02) bar(cxm - bw / 2, yy + 19, bw * CO.charge, 3, 1, "#fff0b0");
      hc.font = "700 11px system-ui, sans-serif"; textS(CO.st === "stun" ? (CO.phase >= 2 ? "in ginocchio: cuore scoperto!" : "sovraccarico di luce!") : CO.open > 0 ? "cuore scoperto!" : CO_PH[CO.phase], cxm, yy + 31, CO.open > 0 || CO.st === "stun" ? "#ffe0a0" : "#f0e8ff"); yy += 42;
    }
    if (Z.sky && Z.gusts && GUST.st !== "calm" && !GUST.calm) {
      // where the gust blows: an arrow turned with the view
      const cs = Math.sin(cam.yaw), cc = Math.cos(cam.yaw), f = GUST.x * cs + GUST.z * cc, rt = -GUST.x * cc + GUST.z * cs, a = Math.atan2(rt, -f), bl = GUST.st === "blow" || Math.sin(clock * 12) > 0;
      hc.font = "900 12px system-ui, sans-serif"; textS(GUST.st === "warn" ? "RAFFICA IN ARRIVO" : "RAFFICA!", cxm, yy + 2, bl ? "#ffffff" : "#a8d8ff");
      hc.save(); hc.translate(cxm, yy + 22); hc.rotate(a); hc.fillStyle = "#e8f6ff"; hc.strokeStyle = "rgba(0,0,0,0.5)"; hc.lineWidth = 2;
      hc.beginPath(); hc.moveTo(0, -11); hc.lineTo(8, 2); hc.lineTo(3, 2); hc.lineTo(3, 11); hc.lineTo(-3, 11); hc.lineTo(-3, 2); hc.lineTo(-8, 2); hc.closePath(); hc.stroke(); hc.fill(); hc.restore(); yy += 40;
    }
    if (GG.on && !GG.dead) {
      const bw = portrait ? 220 : 260; hc.font = "900 12px system-ui, sans-serif"; textS(`${bossBar("IL GORGO")} · FASE ${GG.phase} DI 3`, cxm, yy + 2, "#c8f080");
      let tot = 0, mx = 0; for (const q of GG.sacs) { tot += Math.max(0, q.hp); mx += q.max; }
      const k = GG.phase === 1 ? 0.5 + 0.5 * (tot / mx) : 0.5 * (GG.core / GG.coreMax);
      bar(cxm - bw / 2, yy + 10, bw, 7, k, GG.phase >= 3 ? "#e0a020" : GG.phase === 2 ? "#c8d040" : "#8ad040");
      hc.fillStyle = "rgba(255,255,255,0.75)"; for (const q of [0.5, 0.5 * GG_PH3]) hc.fillRect(Math.round(cxm - bw / 2 + bw * q) - 1, yy + 8, 2, 11);
      hc.font = "700 11px system-ui, sans-serif"; textS(GG.open > 0 ? "bocca aperta!" : GG_PH[GG.phase], cxm, yy + 31, GG.open > 0 ? "#ffc0c8" : "#e8f8c8"); yy += 42;
    }
    if (NB.on && !NB.dead) {
      const bw = portrait ? 220 : 260; hc.font = "900 12px system-ui, sans-serif"; textS(`${bossBar("IL NEMBO")} · FASE ${NB.phase} DI 3`, cxm, yy + 2, "#c8b8ff");
      let tot = 0, mx = 0; for (const c of NB.cores) { tot += Math.max(0, c.hp); mx += c.max; }
      bar(cxm - bw / 2, yy + 10, bw, 7, tot / mx, NB.open > 0 ? "#ffe07a" : "#9a8aff");
      hc.fillStyle = "rgba(255,255,255,0.75)"; for (const q of [1 / 3, 2 / 3]) hc.fillRect(Math.round(cxm - bw / 2 + bw * q) - 1, yy + 8, 2, 11);
      hc.font = "700 11px system-ui, sans-serif"; textS(NB.open > 0 ? `nuclei scoperti! ${Math.ceil(NB.open)}` : NB_PH[NB.phase], cxm, yy + 31, NB.open > 0 ? "#ffe8a0" : "#ddd4ff"); yy += 42;
    }
    yy = arenaHud(cxm, yy);
    // --- crosshair
    if (state === "play" && !P.dead && AIM.on) {
      let ax, ay;
      if (!T && !cam.lock) { ax = (mouseNX * 0.5 + 0.5) * W; ay = (0.5 - mouseNY * 0.5) * H; } else if (!T) { ax = W / 2; ay = (0.5 - 0.06) * H; } else if (project(AIM.x, AIM.y, AIM.z)) { ax = SP[0]; ay = SP[1]; }
      if (ax !== undefined) {
        const lock = !!AIM.enemy;
        hc.strokeStyle = P.over ? "#ff5a4a" : lock ? "#ffd27a" : "rgba(255,255,255,0.9)"; hc.lineWidth = 2;
        hc.beginPath(); hc.arc(ax, ay, lock ? 8 : 10, 0, TAU); hc.stroke();
        hc.beginPath(); for (let k = 0; k < 4; k++) { const a = (k / 4) * TAU; hc.moveTo(ax + Math.cos(a) * 4, ay + Math.sin(a) * 4); hc.lineTo(ax + Math.cos(a) * 7, ay + Math.sin(a) * 7); } hc.stroke();
        if (P.over) { hc.font = "900 12px system-ui, sans-serif"; hc.textAlign = "center"; textS("SURRISCALDATO", ax, ay + 26, "#ff8a5a"); }
        if (P.heat > 0.02) { hc.strokeStyle = P.over ? "#ff5a4a" : "#ffb35a"; hc.lineWidth = 3; hc.beginPath(); hc.arc(ax, ay, 14, -Math.PI / 2, -Math.PI / 2 + TAU * P.heat); hc.stroke(); }
      }
    }
    // --- interaction prompt
    const act = state === "play" && !P.dead ? nearestAct() : null;
    hint = act ? actLabel(act) : "";
    if (actBtn) actBtn.classList.toggle("hot", !!act);
    if (hint) {
      const s = (T ? "AZIONE · " : "[E] ") + hint; hc.font = "800 13px system-ui, sans-serif"; hc.textAlign = "center";
      const w = hc.measureText(s).width + 22, py = portrait ? H * 0.62 : H * 0.7;
      rr2(W / 2 - w / 2, py - 13, w, 26, 13); hc.fillStyle = "rgba(10,12,24,0.75)"; hc.fill(); hc.strokeStyle = "rgba(255,200,90,0.8)"; hc.lineWidth = 1.5; hc.stroke();
      hc.fillStyle = "#ffe0a0"; hc.fillText(s, W / 2, py + 1);
    }
    // --- ORA on the radio
    if (msgCur) {
      const a = clamp(Math.min(msgT * 5, (msgDur + 0.4 - msgT) * 3), 0, 1);
      const bw = portrait ? W - 24 : Math.min(400, W - 2 * (T ? 130 : 40)), bx = W / 2 - bw / 2;
      hc.font = "600 13px system-ui, sans-serif";
      if (wrapCache.s !== msgCur || wrapCache.w !== bw) wrapCache = { s: msgCur, w: bw, lines: wrap(msgCur, bw - 58) };
      const lines = wrapCache.lines, bh = 14 + lines.length * 17, by = portrait || T ? (portrait && MAP.pos ? Math.max(yy + 4, MAP.pos.cy + MAP.pos.R + 6) : yy + 4) : H - bh - 12;
      hc.globalAlpha = a;
      rr2(bx, by, bw, bh, 10); hc.fillStyle = "rgba(8,14,26,0.82)"; hc.fill(); hc.strokeStyle = "rgba(126,240,216,0.55)"; hc.lineWidth = 1.5; hc.stroke();
      // ORA's badge: a little waveform
      hc.fillStyle = "#7ef0d8"; hc.font = "900 11px system-ui, sans-serif"; hc.textAlign = "center"; hc.fillText("ORA", bx + 22, by + 12);
      for (let k = 0; k < 5; k++) { const h2 = 3 + Math.abs(Math.sin(clock * 14 + k * 1.3)) * (msgT < msgDur - 0.5 ? 7 : 1); hc.fillRect(bx + 11 + k * 5, by + 24 - h2 / 2 + Math.min(6, lines.length * 3), 3, h2); }
      hc.textAlign = "left"; hc.font = "600 13px system-ui, sans-serif"; hc.fillStyle = "#eaf6ff";
      const shown = Math.floor(msgT * 55); let used = 0;
      for (let i = 0; i < lines.length; i++) { const L = lines[i]; if (used >= shown) break; const part = used + L.length <= shown ? L : L.slice(0, shown - used); hc.fillText(part, bx + 46, by + 15 + i * 17); used += L.length + 1; }
      hc.globalAlpha = 1;
    }
    // --- zone title, death
    if (titleT < 4.5) {
      const a = clamp(Math.min(titleT * 2, (4.5 - titleT) * 1.5), 0, 1); hc.globalAlpha = a; hc.textAlign = "center";
      hc.font = "800 13px system-ui, sans-serif"; textS(Z.arena ? "ONDATE SENZA FINE" : Z.secret !== undefined ? planetOf(ZI).name.toUpperCase() + " · ZONA SEGRETA" : Z.boss ? "SCONTRO FINALE" : Z.seq ? (Z.last ? planetOf(ZI).name.toUpperCase() + " · SCONTRO FINALE" : (planetOf(ZI).name + ", " + planetOf(ZI).sub).toUpperCase()) : Z.open ? "ESPLORAZIONE LIBERA" : `ZONA ${ZI + 1} DI 4`, W / 2, H * 0.36, "#ffb35a");
      hc.font = `900 ${portrait ? 26 : 30}px system-ui, sans-serif`; textS(Z.name.toUpperCase(), W / 2, H * 0.36 + 26, "#ffffff");
      hc.globalAlpha = 1;
    }
    if (P.dead) {
      hc.globalAlpha = clamp(P.deadT - 0.5, 0, 1); hc.textAlign = "center"; hc.font = "900 26px system-ui, sans-serif";
      textS(ARN.on ? "FINE DELLE ONDATE" : lives > 0 ? "SEGNALE DEBOLE…" : "SEGNALE PERSO", W / 2, H * 0.42, "#ff8a7a"); hc.globalAlpha = 1;
    }
    if (ending > 0) { hc.fillStyle = `rgba(255,240,220,${clamp(ending - 2, 0, 1)})`; hc.fillRect(0, 0, W, H); }
  }

