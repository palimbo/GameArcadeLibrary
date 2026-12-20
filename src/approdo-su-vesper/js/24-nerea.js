  // =====================================================================
  // 12b. Nerea: the Leviathan of the tides
  // =====================================================================
  // a sea serpent in the lagoon of the atoll: its neck comes out of the water at an anchor that drifts around the lagoon,
  // the head (modelled in Blender, like the neck segments) hovers, spits, and slams down on the ring of sand.
  // Three phases: the gills on the neck; the high tide (the pearl on its crest opens after a slam, geysers, it dives);
  // the fury (the pearl stays open, waves run across the lagoon and must be jumped).
  const LEV = { on: false, intro: 0, dead: false, phase: 0, st: "", t: 0, cd: 0, th: 0, ax: 0, az: 0, hx: 0, hy: 0, hz: 0, yaw: 0, pitch: 0, rise: 0, under: false,
    gills: [], core: 1, coreMax: 1, open: 0, hit: 0, tx: 0, tz: 0, dt: 0, anim: 0, cnt: 0, wave: { on: false, r: 0, t: 0, hit: false }, gey: [] };
  for (let i = 0; i < 6; i++) LEV.gey.push({ on: false, x: 0, z: 0, t: 0, hit: false, boom: false });
  const LEV_PH = ["", "le branchie", "l'alta marea", "la furia"], LEV_PH3 = 0.45, GILL_U = [0.45, 0.6, 0.75], GILL_S = [1, -1, 1];
  const LHM = m4(), _lq = [0, 0, 0], _lc = [0, 0, 0], LS = 1.35; // LS: the size of the head
  const levFast = () => (LEV.phase >= 3 ? 1.35 : LEV.phase === 2 ? 1.12 : 1);
  function resetLev() { LEV.on = false; LEV.intro = 0; LEV.dead = false; LEV.phase = 0; LEV.under = false; LEV.wave.on = false; for (const g of LEV.gey) g.on = false; }
  // the neck: a curve from under the water at the anchor up to the head
  function levCurve(u, o, tg) {
    const lv = SEA.lv, x0 = LEV.ax, y0 = lv - 6, z0 = LEV.az, x2 = LEV.hx, y2 = LEV.hy, z2 = LEV.hz;
    const x1 = x0 + (x2 - x0) * 0.15, y1 = Math.max(y2, lv + 3) + 3.5, z1 = z0 + (z2 - z0) * 0.15, a = (1 - u) * (1 - u), b = 2 * u * (1 - u), c = u * u;
    o[0] = a * x0 + b * x1 + c * x2; o[1] = a * y0 + b * y1 + c * y2; o[2] = a * z0 + b * z1 + c * z2;
    if (tg) { tg[0] = 2 * (1 - u) * (x1 - x0) + 2 * u * (x2 - x1); tg[1] = 2 * (1 - u) * (y1 - y0) + 2 * u * (y2 - y1); tg[2] = 2 * (1 - u) * (z1 - z0) + 2 * u * (z2 - z1); }
    return o;
  }
  function gillPos(i, o) {
    levCurve(GILL_U[i], o, _lc); const l = Math.hypot(_lc[0], _lc[2]) || 1, sd = GILL_S[i] * 1.75;
    o[0] += (_lc[2] / l) * sd; o[2] -= (_lc[0] / l) * sd; o[1] += 0.4; return o;
  }
  // a point in the head's own space (the head model: neck joint at the origin, snout along +z)
  function headPt(lx, ly, lz, o) { const m = LHM; o[0] = m[0] * lx + m[4] * ly + m[8] * lz + m[12]; o[1] = m[1] * lx + m[5] * ly + m[9] * lz + m[13]; o[2] = m[2] * lx + m[6] * ly + m[10] * lz + m[14]; return o; }
  const corePos = (o) => headPt(0, 1.3, 1.5, o);
  function startLev() {
    Object.assign(LEV, { on: true, dead: false, phase: 1, st: "rise", t: 0, cd: 2.5, th: Math.PI * 1.5, rise: 0, under: false, open: 0, hit: 0, dt: 0, anim: 0, cnt: 0, coreMax: 480 * diff.ehp });
    LEV.core = LEV.coreMax; LEV.th = Math.atan2(P.z, P.x); LEV.ax = Math.cos(LEV.th) * 8; LEV.az = Math.sin(LEV.th) * 8; LEV.hx = LEV.ax; LEV.hz = LEV.az; LEV.hy = SEA.lv - 8; LEV.yaw = 0; LEV.pitch = 0;
    LEV.gills = GILL_U.map(() => ({ hp: 110 * diff.ehp, max: 110 * diff.ehp, on: true, hit: 0 }));
    LEV.wave.on = false; for (const g of LEV.gey) g.on = false;
    SND.roar(); shake = 1; burst(LEV.ax, SEA.lv + 0.3, LEV.az, 60, 9, 1.2, 0.7, [0.8, 0.95, 1], 0, 9);
  }
  function levPhase(n) {
    LEV.phase = n; LEV.st = "roar"; LEV.t = 0; LEV.open = 0; SND.roar(); shake = Math.max(shake, 0.8);
    if (n === 2) { SEA.add = 0.7; addScore(500, LEV.hx, LEV.hy + 3, LEV.hz); say("Branchie distrutte! Ora chiama l'alta marea: sali sugli scogli. Dopo un colpo a terra la perla sulla testa si apre: mira lì!", true); }
    if (n === 3) { SEA.add = 0.35; SEA.T = 26; addScore(500, LEV.hx, LEV.hy + 3, LEV.hz); say("È furioso: la perla resta scoperta, ma manda onde per tutta la laguna. Saltale con lo scatto!", true); }
  }
  function hurtLev(part, dmg, at) {
    if (LEV.under || LEV.dead || LEV.st === "rise") return;
    if (part < 3) {
      const g = LEV.gills[part]; if (!g.on) return; g.hp -= dmg; g.hit = 0.12; LEV.hit = 0.1; SND.hit();
      if (g.hp <= 0) {
        g.on = false; gillPos(part, _lq); burst(_lq[0], _lq[1], _lq[2], 40, 7, 1, 0.5, [1, 0.8, 0.5], 1, 8); SND.boom(); shake = 0.6; addScore(300, _lq[0], _lq[1] + 1, _lq[2]);
        const left = LEV.gills.filter((q) => q.on).length;
        if (!left) levPhase(2); else say(left === 1 ? "Ne manca una! L'ultima branchia è più su, sul collo." : "Una branchia è scoppiata! Continua così.");
      }
    } else {
      if (LEV.open <= 0) return;
      LEV.core -= dmg * (LEV.phase >= 3 ? 0.55 : 1); LEV.hit = 0.1; SND.hit();
      if (LEV.phase === 2 && LEV.core < LEV.coreMax * LEV_PH3) levPhase(3);
      if (LEV.core <= 0) levDie();
    }
  }
  function levDie() {
    LEV.dead = true; LEV.st = "die"; LEV.t = 0; LEV.dt = 0; SND.roar(); shake = 1.2; SEA.add = 0;
    addScore(3000, LEV.hx, LEV.hy + 4, LEV.hz); feat("leviatano");
    for (const e of EN) if (e.on && !e.dead) killEnemy(e);
    say("Ce l'hai fatta! Il Leviatano torna negli abissi!", true);
  }
  function levGeyser(x, z) {
    const g = LEV.gey.find((q) => !q.on); if (!g || walkAt(x, z) < 0.5) return;
    Object.assign(g, { on: true, x, z, t: 0, hit: false, boom: false });
  }
  function updateLev(dt) {
    if (!Z.lev) return;
    // geysers and the wave run even while the head is busy
    for (const g of LEV.gey) {
      if (!g.on) continue; g.t += dt; const gy = Math.max(heightAt(g.x, g.z), SEA.lv);
      if (g.t < 1.2) { if (Math.random() < 0.6) emit(g.x + fr(-1, 1), gy + 0.1, g.z + fr(-1, 1), 0, fr(1, 2.5), 0, 0.5, 0.3, 0.8, 1, 1, 0.8, 1, 0); continue; }
      if (!g.boom) { g.boom = true; noise(0.6, 0.08, 700); shake = Math.max(shake, 0.3); }
      if (!g.hit && g.t < 1.8 && !P.dead && Math.hypot(P.x - g.x, P.z - g.z) < 2.2 && P.y - heightAt(P.x, P.z) < 2) { g.hit = true; hurtPlayer(15 * diff.edmg, g.x, g.z, 9); P.vy = 7; }
      if (g.t < 2.1 && Math.random() < 0.8) emit(g.x + fr(-0.6, 0.6), gy + 0.3, g.z + fr(-0.6, 0.6), fr(-1, 1), fr(9, 14), fr(-1, 1), 0.9, 0.5, 0.85, 0.95, 1, 0.9, 0, 10);
      if (g.t > 2.4) g.on = false;
    }
    const W2 = LEV.wave;
    if (W2.on) {
      W2.t += dt; W2.r = 6 + W2.t * 12;
      const d = Math.hypot(P.x, P.z);
      if (!W2.hit && !P.dead && Math.abs(d - W2.r) < 1.0 && P.y - heightAt(P.x, P.z) < 0.7) { W2.hit = true; hurtPlayer(18 * diff.edmg, 0, 0, 10); }
      for (let k = 0; k < 4; k++) { const a = fr(0, TAU), x = Math.cos(a) * W2.r, z = Math.sin(a) * W2.r; emit(x, SEA.lv + 0.2, z, Math.cos(a) * 3, fr(1, 3), Math.sin(a) * 3, 0.5, 0.5, 0.9, 1, 1, 0.8, 0, 6); }
      if (W2.r > 34) W2.on = false;
    }
    if (LEV.intro > 0 && !LEV.on) { LEV.intro += dt; if (LEV.intro > 5) startLev(); else if (LEV.intro > 2.5) { shake = Math.max(shake, 0.3); if (Math.random() < 0.6) emit(fr(-8, 8), SEA.lv + 0.2, fr(-8, 8), fr(-1, 1), fr(2, 5), fr(-1, 1), 1, 0.6, 0.85, 1, 1, 0.8, 0, 7); } return; }
    if (!LEV.on) return;
    const L = LEV, lv = SEA.lv, fast = levFast(); L.t += dt; L.anim += dt; L.hit = Math.max(0, L.hit - dt); L.open = Math.max(0, L.open - dt);
    if (L.phase >= 3 && !L.dead) L.open = Math.max(L.open, 0.5);
    for (const g of L.gills) g.hit = Math.max(0, g.hit - dt);
    const dx = P.x - L.ax, dz = P.z - L.az, dist = Math.hypot(dx, dz) || 1, toP = Math.atan2(P.x - L.hx, P.z - L.hz);
    let tx = L.ax + (dx / dist) * 6, ty = lv + 6.5 + Math.sin(L.anim * 0.9) * 0.6, tz = L.az + (dz / dist) * 6, k = 2.2, pitch = clamp(Math.atan2(L.hy - (P.y + 1), Math.hypot(P.x - L.hx, P.z - L.hz)) * 0.5, -0.2, 0.5), yaw = toP;
    L.cd -= dt * fast;
    if (L.st === "die") {
      L.dt += dt; ty = lv - 9; k = 0.5; pitch = -0.6;
      if (Math.random() < 0.3) { burst(L.hx + fr(-2, 2), L.hy + fr(0, 3), L.hz + fr(-2, 2), 12, 5, 0.8, 0.5, [0.8, 0.95, 1]); SND.boom(); }
      if (L.dt > 4 && !ending) ending = 0.01;
    } else if (L.st === "rise") { L.rise = Math.min(1, L.t / 2.6); ty = lerp(lv - 8, ty, smooth(0, 1, L.rise)); k = 4; shake = Math.max(shake, 0.25); if (L.t > 2.8) { L.st = "idle"; L.t = 0; } }
    else if (L.st === "idle") {
      // the anchor wanders around the lagoon, on the side of the astronaut, so the neck leans over the ring
      const want = Math.atan2(P.z, P.x) + Math.sin(L.anim * 0.15) * 0.9; L.th += clamp(angDiff(L.th, want), -0.25 * dt * fast, 0.25 * dt * fast); L.ax = Math.cos(L.th) * 8; L.az = Math.sin(L.th) * 8;
      if (L.cd <= 0 && !P.dead) {
        const r = Math.random(); L.t = 0; L.cnt++;
        if (L.phase >= 3 && L.cnt % 3 === 0) { L.st = "waveT"; SND.roar(); }
        else if (L.phase >= 2 && L.cnt % 5 === 2) { L.st = "dive"; }
        else if (L.phase >= 2 && r < 0.3) { L.st = "geyT"; SND.tele(); }
        else if (r < 0.62) { L.st = "slamT"; L.tx = P.x; L.tz = P.z; const d = Math.hypot(L.tx - L.ax, L.tz - L.az); if (d > 24) { L.tx = L.ax + (L.tx - L.ax) * 24 / d; L.tz = L.az + (L.tz - L.az) * 24 / d; } SND.tele(); }
        else { L.st = "spitT"; SND.tele(); }
      }
    } else if (L.st === "spitT") {
      ty += 1.6; tx -= (dx / dist) * 1; pitch = -0.25;
      if (L.t > 0.9 / fast) {
        const n = L.phase >= 3 ? 5 : 3; headPt(0, -0.2, 3.6, _lq);
        for (let i = 0; i < n; i++) { const a = Math.atan2(P.x - _lq[0], P.z - _lq[2]) + (i - (n - 1) / 2) * 0.22, d = clamp(Math.hypot(P.x - _lq[0], P.z - _lq[2]), 6, 26) + fr(-1, 2); const sh = lob(_lq[0], _lq[1], _lq[2], _lq[0] + Math.sin(a) * d, _lq[2] + Math.cos(a) * d, true); if (sh) sh.wet = true; }
        L.st = "idle"; L.cd = fr(1.6, 2.4); noise(0.4, 0.07, 700);
      }
    } else if (L.st === "slamT") {
      const ddx = L.tx - L.ax, ddz = L.tz - L.az, dd = Math.hypot(ddx, ddz) || 1;
      tx = L.ax - (ddx / dd) * 1.5; tz = L.az - (ddz / dd) * 1.5; ty = lv + 12.5; pitch = 0.1; yaw = Math.atan2(ddx, ddz); k = 3;
      if (L.t > 1.3 / fast) { L.st = "slam"; L.t = 0; L.sx = L.hx; L.sy = L.hy; L.sz = L.hz; }
    } else if (L.st === "slam" || L.st === "down" || L.st === "lift") {
      const ddx = L.tx - L.ax, ddz = L.tz - L.az, dd = Math.hypot(ddx, ddz) || 1, gy = Math.max(heightAt(L.tx, L.tz), lv);
      const nx = L.tx - (ddx / dd) * 3.5, nz = L.tz - (ddz / dd) * 3.5; yaw = Math.atan2(ddx, ddz);
      if (L.st === "slam") {
        const q = smooth(0, 0.32, L.t); L.hx = lerp(L.sx, nx, q); L.hy = lerp(L.sy, gy + 1.2, q * q); L.hz = lerp(L.sz, nz, q); L.pitch = lerp(0.1, 0.45, q); L.yaw = yaw; k = 0;
        if (L.t > 0.32) {
          L.st = "down"; L.t = 0; shake = 1; SND.boom();
          const sw = SW.find((w) => !w.on); if (sw) Object.assign(sw, { on: true, x: L.tx, z: L.tz, r: 0.5, max: 8, t: 0, hit: false, dmg: 20 * diff.edmg });
          burst(L.tx, gy + 0.3, L.tz, 50, 8, 1, 0.6, [0.8, 0.95, 1], 0, 10);
          if (!P.dead && Math.hypot(P.x - L.tx, P.z - L.tz) < 3.4) hurtPlayer(26 * diff.edmg, L.tx, L.tz, 13);
          if (L.phase >= 2) { L.open = 3.4; sayOnce("levPearl", "La perla sulla testa è scoperta! Colpiscila adesso!"); }
          else sayOnce("levDown", "Ha la testa a terra: le branchie sul collo sono a tiro!");
        }
      } else if (L.st === "down") { k = 0; if (L.t > 2.8 / fast) { L.st = "lift"; L.t = 0; } }
      else { tx = L.ax + (dx / dist) * 6; tz = L.az + (dz / dist) * 6; k = 2.5; if (L.t > 0.9) { L.st = "idle"; L.cd = fr(1.2, 2); } }
      if (L.st !== "lift") { tx = L.hx; ty = L.hy; tz = L.hz; pitch = L.pitch; }
      // the astronaut cannot stand inside the head
      headPt(0, 0, 1.8, _lq); const px = P.x - _lq[0], pz = P.z - _lq[2], pd = Math.hypot(px, pz);
      if (L.st === "down" && pd < 2.8 && pd > 0.01) { P.x = _lq[0] + (px / pd) * 2.8; P.z = _lq[2] + (pz / pd) * 2.8; }
    } else if (L.st === "geyT") {
      ty += 1; pitch = -0.2;
      if (L.t > 0.8 / fast) { levGeyser(P.x, P.z); const a = fr(0, TAU); for (let i = 1; i <= 2; i++) levGeyser(P.x + Math.cos(a + i * 2.1) * 4, P.z + Math.sin(a + i * 2.1) * 4); L.st = "idle"; L.cd = fr(1.2, 1.8); sayOnce("gey", "Getti d'acqua! Quando il terreno ribolle, spostati."); }
    } else if (L.st === "dive") {
      ty = lv - 9; k = 1.6; if (L.t > 0.8) L.under = true;
      if (L.t > 1.6) { L.th += Math.PI * (0.5 + Math.random() * 0.5) * (Math.random() < 0.5 ? -1 : 1); L.ax = Math.cos(L.th) * 8; L.az = Math.sin(L.th) * 8; L.hx = L.ax; L.hz = L.az; L.st = "emerge"; L.t = 0; L.under = false; SND.roar(); burst(L.ax, lv + 0.3, L.az, 50, 8, 1.1, 0.7, [0.8, 0.95, 1], 0, 9); shake = 0.7; }
    } else if (L.st === "emerge") { k = 4; if (L.t > 1.2) { L.st = "idle"; L.cd = 1; } }
    else if (L.st === "waveT") {
      ty += 3; pitch = -0.5;
      if (L.t > 1.0) { W2.on = true; W2.t = 0; W2.r = 6; W2.hit = false; SND.boom(); shake = 0.6; L.st = "idle"; L.cd = fr(1.6, 2.2); sayOnce("wave", "Un'onda! Salta con lo scatto quando arriva."); }
    } else if (L.st === "roar") {
      ty += 2.5; pitch = -0.6;
      if (L.t > 1.4) {
        L.st = "idle"; L.cd = 1.5;
        const n = L.phase >= 3 ? 2 : 1;
        for (let i = 0; i < n; i++) { const a = fr(0, TAU); spawnEnemy("eel", Math.cos(a) * 21, Math.sin(a) * 21, null); }
        for (let i = 0; i < 2; i++) { const a = fr(0, TAU), q = spawnEnemy(L.phase >= 3 ? "crab" : "jelly", Math.cos(a) * 21, Math.sin(a) * 21, null); if (q) { q.st = "chase"; q.rise = 1; } }
      }
    }
    if (k > 0) { L.hx = damp(L.hx, tx, k, dt); L.hy = damp(L.hy, ty, k, dt); L.hz = damp(L.hz, tz, k, dt); L.pitch = damp(L.pitch, pitch, 4, dt); L.yaw += angDiff(L.yaw, yaw) * Math.min(1, dt * 3); }
    mIdent(LHM); mT(LHM, L.hx, L.hy, L.hz); mRY(LHM, L.yaw); mRX(LHM, L.pitch); mS(LHM, LS, LS, LS);
    if (!L.under && !L.dead) {
      for (let i = 0; i < 3; i++) if (L.gills[i].on) { gillPos(i, _lq); light(_lq[0], _lq[1], _lq[2], 6, 1.4, 0.9, 0.5); }
      if (L.open > 0) { corePos(_lq); light(_lq[0], _lq[1] + 0.5, _lq[2], 9, 0.6, 1.5, 1.8); }
      headPt(0, 0.6, 2.3, _lq); light(_lq[0], _lq[1], _lq[2], 7, 1.2, 0.8, 0.3);
    }
  }
  // the parts that can be hit: the gills, the pearl when it is open
  function levParts(fn) {
    if (!LEV.on || LEV.dead || LEV.under || LEV.st === "rise") return;
    for (let i = 0; i < 3; i++) if (LEV.gills[i].on) fn(i, gillPos(i, _lq));
    if (LEV.open > 0) fn(3, corePos(_lq));
  }
  function inLevBody(x, y, z) {
    if (!LEV.on || LEV.dead || LEV.under) return false;
    headPt(0, 0.3, 1.8, _lq); if (Math.hypot(x - _lq[0], y - _lq[1], z - _lq[2]) < 2.5) return true;
    for (let k = 0; k < 6; k++) { levCurve(0.3 + k * 0.12, _lc); if (Math.hypot(x - _lc[0], y - _lc[1], z - _lc[2]) < 1.8) return true; }
    return false;
  }
  function levBolt(ox, oy, oz, b) {
    let hit = false;
    levParts((i, p) => { if (!hit && segPoint(ox, oy, oz, b.x, b.y, b.z, p[0], p[1], p[2]) < (i < 3 ? 1.3 : 1.2)) { hurtLev(i, b.dmg); burst(b.x, b.y, b.z, 5, 3, 0.3, 0.25, i < 3 ? [1, 0.8, 0.4] : [0.6, 1, 1]); hit = true; } });
    if (!hit && inLevBody(b.x, b.y, b.z)) {
      SND.clank(); burst(b.x, b.y, b.z, 5, 4, 0.25, 0.2, [1, 1, 0.7]); hit = true;
      if (!seen.levArmor) { seen.levArmor = 1; say(LEV.phase === 1 ? "Corazza! Mira alle branchie luminose sul collo." : "La perla è chiusa: aspetta che sbatta la testa a terra."); }
    }
    return hit;
  }
  function levBlast(x, y, z, dmg) { levParts((i, p) => { if (Math.hypot(p[0] - x, p[2] - z) < grenR() + 1.4 && Math.abs(p[1] - y) < 4) hurtLev(i, dmg * 0.7); }); }
  // the mouse: the part under the pointer; touch: the part nearest to the aim of the stick
  function levAim() {
    let bd = 1e9, ok = false;
    levParts((i, p) => { const vx = p[0] - RO[0], vy = p[1] - RO[1], vz = p[2] - RO[2], t = vx * RD[0] + vy * RD[1] + vz * RD[2]; if (t < 0) return; const qx = RO[0] + RD[0] * t - p[0], qy = RO[1] + RD[1] * t - p[1], qz = RO[2] + RD[2] * t - p[2]; if (qx * qx + qy * qy + qz * qz < 2.6 && t < bd) { bd = t; ok = true; AIM.x = p[0]; AIM.y = p[1]; AIM.z = p[2]; } });
    if (ok) AIM.yaw = Math.atan2(AIM.x - P.x, AIM.z - P.z);
    return ok;
  }
  function levTouch(yaw) {
    let bd = 0.6, ok = false;
    levParts((i, p) => { const a = Math.abs(angDiff(yaw, Math.atan2(p[0] - P.x, p[2] - P.z))); if (a < bd) { bd = a; ok = true; AIM.x = p[0]; AIM.y = p[1]; AIM.z = p[2]; } });
    return ok;
  }
  function drawLev() {
    if (!Z.lev || !LEV.on || !RG.levH) return;
    const L = LEV, fl = L.hit > 0 ? 0.6 : 0, lv = SEA.lv;
    if (L.hy < lv - 7.5) return;
    // the neck: segments along the curve, thicker near the water
    const N = 10;
    for (let i = 0; i < N; i++) {
      const u = 0.06 + (i / N) * 0.86; levCurve(u, _lq, _lc); if (_lq[1] < lv - 2.5) continue;
      const tl = Math.hypot(_lc[0], _lc[1], _lc[2]) || 1, sc = 1.55 - u * 0.4;
      const m = mAt(0, _lq[0], _lq[1], _lq[2], Math.atan2(_lc[0], _lc[2])); mRX(m, -Math.asin(clamp(_lc[1] / tl, -1, 1))); mRZ(m, Math.sin(L.anim * 1.3 + i) * 0.05);
      mS(m, sc, sc, Math.max(sc, (tl * 0.86 / N) / 2.4));
      drawRigid(RG.levS, m, 1.25 + fl, 1.25 + fl, 1.25 + fl, 0, 0.35);
    }
    BONE1.set(LHM); drawSkin(RG.levH, BONE1, 1 + fl, 1 + fl, 1 + fl, L.st === "roar" || L.st === "waveT" ? 0.35 : 0, 0.35);
    for (let i = 0; i < 3; i++) {
      const g = L.gills[i]; if (!g.on) continue; gillPos(i, _lq); const pul = 1 + Math.sin(clock * 5 + i) * 0.08 + (g.hit > 0 ? 0.18 : 0);
      const m = mAt(0, _lq[0], _lq[1], _lq[2], L.yaw); mS(m, pul * 1.5, pul * 1.5, pul * 1.5); drawRigid(RG.levG, m, 1.3 + g.hit * 5, 0.75, 0.45, g.hit > 0 ? 1.6 : 0.7 + Math.sin(clock * 5 + i) * 0.2);
    }
    corePos(_lq); const o = (L.open > 0 ? (L.phase >= 3 ? 1.25 + Math.sin(clock * 9) * 0.06 : 1.1) : 0.6) * LS, m = mAt(0, _lq[0], _lq[1], _lq[2], clock * 2); mS(m, o, o, o);
    drawRigid(RG.levC, m, 1, 1, 1, L.open > 0 ? 1.5 + Math.sin(clock * 12) * 0.4 : 0.1);
  }
  function drawLevGlow() {
    if (!Z.lev) return;
    const t = clock, L = LEV, lv = SEA.lv;
    if (L.on && L.st === "slamT") { const k = clamp(L.t / (1.3 / levFast()), 0, 1), gy = Math.max(heightAt(L.tx, L.tz), lv) + 0.15, m = at(L.tx, gy, L.tz); mS(m, 1 + k * 3.5, 1, 1 + k * 3.5); draw(ME.ring, m, 1, 0.3, 0.2, 0.5 + Math.sin(t * 20) * 0.3, 0, 0, 2); }
    for (const g of L.gey) if (g.on) { const gy = Math.max(heightAt(g.x, g.z), lv) + 0.12; if (g.t < 1.2) { const k = g.t / 1.2, m = at(g.x, gy, g.z); mS(m, 2.2 * (0.4 + k * 0.6), 1, 2.2 * (0.4 + k * 0.6)); draw(ME.ring, m, 0.5, 0.9, 1.3, 0.4 + k * 0.4 + Math.sin(t * 18) * 0.15, 0, 0, 2); } else if (g.t < 2.1) { const m = at(g.x, gy - 0.1, g.z); mS(m, 0.9, 1.6, 0.9); draw(ME.beam, m, 0.6, 0.9, 1, 0.35, 0, 0, 2); } }
    if (L.wave.on) { const m = at(0, lv + 0.25, 0); mS(m, L.wave.r, 1, L.wave.r); draw(ME.ring, m, 0.7, 1, 1.2, 0.9, 0, 0, 2); const m2 = at(0, lv + 0.6, 0); mS(m2, L.wave.r - 0.3, 1, L.wave.r - 0.3); draw(ME.ring, m2, 0.4, 0.7, 0.9, 0.5, 0, 0, 2); }
  }

