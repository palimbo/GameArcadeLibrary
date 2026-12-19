  // ---------- the missions as places on the open planet ----------
  // they are played in order (ORA's story goes that way); the open planet is free to roam in between
  // a direction in words, as the compass shows it: north is -z, east is -x
  function dirName(dx, dz) { return ["est", "nord-est", "nord", "nord-ovest", "ovest", "sud-ovest", "sud", "sud-est"][Math.round(((Math.atan2(-dz, -dx) + TAU) % TAU) / (TAU / 8)) % 8]; }
  const siteDir = (z) => { const s = ZONES[OWI].sites.find((q) => q.z === z); return dirName(s.x, s.zz); };
  // the zone names with their article, for «il segnale della/delle/del…»
  const ZONE_DI = ["della Piana dei Cristalli", "della Giungla dei Funghi", "delle Grotte di Ghiaccio", "delle Rovine Antiche", "del Cratere dello Schianto"];
  function nextSite() { for (const s of ZONES[OWI].sites) if (!OW.done.includes(s.z)) return s; return null; }
  function enterSite(st) {
    owKeep();
    startZone(st.z, null); titleT = 0; zoneSave({});
  }
  const OW_SAY = [
    ["Lo stabilizzatore è a bordo. Ora Vesper è tutto da esplorare: il prossimo segnale viene dalla Giungla dei Funghi, a " + siteDir(1) + ".", "I fari salvano il viaggio anche qui fuori. E di notte accendo la torcia del casco."],
    ["Cella di fusione recuperata. Il segnale dell'antenna arriva dai ghiacciai, a " + siteDir(2) + ".", "Se vuoi, prima gira un po': ci sono cristalli e segreti dappertutto."],
    ["Antenna a posto. L'ultimo pezzo è nelle Rovine Antiche, a " + siteDir(3) + "."],
    ["Tutti e quattro i pezzi! Ho portato la navetta al Cratere, a " + siteDir(4) + ": raggiungila e ripartiamo."],
  ];
  // ---------- ORA's tasks on the open planet: one at a time, with a reward in crystals ----------
  const FIX = { fe: 4, cu: 2 };
  let taskT = 30;
  const TASK_KINDS = ["porta", "nido", "faro", "costruisci"];
  const TASK_MIN = [["fe", 8], ["cu", 6], ["ic", 6], ["qz", 6], ["fe", 12], ["ti", 3], ["cu", 10], ["am", 3]];
  function newTask() {
    const n = OW.tn || 0;
    for (let k = 0; k < 4; k++) {
      const kind = TASK_KINDS[(n + k) % 4];
      if (kind === "porta") { const [m, q] = TASK_MIN[n % TASK_MIN.length]; OW.task = { k: kind, m, n: q, r: 8 + q }; say(`Incarico: mi servono ${q} di ${MIN[MI[m]].name} per le riparazioni. Portali alla navetta.`); return; }
      if (kind === "nido") {
        let best = null, bd = 1e9; for (const id of Z.nests || []) { if (OW.nests.includes(id) || !groups[id]) continue; const d = Math.hypot(groups[id].def.x - P.x, groups[id].def.z - P.z); if (d < bd) { bd = d; best = id; } }
        if (best) { OW.task = { k: kind, id: best, r: 20 }; say("Incarico: c'è un nido dello sciame troppo vicino alle nostre rotte. Ripuliscilo: te l'ho segnato sulla bussola."); return; }
      }
      if (kind === "faro") {
        let best = -1, bd = 1e9; beacons.forEach((b, i) => { if (!b.broken) return; const d = Math.hypot(b.x - P.x, b.z - P.z); if (d < bd) { bd = d; best = i; } });
        if (best >= 0) { OW.task = { k: kind, id: best, r: 15 }; say(`Incarico: il faro della cresta è guasto. Riparalo con ${costStr(FIX)}: da lassù il segnale arriva più lontano.`); return; }
      }
      if (kind === "costruisci") {
        const bench = built.some((b) => b.d.id === "bench");
        const id = ["lamp", "solar", "store", "bench", "green", "turret", "radar", "batt", "pen", "tele", "gen", "refin", "trap", "frost"].find((q) => !built.some((b) => b.d.id === q) && (!BI[q].bench || bench));
        if (id) { OW.task = { k: kind, id, r: 12 }; say(`Incarico: alla base serve ${/a$/.test(BI[id].name) ? "una" : "un"} ${BI[id].name.toLowerCase()}. ${/a$/.test(BI[id].name) ? "Costruiscila" : "Costruiscilo"} dal menu della base.`); return; }
      }
    }
  }
  function taskLabel() {
    const T = OW.task; if (!T) return "";
    if (T.k === "porta") return `Porta ${T.n} di ${MIN[MI[T.m]].name} alla navetta (${Math.min(T.n, OW.inv[T.m] || 0)}/${T.n})`;
    if (T.k === "nido") return "Ripulisci il nido dello sciame";
    if (T.k === "faro") return "Ripara il faro della cresta";
    return "Costruisci: " + BI[T.id].name.toLowerCase();
  }
  // where the task points on the compass: the ship, the nest, the beacon, or the nearest vein of the mineral still missing
  function taskTarget(o) {
    const T = OW.task; o.on = false; if (!T || !Z.open) return o;
    if (T.k === "porta") {
      if ((OW.inv[T.m] || 0) >= T.n) { o.x = 0; o.z = 0; o.on = true; return o; }
      let bd = 160; for (const v of veins) { if (v.hp <= 0 || MIN[v.m].id !== T.m) continue; const d = Math.hypot(v.x - P.x, v.z - P.z); if (d < bd) { bd = d; o.x = v.x; o.z = v.z; o.on = true; } }
    } else if (T.k === "nido" && groups[T.id]) { o.x = groups[T.id].def.x; o.z = groups[T.id].def.z; o.on = true; }
    else if (T.k === "faro" && beacons[T.id]) { o.x = beacons[T.id].x; o.z = beacons[T.id].z; o.on = true; }
    return o;
  }
  const TOBJ = { on: false, x: 0, z: 0 };
  function updateTasks(dt) {
    if (!Z.open || P.dead) return;
    const T = OW.task;
    if (!T) { taskT -= dt; if (taskT <= 0) { taskT = 30; newTask(); } return; }
    let done = false;
    if (T.k === "porta") { if ((OW.inv[T.m] || 0) >= T.n && Math.hypot(P.x, P.z) < 11) { OW.inv[T.m] -= T.n; done = true; } }
    else if (T.k === "nido") done = OW.nests.includes(T.id);
    else if (T.k === "faro") done = !!beacons[T.id] && !beacons[T.id].broken;
    else if (T.k === "costruisci") done = built.some((b) => b.d.id === T.id);
    if (done) {
      cur += T.r; addScore(300, P.x, P.y + 2.2, P.z); SND.piece(); OW.task = null; OW.tn = (OW.tn || 0) + 1; taskT = 25;
      say(`Incarico compiuto! Eccoti ${T.r} cristalli ◆ di ricompensa.`, true);
      if (OW.tn >= 5) feat("tuttofare");
      zoneSave({});
    }
  }
