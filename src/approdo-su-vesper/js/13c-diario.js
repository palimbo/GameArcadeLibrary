  // ---------- the diary of the base: what happened, day by day, and what comes next ----------
  // the pages are kept in OW.log as { k: key (each milestone is written once), d: day, t: text }
  const dayNo = () => Math.floor(OW.day) + 1;
  const DIARY_MAX = 60;
  function logDiary(key, txt) {
    OW.log = OW.log || []; if (key && OW.log.some((e) => e.k === key)) return;
    OW.log.push({ k: key, d: dayNo(), t: txt }); if (OW.log.length > DIARY_MAX) OW.log.splice(0, OW.log.length - DIARY_MAX);
  }
  // the furniture that counts for the comfort, for the "not yet" list
  const CMF_DECO = ["door", "flag", "bed", "table", "crates", "plant", "rug", "flamp", "paint", "troph"];
  const lc = (s) => s[0].toLowerCase() + s.slice(1); // "Pianta di Vesper" → "pianta di Vesper"
  const names = (l) => l.map((d) => lc(d.name)).join(", ");
  // what comes next: one line for each thing still to unlock, with what it takes
  function diaryNext() {
    const o = [], have = (id) => built.some((b) => b.d.id === id), add = (txt, ok) => o.push({ txt, ok: !!ok });
    // the workbench opens the bigger machines
    if (!have("bench")) add(`Il banco di lavoro sblocca: ${names(BLD.filter((d) => d.bench && !d.only))}. Costa ${costStr(BI.bench.cost)}.`);
    // the eras: the next one with what it asks, then the ones after
    const e = era() + 1, E = ERE[e];
    if (E) {
      const need = eraNeeds(e), miss = need.filter((q) => !q.ok);
      add(`Era ${E.name}: ${E.give}. ${miss.length ? "Manca: " + miss.map((q) => q.txt).join(", ") : "Hai tutto quello che serve"}; costa ${costStr(E.cost)}.`, !miss.length && has(E.cost));
      const later = ERE.slice(e + 1); if (later.length) add(`Poi ${later.map((q) => `l'era ${q.name} (${q.give})`).join(", poi ")}.`);
    } else add(`La base è nell'ultima era, la ${ERE[era()].name}.`, true);
    // the levels of the machines: what can go up now, what waits for an era
    const up = built.filter((b) => nextLv(b) && b.l + 1 <= maxLv()), wait = built.filter((b) => nextLv(b) && b.l + 1 > maxLv());
    if (up.length) add(`${up.length === 1 ? "Una macchina si può" : up.length + " macchine si possono"} già migliorare (${[...new Set(up.map((b) => lc(b.d.name)))].join(", ")}): avvicinati e apri il menu BASE.`, true);
    if (wait.length && E) add(`${wait.length === 1 ? "Una macchina è" : wait.length + " macchine sono"} al livello più alto per quest'era: con l'era ${ERE[eraFor(maxLv() + 1)] ? ERE[eraFor(maxLv() + 1)].name : E.name} salgono ancora.`);
    // the rover workshop
    if (have("garage")) {
      const now = ROVUP.filter((u) => rovL(u.id) < u.lv.length && era() >= rovL(u.id));
      if (now.length) add(`All'officina del rover puoi già montare: ${now.map((u) => `${u.name} ${ROMAN[rovL(u.id)]}`).join(", ")}.`, true);
      const lock = ROVUP.filter((u) => rovL(u.id) < u.lv.length && era() < rovL(u.id));
      if (lock.length) add(`Con l'era ${ERE[era() + 1] ? ERE[era() + 1].name : ""} si sbloccano al rover: ${lock.map((u) => `${u.name} ${ROMAN[rovL(u.id)]}`).join(", ")}.`);
    } else if (have("bench")) add(`Il garage dà il rover a sei ruote, e la sua officina le migliorie fino al NOS. Costa ${costStr(BI.garage.cost)}.`);
    // the comfort of the house
    const ck = cmfTier();
    if (CMF[ck]) {
      const n = {}; for (const b of built) n[b.d.id] = 1;
      const miss = CMF_DECO.filter((id) => !n[id]).map((id) => BI[id]);
      add(`Comodità ${comfort()} su ${CMF[ck].n}: a ${CMF[ck].n} ${CMF[ck].give}.${miss.length ? ` Arredo che non hai ancora: ${names(miss)}.` : ""}`);
    } else add(`La casa è ${CMF[CMF.length - 1].name}: hai tutti i gradini di comodità.`, true);
    // the trophies still to win on Vesper
    const got = trophies().map((q) => q.id), tm = [];
    for (let q = 0; q <= 3; q++) if (!got.includes("m" + q)) tm.push(`la missione ${ZONES[q].name}`);
    for (const k in TRO_EV) if (!got.includes(k)) tm.push(TRO_EV[k]);
    if (tm.length) add(`Trofei ancora da vincere: ${tm.join(", ")}. I boss dei pianeti si aggiungono quando li lasci.${have("troph") ? "" : " Per metterli in mostra serve la bacheca."}`);
    // the pieces never built
    const never = BLD.filter((d) => canHere(d) && !have(d.id) && !CMF_DECO.includes(d.id) && !(d.bench && !have("bench")) && d.id !== "bench" && d.id !== "garage");
    if (never.length) add(`Pezzi che non hai mai costruito: ${names(never)}.`);
    if (astOpen() && !astWon()) add("La rotta delle stelle è aperta: dalla navetta, nel menu del viaggio, si va ad Astrea, dove è atterrata la scialuppa del Pellicano.");
    return o;
  }
  function diaryMenu() {
    if (!Z.open) return;
    const mach = built.filter(isMachine).length, top = built.reduce((a, b) => Math.max(a, b.l || 1), 1);
    const tip = oraTips()[0];
    const next = diaryNext().map((q) => `<li class="${q.ok ? "ok" : ""}">${q.ok ? "✓" : "→"} ${q.txt}</li>`).join("");
    const log = (OW.log || []).slice().reverse();
    let last = 0; const pages = log.length ? log.map((e) => { const h = e.d !== last ? `<li class="day">Giorno ${e.d}</li>` : ""; last = e.d; return h + `<li>${e.t}</li>`; }).join("") : `<li>Ancora nessuna pagina: costruisci qualcosa.</li>`;
    showOverlay(`<h2>DIARIO DELLA BASE</h2>
      <p class="muted">Giorno ${dayNo()} su Vesper · era ${ERE[era()].name} · ${mach} macchine (fino al livello ${ROMAN[top - 1]}) · comodità ${comfort()} · ${trophies().length} trofei</p>
      <h3>IL PROSSIMO PASSO</h3><p>${tip}</p>
      <h3>COSA VIENE DOPO</h3><ul class="diary">${next}</ul>
      ${questHTML()}
      <h3>LE PAGINE DEL DIARIO</h3><ul class="diary pages">${pages}</ul>
      <div class="row"><button class="alt" type="button" data-build-menu>MENU BASE</button><button class="start" data-close>TORNA ALL'AVVENTURA</button></div>`);
  }
  // from the game (key J, or the button in the BASE menu)
  function openDiary() {
    if (state !== "play" && state !== "shop") return;
    if (state === "play") { mining = false; state = "shop"; keysUp(); if (document.pointerLockElement) document.exitPointerLock(); }
    // away from Vesper the diary of the base stays at home: only the side missions
    menu = Z.open ? diaryMenu : questMenu; menu(); syncControls();
  }
