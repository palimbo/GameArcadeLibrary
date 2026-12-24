  // =====================================================================
  // 12g. Ialina: the beams of light, the prisms, the gates of light, the resonance of the crystals
  // =====================================================================
  // Each light well throws a beam straight on (along the ground, at the height of the prisms). A prism catches the beam and
  // sends it on where it points: eight directions, one eighth of a turn for each shot (or for @act next to it). The beam
  // stops on the cliffs, on a closed gate, on a creature (and burns it: glass cracks fast) and on the Colosso. Light on the
  // eye of a gate for a moment and the gate shatters. Now and then the crystals of the forest ring (the resonance): shards
  // burst out of the ground around you, after a ring of light that says where.
  const LUX = { segs: [], hits: [] };
  const LUX_Y = 1.35, LUX_R = 0.75, LUX_OPEN = 1.1, LUX_DPS = 60;
  let prisms = [], lwells = [], lgates = [], lblocks = [], heartC = null, luxHit = false;
  const RES = { st: "calm", t: 80, k: 0, sp: 0 };
  const rspikes = []; for (let i = 0; i < 24; i++) rspikes.push({ on: false, x: 0, z: 0, t: 0, hit: false });
  const luxDir = (d) => (d * Math.PI) / 4;
  const glassy = (e) => e.type === "gspider" || e.type === "gmoth";
  function startLux(fl) {
    prisms = []; lwells = []; lgates = []; lblocks = []; LUX.segs.length = 0; LUX.hits.length = 0; luxWallC.clear();
    let pi = 0;
    (Z.lux || []).forEach((q, k) => {
      if (q.src) lwells.push({ x: q.src[0], z: q.src[1], dir: q.src[2], k });
      for (const b of q.blocks || []) { lblocks.push({ x: b[0], z: b[1], r: b[2] }); addCol(b[0], b[1], b[2], 6); }
      for (const p of q.prisms) {
        const d = fl && fl.pd && fl.pd[pi] !== undefined ? fl.pd[pi] : p[2];
        prisms.push({ x: p[0], z: p[1], dir: d, sol: p[3], yaw: luxDir(d), k, lit: 0, cd: 0, spin: 0 }); pi++;
      }
      if (q.gate) {
        const open = !!(fl && fl.lx && fl.lx[k]), g = { x: q.gate[0], z: q.gate[1], yaw: q.gate[2], k, open, ch: 0, melt: open ? 1 : 0, cols: [] };
        const ux = Math.cos(g.yaw), uz = -Math.sin(g.yaw);
        for (let s = -3.8; s <= 3.81; s += 0.95) g.cols.push(addCol(g.x + ux * s, g.z + uz * s, 0.65, 6, !open));
        lgates.push(g);
      }
    });
    for (const p of prisms) addCol(p.x, p.z, 0.75, 1.6);
    for (const w of lwells) addCol(w.x, w.z, 0.7, 1.6);
    heartC = Z.heart ? { x: Z.heart[0], z: Z.heart[1], on: !(fl && fl.hc) } : null;
    if (heartC) addCol(heartC.x, heartC.z, 0.9, 1.5);
    RES.st = "calm"; RES.t = fr(45, 60); RES.k = 0; for (const s of rspikes) s.on = false;
  }
  const luxSave = () => ({ lx: lgates.map((g) => (g.open ? 1 : 0)), pd: prisms.map((p) => p.dir), hc: heartC && !heartC.on ? 1 : 0 });
  // how far a beam goes before a cliff (cached: the ground does not change)
  const luxWallC = new Map();
  function luxWall(x, z, dx, dz) {
    const key = ((x * 4) | 0) + "," + ((z * 4) | 0) + "," + ((dx * 100) | 0) + "," + ((dz * 100) | 0);
    let t = luxWallC.get(key); if (t !== undefined) return t;
    t = 70; for (let s = 0.5; s < 70; s += 0.35) if (walkAt(x + dx * s, z + dz * s) < -1.0) { t = s; break; }
    luxWallC.set(key, t); return t;
  }
  // where a ray meets a circle (the first time, past a small distance), or Infinity
  function rayCircle(x, z, dx, dz, cx, cz, r) {
    const fx = x - cx, fz = z - cz, b = fx * dx + fz * dz, c = fx * fx + fz * fz - r * r, d = b * b - c;
    if (d < 0) return Infinity; const t = -b - Math.sqrt(d); return t > 0.05 ? t : Infinity;
  }
  // follow the beam of a light well: segments into LUX.segs; what it hits at the end into LUX.hits
  function luxTrace(w) {
    let x = w.x + Math.sin(luxDir(w.dir)) * 0.6, z = w.z + Math.cos(luxDir(w.dir)) * 0.6, a = luxDir(w.dir), from = null;
    for (let n = 0; n < 12; n++) {
      const dx = Math.sin(a), dz = Math.cos(a);
      let t = luxWall(x, z, dx, dz), kind = "wall", obj = null;
      for (const p of prisms) { if (p === from) continue; const q = rayCircle(x, z, dx, dz, p.x, p.z, LUX_R); if (q < t) { t = q; kind = "prism"; obj = p; } }
      for (const q of lwells) { const s = rayCircle(x, z, dx, dz, q.x, q.z, 0.6); if (s < t) { t = s; kind = "wall"; obj = null; } }
      for (const q of lblocks) { const s = rayCircle(x, z, dx, dz, q.x, q.z, q.r); if (s < t) { t = s; kind = "wall"; obj = null; } }
      for (const g of lgates) {
        if (g.open) continue;
        const nx = Math.sin(g.yaw), nz = Math.cos(g.yaw), dn = dx * nx + dz * nz; if (Math.abs(dn) < 1e-4) continue;
        const s = ((g.x - x) * nx + (g.z - z) * nz) / dn; if (s <= 0.05 || s >= t) continue;
        const hx = x + dx * s - g.x, hz = z + dz * s - g.z, u = hx * Math.cos(g.yaw) - hz * Math.sin(g.yaw);
        if (Math.abs(u) < 4.2) { t = s; kind = Math.abs(u) < 1.0 ? "eye" : "gate"; obj = g; }
      }
      for (const e of EN) {
        if (!e.on || e.dead || hidden(e)) continue;
        const ey = e.y + e.T.h * 0.5 - heightAt(e.x, e.z); if (ey > LUX_Y + 1.6) continue;
        const s = rayCircle(x, z, dx, dz, e.x, e.z, e.T.r + 0.15); if (s < t) { t = s; kind = "enemy"; obj = e; }
      }
      if (CO.on && !CO.dead && CO.st !== "rise") { const s = rayCircle(x, z, dx, dz, CO.x, CO.z, 2.0); if (s < t) { t = s; kind = "colosso"; obj = CO; } }
      const ex = x + dx * t, ez = z + dz * t;
      LUX.segs.push({ x1: x, z1: z, x2: ex, z2: ez, k: w.k });
      if (kind === "prism") { obj.lit = 1; from = obj; x = obj.x; z = obj.z; a = luxDir(obj.dir); continue; }
      LUX.hits.push({ kind, obj, x: ex, z: ez });
      return;
    }
  }
  function turnPrism(p, by = 1) {
    if (p.cd > 0) return;
    p.dir = (p.dir + by + 8) % 8; p.cd = 0.18; p.spin = 0.25;
    tone(880 + p.dir * 60, 0.12, "sine", 0.03, 0, 1.2); tone(1320 + p.dir * 90, 0.18, "triangle", 0.012, 0.04, 1);
    burst(p.x, heightAt(p.x, p.z) + LUX_Y, p.z, 8, 2, 0.35, 0.2, [0.8, 0.9, 1.2], 1, 0);
    sayOnce("prism1", "Il prisma gira di un ottavo di giro per ogni colpo: guarda dove punta la sua punta.");
  }
  function openGate(g) {
    g.open = true; for (const c of g.cols) c.on = false; SND.boom(); shake = Math.max(shake, 0.4);
    const y = heightAt(g.x, g.z); const ux = Math.cos(g.yaw), uz = -Math.sin(g.yaw);
    for (let s = -3.5; s <= 3.6; s += 1.4) burst(g.x + ux * s, y + 2, g.z + uz * s, 16, 6, 1.1, 0.4, [0.8, 0.7, 1.2], 1, 9);
    for (let i = 0; i < 6; i++) tone(1200 + Math.random() * 1600, 0.4, "sine", 0.02, i * 0.05, 0.6);
    addScore(300, g.x, y + 3, g.z);
    const n = lgates.filter((q) => q.open).length;
    say(n < lgates.length ? "La porta di cristallo va in pezzi! La luce l'ha aperta." : "Anche l'ultima porta è aperta!", true);
    zoneSave({});
  }
  function updateLux(dt) {
    if (!Z.crystal) return;
    for (const p of prisms) { p.cd = Math.max(0, p.cd - dt); p.spin = Math.max(0, p.spin - dt); p.yaw += angDiff(p.yaw, luxDir(p.dir)) * Math.min(1, dt * 14); p.lit = Math.max(0, p.lit - dt * 4); }
    LUX.segs.length = 0; LUX.hits.length = 0;
    for (const w of lwells) luxTrace(w);
    const eyes = new Set();
    for (const h of LUX.hits) {
      if (h.kind === "eye") eyes.add(h.obj);
      else if (h.kind === "enemy") {
        const e = h.obj; luxHit = true; hurtEnemy(e, LUX_DPS * dt * (glassy(e) ? 1.4 : 0.7), 0, 0, null); luxHit = false;
        if (Math.random() < 0.4) burst(h.x, heightAt(h.x, h.z) + LUX_Y, h.z, 2, 3, 0.3, 0.2, [1.2, 1, 0.8], 1, 2);
        if (glassy(e)) sayOnce("glassBeam", "Nel raggio il vetro si spacca! Attira le creature di vetro nella luce.");
      } else if (h.kind === "colosso") coLight(dt);
    }
    for (const g of lgates) {
      if (g.open) { g.melt = Math.min(1, g.melt + dt * 1.5); continue; }
      g.ch = eyes.has(g) ? g.ch + dt / LUX_OPEN : Math.max(0, g.ch - dt * 0.6);
      if (eyes.has(g) && Math.random() < 0.5) tone(600 + g.ch * 900, 0.08, "sine", 0.01);
      if (g.ch >= 1) openGate(g);
    }
    for (const w of lwells) light(w.x, heightAt(w.x, w.z) + 1.6, w.z, 7, 1.4, 1.2, 0.8);
    if (Z.hole) { const [hx, hz, hr] = Z.hole; light(hx, heightAt(hx, hz) + 4, hz, hr * 3.2, 1.3, 1.15, 1.25); if (Math.random() < dt * 14) emit(hx + fr(-hr, hr) * 0.7, heightAt(hx, hz) + fr(1, 9), hz + fr(-hr, hr) * 0.7, fr(-0.1, 0.1), fr(-0.3, -0.1), fr(-0.1, 0.1), 4, 0.06, 1, 0.95, 0.8, 0.6, 1, 0); }
    for (const h of LUX.hits) if (h.kind !== "wall") light(h.x, heightAt(h.x, h.z) + LUX_Y, h.z, 5, 1.4, 1.2, 1.0);
    if (heartC && heartC.on) light(heartC.x, heightAt(heartC.x, heartC.z) + 1.5, heartC.z, 9, 1.2, 0.9, 1.6);
    if (state === "play") updateResonance(dt);
  }
  // a shot on a prism turns it
  function prismBolt(ox, oy, oz, b) {
    for (const p of prisms) {
      const y = heightAt(p.x, p.z) + LUX_Y;
      if (segPoint(ox, oy, oz, b.x, b.y, b.z, p.x, y, p.z) < 0.85) { turnPrism(p); burst(b.x, b.y, b.z, 5, 3, 0.3, 0.2, [0.8, 0.9, 1.2]); return true; }
      if (segPoint(ox, oy, oz, b.x, b.y, b.z, p.x, y - 0.8, p.z) < 0.8) { SND.clank(); return true; }
    }
    for (const g of lgates) {
      if (g.open) continue; const y = heightAt(g.x, g.z); if (b.y > y + 6) continue;
      const nx = Math.sin(g.yaw), nz = Math.cos(g.yaw), d0 = (ox - g.x) * nx + (oz - g.z) * nz, d1 = (b.x - g.x) * nx + (b.z - g.z) * nz;
      if (d0 * d1 <= 0) { const u = (b.x - g.x) * Math.cos(g.yaw) - (b.z - g.z) * Math.sin(g.yaw); if (Math.abs(u) < 4.2) { SND.clank(); burst(b.x, b.y, b.z, 5, 3, 0.3, 0.2, [0.8, 0.7, 1.2]); sayOnce("gateShot", "I colpi non scalfiscono la porta: serve la luce sull'occhio."); return true; } }
    }
    return false;
  }
  // ---------- the resonance ----------
  function resQuiet(x, z) {
    if (Z.ship && Math.hypot(x - Z.ship[0], z - Z.ship[1]) < 8) return true;
    if (beacons.some((b) => b.on && Math.hypot(b.x - x, b.z - z) < 5)) return true;
    return built.some((b) => b.d.id === "damper" && Math.hypot(x - b.x, z - b.z) < 8);
  }
  function updateResonance(dt) {
    for (const s of rspikes) {
      if (!s.on) continue; s.t += dt;
      if (s.t > 1.0 && !s.hit) {
        s.hit = true; const y = heightAt(s.x, s.z); burst(s.x, y + 0.8, s.z, 14, 5, 0.7, 0.3, [0.8, 0.7, 1.2], 1, 8); tone(1500 + Math.random() * 900, 0.3, "sine", 0.02, 0, 0.5);
        if (!P.dead && P.dodgeT <= 0 && Math.hypot(P.x - s.x, P.z - s.z) < 1.4 && P.y - y < 1.2) hurtPlayer(13 * diff.edmg, s.x, s.z, 5);
        for (const e of EN) if (e.on && !e.dead && !glassy(e) && Math.hypot(e.x - s.x, e.z - s.z) < 1.4) hurtEnemy(e, 20, 0, 0, null);
      }
      if (s.t > 2.4) s.on = false;
    }
    if (!Z.resonance) { RES.k = 0; return; }
    RES.t -= dt;
    if (RES.st === "calm") { RES.k = damp(RES.k, 0, 2, dt); if (RES.t <= 0) { RES.st = "warn"; RES.t = 3; say(seen.resonance ? "I cristalli cantano di nuovo!" : "Senti? I cristalli cantano: è la risonanza. Fra poco schegge dal terreno: guarda i cerchi di luce e spostati. Vicino ai fari accesi e alla navetta non succede.", true); seen.resonance = 1; } }
    else if (RES.st === "warn") { RES.k = 1 - RES.t / 3; if (Math.random() < dt * 8) tone(700 + RES.k * 800, 0.3, "sine", 0.012 + RES.k * 0.01, 0, 1.01); if (RES.t <= 0) { RES.st = "burst"; RES.t = difficulty === "facile" ? 6 : 9; RES.sp = 0; } }
    else if (RES.st === "burst") {
      RES.k = 1; RES.sp -= dt;
      if (RES.sp <= 0 && !P.dead) {
        RES.sp = difficulty === "difficile" ? 0.28 : difficulty === "facile" ? 0.55 : 0.38;
        for (let k = 0; k < 8; k++) {
          const a = fr(0, TAU), r = k === 0 && Math.random() < 0.5 ? fr(0, 1.5) : fr(1.5, 8), x = P.x + P.vx * 0.5 + Math.sin(a) * r, z = P.z + P.vz * 0.5 + Math.cos(a) * r;
          if (walkAt(x, z) < 0.5 || resQuiet(x, z)) continue;
          const s = rspikes.find((q) => !q.on); if (s) Object.assign(s, { on: true, x, z, t: 0, hit: false }); break;
        }
      }
      if (RES.t <= 0) { RES.st = "calm"; RES.t = fr(70, 100) * (difficulty === "facile" ? 1.3 : 1); say("La risonanza si è spenta.", true); }
    }
  }
  // ---------- the scenery of the crystal forest ----------
  function crystalDecor() {
    const rockA = hex(PAL.r1), rockB = hex(PAL.r2), H = (x, zz) => heightAt(x, zz), co = !!Z.colosso;
    const cA = hex("#9ae8ff"), cB = hex("#c8a0ff"), cC = hex("#ff9ae0"), cols = [cA, cB, cC];
    const rock = (b, seed, squash) => { mS(b.m, 1, squash, 1); mT(b.m, 0, -0.45, 0); b.model(RG["rock" + (seed & 3)], rockA, rockB); };
    const crys = (b, col, k, sx = 1, sy = 1) => { mS(b.m, sx, sy, sx); b.model(RG["crys" + (k & 1)], col); };
    for (const q of Z.lux || []) if (q.src) put(q.src[0], q.src[1], luxDir(q.src[2]), 0.52, (b) => b.model(RG.lens));
    // the crystal pillars that stop the beam
    for (const q of Z.lux || []) for (const p of q.blocks || []) for (let i = 0; i < 5; i++) { const a = (i / 5) * TAU, r = i ? p[2] * 0.55 : 0, x = p[0] + Math.sin(a) * r, zz = p[1] + Math.cos(a) * r, col = cols[i % 3], sc = i ? rr(1.6, 2.1) : 2.6; const b = chunkOf(x, zz); b.at(x, H(x, zz) - 0.4, zz, rr(0, TAU)); if (i) mRZ(b.m, rr(0.15, 0.3)); b.base.set(b.m); b.sway = 0; crys(b, col, i, sc, sc * (i ? 1.8 : 2.4)); }
    // crystal arches over the halls: big crystals leaning in from both sides
    for (const h of Z.cave ? [] : Z.halls) {
      if (h[4] < 5) continue;
      const dx = h[2] - h[0], dz = h[3] - h[1], l = Math.hypot(dx, dz), ux = dx / l, uz = dz / l, px = -uz, pz = ux;
      for (let s = 3; s < l - 2; s += 5.5) for (const sd of [1, -1]) {
        const x = h[0] + ux * s + px * sd * (h[4] / 2 + 1.4), zz = h[1] + uz * s + pz * sd * (h[4] / 2 + 1.4), sc = rr(1.3, 1.8), col = cols[(R() * 3) | 0];
        const b = chunkOf(x, zz); b.at(x, H(x, zz) - 0.5, zz, Math.atan2(px, pz)); mRZ(b.m, -sd * rr(0.4, 0.55)); b.base.set(b.m); b.sway = 0; crys(b, col, s, sc, sc * 1.6);
      }
    }
    if (co) {
      // giant crystals ring the crater (not over the hall to the ship)
      for (let i = 0; i < 22; i++) { const a = (i / 22) * TAU + 0.07; if (Math.abs(angDiff(a, 0)) < 0.3) continue; const r = rr(25, 28), x = Math.sin(a) * r, zz = Math.cos(a) * r, col = cols[i % 3]; put(x, zz, rr(0, TAU), 1, (b) => { b.m = mRZ(mRX(b.m, rr(-0.3, 0.3)), rr(-0.3, 0.3)); crys(b, col, i, rr(4, 6), rr(7, 11)); }, 0, 0, 1, -1); }
    } else if (Z.cave) {
      // the caverns: crystals hang from the roof (not over the open point) and grow from the floor in clumps
      scatter(150, -8, 3, (x, zz) => { const c = ceilAt(x, zz); if (c > 60) return; const b = chunkOf(x, zz), s = rr(0.6, 1.5), col = cols[(R() * 3) | 0]; b.at(x, c + 0.4, zz, rr(0, TAU), 1, 1, 1, Math.PI); mRZ(b.m, rr(-0.3, 0.3)); b.base.set(b.m); b.sway = 0; crys(b, col, (R() * 2) | 0, s, s * rr(1.2, 2)); });
      scatter(34, 0.5, 12, (x, zz) => { if (!clear(x, zz, 2.5)) return; const n = 3 + ((R() * 3) | 0), big = rr(0.9, 1.6); for (let i = 0; i < n; i++) { const col = cols[(R() * 3) | 0]; put(x + rr(-0.9, 0.9), zz + rr(-0.9, 0.9), rr(0, TAU), big * rr(0.5, 1), (b) => { b.m = mRZ(mRX(b.m, rr(-0.35, 0.35)), rr(-0.35, 0.35)); b.base.set(b.m); b.sway = 0; crys(b, col, i, 1, 1.6); }, i ? 0 : 0.8, i ? 0 : 3); } });
      scatter(6, 1, 9, (x, zz) => { if (!clear(x, zz, 3)) return; const s = rr(0.8, 1.1); put(x, zz, rr(0, TAU), s, (b) => b.model(RG.geode, mixc(rockA, hex(PAL.top), 0.3), rockB), 1.4, 2.5, s, -0.3); });
    } else {
      scatter(46, 0.5, 14, (x, zz) => { if (!clear(x, zz, 3)) return; const s = rr(0.7, 1.1), c1 = cols[(R() * 3) | 0], c2 = cols[(R() * 3) | 0]; put(x, zz, rr(0, TAU), s, (b) => { b.sway = 0.02; b.model(RG.ctree, c1, c2); }, 0.45, 5, s, -0.2); });
      scatter(70, -8, -0.5, (x, zz) => { const s = rr(0.8, 1.3), c1 = cols[(R() * 3) | 0], c2 = cols[(R() * 3) | 0]; put(x, zz, rr(0, TAU), s * 1.3, (b) => b.model(RG.ctree, c1, c2), 0, 0, s * 1.3, -0.4); });
      scatter(8, 1, 9, (x, zz) => { if (!clear(x, zz, 3)) return; const s = rr(0.8, 1.2); put(x, zz, rr(0, TAU), s, (b) => b.model(RG.geode, mixc(rockA, hex(PAL.top), 0.3), rockB), 1.4, 2.5, s, -0.3); });
    }
    // the mouth of the caverns at the end of the forest: two rock pillars, a lintel, the dark inside and crystals round it
    if (Z.mouth) {
      const [mx, mz] = Z.mouth, y = H(mx, mz), dark = hex("#05030c");
      for (const sd of [-1, 1]) { const b = chunkOf(mx + sd * 3.4, mz); b.at(mx + sd * 3.4, y - 0.5, mz, rr(0, TAU)); mS(b.m, 2.2, 4.2, 2.2); b.base.set(b.m); b.sway = 0; b.model(RG.rock1, rockA, rockB); }
      { const b = chunkOf(mx, mz); b.at(mx, y + 5.6, mz, 0.3); mS(b.m, 5.2, 1.6, 2.2); b.base.set(b.m); b.sway = 0; b.model(RG.rock2, rockA, rockB); }
      { const b = chunkOf(mx, mz - 1.2); b.at(mx, y - 1.2, mz - 1.6, 0); mS(b.m, 3.6, 4.2, 1.2); b.base.set(b.m); b.sway = 0; b.model(RG.rock0, dark, dark); }
      for (let i = 0; i < 7; i++) { const a = -1.3 + (i / 6) * 2.6, x = mx + Math.sin(a) * 4.6, zz = mz + Math.cos(a) * 1.2 + 0.6, col = cols[i % 3], sc = rr(0.8, 1.3); const b = chunkOf(x, zz); b.at(x, H(x, zz) + (Math.abs(a) < 0.6 ? 5.8 : 0) - 0.3, zz, rr(0, TAU)); if (Math.abs(a) < 0.6) mRX(b.m, Math.PI); b.base.set(b.m); b.sway = 0; crys(b, col, i, sc, sc * 1.5); }
    }
    // crystal formations on the slopes, little clusters in the open, rocks, glowing pebbles
    scatter(co ? 30 : 60, -6, -0.5, (x, zz) => { const n = 2 + ((R() * 4) | 0), big = rr(1.4, 3.4), col = cols[(R() * 3) | 0]; for (let i = 0; i < n; i++) put(x + rr(-1, 1), zz + rr(-1, 1), rr(0, TAU), big * rr(0.5, 1), (b) => { b.m = mRZ(mRX(b.m, rr(-0.35, 0.35)), rr(-0.35, 0.35)); crys(b, col, i); }, 0, 0, big * rr(0.5, 1), -0.2); });
    scatter(co ? 10 : 30, 1, 8, (x, zz) => { if (!clear(x, zz, 2)) return; const s = rr(0.6, 1.2), col = cols[(R() * 3) | 0]; for (let i = 0; i < 3; i++) put(x + rr(-0.6, 0.6), zz + rr(-0.6, 0.6), rr(0, TAU), s * rr(0.6, 1), (b) => { b.m = mRZ(mRX(b.m, rr(-0.4, 0.4)), rr(-0.4, 0.4)); crys(b, col, i, 0.86, 0.75); }); addCol(x, zz, 0.7 * s, 2); });
    scatter(co ? 10 : 26, -1, 3, (x, zz) => { if (!clear(x, zz, 2)) return; const s = rr(0.5, 1.3); put(x, zz, rr(0, TAU), s, (b) => rock(b, (R() * 1000) | 0, rr(0.5, 0.9)), 0.85, 2, s, -0.2); });
    scatter(40, -6, -1, (x, zz) => { const s = rr(2, 4.5); put(x, zz, rr(0, TAU), s, (b) => rock(b, (R() * 1000) | 0, rr(0.6, 1.1)), 0, 0, s, -0.5); });
    scatter(co ? 60 : 180, 0.3, 14, (x, zz) => put(x, zz, rr(0, TAU), rr(0.15, 0.35), (b) => b.crystal(0.4, rr(0.9, 1.6), cols[(R() * 3) | 0], 0.9, 5)));
  }
  // ---------- drawing ----------
  function drawLux() {
    if (!Z.crystal) return;
    const t = clock;
    for (const p of prisms) {
      const y = heightAt(p.x, p.z);
      draw(ME.prismB, at(p.x, y, p.z, 0));
      const m = at(p.x, y + LUX_Y, p.z, p.yaw); mRZ(m, Math.sin(t * 2 + p.x) * 0.05 + p.spin * 6);
      const lit = p.lit > 0 ? 1 : 0, c = [0.8, 0.9, 1.15];
      draw(ME.prismC, m, c[0] + lit * 0.4, c[1] + lit * 0.3, c[2] + lit * 0.2, 1, 0.35 + lit * 1.1 + Math.sin(t * 3 + p.z) * 0.08, 0.8);
    }
    for (const g of lgates) {
      if (g.melt >= 1) continue;
      const y = heightAt(g.x, g.z), m = at(g.x, y - g.melt * 7, g.z, g.yaw); draw(ME.gateW, m, 1, 1, 1, 1, 0.3 + g.ch * 0.8 + g.melt, 0.5);
      const e = at(g.x, y + LUX_Y - g.melt * 7, g.z, g.yaw); mS(e, 1.8 + g.ch * 0.6, 1.8 + g.ch * 0.6, 1.8 + g.ch * 0.6); draw(ME.orb, e, 1.0 + g.ch, 0.8 + g.ch * 0.4, 1.3, 1, 0.8 + g.ch * 2.2 + Math.sin(t * 4) * 0.15);
    }
    if (heartC && heartC.on) {
      const y = heightAt(heartC.x, heartC.z); draw(ME.pedestal, at(heartC.x, y, heartC.z, 0));
      const m = at(heartC.x, y + 1.6 + Math.sin(t * 2) * 0.12, heartC.z, t * 0.8); mS(m, 1.6, 1.6, 1.6); draw(ME.coC, m, 1.1, 0.85, 1.3, 1, 1.4 + Math.sin(t * 3) * 0.3);
    }
    for (const s of rspikes) {
      if (!s.on || s.t < 1.0) continue;
      const k = s.t < 1.15 ? (s.t - 1.0) / 0.15 : s.t > 2.0 ? 1 - (s.t - 2.0) / 0.4 : 1, y = heightAt(s.x, s.z);
      for (let i = 0; i < 3; i++) { const m = at(s.x + Math.sin(i * 2.1) * 0.35, y - 0.3, s.z + Math.cos(i * 2.1) * 0.35, i * 2.1); mRX(m, 0.25); mRZ(m, (i - 1) * 0.25); mS(m, 0.9, 1.8 * k * (i === 1 ? 1.3 : 1), 0.9); draw(ME.rare, m, 0.8, 0.75, 1.2, 1, 0.6); }
    }
  }
  function drawLuxGlow() {
    if (!Z.crystal) return;
    const t = clock;
    // the beams: a thin bright core and a wide soft glow, from prism height to prism height
    for (const s of LUX.segs) {
      const y1 = heightAt(s.x1, s.z1) + LUX_Y, y2 = heightAt(s.x2, s.z2) + LUX_Y, dx = s.x2 - s.x1, dy = y2 - y1, dz = s.z2 - s.z1, d = Math.hypot(dx, dy, dz) || 0.01;
      for (const [w, a] of [[0.06, 1], [0.2, 0.16]]) {
        const m = at(s.x1, y1, s.z1, Math.atan2(dx, dz)); mRX(m, -Math.asin(clamp(dy / d, -1, 1))); mS(m, w * (1 + Math.sin(t * 9 + s.k) * 0.08), w, d); mT(m, 0, 0, 0.5);
        draw(ME.wall, m, 1.2, 1.05, 0.8, a, 0, 0, 2);
      }
    }
    // the column of sunlight through the open point of the cave roof, and the bright patch on the floor under it
    if (Z.hole) {
      const [hx, hz, hr] = Z.hole, y = heightAt(hx, hz);
      for (const [k, al] of [[1.0, 0.07], [1.45, 0.045], [0.6, 0.06]]) { const m = at(hx, y - 0.2, hz, t * 0.03 * k); mS(m, hr * 1.7 * k, 0.8, hr * 1.7 * k); draw(ME.beam, m, 1.0, 0.92, 1.1, al * (1 + Math.sin(t * 0.7 + k) * 0.12), 0, 0, 2); }
      const f = at(hx, y + 0.05, hz, 0); mS(f, hr * 1.3, 0.05, hr * 1.3); draw(ME.orb, f, 1.0, 0.9, 1.0, 0.22, 0.5, 0, 2);
    }
    for (const w of lwells) { const g = at(w.x, heightAt(w.x, w.z) + 1.3, w.z, t * 0.2); mS(g, 0.5, 1, 0.5); draw(ME.beam, g, 1, 0.9, 0.7, 0.12, 0, 0, 2); }
    for (const h of LUX.hits) if (h.kind !== "wall") { const m = at(h.x, heightAt(h.x, h.z) + LUX_Y, h.z, t * 3); mS(m, 0.8, 0.8, 0.8); draw(ME.orb, m, 1.3, 1.1, 0.8, 0.8, 2, 0, 2); }
    // the rings of light where the shards will burst out
    for (const s of rspikes) if (s.on && s.t < 1.0) { const m = at(s.x, heightAt(s.x, s.z) + 0.1, s.z, t * 2); const r = 1.4 * (0.4 + s.t * 0.6); mS(m, r, 1, r); draw(ME.ring, m, 0.9, 0.7, 1.3, 0.5 + s.t * 0.5, 0, 0, 2); }
    drawColossoGlow();
  }
