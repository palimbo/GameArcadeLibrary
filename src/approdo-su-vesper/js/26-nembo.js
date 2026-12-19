  // ---------- the Nembo: a living storm cloud over the eye of the cyclone ----------
  // the cloud swallows every shot; its three cores show only after a strike thrown back by a lit rod.
  // One core per phase: 1 the strikes, 2 the sparks and the wind, 3 the rain of lightning.
  const NB = { on: false, intro: 0, dead: false, phase: 0, st: "", t: 0, cd: 0, x: 0, y: 0, z: 0, gy: 0, th: 0, open: 0, hit: 0, dt: 0, anim: 0, cnt: 0, n: 0, cores: [],
    gust: { on: false, t: 0, dx: 0, dz: 0 }, puffs: [] };
  { const rnd = (k) => hash2(k, 7, 13); for (let i = 0; i < 24; i++) { const a = rnd(i) * TAU, u = rnd(i + 40) * 2 - 1, r = 3.4 + rnd(i + 80) * 3.6; NB.puffs.push([Math.cos(a) * r * Math.sqrt(1 - u * u), u * 2, Math.sin(a) * r * Math.sqrt(1 - u * u), 2.6 + rnd(i + 120) * 2.2, rnd(i + 160) * TAU]); } }
  const NB_PH = ["", "i fulmini", "il vento", "la pioggia di fulmini"], NB_OPEN = 7;
  function resetNembo() { NB.on = false; NB.intro = 0; NB.dead = false; NB.phase = 0; NB.open = 0; NB.gust.on = false; }
  function startNembo() {
    Object.assign(NB, { on: true, dead: false, phase: 1, st: "rise", t: 0, cd: 3, th: Math.PI / 2, open: 0, hit: 0, dt: 0, anim: 0, cnt: 0, n: 0 });
    NB.gy = heightAt(0, 0); NB.x = 0; NB.z = 0; NB.y = NB.gy + 26;
    NB.cores = [0, 1, 2].map(() => ({ hp: 150 * diff.ehp, max: 150 * diff.ehp, on: true, hit: 0 }));
    NB.gust.on = false; SND.roar(); shake = 0.8; STORM.flash = 1;
  }
  const nbFast = () => (NB.phase >= 3 ? 1.35 : NB.phase === 2 ? 1.15 : 1);
  function corePt(i, o) {
    const a = NB.anim * 0.9 + (i * TAU) / 3, r = NB.open > 0 ? 3.6 : 2;
    o[0] = NB.x + Math.cos(a) * r; o[1] = NB.y + Math.sin(NB.anim * 1.3 + i) * 0.4 - (NB.open > 0 ? 0.6 : 0); o[2] = NB.z + Math.sin(a) * r; return o;
  }
  // a rod took a strike of the Nembo: the strike flies back up and tears the cloud open
  function nbStruck(r) {
    const y = heightAt(r.x, r.z); boltPath(r, r.x, y + 5.5, r.z, NB.x, NB.y, NB.z);
    if (!NB.on || NB.dead) return;
    NB.open = NB_OPEN; NB.st = "stun"; NB.t = 0; NB.hit = 0.3; SND.roar(); shake = Math.max(shake, 0.6);
    burst(NB.x, NB.y, NB.z, 50, 8, 1, 0.6, [0.8, 0.9, 1], 1, 0);
    say(NB.n++ ? "Di nuovo! Colpisci i nuclei!" : "Il fulmine è tornato indietro! La nuvola si è aperta: spara ai nuclei luminosi, presto!", true);
  }
  function nbPhase(n) {
    NB.phase = n; NB.st = "roar"; NB.t = 0; NB.open = 0; SND.roar(); shake = Math.max(shake, 0.8); addScore(500, NB.x, NB.y, NB.z);
    for (const r of rods) { r.on = false; r.cool = 1.5; }
    if (n === 2) say("Un nucleo è spento! Ora chiama il vento e le scintille: tieniti forte e riaccendi un parafulmine.", true);
    if (n === 3) say("L'ultimo nucleo! Arriva una pioggia di fulmini: muoviti da un parafulmine all'altro.", true);
  }
  function hurtNembo(i, dmg) {
    if (NB.dead || NB.open <= 0) return;
    const c = NB.cores[i]; if (!c || !c.on) return;
    c.hp -= dmg; c.hit = 0.12; NB.hit = 0.1; SND.hit();
    if (c.hp <= 0) {
      c.on = false; corePt(i, _lq); burst(_lq[0], _lq[1], _lq[2], 50, 8, 1, 0.6, [1, 0.95, 0.6], 1, 0); SND.boom(); addScore(300, _lq[0], _lq[1] + 1, _lq[2]);
      const left = NB.cores.filter((q) => q.on).length;
      if (!left) nbDie(); else nbPhase(4 - left);
    }
  }
  function nbDie() {
    NB.dead = true; NB.st = "die"; NB.t = 0; NB.dt = 0; NB.open = 0; SND.roar(); shake = 1.2; STORM.flash = 1;
    addScore(3000, NB.x, NB.y, NB.z); feat("nembo");
    for (const e of EN) if (e.on && !e.dead) killEnemy(e);
    for (const b of STORM.bolts) b.on = false;
    say("Ce l'hai fatta! Il Nembo si disfa nel vento, e il cielo si apre!", true);
  }
  function updateNembo(dt) {
    if (!Z.nembo) return;
    if (NB.intro > 0 && !NB.on) { NB.intro += dt; if (NB.intro > 4.5) startNembo(); else if (NB.intro > 2) { STORM.sky = Math.max(STORM.sky, 0.3); shake = Math.max(shake, 0.2); } }
    if (!NB.on) return;
    const B = NB, fast = nbFast(); B.t += dt; B.anim += dt * (B.dead ? 3 : 1); B.hit = Math.max(0, B.hit - dt); B.open = Math.max(0, B.open - dt); B.cd -= dt * fast;
    for (const c of B.cores) c.hit = Math.max(0, c.hit - dt);
    // the cloud drifts around the middle of the plateau, opposite to the astronaut, and comes down when it is open
    B.th += dt * 0.12 * fast;
    const want = B.dead ? B.gy + 40 : B.gy + (B.open > 0 ? 9 : B.phase >= 3 ? 12 : 13.5) + Math.sin(B.anim * 0.8) * 0.5;
    const tx = Math.cos(B.th) * 6, tz = Math.sin(B.th) * 6 - 2;
    B.x = damp(B.x, tx, 0.6, dt); B.z = damp(B.z, tz, 0.6, dt); B.y = damp(B.y, want, B.st === "rise" ? 0.8 : 1.4, dt);
    if (B.dead) { B.dt += dt; STORM.on = B.dt < 1; if (Math.random() < 0.3) burst(B.x + fr(-4, 4), B.y + fr(-1, 2), B.z + fr(-4, 4), 10, 4, 0.8, 0.6, [0.8, 0.85, 1], 0, -1); if (B.dt > 4 && !ending) ending = 0.01; return; }
    if (Math.random() < 0.08) light(B.x + fr(-3, 3), B.y, B.z + fr(-3, 3), 12, 0.6, 0.8, 1.6);
    const rodsLit = rods.some((r) => r.on);
    if (B.st === "rise") { if (B.t > 3) { B.st = "idle"; B.t = 0; B.cd = 1; } return; }
    if (B.st === "stun") { if (B.open <= 0) { B.st = "roar"; B.t = 0; } return; }
    if (B.st === "roar") { if (B.t > 1.6) { B.st = "idle"; B.t = 0; B.cd = 1.2; if (B.phase >= 2) for (let i = 0; i < (B.phase >= 3 ? 3 : 2); i++) { const a = fr(0, TAU), q = spawnEnemy("spark", B.x + Math.cos(a) * 3, B.z + Math.sin(a) * 3, null); if (q) { q.st = "chase"; q.rise = 1; } } } return; }
    if (B.st === "idle") {
      if (B.cd <= 0 && !P.dead) {
        B.cnt++; B.t = 0; B.k = 0;
        if (B.phase >= 3 && B.cnt % 3 === 0) B.st = "rain";
        else if (B.phase >= 2 && B.cnt % 3 === 2) { B.st = "gustT"; SND.tele(); }
        else B.st = "call";
        if (!rodsLit) sayOnce("nbRod", "Accendi un parafulmine con @act e restagli vicino: quando il Nembo ti tira un fulmine, lo prende il parafulmine.");
      }
      return;
    }
    if (B.st === "call") {
      // strikes at the astronaut, one after the other (with friends from phase 2)
      const n = B.phase >= 2 ? 4 : 3, gap = 1.1 / fast;
      if (B.t > B.k * gap && B.k < n) {
        B.k++; const lead = 0.6, x = P.x + P.vx * lead, z = P.z + P.vz * lead;
        strike(x, z, 1.15 / Math.sqrt(fast));
        if (B.phase >= 2) { const a = fr(0, TAU); strike(x + Math.cos(a) * 3.5, z + Math.sin(a) * 3.5, 1.2); }
        if (B.phase >= 3) for (let i = 0; i < 4; i++) { const a = (i / 4) * TAU + B.anim; strike(P.x + Math.cos(a) * 3, P.z + Math.sin(a) * 3, 1.3); }
      }
      if (B.k >= n && B.t > n * gap + 0.8) { B.st = "idle"; B.t = 0; B.cd = fr(1.6, 2.4); }
      return;
    }
    if (B.st === "gustT") {
      if (Math.random() < 0.7) emit(P.x + fr(-12, 12), P.y + fr(0.3, 3), P.z + fr(-12, 12), 0, 0, 0, 0.5, 0.15, 0.8, 0.85, 1, 0.6, 1, 0);
      if (B.t > 1.2) { const a = Math.atan2(P.z - B.z, P.x - B.x) + fr(-0.6, 0.6); Object.assign(B.gust, { on: true, t: 0, dx: Math.cos(a), dz: Math.sin(a) }); B.st = "gust"; B.t = 0; sayOnce("gust", "Il vento ti spinge! Cammina controvento, o riparati sotto una tettoia."); }
      return;
    }
    if (B.st === "gust") {
      const g = B.gust; g.t += dt;
      if (!inShelter(P.x, P.z) && !P.dead) { const k = 5.5 * dt, nx = P.x + g.dx * k, nz = P.z + g.dz * k; if (walkAt(nx, nz) > 0.6) { P.x = nx; P.z = nz; } }
      for (let i = 0; i < 3; i++) { const s = fr(-14, 14), q = fr(-14, 14); emit(P.x + s, P.y + fr(0.2, 3), P.z + q, g.dx * 18, 0, g.dz * 18, 0.6, 0.12, 0.85, 0.9, 1, 0.7, 1, 0); }
      if (B.t > 1.0 && B.t - dt <= 1.0) { strike(P.x + g.dx * 4, P.z + g.dz * 4, 1.2); }
      if (B.t > 3) { g.on = false; B.st = "idle"; B.t = 0; B.cd = fr(1, 1.8); }
      return;
    }
    if (B.st === "rain") {
      if (Math.random() < dt * 5) { const a = fr(0, TAU), r = fr(0, 20); strike(Math.cos(a) * r, Math.sin(a) * r, 1.3); }
      if (Math.random() < dt * 1.2) strike(P.x + P.vx * 0.5, P.z + P.vz * 0.5, 1.2);
      if (B.t > 4.5) { B.st = "idle"; B.t = 0; B.cd = 1.5; }
    }
  }
  function nbParts(fn) { if (!NB.on || NB.dead || NB.open <= 0) return; for (let i = 0; i < 3; i++) if (NB.cores[i].on) fn(i, corePt(i, _lq)); }
  function nbBolt(ox, oy, oz, b) {
    if (!NB.on || NB.dead) return false;
    let hit = false;
    nbParts((i, p) => { if (!hit && segPoint(ox, oy, oz, b.x, b.y, b.z, p[0], p[1], p[2]) < 1.3) { hurtNembo(i, b.dmg); burst(b.x, b.y, b.z, 5, 3, 0.3, 0.25, [1, 0.95, 0.6]); hit = true; } });
    if (!hit && Math.hypot(b.x - NB.x, (b.y - NB.y) * 1.5, b.z - NB.z) < 7) {
      hit = true; burst(b.x, b.y, b.z, 4, 2, 0.4, 0.3, [0.6, 0.65, 0.8], 0, 0);
      if (!seen.nbCloud) { seen.nbCloud = 1; say(NB.open > 0 ? "Mira ai nuclei luminosi!" : "La nuvola assorbe i colpi! Prima rimandagli un fulmine con un parafulmine."); }
    }
    return hit;
  }
  function nbBlast(x, y, z, dmg) { nbParts((i, p) => { if (Math.hypot(p[0] - x, p[2] - z) < grenR() + 1.4 && Math.abs(p[1] - y) < 5) hurtNembo(i, dmg * 0.7); }); }
  function nbAim() {
    let bd = 1e9, ok = false;
    nbParts((i, p) => { const vx = p[0] - RO[0], vy = p[1] - RO[1], vz = p[2] - RO[2], t = vx * RD[0] + vy * RD[1] + vz * RD[2]; if (t < 0) return; const qx = RO[0] + RD[0] * t - p[0], qy = RO[1] + RD[1] * t - p[1], qz = RO[2] + RD[2] * t - p[2], d = qx * qx + qy * qy + qz * qz; if (d < 2.6 && d < bd) { bd = d; ok = true; AIM.x = p[0]; AIM.y = p[1]; AIM.z = p[2]; } });
    if (ok) AIM.yaw = Math.atan2(AIM.x - P.x, AIM.z - P.z);
    return ok;
  }
  function nbTouch(yaw) {
    let bd = 0.7, ok = false;
    nbParts((i, p) => { const a = Math.abs(angDiff(yaw, Math.atan2(p[0] - P.x, p[2] - P.z))); if (a < bd) { bd = a; ok = true; AIM.x = p[0]; AIM.y = p[1]; AIM.z = p[2]; } });
    return ok;
  }
  function drawNembo() {
    if (!Z.nembo || !NB.on || !RG.puff) return;
    const B = NB, open = clamp(B.open / 1, 0, 1), fade = B.dead ? clamp(1 - B.dt / 3, 0, 1) : 1, inner = B.st === "call" || B.st === "rain" ? 0.4 + Math.random() * 0.6 : 0.15 + (Math.random() < 0.04 ? 0.8 : 0);
    for (const q of B.puffs) {
      const s = q[3] * (1 + 0.06 * Math.sin(B.anim * 1.2 + q[4])) * (1 + B.hit * 0.6), sp = 1 + open * 0.55 + (1 - fade) * 1.5;
      const m = mAt(0, B.x + q[0] * sp, B.y + q[1] * sp + Math.sin(B.anim + q[4]) * 0.2, B.z + q[2] * sp, q[4] + B.anim * 0.1); mS(m, s * fade, s * 0.8 * fade, s * fade);
      const c = B.phase >= 3 ? 0.48 : 0.42; drawRigid(RG.puff, m, c, c + 0.02, c + 0.14, inner * 0.5, 0.5);
    }
    // eyes: two lights in the cloud, turned to the astronaut
    if (!B.dead) {
      const a = Math.atan2(P.x - B.x, P.z - B.z), cx = B.x + Math.sin(a) * 6.6, cz = B.z + Math.cos(a) * 6.6;
      for (const sd of [-1, 1]) { const m = at(cx + Math.cos(a) * 1.6 * sd, B.y + 0.9, cz - Math.sin(a) * 1.6 * sd, a); mS(m, 3.6, 1.4, 3.6); draw(ME.orb, m, 1.2, 1.1, 0.5, 1, 1.6, 0, 0); }
    }
    for (let i = 0; i < 3; i++) {
      const c = B.cores[i]; if (!c || !c.on || B.dead) continue; corePt(i, _lq);
      const m = mAt(0, _lq[0], _lq[1], _lq[2], B.anim * 2 + i); const s = (B.open > 0 ? 1.7 : 1.1) * (1 + c.hit * 2); mS(m, s, s, s);
      drawRigid(RG.nemC, m, 1 + c.hit * 3, 0.95, B.open > 0 ? 0.55 : 1.2, B.open > 0 ? 1.5 + Math.sin(clock * 12) * 0.4 : 0.35);
    }
  }

