  // ---------- Astrea: the lighthouse of the keepers, at the end of the route of the stars (the zones in 09-zone.js) ----------
  // The plain of the lenses: seven lenses on a ring around the lighthouse, one for each world of the route. Each one is
  // lit with the action key and charges while the astronaut stays near; as it wakes it calls the echoes of its world (the
  // creatures of that planet, copies made of light). With all seven lit the door of the lighthouse opens.
  // The top of the lighthouse: the Heart of the Lighthouse, the guardian of the keepers. It does not walk: it floats
  // over its pedestal, with three rings of the keepers turning round it and the seven lenses circling it. Three phases:
  // the lenses (shoot them while the beam of the lighthouse sweeps the terrace: dash through it or stand behind a pillar;
  // the lenses throw shards of light and call the echoes of their worlds); the storm of light (from four lenses broken: two
  // beams, and columns of light falling where you stand); the heart (all seven broken: three beams, and every few seconds
  // the beams go out, the Heart sinks tired and open for a while, and rises with a ring of light that runs over the ground).
  let alens = [];
  const ALENS_T = 11; // seconds to charge a lens
  function startLenses(fl) {
    alens = (Z.lenses || []).map((p, k) => { const on = !!(fl && fl.al && fl.al[k]); return { k, x: p[0], z: p[1], on, charging: false, charge: on ? 1 : 0, glow: on ? 1 : 0, id: "L" + k, far: 0 }; });
    for (const q of alens) addCol(q.x, q.z, 0.9, 3);
  }
  const lensName = (q) => PLANETS[AST_LENS[q.k].pl].name;
  const lensesLit = () => alens.filter((q) => q.on).length;
  function lensStart(q) {
    if (q.on || q.charging) return;
    q.charging = true; q.far = 0; SND.beacon(); activateGroup(q.id);
    const c = AST_LENS[q.k].col; burst(q.x, heightAt(q.x, q.z) + 2.4, q.z, 30, 4, 1, 0.45, c, 1, -1);
    say(lensesLit() === 6 ? `L'ultima lente, quella di ${lensName(q)}! Resisti finché si carica.` : `La lente di ${lensName(q)} si sveglia… e con lei le eco di ${lensName(q)}. Resta vicino e difenditi!`, true);
  }
  function updateLenses(dt) {
    for (const q of alens) {
      q.glow = damp(q.glow, q.on ? 1 : q.charging ? 0.3 + q.charge * 0.7 : 0, 3, dt);
      const y = heightAt(q.x, q.z), c = AST_LENS[q.k].col;
      if (q.charging) {
        const near = Math.hypot(P.x - q.x, P.z - q.z) < 12;
        if (near && !P.dead) q.charge = Math.min(1, q.charge + dt / ALENS_T);
        else if ((q.far += dt) > 1 && !seen.alFar) { seen.alFar = 1; say("La lente si carica solo se le resti vicino!"); }
        if (Math.random() < 0.5) emit(q.x + fr(-1, 1), y + fr(0.5, 3), q.z + fr(-1, 1), 0, fr(1, 3), 0, 0.8, 0.3, c[0], c[1], c[2], 1, 1, 0);
        if (q.charge >= 1) {
          q.charging = false; q.on = true; SND.piece(); addScore(200, q.x, y + 3.5, q.z); burst(q.x, y + 2.4, q.z, 50, 6, 1.1, 0.5, c, 1, -1); shake = Math.max(shake, 0.3);
          const n = lensesLit();
          if (n < 7) say(`La lente di ${lensName(q)} è accesa: ${n} su 7.`);
          zoneSave({});
        }
      }
      if (q.glow > 0.05) light(q.x, y + 2.6, q.z, 4 + q.glow * 6, c[0] * q.glow * 1.4, c[1] * q.glow * 1.4, c[2] * q.glow * 1.4);
    }
    if (Z.faro === 1) light(0, heightAt(0, 0) + 31, 0, 26 + lensesLit() * 3, 1.4, 1.2, 0.8); // the lantern of the lighthouse
  }
  // the lenses on their pedestals, and once lit a beam from each one to the lantern of the lighthouse
  const LANTERN = [0, 30.5, 0];
  function drawLenses() {
    const t = clock;
    if (Z.faro === 1 && lensesLit() < 7) { const dm = at(0, heightAt(0, 5.8) - 0.2, 5.8); mS(dm, 2.1, 3.6, 0.3); draw(ME.wall, dm, 0.22, 0.2, 0.3, 1, 0.05); }
    for (const q of alens) {
      // the light well of the keepers (the one of Ialina), its lamp turned to the lighthouse once lit
      const y = heightAt(q.x, q.z), c = AST_LENS[q.k].col, g = q.glow, m = at(q.x, y - 0.1, q.z, Math.atan2(-q.x, -q.z) + (q.on ? 0 : 0.9 + Math.sin(t * 0.3 + q.k) * 0.15), 1.15);
      draw(ME.faroLens, m, lerp(0.55, c[0] * 1.15, g), lerp(0.55, c[1] * 1.15, g), lerp(0.6, c[2] * 1.15, g), 1, g * 0.6);
    }
  }
  function beamTo(x, y, z, tx, ty, tz, w, r, g, b, a) {
    const dx = tx - x, dy = ty - y, dz = tz - z, d = Math.hypot(dx, dy, dz) || 1, m = at(x, y, z, Math.atan2(dx, dz));
    mRX(m, Math.acos(clamp(dy / d, -1, 1))); mS(m, w, d / 40, w); draw(ME.beam, m, r, g, b, a, 0, 0, 2);
  }
  function drawLensesGlow() {
    const t = clock, ly = heightAt(0, 0) + LANTERN[1];
    for (const q of alens) {
      const y = heightAt(q.x, q.z), c = AST_LENS[q.k].col;
      if (q.on) beamTo(q.x, y + 2.9, q.z, 0, ly, 0, 0.35, c[0], c[1], c[2], 0.22 + Math.sin(t * 2 + q.k) * 0.04);
      else if (q.charging) { const m = at(q.x, y + 0.1, q.z, t); const r = 2 + q.charge * 9; mS(m, r, 1, r); draw(ME.ring, m, c[0], c[1], c[2], 0.25 + Math.sin(t * 6) * 0.1, 0, 0, 2); const m2 = at(q.x, y, q.z); mS(m2, 0.6, 0.12 + q.charge * 0.12, 0.6); draw(ME.beam, m2, c[0], c[1], c[2], 0.3, 0, 0, 2); }
    }
    if (Z.faro === 1) {
      // the lantern turns like a lighthouse: two long beams over the plain, brighter with every lens lit
      const n = lensesLit(), a0 = t * 0.35, k = 0.08 + n * 0.025;
      for (const s of [0, Math.PI]) { const m = at(0, ly, 0, a0 + s); mRX(m, Math.PI / 2 - 0.08); mS(m, 2.6, 2.2, 2.6); draw(ME.beam, m, 1, 0.9, 0.6, k, 0, 0, 2); }
      // the door: dark while closed, a gate of light once open
      if (n >= 7) { const dm = at(0, heightAt(0, 5.8) - 0.2, 5.85); mS(dm, 2.1, 3.6, 0.3); draw(ME.wall, dm, 1.2, 1, 0.7, 0.55 + Math.sin(t * 3) * 0.1, 0, 0, 2); }
      const open = n >= 7;
      if (open) light(0, heightAt(0, 7) + 2, 7, 8, 1.4, 1.2, 0.7);
    }
  }

  // ---------- the Heart of the Lighthouse ----------
  const FA = { on: false, intro: 0, dead: false, phase: 0, st: "", t: 0, cd: 0, y: 0, hy: 5.6, open: 0, heart: 1, heartMax: 1, hit: 0, dt: 0, rot: 0, beams: 0, bk: 0, bw: 0, spin: 1,
    lens: [], shotT: 0, echoT: 0, strikes: [], cyc: 0, said: 0 };
  const FA_PH = ["", "le lenti", "la tempesta di luce", "il cuore"], FA_LR = 4.4, FA_LY = 3.9, FA_EDGE = 25;
  const _fq = [0, 0, 0], _fm = m4();
  function resetFaro() { FA.on = false; FA.intro = 0; FA.dead = false; FA.phase = 0; FA.open = 0; FA.lens = []; FA.strikes = []; FA.beams = 0; }
  const faGy = () => heightAt(0, 0);
  // where the Heart and each lens are now
  const faCore = (o) => { o[0] = 0; o[1] = faGy() + FA.y; o[2] = 0; return o; };
  function faLens(k, o) { const a = FA.rot + (k / 7) * TAU, y = faGy() + FA.y - FA.hy + FA_LY + Math.sin(clock * 1.3 + k) * 0.35; o[0] = Math.sin(a) * FA_LR; o[1] = y; o[2] = Math.cos(a) * FA_LR; return o; }
  function startFaro() {
    Object.assign(FA, { on: true, dead: false, phase: 1, st: "rise", t: 0, cd: 3, y: -2, open: 0, hit: 0, dt: 0, rot: 0, beams: 0, bk: 0, bw: 0, spin: 1, shotT: 3, echoT: 8, cyc: 0, said: 0, heartMax: 600 * diff.ehp });
    FA.heart = FA.heartMax; FA.strikes = [];
    FA.lens = AST_LENS.map(() => ({ hp: 100 * diff.ehp, max: 100 * diff.ehp, on: true, hit: 0 }));
    SND.roar(); shake = 0.8; burst(0, faGy() + 2, 0, 70, 9, 1.3, 0.6, [1.2, 1.1, 0.8], 1, -2);
  }
  const lensLeft = () => FA.lens.filter((q) => q.on).length;
  function faPhase(n) {
    FA.phase = n; FA.st = "roar"; FA.t = 0; FA.beams = 0; FA.open = 0; SND.roar(); shake = Math.max(shake, 0.8); addScore(500, 0, faGy() + 8, 0);
    if (n === 2) say("Quattro lenti in pezzi! Adesso i raggi sono due, e dal cielo cadono colonne di luce: guarda i cerchi a terra.", true);
    if (n === 3) say("Tutte e sette! Il cuore è scoperto, ma si protegge coi raggi. Quando si spengono scende stanco: è il momento di sparare.", true);
  }
  function lensBreak(k) {
    const s = FA.lens[k]; if (!s || !s.on) return; s.on = false; s.hp = 0;
    const c = AST_LENS[k].col; faLens(k, _fq); burst(_fq[0], _fq[1], _fq[2], 45, 7, 1, 0.45, c, 1, 8); SND.boom(); addScore(250, _fq[0], _fq[1] + 1, _fq[2]);
    for (let i = 0; i < 5; i++) tone(1200 + Math.random() * 1800, 0.35, "sine", 0.02, i * 0.04, 0.6);
    const left = lensLeft();
    if (!left) faPhase(3); else if (left === 3 && FA.phase === 1) faPhase(2); else say(`La lente di ${PLANETS[AST_LENS[k].pl].name} è in pezzi! Ne restano ${left}.`);
  }
  function hurtFaro(part, dmg) {
    if (FA.dead || FA.st === "rise") return;
    if (part < 7) {
      const s = FA.lens[part]; if (!s || !s.on) return; s.hp -= dmg; s.hit = 0.12; FA.hit = 0.06; SND.hit();
      if (s.hp <= 0) lensBreak(part);
    } else {
      if (FA.open <= 0) return;
      FA.heart -= dmg; FA.hit = 0.1; SND.hit();
      if (FA.heart <= 0) faDie();
    }
  }
  function faDie() {
    FA.dead = true; FA.st = "die"; FA.t = 0; FA.dt = 0; FA.open = 0; FA.beams = 0; FA.strikes = []; SND.roar(); shake = 1.2;
    addScore(4000, 0, faGy() + 8, 0);
    for (const e of EN) if (e.on && !e.dead) killEnemy(e);
    say("Ce l'hai fatta! Il Cuore del Faro si spegne… e si riaccende piano, con una luce calma. Le eco svaniscono.", true);
    say("Il capitano alla radio: «Le porte si aprono! Arriviamo!» Torna alla navetta: ce ne andiamo tutti insieme.");
  }
  // the beams: the lighthouse turns, and a beam stops at the first pillar it meets
  function faBeamLen(a) {
    const dx = Math.sin(a), dz = Math.cos(a); let L = FA_EDGE;
    for (const p of Z.faroPil || []) { const t = p[0] * dx + p[1] * dz; if (t <= 0) continue; const lx = p[0] - dx * t, lz = p[1] - dz * t; if (Math.hypot(lx, lz) < 1.25) L = Math.min(L, t - 0.9); }
    return L;
  }
  const faBeamA = (i) => FA.bk + (i / FA.beams) * TAU;
  function faBeamHit(dt) {
    if (FA.bw < 1 || P.dead || P.dodgeT > 0) return;
    for (let i = 0; i < FA.beams; i++) {
      const a = faBeamA(i), dx = Math.sin(a), dz = Math.cos(a), t = P.x * dx + P.z * dz, lat = Math.abs(P.x * dz - P.z * dx);
      if (t > 3 && lat < 0.95 && t < faBeamLen(a)) { hurtPlayer((FA.phase >= 3 ? 18 : 15) * diff.edmg, P.x - dx, P.z - dz, 8); sayOnce("faBeam", "Il raggio brucia! Schivalo con lo scatto mentre ti passa addosso, o mettiti dietro un pilastro."); return; }
    }
  }
  // the echoes: two creatures of a world whose lens is still whole (in the last phase, of any world)
  function faEcho() {
    let alive = 0; for (const e of EN) if (e.on && !e.dead) alive++;
    if (alive > 5) return;
    const ok = AST_LENS.map((q, k) => k).filter((k) => FA.phase >= 3 || FA.lens[k].on), k = ok[(Math.random() * ok.length) | 0]; if (k === undefined) return;
    const types = Object.keys(AST_LENS[k].t);
    for (let i = 0; i < 2; i++) { const a = fr(0, TAU), q = spawnEnemy(types[i % types.length], Math.sin(a) * 19, Math.cos(a) * 19, null); if (q && q.st === "rise") q.rise = 0.5; }
    sayOnce("faEcho", `Le lenti chiamano le eco dei loro mondi: ecco quelle di ${PLANETS[AST_LENS[k].pl].name}.`);
  }
  function faShoot() {
    // a lens still whole throws a shard of light at you
    const ks = FA.lens.map((q, k) => (q.on ? k : -1)).filter((k) => k >= 0); if (!ks.length) return;
    const n = FA.phase >= 2 ? 2 : 1;
    for (let i = 0; i < n; i++) { const k = ks[(Math.random() * ks.length) | 0]; faLens(k, _fq); const s = lob(_fq[0], _fq[1], _fq[2], P.x + P.vx * 0.45 + fr(-1, 1), P.z + P.vz * 0.45 + fr(-1, 1), false); if (s) s.glass = true; }
    SND.throw();
  }
  function updateFaro(dt) {
    if (Z.faro !== 2) return;
    if (FA.intro > 0 && !FA.on) {
      if (Math.hypot(P.x, P.z) < 21 || FA.intro > 1) { FA.intro += dt; if (FA.intro > 3) startFaro(); else if (FA.intro > 1.2) { shake = Math.max(shake, 0.15); if (Math.random() < 0.6) emit(fr(-3, 3), faGy() + 1.5, fr(-3, 3), 0, fr(2, 6), 0, 0.9, 0.4, 1.2, 1.1, 0.7, 1, 1, -1); } }
      return;
    }
    if (!FA.on) return;
    const V = FA; V.t += dt; V.hit = Math.max(0, V.hit - dt); V.open = Math.max(0, V.open - dt); V.cd -= dt;
    for (const s of V.lens) s.hit = Math.max(0, s.hit - dt);
    V.rot += dt * (V.phase >= 2 ? 0.75 : 0.5);
    let wantY = V.hy, beams = V.phase >= 3 ? 3 : V.phase === 2 ? 2 : 1;
    if (V.st === "die") {
      V.dt += dt; wantY = 2.9; beams = 0; V.bw = 0;
      if (Math.random() < 0.5) { faCore(_fq); burst(_fq[0] + fr(-1.5, 1.5), _fq[1] + fr(-1, 1.5), _fq[2] + fr(-1.5, 1.5), 6, 5, 0.9, 0.35, [1.2, 1.1, 0.8], 1, -1); }
      if (V.dt > 4.5 && !ending) ending = 0.01;
    } else if (V.st === "rise") {
      // the light gathers over the pedestal and the Heart rises, with its rings
      beams = 0; shake = Math.max(shake, 0.15);
      if (Math.random() < 0.6) emit(fr(-2, 2), faGy() + 1, fr(-2, 2), 0, fr(3, 6), 0, 0.9, 0.4, 1.2, 1.1, 0.7, 1, 1, -1);
      if (V.t > 3.2) { V.st = "fight"; V.t = 0; V.cd = 1.5; }
    } else if (V.st === "roar") {
      beams = 0; shake = Math.max(shake, 0.1);
      if (V.t > 1.8) { V.st = "fight"; V.t = 0; V.cd = 1.2; faEcho(); }
    } else if (V.st === "fight") {
      // the beams sweep the terrace; the lenses throw shards; now and then the echoes come
      V.shotT -= dt; V.echoT -= dt;
      if (V.phase < 3 && V.shotT <= 0) { V.shotT = V.phase >= 2 ? fr(2.2, 3) : fr(2.8, 3.8); faShoot(); }
      if (V.echoT <= 0) { V.echoT = V.phase >= 3 ? fr(13, 17) : fr(15, 20); faEcho(); }
      if (V.phase >= 2 && V.cd <= 0) {
        // a column of light where you stand (and, in the last phase, one where you are going)
        V.cd = V.phase >= 3 ? fr(3.2, 4.2) : fr(2.4, 3.2);
        for (let i = 0; i < (V.phase >= 3 ? 2 : 1); i++) { const lead = i ? 1.2 : 0.2, x = P.x + P.vx * lead, z = P.z + P.vz * lead; if (walkAt(x, z) > 0.3) V.strikes.push({ x, z, t: 0 }); }
        SND.tele();
      }
      // the last phase: the beams go out every few seconds and the Heart sinks, tired and open
      if (V.phase >= 3 && V.t > (V.heart < V.heartMax * 0.5 ? 6 : 7.5)) { V.st = "tired"; V.t = 0; say(seen.faTired ? "Scende! Spara al cuore!" : "I raggi si spengono e il Cuore scende stanco: il cuore è scoperto, spara!", true); seen.faTired = 1; }
    } else if (V.st === "tired") {
      beams = 0; wantY = 3.1; V.open = 0.2;
      if (Math.random() < 0.3) { faCore(_fq); emit(_fq[0], _fq[1], _fq[2], fr(-2, 2), fr(1, 3), fr(-2, 2), 0.6, 0.3, 1.2, 1.0, 0.6, 1, 1, 0); }
      if (V.t > 4.5) {
        // it rises again with a ring of light that runs over the ground: dash through it
        V.st = "fight"; V.t = 0; SND.boom(); shake = Math.max(shake, 0.5);
        const s = SW.find((q) => !q.on); if (s) Object.assign(s, { on: true, x: 0, z: 0, r: 0.5, max: 20, t: 0, hit: false, dmg: 16 * diff.edmg, el: true });
        sayOnce("faRing", "Un anello di luce corre sul terreno! Saltaci attraverso con lo scatto.");
        V.spin = -V.spin;
      }
    }
    // the beams: they light up slowly (a thin line first), then burn
    if (beams !== V.beams) { V.beams = beams; V.bw = 0; if (beams) { V.bk = Math.atan2(P.x, P.z) + Math.PI * 0.6 * V.spin; sayOnce("faBeam0", "Il raggio del faro! Quando passa, schivalo con lo scatto o riparati dietro un pilastro."); } }
    if (V.beams) { V.bw = Math.min(1, V.bw + dt / 1.3); if (V.bw >= 1) V.bk += dt * V.spin * (V.phase >= 3 ? (V.heart < V.heartMax * 0.5 ? 0.85 : 0.7) : V.phase === 2 ? 0.6 : 0.5); faBeamHit(dt); }
    // the columns of light: a ring on the ground, then the light falls
    for (const s of V.strikes) {
      s.t += dt;
      if (s.t >= 1.15 && !s.hit) { s.hit = true; burst(s.x, heightAt(s.x, s.z) + 0.5, s.z, 26, 6, 0.8, 0.45, [1.2, 1.1, 0.7], 1, -1); noise(0.25, 0.05, 900); if (!P.dead && P.dodgeT <= 0 && Math.hypot(P.x - s.x, P.z - s.z) < 2.3) hurtPlayer(16 * diff.edmg, s.x, s.z, 7); }
    }
    V.strikes = V.strikes.filter((s) => s.t < 1.6);
    V.y = damp(V.y, wantY, V.st === "rise" ? 1.2 : 2.2, dt);
    // nobody walks onto the pedestal
    if (!P.dead) { const pd = Math.hypot(P.x, P.z); if (pd < 3.6 && pd > 0.001) { P.x = (P.x / pd) * 3.6; P.z = (P.z / pd) * 3.6; } }
    faCore(_fq); light(_fq[0], _fq[1], _fq[2], V.open > 0 ? 14 : 10, 1.6, 1.3, 0.8);
  }
  // the parts that can be hit: the lenses still whole, the Heart while open
  function faParts(fn) {
    if (!FA.on || FA.dead || FA.st === "rise") return;
    for (let k = 0; k < 7; k++) if (FA.lens[k].on) fn(k, faLens(k, _fq));
    if (FA.open > 0) fn(7, faCore(_fq));
  }
  function faBolt(ox, oy, oz, b) {
    if (!FA.on || FA.dead) return false;
    let hit = false;
    faParts((i, p) => { if (!hit && segPoint(ox, oy, oz, b.x, b.y, b.z, p[0], p[1], p[2]) < (i < 7 ? 0.95 : 1.7)) { hurtFaro(i, b.dmg); burst(b.x, b.y, b.z, 6, 3, 0.3, 0.22, i < 7 ? AST_LENS[i].col : [1.3, 1.1, 0.7]); hit = true; } });
    if (!hit) {
      faCore(_fq);
      if (FA.st !== "rise" && segPoint(ox, oy, oz, b.x, b.y, b.z, _fq[0], _fq[1], _fq[2]) < 2) {
        hit = true; SND.clank(); burst(b.x, b.y, b.z, 5, 3, 0.3, 0.25, [1, 1, 0.8], 1, 6);
        if (!seen.faSkin) { seen.faSkin = 1; say(FA.phase < 3 ? "Gli anelli dei custodi proteggono il Cuore! Prima rompi le lenti che gli girano intorno." : "Il cuore è chiuso: aspetta che i raggi si spengano e scenda."); }
      }
    }
    return hit;
  }
  function faBlast(x, y, z, dmg) { faParts((i, p) => { if (Math.hypot(p[0] - x, p[2] - z) < grenR() + 1.4 && Math.abs(p[1] - y) < 6) hurtFaro(i, dmg * 0.7); }); }
  function faAim() {
    let bd = 1e9, ok = false;
    faParts((i, p) => { const vx = p[0] - RO[0], vy = p[1] - RO[1], vz = p[2] - RO[2], t = vx * RD[0] + vy * RD[1] + vz * RD[2]; if (t < 0) return; const qx = RO[0] + RD[0] * t - p[0], qy = RO[1] + RD[1] * t - p[1], qz = RO[2] + RD[2] * t - p[2], d = qx * qx + qy * qy + qz * qz; if (d < (i === 7 ? 4 : 2.5) && d < bd) { bd = d; ok = true; AIM.x = p[0]; AIM.y = p[1]; AIM.z = p[2]; } });
    if (ok) AIM.yaw = Math.atan2(AIM.x - P.x, AIM.z - P.z);
    return ok;
  }
  function faTouch(yaw) {
    let bd = 0.6, ok = false;
    faParts((i, p) => { if (Math.hypot(p[0] - P.x, p[2] - P.z) > 32) return; const a = Math.abs(angDiff(yaw, Math.atan2(p[0] - P.x, p[2] - P.z))) - (i === 7 ? 0.25 : 0); if (a < bd) { bd = a; ok = true; AIM.x = p[0]; AIM.y = p[1]; AIM.z = p[2]; } });
    return ok;
  }
  function drawFaro() {
    if (Z.faro === 1) { drawLenses(); return; }
    if (Z.faro !== 2 || !FA.on) return;
    const V = FA, t = clock, die = V.dead ? Math.min(1, V.dt / 3) : 0;
    faCore(_fq);
    // the three rings of the keepers turn round the Heart on three axes (slower and lower once it is open or dying)
    const sp = V.st === "tired" ? 0.3 : V.dead ? 0.15 : 1;
    for (let k = 0; k < 3; k++) {
      const m = at(_fq[0], _fq[1], _fq[2], t * 0.4 * sp * (k % 2 ? -1 : 1) + k * 1.1); mRX(m, k === 1 ? Math.PI / 2 + Math.sin(t * 0.3) * 0.4 : Math.sin(t * 0.5 + k) * 0.5); mRZ(m, t * (0.7 + k * 0.25) * sp * (k ? 1 : -1));
      const s = (1.55 - k * 0.22) * (1 + V.open * 0.4); mS(m, s, s, s * 2.4);
      draw(ME.portalR0, m, 1.1, 1.0, 0.85, 1, 0.15 + (V.open > 0 ? 0.25 : 0) + V.hit * 2);
    }
    // the seven lenses, each the colour of its world
    for (let k = 0; k < 7; k++) {
      const s = V.lens[k]; if (!s || !s.on) continue;
      const c = AST_LENS[k].col; faLens(k, _fq);
      const m = at(_fq[0], _fq[1], _fq[2], Math.atan2(_fq[0], _fq[2]), 1.7);
      draw(ME.prismC, m, c[0] * (1 + s.hit * 3), c[1] * (1 + s.hit * 3), c[2] * (1 + s.hit * 3), 1, 0.7 + s.hit * 3 + (1 - s.hp / s.max) * 0.6);
    }
    // the Heart: a ball of light, white hot while open
    faCore(_fq);
    const o = V.open > 0 ? 1 : 0, k = (1.25 + o * 0.35 + V.hit * 0.5) * (1 - die * 0.5) + Math.sin(t * 4) * 0.05, m = at(_fq[0], _fq[1], _fq[2], t * 0.8); mS(m, k, k, k);
    draw(ME.faroCore, m, 1.3, 1.1 + o * 0.2, 0.7 + o * 0.4, 1, 1.2 + o * 0.8 + Math.sin(t * 9) * 0.15 * o);
  }
  function drawFaroGlow() {
    drawLensesGlow();
    if (Z.faro !== 2) return;
    const t = clock, gy = faGy();
    // the old ring of light on the floor of the terrace
    { const m = at(0, gy + 0.06, 0, t * 0.05); mS(m, 21.5, 1, 21.5); draw(ME.ring, m, 1, 0.85, 0.5, 0.12, 0, 0, 2); }
    if (!FA.on) return;
    const V = FA;
    faCore(_fq);
    { const m = at(_fq[0], _fq[1], _fq[2], t); const k = 2.6 + V.open * 2 + Math.sin(t * 3) * 0.2; mS(m, k, k, k); draw(ME.orb, m, 1.3, 1.1, 0.6, 0.35, 2, 0, 2); }
    // the beams: from the pedestal out to the first pillar, thin while they light up
    for (let i = 0; i < V.beams; i++) {
      const a = faBeamA(i), L = faBeamLen(a), w = V.bw >= 1 ? 1.5 + Math.sin(t * 20) * 0.1 : 0.25, m = at(0, gy + 1.15, 0, a); mRX(m, Math.PI / 2); mS(m, w, L / 40, w);
      draw(ME.beam, m, 1.3, 1.1, 0.6, V.bw >= 1 ? 0.75 : 0.25 + V.bw * 0.3, 0, 0, 2);
      if (V.bw >= 1) { const ex = Math.sin(a) * L, ez = Math.cos(a) * L; light(ex, gy + 1.2, ez, 6, 1.6, 1.3, 0.7); if (Math.random() < 0.5) emit(ex, gy + 1.2, ez, fr(-1, 1), fr(0.5, 2), fr(-1, 1), 0.4, 0.3, 1.2, 1.1, 0.6, 1, 1, 0); }
    }
    // the columns of light: a ring that closes, then the light
    for (const s of V.strikes) {
      const y = heightAt(s.x, s.z) + 0.1;
      if (s.t < 1.15) { const m = at(s.x, y, s.z, t * 2); const r = 2.3 * (1.6 - s.t * 0.52); mS(m, r, 1, r); draw(ME.ring, m, 1.3, 1.1, 0.5, 0.4 + Math.sin(t * 18) * 0.2, 0, 0, 2); }
      else { const m = at(s.x, y - 0.2, s.z); const k = 1 - (s.t - 1.15) / 0.45; mS(m, 2.2 * k + 0.2, 1, 2.2 * k + 0.2); draw(ME.beam, m, 1.4, 1.2, 0.7, 0.6 * k, 0, 0, 2); }
    }
  }

  // ---------- the scenery of Astrea: the lighthouse, the lifeboat, the ruins of the keepers, the terrace ----------
  function faroDecor() {
    const p = PAL, rockA = hex(p.r1), rockB = hex(p.r2), stone = hex("#bdb6cc"), stoneD = hex("#8d86a4"), gold = hex("#ffd890"), dark = hex("#2a2638");
    const crA = hex("#ffe2a0"), crB = hex("#c8b0ff");
    const rock = (b, seed, squash, r = 1, sink = 0.45) => { mS(b.m, r, r * squash, r); mT(b.m, 0, -sink, 0); b.model(RG["rock" + (seed & 3)], rockA, rockB); };
    const pillar = (x, zz, h, broken, colR = 0.8) => put(x, zz, rr(0, 1), 1, (b) => { const y = heightAt(x, zz), yw = rr(0, 1); b.model(RG.colB); b.at(x, y + 0.5, zz, yw, 1, h, 1); b.model(RG.colS); b.at(x, y + 0.5 + h, zz, yw); b.model(broken ? RG.colX : RG.colT); }, colR, h + 1);
    // boulders, and crystals of light on the slopes
    scatter(26, -0.5, 2.5, (x, zz) => { if (!clear(x, zz, 2)) return; const s = rr(0.6, 1.4); put(x, zz, rr(0, TAU), s, (b) => rock(b, (R() * 1000) | 0, rr(0.5, 0.9)), 0.85, 2, s, -0.2); });
    scatter(40, -6, -1, (x, zz) => { const s = rr(2, 4.5); put(x, zz, rr(0, TAU), s, (b) => rock(b, (R() * 1000) | 0, rr(0.6, 1.1)), 0, 0, s, -0.5); });
    scatter(Z.faro === 2 ? 34 : 50, -7, -0.6, (x, zz) => {
      const n = 2 + ((R() * 4) | 0), big = rr(1.2, 2.8), col = R() < 0.55 ? crA : crB;
      for (let i = 0; i < n; i++) put(x + rr(-1, 1), zz + rr(-1, 1), rr(0, TAU), big * rr(0.5, 1), (b) => { b.m = mRZ(mRX(b.m, rr(-0.35, 0.35)), rr(-0.35, 0.35)); b.model(RG["crys" + (i & 1)], col); }, 0, 0, big * rr(0.5, 1), -0.2);
    });
    scatter(160, 0.3, 14, (x, zz) => put(x, zz, rr(0, TAU), rr(0.5, 1), (b) => { b.sway = 0.4; const c = mixc(hex("#9a98c0"), hex("#d8d0f0"), R()); b.tri(-0.2, 0, 0, 0.2, 0, 0, rr(-0.1, 0.1), rr(0.25, 0.5), 0.05, c); b.tri(0, 0, -0.2, 0, 0, 0.2, 0.05, rr(0.25, 0.5), rr(-0.1, 0.1), c); }));
    if (Z.faro === 1) {
      // the lighthouse of the keepers: a stone drum, a tapering tower with bands of gold, the lantern of light, the cap
      put(0, 0, 0, 1, (b) => {
        b.prism(5.7, 5.3, 4, 14, stoneD, 0, 0, 0, stone);
        b.rel(0, 4, 0); b.prism(4.6, 3.4, 24, 14, stone, 0, 0, 0, stone);
        for (const [y, r] of [[4.2, 4.62], [11, 4.28], [18, 3.94], [25, 3.6]]) { b.rel(0, y, 0); b.prism(r, r - 0.02, 0.35, 14, gold, 0.7); }
        for (let i = 0; i < 6; i++) { const a = (i / 6) * TAU + 0.5, y = 8 + i * 3, r = 4.6 - ((y - 4) / 24) * 1.2; b.rel(Math.sin(a) * r, y, Math.cos(a) * r, a); b.box(0.7, 1.4, 0.2, gold, 1.1); }
        b.rel(0, 28, 0); b.prism(4.6, 4.6, 0.7, 14, stoneD, 0, 0, 0, stone);
        b.rel(0, 28.7, 0); b.prism(2.4, 2.4, 3.6, 10, gold, 1.4, 0, 0, gold, false);
        for (let i = 0; i < 6; i++) { const a = (i / 6) * TAU; b.rel(Math.sin(a) * 2.6, 28.7, Math.cos(a) * 2.6, a); b.box(0.3, 3.6, 0.3, stoneD); }
        b.rel(0, 32.3, 0); b.prism(3.2, 0.3, 3.2, 10, stoneD, 0, 0, 0, stone);
        // the door frame, to the south
        b.rel(0, 3.6, 5.75); b.box(3, 0.6, 0.6, gold, 0.6);
      }, 5.9, 40);
      // the lenses (drawn on their own), each in a ring of broken pillars
      for (const q of Z.lenses) {
        for (let i = 0; i < 4; i++) { const a = Math.atan2(q[0], q[1]) + Math.PI / 4 + (i / 4) * TAU, x = q[0] + Math.sin(a) * 5.6, zz = q[1] + Math.cos(a) * 5.6; if (walkAt(x, zz) > 1) pillar(x, zz, i % 2 ? rr(1.4, 2.6) : rr(3.4, 4.6), i % 2 === 1); }
      }
      // the lifeboat of the Pellicano, landed hard: a smaller ship, scorched, with its hatch open
      const sx = -37, sz = 48;
      put(sx, sz, 2.1, 0.72, (b) => { mR(b); b.model(RG.shipK); }, 2.4, 3);
      scatter(10, 0.5, 6, (x, zz) => { if (Math.hypot(x - sx, zz - sz) > 9 || Math.hypot(x - sx, zz - sz) < 4) return; put(x, zz, rr(0, TAU), rr(0.4, 0.8), (b) => rock(b, (R() * 99) | 0, 0.6), 0, 0); }, 80);
      // ruins along the ring
      scatter(18, 1.5, 6, (x, zz) => { if (!clear(x, zz, 2.5) || Math.hypot(x, zz) < 16) return; const br = R() < 0.6; pillar(x, zz, br ? rr(1.2, 3) : rr(4, 6), br); });
    } else {
      // the terrace on top of the lighthouse: the pedestal of the Heart and seven low pillars for cover
      put(0, 0, 0, 1, (b) => { b.prism(3.3, 3.1, 1.1, 16, stoneD, 0, 0, 0, stone); b.rel(0, 1.1, 0); b.prism(2.5, 2.3, 0.35, 16, gold, 0.9); b.rel(0, 1.45, 0); b.prism(1.2, 0.6, 0.5, 8, dark, 0); }, 3.4, 2);
      for (const q of Z.faroPil) pillar(q[0], q[1], 3.4, false, 1.15);
      // a low wall of old blocks round the edge, with gaps
      for (let i = 0; i < 26; i++) { const a = (i / 26) * TAU + 0.05; if (Math.abs(angDiff(a, 0)) < 0.35) continue; const x = Math.sin(a) * 25.2, zz = Math.cos(a) * 25.2; if (i % 4 === 3) continue; put(x, zz, a, 1, (b) => b.model(RG.block, stone, stoneD), 0, 0); }
    }
  }
  function mR(b) { mT(b.m, 0, 0.25, 0); mRX(b.m, 0.12); mRZ(b.m, -0.2); }

  // ---------- the end of the journey ----------
  function finaleDone() {
    const first = !astWon();
    if (first) { addScore(8000 + lives * 600); cur += 150; }
    state = "end"; keysUp(); if (document.pointerLockElement) document.exitPointerLock();
    OW.fin = 1; addTrophy("faro"); feat("faro");
    logDiary("fin", "La rotta delle stelle è finita: il faro di Astrea è tornato calmo, e i quattro della scialuppa vivono alla base.");
    const record = saveRecord();
    store(SAVE_KEY, JSON.stringify({ z: OWI, up, cr: cur, sc: score, lv: DIFFICULTIES[difficulty].lives, b: -1, st: 0, d: difficulty, ow: OW, got: OW.got, fl: OW.fl }));
    const three = ["mira", "bruno", "tea"].filter((id) => QI[id] && qDone(QI[id]));
    const home = three.length === 3 ? "Alla base li aspettano Mira, Bruno e Tea. L'equipaggio del Pellicano è di nuovo tutto insieme: sette su sette."
      : three.length ? `Alla base li aspetta${three.length > 1 ? "no" : ""} ${three.map((id) => CREW[id].name).join(" e ")}. Il capitano vuole ritrovare anche ${3 - three.length > 1 ? "gli altri" : "l'ultimo"}: su Vesper ci sono ancora capsule da svegliare.`
        : "Su Vesper, però, tre capsule aspettano ancora: Mira, Bruno e Tea dormono nelle loro capsule. Il capitano vuole svegliarli tutti.";
    menu = () => showOverlay(
      `<h3>ASTREA · LA ROTTA DELLE STELLE</h3><h2>TUTTI A CASA</h2>
       <p>Il Cuore del Faro si spegne, e un attimo dopo si riaccende piano: una luce calma, color miele. Le sette lenti tornano a guardare i loro mondi, e le eco si sciolgono come brina.</p>
       <p>Dalla porta del faro escono in quattro: il capitano Dario Conti, Livia Marchetti, la navigatrice, Irene Bassi, la biologa, e Nico Sartori, il cuoco, con una borsa piena di caffè. La scialuppa ci segue fino a Vesper. ${home}</p>
       <p>ORA: «Adesso il faro tiene accesa la rotta: da Vesper a Ialina, sette mondi uniti da una luce sola. Chissà, magari un giorno la vedrà anche qualcuno da casa. Grazie, davvero.»</p>
       <p>${first ? "Premio: <b>◆ 150</b> cristalli e un trofeo per la bacheca. " : ""}Punti: <b>${nf(score)}</b> · ${diff.label}</p>
       ${record ? "<p style='color:var(--gold)'>★ NUOVO RECORD! ★</p>" : ""}
       <div class="row"><button class="start" data-start data-mode="resume">TORNA SU VESPER</button></div>
       <p class="muted">Il viaggio continua: la base, i pianeti e le zone segrete ti aspettano, e Astrea resta nel menu del viaggio.</p>`);
    menu(); syncControls();
  }
