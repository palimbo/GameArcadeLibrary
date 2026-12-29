  // =====================================================================
  // 22. Loop
  // =====================================================================
  let lastT = performance.now(), fAvg = 16, slowT = 0, FIN = false, NOADAPT = false;
  const STATS = { n: 0, js: 0, jsMax: 0, upd: 0, rnd: 0, gap: 0 };
  function frame(now) {
    const raw = Math.max(0, now - lastT), dt = Math.min(0.05, raw / 1000); lastT = now;
    const t0 = performance.now();
    if (state === "play") update(dt);
    else { clock += dt; if (state === "menu") { cam.yaw += dt * 0.12; menuCam(dt); } }
    titleT += dt;
    const t1 = performance.now();
    if (gl && PAL) { render(); if (FIN) gl.finish(); }
    drawHud();
    musicTick();
    const t2 = performance.now();
    if (state === "play") {
      STATS.n++; STATS.js += t2 - t0; STATS.jsMax = Math.max(STATS.jsMax, t2 - t0); STATS.upd += t1 - t0; STATS.rnd += t2 - t1; STATS.gap += raw;
      // weak devices: lower the 3D resolution a step when frames come slowly for a while
      fAvg = fAvg * 0.95 + raw * 0.05;
      // first the multisampling goes, then (after a step of resolution) the sun shadows, then more resolution
      const canStep = FX.msaa > 1 || (FX.sh && resK < 0.8) || resK > 0.55;
      if (fAvg > 26 && canStep && !NOADAPT) {
        slowT += dt;
        if (slowT > 2) { slowT = 0; fAvg = 16; if (FX.msaa > 1) { FX.msaa = 0; FX.w = 0; } else if (FX.sh && resK < 0.8) FX.sh = false; else { resK *= 0.85; resize(); } }
      } else slowT = 0;
    }
    requestAnimationFrame(frame);
  }
  // the title screen: the astronaut next to the wreck, the camera turning slowly
  function menuCam(dt) {
    if (!gl) return;
    P.dead = false; P.spd = 0; AIM.on = false; nLI = 0;
    updateZoneObjects(dt); updateParticles(dt);
    const s = Math.sin(cam.yaw), c = Math.cos(cam.yaw);
    mLookAt(VM, P.x - s * 7, P.y + 2.6, P.z - c * 7, P.x, P.y + 1.3, P.z);
    mPersp(PMx, portrait ? 1.2 : 0.95, W / H, 0.1, 400); mMul(VP, PMx, VM); mInvert(IVP, VP);
    cam.x = P.x - s * 7; cam.y = P.y + 2.6; cam.z = P.z - c * 7; cam.tx = P.x; cam.tz = P.z;
  }

  // a hook for the automatic tests (only with #prova in the address)
  if (/prova/.test(location.hash)) {
    window.VESPER = {
      get s() { return { bc: beacons.map((q) => q.on), dcd: P.dodgeCd, py: P.y, cy: cam.yaw, pads: pads.map((q) => q.lit), charging: pylons.some((q) => q.charging), state, zone: ZI, step: stepI, score, cur, lives, hp: P.hp, x: P.x, z: P.z, yaw: P.yaw, dead: P.dead, t: zoneT, obj: { ...OBJ }, secrets, kills, hurt: zoneHurt, up: { ...up }, heat: P.heat, over: P.over, msg: msgCur, act: hint, gren: P.gren, boss: boss.on ? { yaw: boss.yaw, st: boss.st, open: boss.open, phase: boss.phase, core: boss.core, sacs: boss.sacs.map((q) => q.hp), x: boss.x, z: boss.z, dead: boss.dead } : null, drone: drone ? { st: drone.st, wp: drone.wp, hp: drone.hp } : null }; },
      enemies() { return EN.filter((e) => e.on && !e.dead).map((e) => ({ type: e.type, x: e.x, z: e.z, y: e.y, hp: e.hp, st: e.st, group: e.group, chips: e.chips })); },
      shots() { return ES.filter((q) => q.on).map((q) => ({ x: q.x, z: q.z, y: q.y, vx: q.vx, vz: q.vz })).concat(boss.on && (boss.st === "slamT" || boss.st === "emergeT") ? [{ x: boss.tx, z: boss.tz, y: 0, slam: true }] : []).concat(ARENA.vents.filter((v) => v.on).map((v) => ({ x: v.x, z: v.z, y: 0, slam: true }))).concat(SW.filter((q) => q.on).map((q) => ({ x: q.x, z: q.z, r: q.r, wave: true }))); },
      pickups() { return PK.filter((p) => p.on).map((p) => ({ kind: p.kind, x: p.x, z: p.z, id: p.id })); },
      walk: (x, z) => walkAt(x, z),
      proj(x, y, z) { if (!project(x, y, z)) return null; const r = stage.getBoundingClientRect(); return [r.left + SP[0] / W * r.width, r.top + SP[1] / H * r.height]; },
      actNow() { return P.dead ? "" : actLabel(nearestAct()); },
      set bot(f) { BOT = f; }, get bot() { return BOT; },
      sim(sec) { const n = Math.round(sec * 60); for (let i = 0; i < n && state === "play"; i++) { update(1 / 60); } },
      go(z, opt = {}) { startGame("new"); startZone(z, null); titleT = 9; if (opt.step) { stepI = opt.step; } if (opt.x !== undefined) { P.x = opt.x; P.z = opt.z; P.y = heightAt(P.x, P.z); cam.snap = true; } if (opt.yaw !== undefined) { P.yaw = opt.yaw; cam.yaw = opt.yaw; } },
      boss(ph = 1) { if (Z.boss) { startBoss(); boss.st = "walk"; boss.y = heightAt(boss.x, boss.z); if (ph >= 2) { for (const s of boss.sacs) { s.on = false; s.hp = 0; } bossPhase(2); } if (ph >= 3) { boss.core = boss.coreMax * PH3 - 1; bossPhase(3); } if (ph >= 4) { boss.core = boss.coreMax * PH4 - 1; bossPhase(4); } boss.st = "walk"; } },
      bs() { return { phase: boss.phase, st: boss.st, core: boss.core, coreMax: boss.coreMax, open: boss.open, under: boss.under, x: boss.x, z: boss.z, dead: boss.dead, pil: ARENA.pil.filter((p) => p.on).map((p) => ({ x: p.x, z: p.z, up: p.up })), vents: ARENA.vents.filter((v) => v.on).length, lava: ARENA.lava, shards: ES.filter((q) => q.on && q.flat).length }; },
      bset(o) { Object.assign(boss, o); },
      spawn(type, x, z) { const e = spawnEnemy(type, x, z, null); if (e) { e.st = "chase"; e.rise = 1; } },
      cam(yaw, lock) { cam.yaw = yaw; if (lock !== undefined) cam.lockYaw = lock; cam.snap = true; },
      say(s) { say(s, true); },
      sq() { const q = qCur(), st = q && qSt(q); return { cur: q && q.id, st: st && Object.assign({}, st), label: q ? qLabel(q) : "", obj: Object.assign({}, QOBJ), all: Object.assign({}, OW.sq || {}), lines: questLines().map((l) => l.txt), bon: { hp: qB("hp"), gren: qB("gren"), sh: qB("sh"), dmg: qB("dmg"), arm: qB("arm") } }; },
      sqSet(o) { OW.sq = o; QRT.id = null; },
      sqAt(id, s) { const q = QI[id], st = q.steps[s]; return st.t === "raccogli" ? st.at.map(qAt) : qAt(st.at); },
      sqMine() { return EN.filter((e) => e.on && !e.dead && e.sq).map((e) => ({ type: e.type, x: e.x, z: e.z, sq: e.sq })); },
      crew() { const o = {}; for (const id in CRT) { const c = CRT[id]; o[id] = { mode: c.mode, x: c.x, z: c.z, hx: c.hx, hz: c.hz, wait: c.wait, inRov: c.inRov, label: c.mode === "home" ? crewLabel(c) : "" }; } return o; },
      crewTalk(id) { crewTalk(CRT[id]); return msgQ.length ? msgQ[msgQ.length - 1] : msgCur; },
      sqIntro() { const q = qCur(); QRT.id = q && q.id; QRT.s = -1; QRT.introT = 0; msgQ.length = 0; },
      zdata() { return { half: HALF, start: Z.start, ship: Z.ship, cr: Z.crystals.map((c) => [c[0], c[1], c[2], walkAt(c[0], c[1]), Math.round(heightAt(c[0], c[1]) * 10) / 10, Z.open ? bioAt(c[0], c[1]) : -1]), rares: Z.rares, beacons: Z.beacons, sites: Z.sites && Z.sites.map((q) => [q.z, q.x, q.zz]), shrines: Z.shrines && Z.shrines.map((q) => [q.x, q.z]), steps: Z.steps.map((q) => q.t) }; },
      mouse(nx, ny) { mouseNX = nx; mouseNY = ny; mouseIn = true; },
      audio() { return { ctx: audioCtx && audioCtx.state, theme: MU.key, want: MU.want, fight: MU.fight, notes: MU.notes, step: stepKind(), last: lastStep, music: musicOn, sfx: sfxOn, voices: Object.keys(VOICE), themes: Object.keys(THEMES), types: Object.keys(ET), vol: musBus && musBus.gain.value, wantT: MU.wantT, fade: MU.fade, t: audioCtx && audioCtx.currentTime }; },
      stepAt(x, z) { P.x = x; P.z = z; P.y = heightAt(x, z); return stepKind(); },
      pan: (x, z) => panOf(x, z),
      themeOf(z) { return THEMES["z" + z] ? "z" + z : null; },
      stats() { const n = STATS.n || 1; return { frames: STATS.n, jsAvg: STATS.js / n, jsMax: STATS.jsMax, updAvg: STATS.upd / n, rndAvg: STATS.rnd / n, gapAvg: STATS.gap / n, glW: canvas.width, glH: canvas.height }; },
      finish(on) { FIN = on; },
      fullRes() { resK = 1; NOADAPT = true; resize(); },
      pitch(p) { cam.lock = p !== null; if (p !== null) cam.pitch = p; },
      resetStats() { STATS.n = 0; STATS.js = 0; STATS.jsMax = 0; STATS.upd = 0; STATS.rnd = 0; STATS.gap = 0; },
      give(o) { Object.assign(up, o.up || {}); if (o.cur !== undefined) cur = o.cur; if (o.lives !== undefined) lives = o.lives; if (o.hp !== undefined) P.hp = o.hp; if (o.inv) P.inv = o.inv; },
      setLives(n) { lives = n; },
      touch(on) { touchMode = on; },
      zoom(k) { camZoom = k; cam.snap = true; },
      see(on) { seeThrough = on; },
      view() { return { yaw: cam.yaw, pitch: cam.pitch, zoom: ORB.zoom, x: P.x, z: P.z, shots: BO.filter((b) => b.on).length }; },
      complete() { zoneComplete(); },
      storm(on) { storm.on = on; storm.t = 30; if (on) storm.k = 1; },
      day(t) { OW.day = t; },
      veins() { return veins.map((v) => ({ x: v.x, z: v.z, m: MIN[v.m].id, hp: v.hp })); },
      msg() { return [msgCur, ...msgQ].filter(Boolean).join(" | "); },
      drain(i, day) { const v = veins[i]; v.hp = 0; v.col.on = false; OW.mined[v.id] = day; },
      inv() { return Object.assign({}, OW.inv); },
      mining(on) { mining = on; },
      give2(inv) { OW.inv = Object.assign(OW.inv || {}, inv); },
      shop(tab) { openShop(0); if (tab) { shopTab = tab; shopMenu(); } return { suit: suitOf().id, suits: [...(OW.suits || [])], inv: Object.assign({}, OW.inv), lives, cur }; },
      build(t, x, z, r, o) { addBuilt(Object.assign({ t, x, z, r: r || 0 }, o || {})); saveBase(); },
      built() { return built.map((b) => ({ t: b.d.id, x: b.x, z: b.z, on: b.on, l: b.l, u: b.u })); },
      upgrade() { upgrade(); },
      dismantle() { dismantle(); },
      bru(id) { if (id) bruUpgrade(id); return { up: Object.assign({}, OW.bru || {}), shop: bruShop(), dmg: boltDmg(), heat: heatPer(), maxHp: maxHp(), inv: Object.assign({}, OW.inv) }; },
      recycle(to) { recycle(to); return Object.assign({}, OW.inv); },
      openBruno() { openBruno(); return state; },
      machines() { return built.map((b) => ({ t: b.d.id, x: b.x, z: b.z, hp: b.hp, broken: !!b.broken, on: b.on })); },
      hurtMachine(i, n) { hurtMachine(built[i], n); },
      bruFix() { bruRepair(); return Object.assign({}, OW.inv); },
      raidNow() { raidT = 0; },
      raid(t) { if (t !== undefined) raidT = t; return { t: raidT, a: raidA, pin: MAP.pin && [MAP.pin.x, MAP.pin.z] }; },
      fin(on) { OW.fin = on ? 1 : 0; },
      post(id) { postAct(id); return { msg: msgQ.length ? msgQ[msgQ.length - 1] : msgCur, pin: MAP.pin && [MAP.pin.x, MAP.pin.z], post: Object.assign({}, OW.post || {}), inv: Object.assign({}, OW.inv), state }; },
      meal(id) { cookMeal(id); return { meal: OW.meal && Object.assign({}, OW.meal), maxHp: maxHp(), dmg: boltDmg() }; },
      defK() { return defK(); },

      zones() { return ZONES.length; },
      // the Arena of the Echoes: o sets fields of its state (round, st, t...) before reading it
      arena(o) {
        if (o) Object.assign(ARN, o);
        const c = ARN.champ;
        return { z: AR_Z, open: arOpen(), on: ARN.on, st: ARN.st, round: ARN.round, won: ARN.won, best: arBest(), b: Object.assign({}, ARN.b), gifts: [...ARN.gifts], pick: ARN.pick && ARN.pick.map((g) => g.k),
          q: ARN.q.length, alive: ARN.on ? arAlive() : 0, cr: ARN.cr, min: Object.assign({}, ARN.min), s0: ARN.s0, champ: c && c.on && !c.dead ? { type: c.type, hp: c.hp, max: c.max, r: c.T.r } : null, label: OBJ.label };
      },
      arTypes(n) { return arTypes(n); },
      arQueue(n) { return arQueue(n); },
      arPick(i) { arPick(i); },
      event(k) { return startEvent(k); },
      ev() { return { k: EV.k, t: EV.t, next: EV.next, x: EV.x, z: EV.z, landed: EV.landed, open: EV.open, herd: EV.herd.filter((g) => g.hp > 0).length, meteors: EV.meteors.length, hunts: EV.hunts }; },
      evSet(o) { Object.assign(EV, o); },
      era(n) { if (n !== undefined) { OW.era = n; } return { era: era(), name: ERE[era()].name, maxL: maxLv(), tower: eraTower() }; },
      rover() { return { here: ROV.here, on: ROV.on, x: ROV.x, z: ROV.z, v: ROV.v, nos: ROV.nos, up: Object.assign({}, OW.rovUp || {}) }; },
      rovUp(o) { OW.rovUp = Object.assign({}, o); ROV.nos = rovS("nos") ? rovS("nos").tank : 0; },
      ship() { return Z.ship ? [Z.ship[0], Z.ship[1]] : null; },
      journey(o = {}) {
        if (o.reach !== undefined) OW.reach = o.reach;
        if (o.zone !== undefined) { startZone(o.zone, null); titleT = 9; }
        if (o.to !== undefined) travelTo(o.to);
        const a = nearestAct();
        return { reach: OW.reach || 0, zi: ZI, open: !!Z.open, base: (OW.base || []).length, done: [...OW.done], here: travelHere(), act: a ? a.kind : null, state };
      },
      roofTop(x, z) { return roofTop(x, z); },
      comfort() { return { n: comfort(), tier: cmfTier(), maxHp: maxHp() }; },
      tro(id) { if (id) addTrophy(id); return trophies().map((q) => q.id); },
      eraNeeds() { return eraNeeds(era() + 1); },
      diary() { return { log: (OW.log || []).map((e) => Object.assign({}, e)), next: diaryNext() }; },
      placeNow() { placeReq = true; },
      // the rules of the economy, for the simulated games of tools/vesper-bilancia.mjs (the bot reads the real tables and calls the real checks)
      rules() {
        return {
          BLD, BI, MLV, ERE, ROVUP, CMF, CAP, DAY, TASK_MIN, FIX, MIN, MI, ROMAN, EV_KINDS, CAPSULE, MET, SHOP_MIN, SUITS,
          veins: Z.veins || [], sites: (Z.sites || []).map((q) => ({ z: q.z, x: q.x, zz: q.zz, par: ZONES[q.z].par, cr: (ZONES[q.z].crystals || []).reduce((a, c) => a + c[2], 0) })),
          nests: (Z.nests || []).map((id) => groups[id] && [groups[id].def.x, groups[id].def.z]),
          shrines: (Z.shrines || []).map((q) => ({ k: q.k, x: q.x, z: q.z })), SHRINE,
          lvCost, costOf, nextLv, eraNeeds, comfort, cmfTier, cap, era, maxLv, isMachine, trophies, rovCost,
          built: () => built, add: (o) => addBuilt(o), save: () => saveBase(), clear: () => { for (const b of built) for (const c of b.cols) c.on = false; built = []; saveBase(); },
        };
      },
      talk() { const b = built.find((q) => q.d.id === "ant"); if (b) oraTalk(b); return { pin: MAP.pin && [MAP.pin.x, MAP.pin.z], day: OW.antDay, msg: msgQ.length ? msgQ[msgQ.length - 1] : msgCur }; },
      ghost(id, r, yaw) { const aim = AIM.on; if (yaw !== undefined) { AIM.on = false; P.yaw = yaw; } placing = BI[id]; placeR = r || 0; ghostAt(); placing = null; AIM.on = aim; return Object.assign({}, GH); },
      energy() { return Object.assign({}, energy); },
      o2() { return P.o2; },
      buddy() { return { on: BUD.on, x: BUD.x, y: BUD.y, z: BUD.z, pings: BUD.pings.map((q) => q.label) }; },
      scan() { buddyScan(); },
      done(d) { OW.done = d; },
      animal(i, o) { Object.assign(ANI[i], o); },
      animals() { return ANI.map((a) => ({ k: a.k, x: a.x, z: a.z, y: a.y, st: a.st, clip: a.clip })); },
      doors() { return built.filter((b) => b.d.id === "door").map((b) => b.open); },
      task() { return OW.task ? Object.assign({ label: taskLabel() }, OW.task) : null; },
      newTask() { OW.task = null; newTask(); return OW.task; },
      nests() { return { all: Z.nests || [], done: OW.nests || [], at: (Z.nests || []).map((id) => groups[id] && [groups[id].def.x, groups[id].def.z]) }; },
      shrines() { return shrines.map((s) => ({ k: s.k, x: s.x, z: s.z, yaw: s.yaw, g: s.g, done: s.done, dec: s.dec, a: s.a, cool: s.cool, ring: s.ring % 4, read: s.read, bio: bioAt(s.x, s.z), walk: walkAt(s.x, s.z), stones: s.k === 1 ? [0, 1, 2, 3].map((j) => shrStone(s, j).slice(0, 2)) : null, tab: s.k === 2 ? shrAt(s, -2.6, 2.4) : null, pad: s.k === 2 ? shrAt(s, 0, 3.2) : null })); },
      shrineSet(i, o) { Object.assign(shrines[i], o); },
      beacons() { return beacons.map((b) => ({ x: b.x, z: b.z, on: b.on, broken: !!b.broken })); },
      act() { interact(); },
      nuke() { for (const e of EN) if (e.on && !e.dead) hurtEnemy(e, 1e5, 0, 0, [e.x, e.y + 0.5, e.z]); },
      place(x, z, yaw, pitch, zoom) { P.x = x; P.z = z; P.y = heightAt(x, z); P.yaw = yaw || 0; cam.yaw = yaw || 0; cam.snap = true; cam.lock = pitch !== undefined && pitch !== null; if (cam.lock) cam.pitch = pitch; camZoom = zoom || 1; },
      map() { const n = 120, o = []; for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const x = (i / n - 0.5) * 2 * HALF, z = (j / n - 0.5) * 2 * HALF; o.push([walkAt(x, z), heightAt(x, z), bioAt(x, z)]); } return o; },
      ow(done) { OW.done = done || []; startZone(OWI, null); titleT = 9; },
      next() { nextZone(); },
      sea() { return { lv: SEA.lv, k: tideK(), rising: SEA.rising, depth: SEA.lv - P.y }; },
      tide(t) { SEA.t = t; updateTide(0); },
      shells() { return shells.map((q) => ({ x: q.x, z: q.z, open: q.open, wet: shellWet(q) })); },
      lev(ph = 1) { if (!Z.lev) return; startLev(); LEV.st = "idle"; LEV.hy = SEA.lv + 8.5; if (ph >= 2) { for (const g of LEV.gills) { g.on = false; g.hp = 0; } levPhase(2); } if (ph >= 3) { LEV.core = LEV.coreMax * LEV_PH3 - 1; levPhase(3); } LEV.st = "idle"; LEV.t = 0; },
      ls() { return { on: LEV.on, phase: LEV.phase, st: LEV.st, core: LEV.core, coreMax: LEV.coreMax, open: LEV.open, under: LEV.under, hx: LEV.hx, hy: LEV.hy, hz: LEV.hz, ax: LEV.ax, az: LEV.az, tx: LEV.tx, tz: LEV.tz, dead: LEV.dead, gills: LEV.gills.map((g) => g.on), wave: LEV.wave.on ? LEV.wave.r : 0, gey: LEV.gey.filter((g) => g.on).length }; },
      lset(o) { Object.assign(LEV, o); },
      levParts() { const o = []; levParts((i, p) => o.push([i, p[0], p[1], p[2]])); return o; },
      hitLev(i, d) { hurtLev(i, d); },
      end() { finishAdventure(); },
      secret(k) { const S = SECRET[k]; return { z: S.z, open: secretOpen(k), won: secretWon(k), n: SECRET.length, zone: ZI, name: Z.name, step: stepI, steps: Z.steps.map((q) => q.t), reach: Z.secret !== undefined ? [Z.steps[2].x, Z.steps[2].z] : null, ehp: diff.ehp, edmg: diff.edmg, count: diff.count }; },
      lift() { return { on: LIFT.on, t: LIFT.t, y: LIFT.y, gy: LIFT.gy, pitch: LIFT.pitch, ship: !!liftShip(), astro: !(LIFT.on && LIFT.t > LT.cut) }; },
      skip() { liftSkip(); },
      ruins() { return { runes: runes.map((r) => ({ x: r.x, z: r.z, read: r.read, dec: r.dec })), fires: fires.map((f) => ({ x: f.x, z: f.z, g: f.g, lit: f.lit })), firesN, fireMiss, rings: rings.map((r, k) => ({ x: r.x, z: r.z, i: r.i, top: ringTop(k) })), portal: portal && { x: portal.x, z: portal.z, open: portal.open }, step: Z.steps[stepI] && Z.steps[stepI].t, door: door && door.open }; },
      openDoor() { if (door) { door.open = true; door.t = 1; for (const c of door.cols) c.on = false; } },
      toStep(t) { const k = Z.steps.findIndex((q) => q.t === t); if (k >= 0) { stepI = k; stepEnter(); } },
      fire(g) { const f = fires.find((q) => q.g === g); if (f) lightFire(f); },
      openShells() { for (const q of shells) q.open = true; },
      storm() { return { on: STORM.on, bolts: STORM.bolts.filter((b) => b.on).length, rods: rods.map((r) => ({ x: r.x, z: r.z, on: r.on, full: r.full, charge: r.charge, cool: r.cool })), shelters: shelters.length }; },
      strike(x, z, w) { return !!strike(x, z, w); },
      fillRods() { for (const r of rods) { r.full = true; r.on = false; } },
      nb() { const B = NB; return { on: B.on, dead: B.dead, phase: B.phase, st: B.st, open: B.open, x: B.x, y: B.y, z: B.z, cores: B.cores.map((c) => Math.round(c.hp)) }; },
      sky() { return { fly: FLY.on, wind: GUST.st, calm: GUST.calm, safe: [SAFE.x, SAFE.z], anchors: anchors.map((a) => [a.on, !!(a.wall && a.wall.on)]), vents: vents.length }; },
      litAnchors() { for (const a of anchors) { if (a.wall) a.wall.on = false; if (!a.on) lightAnchor(a); } },
      gust() { GUST.calm = false; GUST.st = "calm"; GUST.t = 99; },
      vl() { const V = VL; return { on: V.on, dead: V.dead, phase: V.phase, st: V.st, open: V.open, x: V.x, y: V.y, z: V.z, lan: V.lan.map((q) => Math.round(q.hp)), heart: Math.round(V.heart) }; },
      vlOpen() { if (VL.on) { VL.open = 5; VL.st = "tired"; VL.t = 0; } },
      hitVl(i, d) { hurtVelara(i, d); },
      dune() { return { t: DES.t, day: DES.dayK, storm: DES.storm, stormOn: storm.on, hot: P.hot, shade: inShade(P.x, P.z), slow: sandSlow(P), mirrors: mirrors.map((m) => ({ x: m.x, z: m.z, st: m.st, dig: m.dig })), drifts: drifts.map((d) => [d.x, d.z, d.r]), shades: shades.length, stones: stones.map((q) => [q.x, q.z, q.hit]) }; },
      dset(o) { if (o.hot !== undefined) P.hot = o.hot; if (o.t !== undefined) DES.t = o.t; if (o.storm !== undefined) { DES.storm = o.storm; DES.stT = o.storm ? 20 : 99; } },
      digAll() { for (const m of mirrors) if (m.st !== "on") mirrorOn(m); },
      dv() { const V = DV; return { on: V.on, dead: V.dead, phase: V.phase, st: V.st, open: V.open, x: V.x, y: V.y, z: V.z, mouth: V.mouth, sacs: V.sacs.map((q) => Math.round(q.hp)), core: Math.round(V.core), body: DSP.map((p) => [p[0], p[1], p[2]]), parts: (() => { const o = []; dvParts((i, p) => o.push([i, p[0], p[1], p[2]])); return o; })() }; },
      dvSet(o) { Object.assign(DV, o); },
      dvOpen() { if (DV.on) { DV.open = 5; DV.st = "stun"; DV.t = 0; DV.y = heightAt(DV.x, DV.z) + 0.9; } },
      hitDv(i, d) { hurtDivo(i, d); },
      lux() { return { prisms: prisms.map((p) => ({ x: p.x, z: p.z, dir: p.dir, sol: p.sol, k: p.k, lit: p.lit })), gates: lgates.map((g) => ({ x: g.x, z: g.z, open: g.open, ch: g.ch })), segs: LUX.segs.length, hits: LUX.hits.map((h) => [h.kind, Math.round(h.x * 10) / 10, Math.round(h.z * 10) / 10]), heart: heartC ? heartC.on : null, res: RES.st, spikes: rspikes.filter((s) => s.on).length }; },
      ceil(x, z) { return ceilAt(x, z); },
      luxSolve(k) { for (const p of prisms) if (p.k === k && p.sol >= 0) p.dir = p.sol; },
      luxSet(i, d) { prisms[i].dir = d; },
      turn(i) { prisms[i].cd = 0; turnPrism(prisms[i]); },
      bolt(x, y, z, tx, ty, tz) { const b = BO.find((q) => !q.on); const dx = tx - x, dy = ty - y, dz = tz - z, l = Math.hypot(dx, dy, dz); Object.assign(b, { on: true, x, y, z, dx: dx / l, dy: dy / l, dz: dz / l, life: 0.85, dmg: 20 }); },
      res(st, t) { RES.st = st; RES.t = t; },
      co() { const V = CO; return { on: V.on, dead: V.dead, phase: V.phase, st: V.st, open: V.open, charge: V.charge, x: V.x, z: V.z, plates: V.plates.map((q) => (q.on ? Math.round(q.hp) : 0)), heart: Math.round(V.heart), parts: (() => { const o = []; coParts((i, p) => o.push([i, p[0], p[1], p[2]])); return o; })() }; },
      coSet(o) { Object.assign(CO, o); },
      hitCo(i, d) { hurtColosso(i, d); },
      // Astrea: the lenses of the plain, the Heart of the Lighthouse and the end of the journey
      ast() { return { z: AST_Z, open: astOpen(), won: astWon(), zone: ZI, name: Z.name, step: stepI, steps: Z.steps.map((q) => q.t), lenses: alens.map((q) => ({ x: q.x, z: q.z, on: q.on, charging: q.charging, charge: q.charge })), obj: OBJ.label }; },
      lightLenses(n) { for (const q of alens.slice(0, n === undefined ? 7 : n)) { q.on = true; q.charging = false; q.charge = 1; } },
      fa() { const V = FA; return { on: V.on, dead: V.dead, phase: V.phase, st: V.st, open: V.open, y: V.y, beams: V.beams, bw: V.bw, bk: V.bk, lens: V.lens.map((q) => (q.on ? Math.round(q.hp) : 0)), heart: Math.round(V.heart), heartMax: Math.round(V.heartMax), strikes: V.strikes.length, len: V.beams ? faBeamLen(faBeamA(0)) : 0, parts: (() => { const o = []; faParts((i, p) => o.push([i, p[0], p[1], p[2]])); return o; })() }; },
      faSet(o) { Object.assign(FA, o); },
      hitFa(i, d) { hurtFaro(i, d); },
      beamLen(a) { return faBeamLen(a); },
      swamp() { return { o2: P.o2, gas: gasAt(P.x, P.z), pods: pods.map((q) => q.t), bulbs: bulbs.map((q) => Math.round(q.hp)) }; },
      // no creatures: removes those around (with no drops) and the groups that would still come, for tests that must not be pushed about
      calm() { for (const e of EN) if (e.on && !e.dead) { e.on = false; e.dead = true; } for (const id in groups) groups[id].cleared = true; },
      killBulbs() { for (const q of bulbs) hurtBulb(q, 1e6); },
      gg() { const G = GG; return { on: G.on, dead: G.dead, phase: G.phase, st: G.st, open: G.open, sink: G.sink, x: G.x, z: G.z, sacs: G.sacs.map((q) => Math.round(q.hp)), core: Math.round(G.core) }; },
      ggOpen() { if (GG.on) { GG.open = 5; GG.st = "stuck"; GG.t = 0; } },
      hitGg(i, d) { hurtGorgo(i, d); },
      nbOpen() { if (NB.on) { NB.open = NB_OPEN; NB.st = "stun"; } },
      hitNb(i, d) { hurtNembo(i, d); },
    };
  }

