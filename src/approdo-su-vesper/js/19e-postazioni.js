  // ---------- the posts of the four of the lifeboat: Dario, Livia, Irene and Nico, at the base after Astrea ----------
  // Each one is a piece of the base (BI.cmd, maps, lab, cook) that can be built once they live on Vesper; they move next to it,
  // and at the post (or talking to them) they do their job:
  //   Dario, the command post: the defences of the base hurt more (defK) and he warns you before a raid (raidWarn)
  //   Livia, the map room: once a day a place you have not seen yet goes on the map (a shrine, a nest, a rare vein)
  //   Irene, the lab: the grazers of the stable dig twice as often (updatePen), and once a day 2 titanium or amber
  //   Nico, the kitchen: once a day a dish that lasts until the next morning (MEALS and mealV, in 14)
  // Bruno's workshop (19d) is a post too: crewOk and the move next to the post are the same for everyone.
  const crewOk = (id) => (CREW[id].fin ? !!OW.fin : crewSafe().includes(id));
  const POST_OF = { dario: "cmd", livia: "maps", irene: "lab", nico: "cook" };
  const postHere = (id) => Z.open && built.some((b) => b.d.id === POST_OF[id]);
  const POST_SAY = {
    cmd: "Dario: «Un posto di comando come si deve! Da qui tengo d'occhio lo sciame: le torrette mirano meglio, e se arriva un'incursione te lo dico prima.»",
    maps: "Livia: «Le mie carte finalmente hanno un tavolo. Passa ogni giorno: ti segno un posto che non hai ancora visto.»",
    lab: "Irene: «Un laboratorio! Studio i brucatori: con le mie dritte scavano il doppio. E ogni giorno ti passo quello che trovo.»",
    cook: "Nico: «Una cucina vera, dopo tutto quel viaggio. Passa una volta al giorno: un piatto caldo e vai più forte fino a domani.»",
  };
  const defK = () => (baseN("cmd") ? 1.2 : 1); // Dario's command post: the defences hurt 20% more
  // Dario: a raid is announced RAID_WARN seconds before it comes, with its side, and the side goes on the map
  const RAID_WARN = 20; let raidA = null;
  function raidWarn() {
    for (let t = 0; t < 40; t++) {
      const a = R() * TAU, x = Math.cos(a) * 34, z = Math.sin(a) * 34; if (walkAt(x, z) < 3) continue;
      raidA = a; MAP.pin = { x, z };
      say(`Dario: «Incursione in arrivo da ${dirName(x, z)}, fra ${RAID_WARN} secondi! L'ho segnata sulla mappa: ai posti!»`, true);
      return;
    }
  }
  const dayNow = () => Math.floor(OW.day || 0);
  function postLabel(b) {
    const id = b.d.crew, d = CREW[id], done = (OW.post || {})[id] === dayNow();
    if (id === "dario") return `Posto di comando di ${d.name}`;
    if (id === "nico") return done ? `Cucina di ${d.name} (hai già mangiato oggi)` : `Cucina di ${d.name}: il piatto del giorno`;
    return `${b.d.name}${done ? " (domani c'è dell'altro)" : ""}`;
  }
  // what the post does now; quiet: only when there is something to do (talking to them otherwise gives their own words)
  function postAct(id, quiet = false) {
    if (!postHere(id)) return false;
    OW.post = OW.post || {}; const day = dayNow(), d = CREW[id], c = CRT[id]; if (c) c.talk = 1.5;
    if (id === "nico") { if (quiet && OW.post.nico === day) return false; openCook(); return true; }
    if (id === "dario") {
      if (quiet) return false;
      const broken = brokenList().length, guns = built.filter((b) => ["turret", "frost", "laser", "trap"].includes(b.d.id)).length;
      say(`Dario: «${guns ? `${guns} difese in posizione, e mirano il 20% meglio.` : "Nessuna difesa: costruisci qualche torretta, io le coordino."} ${broken ? `${broken === 1 ? "Una macchina è rotta" : broken + " macchine sono rotte"}: falle sistemare.` : "Nessun danno alla base."} Se arriva lo sciame, ti avviso.»`, true);
      return true;
    }
    if (OW.post[id] === day) { if (!quiet) say(`${d.name}: «Per oggi è tutto. Torna domani.»`, true); return !quiet; }
    if (id === "livia") {
      const p = liviaSpot(); if (!p) { if (!quiet) say("Livia: «Hai visto tutto quello che c'è sulle mie carte. Complimenti, esploratore.»", true); return !quiet; }
      OW.post.livia = day; MAP.pin = { x: p.x, z: p.z }; SND.beacon();
      say(`Livia: «${p.what}, a ${Math.round(Math.hypot(p.x - P.x, p.z - P.z))} metri verso ${dirName(p.x - P.x, p.z - P.z)}. L'ho segnato sulla mappa.»`, true); zoneSave({}); return true;
    }
    if (id === "irene") {
      const m = (OW.ireneN || 0) % 2 ? "am" : "ti", n = Math.min(2, cap() - (OW.inv[m] || 0));
      if (n <= 0) { if (!quiet) say(`Irene: «Ho del ${MIN[MI[m]].name} per te, ma lo zaino è pieno. Fai spazio e torna.»`, true); return !quiet; }
      OW.post.irene = day; OW.ireneN = (OW.ireneN || 0) + 1; OW.inv[m] = (OW.inv[m] || 0) + n; SND.rare(); popup(P.x, P.y + 2.2, P.z, `+${n} ${MIN[MI[m]].name}`);
      say(`Irene: «Studiando i brucatori ho trovato ${n} di ${MIN[MI[m]].name} nelle loro tane. È tuo.»`, true); zoneSave({}); return true;
    }
    return false;
  }
  // Livia's place of the day: the nearest shrine not solved, else the nearest nest not cleared, else the nearest rare vein
  function liviaSpot() {
    const near = (list) => { let best = null, bd = 1e9; for (const q of list) { const d = Math.hypot(q.x - P.x, q.z - P.z); if (d < bd) { bd = d; best = q; } } return best; };
    const sh = near(shrines.filter((s) => !s.done)); if (sh) return { x: sh.x, z: sh.z, what: "C'è un santuario dei custodi che non hai ancora risolto" };
    const ns = near((Z.nests || []).filter((id) => !(OW.nests || []).includes(id) && groups[id]).map((id) => ({ x: groups[id].def.x, z: groups[id].def.z })));
    if (ns) return { x: ns.x, z: ns.z, what: "C'è un nido dello sciame ancora vivo" };
    const v = near(veins.filter((q) => q.hp > 0 && (q.m === MI.ti || q.m === MI.am)));
    return v ? { x: v.x, z: v.z, what: `C'è una vena di ${MIN[v.m].name}` } : null;
  }
  // Nico's kitchen: three dishes, one a day
  function openCook() {
    if (state !== "play") return;
    if (ROV.on) { say("Prima scendi dal rover.", true); return; }
    mining = false; state = "shop"; keysUp(); if (document.pointerLockElement) document.exitPointerLock(); menu = cookMenu; cookMenu(); overlay.scrollTop = 0; syncControls();
  }
  function cookMenu() {
    const ate = (OW.post || {}).nico === dayNow(), cur2 = OW.meal && OW.meal.d === dayNow() && MEALS.find((m) => m.id === OW.meal.k);
    const items = MEALS.map((m) => `<button type="button" class="upg" data-meal="${m.id}" ${!ate && has(m.cost) ? "" : "disabled"}>${m.name.toUpperCase()}<span>${m.txt} · ${costStr(m.cost)}</span></button>`).join("");
    showOverlay(`<h2>CUCINA DI NICO</h2><p>Nico: «${ate ? `Oggi hai già mangiato: ${lc(cur2 ? cur2.name : "il piatto del giorno")}. Torna domani, c'è dell'altro.` : "Cosa ti preparo? Un piatto al giorno, e ti dura fino a domattina, anche in missione."}»</p>
      <div class="upgs">${items}</div><div class="row"><button class="start" data-close>TORNA ALL'AVVENTURA</button></div>`, true);
  }
  function cookMeal(id) {
    const m = MEALS.find((q) => q.id === id); if (!m || !postHere("nico") || (OW.post || {}).nico === dayNow() || !has(m.cost)) return;
    pay(m.cost); (OW.post = OW.post || {}).nico = dayNow(); OW.meal = { k: m.id, d: dayNow() };
    if (m.id === "stufato") P.hp = Math.min(maxHp(), P.hp + m.v);
    logDiary("meal", `Il primo piatto di Nico: ${lc(m.name)}.`);
    SND.rare(); say(`Nico: «${m.name}, come lo faceva mia nonna. Buon appetito!»`); zoneSave({}); cookMenu();
  }
