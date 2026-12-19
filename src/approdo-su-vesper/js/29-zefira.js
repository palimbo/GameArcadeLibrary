  // =====================================================================
  // 12e. Zefira: the void under the islands, the wind currents, the gusts, the anchors and the Velara
  // =====================================================================
  // the vents throw the astronaut along an arc to another island; falling off an island costs some health and
  // brings you back to the last safe spot; a gust now and then pushes everybody along one direction (rocks, trees and
  // anchors shelter you) until the three anchors are lit again
  let vents = [], anchors = [], pillars = [];
  const FLY = { on: false, t: 0, T: 1, x0: 0, y0: 0, z0: 0, x1: 0, y1: 0, z1: 0, h: 0, cd: 0 };
  const GUST = { st: "calm", t: 0, next: 14, x: 0, z: 1, k: 0, calm: false, n: 0 };
  const SAFE = { x: 0, z: 0, y: 0 };
  function startSky(fl) {
    vents = (Z.vents || []).map((v) => ({ x: v[0], z: v[1], tx: v[2], tz: v[3] }));
    anchors = (Z.anchors || []).map((q, k) => ({ x: q[0], z: q[1], id: "a" + k, on: !!(fl && fl.an && fl.an[k]), lit: fl && fl.an && fl.an[k] ? 1 : 0, wall: null }));
    for (const a of anchors) { addCol(a.x, a.z, 0.9, 4); if (!a.on) a.wall = addCol(a.x, a.z, 3.4, 4); }
    pillars = (Z.pillars || []).map((q) => ({ x: q[0], z: q[1] }));
    for (const q of pillars) addCol(q.x, q.z, 1.2, 5);
    FLY.on = false; FLY.cd = 0;
    Object.assign(GUST, { st: "calm", t: 0, next: 16, k: 0, n: 0, calm: !Z.gusts || anchors.every((a) => a.on) });
    SAFE.x = Z.start[0]; SAFE.z = Z.start[1]; SAFE.y = heightAt(SAFE.x, SAFE.z);
  }
  // is there something solid (a rock, a tree, an anchor, a pillar) just upwind of this point?
  function sheltered(x, z, wx, wz) {
    if (built.some((b) => b.d.id === "wanchor" && Math.hypot(x - b.x, z - b.z) < 8)) { sayOnce("wanchor", "Vicino all'ancora del vento le raffiche non ti spostano."); return true; }
    for (const c of cols) {
      if (!c.on || c.h < 2) continue; const dx = c.x - x, dz = c.z - z, along = -(dx * wx + dz * wz), lat = Math.abs(dx * wz - dz * wx);
      if (along > 0 && along < c.r + 2.4 && lat < c.r + 0.3) return true;
    }
    return false;
  }
  function ventGo(v) {
    const d = Math.hypot(v.tx - P.x, v.tz - P.z), y1 = heightAt(v.tx, v.tz);
    Object.assign(FLY, { on: true, t: 0, T: Math.max(1.5, d / 15), x0: P.x, y0: P.y, z0: P.z, x1: v.tx, y1, z1: v.tz, h: 5 + d * 0.1 + Math.max(0, y1 - P.y) });
    P.vy = 0; P.dodgeT = 0; P.grounded = false; SND.pad(); noise(FLY.T, 0.05, 700, 0.6, 0, "bandpass");
    burst(P.x, P.y + 0.3, P.z, 24, 5, 0.6, 0.3, [0.85, 0.95, 1], 1, -2);
    sayOnce("vent", "Wooo! La corrente ti porta su un'altra isola. Puoi sempre tornare indietro: ogni isola ha la sua bocca del vento.");
  }
  // called from updatePlayer while the current carries the astronaut
  function skyFly(p, dt) {
    FLY.t += dt; const k = Math.min(1, FLY.t / FLY.T), x = lerp(FLY.x0, FLY.x1, k), z = lerp(FLY.z0, FLY.z1, k), y = lerp(FLY.y0, FLY.y1, k) + FLY.h * 4 * k * (1 - k);
    p.vx = (x - p.x) / Math.max(dt, 0.001); p.vz = (z - p.z) / Math.max(dt, 0.001); p.x = x; p.z = z; p.y = y; p.vy = 0;
    p.grounded = false; p.airT += dt; p.airW = damp(p.airW, 1, 10, dt); p.inv = Math.max(p.inv, 0.3); p.spd = 0; p.landT = 9;
    p.yaw += clamp(angDiff(p.yaw, Math.atan2(FLY.x1 - FLY.x0, FLY.z1 - FLY.z0)), -6 * dt, 6 * dt);
    if (Math.random() < 0.8) emit(x + fr(-0.4, 0.4), y + fr(0, 1.5), z + fr(-0.4, 0.4), -p.vx * 0.2 + fr(-1, 1), fr(-1, 1), -p.vz * 0.2 + fr(-1, 1), 0.6, 0.25, 0.9, 0.97, 1, 0.6, 1, 0);
    if (k >= 1) { FLY.on = false; FLY.cd = 1; p.y = FLY.y1; p.vx *= 0.15; p.vz *= 0.15; p.landT = 0; p.grounded = true; SND.step(); burst(x, y + 0.1, z, 14, 3, 0.5, 0.35, PAL.dust, 0, 4); SAFE.x = x; SAFE.z = z; SAFE.y = y; }
    IN.dodge = false;
  }
  function skyFall() {
    const sx = SAFE.x, sz = SAFE.z;
    P.inv = 0; hurtPlayer(Math.round(12 * diff.edmg), P.x, P.z, 0);
    Object.assign(P, { x: sx, z: sz, y: heightAt(sx, sz), vx: 0, vz: 0, vy: 0, dodgeT: 0, inv: P.dead ? 0 : 1.5 }); cam.snap = true;
    burst(sx, P.y + 1, sz, 30, 4, 0.8, 0.4, [0.85, 0.95, 1], 1, 0);
    if (!P.dead) say(seen.fell ? "Di nuovo giù! Il jet-pack ti ha riportato su." : "Sei caduto nel vuoto! Il jet-pack ti ha riportato sull'isola, ma la botta si sente. Stai lontano dai bordi.", true);
    seen.fell = 1;
  }
  function updateSky(dt) {
    if (!Z.sky) return;
    // the vents: a column of wind you can see
    FLY.cd -= dt;
    for (const v of vents) {
      const y = heightAt(v.x, v.z);
      if (Math.hypot(v.x - cam.x, v.z - cam.z) < 55) { if (Math.random() < 0.7) emit(v.x + fr(-1, 1), y + 0.2, v.z + fr(-1, 1), fr(-0.3, 0.3), fr(5, 9), fr(-0.3, 0.3), 0.7, 0.22, 0.85, 0.95, 1, 0.5, 1, 0); light(v.x, y + 1.2, v.z, 5, 0.4, 0.9, 1.2); }
      if (!FLY.on && FLY.cd <= 0 && !P.dead && state === "play" && Math.hypot(P.x - v.x, P.z - v.z) < 1.3) ventGo(v);
    }
    // the anchors: a whirlwind keeps you away until its guards are gone
    for (const a of anchors) {
      const g = groups[a.id], free = !g || g.cleared, y = heightAt(a.x, a.z);
      if (a.wall && a.wall.on && free) { a.wall.on = false; burst(a.x, y + 2, a.z, 40, 6, 1, 0.5, [0.85, 0.95, 1], 1, 0); noise(0.8, 0.06, 900, 0.6, 0, "bandpass"); say("Il vortice si è sciolto: riaccendi l'ancora con @act.", true); }
      a.lit = damp(a.lit, a.on ? 1 : 0, 1.5, dt);
      if (a.wall && a.wall.on && Math.hypot(a.x - cam.x, a.z - cam.z) < 50) {
        for (let i = 0; i < 3; i++) { const an = fr(0, TAU), r = fr(2.6, 3.6), h = fr(0, 5); emit(a.x + Math.cos(an) * r, y + h, a.z + Math.sin(an) * r, -Math.sin(an) * 9, fr(0.5, 2), Math.cos(an) * 9, 0.4, 0.25, 0.85, 0.92, 1, 0.45, 1, 0); }
        if (!P.dead && Math.hypot(P.x - a.x, P.z - a.z) < 5) sayOnce("whirl", "Un vortice protegge l'ancora: lo tengono in piedi i soffioni e le razze qui intorno. Abbattili!");
      }
      if (a.on) light(a.x, y + 3.2, a.z, 10, 0.5, 1.2, 1.5); else light(a.x, y + 3.2, a.z, 3, 0.4, 0.4, 0.6);
    }
    if (state !== "play") return;
    // the gusts
    if (Z.gusts && !GUST.calm) {
      GUST.t += dt; const slow = difficulty === "facile" ? 1.3 : difficulty === "difficile" ? 0.8 : 1;
      if (GUST.st === "calm") { GUST.k = damp(GUST.k, 0, 3, dt); if (GUST.t > GUST.next) { const a = fr(0, TAU); GUST.st = "warn"; GUST.t = 0; GUST.x = Math.sin(a); GUST.z = Math.cos(a); GUST.n++; noise(2.5, 0.03, 500, 0.5, 0, "bandpass"); sayOnce("gust", "Raffica in arrivo! La freccia in alto ti dice da dove soffia: riparati dietro una roccia o un albero, o allontanati dal bordo."); } }
      else if (GUST.st === "warn") { if (GUST.t > 2.5) { GUST.st = "blow"; GUST.t = 0; noise(3.2, 0.09, 600, 0.5, 0, "bandpass"); } }
      else { GUST.k = Math.min(1, GUST.t / 0.4) * clamp((3.4 - GUST.t) / 0.5, 0, 1); if (GUST.t > 3.4) { GUST.st = "calm"; GUST.t = 0; GUST.next = fr(13, 19) * slow; } }
      if (GUST.st !== "calm") for (let i = 0; i < (GUST.st === "blow" ? 4 : 1); i++) emit(P.x - GUST.x * 10 + fr(-12, 12), P.y + fr(0.3, 5), P.z - GUST.z * 10 + fr(-12, 12), GUST.x * fr(14, 22), fr(-0.5, 0.5), GUST.z * fr(14, 22), 0.9, 0.1, 1, 1, 1, 0.5, 1, 0);
      if (GUST.st === "blow" && !P.dead && !FLY.on && !sheltered(P.x, P.z, GUST.x, GUST.z)) { const push = (difficulty === "facile" ? 2.6 : difficulty === "difficile" ? 4.4 : 3.5) * GUST.k; moveBody(P, GUST.x * push * dt, GUST.z * push * dt, 0.45); }
    } else GUST.k = 0;
    // the void
    if (!P.dead && !FLY.on) {
      const gy = heightAt(P.x, P.z);
      if (P.grounded && gy > -4 && walkAt(P.x, P.z) > 1.75) { SAFE.x = P.x; SAFE.z = P.z; SAFE.y = P.y; }
      // past the rim the cliff gives way: below the last safe spot, or sliding down the edge, you fall
      if (P.y < SAFE.y - 6 || P.y < -16 || (walkAt(P.x, P.z) < 1.6 && P.y < SAFE.y - 2.5)) skyFall();
    }
  }
  function lightAnchor(a) {
    a.on = true; SND.beacon(); const y = heightAt(a.x, a.z); addScore(200, a.x, y + 5, a.z); burst(a.x, y + 3, a.z, 50, 6, 1.1, 0.5, [0.5, 0.95, 1], 1, -1); light(a.x, y + 3, a.z, 14, 1, 2, 2.4);
    const n = anchors.filter((q) => q.on).length;
    if (n < anchors.length) say(`Ancora accesa: ${n} su ${anchors.length}. L'isola smette di andare alla deriva.`, true);
    else { GUST.calm = true; GUST.st = "calm"; say("La terza ancora è accesa! Le isole si fermano, e il vento si calma.", true); }
    zoneSave({});
  }
  // the static pieces of the islands: sail trees, pinwheel flowers, rocks, grass, the vents and the pillars;
  // in the void, small floating rocks and banks of cloud
  function skyDecor() {
    const rockA = hex(PAL.r1), rockB = hex(PAL.r2), H = (x, zz) => heightAt(x, zz), bv = !!Z.velara;
    const on = (x, zz, m) => walkAt(x, zz) > m && H(x, zz) > -3;
    const rock = (b, seed, squash) => { mS(b.m, 1, squash, 1); mT(b.m, 0, -0.45, 0); b.model(RG["rock" + (seed & 3)], rockA, rockB); };
    for (const v of Z.vents || []) put(v[0], v[1], 0, 1, (b) => b.model(RG.vent, hex("#d8f8ff")));
    for (const q of Z.pillars || []) put(q[0], q[1], Math.atan2(q[0], q[1]), 1.25, (b) => b.model(RG.anchor, hex("#5a6a8a")), 0, 0, 1.25, -0.1);
    scatter(bv ? 0 : 34, 2.8, 30, (x, zz) => { if (!on(x, zz, 2.8) || !clear(x, zz, 2.5)) return; const s = rr(0.8, 1.25); put(x, zz, rr(0, TAU), s, (b) => { b.sway = 0.05; b.model(RG.sailT, mixc(hex("#f8f0ff"), hex("#ffd8e8"), R()), mixc(hex("#c8e8ff"), hex("#e8f8d8"), R())); }, 0.3, 4, s, -0.2); });
    scatter(bv ? 40 : 130, 1.8, 30, (x, zz) => { if (!on(x, zz, 1.8) || !clear(x, zz, 1)) return; put(x, zz, rr(0, TAU), rr(0.7, 1.3), (b) => { b.sway = 0.6; b.model(RG.windF); }); });
    scatter(bv ? 8 : 40, 2.2, 30, (x, zz) => { if (!on(x, zz, 2.2) || !clear(x, zz, 2)) return; const s = rr(0.5, 1.2); put(x, zz, rr(0, TAU), s, (b) => rock(b, (R() * 1000) | 0, rr(0.5, 0.9)), 0.85, 2, s, -0.2); });
    scatter(bv ? 200 : 320, 1.4, 30, (x, zz) => { if (!on(x, zz, 1.4)) return; put(x, zz, rr(0, TAU), rr(0.6, 1.2), (b) => { b.sway = 1; const c = mixc(hex("#6ab04a"), hex("#b0d070"), R()); b.tri(-0.25, 0, 0, 0.25, 0, 0, rr(-0.1, 0.1), rr(0.3, 0.6), 0.05, c); b.tri(0, 0, -0.25, 0, 0, 0.25, 0.05, rr(0.3, 0.6), rr(-0.1, 0.1), c); }); });
    // floating rocks and clouds in the void (placed by hand: the ground there is far below)
    const cl = hex("#f4f6ff");
    for (let i = 0, n = 0; i < 400 && n < (bv ? 34 : 50); i++) {
      const x = rr(-HALF + 4, HALF - 4), zz = rr(-HALF + 4, HALF - 4); if (walkAt(x, zz) > -3) continue; n++;
      const b = chunkOf(x, zz), s = rr(0.5, 1.7), y = rr(-12, 10); b.at(x, y, zz, rr(0, TAU), s, s, s); b.base.set(b.m); b.sway = 0; b.model(RG.skyRk, mixc(rockA, rockB, R()));
    }
    for (let i = 0, n = 0; i < 400 && n < 46; i++) {
      const x = rr(-HALF, HALF), zz = rr(-HALF, HALF); if (walkAt(x, zz) > -6) continue; n++;
      const b = chunkOf(x, zz), s = rr(5, 10); b.at(x, rr(-24, -17), zz, rr(0, TAU), s, s * rr(0.35, 0.6), s); b.base.set(b.m); b.sway = 0; b.model(RG.puff, cl);
    }
  }
  function drawSky() {
    if (!Z.sky) return;
    // the sea of clouds far below
    const m = at(cam.x, -25, cam.z, 0); mS(m, 600, 1, 600); draw(ME.disc, m, 1.05, 1.05, 1.1, 1, 0.25);
    for (const a of anchors) {
      const y = heightAt(a.x, a.z), k = a.lit;
      draw(k > 0.5 ? ME.anchorOn : ME.anchorOff, at(a.x, y - 0.1, a.z, 0.3, 1), 1, 1, 1, 1, k * (0.8 + Math.sin(clock * 3) * 0.2));
      if (k > 0.05) { const g = at(a.x, y + 3.0 + Math.sin(clock * 2) * 0.15, a.z, clock * 0.8, 0.9 + k * 0.3); draw(ME.cry, g, 0.5, 1, 1.2, 1, 1.5 * k); }
    }
  }
  function drawSkyGlow() {
    if (!Z.sky) return;
    for (const a of anchors) if (a.wall && a.wall.on) { const y = heightAt(a.x, a.z); for (let i = 0; i < 3; i++) { const m = at(a.x, y + 0.4 + i * 1.5, a.z, clock * (3 + i)); mS(m, 3.3 + i * 0.2, 1, 3.3 + i * 0.2); draw(ME.ring, m, 0.5, 0.6, 0.7, 0.5, 0, 0, 2); } }
    for (const v of vents) { const y = heightAt(v.x, v.z), m = at(v.x, y + 0.15 + ((clock * 1.5) % 1) * 2, v.z, clock); mS(m, 1.1, 1, 1.1); draw(ME.ring, m, 0.3, 0.55, 0.65, 1 - ((clock * 1.5) % 1), 0, 0, 2); }
    drawVelaraGlow();
  }

