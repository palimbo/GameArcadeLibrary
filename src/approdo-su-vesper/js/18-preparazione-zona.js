  // =====================================================================
  // 10. Zone setup
  // =====================================================================
  function startZone(i, sv) {
    arenaLeave(); // leaving the arena: its points stay there
    if (MAP.fog) mapSave();
    buildZone(i); mapBuild(); reachNote();
    // a secret zone: the guardians and the boss are stronger than the difficulty chosen
    diff = Z.secret !== undefined ? Object.assign({}, DIFFICULTIES[difficulty], { ehp: DIFFICULTIES[difficulty].ehp * SECRET_K.ehp, edmg: DIFFICULTIES[difficulty].edmg * SECRET_K.edmg, count: DIFFICULTIES[difficulty].count * SECRET_K.count }) : DIFFICULTIES[difficulty];
    storm.on = false; storm.k = 0; storm.t = rr(70, 120);
    zoneT = sv && sv.t ? sv.t : 0; zoneHurt = !!(sv && sv.hurt); zoneKills = 0; zoneCr = 0; msgQ.length = 0; msgCur = ""; msgT = 0; msgDur = 0;
    for (const e of EN) e.on = false; for (const b of BO) b.on = false; for (const b of ES) b.on = false; for (const g of GR) g.on = false;
    for (const p of PU) p.on = false; for (const s of SW) s.on = false; for (const p of PK) p.on = false; for (const p of POP) p.on = false; pL.fill(0); for (const m of MK) m.on = false;
    collected = new Set(sv && sv.got ? sv.got : []); cleared = new Set(sv && sv.gc ? sv.gc : []);
    const fl = (sv && sv.fl) || {};
    for (const k in groups) delete groups[k];
    OW.nests = OW.nests || [];
    for (const g of Z.groups) groups[g.id] = { def: g, active: false, alive: 0, cleared: cleared.has(g.id) || (!!Z.open && OW.nests.includes(g.id)) };
    beacons = Z.beacons.map((b, k) => ({ x: b[0], z: b[1], on: !!(fl.bc && fl.bc[k]) || (Z.boss && k === 0), t: 0 }));
    for (const k of Z.broken || []) if (beacons[k] && !beacons[k].on) beacons[k].broken = true;
    taskT = OW.task ? 0 : 30;
    lastBeacon = sv && typeof sv.b === "number" ? sv.b : -1;
    // crystals and secrets
    let k = 0;
    Z.crystals.forEach((c, ci) => { for (let j = 0; j < c[2]; j++) { const id = `c${ci}.${j}`; if (collected.has(id)) continue; const a = (j / c[2]) * TAU + ci, d = c[2] > 1 ? 1.6 : 0; addPickup("cry", c[0] + Math.cos(a) * d, c[1] + Math.sin(a) * d, id, 1); k++; } });
    secretsTot = Z.rares.length + (Z.crate ? 1 : 0); secrets = 0;
    Z.rares.forEach((r, ri) => { const id = `r${ri}`; if (collected.has(id)) secrets++; else addPickup("rare", r[0], r[1], id, 10); });
    crate = Z.crate ? { x: Z.crate[0], z: Z.crate[1], open: collected.has("crate"), t: 0 } : null;
    if (crate && crate.open) secrets++;
    if (crate) addCol(crate.x, crate.z, 0.8, 1);
    piece = Z.piece ? { x: Z.piece[0], z: Z.piece[1], on: true } : null;
    pylons = (Z.pylons || []).map((p, k2) => ({ x: p[0], z: p[1], on: !!(fl.py && fl.py[k2]), charge: fl.py && fl.py[k2] ? 1 : 0, charging: false, id: "p" + k2 }));
    barrier = null;
    if (Z.barrier) { const [bx, bz, , bw] = Z.barrier; barrier = { x: bx, z: bz, w: bw, on: !pylons.every((p) => p.on), fade: 1, cols: [] }; for (let q = -bw / 2; q <= bw / 2 + 0.01; q += 1) barrier.cols.push(addCol(bx + q, bz, 0.7, 6, barrier.on)); barrier.fade = barrier.on ? 1 : 0; }
    ice = (Z.ice || []).map((w) => { const [x, z, dx, dz] = w, l = Math.hypot(dx, dz), px = -dz / l, pz = dx / l; const o = { x, z, yaw: Math.atan2(dx, dz), on: true, melt: 0, cols: [] }; for (let q = -3.5; q <= 3.5; q += 1) o.cols.push(addCol(x + px * q, z + pz * q, 0.8, 8)); return o; });
    drone = null;
    if (Z.drone) {
      const wp = fl.dr || 0, w = Z.drone.wp[wp];
      drone = { x: w[0], z: w[1], y: heightAt(w[0], w[1]) + 1.6, wp, hp: 100, max: 100, st: "wait", t: 0, yaw: Math.PI, cut: -1, done: wp >= Z.drone.wp.length - 1 };
      for (const c in Z.drone.cuts) if (+c < wp || (+c === wp && fl.cut)) ice[Z.drone.cuts[c]].on = false;
      for (const w2 of ice) if (!w2.on) { w2.melt = 1; for (const c of w2.cols) c.on = false; }
      if (drone.done) drone.st = "done";
    }
    pads = (Z.pads || []).map((p, k2) => ({ x: p[0], z: p[1], lit: fl.pads ? !!fl.pads[k2] : !!Z.padStart[k2], inside: false, glow: 0 }));
    door = Z.door ? { x: Z.door[0], z: Z.door[1], open: !!fl.door, t: fl.door ? 1 : 0, cols: [] } : null;
    if (door) for (let q = -3.5; q <= 3.5; q += 1) door.cols.push(addCol(door.x + q, door.z, 0.7, 6, !door.open));
    tablet = Z.tablet ? { x: Z.tablet[0], z: Z.tablet[1] } : null;
    startRuins(fl); startShrines();
    shells = (Z.shells || []).map((q, k2) => ({ x: q[0], z: q[1], yaw: q[2], open: !!(fl.sh && fl.sh[k2]), lid: fl.sh && fl.sh[k2] ? 1 : 0, t: 0 }));
    for (const q of shells) addCol(q.x, q.z, 1.2, 1.2);
    startTide(); resetLev(); startStorm(fl); resetNembo(); startSwamp(fl); resetGorgo(); startSky(fl); resetVelara(); startDune(fl); resetDivo(); startLux(fl); resetColosso(); startLenses(fl); resetFaro();
    boss.on = false; boss.dead = false; boss.phase = 0; boss.under = false; resetArena();
    startVeins(); if (!Z.open) mining = false;
    startBase(); startAnimals(); P.o2 = 100; raidT = rr(150, 220); raidA = null;
    stepI = sv && typeof sv.st === "number" ? sv.st : 0;
    // the player
    let sx = Z.start[0], sz = Z.start[1], syaw = Z.start[2];
    if (Z.open && sv && sv.from !== undefined) { const st = Z.sites.find((q) => q.z === sv.from); if (st) { sx = st.x + 3; sz = st.zz + 9; syaw = Math.atan2(-st.x, -st.zz); } }
    if (lastBeacon >= 0 && beacons[lastBeacon] && !(sv && sv.from !== undefined)) { sx = beacons[lastBeacon].x - 1.5; sz = beacons[lastBeacon].z + 2; }
    Object.assign(P, { x: sx, z: sz, y: heightAt(sx, sz), vx: 0, vz: 0, vy: 0, yaw: syaw, hp: maxHp(), sh: shMax(), heat: 0, over: false, fireT: 0, gren: grenMax(), charge: 0, charging: false, dodgeT: 0, dodgeCd: 0, inv: 1, hurtT: 0, dead: false, deadT: 0, recoil: 0, airT: 0, airW: 0, landT: 9, dodgeA: 9 });
    cam.yaw = syaw; cam.snap = true; cam.pitch = 0.2;
    startBuddy(); startCrew(); arenaStart();
    if (Z.boss) { boss.intro = 0; }
    if (!(sv && sv.st > 0)) { stepEnter(); }
    else { const s = Z.steps[stepI]; if (s && s.t === "kill" && groups[s.g] && !groups[s.g].cleared) activateGroup(s.g); say(`Riprendiamo: ${Z.name}.`); }
  }
  function addPickup(kind, x, z, id, val, y) {
    for (const p of PK) if (!p.on) { Object.assign(p, { on: true, kind, x, z, y: y !== undefined ? y : heightAt(x, z), vy: y !== undefined ? 4 : 0, id, val, t: Math.random() * 6, mag: false }); return p; }
    return null;
  }
  // the open planet keeps its own state (what was found there, its beacons, the time of day, the missions done) while a mission is on
  let OW = { done: [], day: 0.2, got: [], fl: null, b: -1 };
  function owKeep() { if (!Z.open) return; OW.got = [...collected]; OW.fl = { bc: beacons.map((b) => (b.on ? 1 : 0)) }; OW.b = lastBeacon; }
  function zoneSave(extra) {
    if (TRIAL) return; // the trial of the arena saves nothing
    const fl = { ...luxSave(), al: alens.map((q) => (q.on ? 1 : 0)), mi: mirrors.map((m) => (m.st === "on" ? 1 : 0)), an: anchors.map((a) => (a.on ? 1 : 0)), bl: bulbs.map((q) => (q.hp <= 0 ? 1 : 0)), rd: rods.map((r) => (r.full ? 1 : 0)), sh: shells.map((q) => (q.open ? 1 : 0)), bc: beacons.map((b) => (b.on ? 1 : 0)), py: pylons.map((p) => (p.on ? 1 : 0)), pads: pads.map((p) => (p.lit ? 1 : 0)), door: door ? door.open : false, dr: drone ? drone.wp : 0, ...ruinsSave() };
    owKeep();
    const s = { z: ZI, up, cr: cur, sc: ARN.on ? ARN.s0 : score, lv: lives, b: lastBeacon, st: stepI, got: [...collected], gc: Z.open ? [] : [...cleared], fl, hurt: zoneHurt, t: zoneT, d: difficulty, ow: OW, ...extra };
    store(SAVE_KEY, JSON.stringify(s));
  }

