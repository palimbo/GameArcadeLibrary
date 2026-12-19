  // =====================================================================
  // 12c. Brontea: the lightning storm, the rods, the canopies and the Nembo
  // =====================================================================
  // a strike is announced by a glowing circle on the ground, then falls: it hurts the astronaut and the creatures in
  // the circle, but never under a canopy. A lit rod draws the strikes: on the plateaus it fills a cell with each one,
  // in the eye of the storm it throws them back at the Nembo, whose cloud opens and shows its three cores.
  const STORM = { on: false, t: 3, flash: 0, sky: 0, skyT: 4, bolts: [] };
  for (let i = 0; i < 16; i++) STORM.bolts.push({ on: false, x: 0, z: 0, y: 0, t: 0, warn: 1, hit: false, rod: null, back: false, pts: [] });
  const ROD_FULL = 4, ROD_NEAR = 16, ROD_CATCH = 5;
  let rods = [], shelters = [];
  const inShelter = (x, z) => shelters.some((s) => Math.hypot(x - s.x, z - s.z) < 2.3) || built.some((b) => b.d.id === "canopy" && Math.hypot(x - b.x, z - b.z) < 2.3);
  function startStorm(fl) {
    STORM.on = !!Z.storm; STORM.t = 7; STORM.flash = 0; STORM.sky = 0; STORM.skyT = 3;
    for (const b of STORM.bolts) b.on = false;
    shelters = (Z.shelters || []).map((q) => ({ x: q[0], z: q[1], yaw: q[2] }));
    rods = (Z.rods || []).map((q, k) => ({ x: q[0], z: q[1], id: "r" + k, on: false, full: !!(fl && fl.rd && fl.rd[k]), charge: fl && fl.rd && fl.rd[k] ? ROD_FULL : 0, t: 0, cool: 0, glow: 0, beam: 0, pts: [] }));
    for (const r of rods) addCol(r.x, r.z, 0.65, 6);
    for (const s of shelters) for (const sx of [-1, 1]) for (const sz of [-1, 1]) { const c = Math.cos(s.yaw), sn = Math.sin(s.yaw); addCol(s.x + c * 1.8 * sx + sn * 1.6 * sz, s.z - sn * 1.8 * sx + c * 1.6 * sz, 0.25, 3); }
  }
  // the jagged path of a strike, from the clouds to the ground (or from a rod up to the Nembo)
  function boltPath(b, x0, y0, z0, x1, y1, z1) {
    b.pts.length = 0; const n = 9;
    for (let i = 0; i <= n; i++) { const k = i / n, j = i === 0 || i === n ? 0 : 1.1 * Math.sin(k * Math.PI); b.pts.push([lerp(x0, x1, k) + fr(-1, 1) * j, lerp(y0, y1, k), lerp(z0, z1, k) + fr(-1, 1) * j]); }
  }
  function strike(x, z, warn = 1.25, opt = {}) {
    if (walkAt(x, z) < 0.2) return null;
    // a lit rod nearby takes it (in the eye of the storm only when the strike falls close)
    let rod = opt.rod || null;
    if (!rod) for (const r of rods) if (r.on && Math.hypot(x - r.x, z - r.z) < (Z.nembo ? ROD_CATCH : 0)) { rod = r; break; }
    let camp = null;
    if (!rod) for (const q of built) if (q.d.id === "brod" && Math.hypot(x - q.x, z - q.z) < 9) { camp = q; break; }
    if (camp) { x = camp.x; z = camp.z; }
    else if (rod) { x = rod.x; z = rod.z; }
    else if (inShelter(x, z)) return null;
    const b = STORM.bolts.find((q) => !q.on); if (!b) return null;
    Object.assign(b, { on: true, x, z, y: heightAt(x, z), t: 0, warn, hit: false, rod, back: false, camp });
    return b;
  }
  function boltHit(b) {
    b.hit = true; const y = b.y;
    if (b.camp) { // the camp's rod takes it, harmless
      boltPath(b, b.x + fr(-4, 4), y + 34, b.z + fr(-4, 4), b.x, y + 5.9, b.z); STORM.flash = Math.max(STORM.flash, 0.35); light(b.x, y + 5, b.z, 14, 1.8, 2.2, 3.4); SND.zap();
      burst(b.x, y + 5.9, b.z, 20, 5, 0.4, 0.3, [0.75, 0.9, 1], 1, 8); b.camp.glow = 1; sayOnce("brod", "Il parafulmine del campo si prende i fulmini che cadono qui attorno: vicino a lui sei al sicuro."); return;
    }
    boltPath(b, b.x + fr(-4, 4), y + 34, b.z + fr(-4, 4), b.x, y + (b.rod ? 5.4 : 0), b.z);
    STORM.flash = Math.max(STORM.flash, 0.5); shake = Math.max(shake, b.rod ? 0.25 : 0.45);
    light(b.x, y + 3, b.z, 16, 2.2, 2.6, 4); SND.zap();
    burst(b.x, y + (b.rod ? 5.4 : 0.3), b.z, 26, 7, 0.5, 0.35, [0.75, 0.9, 1], 1, 8);
    if (b.rod) {
      const r = b.rod;
      if (Z.nembo) { r.on = false; r.cool = 4; r.beam = 0.45; nbStruck(r); return; }
      r.glow = 1;
      if (Math.hypot(P.x - r.x, P.z - r.z) < ROD_NEAR && !P.dead) {
        r.charge++; addScore(40, r.x, y + 6, r.z);
        if (r.charge >= ROD_FULL) {
          r.on = false; r.full = true; r.beam = 1; SND.beacon(); addScore(250, r.x, y + 7, r.z); burst(r.x, y + 5, r.z, 50, 6, 1, 0.5, [0.6, 0.85, 1]);
          const n = rods.filter((q) => q.full).length;
          say(n < rods.length ? `Cella piena: ${n} su ${rods.length}. Prossimo parafulmine!` : "Tre celle piene! Ora il cielo ci ha dato tutto quello che serviva.", true); zoneSave({});
        }
      } else sayOnce("rodFar", "Il parafulmine si carica solo se gli resti vicino!");
      return;
    }
    mark(b.x, b.z, fr(0, TAU), 0.9, 0.9, 12, 0.35);
    if (!P.dead && Math.hypot(P.x - b.x, P.z - b.z) < 2.1 && !inShelter(P.x, P.z) && P.dodgeT <= 0) { hurtPlayer(18 * diff.edmg, b.x, b.z, 7); sayOnce("zapped", "Colpito da un fulmine! Guarda a terra: dove si accende un cerchio, sta per cadere."); }
    for (const e of EN) if (e.on && !e.dead && !hidden(e) && Math.hypot(e.x - b.x, e.z - b.z) < 2.3 + e.T.r) hurtEnemy(e, 45, (e.x - b.x) * 0.5, (e.z - b.z) * 0.5, null);
  }
  function updateStorm(dt) {
    STORM.flash = Math.max(0, STORM.flash - dt * 2.2); STORM.sky = Math.max(0, STORM.sky - dt * 3);
    if (!STORM.on) return;
    // far away lightning in the clouds
    STORM.skyT -= dt; if (STORM.skyT <= 0) { STORM.skyT = fr(2, 6); STORM.sky = fr(0.25, 0.6); if (Math.random() < 0.5) tone(55, 0.8, "sine", 0.03, fr(0.3, 1.2), 0.5); }
    for (const r of rods) {
      r.glow = Math.max(0, r.glow - dt * 1.5); r.cool = Math.max(0, r.cool - dt); r.beam = Math.max(0, r.beam - dt * (Z.nembo ? 2 : 0.4));
      if (r.on && !Z.nembo) { r.t -= dt; if (r.t <= 0 && state === "play") { r.t = fr(1.6, 2.2); strike(r.x, r.z, 1.0, { rod: r }); } if (Math.random() < 0.4) emit(r.x + fr(-0.3, 0.3), heightAt(r.x, r.z) + fr(3.6, 5.4), r.z + fr(-0.3, 0.3), 0, fr(0.5, 2), 0, 0.4, 0.2, 0.6, 0.85, 1, 1, 1, 0); }
      if (r.on || r.full) light(r.x, heightAt(r.x, r.z) + 4.5, r.z, 9, 0.5, 0.8, 1.4 * (0.5 + 0.5 * (r.full ? 1 : r.charge / ROD_FULL)));
    }
    if (state === "play" && !P.dead && !(Z.nembo && NB.on && !NB.dead)) {
      STORM.t -= dt;
      if (STORM.t <= 0) {
        const [a, b2] = Z.storm.T; STORM.t = fr(a, b2) / (difficulty === "difficile" ? 1.25 : difficulty === "facile" ? 0.8 : 1);
        // most strikes fall on the way the astronaut is going; under a canopy they fall around it
        const lead = inShelter(P.x, P.z) ? 0 : 0.7, ang = fr(0, TAU), off = inShelter(P.x, P.z) ? fr(4, 8) : Math.random() < 0.5 ? fr(0, 1.5) : fr(2, 5);
        strike(P.x + P.vx * lead + Math.cos(ang) * off, P.z + P.vz * lead + Math.sin(ang) * off, difficulty === "facile" ? 1.5 : 1.25);
      }
    }
    for (const b of STORM.bolts) {
      if (!b.on) continue; b.t += dt;
      if (!b.hit && b.t >= b.warn) boltHit(b);
      if (b.t > b.warn + 0.4) b.on = false;
    }
  }
  function drawStorm() {
    const t = clock;
    for (const b of STORM.bolts) {
      if (!b.on) continue;
      if (!b.hit) {
        // the warning: a circle that closes in and blinks faster and faster
        const k = b.t / b.warn, m = at(b.x, b.y + 0.12, b.z); mS(m, 2.1 * (1.5 - k * 0.5), 1, 2.1 * (1.5 - k * 0.5));
        const bl = 0.5 + 0.5 * Math.sin(t * (10 + k * 30));
        draw(ME.ring, m, 0.7, 0.85, 1.4, 0.5 + bl * 0.5, 0, 0, 2);
        const m2 = at(b.x, b.y + 0.1, b.z); mS(m2, 2.1 * k, 1, 2.1 * k); draw(ME.disc, m2, 0.35, 0.5, 1, 0.25 * k, 0, 0, 2);
        if (b.rod) { const m3 = at(b.x, b.y + 5.6, b.z); mS(m3, 1 + k, 1 + k, 1 + k); draw(ME.orb, m3, 0.7, 0.9, 1.4, 0.6 * k, 1.5, 0, 2); }
      } else drawBoltLine(b.pts, 1 - (b.t - b.warn) / 0.4);
    }
    // the rods' beams: up to the sky when full, at the Nembo when they throw a strike back
    for (const r of rods) {
      const y = heightAt(r.x, r.z);
      if (r.full && !Z.nembo) { const m = at(r.x, y + 5.5, r.z); mS(m, 0.5, 1, 0.5); draw(ME.beam, m, 0.4, 0.7, 1, 0.25 + Math.sin(t * 5) * 0.05, 0, 0, 2); }
      if (r.beam > 0 && Z.nembo && r.pts) drawBoltLine(r.pts, r.beam / 0.45);
    }
  }
  const _bm = m4();
  function drawBoltLine(pts, a) {
    if (a <= 0) return;
    for (let i = 0; i + 1 < pts.length; i++) {
      const p = pts[i], q = pts[i + 1], dx = q[0] - p[0], dy = q[1] - p[1], dz = q[2] - p[2], d = Math.hypot(dx, dy, dz) || 1;
      for (const [w, c] of [[0.9, 0.35], [0.26, 1]]) {
        const m = at(p[0], p[1], p[2], Math.atan2(dx, dz)); mRX(m, -Math.asin(clamp(dy / d, -1, 1))); mS(m, w, w, d); mT(m, 0, 0, 0.5);
        draw(ME.wall, m, 0.6 * c + 0.4, 0.8 * c + 0.2, 1.3, a * (c > 0.5 ? 1 : 0.5), 0, 0, 2);
      }
    }
  }

