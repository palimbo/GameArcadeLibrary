  // =====================================================================
  // 20c. The scattered shrines of the open planet: on the plateau of the ruins, three small shrines with one short
  // puzzle each. 0: an inscription that ORA deciphers while the swarm attacks; 1: a brazier to light when the light
  // that goes round the stones is on the right symbol; 2: a ring to turn to the symbol of a riddle.
  // Each one solved gives crystals, titanium or amber, and a trophy for the case.
  // =====================================================================
  const SHRINE = {
    name: ["il santuario della tavola", "il santuario del braciere", "il santuario dell'anello"],
    rw: [{ cr: 15, ti: 3 }, { cr: 15, am: 3 }, { cr: 15, ti: 2, am: 2 }],
    t: [75, 60, 50],          // about how long each takes a good player, once there (for the simulated games)
    dec: 9,                   // seconds of deciphering
    lap: [6.4, 5.2, 4.2],     // seconds for the light to go round the four stones, by difficulty
    win: 0.42,                // how close (in radians) the light must be to the stone
  };
  const SHR_SAY = [
    "«Chi legge le pietre trova il dono di chi le ha scritte.»",
    "«Il fuoco si sveglia solo quando la luce passa sul suo segno.»",
    "«L'anello guarda in alto il segno giusto, e il velo si apre.»",
  ];
  // the riddles of the ring, one for each symbol
  const SHR_RIDDLE = [
    "«Scalda le pietre e non si lascia guardare in faccia: mettilo in alto.»",
    "«Va e torna sulla riva senza mai partire: mettila in alto.»",
    "«Cambia faccia ogni notte e non si perde mai: mettila in alto.»",
    "«Guarda sempre e non chiude mai la palpebra: mettilo in alto.»",
  ];
  const SHR_RING = 1.7, SHR_Y = 3.4;
  let shrines = [];
  // a point of a shrine, from its own frame (x to the right, z towards the way in) to the world
  const shrAt = (s, lx, lz) => [s.x + lx * Math.cos(s.yaw) + lz * Math.sin(s.yaw), s.z - lx * Math.sin(s.yaw) + lz * Math.cos(s.yaw)];
  const shrDone = (i) => (OW.shr || []).includes(i);

  function startShrines() {
    shrines = [];
    if (!Z.open || !Z.shrines) return;
    OW.shr = OW.shr || [];
    shrines = Z.shrines.map((q, i) => {
      const s = { i, k: q.k, x: q.x, z: q.z, yaw: q.yaw, g: q.g, done: shrDone(i), t: shrDone(i) ? 1 : 0, dec: 0, wave: 0, a: 0, cool: 0, glow: shrDone(i) ? 1 : 0, ring: 0, ra: 0, read: false, near: false };
      if (s.k === 0) addCol(s.x, s.z, 0.9, 2);
      if (s.k === 1) { addCol(s.x, s.z, 0.55, 3.1); for (let j = 0; j < 4; j++) { const p = shrStone(s, j); addCol(p[0], p[1], 0.55, 1.5); } }
      if (s.k === 2) {
        for (const lx of [-3.25, 3.25]) { const p = shrAt(s, lx, 0); addCol(p[0], p[1], 0.75, 7); }
        const t = shrAt(s, -2.6, 2.4); addCol(t[0], t[1], 0.9, 2);
        s.ring = s.done ? s.g : (s.g + 2) % 4; s.ra = s.ring;
      }
      return s;
    });
  }
  // the four stones around the brazier, on the diagonals; stone j shows symbol j
  function shrStone(s, j) { const a = Math.PI / 4 + (j * Math.PI) / 2, p = shrAt(s, Math.sin(a) * 3, Math.cos(a) * 3); return [p[0], p[1], a]; }
  // where the light is (an angle in the frame of the shrine), and the stone under it, if it is close enough
  function sparkStone(s) {
    for (let j = 0; j < 4; j++) if (Math.abs(angDiff(s.a, Math.PI / 4 + (j * Math.PI) / 2)) < SHRINE.win) return j;
    return -1;
  }

  // ---------- what the astronaut can do there ----------
  function shrineActs(test) {
    for (const s of shrines) {
      if (s.done) continue;
      if (s.k === 0 || s.k === 1) test(s.x, s.z, "shrine", { s, p: "main" });
      else { const t = shrAt(s, -2.6, 2.4), pd = shrAt(s, 0, 3.2); test(t[0], t[1], "shrine", { s, p: "tab" }); test(pd[0], pd[1], "shrine", { s, p: "ring" }); }
    }
  }
  function shrineLabel(o) {
    const s = o.s;
    if (s.k === 0) return s.dec > 0 ? `ORA decifra… ${Math.round(s.dec * 100)}%` : "Decifra l'iscrizione del santuario";
    if (s.k === 1) return s.cool > 0 ? "Il braciere si sta raffreddando…" : `Accendi il braciere (sulla luce ${GLYPH_DI[s.g]})`;
    return o.p === "tab" ? "Leggi l'enigma dell'anello" : "Gira l'anello";
  }
  function shrineAct(o) {
    const s = o.s; if (s.done || P.dead) return;
    if (s.k === 0) {
      if (s.dec > 0) return;
      s.dec = 0.01; s.wave = 0; SND.ora(); say("Scansiono la tavola… resta vicino mentre la decifro. E guardati intorno!", true);
      shrSwarm(s, 3);
    } else if (s.k === 1) shrFire(s);
    else if (o.p === "tab") { s.read = true; say("ORA: " + SHR_RIDDLE[s.g], true); }
    else {
      s.ring++; SND.pad();
      if (!s.read) sayOnce("shrRing", "L'anello gira di un segno. Sulla tavola accanto c'è un enigma che dice quale va in alto.");
      if (s.ring % 4 === s.g) shrSolve(s);
    }
  }
  // the guards of a shrine: the swarm of the plateau comes out of the ground around it
  function shrSwarm(s, n) {
    const ty = ["swarm", "spit", "swarm", "fly", "armor"];
    for (let j = 0; j < n; j++) { const a = s.yaw + fr(-2.4, 2.4), d = fr(9, 12); spawnEnemy(ty[(j + s.wave) % (difficulty === "facile" ? 3 : 5)], s.x + Math.sin(a) * d, s.z + Math.cos(a) * d, null); }
  }
  function shrFire(s) {
    if (s.cool > 0 || s.done) return;
    const j = sparkStone(s);
    if (j === s.g) { shrSolve(s); return; }
    s.cool = 1.6; SND.over(); shake = 0.2; const gy = heightAt(s.x, s.z);
    burst(s.x, gy + 3, s.z, 14, 3, 0.6, 0.35, [0.6, 0.3, 1], 1, 3);
    shrSwarm(s, 2);
    say(j < 0 ? "La luce era fra due pietre: il braciere non prende, e lo sciame si sveglia!" : `La luce era ${GLYPH_DI[j].replace(/^d/, "sul segno d")}, non ${GLYPH_DI[s.g]}: lo sciame si sveglia!`, true);
  }
  // a bolt in the bowl of the brazier lights it too, as in the sanctuary
  function shrineBolt(ox, oy, oz, b) {
    for (const s of shrines) {
      if (s.k !== 1 || s.done) continue;
      if (segPoint(ox, oy, oz, b.x, b.y, b.z, s.x, heightAt(s.x, s.z) + 2.85, s.z) < 0.8) { shrFire(s); burst(b.x, b.y, b.z, 5, 2, 0.3, 0.2, [1, 0.7, 0.3], 1, 4); return true; }
    }
    return false;
  }
  function shrSolve(s) {
    if (s.done) return;
    s.done = true; s.dec = 0; OW.shr = OW.shr || []; if (!OW.shr.includes(s.i)) OW.shr.push(s.i);
    const rw = SHRINE.rw[s.k], got = []; cur += rw.cr; got.push(rw.cr + " cristalli ◆");
    if (rw.ti) { const n = evMin("ti", rw.ti); if (n) got.push(n + " titanio"); }
    if (rw.am) { const n = evMin("am", rw.am); if (n) got.push(n + " ambra"); }
    const gy = heightAt(s.x, s.z); SND.piece(); SND.rare(); shake = 0.3;
    addScore(400, s.x, gy + 3, s.z); burst(s.x, gy + (s.k === 2 ? SHR_Y : 1.6), s.z, 40, 5, 1, 0.4, GLYPH_COL[s.g], 1, -1);
    const n = shrines.filter((q) => q.done).length;
    say(`${s.k === 0 ? "Decifrata!" : s.k === 1 ? "Il braciere si accende!" : "Il velo si apre!"} Il santuario lascia il suo dono: ${got.join(", ")}.${n < shrines.length ? ` Santuari risolti: ${n} su ${shrines.length}.` : " Erano tutti e tre!"}`, true);
    addTrophy("shr" + s.k);
    if (n >= shrines.length) feat("pellegrino");
    zoneSave({});
  }

  // ---------- each frame ----------
  function updateShrines(dt) {
    if (!shrines.length) return;
    const lap = SHRINE.lap[Math.max(0, DIFF_IDS.indexOf(difficulty))] || SHRINE.lap[1];
    for (const s of shrines) {
      const d = Math.hypot(P.x - s.x, P.z - s.z), gy = heightAt(s.x, s.z);
      s.t = damp(s.t, s.done ? 1 : 0, 1.5, dt);
      if (!s.done && d < 24 && !s.near) { s.near = true; sayOnce("shrine" + s.k, ["Un piccolo santuario fra le rovine, con una tavola scritta. Se la decifro, forse ci lascia qualcosa.", "Un santuario con un braciere e quattro pietre: una luce ci gira intorno. Accendiamolo al momento giusto.", "Un santuario con un anello di segni. Un enigma sulla tavola dice quale va in alto."][s.k]); }
      if (s.k === 0 && s.dec > 0 && !s.done) {
        if (P.dead) s.dec = 0;
        else if (d > 4.5) sayOnce("shrAway", "Troppo lontano: la decifrazione si ferma finché non torni alla tavola.");
        else {
          s.dec += dt / SHRINE.dec;
          if (s.dec > 0.5 && s.wave === 0) { s.wave = 1; shrSwarm(s, difficulty === "facile" ? 1 : 2); }
          if (Math.random() < 0.3) emit(s.x + fr(-0.5, 0.5), gy + fr(0.5, 1.4), s.z + fr(-0.5, 0.5), 0, 0.6, 0, 0.6, 0.18, 0.5, 1, 0.9, 1, 1, 0);
          if (s.dec >= 1) shrSolve(s);
        }
      }
      if (s.k === 1) {
        s.cool = Math.max(0, s.cool - dt);
        if (!s.done && d < 40) s.a = (s.a + (dt * TAU) / lap) % TAU;
        s.glow = damp(s.glow, s.done ? 1 : 0, 4, dt);
        if (s.glow > 0.05) light(s.x, gy + 3.3, s.z, 9 * s.glow, 1.5, 0.9, 0.35);
        if (!s.done && d < 40) { const p = shrAt(s, Math.sin(s.a) * 3, Math.cos(s.a) * 3), c = GLYPH_COL[Math.max(0, sparkStone(s))], on = sparkStone(s) >= 0; light(p[0], heightAt(p[0], p[1]) + 2.2, p[1], on ? 5 : 3, on ? c[0] : 0.6, on ? c[1] : 0.6, on ? c[2] : 0.8); }
      }
      if (s.k === 2) {
        s.ra = damp(s.ra, s.ring, 6, dt);
        if (s.t > 0.05) light(s.x, gy + SHR_Y, s.z, 8 * s.t, 0.4, 1.1, 1.3);
      }
      if (s.k === 0 && (s.dec > 0 || s.done)) { const c = GLYPH_COL[s.g]; light(s.x + Math.sin(s.yaw) * 0.8, gy + 1.3, s.z + Math.cos(s.yaw) * 0.8, 5, c[0], c[1], c[2]); }
    }
  }

  // ---------- drawing ----------
  function glyphM(g, m, k) { const c = GLYPH_COL[g]; draw(ME.glyph[g], m, lerp(0.35, c[0], k), lerp(0.3, c[1], k), lerp(0.28, c[2], k), 1, k * 1.4); }
  function drawShrines(t) {
    for (const s of shrines) {
      if (Math.hypot(cam.x - s.x, cam.z - s.z) > 110) continue;
      const gy = heightAt(s.x, s.z);
      if (s.k === 0) {
        draw(ME.tablet, at(s.x, gy, s.z, s.yaw));
        const k = s.done ? 1 : s.dec > 0 ? 0.3 + 0.5 * s.dec + Math.sin(t * 12) * 0.1 : 0.15;
        glyphAt(s.g, s.x + Math.sin(s.yaw) * 0.2, gy + 1.62, s.z + Math.cos(s.yaw) * 0.2, s.yaw, 0.42, k);
      } else if (s.k === 1) {
        draw(ME.brazier, at(s.x, gy, s.z));
        // the symbol to wait for floats over the bowl
        { const m = at(s.x, gy + 3.9 + Math.sin(t * 1.5) * 0.08, s.z, t * 0.7, 0.55); glyphM(s.g, m, s.done ? 1 : 0.7 + Math.sin(t * 3) * 0.15); }
        const on = s.done ? -1 : sparkStone(s);
        for (let j = 0; j < 4; j++) {
          const p = shrStone(s, j), py = heightAt(p[0], p[1]), face = Math.atan2(s.x - p[0], s.z - p[1]);
          draw(ME.tablet, at(p[0], py - 0.55, p[1], face, 0.75));
          glyphAt(j, p[0] + Math.sin(face) * 0.16, py + 0.68, p[1] + Math.cos(face) * 0.16, face, 0.34, s.done ? (j === s.g ? 1 : 0.3) : j === on ? 1 : 0.2);
        }
        if (!s.done) { // the light that goes round
          const p = shrAt(s, Math.sin(s.a) * 3, Math.cos(s.a) * 3), m = at(p[0], heightAt(p[0], p[1]) + 1.9 + Math.sin(t * 6) * 0.05, p[1], 0, 1.3), c = on >= 0 ? GLYPH_COL[on] : [0.8, 0.8, 1];
          draw(ME.orb, m, c[0], c[1], c[2], 1, 1.6);
          if (!SHP && Math.random() < 0.5) emit(p[0], heightAt(p[0], p[1]) + 1.9, p[1], 0, 0.3, 0, 0.4, 0.12, c[0], c[1], c[2], 1, 1, 0);
        }
        if (s.glow > 0.05) {
          const m = at(s.x, gy + Math.sin(t * 9) * 0.04, s.z, t * 2, 1); mS(m, s.glow, s.glow * (1 + Math.sin(t * 13) * 0.1), s.glow); draw(ME.flame, m, 1.4, 0.8, 0.3, 1, 1.4);
          if (!SHP && Math.random() < 0.4) emit(s.x + fr(-0.2, 0.2), gy + 3.2, s.z + fr(-0.2, 0.2), fr(-0.3, 0.3), fr(1.5, 2.5), fr(-0.3, 0.3), 0.6, 0.35, 1, 0.6, 0.2, 1, 1, 0);
        }
      } else {
        const cy = gy + SHR_Y, op = smooth(0, 1, s.t);
        draw(ME.portal, at(s.x, gy, s.z, s.yaw));
        const ang = (-s.ra * Math.PI) / 2 + op * t * 0.6, sc = 1 + op * (2.85 / SHR_RING - 1);
        { const m = at(s.x, cy, s.z, s.yaw); mT(m, 0, 0, 0.05); mRZ(m, -ang); mS(m, sc * SHR_RING / RING_R[0], sc * SHR_RING / RING_R[0], 1); draw(ME.portalR0, m, 1, 1, 1, 1, 0.12 + op * 0.2); }
        if (op < 0.9) for (let j = 0; j < 4; j++) {
          const a = Math.PI / 2 + (j * Math.PI) / 2 + ang, top = Math.abs(angDiff(a, Math.PI / 2)) < 0.3, m = at(s.x, cy, s.z, s.yaw);
          mT(m, Math.cos(a) * SHR_RING, Math.sin(a) * SHR_RING, 0.3); mS(m, 0.5 * (1 - op), 0.5 * (1 - op), 0.5 * (1 - op)); glyphM(j, m, top ? 1 : 0.35);
        }
        // the riddle on its tablet, and the pad that turns the ring
        const tb = shrAt(s, -2.6, 2.4), pd = shrAt(s, 0, 3.2);
        draw(ME.tablet, at(tb[0], heightAt(tb[0], tb[1]), tb[1], s.yaw));
        glyphAt(s.g, tb[0] + Math.sin(s.yaw) * 0.2, heightAt(tb[0], tb[1]) + 1.62, tb[1] + Math.cos(s.yaw) * 0.2, s.yaw, 0.42, s.read || s.done ? 1 : 0.25);
        const py = heightAt(pd[0], pd[1]), gl = s.done ? 1 : 0.5 + Math.sin(t * 2) * 0.1;
        draw(ME.pedestal, at(pd[0], py, pd[1], s.yaw)); draw(ME.pedGlyph, at(pd[0], py, pd[1], s.yaw), lerp(0.35, 0.5, gl), lerp(0.3, 1.1, gl), lerp(0.3, 1.2, gl), 1, gl);
        if (s.t < 0.99 && !SHP) { // the veil, until the ring is right
          const m = at(s.x, cy, s.z, s.yaw); mT(m, 0, 0, -0.05); mRX(m, Math.PI / 2); mS(m, 2.6 * (1 - s.t), 1, 2.6 * (1 - s.t));
          draw(ME.disc, m, 0.08, 0.22, 0.32, 1, 0.14 + Math.sin(t * 2.5) * 0.04, 0, 2);
        }
      }
    }
  }
