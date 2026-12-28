  // ---------- the survivors of the Pellicano: three of its crew, woken from their pods, who live at the base on Vesper ----------
  // Their stories are side missions (see QUESTS: the pod of each one, then a mission of their own). Here: who they are,
  // where they stand, how they follow you on the way to the base, what they do for you when you talk to them, and how
  // they look (the astronaut of Blender, with the colour of their suit). Nothing new is saved: who is safe comes from
  // OW.sq, and OW.crew keeps only the day of the last favour and which line each one has said.
  //   tint  the colour of the suit; near  the machines they like to stand by (the first one built), else beside the ship (off)
  const CREW = {
    mira: { name: "Mira", full: "Mira Solari", role: "il medico", tint: [0.72, 1.15, 0.78], near: ["green", "bed"], off: [5, 6],
      talk: ["Mira: «Prima del viaggio facevo il medico in una stazione su Titano. Lì almeno lo sciame non c'era.»", "Mira: «Le piante della serra mi ricordano casa. Annaffiale, ogni tanto. Anzi, lo faccio io.»", "Mira: «Ogni sera conto le stelle che vedo da qui. Una di quelle è la scialuppa, me lo sento.»"] },
    bruno: { name: "Bruno", full: "Bruno Ferri", role: "l'ingegnere", tint: [1.3, 0.86, 0.5], near: ["bruno", "shop", "bench", "gen"], off: [-6, 5],
      talk: ["Bruno: «Il Pellicano era una vecchia carretta, ma la volevo bene. L'ho rattoppata così tante volte…»", "Bruno: «Le tue macchine fanno un bel ronzio. Quella raffineria però perde: gliela sistemo io, stanotte.»", "Bruno: «Quando torna la scialuppa, la prima cosa che faccio è un caffè vero. Qui c'è solo la polvere rossa.»"] },
    tea: { name: "Tea", full: "Tea Valli", role: "la pilota", tint: [0.62, 0.86, 1.35], near: ["garage", "ant", "tele"], off: [6, -5],
      talk: ["Tea: «La rotta delle stelle l'ho tracciata io. Sei salti, sei pianeti, e poi oltre: chissà fin dove sono arrivati.»", "Tea: «La tua navetta è piccola, ma è agile. Quando parti, tienila bassa sulle maree di Nerea.»", "Tea: «Il capitano diceva sempre: nessuno resta indietro. Hai fatto quello che avrebbe fatto lui.»"] },
    // the four of the lifeboat, at the base once the lighthouse of Astrea is quiet (fin: they come with the end of the journey)
    dario: { name: "Dario", full: "Dario Conti", role: "il capitano", fin: true, tint: [1.3, 1.12, 0.55], near: ["cmd", "troph", "flag"], off: [-5, -6],
      talk: ["Dario: «Un capitano dovrebbe salvare il suo equipaggio. Stavolta è andata al contrario: grazie.»", "Dario: «Nessuno resta indietro. L'ho detto per anni: è bello vederlo fare da qualcun altro.»", "Dario: «Questa base è meglio del Pellicano. Non dirlo a Bruno.»"] },
    livia: { name: "Livia", full: "Livia Marchetti", role: "la navigatrice", fin: true, tint: [1.2, 0.7, 1.25], near: ["maps", "radar", "ant"], off: [8, 1],
      talk: ["Livia: «Tea ha tracciato la rotta, io l'ho seguita. Le boe le ho piantate tutte io, una per pianeta.»", "Livia: «Di notte, verso est, si vede una stella che lampeggia piano. È il faro di Astrea: adesso tiene la rotta accesa per tutti.»", "Livia: «Sette mondi, una luce sola. I custodi sapevano il fatto loro.»"] },
    irene: { name: "Irene", full: "Irene Bassi", role: "la biologa", fin: true, tint: [0.6, 1.25, 1.1], near: ["lab", "pen", "green"], off: [-8, -1],
      talk: ["Irene: «I brucatori di Vesper hanno quattro stomaci. Lo sapevi? Io ancora non ci credo.»", "Irene: «Le eco del faro erano copie di luce, ma perfette: ogni scaglia, ogni zampa. I custodi studiavano ogni creatura dei loro mondi.»", "Irene: «Domani vado a contare le lanterne del cielo. Vieni anche tu?»"] },
    nico: { name: "Nico", full: "Nico Sartori", role: "il cuoco", fin: true, tint: [1.3, 0.9, 0.82], near: ["cook", "table", "store"], off: [1, 8],
      talk: ["Nico: «Ho salvato una sola cosa dalla scialuppa: il caffè. Bruno mi ha abbracciato.»", "Nico: «I funghi della giungla, cotti piano, sanno di nocciola. Quelli che brillano no: quelli lasciali stare.»", "Nico: «Stasera si mangia tutti insieme, sette più uno. Anzi, sette più due: c'è anche ORA.»"] },
  };
  // what the three of Vesper say once the whole crew is home, in place of the line where they still wait (k)
  const CREW_FIN = {
    mira: "Mira: «Sette su sette. Stasera conto le stelle con tutti quanti, e la più luminosa è il faro.»", miraK: 2,
    bruno: "Bruno: «Nico mi ha fatto un caffè vero. Valeva la pena aspettare tutto questo tempo.»", brunoK: 2,
    tea: "Tea: «La rotta l'ho tracciata io, ma l'hai finita tu. Mettiamoci d'accordo: era di tutti e due.»", teaK: 0,
  };
  // where each one is now: x, z, yaw; hx, hz the place they live; walk the phase of the steps; wait true when left behind
  const CRT = {};
  for (const id in CREW) CRT[id] = { id, x: 0, z: 0, y: 0, yaw: 0, spd: 0, walk: 0, hx: 0, hz: 0, home: false, mode: "none", wx: 0, wz: 0, wt: 0, wait: false, inRov: false, sayT: 0, talk: 0 };
  let crewReady = false;
  const crewTurn = (a, b, k) => a + clamp(angDiff(a, b), -k, k);
  function startCrew() { crewReady = false; for (const id in CRT) { CRT[id].mode = "none"; CRT[id].home = false; } } // the home is found again with the base of this visit
  // the rescue mission of a survivor, and what they are doing: "none" (asleep, or not found yet), "follow", "home"
  function crewMode(id) {
    if (CREW[id].fin) return Z.open && OW.fin ? "home" : "none"; // the lifeboat: at home after Astrea
    const q = QI[id]; if (!Z.open || !q) return "none";
    if (qDone(q)) return "home";
    const st = qSt(q); return st && q.steps[st.s] && q.steps[st.s].t === "scorta" ? "follow" : "none";
  }
  // the place they live: by the machine they like, or beside the ship; on walkable ground, out of the way
  function crewHome(id) {
    const c = CRT[id], d = CREW[id]; let x = Z.ship[0] + d.off[0], z = Z.ship[1] + d.off[1];
    for (const k of d.near) { const b = built.find((q) => q.d.id === k && Math.hypot(q.x - Z.ship[0], q.z - Z.ship[1]) < 70); if (b) { const a = Math.atan2(Z.ship[0] - b.x, Z.ship[1] - b.z); x = b.x + Math.sin(a) * (b.d.r + 1.6); z = b.z + Math.cos(a) * (b.d.r + 1.6); break; } }
    if (!freeAt(x, z, 0.5)) for (let r = 1; r <= 8; r++) { let ok = false; for (let k = 0; k < 12 && !ok; k++) { const px = x + Math.cos(k / 12 * TAU) * r, pz = z + Math.sin(k / 12 * TAU) * r; if (freeAt(px, pz, 0.5)) { x = px; z = pz; ok = true; } } if (ok) break; }
    c.hx = x; c.hz = z; c.home = true; c.wx = x; c.wz = z; c.wt = 0;
  }
  function crewOf(id) { const c = CRT[id]; if (!c.home && Z.ship) crewHome(id); return c; }
  const crewSafe = () => Object.keys(CREW).filter((id) => QI[id] && qDone(QI[id]));
  // a survivor talks: the radio voice shows their words, at most one line every few seconds when it is not asked for
  function crewSay(c, s, now = false) { if (!now && c.sayT > 0) return; c.sayT = 7; say(s, now); }
  function updateCrew(dt) {
    if (!Z.open || !Z.ship) return;
    for (const id in CRT) {
      const c = crewOf(id), m = crewMode(id); c.sayT -= dt; c.talk = Math.max(0, c.talk - dt);
      if (m !== c.mode) {
        // she wakes up beside her pod (or, after a trip to a mission, next to you); once safe she walks to her place
        if (m === "follow") { const p = crewReady ? qAt(QI[id].pod) : [P.x, P.z]; c.x = p[0] + 1.5; c.z = p[1] + 1.5; resolve(c, 0.4); }
        if (m === "home" && !crewReady) { c.x = c.hx; c.z = c.hz; }
        c.mode = m; c.wait = false; c.inRov = false;
      }
      if (m === "none") continue;
      let tx = c.x, tz = c.z, run = 0;
      if (m === "follow") {
        // in the rover she sits beside you (if she was not left behind); on foot she keeps two steps behind, and stops when the swarm is on her or you are too far
        if (ROV.on) { if (c.inRov || !c.wait) { c.inRov = true; c.x = ROV.x; c.z = ROV.z; c.spd = 0; c.y = heightAt(c.x, c.z); continue; } }
        else if (c.inRov) { c.inRov = false; c.x = P.x - Math.sin(P.yaw) * 1.6; c.z = P.z - Math.cos(P.yaw) * 1.6; resolve(c, 0.4); }
        const d = Math.hypot(P.x - c.x, P.z - c.z), tok = id + ":";
        const foe = EN.some((e) => e.on && !e.dead && typeof e.sq === "string" && e.sq.startsWith(tok) && Math.hypot(e.x - c.x, e.z - c.z) < 7);
        c.wait = d > 22;
        if (foe) crewSay(c, `${CREW[id].name}: «Ce n'è uno qui vicino! Aiutami!»`);
        else if (c.wait) crewSay(c, `${CREW[id].name}: «Aspettami! Non ce la faccio a starti dietro.»`);
        else if (d > 2.6) { tx = P.x; tz = P.z; run = d > 7 ? 1 : 0; }
      } else {
        // at home: a few steps here and there, and a look at you when you come near
        const dp = Math.hypot(P.x - c.x, P.z - c.z);
        if (dp < 5 && !ROV.on) { c.yaw = crewTurn(c.yaw, Math.atan2(P.x - c.x, P.z - c.z), 4 * dt); c.spd = damp(c.spd, 0, 8, dt); c.walk += c.spd * dt * 1.6; c.y = heightAt(c.x, c.z); continue; }
        if ((c.wt -= dt) <= 0) { c.wt = fr(4, 9); const a = fr(0, TAU), r = fr(0, 2.5); c.wx = c.hx + Math.cos(a) * r; c.wz = c.hz + Math.sin(a) * r; }
        if (Math.hypot(c.wx - c.x, c.wz - c.z) > 0.4) { tx = c.wx; tz = c.wz; run = Math.hypot(c.hx - c.x, c.hz - c.z) > 12 ? 1 : 0; }
      }
      const dx = tx - c.x, dz = tz - c.z, dl = Math.hypot(dx, dz);
      const want = dl < 0.05 ? 0 : m === "follow" ? Math.min(run ? 6.2 : 3.4, dl * 1.6) : run ? 4.5 : 1.3;
      c.spd = damp(c.spd, want, 6, dt);
      const ox = c.x, oz = c.z;
      if (c.spd > 0.05 && dl > 0.05) { moveBody(c, dx / dl * c.spd * dt, dz / dl * c.spd * dt, 0.4); c.yaw = crewTurn(c.yaw, Math.atan2(dx, dz), 8 * dt); }
      // blocked by a wall or a rock while trying to walk (or far behind, after a teleport): she catches up behind you
      c.stuck = want > 1 && Math.hypot(c.x - ox, c.z - oz) < want * dt * 0.3 ? (c.stuck || 0) + dt : 0;
      if (m === "follow" && (c.stuck > 1.2 || Math.hypot(P.x - c.x, P.z - c.z) > 60)) { c.x = P.x - Math.sin(P.yaw) * 2; c.z = P.z - Math.cos(P.yaw) * 2; resolve(c, 0.4); c.stuck = 0; }
      c.walk += c.spd * dt * 1.6; c.y = heightAt(c.x, c.z);
    }
    crewReady = true;
  }
  // a teleport takes along whoever walks with you
  function crewHop(ox, oz) { for (const id in CRT) { const c = CRT[id]; if (c.mode === "follow" && !c.inRov && Math.hypot(c.x - ox, c.z - oz) < 14) { c.x = P.x + 1.4; c.z = P.z + 1.2; resolve(c, 0.4); } } }
  // the ones at home can be talked to
  function crewActs(test) { if (Z.open) for (const id in CRT) { const c = CRT[id]; if (c.mode === "home") test(c.x, c.z, "crew", c); } }
  function crewJob(id) { const q = QUESTS.find((k) => k.who === id); return q && qOpen(q) && !qDone(q) ? q : null; }
  function crewLabel(c) { const q = crewJob(c.id); return `Parla con ${CREW[c.id].name}${q && !qSt(q) ? " (ha un incarico)" : ""}`; }
  function crewTalk(c) {
    const d = CREW[c.id], q = crewJob(c.id), busy = QUESTS.find((k) => k.z === ZI && qSt(k) && !qDone(k));
    c.talk = 1.5; SND.beacon(); OW.crew = OW.crew || {};
    if (q && !qSt(q)) {
      if (busy) { crewSay(c, `${d.name}: «Ho una cosa da chiederti, ma prima finisci quello che stai facendo: ${busy.name}.»`, true); return; }
      msgQ.length = 0; qBegin(q); QRT.id = null; return;
    }
    if (q) { crewSay(c, `${d.name}: «${qLabel(q)}: conto su di te.»`, true); return; }
    // what each one does for you
    if (c.id === "mira" && (P.hp < maxHp() || P.o2 < 100)) { P.hp = maxHp(); P.o2 = 100; burst(P.x, P.y + 1.2, P.z, 24, 2, 0.6, 0.4, [0.6, 1, 0.7], 1, -1); crewSay(c, "Mira: «Fermo lì, fammi vedere… Ecco fatto: come nuovo. La prossima volta schivali, eh.»", true); zoneSave({}); return; }
    if (c.id === "bruno" && bruShop()) { const fix = P.gren < grenMax() || P.sh < shMax(); P.gren = grenMax(); P.sh = shMax(); if (fix) zoneSave({}); openBruno(fix); return; }
    if (c.id === "bruno" && (P.gren < grenMax() || P.sh < shMax())) { P.gren = grenMax(); P.sh = shMax(); crewSay(c, "Bruno: «Granate al completo e scudo ricaricato. Cerca di riportarmeli interi, ogni tanto.»", true); zoneSave({}); return; }
    const day = Math.floor(OW.day);
    if (c.id === "tea" && qDone(QI.radio) && OW.crew.tea !== day && !EV.k) {
      if (startEvent("capsula")) { OW.crew.tea = day; say("Tea: «Con la radio della scialuppa posso guidare un lancio dall'orbita: uno al giorno. Corri a prenderlo!»"); zoneSave({}); return; }
    }
    // the four of the lifeboat, at their post: what the post does for you, when there is something to do
    if (d.fin && postAct(c.id, true)) return;
    // otherwise a word about themselves, a different one each time
    const lines = d.fin ? d.talk : OW.fin ? d.talk.map((l, i) => (i === CREW_FIN[c.id + "K"] ? CREW_FIN[c.id] : l)) : d.talk.concat(qDone(QI.radio) ? [`${d.name}: «Da quando Tea li ha sentiti alla radio, dormo meglio. Prima o poi ci rivedremo tutti.»`] : []);
    const k = OW.crew[c.id + "K"] = ((OW.crew[c.id + "K"] || 0) + 1) % lines.length;
    crewSay(c, lines[k], true);
  }
  // when a buoy of the Pellicano lights up, one of the survivors at the base hears it on the radio
  const CREW_RADIO = {
    nerea: "«La boa di Nerea! È passata dalla mia scialuppa, quella: la riconosco dal suono.»",
    brontea: "«Brontea… lì il capitano voleva fermarsi solo un giorno. Sono contento che ce l'abbiano fatta.»",
    limora: "«Respira piano, lì sotto. E grazie per ogni boa: qui alla base facciamo festa a ognuna.»",
    zefira: "«Zefira! Seguivano il vento, allora: è proprio la rotta che avevo tracciato.»",
    arenia: "«Ancora una boa. Mancano poche stelle alla fine della rotta: tieni duro.»",
    ialina: "«L'ultima boa… sono andati oltre. Quando trovi la loro strada, chiamaci: veniamo anche noi.»",
  };
  function crewRadio(id) {
    const safe = crewSafe(); if (!safe.length || !CREW_RADIO[id]) return;
    const who = safe.includes("tea") && (id === "zefira" || id === "nerea") ? "tea" : safe[Object.keys(CREW_RADIO).indexOf(id) % safe.length];
    say(`Dalla base di Vesper, ${CREW[who].name} alla radio: ${CREW_RADIO[id]}`);
  }
  // the pod: a long white capsule, frosted and lit while someone sleeps inside, open and dark once awake
  function drawPod(q, st, t) {
    const p = qAt(q.pod), y = heightAt(p[0], p[1]), awake = q.steps[st.s] && q.steps[st.s].t === "scorta";
    const m = at(p[0], y + 0.2, p[1], 0.6); mS(m, 1.2, 1.0, 2.5); mRX(m, 0.12);
    draw(ME.crate, m, awake ? 0.9 : 1.6, awake ? 0.92 : 1.68, awake ? 0.95 : 1.8, 1, awake ? 0 : 0.35 + Math.sin(t * 2) * 0.12);
    if (!awake) { const g = at(p[0], y + 1.3, p[1], t * 0.5, 0.5); draw(ME.orb, g, q.col[0], q.col[1], q.col[2], 1, 1 + Math.sin(t * 3) * 0.3); light(p[0], y + 1.4, p[1], 6, q.col[0], q.col[1], q.col[2]); }
  }
  // the survivors, drawn like the astronaut with the colour of their suit and the Blender clips (idle, walk, run)
  const CPOSE = { spd: 0, walk: 0, airW: 0, airT: 0, landT: 9, grounded: true, dodgeA: 9, hurtT: 0, dead: false, deadT: 0 };
  function drawCrew() {
    if (!Z.open) return;
    for (const id in CRT) {
      const c = CRT[id]; if (c.mode === "none" || c.inRov) continue;
      if (Math.hypot(c.x - cam.x, c.z - cam.z) > 90) continue;
      CPOSE.spd = c.spd; CPOSE.walk = c.walk;
      const A = AN.astro, po = astroPose(CPOSE), v = (n) => av(A, po, n), [tr, tg, tb] = CREW[id].tint;
      const root = mAt(0, c.x, c.y, c.z, c.yaw); mT(root, 0, v("root.ty"), 0); mRX(root, v("root.rx"));
      const hips = mFrom(1, 0); mT(hips, 0, 0.98 + v("hips.ty"), 0); mRY(hips, v("hips.ry")); mRX(hips, v("hips.rx")); mRZ(hips, v("hips.rz"));
      bone(0, hips);
      for (let s = -1; s <= 1; s += 2) {
        const sd = s < 0 ? "L" : "R";
        const th = mFrom(2, 1); mT(th, s * 0.14, -0.04, 0); mRX(th, v("thigh" + sd + ".rx")); mRZ(th, v("thigh" + sd + ".rz")); bone(s < 0 ? 1 : 3, th);
        const sh = mFrom(3, 2); mT(sh, 0, -0.42, 0); mRX(sh, v("shin" + sd + ".rx")); bone(s < 0 ? 2 : 4, sh);
      }
      const tor = mFrom(2, 1); mT(tor, 0, 0.1, 0); mRY(tor, v("torso.ry")); mRX(tor, v("torso.rx")); mRZ(tor, v("torso.rz")); bone(5, tor);
      const pk = mFrom(3, 2); mT(pk, 0, 0.06, -0.29); mRX(pk, v("pack.rx")); bone(6, pk);
      // the head nods while they talk
      const hd = mFrom(4, 2); mT(hd, 0, 0.6, 0.02); mRY(hd, v("head.ry")); mRX(hd, v("head.rx") + (c.talk > 0 ? Math.sin(clock * 9) * 0.08 : 0));
      bone(7, hd); drawRigid(RG.visor, hd, tr * 0.8, tg * 0.8, tb * 0.8, 0.15, 1);
      for (let s = -1; s <= 1; s += 2) {
        const sd = s < 0 ? "L" : "R";
        const ua = mFrom(5, 2); mT(ua, s * 0.37, 0.52, 0); mRX(ua, v("upper" + sd + ".rx")); mRZ(ua, v("upper" + sd + ".rz")); bone(s < 0 ? 8 : 10, ua);
        const fa = mFrom(6, 5); mT(fa, 0, -0.34, 0); mRX(fa, v("fore" + sd + ".rx")); bone(s < 0 ? 9 : 11, fa);
      }
      drawRig(RG.astro, tr, tg, tb);
    }
  }
