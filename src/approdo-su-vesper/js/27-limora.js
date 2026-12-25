  // =====================================================================
  // 12d. Limora: the toxic gas, the mask, the air pods, the bulbs and the Gorgo
  // =====================================================================
  // the mask filter is P.o2 (the oxygen of the open planet): it runs down slowly in the swamp air and fast in the gas;
  // air pods, lit beacons and the ship fill it again. The bulbs puff out gas until they are destroyed.
  const GAS = []; for (let i = 0; i < 24; i++) GAS.push({ on: false, x: 0, z: 0, r: 0, life: 0, t: 0, fix: false, bulb: null });
  let pods = [], bulbs = [];
  function addGas(x, z, r, life, bulb = null) { const g = GAS.find((q) => !q.on); if (g) Object.assign(g, { on: true, x, z, r, life, t: 0, fix: life <= 0, bulb }); return g; }
  // how deep in the gas a point is (0 outside, 1 in the middle of a cloud)
  function gasAt(x, z) { let k = 0; for (const g of GAS) { if (!g.on) continue; const d = Math.hypot(x - g.x, z - g.z), f = g.fix ? 1 : clamp(g.t / 1.5, 0, 1) * clamp((g.life - g.t) / 2, 0, 1); if (d < g.r) k = Math.max(k, (1 - (d / g.r) * 0.5) * f); } return k; }
  function startSwamp(fl) {
    for (const g of GAS) g.on = false;
    pods = (Z.pods || []).map((q) => ({ x: q[0], z: q[1], t: 0 }));
    for (const q of pods) addCol(q.x, q.z, 0.35, 2);
    bulbs = (Z.bulbs || []).map((q, k) => ({ x: q[0], z: q[1], id: "b" + k, max: 260 * diff.ehp, hp: fl && fl.bl && fl.bl[k] ? 0 : 260 * diff.ehp, t: fr(1, 4), hit: 0, woke: false, die: fl && fl.bl && fl.bl[k] ? 9 : 0 }));
    for (const b of bulbs) if (b.hp > 0) { b.col = addCol(b.x, b.z, 1.4, 3); addGas(b.x, b.z, 7, 0, b); }
    for (const q of Z.gas || []) addGas(q[0], q[1], q[2], 0);
    if (Z.swamp) P.o2 = 100;
  }
  function hurtBulb(b, dmg) {
    if (b.hp <= 0) return; b.hp -= dmg; b.hit = 0.12; SND.hit(); if (!b.woke) { b.woke = true; activateGroup(b.id); }
    if (b.hp <= 0) {
      b.die = 0.01; if (b.col) b.col.on = false; SND.boom(); shake = Math.max(shake, 0.6); burst(b.x, heightAt(b.x, b.z) + 1.5, b.z, 60, 8, 1.2, 0.8, [0.7, 1, 0.3], 0, 2); addScore(300, b.x, heightAt(b.x, b.z) + 3, b.z);
      for (const g of GAS) if (g.on && g.bulb === b) { g.fix = false; g.life = 3; g.t = 1.5; }
      const n = bulbs.filter((q) => q.hp <= 0).length;
      say(n < bulbs.length ? `Bulbo distrutto: ${n} su ${bulbs.length}.` : "L'ultimo bulbo è scoppiato! Il gas si dirada.", true); zoneSave({});
    }
  }
  function updateSwamp(dt) {
    if (!Z.swamp) return;
    // the clouds: puffs of green fog drifting up, a few at a time, only near the camera
    for (const g of GAS) {
      if (!g.on) continue; g.t += dt; if (!g.fix && g.t > g.life) { g.on = false; continue; }
      if (Math.hypot(g.x - cam.x, g.z - cam.z) > 70) continue;
      const f = g.fix ? 1 : clamp(g.t / 1.5, 0, 1) * clamp((g.life - g.t) / 2, 0, 1), n = g.r * g.r * 0.016 * f;
      for (let i = 0; i < n || (i === 0 && Math.random() < n); i++) {
        const a = fr(0, TAU), r = Math.sqrt(Math.random()) * g.r, x = g.x + Math.cos(a) * r, z = g.z + Math.sin(a) * r, y = Math.max(heightAt(x, z), SEA.lv);
        emit(x, y + fr(0.1, 1.4), z, fr(-0.3, 0.3), fr(0.1, 0.4), fr(-0.3, 0.3), fr(2.5, 4), fr(2, 3.4), 0.42, 0.58, 0.14, 0.5, 0, 0);
      }
    }
    for (const q of pods) {
      q.t = Math.max(0, q.t - dt);
      if (q.t <= 0) { light(q.x, heightAt(q.x, q.z) + 1.8, q.z, 4, 0.4, 0.9, 1); if (!P.dead && Math.hypot(P.x - q.x, P.z - q.z) < 2.2 && P.o2 < 96) { P.o2 = 100; q.t = 22; SND.pick(); burst(q.x, heightAt(q.x, q.z) + 1.8, q.z, 20, 3, 0.6, 0.35, [0.7, 1, 1], 1, 0); sayOnce("podUse", "Maschera ricaricata! La bolla ricresce fra un po'."); } }
    }
    for (const b of bulbs) {
      b.hit = Math.max(0, b.hit - dt);
      if (b.die > 0) { b.die += dt; continue; }
      const y = heightAt(b.x, b.z); light(b.x, y + 2.6, b.z, 7, 0.6, 1.2, 0.3);
      if (!b.woke && Math.hypot(P.x - b.x, P.z - b.z) < 14) { b.woke = true; activateGroup(b.id); sayOnce("bulb", "Un bulbo del miasma! Sparagli: è grosso, ma non si difende da solo."); }
      b.t -= dt; if (b.t <= 0) { b.t = fr(5, 8); burst(b.x, y + 2.8, b.z, 20, 3, 1.4, 1.2, [0.6, 0.85, 0.3], 0, -1); noise(0.6, 0.03, 300); }
    }
    // the mask
    if (!P.dead && state === "play") {
      const near = Math.hypot(P.x - Z.ship[0], P.z - Z.ship[1]) < 8 || beacons.some((q) => q.on && Math.hypot(q.x - P.x, q.z - P.z) < 4) || built.some((q) => q.d.id === "filter" && q.on && Math.hypot(q.x - P.x, q.z - P.z) < 5);
      const gas = gasAt(P.x, P.z), slow = (difficulty === "facile" ? 1.4 : difficulty === "difficile" ? 0.75 : 1) * (1 + qB("o2"));
      if (near) P.o2 = Math.min(100, P.o2 + 30 * dt);
      else P.o2 = Math.max(0, P.o2 - dt * (100 / (160 * slow) + gas * 100 / (9 * slow)));
      if (gas > 0.2) sayOnce("gasIn", "Sei nel gas: la maschera si consuma in fretta. Esci dalla nebbia verde!");
      if (P.o2 < 25 && P.o2 > 0) sayOnce("maskLow", "Filtro quasi finito! Cerca una pianta con la bolla d'aria, un faro acceso o la navetta.");
      if (P.o2 <= 0) { hurtPlayerDot((4 + gas * 8) * dt); sayOnce("maskOut", "Filtro finito: respiri il gas e ti fa male. Corri a ricaricare la maschera!"); }
    }
  }
  function bulbBolt(ox, oy, oz, b) {
    for (const q of bulbs) if (q.hp > 0 && segPoint(ox, oy, oz, b.x, b.y, b.z, q.x, heightAt(q.x, q.z) + 1.4, q.z) < 1.5) { hurtBulb(q, b.dmg); burst(b.x, b.y, b.z, 6, 3, 0.3, 0.25, [0.7, 1, 0.3]); return true; }
    return false;
  }
  function drawSwamp() {
    if (!Z.swamp) return;
    const t = clock;
    for (const q of pods) {
      const y = heightAt(q.x, q.z), k = q.t > 0 ? 1 - q.t / 22 : 1, ready = q.t <= 0;
      const m = at(q.x, y, q.z, 0, 1); mS(m, 1, 0.75 + 0.25 * k, 1);
      draw(ME.pod, m, ready ? 0.7 : 0.45, ready ? 1 : 0.55, ready ? 1.1 : 0.5, 1, ready ? 0.8 + Math.sin(t * 3) * 0.2 : 0.05);
    }
    for (const b of bulbs) {
      if (b.die > 1.2) continue;
      const y = heightAt(b.x, b.z), pul = 1 + Math.sin(t * 2.4 + b.x) * 0.05 + b.hit * 0.8, d = b.die > 0 ? 1 + b.die * 1.5 : 1, m = at(b.x, y - 0.2, b.z, b.x); mS(m, pul * d, pul / Math.sqrt(d), pul * d);
      draw(ME.bulb, m, 1 + b.hit * 4, 1, 1, 1, 0.6 + Math.sin(t * 2.4 + b.x) * 0.25 + b.hit * 3);
    }
  }
  function drawGasGlow() {
    if (!Z.swamp) return;
    for (const g of GAS) { if (!g.on) continue; const f = g.fix ? 1 : clamp(g.t / 1.5, 0, 1) * clamp((g.life - g.t) / 2, 0, 1), m = at(g.x, Math.max(heightAt(g.x, g.z), SEA.lv) + 0.12, g.z); mS(m, g.r, 1, g.r); draw(ME.disc, m, 0.3, 0.45, 0.08, 0.1 * f, 0, 0, 2); }
  }

