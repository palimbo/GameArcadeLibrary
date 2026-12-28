  // ---------- Bruno's workshop: the post of the engineer at the base, built once Bruno is safe (BI.bruno) ----------
  // You open it at the building or by talking to Bruno. Three jobs: recycle (the minerals you have too many of become the
  // ones you lack), dismantle without waste (with the workshop the base gives everything back, see dismantle) and improve
  // the gear of the astronaut (BRU, in 14: paid in minerals, three levels, level k needs the era k - 1, kept in OW.bru).
  const bruShop = () => Z.open && built.some((b) => b.d.id === "bruno");
  // the swaps: n of the target for "give" of the mineral you have most of (never titanium or amber, which are the rare ones)
  const RECYCLE = { fe: { n: 2, give: 3 }, cu: { n: 2, give: 3 }, qz: { n: 2, give: 3 }, ic: { n: 2, give: 3 }, ti: { n: 1, give: 8 }, am: { n: 1, give: 8 } };
  const RECYCLE_FROM = ["fe", "cu", "qz", "ic"];
  function recycleFrom(to) {
    let best = null;
    for (const k of RECYCLE_FROM) if (k !== to && (!best || (OW.inv[k] || 0) > (OW.inv[best] || 0))) best = k;
    return best;
  }
  function recycle(to) {
    const r = RECYCLE[to], from = recycleFrom(to); if (!r || !bruShop() || !from) return;
    if ((OW.inv[from] || 0) < r.give || (OW.inv[to] || 0) + r.n > cap()) return;
    OW.inv[from] -= r.give; OW.inv[to] = (OW.inv[to] || 0) + r.n; OW.recy = (OW.recy || 0) + 1;
    logDiary("recy", `Prima volta nell'officina di Bruno: ${r.give} di ${MIN[MI[from]].name} sono diventati ${r.n} di ${MIN[MI[to]].name}.`);
    tone(140, 0.18, "square", 0.025); tone(300, 0.12, "triangle", 0.02, 0.12); zoneSave({}); bruMenu();
  }
  const bruCost = (u, l) => { const o = {}; for (const k in u.cost) o[k] = u.cost[k] * l; return o; };
  function bruUpgrade(id) {
    const u = BRUI[id]; if (!u || !bruShop()) return;
    const l = bruL(id) + 1; if (!u.lv[l - 1] || era() < l - 1) return; const c = bruCost(u, l); if (!has(c)) return;
    pay(c); (OW.bru = OW.bru || {})[id] = l;
    if (id === "piastre") P.hp = Math.min(maxHp(), P.hp + u.lv[0].v);
    logDiary("bru:" + id + l, `Bruno ha montato: ${lc(u.name)}, livello ${ROMAN[l - 1]}.`);
    SND.rare(); say(`Bruno: «${u.name} al livello ${ROMAN[l - 1]}: ${u.lv[l - 1].txt}. Trattala bene.»`); zoneSave({}); bruMenu();
  }
  // what Bruno says when the workshop opens: his own lines, and a few about the work
  const BRU_SAY = ["Qui non si butta niente: ogni bullone torna buono.", "Portami la roba che ti avanza: la pressa la fa a pezzi e la rimette in ordine.", "Il tuo blaster scalda troppo. Lasciamelo un attimo e ci penso io.", "Smonta pure quello che vuoi: se c'è l'officina, i pezzi li recupero tutti."];
  let bruLine = "", bruFix = false;
  function openBruno(fix = false) {
    if (!bruShop() || state !== "play") return;
    if (ROV.on) { say("Prima scendi dal rover.", true); return; }
    OW.crew = OW.crew || {}; const k = OW.crew.bruW = ((OW.crew.bruW || 0) + 1) % BRU_SAY.length;
    bruLine = BRU_SAY[k]; bruFix = fix; if (CRT.bruno) CRT.bruno.talk = 1.5;
    mining = false; state = "shop"; keysUp(); if (document.pointerLockElement) document.exitPointerLock(); menu = bruMenu; bruMenu(); overlay.scrollTop = 0; syncControls();
  }
  function bruMenu() {
    const inv = MIN.map((m) => `${m.name} <b>${OW.inv[m.id] || 0}</b>`).join(" · ");
    const rec = MIN.map((m) => {
      const r = RECYCLE[m.id], from = recycleFrom(m.id), full = (OW.inv[m.id] || 0) + r.n > cap(), ok = from && (OW.inv[from] || 0) >= r.give && !full;
      return `<button type="button" class="upg" data-ricicla="${m.id}" ${ok ? "" : "disabled"}>+${r.n} ${m.name.toUpperCase()}<span>${full ? "lo zaino è pieno" : `per ${r.give} di ${MIN[MI[from]].name}`}</span></button>`;
    }).join("");
    const ups = BRU.map((u) => {
      const l = bruL(u.id) + 1, nx = u.lv[l - 1], c = nx && bruCost(u, l), eraOk = era() >= l - 1;
      return `<button type="button" class="upg" data-bru="${u.id}" ${nx && eraOk && has(c) ? "" : "disabled"}>${u.name.toUpperCase()} ${nx ? "· LIVELLO " + ROMAN[l - 1] : "· AL MASSIMO"}<span>${nx ? (eraOk ? nx.txt : "serve l'era " + ERE[l - 1].name) + " · " + costStr(c) : u.lv[u.lv.length - 1].txt}</span></button>`;
    }).join("");
    const broken = brokenList(), worn = built.filter((b) => !b.broken && b.hp < MHP), fc = bruRepairCost();
    const names = broken.map((b) => lc(b.d.name)).join(", ");
    const fix = broken.length || worn.length ? `<div class="upgs"><button type="button" class="upg" style="grid-column: 1 / -1" data-bru-fix ${has(fc) ? "" : "disabled"}>RIPARA TUTTO${broken.length ? ` · ${broken.length} ${broken.length === 1 ? "MACCHINA ROTTA" : "MACCHINE ROTTE"}` : ""}<span>${broken.length ? names + " · " + costStr(fc) : "qualche graffio dello sciame: lo sistema gratis"}</span></button></div>` : "";
    const line = broken.length ? `Lo sciame mi ha lasciato del lavoro: ${broken.length === 1 ? "una macchina rotta" : broken.length + " macchine rotte"}. Le rimetto in piedi per un quarto di quello che costano.` : bruLine;
    showOverlay(`<h2>OFFICINA DI BRUNO</h2><p>Bruno: «${bruFix ? "Granate al completo e scudo ricaricato. " : ""}${line}»</p>${fix}<p class="muted">Nello zaino: ${inv} (al massimo ${cap()} per tipo) · con l'officina, smontando dal menu della base ti torna tutto</p>
      <p class="muted"><b>Ricicla</b>: la pressa prende il minerale che ti avanza di più e lo cambia con quello che ti manca</p><div class="upgs">${rec}</div>
      <p class="muted"><b>Migliora</b>: blaster e tuta, anche nelle missioni e sugli altri pianeti</p><div class="upgs">${ups}</div>
      <div class="row"><button class="start" data-close>TORNA ALL'AVVENTURA</button></div>`, true);
  }
