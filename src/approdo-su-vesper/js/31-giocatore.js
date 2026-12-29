  // =====================================================================
  // 13. The player
  // =====================================================================
  function hurtPlayer(d, fx, fz, kb = 5) {
    if (P.dead || P.inv > 0 || state !== "play") return;
    zoneHurt = true; d *= 1 - qB("arm");
    if (P.sh > 0) { const a = Math.min(P.sh, d); P.sh -= a; d -= a; }
    P.shT = 4.5;
    P.hp -= d; P.hurtT = 0.35; P.inv = 0.45; flashT = 0.35; shake = Math.max(shake, 0.35);
    const dx = P.x - fx, dz = P.z - fz, l = Math.hypot(dx, dz) || 1; P.vx += (dx / l) * kb; P.vz += (dz / l) * kb;
    SND.hurt();
    if (P.hp <= 0) { P.hp = 0; P.dead = true; P.deadT = 0; if (!ARN.on) lives--; SND.die(); deathMsg = 0; say(ARN.on ? "Segni vitali a zero! Le eco hanno vinto questa volta." : lives > 0 ? "Segni vitali a zero! Ti riporto all'ultimo faro." : "Segnale perso…", true); }
    else if (P.hp < maxHp() * 0.3) sayOnce("low" + ZI, "Sei messo male! I globi verdi dei nemici ti curano, e anche i fari.");
  }
  function afterDeath() {
    if (ARN.on) { arenaOver(); return; } // in the arena a fall ends the run, without losing a reserve
    if (lives <= 0) { gameOver(false); return; }
    const b = beacons[lastBeacon];
    const sx = b ? b.x - 1.5 : Z.start[0], sz = b ? b.z + 2 : Z.start[1];
    Object.assign(P, { x: sx, z: sz, y: heightAt(sx, sz), vx: 0, vz: 0, vy: 0, hp: maxHp(), sh: shMax(), heat: 0, over: false, dead: false, deadT: 0, airT: 0, airW: 0, landT: 9, dodgeA: 9, inv: 2, gren: Math.max(P.gren, Math.min(grenMax(), 2)) });
    cam.snap = true; FLY.on = false; SAFE.x = sx; SAFE.z = sz; SAFE.y = P.y;
    // the enemies near the beacon go back home
    for (const e of EN) if (e.on && !e.dead && e.type !== "nest" && Math.hypot(e.x - sx, e.z - sz) < 14) { e.x = e.hx; e.z = e.hz; e.st = "chase"; e.cd = 3; if (Math.hypot(e.x - sx, e.z - sz) < 14) { e.on = false; enemyGone(e); } }
    if (boss.on && !boss.dead && Math.hypot(boss.x - sx, boss.z - sz) < 12) { boss.x = 0; boss.z = -10; }
  }
  const FWD = { x: 0, z: 1 };
  function updatePlayer(dt) {
    const p = P;
    if (p.dead) { if (ROV.on) leaveRover(); p.deadT += dt; p.vx = damp(p.vx, 0, 4, dt); p.vz = damp(p.vz, 0, 4, dt); if (p.deadT > 2.6) afterDeath(); return; }
    if (FLY.on) { skyFly(p, dt); return; } // carried by a wind current on Zefira
    if (ROV.on) { driveRover(p, dt); return; }
    p.inv = Math.max(0, p.inv - dt); p.hurtT -= dt; p.fireT -= dt; p.dodgeCd -= dt; p.recoil = damp(p.recoil, 0, 14, dt);
    p.heat = Math.max(0, p.heat - dt * (p.over ? 0.5 : 0.4));
    if (p.over && p.heat < 0.2) { p.over = false; }
    p.shT -= dt; if (shMax() > 0 && p.shT <= 0) p.sh = Math.min(shMax(), p.sh + 16 * dt);
    if (p.shT <= 0 && qB("regen") && p.hp < maxHp()) p.hp = Math.min(maxHp(), p.hp + qB("regen") * dt); // the heart of Ialina
    // movement relative to the camera
    let mx = IN.mx, mz = IN.mz; const ml = Math.hypot(mx, mz); if (ml > 1) { mx /= ml; mz /= ml; }
    const cs = Math.sin(cam.yaw), cc = Math.cos(cam.yaw);
    const wx = cs * mz - cc * mx, wz = cc * mz + cs * mx;
    if (p.dodgeT > 0) {
      p.dodgeT -= dt; p.vx = p.dx * 15; p.vz = p.dz * 15;
      emit(p.x - Math.sin(p.yaw) * 0.4, p.y + 1.1, p.z - Math.cos(p.yaw) * 0.4, fr(-1, 1), fr(-2, 0), fr(-1, 1), 0.35, 0.35, 0.5, 0.9, 1, 1, 1, 0);
    } else {
      const wet = Z.sea ? SEA.lv - p.y : 0, wade = wet > 0.15 ? clamp(1 - (wet - 0.15) * 0.6, 0.45, 1) : 1;
      const sp = 6.6 * (IN.fire ? 0.85 : 1) * (p.charging ? 0.7 : 1) * wade * sandSlow(p);
      p.vx = damp(p.vx, wx * sp, 12, dt); p.vz = damp(p.vz, wz * sp, 12, dt);
    }
    moveBody(p, p.vx * dt, p.vz * dt, 0.45);
    const gy = Math.max(heightAt(p.x, p.z), deckAt(p.x, p.z, p.y));
    p.vy -= 22 * dt; p.y += p.vy * dt;
    if (p.y <= gy) { if (!p.grounded && (p.vy < -4 || p.airT > 0.35)) { SND.land(); p.landT = 0; } p.y = gy; p.vy = 0; p.grounded = true; } else if (p.y - gy > 0.15) p.grounded = false; else { p.y = gy; p.vy = 0; p.grounded = true; }
    p.spd = Math.hypot(p.vx, p.vz);
    // timers for the animations: time in the air, since landing, since the dodge began
    p.airT = p.grounded ? 0 : p.airT + dt; p.airW = damp(p.airW, p.grounded ? 0 : 1, p.grounded ? 16 : 10, dt);
    p.landT += dt; p.dodgeA += dt;
    const prevW = p.walk; p.walk += p.spd * dt * 1.55;
    if (Z.sea && p.grounded && SEA.lv - p.y > 0.05) {
      // wading: splashes, and in deep water the cold current hurts
      const wet = SEA.lv - p.y;
      if (p.spd > 1 && Math.random() < 0.5) emit(p.x + fr(-0.3, 0.3), SEA.lv + 0.05, p.z + fr(-0.3, 0.3), fr(-1, 1), fr(1, 2.5), fr(-1, 1), 0.5, 0.25, 0.85, 1, 1, 0.7, 0, 9);
      if (wet > 0.4) { if (Z.swamp) sayOnce("wadeMud", "Sei nel fango: ti muovi piano, e dove è profondo ti tira giù. Resta sulle isole e sui banchi."); else sayOnce("wade", "Sei nell'acqua alta: ti muovi piano. Torna all'asciutto o aspetta la bassa marea."); }
      if (wet > 1.0) { hurtPlayerDot(7 * diff.edmg * dt); sayOnce("deep", "L'acqua è troppo profonda: la corrente gelida ti fa male! Esci!"); }
    }
    if (p.grounded && p.spd > 1 && Math.floor(prevW / Math.PI) !== Math.floor(p.walk / Math.PI)) { SND.step(); if (!(Z.sea && SEA.lv > p.y)) { footprint(p, Math.floor(p.walk / Math.PI) % 2 ? 1 : -1); if (Math.random() < 0.7) emit(p.x, p.y + 0.1, p.z, fr(-0.6, 0.6), fr(0.3, 1), fr(-0.6, 0.6), 0.8, 0.45, PAL.dust[0] * 0.8, PAL.dust[1] * 0.8, PAL.dust[2] * 0.8, 0.5, 0, -0.3); } }
    // facing: towards the aim, else along the movement
    let want = p.yaw;
    if (AIM.on) want = AIM.yaw; else if (p.spd > 0.6) want = Math.atan2(p.vx, p.vz);
    p.yaw += clamp(angDiff(p.yaw, want), -13 * dt, 13 * dt);
    // dodge (a short jet-pack hop)
    if (IN.dodge && p.dodgeCd <= 0 && p.grounded) {
      let dx = wx, dz = wz; const l = Math.hypot(dx, dz); if (l < 0.2) { dx = Math.sin(p.yaw); dz = Math.cos(p.yaw); } else { dx /= l; dz /= l; }
      p.dx = dx; p.dz = dz; p.dodgeT = 0.24; p.dodgeA = 0; p.inv = Math.max(p.inv, 0.42); p.dodgeCd = 0.7 * (1 - qB("dodge")); p.vy = 6; p.grounded = false; SND.dodge();
      burst(p.x, p.y + 0.2, p.z, 10, 2, 0.5, 0.5, PAL.dust, 0, 1);
    }
    IN.dodge = false;
    // fire
    updateMining(dt); updatePlacing(); updateBase(dt); updateTasks(dt); updateEvents(dt); updateAnimals(dt);
    if (IN.fire && AIM.on && p.fireT <= 0 && !mining && !placing) {
      if (p.over) { if (!seen.overT || clock - seen.overT > 2.5) { seen.overT = clock; SND.over(); } }
      else fireBolt();
    }
    // grenade: hold to charge, release to throw
    if (IN.gren && p.gren > 0) { p.charging = true; p.charge = Math.min(1, p.charge + dt * 1.1); }
    else if (p.charging) { throwGrenade(); p.charging = false; p.charge = 0; }
    else if (IN.gren && p.gren <= 0 && !seen.noGren) { seen.noGren = 1; say("Granate finite. Le ricarichi al faro, e ogni tanto le lasciano i nemici grossi."); }
    if (IN.act) { interact(); IN.act = false; }
    // the zone's pickups and puddles
    for (const u of PU) if (u.on && Math.hypot(u.x - p.x, u.z - p.z) < u.r && p.y - gy < 0.3) hurtPlayerDot(8 * diff.edmg * dt);
  }
  function hurtPlayerDot(d) { if (P.inv > 0 || P.dead) return; zoneHurt = true; if (P.sh > 0) { const a = Math.min(P.sh, d); P.sh -= a; d -= a; } P.shT = 4.5; P.hp -= d; flashT = Math.max(flashT, 0.1); if (P.hp <= 0) hurtPlayer(1, P.x, P.z); }
  const MZ = [0, 0, 0];
  function muzzle(o) { const s = Math.sin(P.yaw), c = Math.cos(P.yaw); o[0] = P.x + s * 0.95 - c * 0.25; o[1] = P.y + 1.28; o[2] = P.z + c * 0.95 + s * 0.25; return o; }
  function fireBolt() {
    const b = BO.find((q) => !q.on); if (!b) return;
    muzzle(MZ);
    let dx = AIM.x - MZ[0], dy = AIM.y - MZ[1], dz = AIM.z - MZ[2]; const hd = Math.hypot(dx, dz);
    if (hd < 2) { dx = Math.sin(P.yaw); dz = Math.cos(P.yaw); dy = 0; }
    const l = Math.hypot(dx, dy, dz); dx /= l; dy /= l; dz /= l;
    const sp = 0.025; dx += fr(-sp, sp); dz += fr(-sp, sp);
    Object.assign(b, { on: true, x: MZ[0], y: MZ[1], z: MZ[2], dx, dy, dz, life: 0.85, dmg: boltDmg() });
    P.fireT = fireInt(); P.heat += heatPer(); P.recoil = 1; P.lastFire = clock;
    if (P.heat >= 1) { P.heat = 1; P.over = true; SND.over(); sayOnce("over", "Blaster surriscaldato! Aspetta un attimo che si raffreddi."); }
    SND.shot();
    light(MZ[0], MZ[1], MZ[2], 5, 0.6, 1.6, 1.8);
    for (let i = 0; i < 3; i++) emit(MZ[0], MZ[1], MZ[2], dx * 4 + fr(-1, 1), dy * 4 + fr(-1, 1), dz * 4 + fr(-1, 1), 0.12, 0.35, 0.6, 1, 1, 1, 1, 0);
  }
  function throwGrenade() {
    const g = GR.find((q) => !q.on); if (!g || P.gren <= 0) return;
    P.gren--; SND.throw();
    muzzle(MZ);
    const d = 5 + 12 * P.charge, yaw = AIM.on ? AIM.yaw : P.yaw, tx = P.x + Math.sin(yaw) * d, tz = P.z + Math.cos(yaw) * d, T = 0.5 + 0.35 * P.charge;
    const ty = heightAt(tx, tz);
    Object.assign(g, { on: true, x: MZ[0], y: MZ[1], z: MZ[2], vx: (tx - MZ[0]) / T, vz: (tz - MZ[2]) / T, vy: (ty - MZ[1] + 0.5 * 20 * T * T) / T, t: 0 });
  }
  function grenadeTarget(o) { const d = 5 + 12 * P.charge, yaw = AIM.on ? AIM.yaw : P.yaw; o[0] = P.x + Math.sin(yaw) * d; o[2] = P.z + Math.cos(yaw) * d; o[1] = heightAt(o[0], o[2]); return o; }
  // marks on the ground: footprints and scorch marks, fading by themselves
  const MK = []; for (let i = 0; i < 48; i++) MK.push({ on: false, x: 0, z: 0, yaw: 0, r: 0, l: 0, t: 0, life: 1, k: 0 });
  let mkI = 0;
  function mark(x, z, yaw, r, l, life, k) {
    if (Z.cave && k < 0.5) return; // no prints on the hard ice
    const m = MK[mkI]; mkI = (mkI + 1) % MK.length; m.on = true; m.x = x; m.z = z; m.yaw = yaw; m.r = r; m.l = l; m.t = 0; m.life = life; m.k = k;
  }
  function footprint(p, side) { const c = Math.cos(p.yaw), s = Math.sin(p.yaw); mark(p.x + c * 0.13 * side, p.z - s * 0.13 * side, p.yaw, 0.11, 0.17, 9, 0.22); }
  function explode(x, y, z) {
    const R2 = grenR(), dmg = 70 * (1 + 0.2 * up.gren) * (1 + 0.15 * up.dmg);
    mark(x, z, Math.random() * TAU, R2 * 0.45, R2 * 0.45, 14, 0.7);
    burst(x, y + 0.5, z, 36, 8, 0.7, 0.7, [1, 0.6, 0.25], 1, 4); burst(x, y + 0.5, z, 20, 4, 1.4, 1.2, [0.3, 0.25, 0.3], 0, -1); burst(x, y + 0.2, z, 14, 6, 0.9, 0.3, [1, 0.9, 0.6], 1, 14);
    light(x, y + 1, z, 12, 4, 2.4, 1); SND.boom(); shake = Math.max(shake, 0.5);
    for (const e of EN) {
      if (!e.on || e.dead || hidden(e)) continue; const d = Math.hypot(e.x - x, e.z - z); if (d > R2 + e.T.r) continue;
      const k = 1 - Math.max(0, d - e.T.r) / R2, ux = (e.x - x) / (d || 1), uz = (e.z - z) / (d || 1);
      hurtEnemy(e, dmg * (0.4 + 0.6 * k), ux * 2, uz * 2, null); if (e.type === "armor" && !e.dead) { e.st = "stun"; e.t = 0; }
    }
    if (boss.on && !boss.dead && !boss.under) {
      for (let i = 0; i < 3; i++) if (boss.sacs[i].on) { bossPoint(SAC_POS[i][0], SAC_POS[i][1], SAC_POS[i][2], _bp); if (Math.hypot(_bp[0] - x, _bp[2] - z) < R2 + 1.2) hurtBoss(i, dmg * 0.7); }
      bossPoint(CORE_POS[0], CORE_POS[1], CORE_POS[2], _bp); if (Math.hypot(_bp[0] - x, _bp[2] - z) < R2 + 1.2) hurtBoss(3, dmg * 0.8);
    }
    if (LEV.on) levBlast(x, y, z, dmg);
    if (NB.on) nbBlast(x, y, z, dmg);
    for (const q of bulbs) if (q.hp > 0 && Math.hypot(q.x - x, q.z - z) < R2 + 1.4) hurtBulb(q, dmg);
    if (GG.on) ggBlast(x, y, z, dmg);
    if (VL.on) vlBlast(x, y, z, dmg);
    if (DV.on) dvBlast(x, y, z, dmg);
    if (CO.on) coBlast(x, y, z, dmg);
    if (FA.on) faBlast(x, y, z, dmg);
  }

