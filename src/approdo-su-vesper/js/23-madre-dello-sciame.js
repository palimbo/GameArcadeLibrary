  // =====================================================================
  // 12. The Mother of the Swarm
  // =====================================================================
  const boss = { on: false, dead: false, x: 0, z: 0, y: 0, yaw: 0, phase: 0, st: "", t: 0, cd: 0, core: 0, coreMax: 0, open: 0, rise: 0, anim: 0, intro: 0, hit: 0, sacs: [], tx: 0, tz: 0, lx: 0, lz: 0, rear: 0, dt: 0, under: false, spin: 0, shot: 0, cnt: 0 };
  const BS = 1.65, BR = 4.4; // drawing scale and body radius of the boss
  const SAC_POS = [[-2.0, 2.7, -2.0], [2.0, 2.7, -2.0], [0, 3.95, -3.6]];
  const CORE_POS = [0, 2.0, 2.2];
  // four phases: the sacs, the crystal heart, under the sand, the fury; phases 3 and 4 begin at these shares of the heart
  const PH_NAME = ["", "le sacche luminose", "il cuore di cristallo", "sotto la sabbia", "la furia"];
  const PH3 = 0.65, PH4 = 0.3;
  const bossFast = () => (boss.phase >= 4 ? 1.4 : boss.phase === 3 ? 1.15 : 1);
  // the arena changes with the phases: crystal pillars rise from the crater (2), the lava wakes up and its vents burst (3)
  const ARENA = { pil: [], vents: [], lava: 0, ventT: 0 };
  const PIL_POS = [[11, 5], [-11, 5], [-10, -10], [10, -10]];
  const VENT_WARN = 1.3, VENT_R = 2.3;
  for (let i = 0; i < 8; i++) ARENA.vents.push({ on: false, x: 0, z: 0, t: 0, hit: false, boom: false });
  function resetArena() { for (const p of ARENA.pil) if (p.col) p.col.on = false; ARENA.pil = []; for (const v of ARENA.vents) v.on = false; ARENA.lava = 0; ARENA.ventT = 3; }
  const lavaNow = () => (PAL.lava ? PAL.lava : 0) + ARENA.lava;
  function raisePillars() {
    for (const p of ARENA.pil) if (p.col) p.col.on = false;
    ARENA.pil = PIL_POS.filter(([x, z]) => Math.hypot(x - boss.x, z - boss.z) > BR + 2.5 && walkAt(x, z) > 2).map(([x, z], i) => ({ x, z, up: 0, on: true, yaw: i * 1.3, col: addCol(x, z, 1.5, 8, false) }));
  }
  function smashPillar(p) {
    p.on = false; p.col.on = false; const gy = heightAt(p.x, p.z);
    burst(p.x, gy + 3, p.z, 60, 8, 1.1, 0.55, [1, 0.5, 0.9], 1, 10); burst(p.x, gy + 1, p.z, 25, 5, 1.4, 0.7, [0.6, 0.4, 0.5], 0, 8);
    SND.boom(); shake = Math.max(shake, 1); addScore(150, p.x, gy + 5, p.z);
    for (let i = 0; i < 3; i++) addPickup("cry", p.x + fr(-1, 1), p.z + fr(-1, 1), null, 1, gy + 2);
  }
  function vent(x, z) {
    const v = ARENA.vents.find((q) => !q.on); if (!v || walkAt(x, z) < 1) return;
    Object.assign(v, { on: true, x, z, t: 0, hit: false, boom: false });
  }
  // flat crystal shards, sprayed all around in the fury
  function shard(x, z, a, spd) {
    const s = ES.find((q) => !q.on); if (!s) return;
    Object.assign(s, { on: true, x, y: heightAt(x, z) + 1.1, z, vx: Math.sin(a) * spd, vy: 0, vz: Math.cos(a) * spd, life: 3.4, big: false, flat: true });
  }
  function updateArena(dt) {
    const b = boss, live = b.on && !b.dead;
    ARENA.lava = damp(ARENA.lava, live && b.phase >= 3 ? 1.2 : 0, 0.8, dt);
    for (const p of ARENA.pil) {
      if (!p.on) continue; const gy = heightAt(p.x, p.z);
      if (p.up < 1) {
        p.up = Math.min(1, p.up + dt / 2.2); shake = Math.max(shake, 0.2);
        if (Math.random() < 0.7) emit(p.x + fr(-1.6, 1.6), gy + 0.2, p.z + fr(-1.6, 1.6), fr(-1, 1), fr(2, 4), fr(-1, 1), 0.8, 0.5, 0.6, 0.45, 0.4, 1, 0, 8);
        if (p.up > 0.4) p.col.on = true;
      }
      light(p.x, gy + 4, p.z, 7, 1.0, 0.35, 1.0);
    }
    // in phases 3 and 4 the lava bursts out now and then close to the astronaut
    if (live && b.phase >= 3 && !P.dead && b.st !== "rise") {
      ARENA.ventT -= dt;
      if (ARENA.ventT <= 0) { ARENA.ventT = fr(2.6, 4.4) / bossFast(); const a = fr(0, TAU), r = fr(0, 4); vent(P.x + Math.cos(a) * r, P.z + Math.sin(a) * r); }
    }
    for (const v of ARENA.vents) {
      if (!v.on) continue; v.t += dt; const gy = heightAt(v.x, v.z);
      if (v.t < VENT_WARN) {
        if (Math.random() < 0.5) emit(v.x + fr(-1, 1), gy + 0.1, v.z + fr(-1, 1), 0, fr(1, 2.5), 0, 0.6, 0.3, 1, 0.5, 0.15, 1, 1, 0);
        light(v.x, gy + 0.6, v.z, 4, (1.4 * v.t) / VENT_WARN, 0.45, 0.1);
        continue;
      }
      if (!v.boom) { v.boom = true; noise(0.6, 0.08, 400, 0.8); shake = Math.max(shake, 0.35); burst(v.x, gy + 0.4, v.z, 14, 6, 0.8, 0.4, [0.9, 0.35, 0.05], 1, 9); }
      if (!v.hit && v.t < VENT_WARN + 0.6 && !P.dead && Math.hypot(P.x - v.x, P.z - v.z) < VENT_R && P.y - heightAt(P.x, P.z) < 2) { v.hit = true; hurtPlayer(17 * diff.edmg, v.x, v.z, 9); }
      if (v.t < VENT_WARN + 0.9 && Math.random() < 0.7) emit(v.x + fr(-0.7, 0.7), gy + 0.3, v.z + fr(-0.7, 0.7), fr(-1.2, 1.2), fr(8, 12), fr(-1.2, 1.2), 0.8, 0.45, 0.9, fr(0.25, 0.45), 0.05, 0.8, 1, 9);
      light(v.x, gy + 2, v.z, 7, 1.3, 0.45, 0.1);
      if (v.t > VENT_WARN + 1.2) v.on = false;
    }
  }
  function bossPoint(lx, ly, lz, o) { const c = Math.cos(boss.yaw), s = Math.sin(boss.yaw); o[0] = boss.x + (lx * c + lz * s) * BS; o[2] = boss.z + (-lx * s + lz * c) * BS; o[1] = boss.y + ly * BS + boss.rear * lz * 0.55; return o; }
  const _bp = [0, 0, 0], BMV = { x: 0, z: 0 };
  // is a point inside the armoured body (thorax or abdomen)?
  function inBossBody(x, y, z) {
    if (boss.under || y > boss.y + 6.2) return false;
    bossPoint(0, 2.4, 1.0, _bp); if (Math.hypot(x - _bp[0], z - _bp[2]) < 1.6) return true;
    bossPoint(0, 2.6, -2.4, _bp); if (Math.hypot(x - _bp[0], z - _bp[2]) < 2.2) return true;
    bossPoint(0, 3.1, 2.4, _bp); return Math.hypot(x - _bp[0], z - _bp[2]) < 1.3;
  }
  function startBoss() {
    Object.assign(boss, { on: true, dead: false, x: 0, z: -6, y: heightAt(0, -6) - 6, yaw: 0, phase: 1, st: "rise", t: 0, cd: 2, coreMax: 520 * diff.ehp, open: 0, rise: 0, anim: 0, hit: 0, rear: 0, dt: 0, under: false, spin: 0, shot: 0, cnt: 0 });
    boss.core = boss.coreMax;
    boss.sacs = SAC_POS.map(() => ({ hp: 150 * diff.ehp, max: 150 * diff.ehp, on: true, hit: 0 }));
    resetArena();
    SND.roar(); shake = 1;
  }
  // a new phase: a roar, and the arena changes
  function bossPhase(n) {
    const b = boss; b.phase = n; b.st = "roar"; b.t = 0; b.cnt = 0; b.open = 0; SND.roar(); shake = Math.max(shake, 0.8);
    if (n === 2) { raisePillars(); say("Le sacche sono andate! Ora il cuore di cristallo: si scopre quando si impenna dopo un attacco. E dal cratere spuntano pilastri di cristallo!", true); }
    if (n === 3) { addScore(500, b.x, b.y + 7, b.z); say("Si rintana sotto la sabbia e la lava si risveglia! Quando il terreno si accende d'arancio, spostati.", true); }
    if (n === 4) { addScore(500, b.x, b.y + 7, b.z); say("Il cuore di cristallo si è incrinato: ora resta scoperto, ma lei spara schegge tutt'intorno. Saltale o scattaci attraverso!", true); }
  }
  function hurtBoss(part, dmg, at) {
    if (boss.under) return;
    if (part < 3) {
      const s = boss.sacs[part]; if (!s.on) return; s.hp -= dmg; s.hit = 0.12; boss.hit = 0.1; SND.hit();
      if (s.hp <= 0) {
        s.on = false; bossPoint(SAC_POS[part][0], SAC_POS[part][1], SAC_POS[part][2], _bp); burst(_bp[0], _bp[1], _bp[2], 40, 7, 1, 0.5, [1, 0.9, 0.3], 1, 8); SND.boom(); shake = 0.6; addScore(300, _bp[0], _bp[1] + 1, _bp[2]);
        if (boss.sacs.every((q) => !q.on)) bossPhase(2);
        else say(boss.sacs.filter((q) => q.on).length === 1 ? "Ne manca una! Gira intorno: l'ultima è sulla schiena." : "Una sacca è esplosa! Continua così.");
      }
    } else {
      if (boss.open <= 0) return;
      boss.core -= dmg * (boss.phase >= 4 ? 0.55 : 1); boss.hit = 0.1; SND.hit();
      if (boss.phase === 2 && boss.core < boss.coreMax * PH3) bossPhase(3);
      else if (boss.phase === 3 && boss.core < boss.coreMax * PH4) bossPhase(4);
      if (boss.core <= 0) bossDie();
    }
  }
  function bossDie() {
    boss.dead = true; boss.under = false; boss.st = "die"; boss.t = 0; boss.dt = 0; SND.roar(); shake = 1.2;
    addScore(3000, boss.x, boss.y + 6, boss.z); feat("madre");
    for (const e of EN) if (e.on && !e.dead) killEnemy(e);
    for (const s of ES) if (s.on && s.flat) s.on = false;
    say("Ce l'hai fatta! La Madre dello Sciame è a terra!", true);
  }
  function updateBoss(dt) {
    if (!Z.boss) return;
    updateArena(dt);
    if (boss.intro > 0 && !boss.on) { boss.intro += dt; if (boss.intro > 6) startBoss(); else if (boss.intro > 3) { shake = Math.max(shake, 0.3); if (Math.random() < 0.5) emit(fr(-4, 4), heightAt(0, -6) + 0.2, -6 + fr(-4, 4), fr(-2, 2), fr(2, 6), fr(-2, 2), 1, 0.6, 0.4, 0.3, 0.3, 1, 0, 8); } return; }
    if (!boss.on) return;
    const b = boss; b.t += dt; b.anim += dt; b.hit = Math.max(0, b.hit - dt); b.open = Math.max(0, b.open - dt);
    if (b.phase >= 4 && !b.dead) b.open = Math.max(b.open, 0.5); // the cracked heart stays open
    for (const s of b.sacs) s.hit = Math.max(0, s.hit - dt);
    const gy = heightAt(b.x, b.z);
    if (b.st === "die") { b.dt += dt; b.y = damp(b.y, gy - 3, 0.8, dt); if (Math.random() < 0.3) { const a = fr(0, TAU); burst(b.x + Math.cos(a) * 3, b.y + fr(1, 5), b.z + Math.sin(a) * 3, 12, 5, 0.8, 0.5, [1, 0.6, 0.3]); SND.boom(); } if (b.dt > 4 && !ending) { ending = 0.01; } return; }
    if (b.st === "rise") { b.y = lerp(gy - 6, gy, smooth(0, 2.5, b.t)); shake = Math.max(shake, 0.3); if (b.t > 2.6) { b.st = "walk"; b.t = 0; } return; }
    const digging = b.st === "dig" || b.st === "tunnel" || b.st === "emergeT" || b.st === "emerge";
    if (!digging) b.y = damp(b.y, gy, 5, dt);
    const dx = P.x - b.x, dz = P.z - b.z, dist = Math.hypot(dx, dz) || 1, face = Math.atan2(dx, dz), fast = bossFast();
    b.cd -= dt * fast;
    b.rear = damp(b.rear, b.st === "slamT" || b.st === "roar" || b.st === "ventT" || b.st === "spinT" || b.st === "emerge" ? 1 : 0, 6, dt);
    if (b.st === "walk") {
      b.yaw += clamp(angDiff(b.yaw, face), -0.75 * dt * fast, 0.75 * dt * fast);
      if (dist > 10) { BMV.x = b.x; BMV.z = b.z; moveBody(BMV, (dx / dist) * 2.6 * fast * dt, (dz / dist) * 2.6 * fast * dt, 3.5); b.x = BMV.x; b.z = BMV.z; }
      if (b.phase === 2 && ARENA.pil.some((p) => p.on && p.up >= 1)) sayOnce("pillars", "Quando sta per caricare, mettiti davanti a un pilastro: se ci sbatte contro resta stordita a lungo.");
      if (b.cd <= 0 && !P.dead) {
        const r = Math.random(); b.t = 0; b.cnt = (b.cnt || 0) + 1;
        if (b.cnt % 4 === 0 && b.phase >= 2) { b.st = "roar"; SND.roar(); }
        else if (b.phase >= 3 && b.cnt % 4 === 2) { b.st = "dig"; SND.roar(); }
        else if (b.phase >= 4 && r < 0.4) { b.st = "spinT"; SND.tele(); }
        else if (b.phase >= 3 && r < 0.6) { b.st = "ventT"; SND.tele(); }
        else if (dist < 13 && r < 0.75) { b.st = "slamT"; b.tx = P.x; b.tz = P.z; SND.tele(); }
        else if (b.phase >= 2 && r < 0.92) { b.st = "chargeT"; SND.tele(); }
        else { b.st = "volleyT"; SND.tele(); }
      }
    } else if (b.st === "slamT") {
      b.yaw += clamp(angDiff(b.yaw, Math.atan2(b.tx - b.x, b.tz - b.z)), -2 * dt, 2 * dt);
      if (b.t > 1.1 / fast) { b.st = "slam"; b.t = 0; const s = SW.find((q) => !q.on); if (s) Object.assign(s, { on: true, x: b.tx, z: b.tz, r: 0.5, max: b.phase >= 4 ? 12 : 9, t: 0, hit: false, dmg: 24 * diff.edmg }); shake = 0.8; SND.boom(); burst(b.tx, heightAt(b.tx, b.tz) + 0.3, b.tz, 30, 7, 0.8, 0.6, hex(PAL.g1), 0, 10); if (b.phase >= 2) { b.open = 4; say("Il cuore è scoperto! Ora!"); } }
    } else if (b.st === "slam") { if (b.t > 1.8) { b.st = "walk"; b.cd = fr(1.2, 2); } if (b.t < 0.1 && b.phase === 1) sayOnce("slamBack", "Dopo il colpo resta ferma un attimo: è il momento di girarle intorno!"); }
    else if (b.st === "volleyT") {
      b.yaw += clamp(angDiff(b.yaw, face), -2 * dt, 2 * dt);
      if (b.t > 0.8 / fast) {
        const n = b.phase >= 3 ? 7 : 5; bossPoint(0, 3.2, 3, _bp);
        for (let i = 0; i < n; i++) { const a = face + (i - (n - 1) / 2) * 0.2, d = clamp(dist, 6, 18) + fr(-1, 2); lob(_bp[0], _bp[1], _bp[2], b.x + Math.sin(a) * d, b.z + Math.cos(a) * d, true); }
        b.st = "walk"; b.cd = fr(1.4, 2.2); noise(0.3, 0.06, 600);
      }
    } else if (b.st === "chargeT") {
      b.yaw += clamp(angDiff(b.yaw, face), -2.5 * dt, 2.5 * dt);
      if (b.t > 0.9 / fast) { b.st = "charge"; b.t = 0; b.lx = Math.sin(b.yaw); b.lz = Math.cos(b.yaw); b.bit = false; }
    } else if (b.st === "charge") {
      BMV.x = b.x; BMV.z = b.z; moveBody(BMV, b.lx * 15 * dt, b.lz * 15 * dt, 3.5); const moved = Math.hypot(BMV.x - b.x, BMV.z - b.z); b.x = BMV.x; b.z = BMV.z;
      if (!b.bit && dist < BR + 0.6) { b.bit = true; hurtPlayer(26 * diff.edmg, b.x, b.z, 12); }
      if (Math.random() < 0.5) emit(b.x + fr(-2, 2), gy + 0.3, b.z + fr(-2, 2), fr(-2, 2), fr(1, 3), fr(-2, 2), 0.8, 0.6, 0.5, 0.35, 0.3, 1, 0, 3);
      const pil = ARENA.pil.find((p) => p.on && p.up >= 1 && Math.hypot(p.x - b.x, p.z - b.z) < 3.5 + 1.5 + 0.6);
      if (pil) { smashPillar(pil); b.st = "stun"; b.t = -2.3; b.open = 6.5; say("Si è schiantata sul pilastro! È stordita: colpisci il cuore!", true); }
      else if (b.t > 1.4 || moved < 15 * dt * 0.4) { b.st = "stun"; b.t = 0; b.open = 4.2; shake = 0.7; SND.boom(); say("Si è stordita! Colpisci il cuore!"); }
    } else if (b.st === "stun") { if (b.t > 2.2) { b.st = "walk"; b.cd = 1; } }
    else if (b.st === "roar") {
      if (b.t > 1.2) {
        b.st = "walk"; b.cd = 1.5; b.open = b.phase >= 2 ? 3 : 0;
        const n = Math.round((b.phase >= 3 ? 3 : 4) * diff.count);
        for (let i = 0; i < n; i++) { const a = fr(0, TAU), r = fr(8, 18); spawnEnemy("swarm", Math.cos(a) * r, Math.sin(a) * r, null); }
        if (b.phase >= 3) for (let i = 0; i < 2; i++) { const a = fr(0, TAU); spawnEnemy("fly", Math.cos(a) * 14, Math.sin(a) * 14, null); }
      }
    }
    // phase 3: she digs, follows the astronaut under the sand and bursts out below them
    else if (b.st === "dig") {
      b.y = lerp(gy, gy - 7.5, smooth(0.2, 1.2, b.t)); shake = Math.max(shake, 0.3); if (b.t > 0.7) b.under = true;
      if (Math.random() < 0.8) emit(b.x + fr(-3, 3), gy + 0.2, b.z + fr(-3, 3), fr(-2, 2), fr(2, 5), fr(-2, 2), 1, 0.7, 0.55, 0.4, 0.32, 1, 0, 8);
      if (b.t > 1.3) { b.st = "tunnel"; b.t = 0; sayOnce("dig", "È sotto la sabbia! Segui la scia di polvere e tieniti pronto a scattare."); }
    } else if (b.st === "tunnel") {
      b.y = gy - 7.5; BMV.x = b.x; BMV.z = b.z; const sp = Math.min(dist, 9 * fast * dt); moveBody(BMV, (dx / dist) * sp, (dz / dist) * sp, 2); b.x = BMV.x; b.z = BMV.z;
      shake = Math.max(shake, 0.12);
      if (Math.random() < 0.9) emit(b.x + fr(-1.5, 1.5), gy + 0.1, b.z + fr(-1.5, 1.5), fr(-1.5, 1.5), fr(2, 5), fr(-1.5, 1.5), 0.9, 0.55, 0.55, 0.4, 0.32, 1, 0, 9);
      if (b.t > 2.6 || dist < 1) { b.st = "emergeT"; b.t = 0; b.tx = b.x; b.tz = b.z; SND.tele(); }
    } else if (b.st === "emergeT") {
      b.y = gy - 7.5; if (Math.random() < 0.6) emit(b.x + fr(-4, 4), gy + 0.1, b.z + fr(-4, 4), 0, fr(1, 4), 0, 0.7, 0.4, 1, 0.5, 0.3, 1, 1, 6);
      if (b.t > 1.05 / fast) {
        b.st = "emerge"; b.t = 0; b.under = false; b.yaw = face; shake = 1; SND.boom(); SND.roar();
        burst(b.x, gy + 0.5, b.z, 50, 9, 1.1, 0.7, [0.6, 0.45, 0.35], 0, 10);
        const s = SW.find((q) => !q.on); if (s) Object.assign(s, { on: true, x: b.x, z: b.z, r: 0.5, max: 10, t: 0, hit: false, dmg: 16 * diff.edmg });
        if (!P.dead && dist < BR + 1) hurtPlayer(26 * diff.edmg, b.x, b.z, 14);
      }
    } else if (b.st === "emerge") {
      b.y = lerp(gy - 7.5, gy, smooth(0, 0.4, b.t));
      if (b.t > 0.45) { b.st = "stun"; b.t = 0; b.open = 4; say("È uscita allo scoperto: il cuore è aperto!"); }
    }
    // the lava answers her call: three vents around the astronaut
    else if (b.st === "ventT") {
      b.yaw += clamp(angDiff(b.yaw, face), -2 * dt, 2 * dt);
      if (b.t > 0.8 / fast) {
        vent(P.x, P.z); const a = fr(0, TAU); for (let k = 1; k <= 2; k++) vent(P.x + Math.cos(a + k * 2.1) * 3.6, P.z + Math.sin(a + k * 2.1) * 3.6);
        b.st = "walk"; b.cd = fr(1.2, 1.8); noise(0.5, 0.07, 350);
      }
    }
    // phase 4: she spins and sprays crystal shards in a spiral
    else if (b.st === "spinT") { if (b.t > 0.7 / fast) { b.st = "spin"; b.t = 0; b.shot = 0; b.spin = b.yaw; } }
    else if (b.st === "spin") {
      b.yaw += 2.4 * dt; b.shot -= dt;
      if (b.shot <= 0) {
        b.shot = 0.2; b.spin += 0.36; const arms = diff.count > 1 ? 5 : 4; bossPoint(0, 2, 1, _bp);
        for (let k = 0; k < arms; k++) shard(_bp[0], _bp[2], b.spin + (k / arms) * TAU, 8.5);
        tone(1500 + Math.random() * 300, 0.05, "triangle", 0.012);
      }
      if (b.t > 2.6) { b.st = "walk"; b.cd = fr(1.4, 2); }
    }
    // the player is pushed off the body
    const pr = BR; if (dist < pr && !P.dead && !b.under) { P.x = b.x + (dx / dist) * pr; P.z = b.z + (dz / dist) * pr; }
    if (!b.under) for (let i = 0; i < 3; i++) if (b.sacs[i] && b.sacs[i].on) { bossPoint(SAC_POS[i][0], SAC_POS[i][1], SAC_POS[i][2], _bp); light(_bp[0], _bp[1], _bp[2], 6, 1.2, 1, 0.3); }
    if (b.open > 0 && !b.under) { bossPoint(CORE_POS[0], CORE_POS[1], CORE_POS[2], _bp); light(_bp[0], _bp[1], _bp[2], 8, 1.6, 0.3, 0.4); }
  }

