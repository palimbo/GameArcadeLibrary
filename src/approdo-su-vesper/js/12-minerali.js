  // ---------- minerals of the open planet ----------
  const MIN = [
    { id: "fe", name: "ferrite", col: "#a8b4c4", pts: 5 }, { id: "cu", name: "rame", col: "#f0904a", pts: 5 },
    { id: "qz", name: "quarzo", col: "#e888ff", pts: 6 }, { id: "ic", name: "ghiaccio", col: "#8ad8ff", pts: 4 },
    { id: "ti", name: "titanio", col: "#eef4ff", pts: 15 }, { id: "am", name: "ambra", col: "#ffb030", pts: 12 },
  ];
  const MI = {}; MIN.forEach((m, i) => (MI[m.id] = i));
  const BIO_MIN = [["fe", "fe", "cu"], ["qz", "cu"], ["ic", "ic", "fe"], ["cu", "qz", "fe"], ["fe", "ti"]];
  const CAP = 40; // how much of each mineral the backpack holds
  let veins = [], mining = false;
  function owVeins() {
    Z.veins = [];
    for (let k = 0; k < 5; k++) {
      const b = BIO[k];
      for (let i = 0, n = k === 0 ? 16 : 12; i < n; i++) {
        for (let t = 0; t < 300; t++) {
          const a = R() * TAU, d = Math.sqrt(R()) * b.r, x = b.x + Math.cos(a) * d, z = b.zz + Math.sin(a) * d, w = walkAt(x, z);
          if (w < 2.5 || Math.hypot(x, z) < 14 || bioAt(x, z) !== k || Z.sites.some((s2) => Math.hypot(x - s2.x, z - s2.zz) < 10)) continue;
          const list = BIO_MIN[k]; Z.veins.push({ id: "v" + Z.veins.length, x, z, m: MI[list[(R() * list.length) | 0]], k: (R() * 2) | 0, yaw: R() * TAU, s: 0.85 + R() * 0.4, max: 4 + ((R() * 4) | 0) });
          break;
        }
      }
    }
    // titanium: rare, at the foot of the mountains
    for (let i = 0; i < 14; i++) for (let t = 0; t < 300; t++) {
      const x = rr(-HALF + 20, HALF - 20), z = rr(-HALF + 20, HALF - 20), w = walkAt(x, z);
      if (w < 1.2 || w > 2.6 || Math.hypot(x, z) < 40) continue;
      Z.veins.push({ id: "v" + Z.veins.length, x, z, m: MI.ti, k: 1, yaw: R() * TAU, s: 0.8, max: 3 }); break;
    }
  }
  function startVeins() {
    veins = [];
    if (!Z.open) return;
    OW.mined = OW.mined || {}; OW.inv = OW.inv || {};
    for (const v of Z.veins) {
      const back = OW.mined[v.id], gone = back !== undefined && OW.day < back;
      if (back !== undefined && !gone) delete OW.mined[v.id];
      const o = { ...v, hp: gone ? 0 : v.max, acc: 0, hit: 0 }; o.col = addCol(v.x, v.z, 1.05 * v.s, 1.5, !gone); veins.push(o);
    }
  }
  function toggleMining() {
    if (!Z.open || state !== "play" || ROV.on) { mining = false; return; }
    mining = !mining; SND.beacon && tone(mining ? 660 : 440, 0.08, "square", 0.03);
    if (mining) sayOnce("mine", T_MINE());
    syncControls();
  }
  const T_MINE = () => touchMode ? "Raggio minerario: avvicinati a una vena e tieni la levetta di mira verso di lei. RAGGIO torna al blaster." : "Raggio minerario: guarda una vena da vicino e tieni premuto il clic. F torna al blaster.";
  let mineT = null;
  const MT = [0, 0, 0];
  function updateMining(dt) {
    mineT = null; if (!Z.open) return;
    // the regrowth of the veins (with or without the beam)
    for (const v of veins) if (v.hp <= 0 && OW.mined[v.id] !== undefined && OW.day >= OW.mined[v.id]) { v.hp = v.max; v.col.on = true; delete OW.mined[v.id]; }
    if (!mining || P.dead) return;
    if (!IN.fire) return;
    // the nearest vein in front of the beam
    const yaw = AIM.on ? AIM.yaw : P.yaw; let best = null, bd = 7;
    for (const v of veins) {
      if (v.hp <= 0) continue; const d = Math.hypot(v.x - P.x, v.z - P.z) - v.s; if (d > bd) continue;
      if (Math.abs(angDiff(yaw, Math.atan2(v.x - P.x, v.z - P.z))) > 0.9 && d > 1.2) continue; bd = d; best = v;
    }
    muzzle(MZ);
    if (!best) { MT[0] = MZ[0] + Math.sin(yaw) * 4; MT[1] = MZ[1] - 0.4; MT[2] = MZ[2] + Math.cos(yaw) * 4; mineT = MT; return; }
    const v = best, m = MIN[v.m]; mineT = MT; MT[0] = v.x; MT[1] = heightAt(v.x, v.z) + 0.75 * v.s; MT[2] = v.z;
    P.yaw = damp(P.yaw, P.yaw + angDiff(P.yaw, Math.atan2(v.x - P.x, v.z - P.z)), 10, dt);
    v.hit = 0.1; v.acc += dt * 1.4 * (1 + 0.15 * up.rate);
    const c = hex(m.col);
    if (Math.random() < 0.6) emit(MT[0] + fr(-0.3, 0.3), MT[1] + fr(-0.2, 0.3), MT[2] + fr(-0.3, 0.3), fr(-2, 2), fr(1, 3), fr(-2, 2), 0.5, 0.18, c[0], c[1], c[2], 1, 1, 8);
    light(MT[0], MT[1], MT[2], 5, c[0] * 1.2, c[1] * 1.2, c[2] * 1.2);
    if (Math.random() < 0.25) tone(fr(900, 1300), 0.04, "sawtooth", 0.012);
    while (v.acc >= 1 && v.hp > 0) {
      v.acc -= 1;
      const have = OW.inv[m.id] || 0;
      if (have >= cap()) { v.acc = 0; sayOnce("full" + m.id, `Zaino pieno di ${m.name}: ne porti al massimo ${cap()}. Un deposito alla base ne fa stare di più.`); break; }
      v.hp--; OW.inv[m.id] = have + 1; addScore(m.pts); popup(MT[0], MT[1] + 1.3, MT[2], "+1 " + m.name);
      if (v.hp <= 0) {
        OW.mined[v.id] = OW.day + 0.6; v.col.on = false; SND.rare();
        burst(MT[0], MT[1], MT[2], 26, 4, 0.9, 0.35, c, 1, 8); burst(MT[0], MT[1] - 0.3, MT[2], 14, 2.5, 1.2, 0.9, PAL.dust, 0, -1);
        sayOnce("vein1", "Vena esaurita. Col tempo ricresce: torna più tardi.");
      }
    }
  }
