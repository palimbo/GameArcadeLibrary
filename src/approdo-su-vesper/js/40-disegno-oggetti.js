  // ---------- props of the zone ----------
  const PM2 = m4();
  function at(x, y, z, yaw = 0, s = 1) { const m = mIdent(PM2); mT(m, x, y, z); mRY(m, yaw); if (s !== 1) mS(m, s, s, s); return m; }
  // the trophies in their case: two shelves of four places (see b_troph in tools/vesper-modelli/base.py)
  function drawTrophies(b, y, t) {
    const a = (b.r * Math.PI) / 2, list = trophies().slice(0, TRO_MAX);
    list.forEach((q, i) => {
      const m = at(b.x, y, b.z, a); mT(m, -0.54 + 0.36 * (i % 4), i < 4 ? 0.6 : 1.25, 0.03);
      if (q.k === "piece") { mT(m, 0, 0.16, 0); mRY(m, t * 0.6 + i); mS(m, 0.17, 0.17, 0.17); draw(ME["piece" + q.q], m, 1, 1, 1, 1, 0.1); }
      else if (q.k === "boss") { const c = PLCOL[q.q] || PLCOL[0]; mT(m, 0, 0.2, 0); mRY(m, t * 0.8); mS(m, 0.55, 0.55, 0.55); draw(ME.orb, m, c[0], c[1], c[2], 1, 0.7 + Math.sin(t * 2 + i) * 0.2); }
      else if (q.k === "eco") { const c = PLCOL[q.q] || PLCOL[0]; mT(m, 0, 0.12, 0); mRY(m, t * 1.4 + i); mS(m, 0.42, 0.42, 0.42); draw(ME.cry, m, c[0] * 0.55, c[1] * 0.45, c[2] * 0.7, 1, 0.9 + Math.sin(t * 3 + i) * 0.3); } // a secret zone: a big crystal of the planet, darker and brighter
      else if (q.k === "faro") { mT(m, 0, 0.24, 0); mRY(m, t * 0.6); mS(m, 0.5, 0.5, 0.5); draw(ME.prismC, m, 1.2, 1.05, 0.7, 1, 0.9 + Math.sin(t * 2 + i) * 0.2); } // the end of the journey: a lens of the lighthouse
      else if (q.k === "arena") { mT(m, 0, 0.2, 0); mRY(m, t * 0.9 + i); mS(m, 0.4, 0.4, 0.4); draw(ME.orb, m, q.c[0], q.c[1], q.c[2], 1, 0.5 + Math.sin(t * 2 + i) * 0.2); } // the arena: a medal of bronze, silver or gold
      else if (q.k === "q") { mT(m, 0, 0.22, 0); mRY(m, t * 0.7 + i); mS(m, 0.3, 0.3, 0.3); draw(ME.cry, m, q.c[0], q.c[1], q.c[2], 1, 0.6 + Math.sin(t * 2 + i) * 0.2); } // a side mission: a crystal of its colour
      else if (/^shr/.test(q.id)) { const s = Z.shrines && Z.shrines.find((o) => "shr" + o.k === q.id); mT(m, 0, 0.2, 0); mRY(m, t * 0.5 + i); mS(m, 0.28, 0.28, 0.28); glyphM(s ? s.g : +q.id[3], m, 0.8 + Math.sin(t * 2 + i) * 0.15); }
      else { mT(m, 0, 0.02, 0); mRY(m, t * 0.5 + i); mS(m, 0.16, 0.16, 0.16); const k = q.id === "meteore" ? MI.am : q.id === "carovana" ? MI.ti : MI.qz; draw(ME.vein[0][k], m, q.id === "carovana" ? 1.1 : 1, q.id === "carovana" ? 0.9 : 1, q.id === "carovana" ? 0.5 : 1, 1, 0.35 + Math.sin(t * 2 + i) * 0.15); }
    });
    if (list.length && OWDAY < 0.5) light(b.x, y + 1.5, b.z, 4, 0.6, 1.0, 1.0);
  }
  // the picture of the planets: Vesper, and one more planet for each planet reached; the stars behind
  const PAINT_AT = [[-0.22, -0.06, 1], [0.15, 0.14, 0.42], [0.3, -0.13, 0.5], [0.02, -0.2, 0.34], [0.36, 0.2, 0.36], [-0.3, 0.2, 0.3], [0.42, -0.02, 0.32]];
  function drawPainting(b, y, t) {
    const a = (b.r * Math.PI) / 2, n = Math.min(PAINT_AT.length, planetsSeen());
    for (let i = 0; i < n; i++) {
      const P2 = PAINT_AT[i], c = PLCOL[i], m = at(b.x, y, b.z, a); mT(m, P2[0], 1.3 + P2[1], 0.06); mRY(m, t * 0.2 + i); mS(m, P2[2] * 0.75, P2[2] * 0.75, P2[2] * 0.3);
      draw(ME.orb, m, c[0], c[1], c[2], 1, 0.35);
    }
    for (let i = 0; i < 7; i++) { const m = at(b.x, y, b.z, a); mT(m, -0.42 + ((i * 0.37) % 0.84), 1.02 + ((i * 0.53) % 0.56), 0.06); mS(m, 0.05, 0.05, 0.02); draw(ME.orb, m, 1, 1, 0.9, 1, 0.8 + Math.sin(t * 3 + i * 2) * 0.3); }
  }
  function drawProps() {
    const t = clock;
    drawSwamp(); drawSky(); drawDune(); drawLux(); drawFaro();
    for (const r of rods) {
      const y = heightAt(r.x, r.z), k = r.full ? 1 : r.charge / ROD_FULL, on = r.on ? 0.5 + 0.5 * Math.sin(t * 8) : 0;
      draw(ME.rod, at(r.x, y, r.z));
      draw(ME.rodC, at(r.x, y, r.z, t * (r.on ? 3 : 0.3)), 0.5 + k * 0.5 + r.glow, 0.7 + k * 0.3 + r.glow, 1.2, 1, 0.15 + k * 1.2 + on * 0.6 + r.glow * 2 + (Z.nembo && r.cool > 0 ? -0.1 : 0));
    }
    for (const q of shells) {
      const gy = heightAt(q.x, q.z), m = at(q.x, gy - 0.25, q.z, q.yaw, 1.3); draw(ME.shellB, m);
      const l = at(q.x, gy - 0.25, q.z, q.yaw, 1.3); mT(l, 0, 0.62, 0); mRX(l, -q.lid * 1.1); draw(ME.shellL, l);
      if (!q.open) { const p = at(q.x + Math.sin(q.yaw) * 1.1, gy + 0.65, q.z + Math.cos(q.yaw) * 1.1); mS(p, 1.6, 1.6, 1.6); draw(ME.orb, p, 0.85, 1, 1, 1, 1.2 + Math.sin(t * 3) * 0.3); }
    }
    for (const b of beacons) {
      const y = heightAt(b.x, b.z); draw(ME.beacon, at(b.x, y, b.z));
      if (b.broken) { const m = at(b.x + 0.15, y - 0.25, b.z, 0.6); draw(ME.lampTop, m, 0.35, 0.3, 0.3, 1, 0.05); continue; }
      draw(ME.lampTop, at(b.x, y + Math.sin(t * 2) * 0.05, b.z, t * 0.8), b.on ? 0.5 : 1, b.on ? 1 : 0.35, b.on ? 1 : 0.3, 1, b.on ? 1.2 : 0.6);
    }
    if (Z.open) for (const st of Z.sites) {
      const y = heightAt(st.x, st.zz), done = OW.done.includes(st.z), nx = nextSite() === st;
      for (let k = 0; k < 4; k++) { const a = (k / 4) * TAU + 0.785; draw(ME.pylon, at(st.x + Math.cos(a) * 3.2, y, st.zz + Math.sin(a) * 3.2, -a)); }
      const m = at(st.x, y + 0.05, st.zz); mS(m, 3, 1, 3); draw(ME.disc, m, nx ? 1 : 0.5, nx ? 0.75 : 0.6, nx ? 0.3 : 0.6, 1, nx ? 0.9 + Math.sin(t * 3) * 0.3 : done ? 0.3 : 0.1);
    }
    for (const p of pylons) {
      const y = heightAt(p.x, p.z), k = p.on ? 1 : p.charge; draw(ME.pylon, at(p.x, y, p.z));
      draw(ME.pyGlow, at(p.x, y, p.z), lerp(0.6, 0.35, k), lerp(0.35, 1, k), lerp(0.9, 0.95, k), 1, 0.2 + k * 1.2 + (p.charging ? Math.sin(t * 10) * 0.3 : 0));
    }
    for (const b of built) {
      const d = b.d, y = d.deck ? b.deck - 1.6 : yOf(b), k = b.broken ? 0.42 : d.use && !b.on || d.id === "trap" && b.cd > 0 ? 0.72 : 1, m = at(b.x, y, b.z, (b.r * Math.PI) / 2);
      const LK = Z.open ? ERA_LOOK[era()] : ERA_LOOK[0]; draw(ME[d.m], m, k * LK[0], k * LK[1], k * LK[2], 1, LK[3]);
      if (b.l > 1) { const c = LVCOL[Math.min(b.l, 5) - 2]; draw(ME.b_lvl, at(b.x, y + ({ turret: 1.75, frost: 1.75, laser: 1.95 }[d.id] || TOPH[d.m] || 2) + 0.35 + Math.sin(t * 2 + b.x) * 0.08, b.z, t * 1.5, 1.6 + (b.l - 2) * 0.15), c[0], c[1], c[2], 1, 0.7 + (b.l - 2) * 0.15); }
      if (d.id === "turret") draw(ME.b_turretH, at(b.x, y + 1.05, b.z, b.yaw), k, k, k, 1, b.flash > 0 ? 0.6 : 0);
      if (d.id === "radar") draw(ME.b_radarD, at(b.x, y + 2.3, b.z, b.on ? t * 1.2 : 0.5), k, k, k);
      if (d.id === "wind") { const m2 = at(b.x, y + 4.2, b.z, (b.r * Math.PI) / 2); mT(m2, 0, 0, 0.55); mRZ(m2, t * (2.5 + (Z.sky ? GUST.k * 6 : 0))); draw(ME.b_windR, m2); }
      if (d.id === "frost") draw(ME.b_frostH, at(b.x, y + 1.05, b.z, b.yaw), k, k, k);
      if (d.id === "laser") {
        draw(ME.b_laserH, at(b.x, y + 1.2, b.z, b.yaw), k, k, k, 1, b.beam ? 0.4 : 0);
        if (b.beam) {
          const sx = b.x + Math.sin(b.yaw) * 1.44, sy = y + 1.37, sz = b.z + Math.cos(b.yaw) * 1.44, dx = b.beam[0] - sx, dy = b.beam[1] - sy, dz = b.beam[2] - sz, dd = Math.hypot(dx, dy, dz) || 1;
          const m = at(sx, sy, sz, Math.atan2(dx, dz)); mRX(m, -Math.asin(clamp(dy / dd, -1, 1))); mS(m, 0.06 + Math.random() * 0.03, 0.06, dd); mT(m, 0, 0, 0.5); draw(ME.wall, m, 1, 0.25, 0.25, 1, 0, 0, 2);
        }
      }
      if (d.id === "batt") { const a = (b.r * Math.PI) / 2, m2 = at(b.x + Math.sin(a) * 0.5, y + 0.4, b.z + Math.cos(a) * 0.5, a); mS(m2, 1, Math.max(0.02, b.ch) * 1.1, 1); draw(ME.b_battL, m2, b.ch > 0.25 ? 1 : 1.4, b.ch > 0.25 ? 1 : 0.6, b.ch > 0.25 ? 1 : 0.4); }
      if (d.id === "troph") drawTrophies(b, y, t);
      if (d.id === "paint") drawPainting(b, y, t);
      if (d.id === "ant") { b.talk = Math.max(0, (b.talk || 0) - animDt); const a = (b.r * Math.PI) / 2, m2 = at(b.x, y, b.z, a); mT(m2, 0, 3.3, -0.3); mRX(m2, 0.7); mT(m2, 0, 0.48, 0); mS(m2, 0.35, 0.35, 0.35); draw(ME.orb, m2, 1, 0.75, 0.3, 1, b.on ? 0.6 + Math.sin(t * 3) * 0.3 + b.talk * 2 : 0); if (b.talk > 0) light(b.x, y + 1.4, b.z, 5, 0.4, 1.2, 1.1); }
      if (d.id === "door") { const a = (b.r * Math.PI) / 2, c = Math.cos(a), s2 = Math.sin(a), o = b.open * 0.52; draw(ME.b_doorP, at(b.x + c * o, y, b.z - s2 * o, a)); draw(ME.b_doorP, at(b.x - c * o, y, b.z + s2 * o, a + Math.PI)); }
    }
    drawRover(); drawEvents(t);
    { const tw = eraTower(); if (tw) { const n = era() + 1; for (let k = 0; k < n; k++) draw(ME.b_eraS, at(tw.x, tw.y + k * 1.4, tw.z, k * 0.39)); draw(ME.b_eraT, at(tw.x, tw.y + n * 1.4, tw.z, t * 0.3), 1, 1, 1, 1, 0.2 + Math.sin(t * 2) * 0.1); if (OWDAY < 0.5) light(tw.x, tw.y + n * 1.4 + 1.8, tw.z, 8 + n * 2, 1.4, 1.1, 0.5); } }
    drawLiftShip(t);
    if (Z.open && Z.ship && baseN("shop")) for (const q of OW.done) {
      if (q < 0 || q > 3) continue; const L = SHIP_MOUNT[q], [sx, sz, yaw] = Z.ship;
      const m = at(sx, heightAt(sx, sz) + 0.4, sz, yaw); mRX(m, 0.18); mRZ(m, -0.22); mT(m, L[0], L[1], L[2]); mRY(m, t * 0.6 + q); mS(m, L[3], L[3], L[3]); draw(ME['piece' + q], m, 1, 1, 1, 1, 0.15 + Math.sin(t * 2 + q) * 0.1);
    }
    for (const v of veins) {
      if (v.hp <= 0) continue; const k = 0.55 + 0.45 * (v.hp / v.max), j = v.hit > 0 ? Math.sin(t * 60) * 0.03 : 0; v.hit -= animDt;
      const m = at(v.x + j, heightAt(v.x, v.z) - 0.15, v.z, v.yaw, v.s * k); draw(ME.vein[v.k][v.m], m, 1, 1, 1, 1, v.hit > 0 ? 0.25 : 0);
    }
    if (crate) { const y = heightAt(crate.x, crate.z); draw(ME.crate, at(crate.x, y, crate.z, 0.4), crate.open ? 0.6 : 1, crate.open ? 0.6 : 1, crate.open ? 0.6 : 1, 1, crate.open ? 0 : Math.sin(t * 3) * 0.3 + 0.3); }
    for (const p of PK) {
      if (!p.on) continue; const bob = p.vy || p.mag ? 0 : Math.sin(p.t * 2.5) * 0.12 + 0.25;
      if (p.kind === "cry") { const c = crysCol(); draw(ME.cry, at(p.x, p.y + bob, p.z, p.t * 1.5), c[0], c[1], c[2], 1, 0.5 + Math.sin(p.t * 4) * 0.25); }
      else if (p.kind === "rare") { const h = p.t * 0.7; draw(ME.rare, at(p.x, p.y + bob + 0.2, p.z, p.t), 0.8 + Math.sin(h) * 0.2, 0.75 + Math.sin(h + 2) * 0.25, 0.6 + Math.sin(h + 4) * 0.4, 1, 0.9); }
      else if (p.kind === "orb") draw(ME.orb, at(p.x, p.y + bob + 0.3, p.z, 0, 1 + Math.sin(p.t * 6) * 0.1), 0.4, 1, 0.5, 1, 1.4);
      else if (p.kind === "gnd") draw(ME.gren, at(p.x, p.y + bob + 0.3, p.z, p.t * 2, 1.6), 1, 1, 1, 1, 0.4);
      else if (p.kind === "met") { draw(ME.vein[0][p.val], at(p.x, p.y + bob * 0.5, p.z, p.t * 0.8, 0.32), 1, 1, 1, 1, 0.5 + Math.sin(p.t * 4) * 0.25); if (OWDAY < 0.5) light(p.x, p.y + 0.8, p.z, 3, 1.2, 0.7, 0.4); }
    }
    if (piece && piece.on) { const y = heightAt(piece.x, piece.z); const m = at(piece.x, y + 1.3 + Math.sin(t * 2) * 0.15, piece.z, t * 1.2); mRX(m, Math.sin(t) * 0.4); draw(ME['piece' + Math.min(ZI, 3)], m); }
    if (BUD.on) { const m = at(BUD.x, BUD.y, BUD.z, BUD.yaw); mS(m, 0.52, 0.52, 0.52); mRX(m, 0.08 + Math.sin(t * 2.1) * 0.05); draw(ME.drone, m, 1, 1, 1, 1, 0.15 + (BUD.flash > 0 ? 0.6 : 0)); }
    if (drone && !(drone.st === "done" && BUD.on)) {
      const d = drone, m = at(d.x, d.y, d.z, d.yaw); if (d.st === "down") mRZ(m, 0.6); else if (d.st === "move") mRX(m, 0.15);
      draw(ME.drone, m, d.hitT > 0 ? 2 : 1, d.st === "down" ? 0.5 : 1, d.st === "down" ? 0.5 : 1, 1, d.st === "down" ? 0 : 0.1);
    }
    for (const w of ice) {
      if (w.melt >= 1) continue; const y = heightAt(w.x, w.z); const m = at(w.x, y - w.melt * 6.5, w.z, w.yaw); draw(ME.iceWall, m, 1, 1, 1, 1, 0.35 + w.melt * 0.8, 0.4);
    }
    for (let i = 0; i < pads.length; i++) {
      const p = pads[i], y = heightAt(p.x, p.z); draw(ME.pedestal, at(p.x, y, p.z));
      draw(ME.pedGlyph, at(p.x, y, p.z), lerp(0.35, 1.2, p.glow), lerp(0.3, 0.9, p.glow), lerp(0.3, 0.4, p.glow), 1, p.glow * 1.2 + (p.inside ? 0.3 : 0));
      const a = Math.atan2(p.x, p.z - 18), lx = p.x + Math.sin(a) * 2.6, lz = p.z + Math.cos(a) * 2.6, ly = heightAt(lx, lz);
      draw(ME.brazier, at(lx, ly, lz)); if (p.glow > 0.05) { const m = at(lx, ly + Math.sin(t * 9) * 0.04, lz, t * 2, 1); mS(m, p.glow, p.glow * (1 + Math.sin(t * 13) * 0.1), p.glow); draw(ME.flame, m, 1.4, 0.8, 0.3, 1, 1.4); if (!SHP && Math.random() < 0.4) emit(lx + fr(-0.2, 0.2), ly + 3.2, lz + fr(-0.2, 0.2), fr(-0.3, 0.3), fr(1.5, 2.5), fr(-0.3, 0.3), 0.6, 0.35, 1, 0.6, 0.2, 1, 1, 0); }
    }
    if (door && door.t < 0.99) { const y = heightAt(door.x, door.z) - door.t * 6.3; draw(ME.door, at(door.x, y, door.z), 1, 1, 1, 1, pads.every((p) => p.lit) ? 0.4 : 0); }
    if (tablet) draw(ME.tablet, at(tablet.x, heightAt(tablet.x, tablet.z), tablet.z, Math.PI));
    drawRuins(t); drawShrines(t); drawQuests(t);
    for (const s of ES) if (s.on) { if (s.flat) { const m = at(s.x, s.y - 0.3, s.z, clock * 9, 1.3); draw(ME.cry, m, 1, 0.45, 0.85, 1, 1.3); } else if (s.glass) { const m = at(s.x, s.y, s.z, clock * 7, 0.6); mRX(m, clock * 5); draw(ME.rare, m, 0.85, 0.8, 1.25, 1, 0.9); } else if (s.sand) draw(ME.ball, at(s.x, s.y, s.z, clock * 5, s.big ? 1.6 : 1.1), 1.1, 0.8, 0.45, 1, 0.5); else draw(ME.ball, at(s.x, s.y, s.z, 0, s.big ? 1.5 : 1), 0.5, 1, 0.3, 1, 1.2); }
    for (const p of ARENA.pil) if (p.on) draw(ME.bpil, at(p.x, heightAt(p.x, p.z) - (1 - smooth(0, 1, p.up)) * 9, p.z, p.yaw), 1, 1, 1, 1, 0.12 + Math.sin(clock * 2 + p.x) * 0.06, 0.6);
    for (const g of GR) if (g.on) draw(ME.gren, at(g.x, g.y, g.z, clock * 8));
    for (const u of PU) if (u.on) { const k = 1 - smooth(2.4, 3.2, u.t); const m = at(u.x, heightAt(u.x, u.z) + 0.04, u.z, 0, 1); mS(m, u.r * k, 1, u.r * k); draw(ME.disc, m, 0.3, 0.8, 0.2, 1, 0.8); }
  }
  // blob shadows under the characters
  function shadowAt(x, z, r, k = 1) {
    const y = heightAt(x, z), dx = (heightAt(x + 0.6, z) - heightAt(x - 0.6, z)) / 1.2, dz = (heightAt(x, z + 0.6) - heightAt(x, z - 0.6)) / 1.2;
    const m = at(x, y + 0.05, z); mRX(m, -Math.atan(dz)); mRZ(m, Math.atan(dx)); mS(m, r, 1, r);
    const c = 1 - 0.26 * k * (FX.sh && shadowsNow() ? 0.5 : 1); draw(ME.disc, m, c, c, c, 1, 0, 0, 1);
    mS(m, 0.6, 1, 0.6); draw(ME.disc, m, c, c, c, 1, 0, 0, 1);
  }
  function drawMarks() {
    for (const m of MK) {
      if (!m.on) continue; m.t += animDt; if (m.t > m.life) { m.on = false; continue; }
      const f = (1 - smooth(m.life * 0.6, m.life, m.t)) * m.k, y = heightAt(m.x, m.z);
      const dx = (heightAt(m.x + 0.6, m.z) - heightAt(m.x - 0.6, m.z)) / 1.2, dz = (heightAt(m.x, m.z + 0.6) - heightAt(m.x, m.z - 0.6)) / 1.2;
      const M = at(m.x, y + 0.04, m.z); mRX(M, -Math.atan(dz)); mRZ(M, Math.atan(dx)); mRY(M, m.yaw); mS(M, m.r, 1, m.l);
      const c = 1 - f; draw(ME.disc, M, c, c * 0.97, c * 0.95, 1, 0, 0, 1);
    }
  }
  function drawShadows() {
    drawMarks();
    const air = P.y - heightAt(P.x, P.z);
    shadowAt(P.x, P.z, 0.75 - Math.min(0.3, air * 0.2), P.dead ? 0.6 : 1);
    for (const e of EN) if (e.on && !e.dead && e.type !== "eel" && (e.type !== "worm" || e.st === "up")) shadowAt(e.x, e.z, e.T.r * (e.type === "nest" ? 1.1 : 1.3), e.type === "fly" || e.type === "gmoth" || e.type === "jelly" || e.type === "spark" ? 0.6 : 1);
    if (drone && !(drone.st === "done" && BUD.on)) shadowAt(drone.x, drone.z, 0.7, 0.8);
    if (BUD.on) shadowAt(BUD.x, BUD.z, 0.45, 0.5);
    if (boss.on && !boss.under) shadowAt(boss.x, boss.z, 5.5, 1);
    if (CO.on && CO.y > -2) shadowAt(CO.x, CO.z, 3.2, 1);
    for (const g of GR) if (g.on) shadowAt(g.x, g.z, 0.3, 0.8);
  }
  // additive: beams, bolts, barriers, warning rings, the torch cone
  function drawGlow() {
    const t = clock;
    for (const b of beacons) if (b.on) { const m = at(b.x, heightAt(b.x, b.z) + 2.9, b.z, t * 0.3); draw(ME.beam, m, 0.25, 0.8, 0.9, 0.22 + Math.sin(t * 3) * 0.04, 0, 0, 2); }
    for (const p of pylons) if (p.on) { const m = at(p.x, heightAt(p.x, p.z) + 5, p.z); mS(m, 0.7, 1, 0.7); draw(ME.beam, m, 0.3, 0.9, 0.8, 0.3, 0, 0, 2); }
    if (Z.open) for (const st of Z.sites) { const done = OW.done.includes(st.z), nx = nextSite() === st; const m = at(st.x, heightAt(st.x, st.zz), st.zz, t * 0.2); mS(m, 2.2, 6, 2.2); draw(ME.beam, m, done ? 0.4 : 1, done ? 0.9 : 0.7, done ? 0.6 : 0.3, nx ? 0.32 + Math.sin(t * 2) * 0.06 : 0.12, 0, 0, 2); }
    if (piece && piece.on) { const m = at(piece.x, heightAt(piece.x, piece.z), piece.z); mS(m, 1.4, 1, 1.4); draw(ME.beam, m, 1, 0.75, 0.35, 0.16 + Math.sin(t * 4) * 0.04, 0, 0, 2); }
    if (barrier && barrier.fade > 0.02) {
      const by = heightAt(barrier.x, barrier.z) - 0.3;
      for (let k = 0; k < 3; k++) { const m = at(barrier.x + Math.sin(t * 2 + k) * 0.08, by, barrier.z + k * 0.25 - 0.25); mS(m, barrier.w + 2, 6.5, 1); draw(ME.fence, m, 0.7, 0.35, 1, (0.55 + Math.sin(t * 9 + k * 2) * 0.25) * barrier.fade, 0, 0, 2); }
      const m = at(barrier.x, by, barrier.z); mS(m, barrier.w + 2, 6.5, 0.04); mT(m, 0, 0.5, 0); draw(ME.wall, m, 0.5, 0.2, 0.9, (0.08 + Math.sin(t * 5) * 0.03) * barrier.fade, 0, 0, 2);
    }
    for (const b of BO) if (b.on) { const m = at(b.x, b.y, b.z, Math.atan2(b.dx, b.dz)); mRX(m, -Math.asin(clamp(b.dy, -1, 1))); mS(m, 1.4, 1.4, 2.2); draw(ME.bolt, m, 0.4, 1, 1, 1, 0, 0, 2); }
    if (clock - P.lastFire < 0.05 && !P.dead) { muzzle(MZ); const m = at(MZ[0], MZ[1], MZ[2], P.yaw); mRZ(m, Math.random() * 3); draw(ME.flash, m, 0.5, 1, 1, 1, 0, 0, 2); }
    for (const s of SW) if (s.on) { const m = at(s.x, Math.max(heightAt(s.x, s.z), Z.sea ? SEA.lv : -99) + 0.15, s.z); mS(m, s.r, 1, s.r); if (s.el) draw(ME.ring, m, 0.5, 0.6, 1.4, 1 - s.t / 0.8, 0, 0, 2); else draw(ME.ring, m, 1, 0.4, 0.2, 1 - s.t / 0.8, 0, 0, 2); }
    if (boss.on && boss.st === "emergeT") { const k = clamp(boss.t / (1.05 / bossFast()), 0, 1), m = at(boss.tx, heightAt(boss.tx, boss.tz) + 0.12, boss.tz); mS(m, 2 + k * (BR - 1), 1, 2 + k * (BR - 1)); draw(ME.ring, m, 1, 0.25, 0.15, 0.55 + Math.sin(t * 22) * 0.3, 0, 0, 2); }
    if (boss.on && boss.st === "tunnel") { const m = at(boss.x, heightAt(boss.x, boss.z) + 0.1, boss.z, t); mS(m, 2.2, 1, 2.2); draw(ME.ring, m, 0.9, 0.55, 0.3, 0.35, 0, 0, 2); }
    for (const v of ARENA.vents) if (v.on) { const gy = heightAt(v.x, v.z) + 0.1; if (v.t < VENT_WARN) { const k = v.t / VENT_WARN, m = at(v.x, gy, v.z); mS(m, VENT_R * (0.4 + k * 0.6), 1, VENT_R * (0.4 + k * 0.6)); draw(ME.ring, m, 1, 0.5, 0.1, 0.4 + k * 0.4 + Math.sin(t * 18) * 0.15, 0, 0, 2); const d = at(v.x, gy - 0.05, v.z); mS(d, VENT_R * k, 1, VENT_R * k); draw(ME.disc, d, 1, 0.35, 0.05, 0.25 * k, 0, 0, 2); } else if (v.t < VENT_WARN + 0.9) { const m = at(v.x, gy - 0.1, v.z); mS(m, 1.1, 2.2, 1.1); draw(ME.beam, m, 1, 0.45, 0.1, 0.3 * (1 - (v.t - VENT_WARN) / 0.9), 0, 0, 2); } }
    if (boss.on && boss.st === "slamT") { const k = boss.t / (1.1 / bossFast()), m = at(boss.tx, heightAt(boss.tx, boss.tz) + 0.12, boss.tz); mS(m, 1 + k * 8, 1, 1 + k * 8); draw(ME.ring, m, 1, 0.2, 0.15, 0.5 + Math.sin(t * 20) * 0.3, 0, 0, 2); }
    if (drone && drone.st === "cut") { const w = ice[drone.cut], dx = w.x - drone.x, dz = w.z - drone.z, d = Math.hypot(dx, dz), m = at(drone.x, drone.y, drone.z, Math.atan2(dx, dz)); mS(m, 0.06, 0.06, d); mT(m, 0, 0, 0.5); draw(ME.wall, m, 0.6, 1, 1, 1, 0, 0, 2); }
    if (placing && state === "play" && !SHP) { const m = at(GH.x, GH.y + 0.02, GH.z, (placeR * Math.PI) / 2); draw(ME[placing.m], m, GH.ok ? 0.3 : 1, GH.ok ? 1 : 0.25, GH.ok ? 0.6 : 0.2, 0.55 + Math.sin(t * 6) * 0.1, 0, 0, 2); if (placing.id === "door") { const a = (placeR * Math.PI) / 2; draw(ME.b_doorP, at(GH.x, GH.y + 0.02, GH.z, a), GH.ok ? 0.3 : 1, GH.ok ? 1 : 0.25, GH.ok ? 0.6 : 0.2, 0.55, 0, 0, 2); draw(ME.b_doorP, at(GH.x, GH.y + 0.02, GH.z, a + Math.PI), GH.ok ? 0.3 : 1, GH.ok ? 1 : 0.25, GH.ok ? 0.6 : 0.2, 0.55, 0, 0, 2); } }
    if (BUD.on && BUD.flash > 0) {
      const dx = BUD.tx - BUD.x, dy = BUD.ty - BUD.y, dz = BUD.tz - BUD.z, dd = Math.hypot(dx, dy, dz) || 1;
      const m = at(BUD.x, BUD.y, BUD.z, Math.atan2(dx, dz)); mRX(m, -Math.asin(clamp(dy / dd, -1, 1))); mS(m, 0.04, 0.04, dd); mT(m, 0, 0, 0.5); draw(ME.wall, m, 0.4, 1, 1, 1, 0, 0, 2);
    }
    if (BUD.on && BUD.ring > 0 && !SHP) { const k = BUD.ring, m = at(BUD.rx, heightAt(BUD.rx, BUD.rz) + 0.3, BUD.rz); mS(m, 2 + k * 50, 1, 2 + k * 50); draw(ME.ring, m, 0.3, 0.9, 1, (1 - k) * 0.7, 0, 0, 2); }
    if (BUD.on && !SHP) for (const q of BUD.pings) { const c = hex(q.col), m = at(q.x, heightAt(q.x, q.z) + 0.2, q.z, t * 0.3); mS(m, 0.6, 0.35, 0.6); draw(ME.beam, m, c[0], c[1], c[2], 0.3 + Math.sin(t * 4) * 0.08, 0, 0, 2); }
    for (const b of built) if (b.flash > 0) {
      const y = yOf(b) + 1.2, sx = b.x + Math.sin(b.yaw) * 1, sz = b.z + Math.cos(b.yaw) * 1, dx = b.tx - sx, dy = b.ty - y, dz = b.tz - sz, dd = Math.hypot(dx, dy, dz) || 1;
      const m = at(sx, y, sz, Math.atan2(dx, dz)); mRX(m, -Math.asin(clamp(dy / dd, -1, 1))); mS(m, 0.05, 0.05, dd); mT(m, 0, 0, 0.5); draw(ME.wall, m, 1, 0.5, 0.3, 1, 0, 0, 2);
    }
    if (mineT && !P.dead) {
      muzzle(MZ); const dx = mineT[0] - MZ[0], dy = mineT[1] - MZ[1], dz = mineT[2] - MZ[2], d = Math.hypot(dx, dy, dz) || 1;
      const m = at(MZ[0], MZ[1], MZ[2], Math.atan2(dx, dz)); mRX(m, -Math.asin(clamp(dy / d, -1, 1))); mS(m, 0.05 + Math.random() * 0.03, 0.05, d); mT(m, 0, 0, 0.5);
      draw(ME.wall, m, 1, 0.85, 0.5, 1, 0, 0, 2);
    }
    drawLevGlow(); drawStorm(); drawGasGlow(); drawGorgoGlow(); drawSkyGlow(); drawDuneGlow(); drawLuxGlow(); drawFaroGlow(); drawArenaGlow();
    if (P.charging && !P.dead) { const m = at(_gt[0], _gt[1] + 0.15, _gt[2]); mS(m, grenR(), 1, grenR()); draw(ME.ring, m, 1, 0.6, 0.2, 0.5, 0, 0, 2); }
    if (torchOn && !P.dead) { const m = at(TP[0], TP[1], TP[2], Math.atan2(TD[0], TD[2])); mRX(m, -Math.asin(TD[1])); mS(m, 2.2, 2.2, 7); draw(ME.cone, m, 1, 0.95, 0.8, 0.05 * torchOn, 0, 0, 2); }
  }
  function drawParticles() {
    let n = 0; const d = pData;
    for (let i = 0; i < PMAX; i++) {
      if (pL[i] <= 0) continue; const life = pL[i] / pML[i], a = pA[i] * Math.min(1, life * 3) * Math.min(1, (1 - life) * 12 + 0.2), o = n * 8;
      d[o] = pX[i]; d[o + 1] = pY[i]; d[o + 2] = pZ[i]; d[o + 3] = pR[i]; d[o + 4] = pG[i]; d[o + 5] = pB[i]; d[o + 6] = a; d[o + 7] = pAdd[i] ? -pS[i] : pS[i]; n++;
    }
    if (!n) return;
    useProgram(PP); const u = PP.u, a = PP.a;
    gl.uniformMatrix4fv(u.uVP, false, VP); gl.uniform1f(u.uScale, canvas.height * PMx[5] * 0.5); gl.uniform1f(u.uExp, FX.exp);
    gl.bindBuffer(gl.ARRAY_BUFFER, partBuf); gl.bufferData(gl.ARRAY_BUFFER, d.subarray(0, n * 8), gl.DYNAMIC_DRAW);
    gl.vertexAttribPointer(a.aPos, 3, gl.FLOAT, false, 32, 0); gl.vertexAttribPointer(a.aCol, 4, gl.FLOAT, false, 32, 12); gl.vertexAttribPointer(a.aSize, 1, gl.FLOAT, false, 32, 28);
    gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.depthMask(false);
    gl.drawArrays(gl.POINTS, 0, n);
    gl.depthMask(true); gl.disable(gl.BLEND); curMode = -1;
  }

