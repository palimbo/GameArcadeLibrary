  // =====================================================================
  // The Arena of the Echoes: rounds of creatures without end (the zone is at the end of 09-zone.js)
  // =====================================================================
  // It opens in the journey menu once the Mother of the Swarm is down. The first round starts when you walk into the
  // ring; each round sends more echoes, a new kind of creature every few rounds (Vesper's first, then those of the
  // planets already reached), and every fifth round a champion: a bigger, tougher creature with its own bar. After a
  // round ORA offers three gifts and you take one; they last until the run ends. Each round won gives crystals, every
  // fifth one minerals for the base, rounds 10, 20 and 30 a trophy. Falling here costs no reserve: the run ends, the
  // record is the highest round won for each difficulty ("vesp-arena-<difficulty>"), and the points made in the arena
  // do not count in the score of the adventure.
  const AR_POOL = [
    [["swarm", 1], ["spit", 2], ["fly", 3], ["armor", 4]], // Vesper: one more kind each round, the armoured one from round 4
    [["crab"], ["jelly"]], [["spark"], ["beetle"]], [["toad"]], [["ray"]], [["scorp"]], [["gspider"], ["gmoth"]], // then a planet every three rounds
  ];
  const AR_PLN = ["", "le chele e le meduse di Nerea", "le scintille e gli scarabei di Brontea", "i rospi di Limora", "le razze di Zefira", "gli scorpioni di Arenia", "i ragni e le falene di vetro di Ialina"];
  const AR_CHAMP = ["armor", "crab", "beetle", "toad", "beetle", "scorp", "gspider"]; // the champion of each planet (Zefira's flies, so a beetle)
  const AR_BONUS = [
    { k: "dmg", v: 0.12, name: "Colpi più forti", txt: "il blaster fa il 12% di danni in più" },
    { k: "rate", v: 0.1, name: "Dito svelto", txt: "spari il 10% più in fretta" },
    { k: "hp", v: 20, name: "Tuta imbottita", txt: "+20 di salute massima" },
    { k: "sh", v: 20, name: "Scudo di luce", txt: "+20 di scudo, che si ricarica" },
    { k: "gren", v: 1, name: "Tasca in più", txt: "+1 granata" },
    { k: "arm", v: 0.08, max: 0.4, name: "Piastre leggere", txt: "i colpi ti fanno l'8% di danni in meno" },
    { k: "cura", name: "Cura piena", txt: "salute, scudo e granate al massimo" },
  ];
  const AR_TRO = [[10, "bronzo", [1, 0.62, 0.32]], [20, "argento", [0.85, 0.9, 1]], [30, "oro", [1.25, 1, 0.4]]];
  const AR_REST = 8, AR_MAXON = 18, AR_MAXQ = 40, AR_FIRST = 3;
  const arKey = (d = difficulty) => `vesp-arena-${d}`;
  const arBest = (d) => parseInt(load(arKey(d)), 10) || 0;
  const arOpen = () => (OW.tro || []).includes("boss0") || (OW.done || []).includes(4);
  // ARN.st: "wait" (not inside yet), "count" (the next round is coming), "fight", "rest" (a round won, the gifts)
  const ARN = { on: false, st: "", t: 0, round: 0, won: 0, q: [], qT: 0, gid: "", b: {}, gifts: [], s0: 0, best0: 0, cr: 0, min: {}, champ: null, pick: null, banner: 9, fresh: [] };
  // a trial run from "Scegli il mondo": the arena straight away, with all the planets and a kit, and nothing saved
  // (no save, no record, no trophies or feats), so the game in course stays as it was
  let TRIAL = false;
  const arB = (k) => (ARN.on && Z.arena ? ARN.b[k] || 0 : 0); // what the gifts add (through qB, see 19b)
  function arenaLeave() { if (!ARN.on) return; score = ARN.s0; ARN.on = false; } // the points of the arena stay in the arena
  function arenaStart() {
    ARN.on = !!Z.arena; if (!ARN.on) return;
    Object.assign(ARN, { st: "wait", t: 0, round: 0, won: 0, q: [], qT: 0, gid: "", b: {}, gifts: [], s0: score, best0: arBest(), cr: 0, min: {}, champ: null, pick: null, banner: 9, fresh: [] });
  }
  // the kinds of creature of round n, and those that come for the first time
  function arTypes(n) {
    const o = [];
    for (const [t, r] of AR_POOL[0]) if (n >= r) o.push(t);
    const reach = Math.min(AR_POOL.length - 1, OW.reach || 0);
    for (let k = 1; k <= reach; k++) if (n >= 3 * k + 1) for (const [t] of AR_POOL[k]) o.push(t);
    return o;
  }
  const arNew = (n) => { const a = arTypes(n), b = n > 1 ? arTypes(n - 1) : []; return a.filter((t) => !b.includes(t)); };
  const arHpK = (n) => 1 + Math.max(0, n - 8) * 0.06; // after round 8 the echoes get tougher, a little each round
  // the queue of a round: a budget of points spent on the kinds of the round, the new ones twice as likely
  function arQueue(n) {
    const types = arTypes(n), fresh = arNew(n), q = [];
    let budget = Math.round((40 + n * 24) * diff.count);
    const w = types.map((t) => (fresh.includes(t) ? 2 : 1) * (t === "armor" || t === "beetle" ? 0.6 : 1)), wt = w.reduce((a, b) => a + b, 0);
    while (budget > 0 && q.length < AR_MAXQ) {
      let r = Math.random() * wt, i = 0; while (r > w[i] && i < types.length - 1) r -= w[i++];
      q.push(types[i]); budget -= ET[types[i]].pts;
    }
    for (const t of fresh) if (!q.includes(t)) q[0] = t; // a new kind always shows up in its first round
    return q;
  }
  function arNextRound() {
    const n = ++ARN.round;
    ARN.st = "fight"; ARN.t = 0; ARN.qT = 0.6; ARN.banner = 0; ARN.champ = null;
    ARN.gid = "arena" + n; ARN.q = arQueue(n); ARN.fresh = arNew(n);
    if (n % 5 === 0) ARN.q.push("champ"); // the champion comes last
    groups[ARN.gid] = { def: { id: ARN.gid, x: 0, z: 0, t: {} }, active: true, alive: 0, cleared: false };
    SND.roar();
    const pl = AR_POOL.findIndex((p, k) => k > 0 && p.some(([t]) => ARN.fresh.includes(t)));
    if (n % 5 === 0) say(`Round ${n}: arriva un campione! È più grosso e più forte, e ha una barra tutta sua.`, true);
    else if (pl > 0) say(`Round ${n}: l'anello ricorda un altro mondo. Arrivano ${AR_PLN[pl]}!`, true);
    else if (n === 1) say("Round 1! Arrivano dai bordi dell'arena: tieniti al centro e usa i pilastri.", true);
  }
  const _ap = [0, 0];
  function arSpawnAt(o) { // a free spot on the ring, away from you
    for (let t = 0; t < 30; t++) {
      const a = fr(0, TAU), r = fr(14, AR_R - 3), x = Math.sin(a) * r, z = Math.cos(a) * r;
      if (Math.hypot(x - P.x, z - P.z) > 9 && walkAt(x, z) > 1.5 && freeAt(x, z, 0.9)) { o[0] = x; o[1] = z; return o; }
    }
    o[0] = -P.x * 0.7; o[1] = -P.z * 0.7; return o;
  }
  function arSpawn(type, champ) {
    arSpawnAt(_ap);
    const e = spawnEnemy(type, _ap[0], _ap[1], ARN.gid); if (!e) return null;
    groups[ARN.gid].alive++;
    const k = arHpK(ARN.round); e.hp *= k; e.max *= k;
    if (champ) {
      // a champion: the same creature, bigger and tougher, that does not run away
      const T = ET[type], big = 1.7;
      e.T = Object.assign({}, T, { r: T.r * big, h: T.h * big, dmg: T.dmg * 1.5, spd: T.spd * 0.92, pts: T.pts * 6 });
      e.hp = e.max = T.hp * diff.ehp * (6 + ARN.round * 0.6); e.big = big; e.fled = true; e.champ = true; e.chips = (T.chips || 0) * 2;
      ARN.champ = e;
      light(e.x, e.y + 2, e.z, 10, 2.4, 1.4, 0.6);
    }
    return e;
  }
  function arAlive() { let n = 0; for (const e of EN) if (e.on && !e.dead && e.group === ARN.gid) n++; return n; }
  function arRoundDone() {
    const n = ARN.round; ARN.won = n; ARN.st = "rest"; ARN.t = 0; ARN.pick = null; ARN.champ = null;
    const cr = 3 + Math.floor(n / 2); cur += cr; ARN.cr += cr;
    let txt = `Round ${n} superato! +${cr} cristalli.`;
    if (n % 5 === 0) {
      // minerals for the base, as many as the backpack takes
      OW.inv = OW.inv || {}; let got = 0;
      for (const [id, k] of [["fe", 4], ["cu", 4], ["ic", 3], ["qz", 3]].concat(n >= 10 ? [["ti", 1], ["am", 1]] : [])) {
        const a = Math.max(0, Math.min(k, cap() - (OW.inv[id] || 0))); if (!a) continue;
        OW.inv[id] = (OW.inv[id] || 0) + a; ARN.min[id] = (ARN.min[id] || 0) + a; got += a;
      }
      if (got) txt += " E un carico di minerali per la base.";
    }
    for (const [r, name] of AR_TRO) if (n === r && !TRIAL) { addTrophy("arena" + r); txt += ` Il trofeo d'${name} è tuo!`; }
    if (n === 10 && !TRIAL) feat("gladiatore");
    if (n > arBest() && !TRIAL) store(arKey(), String(n));
    P.hp = Math.min(maxHp(), P.hp + maxHp() * 0.25); // a breath between the rounds
    SND.piece(); say(txt, true);
  }
  // the three gifts after a round: never the same twice in a row, the cure only when it helps
  function arGifts() {
    const hurt = P.hp < maxHp() * 0.6 || P.gren < grenMax() - 1;
    const ok = AR_BONUS.filter((g) => (g.k !== "cura" || hurt) && !(g.max && (ARN.b[g.k] || 0) >= g.max));
    for (let i = ok.length - 1; i > 0; i--) { const j = (Math.random() * (i + 1)) | 0; [ok[i], ok[j]] = [ok[j], ok[i]]; }
    return ok.slice(0, 3);
  }
  function arPickOpen() {
    ARN.pick = arGifts();
    state = "shop"; keysUp(); if (document.pointerLockElement) document.exitPointerLock();
    menu = arPickMenu; arPickMenu(); syncControls();
  }
  function arPickMenu() {
    const n = ARN.round, g = ARN.pick || [];
    showOverlay(`<h3>ARENA DELLE ECO · ROUND ${n} SUPERATO</h3><h2>SCEGLI UN DONO</h2>
      <p>ORA: «${n % 5 === 0 ? "Un campione in meno! " : ""}Prendine uno: dura finché resti nell'arena.»</p>
      <div class="upgs">${g.map((q, i) => `<button type="button" class="upg" data-arbonus="${i}">${q.name.toUpperCase()}<span>${q.txt}</span></button>`).join("")}</div>
      <p class="muted">Round superati: <b>${ARN.won}</b> · record ${diff.label.toLowerCase()}: <b>${Math.max(ARN.best0, ARN.won)}</b>${ARN.gifts.length ? " · doni: " + ARN.gifts.join(", ") : ""}</p>`, true);
  }
  function arPick(i) {
    const g = ARN.pick && ARN.pick[i]; if (state !== "shop" || !g) return;
    if (g.k === "cura") { P.hp = maxHp(); P.sh = shMax(); P.gren = grenMax(); }
    else {
      ARN.b[g.k] = (ARN.b[g.k] || 0) + g.v;
      if (g.k === "hp") P.hp += g.v; if (g.k === "sh") P.sh = Math.min(shMax(), P.sh + g.v); if (g.k === "gren") P.gren = Math.min(grenMax(), P.gren + 1);
    }
    ARN.gifts.push(g.name.toLowerCase()); SND.rare();
    ARN.pick = null; ARN.st = "count"; ARN.t = 0;
    state = "play"; menu = null; overlay.classList.add("hidden"); lastT = performance.now(); syncControls();
  }
  function updateArena(dt) {
    if (!Z.arena || !ARN.on || P.dead) return;
    ARN.t += dt; ARN.banner += dt;
    const inside = Math.hypot(P.x, P.z) < AR_R - 3;
    if (ARN.st === "wait") { if (inside) { ARN.st = "count"; ARN.t = 0; } return; }
    if (ARN.st === "count") { if (!inside) ARN.t = Math.min(ARN.t, 0); else if (ARN.t >= (ARN.round ? AR_REST : AR_FIRST)) arNextRound(); return; }
    if (ARN.st === "rest") {
      if (ARN.pick) { ARN.pick = null; ARN.st = "count"; ARN.t = 0; return; } // the gifts closed without a choice
      if (ARN.t > 1.6) arPickOpen();
      return;
    }
    // the fight: the echoes come out a few at a time, with the champion last
    ARN.qT -= dt;
    if (ARN.qT <= 0 && ARN.q.length && arAlive() < AR_MAXON) {
      const t = ARN.q.shift(); ARN.qT = 0.45;
      if (t !== "champ") arSpawn(t, false);
      else { const r = Math.min(AR_CHAMP.length - 1, OW.reach || 0); arSpawn(AR_CHAMP[(ARN.round / 5 - 1) % (r + 1)], true); }
    }
    const g = groups[ARN.gid];
    if (!ARN.q.length && g && g.alive <= 0 && ARN.t > 1) arRoundDone();
  }
  // the compass: towards the ring, or the nearest echo
  function arenaObj(o) {
    o.x = 0; o.z = 0;
    if (ARN.st === "wait") { o.label = "Entra nell'arena"; return o; }
    if (ARN.st === "fight") {
      let best = 1e9; for (const e of EN) if (e.on && !e.dead && e.group === ARN.gid) { const d = Math.hypot(e.x - P.x, e.z - P.z); if (d < best) { best = d; o.x = e.x; o.z = e.z; } }
      o.label = `Round ${ARN.round}: sconfiggi le eco (${arAlive() + ARN.q.length})`; return o;
    }
    o.label = Math.hypot(P.x, P.z) < AR_R - 3 ? `Preparati al round ${ARN.round + 1}` : `Torna nell'arena per il round ${ARN.round + 1}`;
    if (Math.hypot(P.x, P.z) < AR_R - 3) o.on = false;
    return o;
  }
  // the run is over: you fell (no reserve lost), and the arena sends you home
  function arenaOver() {
    if (state !== "play") return;
    const n = ARN.won, pts = score - ARN.s0, best = arBest(), rec = n > ARN.best0 && !TRIAL, kills = zoneKills;
    arenaLeave();
    state = "end"; keysUp(); if (document.pointerLockElement) document.exitPointerLock();
    if (rec) logDiary("arena:" + difficulty + ":" + n, `Nuovo record nell'Arena delle Eco: ${n} round superati a ${diff.label.toLowerCase()}.`);
    if (!TRIAL) store(SAVE_KEY, JSON.stringify({ z: OWI, up, cr: cur, sc: score, lv: lives, b: -1, st: 0, d: difficulty, ow: OW, got: OW.got, fl: OW.fl }));
    const min = MIN.filter((m) => ARN.min[m.id]).map((m) => `${m.name} ${ARN.min[m.id]}`).join(", ");
    menu = () => showOverlay(
      `<h3>ARENA DELLE ECO · ${TRIAL ? "PROVA · " : ""}${diff.label}</h3><h2>${n ? (n === 1 ? "1 ROUND SUPERATO" : `${n} ROUND SUPERATI`) : "SUBITO A TERRA"}</h2>
       <p>ORA: «${n >= 10 ? "Che spettacolo! Le eco ci metteranno un po' a riprendersi." : n >= 5 ? "Non male per niente. La prossima volta arriviamo più in là." : "Le eco sono tante, eh? Prendi i doni giusti e usa i pilastri."} ${TRIAL ? "Era solo una prova: la tua partita è rimasta com'era.»" : "Ti riporto a casa: nell'arena non si perdono riserve.»"}</p>
       <div class="tally"><span>Round superati</span><b>${n}</b><span>Record (${diff.label.toLowerCase()})</span><b>${best}</b><span>Eco sconfitte</span><b>${kills}</b>
       <span>Cristalli guadagnati</span><b>◆ ${ARN.cr}</b>${min ? `<span>Minerali per la base</span><b>${min}</b>` : ""}<span>Punti nell'arena</span><b>${nf(pts)}</b></div>
       ${rec ? "<p style='color:var(--gold)'>★ NUOVO RECORD DELL'ARENA! ★</p>" : ""}
       <div class="row"><button class="start" type="button" data-arena-again>RIPROVA</button>${TRIAL ? `<button class="alt" type="button" data-back>MENU</button>` : `<button class="alt" data-start data-mode="resume">TORNA SU VESPER</button>`}</div>
       <p class="muted">${TRIAL ? "Nella prova non si salvano record, trofei, cristalli e minerali: per quelli l'arena si apre dal viaggio, dopo la Madre dello Sciame." : "I punti fatti nell'arena non contano nel punteggio dell'avventura: qui vale il round più alto."}</p>`);
    menu(); syncControls();
  }
  function arenaAgain() { if (state === "end" && (arOpen() || TRIAL)) travelGo(AR_Z, null); }
  function travelArena() { if (!arOpen() || Z.arena) { closeShop(); return; } travelGo(AR_Z, null); }
  // the line of the journey menu
  function arenaTravelHTML() {
    if (!arOpen()) return "";
    const b = arBest(), now = !!Z.arena;
    return `<h3>ARENA DELLE ECO</h3><div class="upgs"><button type="button" class="upg" data-arena ${now ? "disabled" : ""} style="--c:#ff9a6a">ARENA DELLE ECO${now ? " · SEI QUI" : ""}<span>ondate di eco senza fine · ${b ? `record ${b} round` : "nessun record"} a ${diff.label.toLowerCase()}</span></button></div>`;
  }
  // ---------- the HUD: the round, the next one, the champion ----------
  function arenaHud(cxm, yy) {
    if (!Z.arena || !ARN.on) return yy;
    hc.textAlign = "center";
    if (ARN.st === "fight") {
      const c = ARN.champ;
      if (c && c.on && !c.dead) {
        const bw = portrait ? 200 : 240; hc.font = "900 11px system-ui, sans-serif"; textS(`CAMPIONE · ${ET[c.type].name.toUpperCase()}`, cxm, yy + 2, "#ffd27a");
        bar(cxm - bw / 2, yy + 10, bw, 6, c.hp / c.max, "#ff8a3a"); yy += 26;
      }
    } else if (ARN.st === "count" && Math.hypot(P.x, P.z) < AR_R - 3) {
      const left = Math.max(0, Math.ceil((ARN.round ? AR_REST : AR_FIRST) - ARN.t));
      hc.font = "900 12px system-ui, sans-serif"; textS(`ROUND ${ARN.round + 1} TRA ${left}`, cxm, yy + 2, "#ffe0a0"); yy += 18;
    }
    // the banner when a round begins
    if (ARN.banner < 2.2) {
      hc.globalAlpha = clamp(Math.min(ARN.banner * 3, (2.2 - ARN.banner) * 2), 0, 1);
      hc.font = `900 ${portrait ? 28 : 34}px system-ui, sans-serif`; textS(`ROUND ${ARN.round}`, cxm, H * 0.3, ARN.round % 5 === 0 ? "#ffd27a" : "#ffffff");
      if (ARN.round % 5 === 0) { hc.font = "800 13px system-ui, sans-serif"; textS("ARRIVA UN CAMPIONE", cxm, H * 0.3 + 26, "#ffb08a"); }
      hc.globalAlpha = 1;
    }
    return yy;
  }
  // ---------- the scenery: a floor of old stone, eight low pillars, a broken low wall, crystals beyond it ----------
  function arenaDecor() {
    const p = PAL, rockA = hex(p.r1), rockB = hex(p.r2), stone = hex("#c4b49c"), stoneD = hex("#8e7c6a"), gold = hex("#ffb070");
    const crA = hex("#ff9a6a"), crB = hex("#c8a0ff");
    const rock = (b, seed, squash, r = 1, sink = 0.45) => { mS(b.m, r, r * squash, r); mT(b.m, 0, -sink, 0); b.model(RG["rock" + (seed & 3)], rockA, rockB); };
    const pillar = (x, zz, h) => put(x, zz, rr(0, 1), 1, (b) => { const y = heightAt(x, zz), yw = rr(0, 1); b.model(RG.colB); b.at(x, y + 0.5, zz, yw, 1, h, 1); b.model(RG.colS); b.at(x, y + 0.5 + h, zz, yw); b.model(RG.colT); }, 1.15, h + 1);
    scatter(40, -6, -1, (x, zz) => { const s = rr(2, 4.5); put(x, zz, rr(0, TAU), s, (b) => rock(b, (R() * 1000) | 0, rr(0.6, 1.1)), 0, 0, s, -0.5); });
    scatter(40, -7, -0.6, (x, zz) => {
      const n = 2 + ((R() * 4) | 0), big = rr(1.2, 2.8), col = R() < 0.55 ? crA : crB;
      for (let i = 0; i < n; i++) put(x + rr(-1, 1), zz + rr(-1, 1), rr(0, TAU), big * rr(0.5, 1), (b) => { b.m = mRZ(mRX(b.m, rr(-0.35, 0.35)), rr(-0.35, 0.35)); b.model(RG["crys" + (i & 1)], col); }, 0, 0, big * rr(0.5, 1), -0.2);
    });
    scatter(120, 0.3, 14, (x, zz) => put(x, zz, rr(0, TAU), rr(0.5, 1), (b) => { b.sway = 0.4; const c = mixc(hex("#a08a78"), hex("#d8c4a8"), R()); b.tri(-0.2, 0, 0, 0.2, 0, 0, rr(-0.1, 0.1), rr(0.25, 0.5), 0.05, c); }, 0, 0));
    // the eye of the ring in the middle: a flat disc of stone with a band of gold, low enough to walk on
    put(0, 0, 0, 1, (b) => { b.prism(2.6, 2.6, 0.12, 16, stoneD, 0, 0, 0, stone); b.rel(0, 0.12, 0); b.prism(1.6, 1.6, 0.06, 16, gold, 0.9); }, 0, 0);
    for (const q of Z.arPil) pillar(q[0], q[1], 2.6);
    for (let i = 0; i < 28; i++) { const a = (i / 28) * TAU + 0.05; if (Math.abs(angDiff(a, 0)) < 0.35 || i % 4 === 3) continue; const x = Math.sin(a) * (AR_R + 1.2), zz = Math.cos(a) * (AR_R + 1.2); put(x, zz, a, 1, (b) => b.model(RG.block, stone, stoneD), 0, 0); }
  }
  // the ring of light on the floor: calm between the rounds, red in the fight
  function drawArenaGlow() {
    if (!Z.arena) return;
    const f = ARN.on && ARN.st === "fight", gy = heightAt(0, 0) + 0.06, m = at(0, gy, 0, clock * 0.05);
    mS(m, AR_R - 1.5, 1, AR_R - 1.5); draw(ME.ring, m, f ? 1.3 : 0.6, f ? 0.45 : 1, f ? 0.3 : 0.9, f ? 0.22 + Math.sin(clock * 4) * 0.06 : 0.12, 0, 0, 2);
    const c = at(0, gy + 0.08, 0, -clock * 0.3); mS(c, 1.6, 1, 1.6); draw(ME.ring, c, 1.3, 0.8, 0.4, 0.4 + (ARN.st === "count" ? Math.sin(clock * 8) * 0.25 : 0), 0, 0, 2);
  }
