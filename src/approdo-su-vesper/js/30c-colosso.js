  // ---------- the Colosso di Cristallo, the glass giant ----------
  // a giant of crystal and stone in the Cuore della Geode, around a light well and four prisms. Three phases:
  // the glass armour (shots bounce off and barely chip it: the light of the prisms on its body overloads it, it kneels
  // and two plates shatter); the heart (out in the open when it raises its fists to smash the ground, while the fists
  // are stuck in the ground, and while it kneels overloaded by the light); the fury (it spins throwing shards, calls the
  // glass creatures, and the crystals burst out where it smashes).
  // It is made of rigid pieces (torso, head, two arms, two legs, four plates, the heart) placed by hand every frame.
  const CO = { on: false, intro: 0, dead: false, phase: 0, st: "", t: 0, cd: 0, x: 0, y: 0, z: 0, yaw: 0, plates: [], heart: 1, heartMax: 1, open: 0, charge: 0, lightT: 0,
    hit: 0, dt: 0, cnt: 0, walk: 0, arm: 0, armR: 0, kneel: 0, rise: 0, k: 0, ax: 0, az: 0 };
  const CO_PH = ["", "la corazza di vetro", "il cuore", "la furia"], CO_PH3 = 0.45, CO_HIP = 2.6;
  // the plates, in the torso's frame: [x, y, z, turn about y, tilt about x]
  const CO_PL = [[-0.62, 1.75, 0.62, -0.25, 0], [0.62, 1.75, 0.62, 0.25, 0], [-1.5, 2.8, 0.05, -1.2, -0.9], [1.5, 2.8, 0.05, 1.2, -0.9]];
  const COM = m4(), CTM = m4(), CHM = m4(), CAM = [m4(), m4()], CLM = [m4(), m4()], CPM = [m4(), m4(), m4(), m4()], _cm = m4();
  const _cq = [0, 0, 0];
  function resetColosso() { CO.on = false; CO.intro = 0; CO.dead = false; CO.phase = 0; CO.open = 0; CO.charge = 0; CO.lightT = 0; CO.plates = []; }
  const coFast = () => (CO.phase >= 3 ? 1.3 : CO.phase === 2 ? 1.12 : 1);
  function coMat() {
    const V = CO, gy = heightAt(V.x, V.z), sw = Math.sin(V.walk) * 0.42 * (1 - V.kneel), bob = Math.abs(Math.cos(V.walk)) * 0.12 * (1 - V.kneel);
    mIdent(COM); mT(COM, V.x, gy + V.y, V.z); mRY(COM, V.yaw);
    for (let i = 0; i < 2; i++) {
      const s = i ? 1 : -1, m = CLM[i]; m.set(COM); mT(m, s * 0.8, CO_HIP - V.kneel * 0.9, 0); if (s < 0) mS(m, -1, 1, 1);
      mRX(m, (i ? sw : -sw) - V.kneel * (i ? 1.3 : 0.2)); mRZ(m, 0.05);
    }
    CTM.set(COM); mT(CTM, 0, CO_HIP - V.kneel * 1.1 + bob, 0); mRX(CTM, 0.08 + V.kneel * 0.35 - V.arm * 0.25); mRY(CTM, Math.sin(V.walk * 0.5) * 0.06 + (V.st === "spin" ? V.t * 7 : 0));
    CHM.set(CTM); mT(CHM, 0, 2.72, 0.05); mRX(CHM, -V.arm * 0.3 + (V.st === "roar" ? -0.4 : 0));
    for (let i = 0; i < 2; i++) {
      const s = i ? 1 : -1, m = CAM[i], up = Math.max(V.arm, i ? V.armR : 0);
      m.set(CTM); mT(m, s * 1.5, 2.3, -0.05); if (s < 0) mS(m, -1, 1, 1);
      mRX(m, -(i ? -sw : sw) * 0.8 - up * 2.7 + V.kneel * 0.4); mRZ(m, 0.18 + (V.st === "spin" ? 1.1 : 0) + V.arm * 0.15);
    }
    for (let j = 0; j < 4; j++) { const q = CO_PL[j], m = CPM[j]; m.set(CTM); mT(m, q[0], q[1], q[2]); mRY(m, q[3]); mRX(m, q[4]); }
  }
  const coHeart = (o) => ptM(CTM, 0, 1.55, 0.7, o);
  const coPlate = (j, o) => ptM(CPM[j], 0, 0, 0.25, o);
  function startColosso() {
    Object.assign(CO, { on: true, dead: false, phase: 1, st: "rise", t: 0, cd: 3, x: 0, z: -4, y: -7, yaw: Math.atan2(P.x, P.z + 4), open: 0, charge: 0, lightT: 0, hit: 0, dt: 0, cnt: 0, walk: 0, arm: 0, armR: 0, kneel: 0, heartMax: 480 * diff.ehp });
    CO.heart = CO.heartMax;
    CO.plates = CO_PL.map(() => ({ hp: 70 * diff.ehp, max: 70 * diff.ehp, on: true, hit: 0 }));
    SND.roar(); shake = 0.9; burst(CO.x, heightAt(CO.x, CO.z) + 0.5, CO.z, 60, 8, 1.2, 0.6, [0.8, 0.7, 1.2], 1, 9); coMat();
  }
  function coPhase(n) {
    CO.phase = n; CO.st = "roar"; CO.t = 0; CO.open = 0; CO.charge = 0; SND.roar(); shake = Math.max(shake, 0.8); addScore(500, CO.x, 6, CO.z);
    if (n === 2) say("La corazza è a pezzi! Ora il cuore: si scopre quando alza i pugni per schiacciare, mentre i pugni restano piantati e quando la luce lo mette in ginocchio.", true);
    if (n === 3) say("È furioso! Gira su sé stesso lanciando schegge e chiama le creature di vetro. Continua con la luce e col cuore!", true);
  }
  function plateBreak(j) {
    const s = CO.plates[j]; if (!s || !s.on) return; s.on = false; s.hp = 0;
    coPlate(j, _cq); burst(_cq[0], _cq[1], _cq[2], 40, 7, 1, 0.45, [0.8, 0.75, 1.2], 1, 9); SND.boom(); addScore(250, _cq[0], _cq[1] + 1, _cq[2]);
    for (let i = 0; i < 5; i++) tone(1400 + Math.random() * 1800, 0.35, "sine", 0.025, i * 0.04, 0.6);
    const left = CO.plates.filter((q) => q.on).length;
    if (!left) coPhase(2); else if (left === 2) say("Due piastre in pezzi! Ancora una volta nella luce.");
  }
  function hurtColosso(part, dmg) {
    if (CO.dead || CO.st === "rise") return;
    if (part < 4) {
      const s = CO.plates[part]; if (!s || !s.on) return; s.hp -= dmg * 0.3; s.hit = 0.12; CO.hit = 0.1; SND.clank();
      sayOnce("coChip", "I colpi la scheggiano appena: la luce dei prismi la spacca molto prima!");
      if (s.hp <= 0) plateBreak(part);
    } else {
      if (CO.open <= 0) return;
      CO.heart -= dmg; CO.hit = 0.1; SND.hit();
      if (CO.phase === 2 && CO.heart < CO.heartMax * CO_PH3) coPhase(3);
      if (CO.heart <= 0) coDie();
    }
  }
  function coDie() {
    CO.dead = true; CO.st = "die"; CO.t = 0; CO.dt = 0; CO.open = 0; SND.roar(); shake = 1.2;
    addScore(3000, CO.x, 6, CO.z); feat("colosso");
    for (const e of EN) if (e.on && !e.dead) killEnemy(e);
    say("Ce l'hai fatta! Il Colosso di Cristallo va in mille pezzi, e la geode si accende di luce.", true);
  }
  // the light of the prisms on its body (called by the beams, every frame it is lit)
  function coLight(dt) {
    if (!CO.on || CO.dead || CO.st === "rise" || CO.st === "die") return;
    CO.lightT = 0.15;
    if (CO.st === "stun" || CO.st === "roar") return;
    CO.charge = Math.min(1, CO.charge + dt / (CO.phase >= 3 ? 1.7 : 1.4));
    sayOnce("coLit", "La luce lo carica! Tienilo nel raggio ancora un po'.");
    if (CO.charge >= 1) {
      CO.st = "stun"; CO.t = 0; CO.charge = 0; CO.arm = 0; CO.armR = 0; shake = Math.max(shake, 0.6); SND.boom();
      coHeart(_cq); burst(_cq[0], _cq[1], _cq[2], 50, 8, 1, 0.5, [1.2, 1.1, 0.8], 1, 4); light(_cq[0], _cq[1], _cq[2], 14, 2, 1.8, 1.4);
      if (CO.phase === 1) { let n = 0; for (let j = 0; j < 4 && n < 2; j++) if (CO.plates[j].on) { plateBreak(j); n++; if (CO.phase !== 1) break; } }
      if (CO.phase >= 2) say(seen.coStun ? "In ginocchio! Spara al cuore!" : "La luce l'ha messo in ginocchio: il cuore è scoperto, spara!", true);
      seen.coStun = 1;
    }
  }
  function coShards(n, spread, far) {
    coHeart(_cq); SND.throw();
    for (let i = 0; i < n; i++) {
      const a = far ? fr(0, TAU) : Math.atan2(P.x - _cq[0], P.z - _cq[2]) + (i - (n - 1) / 2) * spread, dd = far ? fr(4, 13) : clamp(Math.hypot(P.x - _cq[0], P.z - _cq[2]), 5, 20) + fr(-1, 1.5);
      const s = lob(_cq[0], _cq[1] + 0.5, _cq[2], _cq[0] + Math.sin(a) * dd + (far ? 0 : P.vx * 0.4), _cq[2] + Math.cos(a) * dd + (far ? 0 : P.vz * 0.4), false); if (s) s.glass = true;
    }
  }
  function updateColosso(dt) {
    if (!Z.colosso) return;
    if (CO.intro > 0 && !CO.on) {
      if (Math.hypot(P.x, P.z) < 21 || CO.intro > 1) { CO.intro += dt; if (CO.intro > 3) startColosso(); else if (CO.intro > 1.2) { shake = Math.max(shake, 0.2); if (Math.random() < 0.6) emit(fr(-4, 4), heightAt(0, -4) + 0.3, -4 + fr(-4, 4), 0, fr(2, 5), 0, 0.8, 0.4, 0.8, 0.7, 1.2, 1, 1, 6); } }
      return;
    }
    if (!CO.on) return;
    const V = CO, fast = coFast(); V.t += dt; V.hit = Math.max(0, V.hit - dt); V.open = Math.max(0, V.open - dt); V.cd -= dt * fast; V.lightT -= dt;
    for (const s of V.plates) s.hit = Math.max(0, s.hit - dt);
    if (V.lightT <= 0 && V.st !== "stun") V.charge = Math.max(0, V.charge - dt / 6);
    const dx = P.x - V.x, dz = P.z - V.z, dist = Math.hypot(dx, dz) || 0.01, face = Math.atan2(dx, dz);
    let arm = 0, armR = 0, kneel = 0;
    const turnTo = (a, k) => { V.yaw += clamp(angDiff(V.yaw, a), -k * dt, k * dt); };
    if (V.st === "die") {
      V.dt += dt; kneel = Math.min(1, V.dt * 0.8);
      if (Math.random() < 0.5) { coHeart(_cq); burst(_cq[0] + fr(-1.5, 1.5), _cq[1] + fr(-1, 1.5), _cq[2] + fr(-1.5, 1.5), 6, 5, 0.9, 0.35, [0.8, 0.75, 1.2], 1, 9); }
      if (V.dt > 2.2) V.y = damp(V.y, -9, 0.8, dt);
      if (V.dt > 4.5 && !ending) ending = 0.01;
    } else if (V.st === "rise") {
      // the crystals of the hollow come together: it climbs out of the ground and roars
      V.y = damp(V.y, 0, 1.6, dt); arm = V.t > 2 ? 1 : 0; shake = Math.max(shake, 0.2);
      if (Math.random() < 0.6) emit(V.x + fr(-3, 3), heightAt(V.x, V.z) + 0.3, V.z + fr(-3, 3), fr(-2, 2), fr(3, 6), fr(-2, 2), 0.9, 0.4, 0.8, 0.7, 1.2, 1, 1, 9);
      if (V.t > 3.6) { V.st = "walk"; V.t = 0; V.y = 0; V.cd = 1.5; }
    } else if (V.st === "roar") {
      arm = 0.8; shake = Math.max(shake, 0.12);
      if (V.t > 1.8) {
        V.st = "walk"; V.t = 0; V.cd = 1.5;
        if (V.phase >= 2) for (let i = 0; i < (V.phase >= 3 ? 3 : 2); i++) { const a = fr(0, TAU), q = spawnEnemy(i === 2 || (V.phase === 2 && i === 1) ? "gmoth" : "gspider", Math.sin(a) * 15, Math.cos(a) * 15, null); if (q) { q.st = "chase"; q.rise = 1; } }
      }
    } else if (V.st === "walk") {
      turnTo(face, 1.6 * fast);
      if (dist > 3.5 && Math.abs(angDiff(V.yaw, face)) < 0.9) { const sp = 2.7 * fast; moveBody(V, Math.sin(V.yaw) * sp * dt, Math.cos(V.yaw) * sp * dt, 1.8); V.walk += dt * 2.6 * fast; if (Math.sin(V.walk) * Math.sin(V.walk - dt * 2.6 * fast) <= 0) { shake = Math.max(shake, 0.12); noise(0.15, 0.04, 200); } }
      if (V.cd <= 0 && !P.dead) {
        V.cnt++; V.t = 0;
        if (V.phase >= 3 && V.cnt % 3 === 0) V.st = "spin";
        else if (dist < 7.5) V.st = "slamT";
        else V.st = V.cnt % 2 ? "throwT" : "slamT";
        if (V.st === "slamT") SND.tele();
      }
    } else if (V.st === "slamT") {
      // it raises both fists over its head: the heart shows (after the armour), the ring on the ground says where they fall
      turnTo(face, 1.2); arm = Math.min(1, V.t / 0.6); if (V.phase >= 2) V.open = 0.2;
      const T = 1.25 / Math.sqrt(fast); V.ax = V.x + Math.sin(V.yaw) * 3; V.az = V.z + Math.cos(V.yaw) * 3;
      if (dist > 4 && V.t < T * 0.6) moveBody(V, Math.sin(V.yaw) * 3 * dt, Math.cos(V.yaw) * 3 * dt, 1.8);
      sayOnce("coSlam", V.phase >= 2 ? "Alza i pugni: il cuore è scoperto! Spara, poi spostati dal cerchio." : "Sta per schiacciare il terreno! Spostati dal cerchio.");
      if (V.t > T) {
        V.st = "slam"; V.t = 0; shake = Math.max(shake, 0.9); SND.boom(); burst(V.ax, heightAt(V.ax, V.az) + 0.4, V.az, 50, 8, 1, 0.5, [0.8, 0.7, 1.2], 1, 9);
        const s = SW.find((q) => !q.on); if (s) Object.assign(s, { on: true, x: V.ax, z: V.az, r: 0.5, max: V.phase >= 3 ? 9 : 7, t: 0, hit: false, dmg: 18 * diff.edmg });
        if (!P.dead && P.dodgeT <= 0 && Math.hypot(P.x - V.ax, P.z - V.az) < 2.2) hurtPlayer(24 * diff.edmg, V.ax, V.az, 10);
        if (V.phase >= 2) for (let i = 0; i < (V.phase >= 3 ? 10 : 6); i++) { const a = (i / (V.phase >= 3 ? 10 : 6)) * TAU + fr(-0.2, 0.2), r = fr(4.5, 6.5), x = V.ax + Math.sin(a) * r, z = V.az + Math.cos(a) * r; const q = rspikes.find((o) => !o.on); if (q && walkAt(x, z) > 0.5) Object.assign(q, { on: true, x, z, t: 0, hit: false }); }
      }
    } else if (V.st === "slam") {
      // the fists stay stuck in the ground for a moment: the heart is still open
      arm = Math.max(0, 1 - V.t * 6) * 0.6; kneel = 0.35; if (V.phase >= 2) V.open = 0.2;
      if (V.t > 1.7 / Math.sqrt(fast)) { V.st = "walk"; V.t = 0; V.cd = fr(2.2, 3); }
    } else if (V.st === "throwT") {
      turnTo(face, 2); armR = Math.min(1, V.t / 0.7);
      if (V.t > 0.9 / Math.sqrt(fast)) { coShards(V.phase >= 3 ? 5 : 3, 0.26, false); V.st = "walk"; V.t = 0; V.cd = fr(1.8, 2.6); sayOnce("coThrow", "Lancia schegge di vetro! Spostati di lato."); }
    } else if (V.st === "spin") {
      // the fury: it turns on itself with the arms out, shards flying all around
      V.k -= dt; if (V.k <= 0) { V.k = 0.4; coShards(3, 0, true); }
      if (dist > 3) moveBody(V, (dx / dist) * 1.5 * dt, (dz / dist) * 1.5 * dt, 1.8);
      if (!P.dead && P.dodgeT <= 0 && dist < 3.8 && V.t % 0.5 < dt) hurtPlayer(12 * diff.edmg, V.x, V.z, 9);
      sayOnce("coSpin", "Gira come una trottola! Stagli lontano e aspetta che si fermi.");
      if (V.t > 2.6) { V.st = "walk"; V.t = 0; V.cd = fr(1.5, 2.2); V.yaw = face; }
    } else if (V.st === "stun") {
      // overloaded by the light: it kneels, glowing; the heart is open (after the armour)
      kneel = 1; if (V.phase >= 2) V.open = 0.2;
      if (Math.random() < 0.4) { coHeart(_cq); emit(_cq[0], _cq[1], _cq[2], fr(-2, 2), fr(1, 3), fr(-2, 2), 0.6, 0.3, 1.2, 1.1, 0.8, 1, 1, 0); }
      if (V.t > (V.phase >= 3 ? 4 : 4.6)) { V.st = "walk"; V.t = 0; V.cd = 1.2; }
    }
    V.arm = damp(V.arm, arm, 8, dt); V.armR = damp(V.armR, armR, 8, dt); V.kneel = damp(V.kneel, kneel, 4, dt);
    coMat();
    // the body pushes the astronaut away
    if (!P.dead && V.st !== "die" && V.y > -2) { const px = P.x - V.x, pz = P.z - V.z, pd = Math.hypot(px, pz), rr2 = 2.2; if (pd < rr2 && pd > 0.001) { P.x = V.x + (px / pd) * rr2; P.z = V.z + (pz / pd) * rr2; } }
    if (!V.dead) { coHeart(_cq); light(_cq[0], _cq[1], _cq[2], V.open > 0 ? 10 : 6, 1.4 + V.charge, 0.8 + V.charge, 1.6); }
  }
  // the parts that can be hit: the plates still on, the heart while open
  function coParts(fn) {
    if (!CO.on || CO.dead || CO.st === "rise") return;
    for (let j = 0; j < 4; j++) if (CO.plates[j].on) fn(j, coPlate(j, _cq));
    if (CO.open > 0) fn(4, coHeart(_cq));
  }
  function coBolt(ox, oy, oz, b) {
    if (!CO.on || CO.dead) return false;
    let hit = false;
    coParts((i, p) => { if (!hit && segPoint(ox, oy, oz, b.x, b.y, b.z, p[0], p[1], p[2]) < (i < 4 ? 0.95 : 1.1)) { hurtColosso(i, b.dmg); burst(b.x, b.y, b.z, 6, 3, 0.3, 0.22, i < 4 ? [0.8, 0.75, 1.2] : [1.2, 0.5, 1.0]); hit = true; } });
    if (!hit) {
      ptM(CTM, 0, 1.5, 0, _cq);
      if (Math.hypot(b.x - _cq[0], b.z - _cq[2]) < 1.7 && b.y > heightAt(CO.x, CO.z) && b.y < _cq[1] + 2.5) {
        hit = true; SND.clank(); burst(b.x, b.y, b.z, 5, 3, 0.3, 0.25, [0.8, 0.8, 1.1], 1, 6);
        if (!seen.coSkin) { seen.coSkin = 1; say(CO.phase === 1 ? "Il vetro rimanda i colpi! Gira i prismi e fallo camminare dentro il raggio di luce." : "Mira al cuore, quando è scoperto!"); }
      }
    }
    return hit;
  }
  function coBlast(x, y, z, dmg) { coParts((i, p) => { if (Math.hypot(p[0] - x, p[2] - z) < grenR() + 1.6 && Math.abs(p[1] - y) < 5) hurtColosso(i, dmg * 0.7); }); }
  function coAim() {
    let bd = 1e9, ok = false;
    coParts((i, p) => { const vx = p[0] - RO[0], vy = p[1] - RO[1], vz = p[2] - RO[2], t = vx * RD[0] + vy * RD[1] + vz * RD[2]; if (t < 0) return; const qx = RO[0] + RD[0] * t - p[0], qy = RO[1] + RD[1] * t - p[1], qz = RO[2] + RD[2] * t - p[2], d = qx * qx + qy * qy + qz * qz; if (d < 3 && d < bd && (i === 4 || bd === 1e9 || CO.open <= 0)) { bd = d; ok = true; AIM.x = p[0]; AIM.y = p[1]; AIM.z = p[2]; } });
    if (ok) AIM.yaw = Math.atan2(AIM.x - P.x, AIM.z - P.z);
    return ok;
  }
  function coTouch(yaw) {
    let bd = 0.6, ok = false;
    coParts((i, p) => { if (Math.hypot(p[0] - P.x, p[2] - P.z) > 30) return; const a = Math.abs(angDiff(yaw, Math.atan2(p[0] - P.x, p[2] - P.z))) - (i === 4 ? 0.2 : 0); if (a < bd) { bd = a; ok = true; AIM.x = p[0]; AIM.y = p[1]; AIM.z = p[2]; } });
    return ok;
  }
  function drawColosso() {
    if (!Z.colosso || !CO.on || !RG.coT) return;
    const V = CO, fl = V.hit > 0 ? 0.5 : 0, die = V.dead ? Math.min(1, V.dt / 3) : 0, c = 1 + fl + V.charge * 0.5 - die * 0.3, e = V.charge * 0.9 + (V.st === "stun" ? 0.6 + Math.sin(clock * 12) * 0.2 : 0);
    if (V.y < -6) return;
    drawRigid(RG.coT, CTM, c, c, c, e, 0.6);
    drawRigid(RG.coH, CHM, c, c, c, e, 0.5);
    for (let i = 0; i < 2; i++) { drawRigid(RG.coA, CAM[i], c, c, c, e, 0.6); drawRigid(RG.coL, CLM[i], c, c, c, e * 0.5, 0.5); }
    for (let j = 0; j < 4; j++) { const s = V.plates[j]; if (!s || !s.on) continue; drawRigid(RG.coP, CPM[j], 0.85 + s.hit * 3 + V.charge * 0.4, 0.8 + V.charge * 0.3, 1.2, 0.5 + s.hit * 2 + V.charge * 1.2 + (1 - s.hp / s.max) * 0.6, 0.8); }
    const o = V.open > 0 ? 1 : 0, m = _cm; m.set(CTM); mT(m, 0, 1.55, 0.62 + o * 0.12); mRY(m, clock * 1.5); const k = 0.9 + o * 0.25 + V.hit * 0.6; mS(m, k, k, k);
    drawRigid(RG.coC, m, 1.25, 0.55, 1.1, o ? 1.6 + Math.sin(clock * 10) * 0.4 : 0.4 + V.charge, 0.6);
  }
  function drawColossoGlow() {
    if (!Z.colosso || !CO.on || CO.dead) return;
    const V = CO, bl = 0.5 + 0.5 * Math.sin(clock * 14);
    if (V.st === "slamT") { const m = at(V.ax, heightAt(V.ax, V.az) + 0.12, V.az, clock * 3); const r = 2.2 + Math.min(1, V.t) * 0.6; mS(m, r, 1, r); draw(ME.ring, m, 1.2, 0.6, 1.2, 0.5 + bl * 0.4, 0, 0, 2); }
    if (V.charge > 0.05 || V.st === "stun") { const m = at(V.x, heightAt(V.x, V.z) + 0.15, V.z, -clock * 2); const r = 2.6 + V.charge; mS(m, r, 1, r); draw(ME.ring, m, 1.3, 1.1, 0.8, 0.25 + V.charge * 0.5, 0, 0, 2); }
    if (V.open > 0) { coHeart(_cq); const m = at(_cq[0], _cq[1], _cq[2], clock * 4); mS(m, 1.2, 1.2, 1.2); draw(ME.orb, m, 1.4, 0.6, 1.2, 0.5, 2, 0, 2); }
  }
