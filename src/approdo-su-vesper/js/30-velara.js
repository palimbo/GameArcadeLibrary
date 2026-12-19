  // ---------- the Velara, queen of the winds ----------
  // a giant sky manta circling the island. Three phases: the lanterns (two at the tips of the wings, one on the tail);
  // the heart under the belly, shown when it rests after beating its wings to blow you off the island; the fury.
  const VL = { on: false, intro: 0, dead: false, phase: 0, st: "", t: 0, cd: 0, x: 0, y: -20, z: 0, yaw: 0, ang: 0, bank: 0, pitch: 0, lan: [], heart: 1, heartMax: 1, open: 0, fa: 0, flapK: 0.35, flapF: 2.2,
    hit: 0, dt: 0, cnt: 0, lx: 0, lz: 1, k: 0, sx: 0, sz: 0 };
  const VS = 0.85, VR = 29, VL_PH = ["", "le lanterne", "il cuore", "la furia"], VL_PH3 = 0.45, VL_LAN = [[1, 8.6, 0.75, -5.9], [-1, 8.6, 0.75, -5.9], [0, 0, 1.4, -9.6]];
  const VHM = m4(), VWM = [m4(), m4()], _vm = m4(), _vq = [0, 0, 0];
  const FE = []; for (let i = 0; i < 12; i++) FE.push({ on: false, x: 0, z: 0, y: 0, t: 0 });
  function resetVelara() { VL.on = false; VL.intro = 0; VL.dead = false; VL.phase = 0; VL.open = 0; for (const f of FE) f.on = false; }
  function ptM(m, lx, ly, lz, o) { o[0] = m[0] * lx + m[4] * ly + m[8] * lz + m[12]; o[1] = m[1] * lx + m[5] * ly + m[9] * lz + m[13]; o[2] = m[2] * lx + m[6] * ly + m[10] * lz + m[14]; return o; }
  function vlMat() {
    mIdent(VHM); mT(VHM, VL.x, VL.y, VL.z); mRY(VHM, VL.yaw); mRZ(VHM, VL.bank); mRX(VHM, VL.pitch); mS(VHM, VS, VS, VS);
    const f = Math.sin(VL.fa) * VL.flapK;
    for (let i = 0; i < 2; i++) { const sd = i === 0 ? 1 : -1, w = VWM[i]; w.set(VHM); mT(w, 2.1 * sd, 0.15, 0.3); mRZ(w, (f + 0.05) * sd); if (sd < 0) mS(w, -1, 1, 1); }
  }
  function vlLan(i, o) { const L = VL_LAN[i]; return L[0] === 0 ? ptM(VHM, L[1], L[2], L[3], o) : ptM(VWM[i], L[1], L[2], L[3], o); }
  const vlHeart = (o) => ptM(VHM, 0, -1.15 - VL.open * 0.6, 0.4, o);
  function startVelara() {
    const a = Math.atan2(-P.x, -P.z);
    Object.assign(VL, { on: true, dead: false, phase: 1, st: "rise", t: 0, cd: 3, ang: a, x: Math.sin(a) * VR, y: -22, z: Math.cos(a) * VR, open: 0, hit: 0, dt: 0, cnt: 0, heartMax: 520 * diff.ehp, fa: 0, flapK: 0.5, flapF: 3, bank: 0, pitch: -0.4 });
    VL.heart = VL.heartMax; VL.yaw = a + Math.PI / 2;
    VL.lan = VL_LAN.map(() => ({ hp: 120 * diff.ehp, max: 120 * diff.ehp, on: true, hit: 0 }));
    SND.roar(); shake = 0.8; vlMat();
  }
  const vlFast = () => (VL.phase >= 3 ? 1.35 : VL.phase === 2 ? 1.12 : 1);
  function vlPhase(n) {
    VL.phase = n; VL.st = "roar"; VL.t = 0; VL.open = 0; SND.roar(); shake = Math.max(shake, 0.8); addScore(500, VL.x, VL.y + 3, VL.z);
    if (n === 2) say("Lanterne spente! Ora sbatte le ali per buttarti giù dall'isola: riparati dietro un pilastro. Quando si ferma stanca, il cuore sotto la pancia resta scoperto: sparagli!", true);
    if (n === 3) say("È furiosa! Chiama le razze e soffia più forte: tieniti lontano dal bordo.", true);
  }
  function hurtVelara(part, dmg) {
    if (VL.dead || VL.st === "rise") return;
    if (part < 3) {
      const s = VL.lan[part]; if (!s.on) return; s.hp -= dmg; s.hit = 0.12; VL.hit = 0.1; SND.hit();
      if (s.hp <= 0) {
        s.on = false; vlLan(part, _vq); burst(_vq[0], _vq[1], _vq[2], 40, 7, 1, 0.6, [0.6, 1, 1.2], 1, 2); SND.boom(); addScore(300, _vq[0], _vq[1] + 1, _vq[2]);
        const left = VL.lan.filter((q) => q.on).length;
        if (!left) vlPhase(2); else say(left === 1 ? "Ne manca una!" : "Una lanterna è spenta!");
      }
    } else {
      if (VL.open <= 0) return;
      VL.heart -= dmg; VL.hit = 0.1; SND.hit();
      if (VL.phase === 2 && VL.heart < VL.heartMax * VL_PH3) vlPhase(3);
      if (VL.heart <= 0) vlDie();
    }
  }
  function vlDie() {
    VL.dead = true; VL.st = "die"; VL.t = 0; VL.dt = 0; VL.open = 0; SND.roar(); shake = 1.2;
    addScore(3000, VL.x, VL.y + 3, VL.z); feat("velara");
    for (const e of EN) if (e.on && !e.dead) killEnemy(e);
    for (const f of FE) f.on = false;
    say("Ce l'hai fatta! La Velàra precipita fra le nuvole, e il vento si placa!", true);
  }
  // a rain of crystal feathers: rings on the ground, then the feathers fall
  function vlFeathers(n) {
    for (let i = 0; i < n; i++) {
      const f = FE.find((q) => !q.on); if (!f) return;
      for (let k = 0; k < 10; k++) { const a = fr(0, TAU), r = i === 0 ? fr(0, 1.5) : fr(2, 7.5), x = P.x + P.vx * 0.5 + Math.cos(a) * r, z = P.z + P.vz * 0.5 + Math.sin(a) * r; if (walkAt(x, z) > 1.2) { Object.assign(f, { on: true, x, z, y: heightAt(x, z), t: -i * 0.12 }); break; } }
    }
    SND.tele();
  }
  function updateVelara(dt) {
    if (!Z.velara) return;
    for (const f of FE) {
      if (!f.on) continue; f.t += dt;
      if (f.t > 1.3) { f.on = false; burst(f.x, f.y + 0.3, f.z, 16, 4, 0.5, 0.3, [0.6, 0.95, 1.2], 1, 4); light(f.x, f.y + 1, f.z, 5, 0.6, 1, 1.4); noise(0.15, 0.04, 2200); if (!P.dead && P.dodgeT <= 0 && Math.hypot(P.x - f.x, P.z - f.z) < 1.5) hurtPlayer(12 * diff.edmg, f.x, f.z, 3); }
    }
    if (VL.intro > 0 && !VL.on) { VL.intro += dt; if (VL.intro > 4) startVelara(); else if (VL.intro > 1.8) shake = Math.max(shake, 0.15); }
    if (!VL.on) return;
    const V = VL, fast = vlFast(); V.t += dt; V.hit = Math.max(0, V.hit - dt); V.open = Math.max(0, V.open - dt); V.cd -= dt * fast;
    for (const s of V.lan) s.hit = Math.max(0, s.hit - dt);
    let tx = Math.sin(V.ang) * VR, tz = Math.cos(V.ang) * VR, ty = 7.5 + Math.sin(V.t * 0.8) * 0.8, follow = 1.6, wantYaw = null, flapK = 0.35, flapF = 2.2, bank = 0.25, pitch = 0;
    if (V.st === "die") {
      V.dt += dt; V.ang += dt * 0.8; tx = Math.sin(V.ang) * (VR + V.dt * 3); tz = Math.cos(V.ang) * (VR + V.dt * 3); ty = 9 - V.dt * V.dt * 2.5; follow = 3; flapK = 0.1; bank = 0.9; pitch = -0.5;
      if (Math.random() < 0.4) burst(V.x, V.y, V.z, 6, 3, 0.8, 0.5, [0.6, 0.95, 1.2], 1, 0);
      if (V.dt > 4.5 && !ending) ending = 0.01;
    } else if (V.st === "rise") { ty = 9; follow = 1.2; flapK = 0.6; flapF = 3.5; pitch = -0.4 * (1 - Math.min(1, V.t / 2.5)); V.ang += dt * 0.25; if (V.t > 2.8) { V.st = "circle"; V.t = 0; } }
    else if (V.st === "roar") { flapK = 0.55; flapF = 4; V.ang += dt * 0.2; shake = Math.max(shake, 0.12); if (V.t > 1.8) { V.st = "circle"; V.t = 0; V.cd = 1.2; if (V.phase >= 2) for (let i = 0; i < (V.phase >= 3 ? 3 : 1); i++) { const a = fr(0, TAU), q = spawnEnemy("ray", Math.sin(a) * 14, Math.cos(a) * 14, null); if (q) { q.y = 6; q.st = "chase"; } } } }
    else if (V.st === "circle") {
      V.ang += dt * 0.3 * fast;
      if (V.cd <= 0 && !P.dead) {
        V.cnt++; V.t = 0; V.k = 0;
        if (V.phase >= 2 && V.cnt % 3 === 1) { V.st = "toEdge"; V.sx = P.x; V.sz = P.z; }
        else if (V.cnt % 2 === 0) { V.st = "diveT"; const a = Math.atan2(P.x - V.x, P.z - V.z); V.lx = Math.sin(a); V.lz = Math.cos(a); V.sx = P.x; V.sz = P.z; SND.tele(); }
        else { V.st = "feathers"; }
      }
    } else if (V.st === "feathers") {
      V.ang += dt * 0.25; flapK = 0.5; flapF = 3.2;
      if (V.t > 0.3 && V.k === 0) { V.k = 1; vlFeathers(V.phase >= 3 ? 7 : V.phase === 2 ? 6 : 5); sayOnce("vlFeath", "Piume di cristallo! Dove si accende un cerchio a terra sta per cadere una piuma: spostati."); }
      if (V.t > 1.8) { V.st = "circle"; V.t = 0; V.cd = fr(2, 3); }
    } else if (V.st === "diveT") {
      // it lines up with you, a line of light marks the way, then it swoops low across the island
      const d0 = 30; tx = V.sx - V.lx * d0; tz = V.sz - V.lz * d0; ty = 8; follow = 2.5; wantYaw = Math.atan2(V.lx, V.lz); flapK = 0.5; flapF = 3;
      sayOnce("vlDive", "Si prepara a scendere in picchiata: la striscia di luce a terra è la sua strada. Toglitici!");
      if (V.t > 1.6 / Math.sqrt(fast)) { V.st = "dive"; V.t = 0; V.k = 0; V.x = tx; V.z = tz; SND.dodge(); }
    } else if (V.st === "dive") {
      const L = 60, k = Math.min(1, V.t / (2.1 / fast)), d = -30 + L * k; tx = V.sx + V.lx * d; tz = V.sz + V.lz * d; ty = 2.6 + Math.abs(d) * 0.18; follow = 0; wantYaw = Math.atan2(V.lx, V.lz); flapK = 0.15; flapF = 1.5; bank = 0; pitch = d < 0 ? 0.15 : -0.2;
      V.x = tx; V.y = ty; V.z = tz;
      if (!V.k && !P.dead && P.dodgeT <= 0) { const px = P.x - V.x, pz = P.z - V.z, lat = Math.abs(px * V.lz - pz * V.lx), al = Math.abs(px * V.lx + pz * V.lz); if (lat < 5 && al < 3 && V.y - P.y < 4) { V.k = 1; hurtPlayer(18 * diff.edmg, V.x - V.lz * Math.sign(px * V.lz - pz * V.lx) * 3, V.z + V.lx * Math.sign(px * V.lz - pz * V.lx) * 3, 10); } }
      if (Math.random() < 0.8) emit(V.x + fr(-6, 6), V.y + fr(-1, 1), V.z + fr(-6, 6), -V.lx * 8, 0, -V.lz * 8, 0.5, 0.2, 0.9, 0.95, 1, 0.5, 1, 0);
      if (k >= 1) { V.st = V.phase >= 3 ? "tired" : "circle"; V.t = 0; V.cd = fr(1.6, 2.4); V.ang = Math.atan2(V.x, V.z); if (V.phase >= 3) V.open = 2.4; }
    } else if (V.st === "toEdge") {
      // flies to the edge of the island opposite the astronaut and hovers there, beating its wings
      const a = Math.atan2(V.sx, V.sz) + Math.PI; tx = Math.sin(a) * 27; tz = Math.cos(a) * 27; ty = 5; follow = 2; wantYaw = Math.atan2(-tx, -tz); flapK = 0.45; flapF = 3;
      if (Math.hypot(V.x - tx, V.z - tz) < 2 || V.t > 4) { V.st = "gust"; V.t = 0; SND.roar(); }
    } else if (V.st === "gust") {
      tx = V.x; tz = V.z; ty = 5; follow = 0.5; wantYaw = Math.atan2(-V.x, -V.z); flapK = 0.75; flapF = 6.5; pitch = -0.15;
      const dx = P.x - V.x, dz = P.z - V.z, d = Math.hypot(dx, dz) || 1, ux = dx / d, uz = dz / d;
      sayOnce("vlGust", "Sbatte le ali: il vento ti spinge verso il bordo! Mettiti dietro un pilastro di pietra.");
      if (V.t > 0.5 && V.t < 3.8) {
        for (let i = 0; i < 4; i++) emit(V.x + fr(-8, 8), V.y + fr(-2, 2), V.z + fr(-8, 8), ux * fr(16, 24), fr(-1, 1), uz * fr(16, 24), 1.2, 0.12, 1, 1, 1, 0.5, 1, 0);
        if (!P.dead && !sheltered(P.x, P.z, ux, uz)) moveBody(P, ux * (V.phase >= 3 ? 5.6 : 4.8) * dt, uz * (V.phase >= 3 ? 5.6 : 4.8) * dt, 0.45);
      }
      if (V.t > 3.8) { V.st = "tired"; V.t = 0; V.open = V.phase >= 3 ? 4.5 : 4; sayOnce("vlOpen", "È stanca: il cuore sotto la pancia è scoperto. Spara!"); }
    } else if (V.st === "tired") {
      tx = V.x; tz = V.z; ty = 3.2 + Math.sin(V.t * 2) * 0.3; follow = 1; flapK = 0.2; flapF = 1.4; pitch = 0.12; bank = 0;
      if (V.open <= 0) { V.st = "circle"; V.t = 0; V.cd = fr(1.5, 2.2); V.ang = Math.atan2(V.x, V.z); }
    }
    // moving along: following the point on its path, turning towards where it goes
    if (follow > 0) { const k = 1 - Math.exp(-follow * dt); V.x += (tx - V.x) * k; V.z += (tz - V.z) * k; }
    V.y = damp(V.y, ty, V.st === "rise" ? 0.9 : 1.6, dt);
    const head = wantYaw !== null ? wantYaw : V.st === "circle" || V.st === "feathers" || V.st === "rise" || V.st === "roar" || V.st === "die" ? V.ang + Math.PI / 2 : V.yaw;
    V.yaw += clamp(angDiff(V.yaw, head), -2 * dt, 2 * dt);
    V.bank = damp(V.bank, wantYaw !== null ? 0 : bank, 2, dt); V.pitch = damp(V.pitch, pitch, 2, dt);
    V.flapK = damp(V.flapK, flapK, 3, dt); V.flapF = damp(V.flapF, flapF, 3, dt); V.fa += dt * V.flapF;
    vlMat();
    for (let i = 0; i < 3; i++) if (V.lan[i] && V.lan[i].on && !V.dead) { vlLan(i, _vq); light(_vq[0], _vq[1], _vq[2], 6, 0.5, 1.2, 1.5); }
    if (V.open > 0) { vlHeart(_vq); light(_vq[0], _vq[1], _vq[2], 8, 1.6, 1.2, 0.5); }
  }
  function vlParts(fn) {
    if (!VL.on || VL.dead || VL.st === "rise") return;
    for (let i = 0; i < 3; i++) if (VL.lan[i].on) fn(i, vlLan(i, _vq));
    if (VL.open > 0) fn(3, vlHeart(_vq));
  }
  function vlBolt(ox, oy, oz, b) {
    if (!VL.on || VL.dead) return false;
    let hit = false;
    vlParts((i, p) => { if (!hit && segPoint(ox, oy, oz, b.x, b.y, b.z, p[0], p[1], p[2]) < (i < 3 ? 1.3 : 1.5)) { hurtVelara(i, b.dmg); burst(b.x, b.y, b.z, 5, 3, 0.3, 0.25, i < 3 ? [0.6, 1, 1.2] : [1.2, 0.9, 0.4]); hit = true; } });
    if (!hit && Math.hypot(b.x - VL.x, b.z - VL.z) < 3.2 && Math.abs(b.y - VL.y) < 1.6) {
      hit = true; SND.clank(); burst(b.x, b.y, b.z, 5, 3, 0.3, 0.25, [0.5, 0.6, 0.9], 0, 6);
      if (!seen.vlSkin) { seen.vlSkin = 1; say(VL.phase === 1 ? "La pelle è troppo dura! Mira alle lanterne luminose: in punta alle ali e sulla coda." : "Mira al cuore sotto la pancia, quando si ferma stanca!"); }
    }
    return hit;
  }
  function vlBlast(x, y, z, dmg) { vlParts((i, p) => { if (Math.hypot(p[0] - x, p[2] - z) < grenR() + 1.6 && Math.abs(p[1] - y) < 5) hurtVelara(i, dmg * 0.7); }); }
  function vlAim() {
    let bd = 1e9, ok = false;
    vlParts((i, p) => { const vx = p[0] - RO[0], vy = p[1] - RO[1], vz = p[2] - RO[2], t = vx * RD[0] + vy * RD[1] + vz * RD[2]; if (t < 0) return; const qx = RO[0] + RD[0] * t - p[0], qy = RO[1] + RD[1] * t - p[1], qz = RO[2] + RD[2] * t - p[2], d = qx * qx + qy * qy + qz * qz; if (d < 3 && d < bd) { bd = d; ok = true; AIM.x = p[0]; AIM.y = p[1]; AIM.z = p[2]; } });
    if (ok) AIM.yaw = Math.atan2(AIM.x - P.x, AIM.z - P.z);
    return ok;
  }
  function vlTouch(yaw) {
    let bd = 0.6, ok = false;
    vlParts((i, p) => { if (Math.hypot(p[0] - P.x, p[2] - P.z) > 34) return; const a = Math.abs(angDiff(yaw, Math.atan2(p[0] - P.x, p[2] - P.z))); if (a < bd) { bd = a; ok = true; AIM.x = p[0]; AIM.y = p[1]; AIM.z = p[2]; } });
    return ok;
  }
  function drawVelara() {
    if (!Z.velara || !VL.on || !RG.velB || VL.y < -30) return;
    const V = VL, fl = V.hit > 0 ? 0.5 : 0;
    drawRigid(RG.velB, VHM, 1 + fl, 1 + fl, 1 + fl, V.st === "roar" ? 0.3 : 0, 0.5);
    for (let i = 0; i < 2; i++) drawRigid(RG.velW, VWM[i], 1 + fl, 1 + fl, 1 + fl, 0, 0.4);
    for (let i = 0; i < 3; i++) {
      const s = V.lan[i]; if (!s || !s.on) continue; vlLan(i, _vq); const k = 1.1 * (1 + s.hit * 2) + Math.sin(clock * 4 + i) * 0.06;
      const m = _vm; mIdent(m); mT(m, _vq[0], _vq[1], _vq[2]); mRY(m, V.yaw); mS(m, k, k, k); drawRigid(RG.velL, m, 0.55 + s.hit * 3, 1.05, 1.25, 1 + Math.sin(clock * 4 + i) * 0.3 + s.hit * 2, 0.3);
    }
    const o = V.open > 0 ? Math.min(1, V.open * 2) : 0; vlHeart(_vq);
    const m = _vm; mIdent(m); mT(m, _vq[0], _vq[1], _vq[2]); mRY(m, V.yaw + clock * 0.6); const k = 1.0 + o * 0.25 + V.hit * 0.5; mS(m, k, k, k);
    drawRigid(RG.velC, m, 1.2, 0.9, 0.45, o > 0 ? 1.4 + Math.sin(clock * 10) * 0.4 : 0.15, 0.5);
  }
  function drawVelaraGlow() {
    if (!Z.velara) return;
    for (const f of FE) {
      if (!f.on || f.t < 0) continue; const k = f.t / 1.3, m = at(f.x, f.y + 0.1, f.z, clock * 2); mS(m, 1.6 - k * 0.4, 1, 1.6 - k * 0.4); draw(ME.ring, m, 0.5, 0.9, 1.2, 0.4 + k * 0.6, 0, 0, 2);
      if (k > 0.7) { const q = at(f.x, f.y + (1 - k) / 0.3 * 12, f.z, f.x, 1.3); draw(ME.cry, q, 0.6, 1, 1.3, 1, 1.4); }
    }
    if (VL.on && !VL.dead && VL.st === "diveT") {
      const bl = 0.5 + 0.5 * Math.sin(clock * 18);
      for (let d = -24; d <= 24; d += 2) { const x = VL.sx + VL.lx * d, z = VL.sz + VL.lz * d; if (walkAt(x, z) < 0.5) continue; const m = at(x, heightAt(x, z) + 0.12, z); mS(m, 1.3, 1, 1.3); draw(ME.disc, m, 0.4, 0.8, 1.1, 0.3 + bl * 0.3, 0, 0, 2); }
    }
  }

