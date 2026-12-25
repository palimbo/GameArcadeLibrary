  // ---------- the map: a minimap in the corner, and a big one (M, or a tap on the minimap) with the filters ----------
  // the minimap turns with the view like the compass ("up" is where you look); the big one has north up.
  // The ground is drawn once per zone from the walk grid, and shows only where you have been (the explored part is kept per zone);
  // crystals, crates and pieces appear once seen up close, or found by the drone or the radar.
  const MAP_KEY = "vesp-mappa", MAP_FKEY = "vesp-mappa-filtri", FOG_CELL = 3, FOG_R = 26;
  const MAP_F = [
    { id: "mini", name: "Minimappa", grp: 0, col: "#7ef0d8" },
    { id: "turn", name: "Gira con la visuale", grp: 0, col: "#7ef0d8" },
    { id: "ground", name: "Terreno", grp: 0, col: "#d9a184" },
    { id: "fog", name: "Solo zone esplorate", grp: 0, col: "#8a90c8" },
    { id: "enemy", name: "Nemici", grp: 1, col: "#ff4a4a" },
    { id: "mother", name: "Madre", grp: 1, col: "#ff3a6a" },
    { id: "drone", name: "Drone", grp: 1, col: "#7ad8ff" },
    { id: "cry", name: "Cristalli", grp: 1, col: "#e888ff" },
    { id: "crate", name: "Casse", grp: 1, col: "#ffd27a" },
    { id: "piece", name: "Pezzi della navetta", grp: 1, col: "#7ef0d8" },
    { id: "obj", name: "Obiettivi", grp: 1, col: "#ffc85a" },
    { id: "beacon", name: "Fari", grp: 1, col: "#7ad8ff" },
    { id: "place", name: "Navetta e missioni", grp: 1, col: "#e8eef8" },
    { id: "vein", name: "Vene (col radar)", grp: 1, col: "#c0c8d8" },
    { id: "pin", name: "Segnaposto", grp: 1, col: "#b6ff6a" },
  ];
  const MAP = { img: null, vis: null, fog: null, fogC: null, fogN: 0, dirty: false, saveT: 0, seen: new Set(), range: 45, pin: null, pos: null, f: {}, open: false, from: "" };
  function mapFilters() {
    let o = {}; try { o = JSON.parse(load(MAP_FKEY)) || {}; } catch { o = {}; }
    for (const f of MAP_F) MAP.f[f.id] = o[f.id] !== undefined ? !!o[f.id] : true;
  }
  mapFilters();
  const MP = [0, 0];
  function hexRGB(h) { return [parseInt(h.slice(1, 3), 16), parseInt(h.slice(3, 5), 16), parseInt(h.slice(5, 7), 16)]; }
  function mapBuild() {
    const n = WN, c = document.createElement("canvas"); c.width = c.height = n;
    const g = c.getContext("2d"), im = g.createImageData(n, n), d = im.data;
    const bio = Z.open ? ZONES.map((q) => [hexRGB(q.pal.g1), hexRGB(q.pal.r2)]) : null, own = [hexRGB(Z.pal.g1), hexRGB(Z.pal.r2)];
    let pc = own, bk = -1;
    for (let j = 0; j < n; j++) for (let k = 0; k < n; k++) {
      const x = k - HALF, z = j - HALF, w = WG[j * n + k], o = (j * n + k) * 4;
      if (bio && (k % 3 === 0 || bk < 0)) { const b = bioAt(x, z); if (b !== bk) { bk = b; pc = bio[BIO[b].z]; } }
      if (w > 1.2) { const l = 0.8 + clamp(heightAt(x, z) * 0.03, -0.2, 0.2); const f = pc[0]; d[o] = Math.min(255, f[0] * l + 40); d[o + 1] = Math.min(255, f[1] * l + 40); d[o + 2] = Math.min(255, f[2] * l + 40); d[o + 3] = 200; }
      else if (w > 0) { d[o] = 245; d[o + 1] = 240; d[o + 2] = 225; d[o + 3] = 230; }
      else { d[o] = pc[1][0] * 0.35; d[o + 1] = pc[1][1] * 0.35; d[o + 2] = pc[1][2] * 0.4 + 10; d[o + 3] = 215; }
      if (bio && k % 3 === 0) bk = -1;
    }
    g.putImageData(im, 0, 0); MAP.img = c; MAP.seen.clear(); MAP.pin = null;
    // the explored part: one cell every 3 m, kept per zone
    const fn = Math.ceil(n / FOG_CELL); MAP.fogN = fn; MAP.fog = new Uint8Array(fn * fn);
    try { const s = load(`${MAP_KEY}-${ZI}`); if (s) { const b = atob(s); if (b.length === fn * fn) for (let i = 0; i < b.length; i++) MAP.fog[i] = b.charCodeAt(i); } } catch { /* a broken save: start again */ }
    MAP.fogC = document.createElement("canvas"); MAP.fogC.width = MAP.fogC.height = fn;
    MAP.vis = document.createElement("canvas"); MAP.vis.width = MAP.vis.height = n;
    const fg = MAP.fogC.getContext("2d"); fg.fillStyle = "#fff";
    for (let i = 0; i < fn * fn; i++) if (MAP.fog[i]) fg.fillRect(i % fn, (i / fn) | 0, 1, 1);
    MAP.dirty = true; MAP.saveT = 0;
  }
  function mapSave() {
    if (!MAP.fog) return; let s = "";
    for (let i = 0; i < MAP.fog.length; i += 4096) s += String.fromCharCode.apply(null, MAP.fog.subarray(i, i + 4096));
    store(`${MAP_KEY}-${ZI}`, btoa(s)); MAP.saveT = 0;
  }
  window.addEventListener("pagehide", () => { if (MAP.fog) mapSave(); });
  function mapForget() { for (let i = 0; i < ZONES.length; i++) unstore(`${MAP_KEY}-${i}`); }
  // what you have been near: the cells within FOG_R of the astronaut
  function mapReveal(dt) {
    if (!MAP.fog) return;
    const fn = MAP.fogN, cr = Math.ceil(FOG_R / FOG_CELL), gx = Math.floor((P.x + HALF) / FOG_CELL), gz = Math.floor((P.z + HALF) / FOG_CELL);
    const fg = MAP.fogC.getContext("2d"); let any = false; fg.fillStyle = "#fff";
    for (let j = gz - cr; j <= gz + cr; j++) for (let i = gx - cr; i <= gx + cr; i++) {
      if (i < 0 || j < 0 || i >= fn || j >= fn || MAP.fog[j * fn + i]) continue;
      const dx = (i + 0.5) * FOG_CELL - HALF - P.x, dz = (j + 0.5) * FOG_CELL - HALF - P.z;
      if (dx * dx + dz * dz > FOG_R * FOG_R) continue;
      MAP.fog[j * fn + i] = 1; fg.fillRect(i, j, 1, 1); any = true;
    }
    if (any) { MAP.dirty = true; MAP.saveT = MAP.saveT || 0.001; }
    if (MAP.pin && Math.hypot(MAP.pin.x - P.x, MAP.pin.z - P.z) < 3.5) { MAP.pin = null; tone(1100, 0.12, "sine", 0.03); } // reached: the pin goes away
    if (MAP.saveT > 0) { MAP.saveT += dt; if (MAP.saveT > 5) mapSave(); }
  }
  // the ground as it should look now: only the explored part, with soft edges
  function mapGround() {
    if (!MAP.f.fog) return MAP.img;
    if (MAP.dirty) {
      const g = MAP.vis.getContext("2d"), n = WN;
      g.globalCompositeOperation = "source-over"; g.clearRect(0, 0, n, n); g.drawImage(MAP.img, 0, 0);
      g.globalCompositeOperation = "destination-in"; g.imageSmoothingEnabled = true; g.drawImage(MAP.fogC, 0, 0, MAP.fogN * FOG_CELL, MAP.fogN * FOG_CELL);
      g.globalCompositeOperation = "source-over"; MAP.dirty = false;
    }
    return MAP.vis;
  }
  function mapSee() {
    const r2 = 24 * 24, near = (x, z) => (x - P.x) * (x - P.x) + (z - P.z) * (z - P.z) < r2;
    for (const q of PK) if (q.on && (q.kind === "rare" || q.kind === "cry") && near(q.x, q.z)) MAP.seen.add(q);
    if (crate && near(crate.x, crate.z)) MAP.seen.add(crate);
    if (piece && near(piece.x, piece.z)) MAP.seen.add(piece);
  }
  // draws the map on g around (ox, oz): o.R set → a round minimap of radius R, things far away kept on the rim;
  // o.side set → the whole zone in a square of that side. s = pixels per metre, yaw = the direction at the top
  function mapDraw(g, o) {
    const F = MAP.f, s = o.s, co = Math.cos(o.yaw), si = Math.sin(o.yaw), cx = o.cx, cy = o.cy, R = o.R || 1e9;
    const pt = (x, z) => { const dx = x - o.ox, dz = z - o.oz; MP[0] = cx - s * (dx * co - dz * si); MP[1] = cy - s * (dx * si + dz * co); return Math.hypot(MP[0] - cx, MP[1] - cy); };
    const edge = (x, z, m) => { const d = pt(x, z); if (o.R && d > R - m) { const k = (R - m) / d; MP[0] = cx + (MP[0] - cx) * k; MP[1] = cy + (MP[1] - cy) * k; return true; } return false; };
    const near = (x, z) => Math.hypot(x - P.x, z - P.z) < MAP.range; // the swarm shows only around you, on the big map too
    const dot = (r, col) => { g.fillStyle = col; g.beginPath(); g.arc(MP[0], MP[1], r, 0, TAU); g.fill(); };
    const dia = (r, col) => { g.save(); g.translate(MP[0], MP[1]); g.rotate(Math.PI / 4); g.fillStyle = col; g.fillRect(-r, -r, r * 2, r * 2); g.strokeStyle = "rgba(0,0,0,0.6)"; g.lineWidth = 1; g.strokeRect(-r, -r, r * 2, r * 2); g.restore(); };
    const k = o.k || 1; // symbols a little bigger on the big map
    g.save();
    g.beginPath(); if (o.R) g.arc(cx, cy, R, 0, TAU); else g.rect(cx - o.side / 2, cy - o.side / 2, o.side, o.side);
    g.fillStyle = o.R ? "rgba(8,12,24,0.72)" : "rgba(8,12,24,0.92)"; g.fill(); g.clip();
    if (F.ground && MAP.img) { g.save(); g.transform(-s * co, -s * si, s * si, -s * co, cx, cy); g.translate(-o.ox - HALF - 0.5, -o.oz - HALF - 0.5); g.imageSmoothingEnabled = !o.R; g.drawImage(mapGround(), 0, 0); g.restore(); }
    else if (!F.ground && F.fog && MAP.fog) { // no ground: the explored part as a faint shape
      g.save(); g.transform(-s * co, -s * si, s * si, -s * co, cx, cy); g.translate(-o.ox - HALF, -o.oz - HALF); g.globalAlpha = 0.18; g.imageSmoothingEnabled = true; g.drawImage(MAP.fogC, 0, 0, MAP.fogN * FOG_CELL, MAP.fogN * FOG_CELL); g.restore();
    }
    // the ship, the missions on the open planet, the beacons
    if (F.place && Z.ship && pt(Z.ship[0], Z.ship[1]) < R + 4) { g.fillStyle = "#e8eef8"; g.strokeStyle = "rgba(0,0,0,0.6)"; g.lineWidth = 1; g.beginPath(); g.moveTo(MP[0], MP[1] - 4 * k); g.lineTo(MP[0] + 3.5 * k, MP[1] + 3 * k); g.lineTo(MP[0] - 3.5 * k, MP[1] + 3 * k); g.closePath(); g.fill(); g.stroke(); }
    if (F.place && Z.open) for (const st of Z.sites) {
      const done = OW.done.includes(st.z); if (pt(st.x, st.zz) > R + 6) continue;
      g.strokeStyle = done ? "#7ee08a" : nextSite() === st ? "#ffd27a" : "#cfe3ff"; g.lineWidth = 1.5; g.beginPath(); g.arc(MP[0], MP[1], 4 * k, 0, TAU); g.stroke();
      if (!o.R) { g.font = "800 11px system-ui, sans-serif"; g.textAlign = "center"; g.textBaseline = "top"; g.fillStyle = g.strokeStyle; g.fillText(ZONES[st.z].name, MP[0], MP[1] + 7 * k); }
    }
    if (F.place) for (const s of shrines) if (pt(s.x, s.z) < R + 4) { // the shrines: a ring with the symbol's colour, green once solved
      const c = GLYPH_COL[s.g]; g.strokeStyle = s.done ? "#7ee08a" : `rgb(${(c[0] * 255) | 0},${(c[1] * 255) | 0},${(c[2] * 255) | 0})`; g.lineWidth = 1.5;
      g.beginPath(); g.moveTo(MP[0], MP[1] - 3.5 * k); g.lineTo(MP[0] + 3.5 * k, MP[1] + 2.5 * k); g.lineTo(MP[0] - 3.5 * k, MP[1] + 2.5 * k); g.closePath(); g.stroke();
      if (!o.R) { g.font = "700 10px system-ui, sans-serif"; g.textAlign = "center"; g.textBaseline = "top"; g.fillStyle = g.strokeStyle; g.fillText("Santuario", MP[0], MP[1] + 6 * k); }
    }
    if (F.beacon) for (const b of beacons) if (pt(b.x, b.z) < R + 4) { g.fillStyle = b.on ? "rgba(122,216,255,0.45)" : "#7ad8ff"; g.fillRect(MP[0] - 2 * k, MP[1] - 2 * k, 4 * k, 4 * k); }
    if (F.vein && Z.open && built.some((b) => b.d.id === "radar" && b.on)) for (const v of veins) { if (v.hp > 0 && near(v.x, v.z) && pt(v.x, v.z) < R) { g.fillStyle = MIN[v.m].col; g.fillRect(MP[0] - 1.5 * k, MP[1] - 1.5 * k, 3 * k, 3 * k); } }
    // crystals, crates, pieces of the ship: once seen, or found by the drone or the radar
    const radar = !Z.open && baseN("radar");
    if (F.cry) for (const q of PK) {
      if (!q.on || (q.kind !== "rare" && q.kind !== "cry")) continue;
      if (!MAP.seen.has(q) && !(q.kind === "rare" && radar)) continue;
      if (pt(q.x, q.z) < R) { if (q.kind === "rare") dia(2.5 * k, "#e888ff"); else dot(1.8 * k, "#7ef0d8"); }
    }
    if (F.crate && crate && !crate.open && (MAP.seen.has(crate) || radar) && pt(crate.x, crate.z) < R) { const h = 3 * k; g.fillStyle = "#ffd27a"; g.strokeStyle = "rgba(0,0,0,0.6)"; g.lineWidth = 1; g.fillRect(MP[0] - h, MP[1] - h, h * 2, h * 2); g.strokeRect(MP[0] - h, MP[1] - h, h * 2, h * 2); }
    if (F.piece && piece && piece.on && MAP.seen.has(piece) && pt(piece.x, piece.z) < R) dia(3.5 * k, "#7ef0d8");
    if (BUD.on) for (const q of BUD.pings) {
      const c = q.col === "#e888ff" ? F.cry : q.col === "#ffd27a" ? F.crate : q.col === "#7ef0d8" ? F.piece : F.vein;
      if (c) { edge(q.x, q.z, 4); dia(3 * k, q.col); }
    }
    // the swarm: red dots
    if (F.enemy) for (const e of EN) { if (!e.on || e.dead || e.st === "rise" || !near(e.x, e.z)) continue; if (pt(e.x, e.z) < R) dot((e.type === "nest" ? 3.4 : e.type === "armor" ? 2.6 : 2) * k, "#ff4a4a"); }
    // the drones
    if (F.drone && BUD.on && pt(BUD.x, BUD.z) < R) dot(2.2 * k, "#7ad8ff");
    if (F.drone && drone && !(drone.st === "done" && BUD.on) && pt(drone.x, drone.z) < R) dot(2.6 * k, drone.st === "down" ? "#ffb35a" : "#7ad8ff");
    // your pin, the task (cyan) and the objective (gold), on the rim when far
    if (F.pin && MAP.pin) { edge(MAP.pin.x, MAP.pin.z, 5); const x = MP[0], y = MP[1]; g.strokeStyle = "rgba(0,0,0,0.7)"; g.lineWidth = 1; g.fillStyle = "#b6ff6a"; g.beginPath(); g.moveTo(x, y); g.lineTo(x - 3.5 * k, y - 6 * k); g.arc(x, y - 7 * k, 3.6 * k, Math.PI * 0.83, Math.PI * 0.17); g.closePath(); g.fill(); g.stroke(); }
    if (F.obj && Z.open && OW.task && TOBJ.on) { edge(TOBJ.x, TOBJ.z, 4); dia(2.6 * k, "#7ae8ff"); }
    if (F.obj && QOBJ.on) { edge(QOBJ.x, QOBJ.z, 4); dia(2.8 * k, "#9cff7a"); }
    if (F.obj && Z.open && EOBJ.on) { edge(EOBJ.x, EOBJ.z, 4); dia((2.8 + Math.sin(clock * 5) * 0.5) * k, "#ff9a3a"); }
    if (F.obj && OBJ.on) { edge(OBJ.x, OBJ.z, 5); dia(3.4 * k, "#ffc85a"); }
    // the Mother: a big red dot that throbs, kept on the rim when far
    if (F.mother && boss.on && !boss.dead) { edge(boss.x, boss.z, 6); dot((4.5 + Math.sin(clock * 6) * 0.8) * k, "#ff3a6a"); g.strokeStyle = "#ffc8e4"; g.lineWidth = 1.2; g.stroke(); }
    g.restore();
    // rim, north, and you
    g.strokeStyle = "rgba(126,240,216,0.55)"; g.lineWidth = 1.5; g.beginPath();
    if (o.R) g.arc(cx, cy, R, 0, TAU); else g.rect(cx - o.side / 2, cy - o.side / 2, o.side, o.side); g.stroke();
    if (o.R) {
      const rn = angDiff(o.yaw, Math.PI), nx = cx - Math.sin(rn) * R, ny = cy - Math.cos(rn) * R;
      g.beginPath(); g.arc(nx, ny, 6, 0, TAU); g.fillStyle = "rgba(10,12,24,0.85)"; g.fill();
      g.font = "900 9px system-ui, sans-serif"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillStyle = "#ffb35a"; g.fillText("N", nx, ny + 0.5);
    }
    pt(P.x, P.z);
    g.save(); g.translate(MP[0], MP[1]); g.scale(k, k); g.rotate(-angDiff(o.yaw, P.yaw));
    g.beginPath(); g.moveTo(0, -5.5); g.lineTo(4, 4); g.lineTo(0, 2); g.lineTo(-4, 4); g.closePath();
    g.fillStyle = "#ffffff"; g.fill(); g.strokeStyle = "rgba(0,0,0,0.75)"; g.lineWidth = 1; g.stroke(); g.restore();
  }
  // the minimap, from drawHud; with touch, a see-through button over it opens the big map
  const mapBtn = document.getElementById("mapBtn");
  window.addEventListener("resize", () => { MAP.btnK = ""; });
  function drawMinimap(cx, cy, R) {
    MAP.pos = MAP.f.mini ? { cx, cy, R } : null;
    const bk = MAP.f.mini && touchMode ? `${cx},${cy},${R},${W}` : "off";
    if (bk !== MAP.btnK) {
      MAP.btnK = bk; mapBtn.style.display = bk === "off" ? "none" : "block";
      if (bk !== "off") { const r = stage.getBoundingClientRect(), k = r.width / W; Object.assign(mapBtn.style, { left: r.left + (cx - R) * k + "px", top: r.top + (cy - R) * k + "px", width: 2 * R * k + "px", height: 2 * R * k + "px" }); }
    }
    if (!MAP.f.mini) return;
    mapSee();
    mapDraw(hc, { cx, cy, R, s: R / MAP.range, yaw: MAP.f.turn ? cam.yaw : Math.PI, ox: P.x, oz: P.z });
  }
