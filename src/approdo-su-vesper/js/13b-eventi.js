  // ---------- the events of the open planet: now and then something happens on Vesper ----------
  // meteor shower (at night: impacts to dodge, fragments with rare minerals), the caravan of the grazers
  // (a migrating herd that the swarm hunts: what reaches the other side pays), and ORA's supply capsule
  // (it falls from orbit, the swarm gets there first). One at a time; EV.next counts down while you roam.
  const EV = { k: null, t: 0, next: 200, x: 0, z: 0, n: 0, meteors: [], herd: [], hunts: 0, open: false, landed: false, fall: 0 };
  const EOBJ = { on: false, x: 0, z: 0 };
  const EV_NAMES = { meteore: "Pioggia di meteoriti", carovana: "La carovana dei brucatori", capsula: "La capsula di ORA" };
  // a free, walkable spot at distance r0..r1 from (x, z), or null
  function evSpot(x, z, r0, r1) {
    for (let k = 0; k < 40; k++) {
      const a = R() * TAU, r = fr(r0, r1), sx = x + Math.cos(a) * r, sz = z + Math.sin(a) * r;
      if (Math.abs(sx) > HALF - 12 || Math.abs(sz) > HALF - 12 || walkAt(sx, sz) < 2 || !freeAt(sx, sz, 1.2)) continue;
      if (Math.hypot(sx - Z.ship[0], sz - Z.ship[1]) < 12) continue;
      return [sx, sz];
    }
    return null;
  }
  // which event comes, by night and by day (a name twice = twice as likely), and what the capsule holds besides 15 crystals
  // and 5 of a common mineral; the numbers come from the simulated games of tools/vesper-bilancia.mjs
  const EV_KINDS = { notte: ["meteore", "meteore", "carovana", "capsula"], giorno: ["carovana", "capsula"] };
  const CAPSULE = { ti: 2, am: 2 };
  // a meteor fragment: how many of the rare mineral it holds, and how often it is titanium (else amber)
  const MET = { n: 1, ti: 0.5 };
  function startEvent(k) {
    if (!Z.open || EV.k) return false;
    Object.assign(EV, { k, t: 0, n: 0, meteors: [], herd: [], hunts: 0, open: false, landed: false, fall: 0 });
    if (k === "meteore") { say("Guarda il cielo: arriva una pioggia di meteoriti! Dove vedi un cerchio rosso a terra sta per cadere un sasso: spostati. I frammenti hanno titanio e ambra.", true); }
    else if (k === "carovana") {
      // from one side of the astronaut to the other, about 120 m
      let a = null; for (let q = 0; q < 30 && !a; q++) { const s = evSpot(P.x, P.z, 50, 60); if (!s) continue; const ex = P.x * 2 - s[0], ez = P.z * 2 - s[1]; if (Math.abs(ex) < HALF - 14 && Math.abs(ez) < HALF - 14 && walkAt(ex, ez) > 2) a = [s, [ex, ez]]; }
      if (!a) { EV.k = null; return false; }
      const [[sx, sz], [ex, ez]] = a; EV.x = ex; EV.z = ez; EV.sx = sx; EV.sz = sz; EV.len = Math.hypot(ex - sx, ez - sz);
      for (let i = 0; i < 7; i++) {
        const x = sx + fr(-4, 4), z = sz + fr(-4, 4), g = { k: "g", car: true, x, z, y: heightAt(x, z), yaw: Math.atan2(ex - sx, ez - sz), hx: x, hz: z, st: "walk", t: 1e9, tx: ex, tz: ez, spd: 0, anim: fr(0, 5), s: fr(1.05, 1.25), hp: 100, ox: fr(-3, 3), oz: fr(-3, 3) };
        ANI.push(g); EV.herd.push(g);
      }
      say(`Una carovana di brucatori migra attraverso la piana, da ${dirName(sx - P.x, sz - P.z)} verso ${dirName(ex - P.x, ez - P.z)}. Lo sciame le darà la caccia: proteggila, e quelli che arrivano dall'altra parte ti lasciano dei regali.`, true);
    } else if (k === "capsula") {
      const s = evSpot(P.x, P.z, 35, 60); if (!s) { EV.k = null; return false; }
      [EV.x, EV.z] = s; EV.fall = 4;
      say(`Ti lancio una capsula di rifornimento dall'orbita: cade a ${dirName(EV.x - P.x, EV.z - P.z)}, te l'ho segnata. Sbrigati, lo sciame la sente arrivare.`, true);
    }
    SND.rare(); return true;
  }
  function endEvent(msg) { if (msg) say(msg, true); for (const g of EV.herd) { const i = ANI.indexOf(g); if (i >= 0) ANI.splice(i, 1); } EV.k = null; EV.herd = []; EV.meteors = []; EV.next = rr(220, 340); EOBJ.on = false; }
  function evSwarm(x, z, n) { for (let i = 0; i < n; i++) { const s = evSpot(x, z, 4, 9); if (!s) continue; const e = spawnEnemy(i % 4 === 3 ? "spit" : "swarm", s[0], s[1], null); if (e) { e.st = "chase"; e.rise = 1; } } }
  const evMin = (id, n) => { const have = OW.inv[id] || 0, add = Math.max(0, Math.min(n, cap() - have)); OW.inv[id] = have + add; return add; };
  function updateEvents(dt) {
    if (!Z.open || P.dead) return;
    if (!EV.k) { EV.next -= dt; if (EV.next <= 0) { const ks = OWDAY < 0.5 ? EV_KINDS.notte : EV_KINDS.giorno; if (!startEvent(ks[(R() * ks.length) | 0])) EV.next = 30; } return; }
    EV.t += dt;
    if (EV.k === "meteore") {
      EOBJ.on = false;
      if (EV.t < 34 && (EV.n -= dt) <= 0) { EV.n = fr(1.6, 3.2); const s = evSpot(P.x, P.z, 3, 30); if (s) EV.meteors.push({ x: s[0], z: s[1], t: 0 }); }
      for (const m of EV.meteors) {
        m.t += dt; if (m.t < 2.4 || m.hit) continue;
        m.hit = true; const y = heightAt(m.x, m.z), dp = Math.hypot(P.x - m.x, P.z - m.z);
        burst(m.x, y + 0.5, m.z, 40, 7, 1.2, 0.5, [1, 0.6, 0.25], 1, 6); burst(m.x, y + 0.3, m.z, 20, 4, 1.5, 1, PAL.dust, 0, -1); light(m.x, y + 2, m.z, 16, 2, 1.1, 0.5);
        if (dp < 40) { shake = Math.max(shake, 0.5 * (1 - dp / 40)); noise(0.6, 0.06 * (1 - dp / 40), 200, 1, 0, "lowpass"); }
        if (dp < 3.5) hurtPlayer(25 * diff.edmg, m.x, m.z, 8);
        for (const e of EN) if (e.on && !e.dead && Math.hypot(e.x - m.x, e.z - m.z) < 4.5) { SPK[0] = e.x; SPK[1] = e.y + 0.6; SPK[2] = e.z; hurtEnemy(e, 80, 0, 0, SPK); }
        if (R() < 0.6) addPickup("met", m.x, m.z, null, R() < MET.ti ? MI.ti : MI.am);
      }
      EV.meteors = EV.meteors.filter((m) => m.t < 3.5);
      if (EV.t > 38) { endEvent("La pioggia di meteoriti è finita. Se trovi dei frammenti luminosi a terra, raccoglili."); addTrophy("meteore"); }
    } else if (EV.k === "carovana") {
      const alive = EV.herd.filter((g) => g.hp > 0);
      if (!alive.length) { endEvent("La carovana non ce l'ha fatta: lo sciame l'ha dispersa."); return; }
      let cx = 0, cz = 0; for (const g of alive) { cx += g.x; cz += g.z; } cx /= alive.length; cz /= alive.length;
      EOBJ.on = true; EOBJ.x = cx; EOBJ.z = cz;
      const done = 1 - Math.hypot(EV.x - cx, EV.z - cz) / EV.len;
      if (EV.hunts < 2 && done > (EV.hunts ? 0.6 : 0.25)) { EV.hunts++; evSwarm(cx, cz, 3 + era() + EV.hunts); say("Lo sciame attacca la carovana!", true); }
      for (const g of alive) {
        // the swarm close to a grazer hurts it
        for (const e of EN) if (e.on && !e.dead && e.type !== "nest" && Math.hypot(e.x - g.x, e.z - g.z) < 2.2) { g.hp -= 25 * dt; if (Math.random() < dt * 4) burst(g.x, g.y + 1.2, g.z, 4, 2, 0.4, 0.2, [1, 0.3, 0.3], 0, 2); }
        if (g.hp <= 0) { burst(g.x, g.y + 1, g.z, 20, 3, 0.8, 0.5, [0.9, 0.8, 0.6], 0, 2); const i = ANI.indexOf(g); if (i >= 0) ANI.splice(i, 1); continue; }
        if (g.st !== "flee") { g.st = "walk"; g.t = 1e9; g.tx = EV.x + g.ox; g.tz = EV.z + g.oz; }
        else if (g.t > 3) g.t = 3;
        if (Math.random() < dt * 0.4) emit(g.x, g.y + 0.2, g.z, fr(-0.5, 0.5), fr(0.3, 1), fr(-0.5, 0.5), 0.8, 0.5, PAL.dust[0], PAL.dust[1], PAL.dust[2], 0.5, 0, -0.3);
      }
      const arrived = alive.filter((g) => Math.hypot(g.x - EV.x - g.ox, g.z - EV.z - g.oz) < 4).length;
      if (arrived >= Math.ceil(alive.length * 0.7) || EV.t > 150) {
        const n = EV.t > 150 ? Math.floor(alive.length / 2) : alive.length, cr = n * 6;
        cur += cr; if (n) { evMin(["fe", "cu", "qz", "ic"][(R() * 4) | 0], n * 2); addScore(80 * n); SND.piece(); }
        endEvent(n ? `La carovana è arrivata: ${n} brucatori su 7. Ti lasciano ${cr} cristalli ◆ e un po' di minerali scavati lungo la strada.` : "La carovana si è dispersa."); if (n >= 4) addTrophy("carovana");
      }
    } else if (EV.k === "capsula") {
      EOBJ.on = !EV.open; EOBJ.x = EV.x; EOBJ.z = EV.z;
      const y = heightAt(EV.x, EV.z);
      if (!EV.landed) {
        EV.fall -= dt; if (Math.random() < 0.8) emit(EV.x + fr(-0.4, 0.4), y + 8 + EV.fall * 30, EV.z + fr(-0.4, 0.4), fr(-1, 1), fr(2, 5), fr(-1, 1), 0.6, 0.7, 1, 0.6, 0.25, 1, 1, 0);
        if (EV.fall <= 0) { EV.landed = true; burst(EV.x, y + 0.6, EV.z, 50, 6, 1.4, 0.6, [1, 0.7, 0.3], 1, 6); burst(EV.x, y + 0.3, EV.z, 30, 5, 1.5, 1.2, PAL.dust, 0, -1); const dp = Math.hypot(P.x - EV.x, P.z - EV.z); if (dp < 50) shake = Math.max(shake, 0.4 * (1 - dp / 50)); noise(0.7, 0.05, 180, 1, 0, "lowpass"); evSwarm(EV.x, EV.z, 4 + era()); }
      } else if (!EV.open) { light(EV.x, y + 2.5, EV.z, 7, 1.4, 1.0, 0.4); if (Math.hypot(P.x - EV.x, P.z - EV.z) < 12) sayOnce("capsula", "Eccola. Libera il posto dallo sciame, poi aprila."); }
      if (EV.open && EV.t > EV.openT + 6) endEvent();
      if (!EV.open && EV.t > 200) endEvent("Lo sciame ha portato via la capsula. Pazienza: ne lancerò un'altra.");
    }
  }
  // the capsule: open it when the swarm is gone
  const capsuleGuard = () => EN.some((e) => e.on && !e.dead && e.type !== "nest" && Math.hypot(e.x - EV.x, e.z - EV.z) < 14);
  function openCapsule() {
    if (EV.k !== "capsula" || !EV.landed || EV.open) return;
    if (capsuleGuard()) { say("Prima libera il posto: lo sciame è ancora qui intorno.", true); return; }
    EV.open = true; EV.openT = EV.t; const a = evMin("ti", CAPSULE.ti), am = evMin("am", CAPSULE.am), b = evMin(["cu", "qz", "ic"][(R() * 3) | 0], 5); cur += 15;
    P.gren = grenMax(); P.hp = maxHp(); SND.piece(); addScore(300, EV.x, heightAt(EV.x, EV.z) + 2, EV.z);
    burst(EV.x, heightAt(EV.x, EV.z) + 1.2, EV.z, 40, 4, 1, 0.4, [1, 0.85, 0.4], 1, -1);
    say(`Capsula aperta: 15 cristalli ◆, ${a ? a + " titanio, " : ""}${am ? am + " ambra, " : ""}${b} minerali, granate e salute al massimo.`, true); zoneSave({}); addTrophy("capsula");
  }
  function drawEvents(t) {
    if (!Z.open || !EV.k) return;
    if (EV.k === "meteore") for (const m of EV.meteors) {
      const y = heightAt(m.x, m.z);
      if (m.t < 2.4) { const k = m.t / 2.4, ms = at(m.x, y + 0.15, m.z); mS(ms, 3.5 - k * 1.5, 1, 3.5 - k * 1.5); draw(ME.ring, ms, 1, 0.25, 0.15, 0.4 + k * 0.5 + Math.sin(t * 20) * 0.1, 0, 0, 2); }
      if (m.t > 1.8 && m.t < 2.4) { const k = (m.t - 1.8) / 0.6, h = (1 - k) * 60, ms = at(m.x + (1 - k) * 25, y + h, m.z, 0); mRZ(ms, 0.4); mS(ms, 0.25, 0.25 + (1 - k) * 0.4, 0.25); draw(ME.beam, ms, 1.4, 0.7, 0.3, 0.9, 0, 0, 2); light(m.x + (1 - k) * 25, y + h, m.z, 10, 1.6, 0.9, 0.4); }
    }
    if (EV.k === "capsula") {
      const y = heightAt(EV.x, EV.z);
      if (!EV.landed) { const h = EV.fall * 30; draw(ME.crate, at(EV.x, y + h, EV.z, t * 2, 1.3), 1.2, 0.9, 0.7, 1, 0.5); light(EV.x, y + h, EV.z, 12, 1.8, 0.9, 0.4); }
      else { draw(ME.crate, at(EV.x, y - 0.1, EV.z, 0.7, 1.3), EV.open ? 0.6 : 1, EV.open ? 0.6 : 1, EV.open ? 0.6 : 1, 1, EV.open ? 0 : 0.3 + Math.sin(t * 3) * 0.2); if (!EV.open && !SHP) { const m = at(EV.x, y, EV.z); mS(m, 0.5, 1, 0.5); draw(ME.beam, m, 1, 0.8, 0.3, 0.25 + Math.sin(t * 3) * 0.06, 0, 0, 2); } }
    }
  }
