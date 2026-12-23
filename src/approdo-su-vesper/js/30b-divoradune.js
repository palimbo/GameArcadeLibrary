  // ---------- the Divoradune, the worm of the dunes ----------
  // a giant worm that swims under the sand of the Conca delle Ossa: only a wake of sand shows where it is. Three phases:
  // the amber sacs on its back (out of the sand when it rears up to spit, or when it leaps across the hollow); the gullet
  // at the back of its mouth (open when it rears up to swallow sand and pull you in, or when it charges and crashes
  // against a rock umbrella); the fury (a sandstorm, and the sand worms come too).
  // The body follows the head along the path the head has made (a trail of points): under the sand it is hidden by the
  // ground itself, out of the sand it arcs as it rises and dives.
  const DV = { on: false, intro: 0, dead: false, phase: 0, st: "", t: 0, cd: 0, x: 0, y: -8, z: 0, yaw: 0, pitch: 0, ang: 0, sacs: [], core: 1, coreMax: 1, open: 0, mouth: 0, hit: 0, dt: 0, cnt: 0, k: 0,
    ax: 0, az: 0, lx: 0, lz: 1, bit: false, up: 0, mode: "", trail: [] };
  const DV_N = 11, DV_SP = 1.55, DV_PH = ["", "le sacche d'ambra", "la gola", "la furia"], DV_PH3 = 0.45, DV_SAC = [1, 3, 5];
  const DVM = m4(), DSM = []; for (let i = 0; i < DV_N; i++) DSM.push(m4());
  const DSP = []; for (let i = 0; i < DV_N; i++) DSP.push([0, 0, 0]);
  const _dq = [0, 0, 0], _da = [0, 0, 0], _db = [0, 0, 0], _dm = m4();
  function resetDivo() { DV.on = false; DV.intro = 0; DV.dead = false; DV.phase = 0; DV.open = 0; DV.mouth = 0; DV.trail.length = 0; }
  // the trail: a straight line going back (and down) from a point, newest first
  function dvSeed(x, y, z, dx, dz, slope) { DV.trail.length = 0; for (let s = 0.4; s < 26; s += 0.4) DV.trail.push({ x: x - dx * s, y: y - slope * s, z: z - dz * s }); }
  // the point at distance d along the body (from the neck backwards); past the end of the trail it goes straight down
  function dvAlong(d, o) {
    let px = DV.x, py = DV.y, pz = DV.z, acc = 0;
    for (const q of DV.trail) {
      const l = Math.hypot(q.x - px, q.y - py, q.z - pz);
      if (acc + l >= d && l > 0) { const k = (d - acc) / l; o[0] = px + (q.x - px) * k; o[1] = py + (q.y - py) * k; o[2] = pz + (q.z - pz) * k; return o; }
      acc += l; px = q.x; py = q.y; pz = q.z;
    }
    o[0] = px; o[1] = py - (d - acc); o[2] = pz; return o;
  }
  function dvMat() {
    const V = DV;
    mIdent(DVM); mT(DVM, V.x, V.y, V.z); mRY(DVM, V.yaw); mRX(DVM, V.pitch);
    for (let i = 0; i < DV_N; i++) {
      const d = 0.85 + i * DV_SP, s = 1 - (i / DV_N) * 0.4, m = DSM[i];
      dvAlong(d, DSP[i]); dvAlong(d - 0.45, _da); dvAlong(d + 0.45, _db);
      const dx = _da[0] - _db[0], dy = _da[1] - _db[1], dz = _da[2] - _db[2], l = Math.hypot(dx, dy, dz) || 1;
      mIdent(m); mT(m, DSP[i][0], DSP[i][1], DSP[i][2]); mRY(m, Math.atan2(dx, dz)); mRX(m, -Math.asin(clamp(dy / l, -1, 1))); mRZ(m, Math.sin(clock * 2 - i * 0.6) * 0.06); mS(m, s, s, s);
    }
  }
  const dvSac = (j, o) => ptM(DSM[DV_SAC[j]], 0, 1.3, 0.3, o);
  const dvCore = (o) => ptM(DVM, 0, 0, 1.55, o);
  const dvMouth = (o) => ptM(DVM, 0, 0, 2.6, o);
  const dvFast = () => (DV.phase >= 3 ? 1.3 : DV.phase === 2 ? 1.12 : 1);
  function startDivo() {
    const a = Math.atan2(P.x, P.z) + Math.PI, x = Math.sin(a) * 8, z = Math.cos(a) * 8;
    Object.assign(DV, { on: true, dead: false, phase: 1, st: "rise", t: 0, cd: 3, x, y: -7, z, yaw: Math.atan2(P.x - x, P.z - z), pitch: -1.35, ang: a, open: 0, mouth: 0, hit: 0, dt: 0, cnt: 0, k: 0, coreMax: 520 * diff.ehp });
    DV.core = DV.coreMax; dvSeed(x, -7, z, 0, 0, 1);
    DV.sacs = DV_SAC.map(() => ({ hp: 110 * diff.ehp, max: 110 * diff.ehp, on: true, hit: 0 }));
    SND.roar(); shake = 0.9; burst(x, heightAt(x, z) + 0.3, z, 50, 8, 1.2, 0.7, PAL.dust.map((c) => c * 0.9), 0, 9); dvMat();
  }
  function dvPhase(n) {
    DV.phase = n; DV.st = "roar"; DV.t = 0; DV.open = 0; SND.roar(); shake = Math.max(shake, 0.8); addScore(500, DV.x, DV.y + 3, DV.z);
    if (n === 2) say("Sacche scoppiate! Ora apre la bocca: quando inghiotte sabbia o resta stordito, in fondo alla gola c'è il suo punto debole. Fallo sbattere contro una roccia a ombrello!", true);
    if (n === 3) say("È furioso! Ha sollevato una tempesta di sabbia e chiama i vermi: segui l'onda di sabbia, non perderlo di vista.", true);
  }
  function hurtDivo(part, dmg) {
    if (DV.dead || DV.st === "rise") return;
    if (part < 3) {
      const s = DV.sacs[part]; if (!s.on) return; s.hp -= dmg; s.hit = 0.12; DV.hit = 0.1; SND.hit();
      if (s.hp <= 0) {
        s.on = false; dvSac(part, _dq); burst(_dq[0], _dq[1], _dq[2], 40, 7, 1, 0.6, [1.2, 0.8, 0.3], 1, 6); SND.boom(); addScore(300, _dq[0], _dq[1] + 1, _dq[2]);
        const left = DV.sacs.filter((q) => q.on).length;
        if (!left) dvPhase(2); else say(left === 1 ? "Ne manca una!" : "Una sacca è scoppiata!");
      }
    } else {
      if (DV.open <= 0) return;
      DV.core -= dmg; DV.hit = 0.1; SND.hit();
      if (DV.phase === 2 && DV.core < DV.coreMax * DV_PH3) dvPhase(3);
      if (DV.core <= 0) dvDie();
    }
  }
  function dvDie() {
    DV.dead = true; DV.st = "die"; DV.t = 0; DV.dt = 0; DV.open = 0; SND.roar(); shake = 1.2;
    addScore(3000, DV.x, DV.y + 3, DV.z); feat("divoradune");
    for (const e of EN) if (e.on && !e.dead) killEnemy(e);
    say("Ce l'hai fatta! Il Divoradune si accascia nella sabbia, e la tempesta si posa.", true);
  }
  // steering: the head turns towards a point (yaw and pitch, at most turn rad/s) and goes forward
  function dvSteer(tx, ty, tz, spd, turn, dt) {
    const V = DV, dx = tx - V.x, dy = ty - V.y, dz = tz - V.z, h = Math.hypot(dx, dz);
    V.yaw += clamp(angDiff(V.yaw, Math.atan2(dx, dz)), -turn * dt, turn * dt);
    V.pitch = clamp(V.pitch + clamp(-Math.atan2(dy, Math.max(h, 0.001)) - V.pitch, -turn * dt, turn * dt), -1.45, 1.45);
    const cp = Math.cos(V.pitch); V.x += Math.sin(V.yaw) * cp * spd * dt; V.z += Math.cos(V.yaw) * cp * spd * dt; V.y -= Math.sin(V.pitch) * spd * dt;
  }
  // a point inside the hollow, at least m metres from the wall
  function dvIn(x, z, m, o) { const r = Math.hypot(x, z), R = 24 - m; if (r > R) { x *= R / r; z *= R / r; } o[0] = x; o[1] = 0; o[2] = z; return o; }
  // the head bites whoever it touches (once per attack)
  function dvBite(r, dmg, kb) {
    if (DV.bit || P.dead || P.dodgeT > 0) return;
    ptM(DVM, 0, 0, 1.4, _dq);
    if (Math.hypot(P.x - _dq[0], P.z - _dq[2]) < r && Math.abs(P.y + 0.9 - _dq[1]) < r + 0.6) { DV.bit = true; hurtPlayer(dmg * diff.edmg, _dq[0], _dq[2], kb); }
  }
  function updateDivo(dt) {
    if (!Z.divo) return;
    if (DV.intro > 0 && !DV.on) {
      if (Math.hypot(P.x, P.z) < 21 || DV.intro > 1) { DV.intro += dt; if (DV.intro > 3.2) startDivo(); else if (DV.intro > 1.4) { shake = Math.max(shake, 0.2); if (Math.random() < 0.5) emit(fr(-8, 8), 0.3, fr(-8, 8), 0, fr(1, 3), 0, 0.8, 0.5, PAL.dust[0], PAL.dust[1], PAL.dust[2], 0.7, 0, 6); } }
      return;
    }
    if (!DV.on) return;
    const V = DV, fast = dvFast(), gy = heightAt(V.x, V.z); V.t += dt; V.hit = Math.max(0, V.hit - dt); V.open = Math.max(0, V.open - dt); V.cd -= dt * fast;
    for (const s of V.sacs) s.hit = Math.max(0, s.hit - dt);
    let mouth = 0.1, keepTrail = false;
    if (V.st === "die") {
      V.dt += dt; mouth = 0.6;
      if (V.dt < 2) { dvSteer(V.x + Math.sin(V.yaw) * 2, 7, V.z + Math.cos(V.yaw) * 2, 2, 1.2, dt); shake = Math.max(shake, 0.3); if (Math.random() < 0.5) { dvCore(_dq); burst(_dq[0], _dq[1], _dq[2], 6, 4, 0.8, 0.5, [1.2, 0.7, 0.3], 1, 2); } }
      else dvSteer(V.x + Math.sin(V.yaw) * 8, -9, V.z + Math.cos(V.yaw) * 8, 3, 0.7, dt);
      if (V.dt > 4.5 && !ending) ending = 0.01;
    } else if (V.st === "rise") {
      // the intro: it bursts out of the sand, roars, and dives
      mouth = 0.5; if (V.t < 1.8) dvSteer(V.x + Math.sin(V.yaw) * 1.5, 8, V.z + Math.cos(V.yaw) * 1.5, 7, 1.5, dt); else { keepTrail = true; mouth = 1; V.yaw += clamp(angDiff(V.yaw, Math.atan2(P.x - V.x, P.z - V.z)), -dt, dt); shake = Math.max(shake, 0.25); }
      if (V.t > 3.4) { V.st = "sink"; V.t = 0; }
    } else if (V.st === "roar") {
      mouth = 1; if (V.y < 4) dvSteer(V.x + Math.sin(V.yaw) * 2, 5.5, V.z + Math.cos(V.yaw) * 2, 6, 2, dt); else keepTrail = true; shake = Math.max(shake, 0.12);
      if (V.t > 1.8) {
        V.st = "sink"; V.t = 0; V.cd = 1.5;
        if (V.phase >= 2) for (let i = 0; i < (V.phase >= 3 ? 3 : 2); i++) { const a = fr(0, TAU), q = spawnEnemy(V.phase >= 3 && i < 2 ? "worm" : "scorp", Math.sin(a) * 15, Math.cos(a) * 15, null); if (q && q.type === "scorp") { q.st = "chase"; q.rise = 1; } }
      }
    } else if (V.st === "swim") {
      // under the sand it circles the astronaut, a wake of sand over it
      V.ang += dt * 0.45 * fast; dvIn(P.x + Math.sin(V.ang) * 14, P.z + Math.cos(V.ang) * 14, 3, _dq);
      dvSteer(_dq[0], -4.5, _dq[2], 9 * fast, 1.7, dt);
      if (V.cd <= 0 && !P.dead) {
        V.cnt++; V.t = 0; V.k = 0; V.bit = false; const c = V.cnt;
        if (V.phase === 1) V.st = c % 2 ? "leapT" : "rearT";
        else V.st = c % 3 === 1 ? "chargeT" : c % 3 === 2 ? "rearT" : "leapT";
        if (V.st === "leapT") {
          dvIn(P.x + P.vx * 0.6, P.z + P.vz * 0.6, 4, _dq); V.ax = _dq[0]; V.az = _dq[2];
          let dx = V.ax - V.x, dz = V.az - V.z, l = Math.hypot(dx, dz) || 1; dx /= l; dz /= l;
          if (Math.hypot(V.ax + dx * 12, V.az + dz * 12) > 22) { const a = Math.atan2(-V.ax, -V.az) + fr(-0.5, 0.5); dx = Math.sin(a); dz = Math.cos(a); }
          V.lx = dx; V.lz = dz; SND.tele(); noise(1.2, 0.05, 220, 0.7);
        } else if (V.st === "rearT") {
          for (let k = 0; k < 12; k++) { const a = fr(0, TAU), x = P.x + Math.sin(a) * fr(11, 14), z = P.z + Math.cos(a) * fr(11, 14); if (Math.hypot(x, z) < 19) { V.ax = x; V.az = z; break; } if (k === 11) { V.ax = P.x * 0.3; V.az = P.z * 0.3; } }
          V.mode = V.phase >= 2 && V.cnt % 2 === 0 ? "gulp" : "spit";
        } else {
          const a = Math.atan2(P.x, P.z) + Math.PI + fr(-0.6, 0.6), qx = Math.sin(a) * 21, qz = Math.cos(a) * 21, dx = P.x - qx, dz = P.z - qz, l = Math.hypot(dx, dz) || 1;
          V.lx = dx / l; V.lz = dz / l; V.x = qx; V.z = qz; V.y = -2.6; V.yaw = Math.atan2(V.lx, V.lz); V.pitch = 0; dvSeed(V.x, V.y, V.z, V.lx, V.lz, 0.35); SND.tele();
        }
      }
    } else if (V.st === "leapT") {
      // a ring of sand where it will burst out; it goes to get a run-up under the sand
      dvSteer(V.ax - V.lx * 6, -6, V.az - V.lz * 6, 16, 3, dt);
      sayOnce("dvLeap", "Dove la sabbia gira in cerchio sta per saltare fuori: spostati! In volo le sacche d'ambra sono scoperte.");
      if (V.t > 1.35 / Math.sqrt(fast)) { V.st = "leap"; V.t = 0; V.k = 0; V.x = V.ax - V.lx * 4; V.z = V.az - V.lz * 4; V.y = -4; V.yaw = Math.atan2(V.lx, V.lz); dvSeed(V.x, -4, V.z, V.lx, V.lz, 0.5); }
    } else if (V.st === "leap") {
      // a big arc across the hollow: out of the sand at the ring, back in a dozen metres further on
      const T = 1.7 / Math.sqrt(fast), k = Math.min(1, V.t / T), d = -4 + 16 * k, y = -4 + 40 * k * (1 - k), vy = 40 * (1 - 2 * k), vh = 16;
      V.x = V.ax + V.lx * d; V.z = V.az + V.lz * d; V.y = y; V.pitch = -Math.atan2(vy, vh); mouth = 0.7;
      const g = heightAt(V.x, V.z);
      if (V.k === 0 && y > g) { V.k = 1; burst(V.x, g + 0.3, V.z, 40, 7, 1, 0.7, PAL.dust, 0, 10); noise(0.6, 0.06, 300); shake = Math.max(shake, 0.6); const s = SW.find((q) => !q.on); if (s) Object.assign(s, { on: true, x: V.x, z: V.z, r: 0.5, max: 4.5, t: 0, hit: false, dmg: 14 * diff.edmg }); }
      if (V.k === 1 && k > 0.5 && y < g) { V.k = 2; burst(V.x, g + 0.3, V.z, 40, 7, 1, 0.7, PAL.dust, 0, 10); noise(0.6, 0.06, 300); shake = Math.max(shake, 0.7); SND.boom(); const s = SW.find((q) => !q.on); if (s) Object.assign(s, { on: true, x: V.x, z: V.z, r: 0.5, max: V.phase >= 3 ? 8 : 6.5, t: 0, hit: false, dmg: 16 * diff.edmg }); }
      dvBite(2.8, 20, 9);
      if (k >= 1) { V.st = "swim"; V.t = 0; V.cd = fr(2, 3); V.ang = Math.atan2(V.x - P.x, V.z - P.z); }
    } else if (V.st === "rearT") {
      dvSteer(V.ax, -5.5, V.az, 15, 3, dt);
      if (Math.random() < 0.6) emit(V.ax + fr(-2, 2), heightAt(V.ax, V.az) + 0.2, V.az + fr(-2, 2), fr(-1, 1), fr(2, 4), fr(-1, 1), 0.7, 0.4, PAL.dust[0], PAL.dust[1], PAL.dust[2], 0.8, 0, 8);
      if (V.t > 1.1) {
        const dx = P.x - V.ax, dz = P.z - V.az, l = Math.hypot(dx, dz) || 1; V.lx = dx / l; V.lz = dz / l;
        V.st = "rear"; V.t = 0; V.x = V.ax - V.lx * 3; V.z = V.az - V.lz * 3; V.y = -3.5; V.yaw = Math.atan2(V.lx, V.lz); V.pitch = -0.9; dvSeed(V.x, V.y, V.z, V.lx, V.lz, 0.9);
        burst(V.ax, heightAt(V.ax, V.az) + 0.3, V.az, 40, 6, 1, 0.7, PAL.dust, 0, 10); noise(0.6, 0.06, 300); shake = Math.max(shake, 0.4);
      }
    } else if (V.st === "rear") {
      // it rises in an arch over the sand and looks at you: spits balls of sand, or opens its mouth and swallows (and pulls you in)
      if (V.t < 1.2) { dvSteer(V.ax + V.lx * 1.5, 6.5, V.az + V.lz * 1.5, 8, 2.4, dt); mouth = 0.3; }
      else {
        keepTrail = true;
        V.yaw += clamp(angDiff(V.yaw, Math.atan2(P.x - V.x, P.z - V.z)), -1.5 * dt, 1.5 * dt); V.pitch = damp(V.pitch, 0.35 + Math.sin(V.t * 2) * 0.05, 3, dt); V.y = damp(V.y, 6.2 + Math.sin(V.t * 1.5) * 0.3, 2, dt);
        const h = V.t - 1.2;
        if (V.mode === "spit") {
          sayOnce("dvSpit", "Sputa sabbia! Spostati di lato. Le sacche d'ambra sulla schiena ora sono fuori dalla sabbia: sparagli!");
          mouth = 0.25 + Math.max(0, Math.sin(h * Math.PI * 1.2)) * 0.5;
          const n = Math.floor(h / 0.85);
          if (n > V.k - 1 && n < 3 && h > 0.4) {
            V.k = n + 1; dvMouth(_dq); SND.throw(); const shots = V.phase >= 3 ? 5 : 3;
            for (let i = 0; i < shots; i++) { const a = Math.atan2(P.x - _dq[0], P.z - _dq[2]) + (i - (shots - 1) / 2) * 0.24, dd = clamp(Math.hypot(P.x - _dq[0], P.z - _dq[2]), 5, 22) + fr(-1, 1.5); const s = lob(_dq[0], _dq[1], _dq[2], _dq[0] + Math.sin(a) * dd + P.vx * 0.4, _dq[2] + Math.cos(a) * dd + P.vz * 0.4, true); if (s) s.sand = true; }
          }
          if (h > 3.2) { V.st = "sink"; V.t = 0; }
        } else {
          // the gulp: the mouth wide open, the sand (and you) pulled towards it
          mouth = h < 0.5 ? h * 2 : 1; V.open = h > 0.4 && h < 4 ? 0.2 : V.open;
          sayOnce("dvGulp", "Inghiotte la sabbia e ti tira dentro! Corri via, o riparati dietro una roccia, e spara in fondo alla gola.");
          if (h > 0.4 && h < 4) {
            dvMouth(_dq); const dx = _dq[0] - P.x, dz = _dq[2] - P.z, d = Math.hypot(dx, dz) || 1, ux = dx / d, uz = dz / d;
            for (let i = 0; i < 3; i++) { const a = fr(0, TAU), r = fr(3, 10); emit(_dq[0] + Math.sin(a) * r, heightAt(_dq[0] + Math.sin(a) * r, _dq[2] + Math.cos(a) * r) + 0.3, _dq[2] + Math.cos(a) * r, -Math.sin(a) * r * 0.9, fr(1, 3), -Math.cos(a) * r * 0.9, 1, 0.3, PAL.dust[0], PAL.dust[1], PAL.dust[2], 0.7, 0, 0); }
            if (!P.dead && d < 22 && !sheltered(P.x, P.z, -ux, -uz)) moveBody(P, ux * (V.phase >= 3 ? 3.6 : 3) * dt, uz * (V.phase >= 3 ? 3.6 : 3) * dt, 0.45);
            if (d < 4.2) dvBite(4.5, 22, 12);
          }
          if (h > 4.4) { V.st = "sink"; V.t = 0; }
        }
      }
    } else if (V.st === "chargeT") {
      // it comes up at the edge of the hollow, its back out of the sand, and lines up with you: the line on the ground is its way
      keepTrail = true; V.y = damp(V.y, gy + 0.55, 3, dt); mouth = 0.4;
      if (Math.random() < 0.8) emit(V.x + fr(-2, 2), gy + 0.3, V.z + fr(-2, 2), fr(-2, 2), fr(1, 3), fr(-2, 2), 0.7, 0.4, PAL.dust[0], PAL.dust[1], PAL.dust[2], 0.8, 0, 8);
      sayOnce("dvCharge", "Sta per caricare! Mettiti dietro una roccia a ombrello: se ci sbatte contro, resta stordito con la bocca aperta.");
      if (V.t > 1.5 / Math.sqrt(fast)) { V.st = "charge"; V.t = 0; V.bit = false; SND.roar(); }
    } else if (V.st === "charge") {
      // it rushes straight on, ploughing the sand: a rock umbrella stops it
      const v = 17 * fast; V.x += V.lx * v * dt; V.z += V.lz * v * dt; V.y = heightAt(V.x, V.z) + 0.55; V.yaw = Math.atan2(V.lx, V.lz); V.pitch = 0; mouth = 0.5;
      for (let i = 0; i < 3; i++) emit(V.x + V.lz * fr(1.4, 2) * (i % 2 ? 1 : -1), V.y, V.z - V.lx * fr(1.4, 2) * (i % 2 ? 1 : -1), V.lz * fr(2, 5) * (i % 2 ? 1 : -1), fr(2, 5), -V.lx * fr(2, 5) * (i % 2 ? 1 : -1), 0.8, 0.45, PAL.dust[0], PAL.dust[1], PAL.dust[2], 0.8, 0, 9);
      shake = Math.max(shake, 0.15); dvBite(2.8, 22, 11);
      const fx = V.x + V.lx * 2.4, fz = V.z + V.lz * 2.4, st = stones.find((s) => Math.hypot(s.x - fx, s.z - fz) < 1.9);
      if (st) {
        V.st = "stun"; V.t = 0; V.open = V.phase >= 3 ? 4 : 4.5; st.hit = 1; shake = 1; SND.boom(); burst(fx, V.y + 1.5, fz, 40, 6, 0.9, 0.6, hex(PAL.r1), 0, 9); light(fx, V.y + 2, fz, 10, 1.6, 1.1, 0.6);
        say(seen.dvStun ? "Stordito! Spara in gola!" : "Ha sbattuto contro la roccia ed è stordito! La gola è aperta: spara!", true); seen.dvStun = 1;
      } else if (V.t > 0.6 && Math.hypot(V.x, V.z) > 22.5) { V.st = "sink"; V.t = 0; }
    } else if (V.st === "stun") {
      keepTrail = true; mouth = 1; V.y = damp(V.y, gy + 0.9, 3, dt); V.pitch = damp(V.pitch, -0.25 + Math.sin(V.t * 9) * 0.04, 3, dt);
      if (Math.random() < 0.3) { ptM(DVM, 0, 1.6, 1, _dq); emit(_dq[0], _dq[1], _dq[2], fr(-1, 1), fr(1, 2), fr(-1, 1), 0.6, 0.25, 1, 1, 0.7, 1, 1, 0); }
      if (V.open <= 0) { V.st = "sink"; V.t = 0; }
    } else if (V.st === "sink") {
      dvSteer(V.x + Math.sin(V.yaw) * 8, -7, V.z + Math.cos(V.yaw) * 8, 8, 2, dt); mouth = 0.2;
      if (V.y < -4.5 || V.t > 3) { V.st = "swim"; V.t = 0; V.cd = Math.max(V.cd, fr(1.6, 2.6)); V.ang = Math.atan2(V.x - P.x, V.z - P.z); }
    }
    // keep inside the hollow
    const r = Math.hypot(V.x, V.z); if (r > 26) { V.x *= 26 / r; V.z *= 26 / r; }
    if (!keepTrail) { const q = V.trail[0]; if (!q || Math.hypot(V.x - q.x, V.y - q.y, V.z - q.z) > 0.3) { V.trail.unshift({ x: V.x, y: V.y, z: V.z }); if (V.trail.length > 90) V.trail.pop(); } }
    V.mouth = damp(V.mouth, mouth, 6, dt);
    dvMat();
    // the wake of sand over it while it swims near the surface
    const g2 = heightAt(V.x, V.z);
    if (V.y < g2 && V.y > g2 - 8 && V.st !== "die") {
      if (Math.random() < 0.9) emit(V.x + fr(-1.2, 1.2), g2 + 0.2, V.z + fr(-1.2, 1.2), fr(-1, 1), fr(1.5, 3.5), fr(-1, 1), 0.8, 0.45, PAL.dust[0], PAL.dust[1], PAL.dust[2], 0.85, 0, 7);
      if (Math.hypot(P.x - V.x, P.z - V.z) < 9) shake = Math.max(shake, 0.06);
    }
    // the body out of the sand pushes the astronaut away
    if (V.st !== "leap" && !P.dead && P.dodgeT <= 0) {
      for (let i = -1; i < DV_N; i++) {
        const c = i < 0 ? ptM(DVM, 0, 0, 1, _dq) : DSP[i], rr2 = (i < 0 ? 1.7 : 1.45 * (1 - (i / DV_N) * 0.4)) + 0.45;
        if (c[1] < heightAt(c[0], c[2]) - 1.2 || Math.abs(c[1] - P.y - 1) > rr2 + 1) continue;
        const px = P.x - c[0], pz = P.z - c[2], pd = Math.hypot(px, pz); if (pd < rr2 && pd > 0.001) { P.x = c[0] + (px / pd) * rr2; P.z = c[2] + (pz / pd) * rr2; }
      }
    }
    for (let j = 0; j < 3; j++) if (V.sacs[j] && V.sacs[j].on && !V.dead) { dvSac(j, _dq); if (_dq[1] > heightAt(_dq[0], _dq[2])) light(_dq[0], _dq[1] + 0.5, _dq[2], 6, 1.4, 0.9, 0.3); }
    if (V.open > 0) { dvCore(_dq); light(_dq[0], _dq[1], _dq[2], 8, 1.6, 0.7, 0.4); }
  }
  // the parts that can be hit: the sacs out of the sand, the gullet while the mouth is open
  function dvParts(fn) {
    if (!DV.on || DV.dead || DV.st === "rise") return;
    for (let i = 0; i < 3; i++) if (DV.sacs[i].on) { dvSac(i, _dq); if (_dq[1] > heightAt(_dq[0], _dq[2]) + 0.2) fn(i, _dq); }
    if (DV.open > 0) fn(3, dvCore(_dq));
  }
  function dvBolt(ox, oy, oz, b) {
    if (!DV.on || DV.dead) return false;
    let hit = false;
    dvParts((i, p) => { if (!hit && segPoint(ox, oy, oz, b.x, b.y, b.z, p[0], p[1], p[2]) < (i < 3 ? 1.25 : 1.4)) { hurtDivo(i, b.dmg); burst(b.x, b.y, b.z, 5, 3, 0.3, 0.25, i < 3 ? [1.2, 0.8, 0.3] : [1.2, 0.5, 0.4]); hit = true; } });
    if (!hit) {
      for (let i = -1; i < DV_N && !hit; i++) {
        const c = i < 0 ? ptM(DVM, 0, 0, 1, _db) : DSP[i]; if (c[1] < heightAt(c[0], c[2]) - 0.8) continue;
        if (Math.hypot(b.x - c[0], b.y - c[1], b.z - c[2]) < (i < 0 ? 1.9 : 1.5)) {
          hit = true; SND.clank(); burst(b.x, b.y, b.z, 5, 3, 0.3, 0.25, [0.9, 0.7, 0.4], 0, 6);
          if (!seen.dvSkin) { seen.dvSkin = 1; say(DV.phase === 1 ? "La corazza è troppo dura! Mira alle sacche d'ambra sulla schiena." : "Mira in fondo alla gola, quando apre la bocca!"); }
        }
      }
    }
    return hit;
  }
  function dvBlast(x, y, z, dmg) { dvParts((i, p) => { if (Math.hypot(p[0] - x, p[2] - z) < grenR() + 1.6 && Math.abs(p[1] - y) < 5) hurtDivo(i, dmg * 0.7); }); }
  function dvAim() {
    let bd = 1e9, ok = false;
    dvParts((i, p) => { const vx = p[0] - RO[0], vy = p[1] - RO[1], vz = p[2] - RO[2], t = vx * RD[0] + vy * RD[1] + vz * RD[2]; if (t < 0) return; const qx = RO[0] + RD[0] * t - p[0], qy = RO[1] + RD[1] * t - p[1], qz = RO[2] + RD[2] * t - p[2], d = qx * qx + qy * qy + qz * qz; if (d < 3 && d < bd) { bd = d; ok = true; AIM.x = p[0]; AIM.y = p[1]; AIM.z = p[2]; } });
    if (ok) AIM.yaw = Math.atan2(AIM.x - P.x, AIM.z - P.z);
    return ok;
  }
  function dvTouch(yaw) {
    let bd = 0.6, ok = false;
    dvParts((i, p) => { if (Math.hypot(p[0] - P.x, p[2] - P.z) > 30) return; const a = Math.abs(angDiff(yaw, Math.atan2(p[0] - P.x, p[2] - P.z))); if (a < bd) { bd = a; ok = true; AIM.x = p[0]; AIM.y = p[1]; AIM.z = p[2]; } });
    return ok;
  }
  function drawDivo() {
    if (!Z.divo || !DV.on || !RG.dvH) return;
    const V = DV, fl = V.hit > 0 ? 0.5 : 0, die = V.dead ? Math.min(1, V.dt / 4) : 0, c = 1 + fl - die * 0.3;
    for (let i = 0; i < DV_N; i++) {
      const p = DSP[i]; if (p[1] < heightAt(p[0], p[2]) - 2.6) continue;
      drawRigid(RG.dvS, DSM[i], c, c, c, 0, 0.4);
    }
    for (let j = 0; j < 3; j++) {
      const s = V.sacs[j]; if (!s || !s.on) continue; const p = DSP[DV_SAC[j]]; if (p[1] < heightAt(p[0], p[2]) - 2.6) continue;
      const m = _dm; m.set(DSM[DV_SAC[j]]); mT(m, 0, 1.25, 0.3); const k = 1.15 * (1 + s.hit * 2) + Math.sin(clock * 3 + j) * 0.05; mS(m, k, k, k);
      drawRigid(RG.dvSac, m, 1.25 + s.hit * 3, 0.78, 0.3, 0.9 + Math.sin(clock * 3 + j) * 0.3 + s.hit * 2, 0.3);
    }
    if (V.y < heightAt(V.x, V.z) - 4) return;
    drawRigid(RG.dvH, DVM, c, c, c, V.st === "roar" ? 0.3 : 0, 0.45);
    const o = V.open > 0 ? Math.min(1, V.open * 2) : 0, m = _dm;
    m.set(DVM); mT(m, 0, 0, 1.55); const k = 1.0 + o * 0.25 + V.hit * 0.5; mS(m, k, k, k);
    drawRigid(RG.dvC, m, 1.3, 0.55, 0.3, o > 0 ? 1.4 + Math.sin(clock * 10) * 0.4 : 0.25, 0.5);
    for (let i = 0; i < 3; i++) { m.set(DVM); mT(m, 0, 0, 2.2); mRZ(m, (i * TAU) / 3); mRX(m, -(0.05 + V.mouth * 0.95)); drawRigid(RG.dvJ, m, c, c, c, 0, 0.4); }
  }
  function drawDivoGlow() {
    if (!Z.divo || !DV.on || DV.dead) return;
    const V = DV, bl = 0.5 + 0.5 * Math.sin(clock * 14);
    if (V.st === "leapT") { const m = at(V.ax, heightAt(V.ax, V.az) + 0.12, V.az, clock * 3); mS(m, 3.4 + bl * 0.4, 1, 3.4 + bl * 0.4); draw(ME.ring, m, 1.2, 0.75, 0.3, 0.5 + bl * 0.4, 0, 0, 2); }
    if (V.st === "chargeT") for (let d = 2; d <= 44; d += 2) { const x = V.x + V.lx * d, z = V.z + V.lz * d; if (Math.hypot(x, z) > 23) break; const m = at(x, heightAt(x, z) + 0.12, z); mS(m, 1.4, 1, 1.4); draw(ME.disc, m, 1.2, 0.6, 0.3, 0.3 + bl * 0.3, 0, 0, 2); }
    if (V.st === "rearT") { const m = at(V.ax, heightAt(V.ax, V.az) + 0.12, V.az, -clock * 2); mS(m, 2.6, 1, 2.6); draw(ME.ring, m, 1, 0.7, 0.3, 0.3 + bl * 0.2, 0, 0, 2); }
  }
