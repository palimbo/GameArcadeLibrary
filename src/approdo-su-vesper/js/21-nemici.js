  // =====================================================================
  // 11. Enemies
  // =====================================================================
  const ET = {
    swarm: { hp: 26, spd: 6.6, r: 0.55, h: 0.6, dmg: 8, pts: 10, name: "sciamino" },
    armor: { hp: 110, spd: 3.2, r: 1.25, h: 1.4, dmg: 20, pts: 45, name: "corazzato" },
    spit: { hp: 40, spd: 3.6, r: 0.8, h: 1.4, dmg: 12, pts: 25, name: "sputa-acido" },
    nest: { hp: 140, spd: 0, r: 1.7, h: 1.8, dmg: 0, pts: 60, name: "nido" },
    fly: { hp: 30, spd: 6.4, r: 0.75, h: 0.6, dmg: 10, pts: 30, name: "volante" },
    // Nerea: the crab guards its front with the claws, the eel comes up from deep water, the jellyfish discharges in a ring
    crab: { hp: 46, spd: 5.4, r: 0.85, h: 0.8, dmg: 11, pts: 20, name: "chela" },
    eel: { hp: 40, spd: 0, r: 0.75, h: 2.0, dmg: 12, pts: 30, name: "anguilla di marea" },
    jelly: { hp: 30, spd: 2.5, r: 0.8, h: 1.2, dmg: 13, pts: 25, name: "medusa elettrica" },
    // Brontea: the spark rushes at you and bursts, the beetle charges its coils and discharges in a ring
    spark: { hp: 16, spd: 7.2, r: 0.5, h: 0.6, dmg: 12, pts: 15, name: "scintilla" },
    beetle: { hp: 70, spd: 3.4, r: 1.0, h: 1.0, dmg: 15, pts: 35, name: "scarabeo voltaico" },
    // Limora: the plant waits in the mud and bites, the toad hops and spits poison
    plant: { hp: 60, spd: 0, r: 0.9, h: 2.4, dmg: 16, pts: 30, name: "pianta carnivora" },
    toad: { hp: 45, spd: 6.5, r: 0.75, h: 0.9, dmg: 10, pts: 25, name: "rospo sputaveleno" },
    // Zefira: the ray circles and swoops down on you, the puffer blows you towards the edge
    ray: { hp: 40, spd: 7, r: 0.9, h: 0.5, dmg: 12, pts: 30, name: "razza del cielo" },
    puffer: { hp: 45, spd: 2.4, r: 0.85, h: 0.8, dmg: 6, pts: 25, name: "soffione" },
    // Arenia: the worm swims under the sand and comes up next to you, the scorpion raises its tail and stings
    worm: { hp: 50, spd: 0, r: 0.8, h: 2.2, dmg: 13, pts: 30, name: "verme delle sabbie" },
    scorp: { hp: 48, spd: 5.6, r: 0.8, h: 0.8, dmg: 12, pts: 25, name: "scorpione delle dune" },
    // Ialina: glass creatures. Every shot chips off one of their shards (and does little); without shards the glass breaks fast
    gspider: { hp: 40, spd: 6.2, r: 0.7, h: 0.8, dmg: 11, pts: 25, name: "ragno di vetro", chips: 3 },
    gmoth: { hp: 26, spd: 6.6, r: 0.7, h: 0.6, dmg: 10, pts: 25, name: "falena di vetro", chips: 1 },
  };
  // hidden: not there to be hit or aimed at (rising from the ground, or an eel under the water)
  const hidden = (e) => e.st === "rise" || e.st === "under" || e.st === "sink";
  function spawnEnemy(type, x, z, group, parent = null) {
    const e = EN.find((q) => !q.on); if (!e) return null;
    const T = ET[type];
    for (const k in e) if (k !== "on") delete e[k];
    Object.assign(e, { on: true, type, T, x, z, y: heightAt(x, z), hx: x, hz: z, vx: 0, vz: 0, yaw: Math.atan2(P.x - x, P.z - z), hp: T.hp * diff.ehp, max: T.hp * diff.ehp,
      st: "rise", t: 0, cd: fr(0.8, 2.2), ang: fr(0, TAU), spin: fr(0.6, 1.1) * (Math.random() < 0.5 ? -1 : 1), hit: 0, group, dead: false, dt: 0, tele: 0, fled: false,
      anim: fr(0, 10), alt: type === "fly" || type === "gmoth" ? 3.2 : 0, chips: T.chips || 0, parent, kids: 0, rise: 0, drone: drone && (type === "spit" || (type === "swarm" && Math.random() < 0.35)) });
    if (type === "fly") e.y += 3.2;
    if (type === "gmoth") { e.y += 3.2; e.st = "chase"; e.rise = 1; burst(x, e.y, z, 12, 3, 0.5, 0.25, [0.8, 0.75, 1.2], 1, 0); return e; }
    if (type === "eel") { e.st = "under"; e.rise = 1; e.y = SEA.lv - 2.4; e.cd = fr(0.5, 2.5); return e; }
    if (type === "plant") { e.st = "under"; e.rise = 0; return e; }
    if (type === "worm") { e.st = "under"; e.rise = 1; e.y -= 3; e.cd = fr(0.5, 2.5); return e; }
    if (type === "ray" || type === "puffer") { e.st = "chase"; e.rise = 1; e.y += type === "ray" ? 3.8 : 1.8; burst(x, e.y, z, 12, 3, 0.5, 0.3, [0.85, 0.95, 1], 1, 0); return e; }
    if (type === "spark") { e.st = "chase"; e.rise = 1; e.y += 1.1; burst(x, e.y, z, 12, 3, 0.4, 0.25, [0.7, 0.9, 1], 1, 0); return e; }
    if (type === "jelly") { e.st = "chase"; e.rise = 1; e.y = Math.max(e.y, SEA.lv) + 1.7; burst(x, e.y, z, 10, 2, 0.7, 0.35, [0.7, 0.5, 1], 1, 0); return e; }
    burst(x, e.y + 0.3, z, 8, 2.5, 0.7, 0.35, hex(PAL.g1), 0, 6);
    return e;
  }
  let attackers = 0;
  function hurtEnemy(e, dmg, kx, kz, spark) {
    if (e.dead) return;
    // glass creatures: a shot chips off a shard and does little; the light breaks them all the same
    if (e.chips > 0 && !luxHit) { e.chips--; dmg *= 0.4; chipGlass(e); }
    else if (e.chips > 0 && luxHit && Math.random() < dmg * 0.12) chipGlass(e, true);
    e.hp -= dmg; e.hit = 0.12;
    if (e.type !== "nest" && e.type !== "armor" && e.type !== "eel" && e.type !== "worm") { e.vx += kx * 4; e.vz += kz * 4; }
    if (spark) burst(spark[0], spark[1], spark[2], 4, 3, 0.25, 0.22, [1, 0.8, 0.4], 1, 4);
    if (e.hp <= 0) killEnemy(e);
    else { SND.hit(); if (!e.fled && e.type !== "nest" && e.type !== "eel" && e.type !== "worm" && e.type !== "ray" && e.type !== "puffer" && e.hp < e.max * 0.3 && Math.random() < 0.75) { e.st = "flee"; e.t = 0; e.fled = true; } }
  }
  function chipGlass(e, lux) {
    if (lux) e.chips--;
    const y = e.y + e.T.h * 0.8; burst(e.x, y, e.z, 10, 4, 0.6, 0.22, [0.8, 0.8, 1.2], 1, 9);
    tone(2200 + Math.random() * 1600, 0.2, "sine", 0.015, 0, 0.6); tone(3300 + Math.random() * 900, 0.12, "triangle", 0.006, 0.03, 0.7);
    sayOnce("glass", e.type === "gmoth" ? "Una falena di vetro! Il primo colpo le scheggia le ali: poi si rompe in fretta." : "Un ragno di vetro! Ogni colpo stacca una scheggia dalla schiena: senza schegge si rompe in fretta. E nella luce dei prismi si spacca.");
  }
  function killEnemy(e) {
    if (Z.open && e.type === "nest" && !e.dead) { OW.inv = OW.inv || {}; const n = Math.min(cap() - (OW.inv.am || 0), 3); if (n > 0) { OW.inv.am = (OW.inv.am || 0) + n; popup(e.x, e.y + 2, e.z, `+${n} ambra`); sayOnce("amber", "I nidi lasciano ambra dello sciame: è rara, servirà alla base."); } }
    e.dead = true; e.dt = 0; kills++; zoneKills++;
    const c = e.type === "spit" ? [0.5, 1, 0.3] : e.type === "fly" || e.type === "eel" ? [0.4, 0.8, 1] : e.type === "armor" || e.type === "crab" ? [1, 0.8, 0.3] : e.type === "jelly" ? [0.75, 0.5, 1] : e.type === "spark" || e.type === "beetle" ? [0.6, 0.85, 1] : e.type === "plant" || e.type === "toad" ? [0.6, 1, 0.3] : e.type === "ray" ? [0.5, 0.9, 1.2] : e.type === "puffer" ? [1, 0.75, 0.95] : e.type === "worm" || e.type === "scorp" ? [1, 0.75, 0.35] : glassy(e) ? [0.8, 0.8, 1.25] : [1, 0.45, 0.9];
    const cy = e.y + e.T.h * 0.6;
    burst(e.x, cy, e.z, e.type === "nest" ? 40 : 18, e.type === "nest" ? 6 : 4, 0.8, 0.4, c, 1, 8);
    burst(e.x, cy, e.z, 10, 2.5, 1.2, 0.6, [0.25, 0.15, 0.3], 0, 2);
    light(e.x, cy, e.z, 6, c[0] * 2, c[1] * 2, c[2] * 2);
    addScore(e.T.pts, e.x, cy + 1, e.z);
    SND.die(e);
    const drops = e.type === "swarm" ? (Math.random() < 0.35 ? 1 : 0) : e.type === "crab" ? (Math.random() < 0.6 ? 1 : 0) : e.type === "nest" ? 4 : 2;
    const void_ = Z.sky && walkAt(e.x, e.z) < 1.4, qx = void_ ? P.x + fr(-1.5, 1.5) : e.x, qz = void_ ? P.z + fr(-1.5, 1.5) : e.z;
    for (let i = 0; i < drops; i++) addPickup("cry", qx + fr(-0.5, 0.5), qz + fr(-0.5, 0.5), null, 1, cy);
    if (Math.random() < (P.hp < maxHp() * 0.5 ? 0.22 : 0.08) || e.type === "nest") addPickup("orb", qx, qz, null, 15, cy);
    if (P.gren < grenMax() && Math.random() < (e.type === "armor" || e.type === "nest" ? 0.6 : 0.06)) addPickup("gnd", qx + 0.4, qz, null, 1, cy);
    if (e.parent) e.parent.kids--;
    if (e.type === "armor") sayOnce("armorDead", "Ottimo! Alle spalle i corazzati sono tenerissimi.");
    enemyGone(e);
  }
  // what an enemy goes for: you; the drone it was sent against; or, in a raid on the base, the nearest working machine
  // when it is closer than you (o.d: false for you, "drone", or the machine; o.y the height to hit)
  function targetOf(e, o) {
    const dp = Math.hypot(P.x - e.x, P.z - e.z);
    if (e.drone && drone && drone.st !== "down" && drone.st !== "done" && Math.hypot(drone.x - e.x, drone.z - e.z) < dp * 1.4) { o.x = drone.x; o.z = drone.z; o.y = drone.y; o.d = "drone"; return o; }
    const b = typeof e.group === "string" && e.group.startsWith("raid") ? raidMachine(e, dp) : null;
    if (b) { const a = Math.atan2(e.x - b.x, e.z - b.z), r = b.d.r + 0.2; o.x = b.x + Math.sin(a) * r; o.z = b.z + Math.cos(a) * r; o.y = yOf(b) + 0.8; o.d = b; return o; }
    o.x = P.x; o.z = P.z; o.y = P.y + 1; o.d = false;
    return o;
  }
  const TG = { x: 0, z: 0, y: 0, d: false };
  const hurtTG = (n) => (TG.d === "drone" ? hurtDrone(n) : hurtMachine(TG.d, n));
  function updateEnemies(dt0) {
    let dt = dt0;
    attackers = 0;
    for (const e of EN) if (e.on && !e.dead && e.type !== "eel" && e.type !== "worm" && (e.st === "tele" || e.st === "lunge" || e.st === "dive")) attackers++;
    for (const e of EN) {
      if (!e.on) continue;
      dt = dt0; if (e.slow > 0) { e.slow -= dt0; dt = dt0 * e.slowK; if (e.slow <= 0) e.slowK = 1; }
      e.anim += dt; e.hit = Math.max(0, e.hit - dt);
      if (e.dead) { e.dt += dt; if (e.dt > 0.7) e.on = false; continue; }
      const T = e.T; e.t += dt; e.cd -= dt;
      if (e.st === "rise") { e.rise = Math.min(1, e.rise + dt * 1.8); if (e.rise >= 1) { e.st = "chase"; e.t = 0; } continue; }
      if (P.dead && e.st !== "flee") { e.st = "chase"; }
      targetOf(e, TG);
      const dx = TG.x - e.x, dz = TG.z - e.z, dist = Math.hypot(dx, dz) || 0.01, ux = dx / dist, uz = dz / dist;
      let mx = 0, mz = 0, face = Math.atan2(dx, dz), turn = 8, spd = T.spd;
      e.tele = 0;
      if (e.type === "swarm" || e.type === "crab" || e.type === "gspider") {
        const crab = e.type === "crab";
        if (e.st === "chase") {
          // circle around the target, then lunge when the way is free (the crab sidesteps, claws always towards you)
          e.ang += e.spin * dt * (crab ? 0.55 : 0.8);
          const ring = attackers >= 2 ? 4.2 : crab ? 3.2 : 2.6, gx = TG.x - Math.sin(e.ang) * ring, gz = TG.z - Math.cos(e.ang) * ring;
          const gdx = gx - e.x, gdz = gz - e.z, gd = Math.hypot(gdx, gdz) || 1;
          if (dist > 7) { mx = ux; mz = uz; } else { mx = gdx / gd; mz = gdz / gd; spd *= Math.min(1, gd / 2); }
          if (e.cd <= 0 && dist < 4.2 && attackers < 2 && !P.dead) { e.st = "tele"; e.t = 0; attackers++; SND.tele(e); if (crab) sayOnce("crab", "Una chela! Le chele davanti parano i colpi: colpiscila di fianco, alle spalle o mentre attacca."); }
        } else if (e.st === "tele") { e.tele = e.t / (crab ? 0.55 : 0.45); if (e.t > (crab ? 0.55 : 0.45)) { e.st = "lunge"; e.t = 0; e.lx = ux; e.lz = uz; } }
        else if (e.st === "lunge") {
          mx = e.lx; mz = e.lz; spd = 13; face = Math.atan2(e.lx, e.lz);
          if (dist < 1.1 && !e.bit) { e.bit = true; if (TG.d) hurtTG(T.dmg * diff.edmg); else hurtPlayer(T.dmg * diff.edmg, e.x, e.z); }
          if (e.t > 0.28) { e.st = "back"; e.t = 0; e.bit = false; e.cd = fr(1.2, 2.2); }
        } else if (e.st === "back") { mx = -ux; mz = -uz; spd = 4; if (e.t > 0.5) { e.st = "chase"; e.t = 0; } }
      } else if (e.type === "armor") {
        turn = e.st === "charge" ? 0.6 : 1.9;
        if (e.st === "chase") { mx = ux; mz = uz; spd *= dist > 3 ? 1 : 0; const ad = Math.abs(angDiff(e.yaw, face)); if (e.cd <= 0 && dist < 11 && ad < 0.35 && !P.dead) { e.st = "tele"; e.t = 0; SND.tele(e); sayOnce("armor", "Un corazzato! Davanti è blindato: colpiscilo alle spalle, o quando resta stordito."); } }
        else if (e.st === "tele") { e.tele = e.t / 0.85; mx = 0; mz = 0; if (e.t > 0.85) { e.st = "charge"; e.t = 0; e.lx = Math.sin(e.yaw); e.lz = Math.cos(e.yaw); e.bit = false; } }
        else if (e.st === "charge") {
          mx = e.lx; mz = e.lz; spd = 13; face = e.yaw;
          if (dist < 1.9 && !e.bit) { e.bit = true; if (TG.d) hurtTG(T.dmg * diff.edmg); else hurtPlayer(T.dmg * diff.edmg, e.x, e.z, 9); }
          const ox = e.x, oz = e.z; moveBody(e, mx * spd * dt, mz * spd * dt, T.r); mx = 0; mz = 0;
          if (e.t > 1.15 || Math.hypot(e.x - ox, e.z - oz) < spd * dt * 0.4) { e.st = "stun"; e.t = 0; shake = Math.max(shake, 0.25); burst(e.x + e.lx, e.y + 0.6, e.z + e.lz, 12, 3, 0.6, 0.5, hex(PAL.g1), 0, 5); }
        } else if (e.st === "stun") { e.tele = -1; if (e.t > 1.6) { e.st = "chase"; e.t = 0; e.cd = fr(1.5, 2.5); } }
      } else if (e.type === "spit") {
        if (e.st === "chase") {
          const want = dist < 7 ? -1 : dist > 13 ? 1 : 0; e.ang += e.spin * dt * 0.5;
          mx = ux * want + Math.cos(e.ang) * 0.6; mz = uz * want + Math.sin(e.ang) * 0.6;
          if (e.cd <= 0 && dist < 17 && !P.dead) { e.st = "tele"; e.t = 0; SND.tele(e); sayOnce("spit", "Sputa-acido! Quando la sacca si gonfia sta per tirare: spostati."); }
        } else if (e.st === "tele") { e.tele = e.t / 0.75; if (e.t > 0.75) { e.st = "chase"; e.t = 0; e.cd = fr(1.8, 2.8); lob(e.x, e.y + 1.6, e.z, TG.x + (TG.d ? 0 : P.vx * 0.5), TG.z + (TG.d ? 0 : P.vz * 0.5), false); } }
      } else if (e.type === "nest") {
        mx = 0; mz = 0; turn = 0;
        const near = Math.hypot(P.x - e.x, P.z - e.z) < 24;
        if (e.st === "chase" && near && e.cd <= 0 && e.kids < 4) { e.st = "tele"; e.t = 0; }
        else if (e.st === "tele") { e.tele = e.t / 0.6; if (e.t > 0.6) { e.st = "chase"; e.t = 0; e.cd = 4.2 / Math.sqrt(diff.count); const a = fr(0, TAU); const k = spawnEnemy("swarm", e.x + Math.cos(a) * 2.2, e.z + Math.sin(a) * 2.2, e.group, e); if (k) { e.kids++; const g = groups[e.group]; if (g) g.alive++; } } }
      } else if (e.type === "fly" || e.type === "gmoth") {
        const gy = heightAt(e.x, e.z);
        if (e.st === "chase") {
          e.ang += e.spin * dt * 0.9; const gx = TG.x - Math.sin(e.ang) * 6, gz = TG.z - Math.cos(e.ang) * 6, gdx = gx - e.x, gdz = gz - e.z, gd = Math.hypot(gdx, gdz) || 1;
          mx = gdx / gd; mz = gdz / gd; spd *= Math.min(1, gd / 3);
          e.y = damp(e.y, Math.min(gy + 3.4 + Math.sin(e.anim * 2) * 0.4, ceilAt(e.x, e.z) - 1.2), 3, dt);
          if (e.cd <= 0 && dist < 9 && attackers < 3 && !P.dead) { e.st = "tele"; e.t = 0; SND.tele(e); }
        } else if (e.st === "tele") { e.tele = e.t / 0.6; e.y += dt * 1.5; if (e.t > 0.6) { e.st = "dive"; e.t = 0; const ty = (TG.d ? TG.y : P.y + 1) - e.y; const l = Math.hypot(dx, ty, dz); e.lx = dx / l; e.ly = ty / l; e.lz = dz / l; e.bit = false; } }
        else if (e.st === "dive") {
          spd = 0; e.x += e.lx * 14 * dt; e.z += e.lz * 14 * dt; e.y += e.ly * 14 * dt; face = Math.atan2(e.lx, e.lz);
          const ty = TG.d ? TG.y : P.y + 1;
          if (!e.bit && dist < 1.3 && Math.abs(e.y - ty) < 1.4) { e.bit = true; if (TG.d) hurtTG(T.dmg * diff.edmg); else hurtPlayer(T.dmg * diff.edmg, e.x, e.z); }
          if (e.t > 0.55 || e.y < gy + 0.6) { e.st = "climb"; e.t = 0; e.cd = fr(1.8, 3); }
          resolve(e, T.r);
        } else if (e.st === "climb") { mx = -ux; mz = -uz; e.y = damp(e.y, gy + 3.6, 2.5, dt); if (e.t > 0.9) { e.st = "chase"; e.t = 0; } }
      }
      else if (e.type === "eel") {
        // under the water it swims to a deep spot near the astronaut, comes up with a ring of foam, spits, dives again
        spd = 0; turn = 5; const lv = SEA.lv;
        if (e.st === "under" || e.st === "chase" || e.st === "flee") {
          e.st = "under"; e.y = lv - 2.4;
          if (e.cd <= 0 && !P.dead) {
            for (let k = 0; k < 16; k++) { const a = fr(0, TAU), r = fr(4.5, 11), x = TG.x + Math.cos(a) * r, z = TG.z + Math.sin(a) * r; if (Math.abs(x) < HALF - 4 && Math.abs(z) < HALF - 4 && heightAt(x, z) < lv - 0.9) { e.x = x; e.z = z; e.yaw = Math.atan2(TG.x - x, TG.z - z); e.st = "tele"; e.t = 0; SND.tele(e); break; } }
            if (e.st === "under") e.cd = 0.7;
          }
        } else if (e.st === "tele") {
          e.tele = e.t / 0.9; e.y = lv - 2.4 + e.t * 0.5;
          if (Math.random() < 0.7) { const a = fr(0, TAU); emit(e.x + Math.cos(a) * 1.2, lv + 0.05, e.z + Math.sin(a) * 1.2, Math.cos(a) * 0.8, fr(0.5, 1.5), Math.sin(a) * 0.8, 0.6, 0.35, 0.85, 1, 1, 0.8, 0, 5); }
          if (e.t > 0.9) { e.st = "up"; e.t = 0; e.shot = false; burst(e.x, lv + 0.3, e.z, 20, 3.5, 0.8, 0.4, [0.8, 0.95, 1], 0, 8); noise(0.3, 0.05, 900); sayOnce("eel", "Un'anguilla di marea! Sbuca dall'acqua profonda vicino a te: colpiscila finché è fuori."); }
        } else if (e.st === "up") {
          e.y = damp(e.y, lv - 0.3, 8, dt);
          if (e.t > 0.6 && !e.shot && !P.dead) { e.shot = true; e.tele = 0; const sh = lob(e.x, e.y + 2, e.z, TG.x + P.vx * 0.4, TG.z + P.vz * 0.4, false); if (sh) sh.wet = true; noise(0.2, 0.04, 1400); }
          else if (!e.shot) e.tele = 0.5 + e.t;
          if (e.t > 2.4) { e.st = "sink"; e.t = 0; }
        } else if (e.st === "sink") { e.y -= dt * 4.5; if (e.t > 0.5) { e.st = "under"; e.t = 0; e.cd = fr(1.4, 3); burst(e.x, lv + 0.2, e.z, 12, 2.5, 0.6, 0.35, [0.8, 0.95, 1], 0, 8); } }
      } else if (e.type === "worm") {
        // under the sand it swims to a spot near the astronaut, the sand swirls, it comes up, spits or bites, dives again
        spd = 0; turn = 5;
        if (e.st === "under" || e.st === "chase" || e.st === "flee") {
          e.st = "under"; e.y = heightAt(e.x, e.z) - 3;
          if (e.cd <= 0 && !P.dead) {
            for (let k = 0; k < 16; k++) { const a = fr(0, TAU), r = fr(3.5, 9), x = TG.x + Math.cos(a) * r, z = TG.z + Math.sin(a) * r; if (walkAt(x, z) > 2 && freeAt(x, z, 1)) { e.x = x; e.z = z; e.yaw = Math.atan2(TG.x - x, TG.z - z); e.st = "tele"; e.t = 0; SND.tele(e); break; } }
            if (e.st === "under") e.cd = 0.7;
          }
        } else if (e.st === "tele") {
          const gy = heightAt(e.x, e.z); e.tele = e.t / 0.9; e.y = gy - 3 + e.t * 0.6;
          if (Math.random() < 0.7) { const a = fr(0, TAU); emit(e.x + Math.cos(a) * 1.1, gy + 0.1, e.z + Math.sin(a) * 1.1, -Math.sin(a) * 1.5, fr(0.5, 1.5), Math.cos(a) * 1.5, 0.6, 0.35, PAL.dust[0], PAL.dust[1], PAL.dust[2], 0.8, 0, 5); }
          if (e.t > 0.9) { e.st = "up"; e.t = 0; e.shot = false; e.bit = false; burst(e.x, gy + 0.3, e.z, 20, 3.5, 0.8, 0.4, PAL.dust, 0, 8); noise(0.3, 0.05, 400); sayOnce("worm", "Un verme delle sabbie! Dove la sabbia gira in tondo sta per sbucare: spostati, e colpiscilo finché è fuori."); }
        } else if (e.st === "up") {
          const gy = heightAt(e.x, e.z); e.y = damp(e.y, gy, 8, dt);
          if (e.t > 0.55 && !e.shot && !P.dead) {
            e.shot = true; e.tele = 0;
            if (dist < 3.2) { e.bit = true; if (TG.d) hurtTG(T.dmg * diff.edmg); else hurtPlayer(T.dmg * diff.edmg, e.x, e.z, 6); SND.dodge(); }
            else { const sh = lob(e.x, e.y + 2.2, e.z, TG.x + P.vx * 0.4, TG.z + P.vz * 0.4, false); if (sh) sh.sand = true; noise(0.2, 0.04, 700); }
          } else if (!e.shot) e.tele = 0.5 + e.t;
          if (e.t > 2.3) { e.st = "sink"; e.t = 0; }
        } else if (e.st === "sink") { e.y -= dt * 5; if (e.t > 0.5) { e.st = "under"; e.t = 0; e.cd = fr(1.4, 3); burst(e.x, heightAt(e.x, e.z) + 0.2, e.z, 12, 2.5, 0.6, 0.35, PAL.dust, 0, 8); } }
      } else if (e.type === "scorp") {
        // circles you at a short distance, then raises the tail and stings in front of it
        if (e.st === "chase") {
          e.ang += e.spin * dt * 0.6;
          const ring = attackers >= 2 ? 4.4 : 3.2, gx = TG.x - Math.sin(e.ang) * ring, gz = TG.z - Math.cos(e.ang) * ring, gdx = gx - e.x, gdz = gz - e.z, gd = Math.hypot(gdx, gdz) || 1;
          if (dist > 7) { mx = ux; mz = uz; } else { mx = gdx / gd; mz = gdz / gd; spd *= Math.min(1, gd / 2); }
          if (e.cd <= 0 && dist < 3.6 && attackers < 2 && !P.dead) { e.st = "tele"; e.t = 0; attackers++; SND.tele(e); sayOnce("scorp", "Uno scorpione delle dune! Quando alza la coda sta per pungere: scansati, e colpiscilo subito dopo."); }
        } else if (e.st === "tele") { spd = 0; e.tele = e.t / 0.6; turn = 10; if (e.t > 0.6) { e.st = "sting"; e.t = 0; e.bit = false; SND.dodge(); } }
        else if (e.st === "sting") {
          spd = 2; mx = ux; mz = uz; turn = 2;
          if (!e.bit && e.t > 0.1) { e.bit = true; const fx = e.x + Math.sin(e.yaw) * 1.2, fz = e.z + Math.cos(e.yaw) * 1.2; if (Math.hypot(TG.x - fx, TG.z - fz) < 1.5 && !P.dead) { if (TG.d) hurtTG(T.dmg * diff.edmg); else hurtPlayer(T.dmg * diff.edmg, e.x, e.z, 6); } }
          if (e.t > 0.45) { e.st = "back"; e.t = 0; e.cd = fr(1.4, 2.4); }
        } else if (e.st === "back") { mx = -ux; mz = -uz; spd = 3.5; if (e.t > 0.6) { e.st = "chase"; e.t = 0; } }
        else e.st = "chase";
      } else if (e.type === "jelly") {
        // floats towards you over land and water; when it lights up it discharges in a ring along the ground
        const gy = Math.max(heightAt(e.x, e.z), SEA.lv) + 1.7; turn = 1;
        if (e.st === "chase" || e.st === "flee") { e.st = "chase"; mx = ux; mz = uz; spd *= dist > 2.5 ? 1 : 0; e.y = damp(e.y, gy + Math.sin(e.anim * 1.6) * 0.3, 2, dt); if (e.cd <= 0 && dist < 4.6 && !P.dead) { e.st = "tele"; e.t = 0; SND.tele(e); sayOnce("jelly", "Medusa elettrica! Quando si accende sta per scaricarsi: allontanati, o salta l'onda con lo scatto."); } }
        else if (e.st === "tele") {
          spd = 0; e.tele = e.t; e.y = damp(e.y, gy + 0.6, 2, dt);
          if (Math.random() < 0.6) emit(e.x + fr(-0.8, 0.8), e.y + fr(-0.6, 0.6), e.z + fr(-0.8, 0.8), 0, 0, 0, 0.2, 0.25, 0.7, 0.6, 1, 1, 1, 0);
          if (e.t > 1.0) {
            e.st = "chase"; e.t = 0; e.cd = fr(2.6, 4); SND.over(); light(e.x, e.y, e.z, 9, 1.4, 1.0, 2.2);
            const sw = SW.find((q) => !q.on); if (sw) Object.assign(sw, { on: true, x: e.x, z: e.z, r: 0.5, max: 5.5, t: 0, hit: false, dmg: T.dmg * diff.edmg, el: true });
            burst(e.x, e.y - 0.5, e.z, 24, 5, 0.5, 0.3, [0.7, 0.6, 1], 1, 0);
          }
        }
      } else if (e.type === "plant") {
        // under the mud until you come close; then it rises, sways, and snaps at whoever comes within reach
        turn = 3; spd = 0;
        if (e.st === "under") { e.rise = 0; if (dist < 7 && !P.dead) { e.st = "rise"; e.t = 0; noise(0.4, 0.04, 400); burst(e.x, e.y + 0.2, e.z, 14, 3, 0.6, 0.4, [0.45, 0.4, 0.25], 0, 8); } continue; }
        if (e.st === "tele") { e.tele = e.t / 0.5; if (e.t > 0.5) { e.st = "snap"; e.t = 0; e.bit = false; SND.dodge(); } }
        else if (e.st === "snap") { if (!e.bit && e.t > 0.1) { e.bit = true; if (dist < 3.9 && !P.dead) hurtPlayer(T.dmg * diff.edmg, e.x, e.z, 6); } if (e.t > 0.35) { e.st = "chase"; e.t = 0; e.cd = fr(1.2, 1.8); } }
        else { e.st = "chase"; if (e.cd <= 0 && dist < 3.6 && !P.dead) { e.st = "tele"; e.t = 0; SND.tele(e); sayOnce("plant", "Una pianta carnivora! Non si sposta, ma morde chi le passa vicino: girale alla larga e colpiscila da lontano."); } }
      } else if (e.type === "toad") {
        // hops towards a spot a few metres from you, then puffs its throat and spits a ball of poison
        turn = 6;
        if (e.st === "tele") { spd = 0; e.tele = e.t / 0.6; if (e.t > 0.6) { e.st = "chase"; e.t = 0; e.cd = fr(2.4, 3.6); lob(e.x, e.y + 0.8, e.z, P.x + P.vx * 0.5, P.z + P.vz * 0.5, false); SND.throw(); } }
        else {
          if (e.st !== "hop") e.st = "chase";
          if (e.st === "chase") { spd = 0; if (e.t > 0.9) { const a = Math.atan2(e.x - P.x, e.z - P.z) + fr(-0.9, 0.9), want = dist > 9 ? dist - 5 : 6.5; e.hx = P.x + Math.sin(a) * want; e.hz = P.z + Math.cos(a) * want; e.st = "hop"; e.t = 0; }
            if (e.cd <= 0 && dist < 11 && !P.dead) { e.st = "tele"; e.t = 0; SND.tele(e); sayOnce("toad", "Un rospo sputaveleno! Il veleno lascia una pozza a terra: non restarci sopra."); } }
          else { const hx = e.hx - e.x, hz = e.hz - e.z, hd = Math.hypot(hx, hz) || 1; mx = hx / hd; mz = hz / hd; face = Math.atan2(mx, mz); if (e.t > 0.45 || hd < 0.5) { e.st = "chase"; e.t = 0; } }
        }
        e.y = heightAt(e.x, e.z) + (e.st === "hop" ? Math.sin(Math.min(1, e.t / 0.45) * Math.PI) * 1.0 : 0);
      } else if (e.type === "ray") {
        // glides in circles over the astronaut, then swoops down at him and climbs again: the blow can throw you off the edge
        spd = 0; turn = 4; const base = Math.max(P.y, heightAt(e.x, e.z));
        if (e.st === "tele") { e.tele = e.t / 0.7; e.y += dt * 1.2; face = Math.atan2(dx, dz); turn = 5; if (e.t > 0.7) { e.st = "dive"; e.t = 0; const ty = P.y + 1 - e.y, l = Math.hypot(dx, ty, dz) || 1; e.lx = dx / l; e.ly = ty / l; e.lz = dz / l; e.bit = false; SND.dodge(); } }
        else if (e.st === "dive") {
          const v = 16; e.x += e.lx * v * dt; e.y += e.ly * v * dt; e.z += e.lz * v * dt; face = Math.atan2(e.lx, e.lz); turn = 10;
          if (!e.bit && !P.dead && Math.hypot(P.x - e.x, P.z - e.z) < 1.5 && Math.abs(e.y - (P.y + 1)) < 1.5) { e.bit = true; hurtPlayer(T.dmg * diff.edmg, e.x - e.lx * 2, e.z - e.lz * 2, 9); }
          if (e.t > 0.8 || e.y < heightAt(e.x, e.z) + 0.8) { e.st = "climb"; e.t = 0; e.cd = fr(2, 3.2); }
        } else if (e.st === "climb") { e.x += e.lx * 9 * dt; e.z += e.lz * 9 * dt; e.y = damp(e.y, base + 4.5, 2.5, dt); face = Math.atan2(e.lx, e.lz); if (e.t > 1) { e.st = "chase"; e.t = 0; e.ang = Math.atan2(P.x - e.x, P.z - e.z); } }
        else {
          e.st = "chase"; e.ang += e.spin * dt * 0.55;
          const gx = TG.x - Math.sin(e.ang) * 8, gz = TG.z - Math.cos(e.ang) * 8, gdx = gx - e.x, gdz = gz - e.z, gd = Math.hypot(gdx, gdz) || 1, v = Math.min(T.spd, gd * 1.5);
          e.x += (gdx / gd) * v * dt; e.z += (gdz / gd) * v * dt; face = Math.atan2(gdx, gdz);
          e.y = damp(e.y, base + 4 + Math.sin(e.anim * 1.3) * 0.5, 2, dt);
          if (e.cd <= 0 && dist < 11 && attackers < 3 && !P.dead && !FLY.on) { e.st = "tele"; e.t = 0; SND.tele(e); sayOnce("ray", "Una razza del cielo! Quando si alza sta per buttarsi in picchiata: scansati di lato, e colpiscila mentre risale."); }
        }
      } else if (e.type === "puffer") {
        // drifts a few metres from you, swells up and blows a gust that pushes you away
        spd = 0; turn = 3; const base = Math.max(P.y, heightAt(e.x, e.z));
        if (e.st === "tele") { e.tele = e.t; face = Math.atan2(dx, dz); if (e.t > 1.0) { e.st = "blow"; e.t = 0; e.bit = false; e.lx = ux; e.lz = uz; noise(1.2, 0.05, 900, 0.6, 0, "bandpass"); } }
        else if (e.st === "blow") {
          const bx = e.lx, bz = e.lz; face = Math.atan2(bx, bz); turn = 2;
          for (let i = 0; i < 3; i++) emit(e.x + bx * 0.8, e.y, e.z + bz * 0.8, bx * fr(8, 12) + fr(-1.5, 1.5), fr(-0.5, 0.5), bz * fr(8, 12) + fr(-1.5, 1.5), 0.6, 0.3, 0.95, 0.95, 1, 0.5, 1, 0);
          const px = P.x - e.x, pz = P.z - e.z, al = px * bx + pz * bz, lat = Math.abs(px * bz - pz * bx);
          if (!P.dead && !FLY.on && al > 0 && al < 11 && lat < 1.2 + al * 0.3 && !sheltered(P.x, P.z, bx, bz)) { moveBody(P, bx * 6 * dt, bz * 6 * dt, 0.45); if (!e.bit) { e.bit = true; hurtPlayer(T.dmg * diff.edmg, e.x, e.z, 0); } }
          if (e.t > 1.3) { e.st = "chase"; e.t = 0; e.cd = fr(2.6, 3.8); }
        } else {
          e.st = "chase"; e.ang += e.spin * dt * 0.3;
          const gx = TG.x - Math.sin(e.ang) * 6.5, gz = TG.z - Math.cos(e.ang) * 6.5, gdx = gx - e.x, gdz = gz - e.z, gd = Math.hypot(gdx, gdz) || 1, v = Math.min(T.spd, gd);
          e.x += (gdx / gd) * v * dt; e.z += (gdz / gd) * v * dt; e.y = damp(e.y, base + 1.7 + Math.sin(e.anim * 1.7) * 0.35, 2, dt);
          if (e.cd <= 0 && dist < 10 && !P.dead && !FLY.on) { e.st = "tele"; e.t = 0; SND.tele(e); sayOnce("puffer", "Un soffione! Quando si gonfia sta per soffiarti contro: spostati di lato, e non stare fra lui e il bordo."); }
        }
      } else if (e.type === "spark") {
        // zigzags at you a hand above the ground; next to you it lights up and bursts
        e.y = damp(e.y, heightAt(e.x, e.z) + 1.1 + Math.sin(e.anim * 5) * 0.25, 6, dt); turn = 0;
        if (e.st !== "tele") {
          e.st = "chase"; const zz = Math.sin(e.anim * 5 + e.spin * 3) * 0.9; mx = ux + uz * zz; mz = uz - ux * zz; const l = Math.hypot(mx, mz) || 1; mx /= l; mz /= l;
          if (dist < 1.7 && !P.dead) { e.st = "tele"; e.t = 0; SND.tele(e); sayOnce("spark", "Una scintilla! Esplode quando ti arriva addosso: abbattila da lontano, o scansala con lo scatto."); }
        } else {
          spd = 2.5; mx = ux; mz = uz; e.tele = e.t / 0.4;
          if (e.t > 0.4) {
            if (Math.hypot(P.x - e.x, P.z - e.z) < 2.1 && !P.dead && P.dodgeT <= 0) hurtPlayer(T.dmg * diff.edmg, e.x, e.z);
            burst(e.x, e.y, e.z, 24, 6, 0.4, 0.3, [0.7, 0.9, 1], 1, 0); light(e.x, e.y, e.z, 8, 1, 1.4, 2.4); noise(0.2, 0.05, 2500);
            e.dead = true; e.dt = 0.55; if (e.parent) e.parent.kids--; enemyGone(e); continue;
          }
        }
        if (Math.random() < 0.3) emit(e.x, e.y, e.z, fr(-1, 1), fr(-1, 1), fr(-1, 1), 0.2, 0.15, 0.7, 0.9, 1, 1, 1, 0);
        light(e.x, e.y, e.z, 4, 0.5, 0.8, 1.4);
      } else if (e.type === "beetle") {
        // slow and heavy; when it stops, its coils light up and it discharges a ring along the ground
        turn = 3;
        if (e.st !== "tele" && e.st !== "flee") {
          e.st = "chase"; mx = ux; mz = uz; spd *= dist > 3 ? 1 : 0;
          if (e.cd <= 0 && dist < 5.5 && !P.dead) { e.st = "tele"; e.t = 0; SND.tele(e); sayOnce("beetle", "Uno scarabeo voltaico! Quando le bobine si accendono scarica un anello a terra: allontanati, o saltalo con lo scatto."); }
        } else if (e.st === "tele") {
          spd = 0; e.tele = e.t;
          if (Math.random() < 0.5) emit(e.x + fr(-0.4, 0.4), e.y + 1.6, e.z + fr(-0.4, 0.4), 0, fr(1, 2), 0, 0.3, 0.2, 0.6, 0.85, 1, 1, 1, 0);
          if (e.t > 1.0) {
            e.st = "chase"; e.t = 0; e.cd = fr(2.8, 4.2); SND.over(); light(e.x, e.y + 1, e.z, 9, 0.8, 1.2, 2.2);
            const sw = SW.find((q) => !q.on); if (sw) Object.assign(sw, { on: true, x: e.x, z: e.z, r: 0.5, max: 6, t: 0, hit: false, dmg: T.dmg * diff.edmg, el: true });
            burst(e.x, e.y + 1.2, e.z, 24, 5, 0.5, 0.3, [0.6, 0.85, 1], 1, 0);
          }
        }
      }
      if (e.st === "flee") {
        mx = -ux; mz = -uz; spd = T.spd * 1.15; face = Math.atan2(-ux, -uz);
        if (e.type === "fly" || e.type === "gmoth") e.y = damp(e.y, heightAt(e.x, e.z) + 4.5, 2, dt);
        if (e.t > 2.4) { e.st = "chase"; e.t = 0; }
      }
      // separation from the others
      if (e.type !== "eel" && e.type !== "worm") for (const o of EN) {
        if (o === e || !o.on || o.dead || o.type === "eel" || o.type === "worm") continue; const sx = e.x - o.x, sz = e.z - o.z, rr2 = T.r + o.T.r; const d2 = sx * sx + sz * sz;
        if (d2 < rr2 * rr2 && d2 > 0.0001) { const d = Math.sqrt(d2), k = ((rr2 - d) / d) * 0.5; e.x += sx * k; e.z += sz * k; }
      }
      e.vx = damp(e.vx, 0, 6, dt); e.vz = damp(e.vz, 0, 6, dt);
      if (spd > 0 && (mx || mz || e.vx || e.vz)) moveBody(e, (mx * spd + e.vx) * dt, (mz * spd + e.vz) * dt, T.r);
      if (turn) e.yaw += clamp(angDiff(e.yaw, face), -turn * dt, turn * dt);
      if (e.type !== "fly" && e.type !== "gmoth" && e.type !== "eel" && e.type !== "worm" && e.type !== "jelly" && e.type !== "spark" && e.type !== "toad" && e.type !== "ray" && e.type !== "puffer") e.y = heightAt(e.x, e.z);
      // the player cannot walk through them
      const px = P.x - e.x, pz = P.z - e.z, pr = T.r + 0.45, pd = Math.hypot(px, pz);
      if (e.type !== "fly" && e.type !== "gmoth" && e.type !== "eel" && e.type !== "worm" && e.type !== "jelly" && e.type !== "spark" && e.type !== "ray" && e.type !== "puffer" && pd < pr && pd > 0.001 && P.dodgeT <= 0) { P.x = e.x + (px / pd) * pr; P.z = e.z + (pz / pd) * pr; }
      if (e.tele > 0.3) light(e.x, e.y + T.h, e.z, 4, e.type === "spit" ? 0.4 : e.type === "jelly" ? 0.8 : 1.4, e.type === "spit" ? 1.4 : 0.5, e.type === "jelly" ? 1.6 : 0.2);
    }
  }
  function lob(x, y, z, tx, tz, big) {
    const s = ES.find((q) => !q.on); if (!s) return;
    const dx = tx - x, dz = tz - z, d = Math.hypot(dx, dz), T = clamp(d / 11, 0.55, 1.3), ty = heightAt(tx, tz) + 0.3;
    Object.assign(s, { on: true, x, y, z, vx: dx / T, vz: dz / T, vy: (ty - y + 0.5 * 16 * T * T) / T, life: 3, big, flat: false, wet: false, sand: false, glass: false });
    return s;
  }

