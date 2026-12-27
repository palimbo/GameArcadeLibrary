// Partite simulate per bilanciare i costi della base di Approdo su Vesper.
// Un bot gioca l'economia del pianeta aperto: raccoglie col raggio minerario (vene vere, che ricrescono),
// fa le missioni, ripulisce i nidi (ambra), risolve i santuari delle rovine (trofei, titanio e ambra), segue gli incarichi di ORA e gli eventi, costruisce e migliora,
// e sale di era. Le regole sono quelle vere della pagina (costi, livelli, requisiti delle ere, comodità,
// trofei): il bot le legge con VESPER.rules() e chiama i controlli del gioco. Il tempo invece è contato a
// parte (camminare, raccogliere, le missioni), senza far girare i fotogrammi, quindi una partita di ore dura
// pochi secondi.
//
//   node tools/vesper-bilancia.mjs [partite] [--senza-bottega]      (5 se non si dice; ogni partita ha un seme diverso;
//   --senza-bottega: il bot non compra titanio e ambra da ORA)
//
// Stampa per ogni partita i minuti a cui arriva ogni era, e in fondo la media, con dove va il tempo
// (raccolta per minerale, cammino, missioni, eventi, attese) e cosa ha frenato di più.
import { apri, chiudiBrowser } from './vesper-test/aiuto.mjs';

// the targets, in minutes of play from the first exit on Vesper: a guide for the report, not a rule of the game
// (the bot plays well and never dies or gets lost: a real player takes about one and a half to two times as long)
export const OBIETTIVI = { Avamposto: [15, 25], Colonia: [30, 50], Città: [55, 80], Maestra: [85, 125] };

// the bot, run inside the page (V = window.VESPER)
export function bot(V, o) {
  const R = V.rules();
  let seed = o.seed * 7919 + 17; const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
  const pick = (a) => a[(rnd() * a.length) | 0];
  // a fresh open planet, after the first mission
  R.clear(); V.done([0]); V.era(0); V.tro(); V.evSet({ next: 1e9 });
  const S = { t: 0, x: 0, z: 0, inv: { fe: 0, cu: 0, qz: 0, ic: 0, ti: 0, am: 0 }, cr: 0, tro: [], done: [0], rov: {}, nestsDone: 0 };
  const T = { mine: {}, walk: 0, miss: 0, ev: 0, nest: 0, shr: 0, wait: 0, task: 0 }, stuck = {}, CR = { missioni: 0, raffineria: 0, incarichi: 0, eventi: 0, santuari: 0 };
  const earn = (k, n) => { S.cr += n; CR[k] += n; }, SPESO = { minerali: 0 };
  const COMMON = ["fe", "cu", "qz", "ic"];
  const veins = R.veins.map((v) => ({ x: v.x, z: v.z, m: R.MIN[v.m].id, max: v.max, hp: v.max, back: 0 }));
  const nests = R.nests.filter(Boolean).map((q) => ({ x: q[0], z: q[1], done: false }));
  const shrines = R.shrines.map((q) => ({ ...q, done: false }));
  const sites = R.sites.slice().sort((a, b) => a.z - b.z);
  const built = () => R.built();
  const cap = () => R.cap();
  const day = () => 0.2 + S.t / R.DAY, isNight = () => (day() % 1) > 0.66;
  const speed = () => (built().some((b) => b.d.id === "garage") ? [15, 18, 21, 25][S.rov.mot || 0] * 0.8 : 6.7) * 0.85; // detours, slopes
  const out = { eras: {}, log: [], resto: {} };
  const log = (s) => out.log.push(`${(S.t / 60).toFixed(1)}′ ${s}`);
  // ---- production of the base while time passes ----
  let evNext = 200, task = null, taskAt = 30, tn = 0, refAcc = 0;
  function energy() {
    let make = 0, use = 0; const night = isNight();
    for (const b of built()) { const L = (R.MLV[b.d.id] || [])[b.l - 1] || {}; if (b.d.id === "gen") make += L.en; if (b.d.id === "solar" && !night) make += L.en; }
    let bat = 0; if (night) for (const b of built()) if (b.d.id === "batt") bat += ((R.MLV.batt[b.l - 1]) || {}).out || 3;
    const on = new Set(); for (const b of built()) { if (!b.d.use) continue; if (use + b.d.use <= make + bat) { use += b.d.use; on.add(b); } }
    return { make, use, bat, on };
  }
  function pass(dt, what, key) {
    if (dt <= 0) return;
    if (what === "mine") T.mine[key] = (T.mine[key] || 0) + dt; else T[what] += dt;
    for (let left = dt; left > 0;) {
      const step = Math.min(30, left); left -= step; S.t += step;
      const E = energy();
      for (const b of built()) {
        if (b.d.id === "extr" && E.on.has(b)) { const m = R.MIN[b.m].id, every = R.MLV.extr[b.l - 1].every; S.inv[m] = Math.min(cap(), S.inv[m] + step / every); }
        if (b.d.id === "pen") { const m = pick(COMMON); S.inv[m] = Math.min(cap(), S.inv[m] + step * 3 / 60); }
        if (b.d.id === "refin" && E.on.has(b)) {
          refAcc += step / R.MLV.refin[b.l - 1].every;
          while (refAcc >= 1) { refAcc -= 1; let best = null; for (const m of COMMON) if (S.inv[m] >= 3 && (!best || S.inv[m] > S.inv[best])) best = m; if (!best) { refAcc = 0; break; } S.inv[best] -= 3; earn("raffineria", 1); }
        }
      }
    }
  }
  // ---- moving and gathering ----
  function walkTo(x, z) { const d = Math.hypot(x - S.x, z - S.z); pass(d / speed(), "walk"); S.x = x; S.z = z; }
  const regrow = () => { for (const v of veins) if (v.hp <= 0 && S.t >= v.back) v.hp = v.max; };
  // get the minerals of a cost into the backpack (crystals and amber apart)
  function gather(cost) {
    for (let guard = 0; guard < 400; guard++) {
      let m = null, short = 0;
      for (const k of [...COMMON, "ti"]) { const s = (cost[k] || 0) - Math.floor(S.inv[k]); if (s > short) { short = s; m = k; } }
      if (!m) return true;
      if ((cost[m] || 0) > cap()) { stuck["serve più capienza per " + m] = (stuck["serve più capienza per " + m] || 0) + 1; return false; }
      regrow();
      let best = null, bd = 1e9; for (const v of veins) { if (v.m !== m || v.hp <= 0) continue; const d = Math.hypot(v.x - S.x, v.z - S.z); if (d < bd) { bd = d; best = v; } }
      if (!best) { // every vein of it is spent: wait for the first one to grow back
        let soon = 1e9; for (const v of veins) if (v.m === m) soon = Math.min(soon, v.back);
        if (m === "ti" && buy("ti")) continue;
        stuck["vene di " + m + " finite"] = (stuck["vene di " + m + " finite"] || 0) + 1; pass(Math.max(5, soon - S.t), "wait"); continue;
      }
      walkTo(best.x, best.z);
      const n = Math.min(best.hp, short, cap() - Math.floor(S.inv[m])); if (n <= 0) return false;
      pass(n / 1.4, "mine", m); best.hp -= n; S.inv[m] += n; if (best.hp <= 0) best.back = S.t + 0.6 * R.DAY;
    }
    return false;
  }
  // ORA's shop at the beacon: rare minerals for crystals, when there is no other way and the crystals are not needed elsewhere
  // (a crystal reserve is kept for the era costs); --senza-bottega leaves it out
  function buy(m) {
    const q = R.SHOP_MIN.find((x) => x.id === m); if (!q || o.noShop || S.cr < q.cost + 60 || S.inv[m] + q.n > cap()) return false;
    S.cr -= q.cost; S.inv[m] += q.n; SPESO.minerali += q.cost; pass(10, "task"); return true;
  }
  // amber: the nests (three each, they stay clean), then the meteor showers
  function getAmber(n) {
    while (Math.floor(S.inv.am) < n) {
      const nest = nests.filter((q) => !q.done).sort((a, b) => Math.hypot(a.x - S.x, a.z - S.z) - Math.hypot(b.x - S.x, b.z - S.z))[0];
      if (nest) { walkTo(nest.x, nest.z); pass(45, "nest"); nest.done = true; S.inv.am = Math.min(cap(), S.inv.am + 3); S.nestsDone++; if (task && task.k === "nido") finishTask(); continue; }
      const shr = shrines.find((q) => !q.done && R.SHRINE.rw[q.k].am); if (shr) { shrine(shr); continue; }
      if (buy("am")) continue;
      stuck["ambra: si aspetta la pioggia di meteoriti"] = (stuck["ambra: si aspetta la pioggia di meteoriti"] || 0) + 1;
      if (!waitEvent()) return false;
    }
    return true;
  }
  // crystals: missions while there are some, then the refinery (feed it) and what comes
  function getCr(n) {
    for (let guard = 0; S.cr < n && guard < 200; guard++) {
      const s = sites.find((q) => !S.done.includes(q.z) && q.z <= 3);
      if (s) { mission(s); continue; }
      if (built().some((b) => b.d.id === "refin")) { const m = COMMON.reduce((a, k) => (S.inv[k] < S.inv[a] ? k : a), "fe"); gather({ [m]: Math.min(cap(), Math.floor(S.inv[m]) + 12) }); walkTo(0, 0); }
      else { stuck["cristalli: niente raffineria"] = (stuck["cristalli: niente raffineria"] || 0) + 1; pass(60, "wait"); }
      checkEvents(); checkTask();
    }
    return S.cr >= n;
  }
  // a shrine of the ruins: there, the puzzle, the gift and the trophy
  function shrine(s) {
    walkTo(s.x, s.z); pass(R.SHRINE.t[s.k], "shr"); s.done = true; const rw = R.SHRINE.rw[s.k];
    earn("santuari", rw.cr); for (const m of ["ti", "am"]) if (rw[m]) S.inv[m] = Math.min(cap(), S.inv[m] + rw[m]);
    trophy("shr" + s.k); log(`santuario ${s.k} risolto`);
  }
  function mission(s) {
    walkTo(s.x, s.zz); pass(s.par * 0.9, "miss"); earn("missioni", s.cr + 10); S.done.push(s.z); V.done(S.done.slice()); log(`missione ${s.z} compiuta`);
  }
  // ---- events and ORA's tasks ----
  function doEvent() {
    const k = isNight() ? pick(R.EV_KINDS.notte) : pick(R.EV_KINDS.giorno);
    if (k === "meteore") { pass(45, "ev"); const f = 6 + ((rnd() * 5) | 0); for (let i = 0; i < f; i++) { const m = rnd() < R.MET.ti ? "ti" : "am"; S.inv[m] = Math.min(cap(), S.inv[m] + R.MET.n); earn("eventi", 3); } }
    if (k === "carovana") { pass(130, "ev"); const n = 3 + ((rnd() * 5) | 0); earn("eventi", 6 * n); const m = pick(COMMON); S.inv[m] = Math.min(cap(), S.inv[m] + 2 * n); if (n >= 4) trophy(k); }
    if (k === "capsula") { pass(70, "ev"); earn("eventi", 15); for (const m in R.CAPSULE) if (m !== "cr") S.inv[m] = Math.min(cap(), S.inv[m] + R.CAPSULE[m]); const m = pick(COMMON); S.inv[m] = Math.min(cap(), S.inv[m] + 5); trophy(k); }
    if (k === "meteore") trophy(k);
    evNext = S.t + 220 + rnd() * 120;
  }
  function trophy(k) { if (!S.tro.includes(k)) { S.tro.push(k); V.tro(k); } }
  function checkEvents() { if (S.t >= evNext) doEvent(); }
  function waitEvent() { if (S.t > 6 * 3600) return false; const w = Math.max(0, evNext - S.t); pass(w, "wait"); doEvent(); return true; }
  function newTask() {
    const kinds = ["porta", "nido", "faro", "costruisci"];
    for (let k = 0; k < 4; k++) {
      const kind = kinds[(tn + k) % 4];
      if (kind === "porta") { const [m, q] = R.TASK_MIN[tn % R.TASK_MIN.length]; task = { k: kind, m, n: q, r: 8 + q }; return; }
      if (kind === "nido" && nests.some((q) => !q.done)) { task = { k: kind, r: 20 }; return; }
      if (kind === "faro" && tn < 6) { task = { k: kind, r: 15 }; return; } // a few broken beacons on the ridges
      if (kind === "costruisci") { const id = ["lamp", "solar", "store", "bench", "green", "turret", "radar", "batt", "pen", "tele", "gen", "refin", "trap", "frost"].find((q) => !built().some((b) => b.d.id === q) && (!R.BI[q].bench || built().some((b) => b.d.id === "bench"))); if (id) { task = { k: kind, id, r: 12 }; return; } }
    }
  }
  function finishTask() { earn("incarichi", task.r); tn++; task = null; taskAt = S.t + 30; }
  function checkTask() {
    if (!task && S.t >= taskAt) newTask();
    if (!task) return;
    if (task.k === "porta") { if (task.m === "am") { if (S.inv.am >= task.n + 4) { S.inv.am -= task.n; finishTask(); } return; } if (gather({ [task.m]: task.n })) { walkTo(0, 0); S.inv[task.m] -= task.n; finishTask(); } }
    else if (task.k === "nido") { const nest = nests.find((q) => !q.done); if (nest) { walkTo(nest.x, nest.z); pass(45, "nest"); nest.done = true; S.inv.am = Math.min(cap(), S.inv.am + 3); finishTask(); } else { task = null; tn++; } }
    else if (task.k === "faro") { if (gather(R.FIX)) { walkTo(60, 60); pass(5, "task"); S.inv.fe -= R.FIX.fe; S.inv.cu -= R.FIX.cu; finishTask(); } }
    else if (task.k === "costruisci") { if (!built().some((b) => b.d.id === task.id)) build(task.id); if (built().some((b) => b.d.id === task.id)) finishTask(); }
  }
  // ---- building ----
  let nb = 0;
  const totalCost = (c) => Object.keys(c).reduce((a, k) => a + c[k] * (k === "ti" ? 4 : k === "am" ? 8 : k === "cr" ? 1.5 : 1), 0);
  function pay(c) {
    const min = {}; for (const k in c) if (k !== "cr" && k !== "am") min[k] = c[k];
    if (!gather(min)) return false;
    if (c.am && !getAmber(c.am)) return false;
    if (c.cr && !getCr(c.cr)) return false;
    // the refinery may have eaten some while we were away: gather again
    if (!gather(min)) return false;
    walkTo(0, 0);
    for (const k in c) { if (k === "cr") S.cr -= c[k]; else S.inv[k] -= c[k]; }
    return true;
  }
  function build(id) {
    const d = R.BI[id]; if (d.one && built().some((b) => b.d.id === id)) return false;
    if (!pay(d.cost)) return false;
    // the extractors go next to the vein of the mineral the base is shortest of
    let m; if (id === "extr") { const have = {}; for (const b of built()) if (b.d.id === "extr") have[b.m] = (have[b.m] || 0) + 1; m = R.MI[COMMON.reduce((a, k) => ((have[R.MI[k]] || 0) < (have[R.MI[a]] || 0) ? k : a), "fe")]; }
    R.add({ t: id, x: 30 + (nb % 12) * 4, z: 30 + Math.floor(nb / 12) * 4, r: 0, m }); nb++; R.save();
    log(`costruito ${d.name}`); return true;
  }
  function upgrade(b) {
    const c = R.lvCost(b.d, b.l + 1); if (!pay(c)) return false;
    b.l++; R.save(); log(`${b.d.name} al livello ${b.l}`); return true;
  }
  // ---- the plan: what the next era asks ----
  const MACH = ["extr", "solar", "batt", "turret", "extr", "radar", "solar", "green", "trap", "extr", "gen", "frost", "pen", "solar", "laser", "turret", "tele", "batt", "extr", "solar", "turret", "frost", "batt", "solar", "trap", "laser"];
  const DECO = ["flag", "crates", "table", "plant", "rug", "flamp", "paint", "door", "bed", "troph", "lamp", "roof", "ant"];
  function needEnergy() { const E = energy(); const want = built().reduce((a, b) => a + (b.d.use || 0), 0); return E.make + (isNight() ? E.bat : 0) < want + 1; }
  function step() {
    checkEvents(); checkTask();
    const has = (id) => built().some((b) => b.d.id === id);
    // the first things a player builds
    for (const id of ["bench", "refin", "store", "gen", "extr", "garage"]) if (!has(id)) return build(id);
    if (built().filter((b) => b.d.id === "gen" || b.d.id === "solar").length < 6 && needEnergy()) return build(rnd() < 0.5 ? "gen" : "solar");
    const e = R.era() + 1, E = R.ERE[e]; if (!E) return "fine";
    // like a player who explores: once the base is an outpost, the shrines of the ruins on the way
    if (e >= 2 && !o.noShrines) { const shr = shrines.find((q) => !q.done); if (shr) { shrine(shr); return true; } }
    const N = E.need, mach = built().filter(R.isMachine);
    if (N.mach && mach.length < N.mach) { const id = MACH.find((q, i) => MACH.slice(0, i + 1).filter((x) => x === q).length > built().filter((b) => b.d.id === q).length && !(R.BI[q].one && has(q))) || "solar"; return build(id); }
    if (N.lvl) {
      const [n, L] = N.lvl, ok = mach.filter((b) => b.l >= L).length;
      if (ok < n) { const cand = mach.filter((b) => b.l < L && R.nextLv(b) && b.l + 1 <= R.maxLv()).sort((a, b) => (b.l - a.l) || totalCost(R.lvCost(a.d, a.l + 1)) - totalCost(R.lvCost(b.d, b.l + 1))); if (cand.length) return upgrade(cand[0]); return build("solar"); }
    }
    if (N.cmf && R.comfort() < N.cmf) {
      // the piece of furniture that gives the most comfort for its cost
      let best = null, bv = -1; const c0 = R.comfort();
      for (const id of DECO) { if (R.BI[id].one && has(id)) continue; const b = R.add({ t: id, x: -50, z: -50 }); R.save(); const g2 = R.comfort() - c0; built().splice(built().indexOf(b), 1); for (const c of b.cols) c.on = false; R.save(); const v = g2 / totalCost(R.BI[id].cost); if (v > bv) { bv = v; best = id; } }
      if (best && bv > 0) return build(best);
    }
    if (N.miss) { const s = sites.find((q) => !S.done.includes(q.z) && q.z <= 3); if (S.done.filter((q) => q >= 0 && q <= 4).length < N.miss && s) { mission(s); return true; } }
    if (N.tro) { if (!has("troph")) return build("troph"); const k = Math.min(8, R.trophies().length); if (k < N.tro) { const s = sites.find((q) => !S.done.includes(q.z) && q.z <= 3); if (s) { mission(s); return true; } const shr = shrines.find((q) => !q.done); if (shr) { shrine(shr); return true; } stuck["trofei: si aspettano gli eventi"] = (stuck["trofei: si aspettano gli eventi"] || 0) + 1; return waitEvent(); } }
    // everything is there: pay and move on
    if (!pay(E.cost)) return false;
    V.era(e); out.eras[E.name] = +(S.t / 60).toFixed(1); out.resto[E.name] = { cr: Math.floor(S.cr), ti: Math.floor(S.inv.ti), am: Math.floor(S.inv.am) }; log(`ERA ${E.name}`); return true;
  }
  for (let i = 0; i < 4000 && S.t < 6 * 3600; i++) { const r = step(); if (r === "fine") break; if (r === false) pass(20, "wait"); }
  const mins = (s) => +(s / 60).toFixed(1);
  out.tempo = { cammino: mins(T.walk), missioni: mins(T.miss), eventi: mins(T.ev), nidi: mins(T.nest), santuari: mins(T.shr), attese: mins(T.wait), incarichi: mins(T.task) };
  for (const k in T.mine) out.tempo["raccolta " + k] = mins(T.mine[k]);
  out.fine = mins(S.t); out.cristalli = CR; out.speso = SPESO; out.tute = R.SUITS.reduce((a, q) => a + q.cost, 0); out.stuck = stuck; out.nidi = S.nestsDone; out.macchine = built().filter(R.isMachine).length; out.comodita = R.comfort();
  return out;
}

// ---- run it ----
if (import.meta.url === `file://${process.argv[1]}`) {
  const n = +process.argv[2] || 5, all = [];
  for (let s = 1; s <= n; s++) {
    const g = await apri();
    await g.V((V) => { V.go(5); V.ow([0]); });
    const r = await g.V(bot, { seed: s, noShop: process.argv.includes('--senza-bottega') });
    if (g.errori.length) console.log('errori nella pagina:', g.errori);
    await g.chiudi(); all.push(r);
    console.log(`partita ${s}: ` + Object.entries(r.eras).map(([k, v]) => `${k} ${v}′`).join(' · ') + ` (fine a ${r.fine}′)`);
  }
  await chiudiBrowser();
  const avg = (f) => +(all.reduce((a, r) => a + (f(r) || 0), 0) / all.length).toFixed(1);
  console.log('\nmedia delle partite:');
  for (const [era, [lo, hi]] of Object.entries(OBIETTIVI)) {
    const v = avg((r) => r.eras[era]), got = all.filter((r) => r.eras[era]).length;
    console.log(`  ${era.padEnd(10)} ${got < all.length ? `raggiunta in ${got} partite su ${all.length}` : `${v}′`}  (obiettivo ${lo}-${hi}′)${got === all.length && (v < lo || v > hi) ? '  ← fuori' : ''}`);
  }
  const keys = [...new Set(all.flatMap((r) => Object.keys(r.tempo)))];
  console.log('  dove va il tempo: ' + keys.map((k) => `${k} ${avg((r) => r.tempo[k])}′`).join(', '));
  const st = {}; for (const r of all) for (const k in r.stuck) st[k] = (st[k] || 0) + r.stuck[k];
  if (Object.keys(st).length) console.log('  cosa ha frenato: ' + Object.entries(st).sort((a, b) => b[1] - a[1]).map(([k, v]) => `${k} (${v})`).join(', '));
  console.log('  cristalli guadagnati: ' + Object.keys(all[0].cristalli).map((k) => `${k} ${avg((r) => r.cristalli[k])}`).join(', '));
  console.log('  avanzo al cambio di era: ' + Object.keys(OBIETTIVI).map((e) => `${e} ${avg((r) => r.resto[e] && r.resto[e].cr)}◆ ${avg((r) => r.resto[e] && r.resto[e].ti)} ti ${avg((r) => r.resto[e] && r.resto[e].am)} am`).join(' · '));
  const tute = all[0].tute;
  console.log(`  spesi alla bottega di ORA in minerali: ${avg((r) => r.speso.minerali)}◆ (le tute costano ${tute}◆ in tutto)`);
  console.log(`  alla fine: ${avg((r) => r.macchine)} macchine, comodità ${avg((r) => r.comodita)}, ${avg((r) => r.nidi)} nidi ripuliti`);
  if (process.argv.includes('--log')) console.log(all[0].log.join('\n'));
}
