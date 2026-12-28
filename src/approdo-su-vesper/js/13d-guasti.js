  // ---------- the machines break: the raids of the swarm go for them, and a broken machine stays off until it is repaired ----------
  // In a raid (groups "raid…", see updateBase) an enemy goes for the nearest working machine when it is closer than you
  // (targetOf, in 21). Every bite takes away some of its health (b.hp, out of MHP, kept in the save as "h"); at zero it is
  // broken (b.broken): no energy, no shots, no crystals, and it smokes. You repair it yourself at the machine (half of what it
  // cost) or, much cheaper and all at once, in Bruno's workshop (a quarter, see bruMenu in 19d).
  const MHP = 100, MACH_HURT = 0.6; // a bite on a machine does MACH_HURT of what it does to you
  // the machines the swarm can break: the ones on the ground, not Bruno's workshop (who would repair the others?) nor the garage
  const breakable = (b) => isMachine(b) && b.u === undefined && b.d.id !== "bruno" && b.d.id !== "garage";
  function raidMachine(e, dp) {
    if (!Z.open) return null;
    let best = null, bd = Math.min(30, dp * 0.9);
    for (const b of built) { if (b.broken || !breakable(b)) continue; const d = Math.hypot(b.x - e.x, b.z - e.z) - b.d.r; if (d < bd) { bd = d; best = b; } }
    return best;
  }
  function hurtMachine(b, n) {
    if (!b || b.broken) return;
    b.hp -= n * MACH_HURT; b.hitT = 0.15; burst(b.x, yOf(b) + 1, b.z, 5, 3, 0.4, 0.3, [1, 0.7, 0.3], 0, 2);
    if (Math.hypot(b.x - P.x, b.z - P.z) < 40) noise(0.12, 0.02, 900, 1, 0, "bandpass");
    if (b.hp > 0) { if (b.hp < MHP * 0.5 && !b.warned) { b.warned = true; say(`Lo sciame sta rompendo ${art(b.d.name)}! Difendi la base.`, true); } return; }
    b.hp = 0; b.broken = true; b.on = false; b.beam = null; SND.hit();
    burst(b.x, yOf(b) + 1.2, b.z, 30, 4, 0.9, 0.5, [1, 0.55, 0.25], 0, 3); light(b.x, yOf(b) + 1.5, b.z, 9, 1.6, 0.8, 0.3);
    say(`Lo sciame ha rotto ${art(b.d.name)}: non va finché non la ripari (@act lì vicino${bruShop() ? ", o da Bruno" : ""}).`, true);
    logDiary("rotta", `La prima macchina rotta dallo sciame: ${lc(b.d.name)}.`);
    saveBase();
  }
  // "la torretta", "il generatore", "l'estrattore"
  const art = (s) => { const w = lc(s); return /^[aeiou]/i.test(w) ? "l'" + w : (/a$/.test(w.split(" ")[0]) ? "la " : "il ") + w; };
  // a broken machine smokes and sparks now and then
  function brokenFx(b, y, dt) {
    if (Math.random() < dt * 3) emit(b.x + fr(-0.4, 0.4), y + 1.4, b.z + fr(-0.4, 0.4), fr(-0.2, 0.2), fr(0.6, 1.2), fr(-0.2, 0.2), 1.6, 0.5, 0.25, 0.24, 0.26, 0.6, 0, -0.1);
    if (Math.random() < dt * 0.7) { burst(b.x, y + 1, b.z, 6, 3, 0.3, 0.2, [1, 0.85, 0.4], 1, 3); light(b.x, y + 1.2, b.z, 3, 1.2, 0.9, 0.4); }
  }
  // what a repair costs: k of what the machine cost (at least 1 of each)
  const fixCost = (b, k) => { const c = costOf(b.d), o = {}; for (const m in c) o[m] = Math.max(1, Math.ceil(c[m] * k)); return o; };
  const FIX_SELF = 0.5, FIX_BRUNO = 0.25;
  const brokenList = () => (Z.open ? built.filter((b) => b.broken) : []);
  function fixMachine(b) { b.broken = false; b.warned = false; b.hp = MHP; b.on = true; burst(b.x, yOf(b) + 1, b.z, 20, 3, 0.7, 0.4, [0.5, 1, 0.9], 1, 2); }
  // you repair it yourself, at the machine
  function fixSelf(b) {
    if (!b.broken) return;
    const c = fixCost(b, FIX_SELF);
    if (!has(c)) { say(`Per riparare ${art(b.d.name)} servono ${costStr(c)}.${bruShop() ? "" : " Con l'officina di Bruno costerebbe la metà."}`, true); return; }
    if (EN.some((e) => e.on && !e.dead && e.type !== "nest" && Math.hypot(e.x - P.x, e.z - P.z) < 10)) { say("Prima via lo sciame: non si ripara con loro addosso.", true); return; }
    pay(c); fixMachine(b); SND.beacon(); say(`${b.d.name}: di nuovo in funzione.`); saveBase(); zoneSave({});
  }
  // Bruno repairs everything at once: the broken ones for a quarter of their cost, the scratched ones for free
  function bruRepairCost() { const o = {}; for (const b of brokenList()) { const c = fixCost(b, FIX_BRUNO); for (const m in c) o[m] = (o[m] || 0) + c[m]; } return o; }
  function bruRepair() {
    const list = brokenList(), worn = built.filter((b) => !b.broken && b.hp < MHP); if (!bruShop() || (!list.length && !worn.length)) return;
    const c = bruRepairCost(); if (!has(c)) return;
    pay(c); for (const b of list) fixMachine(b); for (const b of worn) b.hp = MHP;
    OW.fixed = (OW.fixed || 0) + list.length;
    logDiary("bruFix", `Bruno ha riparato per la prima volta le macchine rotte dallo sciame.`);
    SND.rare(); say(`Bruno: «${list.length ? `${list.length === 1 ? "Una macchina" : list.length + " macchine"} di nuovo in piedi` : "Tutto rimesso a nuovo"}. Lo sciame morde, ma io ho più bulloni.»`);
    saveBase(); zoneSave({}); bruMenu();
  }
