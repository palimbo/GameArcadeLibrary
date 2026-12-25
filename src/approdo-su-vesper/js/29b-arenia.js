  // =====================================================================
  // 12f. Arenia: the desert day, heat and shade, the sandstorms, the drifting dunes and the solar mirrors
  // =====================================================================
  // the sun crosses the sky in DES_DAY seconds (a long day, a short cool night). In the sun the suit heats up (P.hot,
  // 0-100); in the shade of the rock umbrellas, near the lit beacons, the ship or a camp tent it cools down, and at night
  // everywhere. Full heat hurts. Now and then a sandstorm hides the way: the compass loses the signal, only the beams of
  // the beacons and of the mirrors show through. The soft dunes drift with the wind and slow you down.
  const DES_DAY = 170;
  const DES = { t: 0.12, storm: false, stT: 70, wx: 0.8, wz: 0.6, dayK: 1, hotSaid: 0 };
  let mirrors = [], shades = [], drifts = [], stones = [];
  const MIR_DIG = 9; // seconds of digging for a mirror
  // the ridges of sand on the walkable ground (in the arena of the boss only small ripples)
  function duneH(x, z) {
    const a = (x * 0.8 + z * 0.55) * 0.16 + fbm(x * 0.03, z * 0.03, Z.seed + 21) * 5, r = 0.5 + 0.5 * Math.sin(a);
    return (r * r * (Z.divo ? 0.5 : 2.0) + (fbm(x * 0.06, z * 0.06, Z.seed + 23) - 0.5) * 0.8) * (Z.divo ? 0.6 : 1);
  }
  // how much daylight: 1 at day, 0 at night (a quick dusk and dawn)
  const desDayK = (t) => (Z.noon ? 1 : smooth(0, 0.05, t) * (1 - smooth(0.68, 0.75, t)));
  function startDune(fl) {
    mirrors = (Z.mirrors || []).map((q, k) => { const on = !!(fl && fl.mi && fl.mi[k]); return { x: q[0], z: q[1], id: "m" + k, st: on ? "on" : "buried", dig: on ? 1 : 0, aim: 0, glow: on ? 1 : 0 }; });
    for (const m of mirrors) addCol(m.x, m.z, 1.0, 3);
    shades = (Z.shades || []).map((q) => ({ x: q[0], z: q[1] }));
    stones = (Z.stones || []).map((q) => ({ x: q[0], z: q[1], hit: 0 }));
    for (const s of stones) addCol(s.x, s.z, 1.0, 5);
    drifts = (Z.drifts || []).map((q) => ({ x: q[0], z: q[1], r: q[2], x0: q[0], z0: q[1] }));
    DES.t = Z.noon ? 0.35 : 0.12; DES.storm = false; DES.stT = fr(55, 75);
    const a = fr(0, TAU); DES.wx = Math.cos(a); DES.wz = Math.sin(a);
    P.hot = 0;
  }
  // in the shade: rock umbrellas, the ribs of the hollow, the ship, lit beacons, the camp tents; at night there is no sun
  function inShade(x, z) {
    for (const s of shades) if (Math.hypot(x - s.x, z - s.z) < 2.7) return true;
    for (const s of stones) if (Math.hypot(x - s.x, z - s.z) < 2.9) return true;
    if (Z.ship && Math.hypot(x - Z.ship[0], z - Z.ship[1]) < 7) return true;
    if (beacons.some((b) => b.on && Math.hypot(b.x - x, b.z - z) < 4)) return true;
    return built.some((b) => b.d.id === "tent" && Math.hypot(x - b.x, z - b.z) < 3.2);
  }
  // inside a soft dune (0 outside, 1 in the middle)
  function driftAt(x, z) { let k = 0; for (const d of drifts) { const q = 1 - Math.hypot(x - d.x, z - d.z) / d.r; if (q > k) k = q; } return Math.min(1, k * 1.6); }
  const sandSlow = (p) => (Z.dune && drifts.length ? 1 - 0.4 * driftAt(p.x, p.z) : 1);
  function updateDune(dt) {
    if (!Z.dune) return;
    if (state === "play" && !Z.noon) DES.t = (DES.t + dt / DES_DAY) % 1;
    DES.dayK = desDayK(DES.t);
    // the drifting dunes: they walk with the wind, and turn back where the sand ends
    for (const d of drifts) {
      const v = 0.35 + (DES.storm ? 0.9 : 0), nx = d.x + DES.wx * v * dt, nz = d.z + DES.wz * v * dt;
      if (walkAt(nx, nz) > d.r * 0.4 && Math.hypot(nx - d.x0, nz - d.z0) < 14) { d.x = nx; d.z = nz; } else { d.x += (d.x0 - d.x) * dt * 0.05; d.z += (d.z0 - d.z) * dt * 0.05; }
      if (Math.hypot(d.x - cam.x, d.z - cam.z) < 50 && Math.random() < 0.3) { const a = fr(0, TAU), r = d.r * fr(0.2, 0.8); emit(d.x + Math.cos(a) * r, heightAt(d.x, d.z) + 0.9, d.z + Math.sin(a) * r, DES.wx * fr(2, 4), fr(0, 0.5), DES.wz * fr(2, 4), 1, 0.3, PAL.dust[0] * 0.95, PAL.dust[1] * 0.85, PAL.dust[2] * 0.7, 0.5, 0, 0); }
    }
    // the mirrors
    for (const m of mirrors) {
      const y = heightAt(m.x, m.z);
      if (m.st === "dig") {
        const near = !P.dead && Math.hypot(P.x - m.x, P.z - m.z) < 5.5;
        if (near) { m.dig = Math.min(1, m.dig + dt / MIR_DIG); if (Math.random() < 0.6) emit(m.x + fr(-1.5, 1.5), y + 0.4, m.z + fr(-1.5, 1.5), fr(-2, 2), fr(2, 4), fr(-2, 2), 0.8, 0.35, PAL.dust[0], PAL.dust[1] * 0.9, PAL.dust[2] * 0.75, 0.8, 0, 6); }
        else sayOnce("mirFar", "Lo specchio si dissotterra solo se gli resti vicino!");
        if (m.dig >= 1) mirrorOn(m);
      }
      m.glow = damp(m.glow, m.st === "on" ? 1 : 0, 1.5, dt);
      if (m.st === "on") light(m.x, y + 3.2, m.z, 9, 1.6, 1.3, 0.6);
    }
    if (state !== "play") return;
    // the sandstorm
    if (Z.sandstorm) {
      DES.stT -= dt;
      if (DES.stT <= 0) {
        if (DES.storm) { DES.storm = false; DES.stT = fr(70, 100) * (difficulty === "facile" ? 1.3 : 1); const a = fr(0, TAU); DES.wx = Math.cos(a); DES.wz = Math.sin(a); say("La tempesta è passata. Il vento ha cambiato direzione: le dune si muovono da un'altra parte.", true); }
        else { DES.storm = true; DES.stT = fr(18, 24); noise(3, 0.06, 500, 0.5, 0, "bandpass"); say(seen.sandStorm ? "Un'altra tempesta di sabbia!" : "Tempesta di sabbia! Non si vede niente e la bussola non prende: segui i fasci di luce dei fari e degli specchi, o aspetta che passi.", true); seen.sandStorm = 1; }
      }
    }
    storm.on = DES.storm || (Z.divo && DV.on && DV.phase >= 3 && !DV.dead);
    // the heat
    if (!P.dead) {
      const shade = inShade(P.x, P.z), sun = DES.dayK * (storm.k > 0.5 ? 0.15 : 1), slow = (difficulty === "facile" ? 1.4 : difficulty === "difficile" ? 0.8 : 1) / (1 - qB("hot"));
      if (shade) P.hot = Math.max(0, P.hot - dt * 100 / 7);
      else if (sun > 0.2) P.hot = Math.min(100, P.hot + dt * sun * 100 / ((Z.divo ? 80 : 60) * slow));
      else P.hot = Math.max(0, P.hot - dt * 100 / 25);
      if (P.hot > 55 && !shade) sayOnce("hotHalf", "Fa caldo: la tuta si sta scaldando. Fermati un attimo all'ombra di una roccia a ombrello.");
      if (shade && P.hot > 20) sayOnce("shade", "All'ombra il caldo passa in fretta.");
      if (P.hot >= 100) { hurtPlayerDot(5 * diff.edmg * dt); if (clock - DES.hotSaid > 8) { DES.hotSaid = clock; say("Colpo di calore! La tuta scotta: corri all'ombra!", true); } }
      if (DES.dayK < 0.2) sayOnce("desNight", "È scesa la notte: il deserto si raffredda e il caldo passa anche al sole.");
    }
  }
  function mirrorOn(m) {
    m.st = "on"; m.dig = 1; SND.beacon(); const y = heightAt(m.x, m.z); addScore(250, m.x, y + 4, m.z); burst(m.x, y + 3, m.z, 50, 6, 1.1, 0.5, [1, 0.85, 0.5], 1, -1); light(m.x, y + 3, m.z, 14, 2, 1.6, 0.8);
    const n = mirrors.filter((q) => q.st === "on").length;
    say(n < mirrors.length ? `Specchio dissotterrato: ${n} su ${mirrors.length}. Si gira da solo verso il sole e manda la luce alla navetta.` : "Il terzo specchio è libero! Tre fasci di sole puntano dritti sulla navetta.", true);
    zoneSave({});
  }
  function digMirror(m) {
    if (m.st !== "buried") return;
    m.st = "dig"; SND.pad(); activateGroup(m.id);
    say(mirrors.filter((q) => q.st === "on").length === mirrors.length - 1 ? "Ultimo specchio! Resta qui finché è fuori dalla sabbia." : "Scavo in corso! Resta vicino: il rumore ha svegliato qualcosa sotto la sabbia.", true);
  }
  // the light of the desert: the sun goes from east to west, the night is blue (called by render)
  function duneSky() {
    if (!Z.daycycle) return;
    const nk = 1 - DES.dayK, n = PAL.night, t = DES.t;
    const mixK = (key, km) => { const a = hex(PAL[key], km ? PAL[key + "K"] || 1 : 1), b = hex(n[key] || PAL[key], km ? PAL[key + "K"] || 1 : 1); return [lerp(a[0], b[0], nk), lerp(a[1], b[1], nk), lerp(a[2], b[2], nk)]; };
    C3.skyTop = mixK("skyTop"); C3.fog = mixK("fog"); C3.fogSun = mixK("fogSun"); C3.skyAmb = mixK("skyAmb", 1); C3.gndAmb = mixK("gndAmb", 1);
    // dusk: the sun goes orange near the horizon
    const a = clamp(t / 0.72, 0, 1) * Math.PI, low = 1 - Math.sin(a), sc = mixK("sunCol"), sk = lerp(PAL.sunK, n.sunK, nk) * (1 - low * 0.35 * DES.dayK);
    C3.sun = [sc[0] * sk * (1 + low * 0.1), sc[1] * sk * (1 - low * 0.25), sc[2] * sk * (1 - low * 0.5)];
    const sd = [Math.cos(a) * 0.8, 0.15 + Math.sin(a) * 0.85, -0.4], md = [0.3, 0.8, 0.4];
    const dx = lerp(sd[0], md[0], nk), dy = lerp(sd[1], md[1], nk), dz = lerp(sd[2], md[2], nk), l = Math.hypot(dx, dy, dz); C3.sunDir = [dx / l, dy / l, dz / l];
    PAL.stars = nk; PAL.torch = nk > 0.5 ? 0.7 : 0;
  }
  // the scenery of the desert: rock umbrellas, ribs and skulls of old worms, barrel plants, rocks, dry grass
  function duneDecor() {
    const rockA = hex(PAL.r1), rockB = hex(PAL.r2), bone = hex("#e8dcc0"), H = (x, zz) => heightAt(x, zz), dv = !!Z.divo;
    const rock = (b, seed, squash) => { mS(b.m, 1, squash, 1); mT(b.m, 0, -0.45, 0); b.model(RG["rock" + (seed & 3)], rockA, rockB); };
    const umb = (x, zz, s) => put(x, zz, rr(0, TAU), s, (b) => b.model(RG.hoodoo, mixc(rockA, hex(PAL.top), 0.35), rockB), 0.55, 5, s, -0.3);
    for (const q of Z.shades || []) umb(q[0], q[1], rr(0.95, 1.1));
    for (const q of Z.stones || []) umb(q[0], q[1], 1.25);
    for (const q of Z.mirrors || []) put(q[0], q[1], 0, 1, (b) => b.model(RG.mirror), 0, 0, 1, -0.5);
    // a ribcage: pairs of ribs along a spine, half buried
    const cage = (x, zz, yaw, n, s) => {
      for (let i = 0; i < n; i++) {
        const k = (i - (n - 1) / 2) * 2.4 * s, cx = x + Math.sin(yaw) * k, cz = zz + Math.cos(yaw) * k, sc = s * (1 - Math.abs(i - (n - 1) / 2) / n * 0.5);
        for (const sd of [1, -1]) { const b = chunkOf(cx, cz); b.at(cx, H(cx, cz) - 1.2 * sc, cz, yaw + (sd > 0 ? Math.PI / 2 : -Math.PI / 2), sc, sc, sc); b.base.set(b.m); b.sway = 0; b.model(RG.rib, bone); }
      }
      const hx = x + Math.sin(yaw) * ((n + 1) / 2) * 2.4 * s, hz = zz + Math.cos(yaw) * ((n + 1) / 2) * 2.4 * s;
      put(hx, hz, yaw, s * 0.9, (b) => b.model(RG.skull), 1.4, 2, s * 0.9, -0.6 * s);
    };
    if (dv) {
      // the ribs of an old Divoradune ring the hollow
      for (let i = 0; i < 14; i++) { const a = (i / 14) * TAU + 0.11; if (Math.abs(angDiff(a, 0)) < 0.35) continue; const r = 25.5, x = Math.sin(a) * r, zz = Math.cos(a) * r, b = chunkOf(x, zz); b.at(x, H(x, zz) - 2.2, zz, a + Math.PI, 1.7, 1.7, 1.7); b.base.set(b.m); b.sway = 0; b.model(RG.rib, bone); }
      put(-9, 30, 0.6, 1.3, (b) => b.model(RG.skull), 0, 0, 1.3, -0.8);
    } else {
      cage(-18, 44, 0.4, 5, 1.1); cage(26, -6, 1.9, 4, 1.0); cage(-12, -50, 2.6, 5, 1.2);
      scatter(6, 1, 9, (x, zz) => { if (!clear(x, zz, 3)) return; put(x, zz, rr(0, TAU), rr(0.7, 1), (b) => b.model(RG.skull), 1.2, 2, 1, -0.5); });
      scatter(10, 2, 12, (x, zz) => { if (!clear(x, zz, 3)) return; umb(x, zz, rr(0.7, 0.9)); });
    }
    scatter(dv ? 0 : 50, 0.8, 14, (x, zz) => { if (!clear(x, zz, 1.5)) return; const s = rr(0.7, 1.3); put(x, zz, rr(0, TAU), s, (b) => { b.sway = 0.04; b.model(RG.dplant); }, 0.3, 1.5, s); });
    scatter(dv ? 10 : 34, -0.5, 2.5, (x, zz) => { if (!clear(x, zz, 2)) return; const s = rr(0.5, 1.4); put(x, zz, rr(0, TAU), s, (b) => rock(b, (R() * 1000) | 0, rr(0.5, 0.9)), 0.85, 2, s, -0.2); });
    scatter(44, -6, -1, (x, zz) => { const s = rr(2, 4.5); put(x, zz, rr(0, TAU), s, (b) => rock(b, (R() * 1000) | 0, rr(0.6, 1.1)), 0, 0, s, -0.5); });
    scatter(dv ? 6 : 12, -8, -2, (x, zz) => { const s = rr(1.2, 2); put(x, zz, rr(0, TAU), s, (b) => b.model(RG.hoodoo, rockA, rockB), 0, 0, s, -0.8); });
    scatter(dv ? 60 : 200, 0.3, 14, (x, zz) => put(x, zz, rr(0, TAU), rr(0.5, 1), (b) => { b.sway = 0.7; const c = mixc(hex("#b89a5a"), hex("#d8c080"), R()); b.tri(-0.2, 0, 0, 0.2, 0, 0, rr(-0.1, 0.1), rr(0.25, 0.5), 0.05, c); b.tri(0, 0, -0.2, 0, 0, 0.2, 0.05, rr(0.25, 0.5), rr(-0.1, 0.1), c); }));
  }
  function drawDune() {
    if (!Z.dune) return;
    const t = clock, top = hex(PAL.top);
    for (const d of drifts) { const y = heightAt(d.x, d.z), m = at(d.x, y - 0.55, d.z, 0); mS(m, d.r, 1.5, d.r); draw(ME.drift, m, top[0] * 1.02, top[1] * 1.0, top[2] * 0.96, 1, 0); }
    for (const m of mirrors) {
      const y = heightAt(m.x, m.z) - 0.5, sink = (1 - m.dig) * 2.2, dish = at(m.x, y + 2.6 - sink, m.z, 0);
      // the dish turns to the sun once free (it shakes while digging)
      const sd = C3.sunDir, aimY = m.st === "on" ? Math.atan2(sd[0], sd[2]) : m.x, aimP = m.st === "on" ? -Math.asin(clamp(sd[1], -1, 1)) * 0.6 : 0.9;
      m.aim = damp(m.aim || 0, aimP, 1, 1 / 60); mRY(dish, aimY + (m.st === "dig" ? Math.sin(t * 30) * 0.03 : 0)); mRX(dish, m.st === "on" ? m.aim : 0.9);
      draw(ME.mirrorP, dish, m.st === "on" ? 1.1 : 0.75, m.st === "on" ? 1.05 : 0.7, m.st === "on" ? 0.9 : 0.6, 1, m.glow * (0.9 + Math.sin(t * 2) * 0.1), 0.6);
      if (m.st !== "on") { const p = at(m.x, y + 0.2, m.z, 0); mS(p, 2.4 * (1 - m.dig * 0.6), 1.4 * (1 - m.dig), 2.4 * (1 - m.dig * 0.6)); draw(ME.drift, p, top[0], top[1], top[2]); }
    }
  }
  function drawDuneGlow() {
    if (!Z.dune) return;
    const t = clock, sk = storm.k;
    // the beams: the mirrors once free, and stronger in a storm (the beacons have their own)
    for (const m of mirrors) if (m.st === "on") { const g = at(m.x, heightAt(m.x, m.z) + 2.6, m.z, t * 0.2); mS(g, 0.8 + sk, 1, 0.8 + sk); draw(ME.beam, g, 1, 0.75, 0.3, 0.2 + sk * 0.3, 0, 0, 2); }
    if (sk > 0.3) for (const b of beacons) if (b.on) { const g = at(b.x, heightAt(b.x, b.z) + 2.9, b.z, 0); mS(g, 1 + sk * 1.5, 1, 1 + sk * 1.5); draw(ME.beam, g, 0.3, 0.9, 1, 0.25 * sk, 0, 0, 2); }
    for (const m of mirrors) if (m.st === "dig") { const g = at(m.x, heightAt(m.x, m.z) + 0.15, m.z, t); mS(g, 5.5, 1, 5.5); draw(ME.ring, g, 1, 0.8, 0.4, 0.35 + Math.sin(t * 6) * 0.1, 0, 0, 2); }
    drawDivoGlow();
  }
