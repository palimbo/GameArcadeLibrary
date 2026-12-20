  // ---------- the helper drone: once the ice caves are done, the drone follows the astronaut everywhere ----------
  // it flies behind the right shoulder, scans the area now and then (secrets, pieces of the ship, the veins you need)
  // and shoots the swarm when you are in trouble: low on health or with creatures close around you
  const BUD = { on: false, x: 0, y: 0, z: 0, yaw: 0, shot: 0, flash: 0, tx: 0, ty: 0, tz: 0, scanT: 6, ring: 0, rx: 0, rz: 0, pings: [] };
  const budOK = () => OW.done.includes(2) || (ZI === 2 && !!drone && drone.st === "done");
  function startBuddy() {
    BUD.on = budOK(); BUD.pings = []; BUD.scanT = 6; BUD.ring = 0; BUD.flash = 0;
    BUD.x = P.x - Math.sin(P.yaw) * 1.5; BUD.z = P.z - Math.cos(P.yaw) * 1.5; BUD.y = P.y + 2.3; BUD.yaw = P.yaw;
  }
  function buddyScan() {
    const found = [];
    const add = (x, z, label, col, alive) => { if (Math.hypot(x - P.x, z - P.z) < 55 && !BUD.pings.some((q) => Math.hypot(q.x - x, q.z - z) < 2)) found.push({ x, z, label, col, alive, t: 40 }); };
    for (const q of PK) if (q.on && q.kind === "rare") add(q.x, q.z, "un cristallo raro", "#e888ff", () => q.on && q.kind === "rare");
    if (crate && !crate.open) add(crate.x, crate.z, "una cassa di potenziamenti", "#ffd27a", () => crate && !crate.open);
    if (piece && piece.on) add(piece.x, piece.z, "il pezzo della navetta", "#7ef0d8", () => piece && piece.on);
    if (Z.open) {
      const want = OW.task && OW.task.k === "porta" && (OW.inv[OW.task.m] || 0) < OW.task.n ? OW.task.m : "ti";
      let best = null, bd = 55; for (const v of veins) { if (v.hp <= 0 || MIN[v.m].id !== want) continue; const d = Math.hypot(v.x - P.x, v.z - P.z); if (d < bd) { bd = d; best = v; } }
      if (best) add(best.x, best.z, "una vena di " + MIN[best.m].name, MIN[best.m].col, () => best.hp > 0);
    }
    BUD.ring = 0.01; BUD.rx = P.x; BUD.rz = P.z; tone(1200, 0.25, "sine", 0.02);
    if (!found.length) return;
    BUD.pings.push(...found); if (BUD.pings.length > 5) BUD.pings.splice(0, BUD.pings.length - 5);
    say(`Il drone ha trovato ${found.map((q) => q.label).join(", ")}: te l'ho segnato sulla bussola.`);
  }
  function updateBuddy(dt) {
    if (!BUD.on) {
      if (!budOK()) return;
      BUD.on = true; if (drone) { BUD.x = drone.x; BUD.y = drone.y; BUD.z = drone.z; }
      sayOnce("buddy", "Il drone ha finito qui, ma non lo lascio indietro: d'ora in poi ti segue ovunque. Ogni tanto scansiona i dintorni, e se sei nei guai ti copre.");
    }
    if (P.dead) return;
    const a = P.yaw - 2.5, fx = P.x + Math.sin(a) * 1.7, fz = P.z + Math.cos(a) * 1.7;
    if (Math.hypot(BUD.x - P.x, BUD.z - P.z) > 30) { BUD.x = fx; BUD.z = fz; BUD.y = P.y + 2.3; }
    BUD.x = damp(BUD.x, fx, 2.5, dt); BUD.z = damp(BUD.z, fz, 2.5, dt);
    BUD.y = damp(BUD.y, Math.max(heightAt(BUD.x, BUD.z) + 1.2, P.y + 2.2) + Math.sin(clock * 2.1) * 0.12, 3, dt);
    BUD.shot -= dt; BUD.flash -= dt;
    let tgt = null, bd = 15, near = 0;
    for (const e of EN) {
      if (!e.on || e.dead || e.st === "rise") continue;
      const d = Math.hypot(e.x - P.x, e.z - P.z); if (d < 10) near++;
      if (d < bd) { bd = d; tgt = e; }
    }
    const trouble = P.hp < maxHp() * 0.5 || near >= 2;
    let face = P.yaw;
    if (tgt && trouble) {
      face = Math.atan2(tgt.x - BUD.x, tgt.z - BUD.z);
      if (BUD.shot <= 0) {
        BUD.shot = 0.6; BUD.flash = 0.08; BUD.tx = tgt.x; BUD.ty = tgt.y + 0.5; BUD.tz = tgt.z;
        const dx = tgt.x - BUD.x, dz = tgt.z - BUD.z, l = Math.hypot(dx, dz) || 1;
        SPK[0] = BUD.tx; SPK[1] = BUD.ty; SPK[2] = BUD.tz; hurtEnemy(tgt, 7 * (1 + 0.15 * up.dmg) * (tgt.type === "armor" ? 0.4 : 1), (dx / l) * 0.4, (dz / l) * 0.4, SPK);
        tone(fr(900, 1000), 0.05, "square", 0.012);
        sayOnce("budFight", "Il drone ti copre le spalle!");
      }
    }
    BUD.yaw += angDiff(BUD.yaw, face) * Math.min(1, dt * 5);
    BUD.scanT -= dt; if (BUD.scanT <= 0) { BUD.scanT = 15; buddyScan(); }
    if (BUD.ring > 0) { BUD.ring += dt / 1.4; if (BUD.ring >= 1) BUD.ring = 0; }
    for (let i = BUD.pings.length - 1; i >= 0; i--) { const q = BUD.pings[i]; q.t -= dt; if (q.t <= 0 || !q.alive() || Math.hypot(q.x - P.x, q.z - P.z) < 2.5) BUD.pings.splice(i, 1); }
  }
  // ---------- the drone of the ice caves ----------
  function hurtDrone(d) {
    if (!drone || drone.st === "down" || drone.st === "done") return;
    drone.hp -= d * 0.8; drone.hitT = 0.15; burst(drone.x, drone.y, drone.z, 5, 3, 0.4, 0.3, [1, 0.7, 0.3]);
    sayOnce("droneHit", "Il drone viene attaccato! Tienili lontani da lui.");
    if (drone.hp <= 0) { drone.st = "down"; drone.t = 0; score = Math.max(0, score - 150); SND.die(); burst(drone.x, drone.y, drone.z, 24, 5, 0.9, 0.4, [1, 0.6, 0.2]); say("Drone a terra! Si riavvia tra poco. Proteggilo."); }
  }
  function updateDrone(dt) {
    const d = drone; if (!d) return; d.t += dt; d.hitT = Math.max(0, (d.hitT || 0) - dt);
    const W = Z.drone.wp, gy = heightAt(d.x, d.z);
    d.y = damp(d.y, gy + (d.st === "down" ? 0.5 : 1.7 + Math.sin(clock * 2.3) * 0.15), 4, dt);
    light(d.x, d.y, d.z, 9, 0.3, 1.1, 1.1);
    if (d.st === "down") { if (d.t > 6) { d.st = "wait"; d.hp = d.max * 0.6; say("Drone di nuovo in linea."); } return; }
    if (d.st === "done") return;
    const near = Math.hypot(P.x - d.x, P.z - d.z) < 10 && !P.dead;
    if (d.st === "cut") {
      const w = ice[d.cut]; w.melt = Math.min(1, w.melt + dt / 9);
      d.yaw = damp(d.yaw, Math.atan2(w.x - d.x, w.z - d.z), 5, dt);
      if (Math.random() < 0.6) emit(lerp(d.x, w.x, 0.95) + fr(-1, 1), d.y + fr(-0.5, 1.5), lerp(d.z, w.z, 0.95) + fr(-1, 1), fr(-2, 2), fr(0, 3), fr(-2, 2), 0.6, 0.25, 0.6, 0.9, 1, 1, 1, 3);
      light(w.x, d.y, w.z, 6, 0.5, 1.2, 1.6);
      if (w.melt >= 1) { w.on = false; for (const c of w.cols) c.on = false; d.st = "wait"; burst(w.x, d.y, w.z, 40, 6, 1.0, 0.5, [0.7, 0.9, 1], 0, 10); SND.boom(); d.wp++; say("Muro aperto! Avanti."); zoneSave({}); }
      return;
    }
    if (d.wp >= W.length - 1) { d.st = "done"; say("Il drone ha aperto la strada fino in fondo. Ottimo lavoro!"); return; }
    if (Z.drone.cuts[d.wp] !== undefined && ice[Z.drone.cuts[d.wp]].on) { d.st = "cut"; d.cut = Z.drone.cuts[d.wp]; d.t = 0; say("Il drone taglia il ghiaccio. Ci vorrà qualche secondo: copriti le spalle!"); return; }
    if (!near) { d.st = "wait"; return; }
    d.st = "move";
    const w = W[d.wp + 1], dx = w[0] - d.x, dz = w[1] - d.z, l = Math.hypot(dx, dz);
    d.yaw = damp(d.yaw, Math.atan2(dx, dz), 4, dt);
    if (l < 0.3) { d.wp++; } else { const s = Math.min(l, 2.7 * dt); d.x += (dx / l) * s; d.z += (dz / l) * s; }
  }

