  // ---------- the Gorgo, lord of the mud ----------
  // a giant toad-like beast in the pool: it comes up at one of three spots, turns to the astronaut and attacks.
  // Three phases: the gas sacs on its hump; the mouth, open after the tongue (it dives and comes up elsewhere);
  // the fury (the mouth stays open longer, gas breath and toads).
  const GG = { on: false, intro: 0, dead: false, phase: 0, st: "", t: 0, cd: 0, x: 0, z: 0, yaw: 0, sink: 6, spot: 0, sacs: [], core: 1, coreMax: 1, open: 0, jaw: 0, hit: 0, dt: 0, anim: 0, cnt: 0,
    tx: 0, tz: 0, tl: 0, tongue: 0, k: 0 };
  const GG_SPOTS = [[0, 0], [-7, -6], [7, -6]], GS = 1.7, GG_PH = ["", "le sacche di gas", "la bocca", "la furia"], GG_PH3 = 0.45, GG_SAC = [[-1.4, 2.35, -1.6], [1.4, 2.35, -1.6], [0, 2.1, -3.1]];
  const GHM = m4(), _gj = m4(), _gq = [0, 0, 0];
  function resetGorgo() { GG.on = false; GG.intro = 0; GG.dead = false; GG.phase = 0; GG.open = 0; GG.tongue = 0; }
  function ggPt(lx, ly, lz, o) { const m = GHM; o[0] = m[0] * lx + m[4] * ly + m[8] * lz + m[12]; o[1] = m[1] * lx + m[5] * ly + m[9] * lz + m[13]; o[2] = m[2] * lx + m[6] * ly + m[10] * lz + m[14]; return o; }
  const ggMouth = (o) => ggPt(0, 0.85, 2.3, o);
  function ggMat() { mIdent(GHM); mT(GHM, GG.x, SEA.lv - GG.sink, GG.z); mRY(GHM, GG.yaw); mS(GHM, GS, GS, GS); }
  function startGorgo() {
    Object.assign(GG, { on: true, dead: false, phase: 1, st: "rise", t: 0, cd: 2.5, spot: 0, sink: 6, open: 0, jaw: 0, hit: 0, dt: 0, anim: 0, cnt: 0, tongue: 0, coreMax: 420 * diff.ehp });
    GG.core = GG.coreMax; GG.x = GG_SPOTS[0][0]; GG.z = GG_SPOTS[0][1]; GG.yaw = Math.atan2(P.x - GG.x, P.z - GG.z);
    GG.sacs = GG_SAC.map(() => ({ hp: 110 * diff.ehp, max: 110 * diff.ehp, on: true, hit: 0 }));
    SND.roar(); shake = 1; burst(GG.x, SEA.lv + 0.3, GG.z, 60, 9, 1.2, 0.8, [0.5, 0.45, 0.25], 0, 9); ggMat();
  }
  const ggFast = () => (GG.phase >= 3 ? 1.35 : GG.phase === 2 ? 1.12 : 1);
  function ggPhase(n) {
    GG.phase = n; GG.st = "roar"; GG.t = 0; GG.open = 0; SND.roar(); shake = Math.max(shake, 0.8); addScore(500, GG.x, SEA.lv + 4, GG.z);
    if (n === 2) say("Sacche scoppiate! Ora tira fuori la lingua: dopo la lingua resta a bocca aperta. Spara in bocca!", true);
    if (n === 3) say("È furioso! Sputa gas e chiama i rospi: tieni d'occhio la maschera.", true);
  }
  function hurtGorgo(part, dmg) {
    if (GG.dead || GG.sink > 2 || GG.st === "rise") return;
    if (part < 3) {
      const s = GG.sacs[part]; if (!s.on) return; s.hp -= dmg * (GG.st === "breathT" ? 1.6 : 1); s.hit = 0.12; GG.hit = 0.1; SND.hit();
      if (s.hp <= 0) {
        s.on = false; ggPt(...GG_SAC[part], _gq); burst(_gq[0], _gq[1], _gq[2], 40, 7, 1, 0.8, [0.7, 1, 0.3], 0, 4); addGas(_gq[0], _gq[2], 5, 6); SND.boom(); addScore(300, _gq[0], _gq[1] + 1, _gq[2]);
        const left = GG.sacs.filter((q) => q.on).length;
        if (!left) ggPhase(2); else say(left === 1 ? "Ne manca una! L'ultima è in fondo alla gobba." : "Una sacca è scoppiata!");
      }
    } else {
      if (GG.open <= 0) return;
      GG.core -= dmg; GG.hit = 0.1; SND.hit();
      if (GG.phase === 2 && GG.core < GG.coreMax * GG_PH3) ggPhase(3);
      if (GG.core <= 0) ggDie();
    }
  }
  function ggDie() {
    GG.dead = true; GG.st = "die"; GG.t = 0; GG.dt = 0; GG.open = 0; GG.tongue = 0; SND.roar(); shake = 1.2;
    addScore(3000, GG.x, SEA.lv + 4, GG.z); feat("gorgo");
    for (const e of EN) if (e.on && !e.dead) killEnemy(e);
    for (const g of GAS) if (g.on) { g.fix = false; g.life = Math.min(g.life || 3, 3); g.t = Math.max(g.t, 1.5); }
    say("Ce l'hai fatta! Il Gorgo affonda nel fango, e l'aria si schiarisce!", true);
  }
  function updateGorgo(dt) {
    if (!Z.gorgo) return;
    if (GG.intro > 0 && !GG.on) { GG.intro += dt; if (GG.intro > 4.5) startGorgo(); else if (GG.intro > 2) { shake = Math.max(shake, 0.25); if (Math.random() < 0.5) emit(fr(-6, 6), SEA.lv + 0.2, fr(-6, 6), 0, fr(1, 3), 0, 1, 0.8, 0.5, 0.45, 0.25, 1, 0, 6); } }
    if (!GG.on) return;
    const G = GG, fast = ggFast(), lv = SEA.lv; G.t += dt; G.anim += dt; G.hit = Math.max(0, G.hit - dt); G.open = Math.max(0, G.open - dt); G.cd -= dt * fast;
    for (const s of G.sacs) s.hit = Math.max(0, s.hit - dt);
    const toP = Math.atan2(P.x - G.x, P.z - G.z);
    let sinkT = 0, jawT = G.open > 0 ? 0.55 : 0, turn = 1.2;
    if (G.st === "die") { G.dt += dt; sinkT = 9; turn = 0; if (Math.random() < 0.3) burst(G.x + fr(-3, 3), lv + 0.5, G.z + fr(-3, 3), 14, 5, 0.8, 0.6, [0.5, 0.45, 0.25], 0, 8); if (G.dt > 4 && !ending) ending = 0.01; }
    else if (G.st === "rise") { sinkT = 0; if (G.t > 2.6) { G.st = "idle"; G.t = 0; } }
    else if (G.st === "roar") { jawT = 0.7; shake = Math.max(shake, 0.15); if (G.t > 1.8) { G.st = "idle"; G.t = 0; G.cd = 1; if (G.phase >= 2) for (let i = 0; i < (G.phase >= 3 ? 3 : 2); i++) { const a = fr(0, TAU), q = spawnEnemy("toad", Math.sin(a) * 21, Math.cos(a) * 21, null); if (q) q.st = "chase"; } } }
    else if (G.st === "idle") {
      if (G.cd <= 0 && !P.dead) {
        G.cnt++; G.t = 0; G.k = 0;
        if (G.phase >= 2 && G.cnt % 4 === 0) G.st = "dive";
        else if (G.phase >= 2 && G.cnt % 2 === 1) { G.st = "tongueT"; G.tx = P.x + P.vx * 0.4; G.tz = P.z + P.vz * 0.4; SND.tele(); }
        else if (G.cnt % 3 === 0 || G.phase >= 3 && G.cnt % 3 === 2) { G.st = "breathT"; SND.tele(); }
        else G.st = "spit";
      }
    } else if (G.st === "spit") {
      // three balls of toxic mud, one after the other
      jawT = 0.35;
      if (G.t > G.k * 0.45 + 0.3 && G.k < (G.phase >= 3 ? 4 : 3)) { G.k++; ggMouth(_gq); const s = lob(_gq[0], _gq[1], _gq[2], P.x + P.vx * 0.6 + fr(-1.5, 1.5), P.z + P.vz * 0.6 + fr(-1.5, 1.5), true); SND.throw(); }
      if (G.t > 2.4) { G.st = "idle"; G.t = 0; G.cd = fr(1.6, 2.4); }
    } else if (G.st === "breathT") {
      // it breathes in: the sacs swell (and take more damage), then out comes a cloud of gas towards the astronaut
      jawT = 0.25; if (Math.random() < 0.6) { ggMouth(_gq); emit(_gq[0] + fr(-3, 3), _gq[1] + fr(-1, 2), _gq[2] + fr(-3, 3), 0, 0, 0, 0.6, 0.5, 0.6, 0.8, 0.3, 0.6, 0, 0); }
      sayOnce("ggBreath", "Sta inspirando: le sacche si gonfiano! Colpiscile ora, o allontanati: sta per sputare gas.");
      if (G.t > 1.5) {
        G.st = "breath"; G.t = 0; const d = Math.hypot(P.x - G.x, P.z - G.z) || 1, ux = (P.x - G.x) / d, uz = (P.z - G.z) / d;
        for (let i = 0; i < 4; i++) { const k = 8 + i * 5; addGas(G.x + ux * k + fr(-2, 2), G.z + uz * k + fr(-2, 2), 4.5, 10 + i); }
        ggMouth(_gq); burst(_gq[0], _gq[1], _gq[2], 40, 8, 1.2, 1, [0.6, 0.85, 0.3], 0, -1); noise(1, 0.08, 400);
      }
    } else if (G.st === "breath") { jawT = 0.7; if (G.t > 1) { G.st = "idle"; G.t = 0; G.cd = fr(1.4, 2); } }
    else if (G.st === "tongueT") {
      // the tongue: a line on the ground, then it lashes along it
      jawT = 0.5; turn = 3; G.tongue = 0;
      if (G.t > 1.1 / Math.sqrt(fast)) { G.st = "tongue"; G.t = 0; SND.dodge(); }
    } else if (G.st === "tongue") {
      jawT = 0.8; turn = 0; const len = Math.min(24, Math.hypot(G.tx - G.x, G.tz - G.z) + 2);
      G.tongue = Math.min(1, G.t / 0.25) * len;
      if (G.t < 0.4 && !P.dead && P.dodgeT <= 0) { ggMouth(_gq); const d = segPoint(_gq[0], 0, _gq[2], _gq[0] + Math.sin(G.yaw) * G.tongue, 0, _gq[2] + Math.cos(G.yaw) * G.tongue, P.x, 0, P.z); if (d < 1.3) hurtPlayer(17 * diff.edmg, _gq[0], _gq[2], 8); }
      if (G.t > 0.4) { G.st = "stuck"; G.t = 0; G.open = G.phase >= 3 ? 4.5 : 3.6; sayOnce("ggOpen", "La lingua è a terra e la bocca è aperta: spara dentro!"); }
    } else if (G.st === "stuck") {
      jawT = 0.85; turn = 0; G.tongue = damp(G.tongue, G.t > 2.4 ? 0 : G.tongue, 4, dt);
      if (G.t > 2.8) { G.st = "idle"; G.t = 0; G.tongue = 0; G.cd = fr(1, 1.6); }
    } else if (G.st === "dive") {
      sinkT = 7; turn = 0;
      if (G.t > 1.6 && G.k === 0) { G.k = 1; let s = (G.spot + 1 + ((Math.random() * 2) | 0)) % 3; G.spot = s; G.x = GG_SPOTS[s][0]; G.z = GG_SPOTS[s][1]; G.yaw = Math.atan2(P.x - G.x, P.z - G.z); }
      if (G.t > 2.6) { G.st = "rise"; G.t = 0; burst(G.x, lv + 0.3, G.z, 50, 8, 1.1, 0.8, [0.5, 0.45, 0.25], 0, 9); SND.roar(); }
    }
    G.sink = damp(G.sink, sinkT, G.st === "dive" || G.st === "die" ? 1.6 : 1.4, dt);
    G.jaw = damp(G.jaw, jawT, 6, dt);
    if (turn) G.yaw += clamp(angDiff(G.yaw, toP), -turn * dt, turn * dt);
    if (G.st === "tongueT") G.yaw += clamp(angDiff(G.yaw, Math.atan2(G.tx - G.x, G.tz - G.z)), -4 * dt, 4 * dt);
    ggMat();
    if (Math.random() < 0.2 && G.sink < 3) emit(G.x + fr(-4, 4), lv + 0.1, G.z + fr(-4, 4), 0, fr(0.5, 1.5), 0, 0.8, 0.4, 0.45, 0.42, 0.25, 1, 0, 4);
    for (let i = 0; i < 3; i++) if (G.sacs[i] && G.sacs[i].on && G.sink < 3) { ggPt(...GG_SAC[i], _gq); light(_gq[0], _gq[1] + 0.8, _gq[2], 6, 0.7, 1.3, 0.3); }
    if (G.open > 0) { ggMouth(_gq); light(_gq[0], _gq[1], _gq[2], 7, 1.6, 0.5, 0.6); }
  }
  function ggParts(fn) {
    if (!GG.on || GG.dead || GG.sink > 2 || GG.st === "rise") return;
    for (let i = 0; i < 3; i++) if (GG.sacs[i].on) fn(i, ggPt(GG_SAC[i][0], GG_SAC[i][1] + 0.5, GG_SAC[i][2], _gq));
    if (GG.open > 0) fn(3, ggMouth(_gq));
  }
  function ggBolt(ox, oy, oz, b) {
    if (!GG.on || GG.dead || GG.sink > 3) return false;
    let hit = false;
    ggParts((i, p) => { if (!hit && segPoint(ox, oy, oz, b.x, b.y, b.z, p[0], p[1], p[2]) < (i < 3 ? 1.4 : 1.6)) { hurtGorgo(i, b.dmg); burst(b.x, b.y, b.z, 5, 3, 0.3, 0.25, i < 3 ? [0.7, 1, 0.3] : [1, 0.5, 0.6]); hit = true; } });
    if (!hit && Math.hypot(b.x - GG.x, b.z - GG.z) < 4.6 && b.y < SEA.lv - GG.sink + 5.5) {
      hit = true; SND.clank(); burst(b.x, b.y, b.z, 5, 3, 0.3, 0.25, [0.5, 0.45, 0.3], 0, 6);
      if (!seen.ggSkin) { seen.ggSkin = 1; say(GG.phase === 1 ? "La pelle è dura come la roccia! Mira alle sacche luminose sulla gobba." : "Mira alla bocca, quando la tiene aperta!"); }
    }
    return hit;
  }
  function ggBlast(x, y, z, dmg) { ggParts((i, p) => { if (Math.hypot(p[0] - x, p[2] - z) < grenR() + 1.6 && Math.abs(p[1] - y) < 5) hurtGorgo(i, dmg * 0.7); }); }
  function ggAim() {
    let bd = 1e9, ok = false;
    ggParts((i, p) => { const vx = p[0] - RO[0], vy = p[1] - RO[1], vz = p[2] - RO[2], t = vx * RD[0] + vy * RD[1] + vz * RD[2]; if (t < 0) return; const qx = RO[0] + RD[0] * t - p[0], qy = RO[1] + RD[1] * t - p[1], qz = RO[2] + RD[2] * t - p[2], d = qx * qx + qy * qy + qz * qz; if (d < 2.6 && d < bd) { bd = d; ok = true; AIM.x = p[0]; AIM.y = p[1]; AIM.z = p[2]; } });
    if (ok) AIM.yaw = Math.atan2(AIM.x - P.x, AIM.z - P.z);
    return ok;
  }
  function ggTouch(yaw) {
    let bd = 0.6, ok = false;
    ggParts((i, p) => { const a = Math.abs(angDiff(yaw, Math.atan2(p[0] - P.x, p[2] - P.z))); if (a < bd) { bd = a; ok = true; AIM.x = p[0]; AIM.y = p[1]; AIM.z = p[2]; } });
    return ok;
  }
  function drawGorgo() {
    if (!Z.gorgo || !GG.on || !RG.gorH || GG.sink > 6.5) return;
    const G = GG, fl = G.hit > 0 ? 0.5 : 0;
    BONE1.set(GHM); drawSkin(RG.gorH, BONE1, 1 + fl, 1 + fl, 1 + fl, G.st === "roar" ? 0.3 : 0, 0.4);
    const j = _gj; j.set(GHM); mT(j, 0, 0.72, 0.7); mRX(j, G.jaw * 0.6); BONE1.set(j); drawSkin(RG.gorJ, BONE1, 1 + fl, 1 + fl, 1 + fl, G.open > 0 ? 0.6 + Math.sin(clock * 10) * 0.3 : 0, 0.4);
    for (let i = 0; i < 3; i++) {
      const s = G.sacs[i]; if (!s || !s.on) continue; const sw = G.st === "breathT" ? 1 + Math.min(1, G.t / 1.5) * 0.35 : 1 + Math.sin(clock * 3 + i) * 0.05;
      const m = _gj; m.set(GHM); mT(m, GG_SAC[i][0], GG_SAC[i][1], GG_SAC[i][2]); mS(m, sw * (1 + s.hit * 2), sw * (1 + s.hit * 2), sw * (1 + s.hit * 2)); BONE1.set(m);
      drawSkin(RG.gorS, BONE1, 0.75 + s.hit * 3, 1.1, 0.35, 0.8 + (sw - 1) * 3 + s.hit * 2, 0.3);
    }
    if (G.tongue > 0.2) {
      ggMouth(_gq); const n = Math.ceil(G.tongue / 1.2);
      for (let i = 0; i < n; i++) { const k0 = (i / n) * G.tongue, k1 = ((i + 1) / n) * G.tongue, x0 = _gq[0] + Math.sin(G.yaw) * k0, z0 = _gq[2] + Math.cos(G.yaw) * k0, x1 = _gq[0] + Math.sin(G.yaw) * k1, z1 = _gq[2] + Math.cos(G.yaw) * k1;
        const y0 = lerp(_gq[1], Math.max(heightAt(x0, z0), SEA.lv) + 0.25, Math.min(1, k0 / 3)), y1 = lerp(_gq[1], Math.max(heightAt(x1, z1), SEA.lv) + 0.25, Math.min(1, k1 / 3)), d = Math.hypot(x1 - x0, y1 - y0, z1 - z0) || 1;
        const m = at(x0, y0, z0, G.yaw); mRX(m, -Math.asin(clamp((y1 - y0) / d, -1, 1))); mS(m, 0.75 - (i / n) * 0.3, 0.3, d * 1.05); mT(m, 0, 0, 0.5); draw(ME.wall, m, 0.85, 0.3, 0.4, 1, 0.3); }
    }
  }
  function drawGorgoGlow() {
    if (!Z.gorgo || !GG.on || GG.dead) return;
    if (GG.st === "tongueT") {
      ggMouth(_gq); const len = Math.min(24, Math.hypot(GG.tx - GG.x, GG.tz - GG.z) + 2), bl = 0.5 + 0.5 * Math.sin(clock * 20);
      for (let k = 4; k < len; k += 1.6) { const x = _gq[0] + Math.sin(GG.yaw) * k, z = _gq[2] + Math.cos(GG.yaw) * k, m = at(x, Math.max(heightAt(x, z), SEA.lv) + 0.12, z); mS(m, 0.9, 1, 0.9); draw(ME.disc, m, 1, 0.3, 0.4, 0.35 + bl * 0.3, 0, 0, 2); }
    }
  }

