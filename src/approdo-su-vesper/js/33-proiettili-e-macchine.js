  // =====================================================================
  // 14. Projectiles, pickups and the zone's machines
  // =====================================================================
  function segPoint(ax, ay, az, bx, by, bz, px, py, pz) {
    const dx = bx - ax, dy = by - ay, dz = bz - az, l2 = dx * dx + dy * dy + dz * dz;
    let t = l2 ? ((px - ax) * dx + (py - ay) * dy + (pz - az) * dz) / l2 : 0; t = clamp(t, 0, 1);
    const qx = ax + dx * t - px, qy = ay + dy * t - py, qz = az + dz * t - pz; return Math.sqrt(qx * qx + qy * qy + qz * qz);
  }
  const SPK = [0, 0, 0];
  function updateBolts(dt) {
    for (const b of BO) {
      if (!b.on) continue;
      const ox = b.x, oy = b.y, oz = b.z, sp = 46 * dt;
      b.x += b.dx * sp; b.y += b.dy * sp; b.z += b.dz * sp; b.life -= dt;
      if (b.life <= 0) { b.on = false; continue; }
      if (Math.random() < 0.5) emit(b.x, b.y, b.z, 0, 0, 0, 0.18, 0.28, 0.4, 0.9, 1, 0.8, 1, 0);
      let hit = false;
      for (const e of EN) {
        if (!e.on || e.dead || hidden(e)) continue;
        const T = e.T, cy = e.y + T.h * 0.5;
        // horizontal test with a generous vertical band, so low creatures are easy to hit
        const d = segPoint(ox, 0, oz, b.x, 0, b.z, e.x, 0, e.z);
        const band = e.type === "fly" || e.type === "gmoth" ? 1.3 : T.h + 1.1;
        if (d < T.r + 0.2 && b.y > e.y - 0.6 && b.y < cy + band) {
          SPK[0] = b.x; SPK[1] = b.y; SPK[2] = b.z;
          if (e.type === "armor" && e.st !== "stun") {
            const back = b.dx * Math.sin(e.yaw) + b.dz * Math.cos(e.yaw);
            if (back < 0.25) { SND.clank(); burst(b.x, b.y, b.z, 6, 4, 0.25, 0.2, [1, 1, 0.7], 1, 5); if (!seen.armorClank) { seen.armorClank = 1; sayOnce("armor", "Davanti è blindato! Giragli intorno, o fallo caricare a vuoto: resta stordito."); } hit = true; break; }
          }
          if (e.type === "crab" && e.st !== "lunge" && e.st !== "back" && b.dx * Math.sin(e.yaw) + b.dz * Math.cos(e.yaw) < -0.45) {
            SND.clank(); burst(b.x, b.y, b.z, 5, 3, 0.25, 0.2, [1, 0.9, 0.7], 1, 5); hurtEnemy(e, b.dmg * 0.3, b.dx * 0.3, b.dz * 0.3, null);
            sayOnce("crabBlock", "Le chele parano i colpi! Giragli intorno, o colpiscila mentre attacca."); hit = true; break;
          }
          hurtEnemy(e, b.dmg, b.dx, b.dz, SPK); hit = true; break;
        }
      }
      if (!hit && boss.on && !boss.dead && !boss.under && boss.st !== "rise") {
        for (let i = 0; i < 3 && !hit; i++) if (boss.sacs[i].on) { bossPoint(SAC_POS[i][0], SAC_POS[i][1], SAC_POS[i][2], _bp); if (segPoint(ox, oy, oz, b.x, b.y, b.z, _bp[0], _bp[1], _bp[2]) < 1.25) { hurtBoss(i, b.dmg); burst(b.x, b.y, b.z, 5, 3, 0.3, 0.25, [1, 0.9, 0.4]); hit = true; } }
        if (!hit) { bossPoint(CORE_POS[0], CORE_POS[1], CORE_POS[2], _bp); if (segPoint(ox, oy, oz, b.x, b.y, b.z, _bp[0], _bp[1], _bp[2]) < 1.3 && boss.open > 0) { hurtBoss(3, b.dmg); burst(b.x, b.y, b.z, 6, 3, 0.3, 0.25, [1, 0.4, 0.5]); hit = true; } }
        if (!hit && inBossBody(b.x, b.y, b.z)) { SND.clank(); burst(b.x, b.y, b.z, 5, 4, 0.25, 0.2, [1, 1, 0.7]); hit = true; if (!seen.bossArmor) { seen.bossArmor = 1; say(boss.phase === 1 ? "Corazza! Mira alle sacche luminose: due sui fianchi, una sulla schiena." : "Il cuore è chiuso: aspetta che si scopra."); } }
      }
      if (!hit && LEV.on) hit = levBolt(ox, oy, oz, b);
      if (!hit && NB.on) hit = nbBolt(ox, oy, oz, b);
      if (!hit && bulbs.length) hit = bulbBolt(ox, oy, oz, b);
      if (!hit && GG.on) hit = ggBolt(ox, oy, oz, b);
      if (!hit && VL.on) hit = vlBolt(ox, oy, oz, b);
      if (!hit && DV.on) hit = dvBolt(ox, oy, oz, b);
      if (!hit && CO.on) hit = coBolt(ox, oy, oz, b);
      if (!hit && FA.on) hit = faBolt(ox, oy, oz, b);
      if (!hit && prisms.length) hit = prismBolt(ox, oy, oz, b);
      if (!hit && fires.length) hit = brazierBolt(ox, oy, oz, b);
      if (!hit && shrines.length) hit = shrineBolt(ox, oy, oz, b);
      if (!hit) {
        const gy = heightAt(b.x, b.z);
        if (b.y < gy || b.y > ceilAt(b.x, b.z)) { hit = true; burst(b.x, Math.max(b.y, gy + 0.1), b.z, 4, 2, 0.4, 0.3, PAL.dust, 0, 6); }
        else for (let i = 0; i < cols.length; i++) { const c = cols[i]; if (!c.on) continue; const dx = b.x - c.x, dz = b.z - c.z; if (dx * dx + dz * dz < c.r * c.r && b.y < gy + c.h) { hit = true; burst(b.x, b.y, b.z, 4, 3, 0.25, 0.2, [0.7, 1, 1], 1, 5); break; } }
      }
      if (hit) b.on = false;
    }
  }
  function updateShots(dt) {
    for (const s of ES) {
      if (!s.on) continue;
      if (s.flat) { // a crystal shard of the Mother: flies flat over the ground
        s.x += s.vx * dt; s.z += s.vz * dt; s.life -= dt; s.y = heightAt(s.x, s.z) + 1.1;
        if (Math.random() < 0.4) emit(s.x, s.y, s.z, 0, 0.3, 0, 0.3, 0.25, 1, 0.5, 0.9, 0.8, 1, 0);
        light(s.x, s.y, s.z, 3, 1.2, 0.4, 1.1);
        if (!P.dead && Math.hypot(s.x - P.x, s.z - P.z) < 0.8 && s.y > P.y - 0.2 && s.y < P.y + 2.1) { hurtPlayer(9 * diff.edmg, s.x - s.vx, s.z - s.vz, 3); s.on = false; burst(s.x, s.y, s.z, 10, 3, 0.4, 0.3, [1, 0.5, 0.9], 1, 6); continue; }
        if (s.life <= 0 || walkAt(s.x, s.z) < 0.2 || ARENA.pil.some((p) => p.on && p.up > 0.4 && Math.hypot(p.x - s.x, p.z - s.z) < 1.6)) { s.on = false; burst(s.x, s.y, s.z, 6, 2.5, 0.4, 0.25, [1, 0.5, 0.9], 1, 6); }
        continue;
      }
      s.vy -= 16 * dt; s.x += s.vx * dt; s.y += s.vy * dt; s.z += s.vz * dt; s.life -= dt;
      if (s.glass) { if (Math.random() < 0.7) emit(s.x, s.y, s.z, 0, 0.5, 0, 0.4, 0.35, 0.8, 0.75, 1.2, 0.8, 1, 0); light(s.x, s.y, s.z, 3.5, 0.8, 0.7, 1.4); }
      else if (s.sand) { if (Math.random() < 0.8) emit(s.x, s.y, s.z, 0, 0.5, 0, 0.5, s.big ? 0.7 : 0.45, PAL.dust[0], PAL.dust[1] * 0.9, PAL.dust[2] * 0.75, 0.8, 0, 2); light(s.x, s.y, s.z, 3.5, 1.2, 0.8, 0.35); }
      else if (s.wet) { if (Math.random() < 0.7) emit(s.x, s.y, s.z, 0, 0.5, 0, 0.4, s.big ? 0.7 : 0.4, 0.55, 0.9, 1, 0.8, 1, 0); light(s.x, s.y, s.z, 3.5, 0.3, 0.9, 1.3); }
      else { if (Math.random() < 0.6) emit(s.x, s.y, s.z, 0, 0.5, 0, 0.4, s.big ? 0.6 : 0.35, 0.4, 1, 0.3, 0.8, 1, 0);
      light(s.x, s.y, s.z, 3.5, 0.4, 1.2, 0.3); }
      const gy = heightAt(s.x, s.z);
      if (!P.dead && Math.hypot(s.x - P.x, s.z - P.z) < (s.big ? 1.1 : 0.85) && s.y > P.y - 0.2 && s.y < P.y + 2.1) { hurtPlayer((s.big ? 14 : 11) * diff.edmg, s.x - s.vx, s.z - s.vz, 3); s.on = false; burst(s.x, s.y, s.z, 10, 3, 0.5, 0.35, s.glass ? [0.8, 0.75, 1.2] : s.sand ? PAL.dust : s.wet ? [0.6, 0.9, 1] : [0.5, 1, 0.3], 1, 6); continue; }
      if (drone && drone.st !== "down" && Math.hypot(s.x - drone.x, s.z - drone.z) < 1 && Math.abs(s.y - drone.y) < 1) { hurtDrone(10 * diff.edmg); s.on = false; continue; }
      if (s.glass && (s.y <= gy || s.life <= 0)) { s.on = false; burst(s.x, gy + 0.2, s.z, 14, 3.5, 0.6, 0.3, [0.8, 0.75, 1.2], 1, 9); tone(1800 + Math.random() * 1500, 0.2, "sine", 0.012, 0, 0.6); continue; }
      if (s.sand && (s.y <= gy || s.life <= 0)) { s.on = false; burst(s.x, gy + 0.2, s.z, 18, 3.5, 0.7, 0.45, PAL.dust, 0, 9); noise(0.2, 0.03, 600); continue; }
      if (s.wet && (s.y <= Math.max(gy, SEA.lv) || s.life <= 0)) { s.on = false; burst(s.x, Math.max(gy, SEA.lv) + 0.2, s.z, 16, 3.5, 0.6, 0.4, [0.7, 0.95, 1], 0, 9); noise(0.2, 0.03, 900); continue; }
      if (s.y <= gy || s.life <= 0) {
        s.on = false; burst(s.x, gy + 0.2, s.z, 12, 3, 0.6, 0.4, [0.5, 1, 0.3], 1, 6); noise(0.15, 0.025, 1500);
        const u = PU.find((q) => !q.on); if (u) Object.assign(u, { on: true, x: s.x, z: s.z, r: s.big ? 1.8 : 1.4, t: 0 });
      }
    }
    for (const u of PU) if (u.on) { u.t += dt; if (u.t > 3.2) u.on = false; else if (Math.random() < 0.15) emit(u.x + fr(-u.r, u.r) * 0.7, heightAt(u.x, u.z) + 0.1, u.z + fr(-u.r, u.r) * 0.7, 0, fr(0.4, 1), 0, 0.8, 0.3, 0.4, 1, 0.3, 0.8, 1, 0); }
    for (const s of SW) {
      if (!s.on) continue; s.t += dt; s.r = 0.5 + s.max * smooth(0, 0.7, s.t);
      const d = Math.hypot(P.x - s.x, P.z - s.z);
      if (!s.hit && Math.abs(d - s.r) < 1.1 && P.y - heightAt(P.x, P.z) < 0.6) { s.hit = true; hurtPlayer(s.dmg, s.x, s.z, 10); }
      if (s.t > 0.8) s.on = false;
    }
  }
  function updateGrenades(dt) {
    for (const g of GR) {
      if (!g.on) continue; g.t += dt;
      g.vy -= 20 * dt; g.x += g.vx * dt; g.y += g.vy * dt; g.z += g.vz * dt;
      emit(g.x, g.y, g.z, 0, 0.3, 0, 0.3, 0.25, 1, 0.6, 0.2, 1, 1, 0);
      const gy = heightAt(g.x, g.z);
      let boom = g.y <= gy + 0.1 || g.t > 3;
      if (!boom) for (const e of EN) if (e.on && !e.dead && !hidden(e) && Math.hypot(e.x - g.x, e.z - g.z) < e.T.r + 0.3 && g.y < e.y + e.T.h + 0.5) { boom = true; break; }
      if (boom) { g.on = false; explode(g.x, Math.max(g.y, gy), g.z); }
    }
  }
  function updatePickups(dt) {
    for (const p of PK) {
      if (!p.on) continue; p.t += dt;
      const gy = heightAt(p.x, p.z);
      if (p.vy || p.y > gy + 0.01) { p.vy -= 14 * dt; p.y += p.vy * dt; if (p.y <= gy) { p.y = gy; p.vy = 0; } }
      const dx = P.x - p.x, dz = P.z - p.z, d = Math.hypot(dx, dz);
      if (P.dead) continue;
      const magR = p.kind === "rare" ? 1.6 : 3.4;
      if (d < magR || p.mag) { p.mag = true; const s = Math.min(d, (8 + p.t * 2) * dt); p.x += (dx / (d || 1)) * s; p.z += (dz / (d || 1)) * s; p.y = damp(p.y, P.y + 0.9, 6, dt); }
      if (d < 0.8) {
        p.on = false;
        if (p.kind === "cry") { cur += p.val; zoneCr += p.val; addScore(5); SND.pick(); burst(p.x, p.y + 0.5, p.z, 6, 2, 0.4, 0.25, crysCol(), 1, -1); if (p.id) collected.add(p.id); if (!seen.cry) { seen.cry = 1; say("Cristalli! Valgono punti, e al faro diventano potenziamenti."); } }
        else if (p.kind === "rare") { cur += p.val; zoneCr += p.val; SND.rare(); collected.add(p.id); burst(p.x, p.y + 0.8, p.z, 20, 3, 0.8, 0.35, [1, 0.9, 0.5], 1, -1); foundSecret(p.x, p.y + 1, p.z); }
        else if (p.kind === "orb") { P.hp = Math.min(maxHp(), P.hp + p.val); SND.pick(); burst(P.x, P.y + 1, P.z, 10, 2, 0.5, 0.3, [0.4, 1, 0.5], 1, -2); }
        else if (p.kind === "gnd") { P.gren = Math.min(grenMax(), P.gren + 1); SND.pick(); }
        else if (p.kind === "met") { const m = MIN[p.val], n = evMin(m.id, MET.n); cur += 3; SND.rare(); burst(p.x, p.y + 0.6, p.z, 14, 2.5, 0.6, 0.3, hex(m.col), 1, -1); popup(p.x, p.y + 1.4, p.z, `+${n} ${m.name} · +3 ◆`); sayOnce("met", "Un frammento di meteorite: dentro c'erano minerali rari e qualche cristallo."); }
      }
    }
  }
  const crysCol = () => (AZ === 2 ? [0.5, 0.85, 1] : AZ === 4 ? [1, 0.4, 0.4] : [0.35, 1, 0.9]);

  function updateZoneObjects(dt) {
    for (const b of beacons) { b.t += dt; if (b.broken) { if (Math.random() < dt * 1.5) burst(b.x + fr(-0.3, 0.3), heightAt(b.x, b.z) + 2.6, b.z + fr(-0.3, 0.3), 4, 3, 0.4, 0.15, [1, 0.8, 0.4], 1, 6); continue; } if (b.on) light(b.x, heightAt(b.x, b.z) + 3, b.z, 9, 0.4, 1.2, 1.3); else light(b.x, heightAt(b.x, b.z) + 3, b.z, 4, 1.0, 0.35, 0.25); }
    for (const p of pylons) {
      if (p.charging) {
        const near = Math.hypot(P.x - p.x, P.z - p.z) < 15;
        if (near && !P.dead) p.charge = Math.min(1, p.charge + dt / 10);
        if (Math.random() < 0.5) emit(p.x + fr(-1, 1), heightAt(p.x, p.z) + fr(0.5, 5), p.z + fr(-1, 1), 0, fr(1, 3), 0, 0.8, 0.3, 0.5, 1, 0.9, 1, 1, 0);
        if (!near && !seen.pyFar) { seen.pyFar = 1; say("Il pilone si carica solo se gli resti vicino!"); }
        if (p.charge >= 1) {
          p.charging = false; p.on = true; SND.beacon(); addScore(150, p.x, heightAt(p.x, p.z) + 6, p.z); burst(p.x, heightAt(p.x, p.z) + 5, p.z, 40, 5, 1, 0.5, [0.5, 1, 0.9]);
          const n = pylons.filter((q) => q.on).length;
          if (n === 3) { barrier.on = false; for (const c of barrier.cols) c.on = false; say("Tre piloni su tre: la barriera è giù!", true); zoneSave({}); }
          else say(`Pilone attivo: ${n} su 3.`);
        }
      }
      if (p.on || p.charging) light(p.x, heightAt(p.x, p.z) + 4.5, p.z, 10, 0.3, 1.3 * Math.max(p.charge, 0.3), 1.1 * Math.max(p.charge, 0.3));
    }
    if (barrier) { barrier.fade = damp(barrier.fade, barrier.on ? 1 : 0, 2, dt); if (barrier.fade > 0.05) light(barrier.x, heightAt(barrier.x, barrier.z) + 2, barrier.z + 1, 8, 0.8 * barrier.fade, 0.4 * barrier.fade, 1.4 * barrier.fade); }
    updateDrone(dt); updateBuddy(dt); mapReveal(dt); updateLenses(dt);
    for (const w of ice) if (w.on || w.melt < 1) light(w.x, heightAt(w.x, w.z) + 2, w.z, 6, 0.2, 0.6, 1.0);
    if (pads.length) {
      for (let i = 0; i < pads.length; i++) {
        const p = pads[i], inside = Math.hypot(P.x - p.x, P.z - p.z) < 1.4 && !P.dead;
        p.glow = damp(p.glow, p.lit ? 1 : 0, 5, dt);
        if (inside && !p.inside && !door.open) {
          for (const k of [i - 1, i, i + 1]) { const q = pads[(k + 4) % 4]; q.lit = !q.lit; }
          SND.pad(); sayOnce("pad", "Ogni pedana cambia la sua luce e quelle accanto. Le luci vanno in cerchio.");
          if (pads.every((q) => q.lit)) { door.open = true; for (const c of door.cols) c.on = false; SND.piece(); addScore(400, door.x, heightAt(door.x, door.z) + 4, door.z); shake = 0.4; zoneSave({}); }
        }
        p.inside = inside;
        const a = Math.atan2(p.x, p.z - 18), lx = p.x + Math.sin(a) * 2.6, lz = p.z + Math.cos(a) * 2.6;
        if (p.lit) light(lx, heightAt(lx, lz) + 3.2, lz, 8, 1.5, 1.0, 0.4);
      }
    }
    updateRuins(dt); updateShrines(dt);
    if (door) { door.t = damp(door.t, door.open ? 1 : 0, 1.2, dt); if (door.open && door.t < 0.95 && Math.random() < 0.6) emit(door.x + fr(-3.5, 3.5), heightAt(door.x, door.z) + 0.2, door.z + 0.6, fr(-1, 1), fr(0.5, 2), fr(0, 1), 1, 0.7, 0.7, 0.6, 0.5, 0.8, 0, 1); }
    if (crate) crate.t += dt;
    for (const q of shells) {
      q.lid = damp(q.lid, q.open ? 1 : shellWet(q) ? 0 : 0.12, q.open ? 2 : 3, dt); q.t += dt;
      const gy = heightAt(q.x, q.z);
      if (!q.open) light(q.x, gy + 1.3, q.z, 7, 0.4, 1.1, 1.2);
    }
    if (piece && piece.on) light(piece.x, heightAt(piece.x, piece.z) + 1.3, piece.z, 7, 0.6, 1.3, 1.2);
    // the wind: a gentle breeze, gusts now and then, much stronger in a storm
    const gust = 0.6 + 0.4 * Math.sin(clock * 0.37) * Math.sin(clock * 0.13 + 1), wk = Z.cave ? 0 : (gust + storm.k * 2.2) * (PAL.wind === undefined ? 1 : PAL.wind);
    WIND[0] = 0.8 * wk; WIND[1] = 0.6 * wk;
    if (Z.sky && GUST.k > 0) { WIND[0] += GUST.x * GUST.k * 2.5; WIND[1] += GUST.z * GUST.k * 2.5; } // the plants bend in the gusts of Zefira
    // sandstorms on the plain: every couple of minutes the dust rises for a while, then settles
    if (PAL.storms && state === "play") {
      storm.t -= dt;
      if (storm.t <= 0) { if (storm.on) { storm.on = false; storm.t = rr(80, 150); } else { storm.on = true; storm.t = rr(18, 26); say("Arriva una tempesta di sabbia: si vede poco, resta vicino al sentiero."); } }
    } else if (!PAL.storms && !Z.dune) storm.on = false;
    storm.k = damp(storm.k, storm.on ? 1 : 0, 0.6, dt);
    if (storm.k > 0.05) for (let i = 0; i < Math.round(storm.k * 6); i++) {
      const x = cam.x + fr(-16, 16), z = cam.z + fr(-16, 16), y = heightAt(x, z) + fr(0.1, 4), c = PAL.dust;
      emit(x, y, z, 7 + fr(0, 4), fr(-0.3, 0.4), 5 + fr(0, 3), 1.4, fr(0.4, 1.1), c[0] * 0.9, c[1] * 0.8, c[2] * 0.7, 0.35 * storm.k, 0, 0);
    }
    // ambient particles around the camera: dust, spores, snow, pollen, embers
    if (Z.open && state === "play") OW.day += dt / DAY;
    const n = Z.sea ? 1 : AZ === 1 ? 3 : 2;
    for (let i = 0; i < n; i++) {
      const x = cam.x + fr(-22, 22), z = cam.z + fr(-22, 22), y = heightAt(x, z) + fr(0.2, AZ === 2 ? 7 : 5), c = PAL.dust;
      if (AZ === 1) emit(x, y, z, fr(-0.2, 0.2), fr(0.1, 0.4), fr(-0.2, 0.2), 5, 0.22, 0.5, 1, 0.8, 0.9, 1, 0);
      else if (AZ === 2) emit(x, y + (Z.open ? 0 : 2), z, fr(-0.2, 0.2), -fr(0.3, 0.7), fr(-0.2, 0.2), 6, 0.14, 0.8, 0.9, 1, 0.9, 1, 0);
      else if (AZ === 4) emit(x, y, z, fr(-0.4, 0.4), fr(0.5, 1.2), fr(-0.4, 0.4), 4, 0.18, 1, 0.5, 0.2, 1, 1, 0);
      else if (Z.storm) emit(x, y, z, fr(1.5, 3), fr(-0.1, 0.3), fr(-0.5, 0.5), 4, 0.1, 0.6, 0.85, 1, 0.8, 1, 0);
      else if (Z.sea) emit(x, Math.max(heightAt(x, z), SEA.lv) + fr(0.2, 1.5), z, fr(0.2, 0.6), fr(-0.05, 0.1), fr(-0.2, 0.2), 5, 0.1, Z.swamp ? 0.8 : 0.5, 1, Z.swamp ? 0.35 : 0.95, 0.6, 1, 0);
      else emit(x, y, z, fr(0.2, 0.6), fr(-0.05, 0.1), fr(-0.2, 0.2), 6, 0.16, c[0], c[1], c[2], 0.5, 0, 0);
    }
    if (ZK === 4 && Z.ship) { const s = Z.ship; emit(s[0] + fr(-1, 1), heightAt(s[0], s[1]) + 1.5, s[1] - 4.5, fr(-0.4, 0.4), fr(0.5, 1), fr(-1.5, -0.5), 0.9, 0.5, 0.4, 0.9, 1, 1, 1, 0); }
    if ((ZI === 0 || Z.open) && Z.ship && Math.random() < 0.4) { const s = Z.ship; emit(s[0] - 2 + fr(-1, 1), heightAt(s[0], s[1]) + 1.5, s[1] - 2, fr(-0.3, 0.3), fr(1.5, 2.5), fr(-0.3, 0.3), 3, 1.6, 0.3, 0.27, 0.27, 0.5, 0, -0.3); }
  }

