  // ---------- objectives ----------
  function stepEnter() {
    const s = Z.steps[stepI]; if (!s) return;
    if (s.t === "site") { const n = OW.done.filter((d) => d >= 0 && d < 4).length; if (n > 0 && !seen["ow" + n]) { seen["ow" + n] = 1; for (const m of OW_SAY[Math.min(n, 4) - 1]) say(m); } return; }
    for (const m of s.say) say(m);
    if (s.t === "kill" && groups[s.g]) activateGroup(s.g);
    if (s.t === "boss") boss.intro = 0.01;
    if (s.t === "lev") LEV.intro = 0.01;
    if (s.t === "nembo") NB.intro = 0.01;
    if (s.t === "gorgo") GG.intro = 0.01;
    if (s.t === "velara") VL.intro = 0.01;
    if (s.t === "divo") DV.intro = 0.01;
    if (s.t === "colosso") CO.intro = 0.01;
    if (s.t === "faro") FA.intro = 0.01;
    if (s.t === "crystals") s.cr0 = zoneCr;
  }
  function stepDone() { stepI++; stepEnter(); }
  function objTarget(o) {
    const s = Z.steps[stepI]; o.on = false; if (!s) return o;
    o.on = true; o.label = s.obj;
    if (s.t === "site") { const st = nextSite(); if (!st) { o.on = false; return o; } o.x = st.x; o.z = st.zz; o.label = "Raggiungi: " + ZONES[st.z].name; }
    else if (s.t === "beacon") { o.x = beacons[s.b].x; o.z = beacons[s.b].z; }
    else if (s.t === "kill") { const g = groups[s.g]; o.x = g.def.x; o.z = g.def.z; let best = 1e9; for (const e of EN) if (e.on && !e.dead && e.group === s.g) { const d = Math.hypot(e.x - P.x, e.z - P.z); if (d < best) { best = d; o.x = e.x; o.z = e.z; } } }
    else if (s.t === "reach") { o.x = s.x; o.z = s.z; }
    else if (s.t === "pylons") { let best = 1e9, n = 0; for (const p of pylons) { if (p.on) { n++; continue; } const d = Math.hypot(p.x - P.x, p.z - P.z) - (p.charging ? 100 : 0); if (d < best) { best = d; o.x = p.x; o.z = p.z; } } o.label = `Attiva i piloni (${n}/3)`; if (n === 3 && piece) { o.x = piece.x; o.z = piece.z; } }
    else if (s.t === "escort") { o.x = drone.x; o.z = drone.z; o.label = drone.st === "down" ? "Il drone si sta riavviando…" : Math.hypot(drone.x - P.x, drone.z - P.z) > 9 ? "Resta vicino al drone" : drone.st === "cut" ? "Difendi il drone" : "Scorta il drone"; }
    else if (s.t === "puzzle") { o.x = door.x; o.z = door.z + 3; let n = 0; for (const p of pads) if (p.lit) n++; o.label = `Accendi le quattro luci (${n}/4)`; }
    else if (s.t === "pick") { o.x = piece.x; o.z = piece.z; }
    else if (s.t === "runes") { let best = 1e9, n = 0; for (const r of runes) { if (r.read) { n++; continue; } const d = Math.hypot(r.x - P.x, r.z - P.z); if (d < best) { best = d; o.x = r.x; o.z = r.z; } } o.label = `Decifra le iscrizioni (${n}/${runes.length})`; }
    else if (s.t === "fires") { let best = 1e9; for (const f of fires) { if (f.lit) continue; const d = Math.hypot(f.x - P.x, f.z - P.z); if (d < best) { best = d; o.x = f.x; o.z = f.z; } } o.label = `Accendi i bracieri nell'ordine giusto (${firesN}/4)`; }
    else if (s.t === "portal") { o.x = portal.x; o.z = portal.z + 6; o.label = `Gira gli anelli del portale (${ringsOk()}/3 al posto giusto)`; }
    else if (s.t === "crystals") { let best = 1e9; o.label = `Raccogli i cristalli (${Math.min(s.n, zoneCr - (s.cr0 || 0))}/${s.n})`; for (const p of PK) if (p.on && p.kind === "cry") { const d = Math.hypot(p.x - P.x, p.z - P.z); if (d < best) { best = d; o.x = p.x; o.z = p.z; } } }
    else if (s.t === "boss") { o.x = boss.x; o.z = boss.z; if (!boss.on) o.on = false; }
    else if (s.t === "shells") { let best = 1e9, n = 0; for (const q of shells) { if (q.open) { n++; continue; } const d = Math.hypot(q.x - P.x, q.z - P.z); if (d < best) { best = d; o.x = q.x; o.z = q.z; } } o.label = `Apri le conchiglie giganti (${n}/${shells.length})`; }
    else if (s.t === "home") { o.x = Z.ship[0]; o.z = Z.ship[1]; }
    else if (s.t === "lev") { o.x = LEV.hx; o.z = LEV.hz; if (!LEV.on) o.on = false; }
    else if (s.t === "rods") { let best = 1e9, n = 0; for (const r of rods) { if (r.full) { n++; continue; } const d = Math.hypot(r.x - P.x, r.z - P.z) - (r.on ? 100 : 0); if (d < best) { best = d; o.x = r.x; o.z = r.z; } } o.label = rods.some((r) => r.on) ? `Resta vicino al parafulmine (${n}/${rods.length})` : `Carica i parafulmini (${n}/${rods.length})`; }
    else if (s.t === "nembo") { o.x = NB.x; o.z = NB.z; if (!NB.on) o.on = false; }
    else if (s.t === "bulbs") { let best = 1e9, n = 0; for (const q of bulbs) { if (q.hp <= 0) { n++; continue; } const d = Math.hypot(q.x - P.x, q.z - P.z); if (d < best) { best = d; o.x = q.x; o.z = q.z; } } o.label = `Distruggi i bulbi del miasma (${n}/${bulbs.length})`; }
    else if (s.t === "gorgo") { o.x = GG.x; o.z = GG.z; if (!GG.on) o.on = false; }
    else if (s.t === "anchors") { let best = 1e9, n = 0; for (const a of anchors) { if (a.on) { n++; continue; } const d = Math.hypot(a.x - P.x, a.z - P.z); if (d < best) { best = d; o.x = a.x; o.z = a.z; } } o.label = `Riaccendi le ancore del cielo (${n}/${anchors.length})`; }
    else if (s.t === "velara") { o.x = VL.x; o.z = VL.z; if (!VL.on) o.on = false; }
    else if (s.t === "mirrors") { let best = 1e9, n = 0; for (const m of mirrors) { if (m.st === "on") { n++; continue; } const d = Math.hypot(m.x - P.x, m.z - P.z) - (m.st === "dig" ? 100 : 0); if (d < best) { best = d; o.x = m.x; o.z = m.z; } } o.label = mirrors.some((m) => m.st === "dig") ? `Resta vicino allo specchio (${n}/${mirrors.length})` : `Dissotterra gli specchi solari (${n}/${mirrors.length})`; }
    else if (s.t === "divo") { o.x = DV.x; o.z = DV.z; if (!DV.on) o.on = false; }
    else if (s.t === "gate") { const g = lgates[s.g], w = lwells[g.k]; const near = Math.hypot(P.x - w.x, P.z - w.z) < 6 || prisms.some((p) => p.k === g.k && Math.hypot(P.x - p.x, P.z - p.z) < 6); o.x = near ? g.x : w.x; o.z = near ? g.z : w.z; o.label = near ? s.obj + ": gira i prismi" : s.obj; }
    else if (s.t === "heart") { o.x = heartC.x; o.z = heartC.z; }
    else if (s.t === "colosso") { o.x = CO.x; o.z = CO.z; if (!CO.on) o.on = false; }
    else if (s.t === "lenses") { let best = 1e9; for (const q of alens) { if (q.on) continue; const d = Math.hypot(q.x - P.x, q.z - P.z) - (q.charging ? 100 : 0); if (d < best) { best = d; o.x = q.x; o.z = q.z; } } o.label = alens.some((q) => q.charging) ? `Resta vicino alla lente (${lensesLit()}/7)` : `Riaccendi le sette lenti (${lensesLit()}/7)`; }
    else if (s.t === "faro") { o.x = 0; o.z = 0; if (!FA.on) o.on = false; }
    else if (s.t === "arena") arenaObj(o);
    // in a sandstorm the compass loses the signal
    if (Z.dune && DES.storm) o.on = false;
    return o;
  }
  const OBJ = { on: false, x: 0, z: 0, label: "" };
  function updateSteps() {
    const s = Z.steps[stepI]; if (!s) return;
    let done = false;
    if (s.t === "beacon") done = beacons[s.b].on;
    else if (s.t === "kill") done = groups[s.g].cleared;
    else if (s.t === "reach") done = Math.hypot(P.x - s.x, P.z - s.z) < s.r;
    else if (s.t === "pylons") done = pylons.every((p) => p.on);
    else if (s.t === "escort") done = drone.st === "done";
    else if (s.t === "puzzle") done = door.open;
    else if (s.t === "runes") done = runes.every((r) => r.read);
    else if (s.t === "fires") done = firesN >= 4;
    else if (s.t === "portal") done = portal.open;
    else if (s.t === "crystals") done = zoneCr - (s.cr0 || 0) >= s.n;
    else if (s.t === "shells") done = shells.every((q) => q.open);
    else if (s.t === "rods") done = rods.every((r) => r.full);
    else if (s.t === "bulbs") done = bulbs.every((q) => q.hp <= 0);
    else if (s.t === "anchors") done = anchors.every((a) => a.on);
    else if (s.t === "mirrors") done = mirrors.every((m) => m.st === "on");
    else if (s.t === "gate") done = lgates[s.g].open;
    else if (s.t === "heart") done = !heartC.on;
    else if (s.t === "lenses") done = alens.length > 0 && alens.every((q) => q.on);
    else if (s.t === "home" && !P.dead && Math.hypot(P.x - Z.ship[0], P.z - Z.ship[1]) < 7.5) { addScore(500, P.x, P.y + 2.5, P.z); SND.piece(); zoneComplete(); return; }
    // on Ialina the forest ends at the mouth of the caverns, and the caverns with the pure crystal
    if (done && stepI === Z.steps.length - 1 && (s.t === "reach" || s.t === "heart")) { zoneComplete(); return; }
    if (done) stepDone();
  }

  // ---------- groups of enemies ----------
  function activateGroup(id) {
    const g = groups[id]; if (!g || g.active || g.cleared) return;
    g.active = true;
    const d = g.def;
    for (const type in d.t) {
      const n = Math.max(1, Math.round(d.t[type] * diff.count));
      for (let k = 0; k < n; k++) {
        let x = d.x, z = d.z;
        for (let t = 0; t < 20; t++) { const a = fr(0, TAU), r = fr(2, 6.5); const tx = d.x + Math.cos(a) * r, tz = d.z + Math.sin(a) * r; if (freeAt(tx, tz, 0.8) && Math.hypot(tx - P.x, tz - P.z) > 5) { x = tx; z = tz; break; } }
        if (spawnEnemy(type, x, z, id)) g.alive++;
      }
    }
    if (d.nest && spawnEnemy("nest", d.nest[0], d.nest[1], id)) g.alive++;
  }
  function groupTriggers() {
    for (const id in groups) {
      const g = groups[id]; if (g.active || g.cleared) continue; const d = g.def;
      if (d.trig && Math.hypot(P.x - d.x, P.z - d.z) < d.trig) activateGroup(id);
      if (drone && d.wp !== undefined && drone.wp >= d.wp) activateGroup(id);
      if (drone && d.cut !== undefined && drone.cut === d.cut) activateGroup(id);
    }
  }
  function enemyGone(e) {
    const g = groups[e.group];
    if (g) {
      g.alive--;
      if (g.alive <= 0 && g.active) {
        g.cleared = true; cleared.add(e.group);
        if (Z.open && Z.nests && Z.nests.includes(e.group) && !OW.nests.includes(e.group)) {
          OW.nests.push(e.group); addScore(250, g.def.x, heightAt(g.def.x, g.def.z) + 2.5, g.def.z); SND.rare();
          say(`Nido ripulito! ${OW.nests.length} su ${Z.nests.length}: questa zona è più tranquilla.`, true); zoneSave({});
        }
      }
    }
  }

