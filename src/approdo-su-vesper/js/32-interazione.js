  // ---------- interaction ----------
  function nearestAct() {
    let best = null, bd = 2.8;
    const test = (x, z, kind, o) => { const d = Math.hypot(P.x - x, P.z - z); if (d < bd) { bd = d; best = { kind, o }; } };
    for (const b of beacons) test(b.x, b.z, "beacon", b);
    for (const p of pylons) if (!p.on && !p.charging) test(p.x, p.z, "pylon", p);
    if (crate && !crate.open) test(crate.x, crate.z, "crate", crate);
    if (piece && piece.on && Z.steps[stepI] && Z.steps[stepI].t === "pick") test(piece.x, piece.z, "piece", piece);
    if (tablet) test(tablet.x, tablet.z, "tablet", tablet);
    for (const r of runes) test(r.x, r.z, "rune", r);
    for (const f of fires) if (!f.lit) test(f.x, f.z, "fire", f);
    shrineActs(test); questActs(test); crewActs(test);
    for (const r of rods) if (!r.full && !r.on && r.cool <= 0) test(r.x, r.z, "rod", r);
    for (const q of anchors) if (!q.on && !(q.wall && q.wall.on)) test(q.x, q.z, "anchor", q);
    for (const m of mirrors) if (m.st === "buried") test(m.x, m.z, "mirror", m);
    for (const p of prisms) test(p.x, p.z, "prism", p);
    for (const q of alens) if (!q.on && !q.charging) test(q.x, q.z, "alens", q);
    if (heartC && heartC.on && Z.steps[stepI] && Z.steps[stepI].t === "heart") test(heartC.x, heartC.z, "heart", heartC);
    for (const q of shells) if (!q.open) { const d = Math.hypot(P.x - q.x, P.z - q.z) - 1.2; if (d < bd) { bd = d; best = { kind: "shell", o: q }; } }
    if (Z.open) for (const b of built) if (b.broken) { const d = Math.hypot(P.x - b.x, P.z - b.z) - b.d.r; if (d < bd) { bd = d; best = { kind: "fix", o: b }; } }
    if (Z.open) for (const b of built) if (b.broken) continue; else if (b.d.id === "tele") test(b.x, b.z, "tele", b); else if (b.d.id === "bed") test(b.x, b.z, "bed", b); else if (b.d.id === "ant") test(b.x, b.z, "ant", b); else if (b.d.id === "bruno") test(b.x, b.z, "bruno", b); else if (b.d.crew) test(b.x, b.z, "post", b);
    if (Z.open) for (const st of Z.sites) { const d = Math.hypot(P.x - st.x, P.z - st.zz); if (d < 5 && d < bd + 2.2) { bd = d - 2.2; best = { kind: "site", o: st }; } }
    if (Z.open && EV.k === "capsula" && EV.landed && !EV.open) test(EV.x, EV.z, "capsule", EV);
    if (travelHere()) { const d = Math.hypot(P.x - Z.ship[0], P.z - Z.ship[1]) - 3.2; if (d < bd) { bd = d; best = { kind: "ship", o: Z.ship }; } }
    if (Z.open && ROV.here) { if (ROV.on) return { kind: "roverOut", o: ROV }; const d = Math.hypot(P.x - ROV.x, P.z - ROV.z) - 1.2; if (d < bd) { bd = d; best = { kind: "rover", o: ROV }; } }
    return best;
  }
  function actLabel(a) {
    if (!a) return "";
    if (a.kind === "beacon") return a.o.broken ? "Ripara il faro (" + costStr(FIX) + ")" : a.o.on ? "Faro: potenziamenti" : "Attiva il faro";
    if (a.kind === "pylon") return "Attiva il pilone";
    if (a.kind === "crate") return "Apri la cassa";
    if (a.kind === "piece") return "Prendi " + PIECES[ZI];
    if (a.kind === "tablet") return "Leggi l'iscrizione";
    if (a.kind === "rune") return runeLabel(a.o);
    if (a.kind === "fire") return fireLabel(a.o);
    if (a.kind === "shrine") return shrineLabel(a.o);
    if (a.kind === "quest") return questLabel(a.o);
    if (a.kind === "crew") return crewLabel(a.o);
    if (a.kind === "rod") return "Accendi il parafulmine";
    if (a.kind === "anchor") return "Riaccendi l'ancora";
    if (a.kind === "mirror") return "Dissotterra lo specchio";
    if (a.kind === "prism") return "Gira il prisma";
    if (a.kind === "alens") return "Riaccendi la lente di " + lensName(a.o);
    if (a.kind === "heart") return "Prendi il cristallo puro";
    if (a.kind === "shell") return shellWet(a.o) ? "Conchiglia chiusa: alta marea" : "Apri la conchiglia";
    if (a.kind === "tele") return "Teletrasporto";
    if (a.kind === "ship") return "Navetta: viaggio";
    if (a.kind === "rover") return "Sali sul rover";
    if (a.kind === "capsule") return capsuleGuard() ? "Capsula: prima via lo sciame" : "Apri la capsula";
    if (a.kind === "roverOut") return "Scendi dal rover";
    if (a.kind === "bruno") return "Officina di Bruno";
    if (a.kind === "post") return postLabel(a.o);
    if (a.kind === "fix") return `Ripara ${lc(a.o.d.name)} (${costStr(fixCost(a.o, FIX_SELF))})`;
    if (a.kind === "ant") return a.o.on ? "Parla con ORA" : "Antenna spenta: serve energia";
    if (a.kind === "bed") return OWDAY < 0.5 ? "Dormi fino al mattino" : "Branda (si dorme di notte)";
    if (a.kind === "site") { const nx = nextSite(); return OW.done.includes(a.o.z) ? "Missione già compiuta" : nx === a.o ? "Entra: " + ZONES[a.o.z].name : "Prima: " + (nx ? ZONES[nx.z].name : ""); }
    return "";
  }
  function interact() {
    const a = nearestAct(); if (!a || P.dead) return;
    if (a.kind === "beacon") {
      const b = a.o;
      if (b.broken) {
        if (!has(FIX)) { say(`Questo faro è guasto: per ripararlo servono ${costStr(FIX)}.`, true); return; }
        for (const k in FIX) OW.inv[k] -= FIX[k]; b.broken = false; say("Faro riparato! Da quassù il segnale arriva lontano.", true);
      }
      if (!b.on) {
        b.on = true; b.t = 0; lastBeacon = beacons.indexOf(b); P.hp = maxHp(); P.sh = shMax(); P.gren = grenMax(); SND.beacon();
        burst(b.x, heightAt(b.x, b.z) + 2.8, b.z, 30, 4, 1, 0.5, [0.5, 1, 1], 1, -1);
        addScore(50, b.x, heightAt(b.x, b.z) + 3.5, b.z);
        zoneSave({});
        if (!seen.beacon) { seen.beacon = 1; say(`Faro attivo: progressi salvati, salute e granate al massimo. Con @act qui vicino apri i potenziamenti.`); }
        else say("Faro attivo: progressi salvati.");
      } else openShop(beacons.indexOf(b));
    } else if (a.kind === "anchor") { lightAnchor(a.o);
    } else if (a.kind === "mirror") { digMirror(a.o);
    } else if (a.kind === "prism") { turnPrism(a.o);
    } else if (a.kind === "alens") { lensStart(a.o);
    } else if (a.kind === "heart") {
      heartC.on = false; SND.piece(); const y = heightAt(heartC.x, heartC.z); burst(heartC.x, y + 1.6, heartC.z, 60, 5, 1.2, 0.5, [0.9, 0.7, 1.2], 1, -1);
      addScore(500, heartC.x, y + 2.5, heartC.z); zoneSave({});
    } else if (a.kind === "pylon") {
      const p = a.o; p.charging = true; SND.beacon(); activateGroup(p.id);
      say(pylons.filter((q) => q.on).length === 2 ? "Ultimo pilone! Resisti finché si carica." : "Pilone in carica. Resta qui vicino e difenditi!");
    } else if (a.kind === "crate") {
      crate.open = true; crate.t = 0; collected.add("crate"); SND.rare(); foundSecret(crate.x, heightAt(crate.x, crate.z) + 1.5, crate.z);
      const can = UPG.filter((u) => up[u.id] < u.max);
      if (can.length) { const u = can[(Math.random() * can.length) | 0]; up[u.id]++; P.hp = Math.min(maxHp(), P.hp + 25); say(`Cassa di potenziamenti! ${u.name} migliorato gratis.`); }
      else { cur += 20; say("Cassa di potenziamenti: hai già tutto, ti tieni 20 cristalli."); }
      burst(crate.x, heightAt(crate.x, crate.z) + 1, crate.z, 30, 4, 1, 0.4, [1, 0.8, 0.4]);
    } else if (a.kind === "piece") {
      piece.on = false; SND.piece(); burst(piece.x, heightAt(piece.x, piece.z) + 1.2, piece.z, 50, 5, 1.2, 0.5, [0.5, 1, 0.9], 1, -1);
      addScore(500, piece.x, heightAt(piece.x, piece.z) + 2, piece.z);
      zoneComplete();
    } else if (a.kind === "capsule") { openCapsule();
    } else if (a.kind === "quest") { questAct(a.o);
    } else if (a.kind === "crew") { crewTalk(a.o);
    } else if (a.kind === "rover") { enterRover();
    } else if (a.kind === "roverOut") { leaveRover();
    } else if (a.kind === "tele") { openTele(a.o);
    } else if (a.kind === "ship") { openTravel();
    } else if (a.kind === "ant") { oraTalk(a.o);
    } else if (a.kind === "bruno") { openBruno();
    } else if (a.kind === "post") { postAct(a.o.d.crew);
    } else if (a.kind === "fix") { fixSelf(a.o);
    } else if (a.kind === "bed") {
      if (OWDAY >= 0.5) { say("È giorno: non hai sonno. Torna qui quando fa buio.", true); return; }
      if (EN.some((e) => e.on && !e.dead && e.type !== "nest" && Math.hypot(e.x - P.x, e.z - P.z) < 18)) { say("Non si dorme con lo sciame qui intorno!", true); return; }
      OW.day = Math.floor(OW.day) + 1.07; P.hp = maxHp(); P.o2 = 100; P.gren = grenMax();
      for (const e of EN) if (e.on && !e.dead && e.type !== "nest" && Math.hypot(e.x - P.x, e.z - P.z) > 20) e.on = false;
      const gift = cmfTier() >= 4 ? 5 : 0; cur += gift;
      say(`Buongiorno! Hai dormito fino all'alba: salute e ossigeno al massimo, viaggio salvato.${gift ? " Sul tavolo ORA ti ha lasciato 5 cristalli ◆." : ""}`, true); zoneSave({});
    } else if (a.kind === "site") {
      const st = a.o;
      if (OW.done.includes(st.z)) say("Qui hai già finito: il pezzo è a bordo.", true);
      else if (nextSite() !== st) say(`Prima serve il segnale ${ZONE_DI[nextSite().z]}: segui la bussola.`, true);
      else enterSite(st);
    } else if (a.kind === "rod") {
      const r = a.o; r.on = true; r.t = 1.2; SND.beacon(); burst(r.x, heightAt(r.x, r.z) + 4.5, r.z, 20, 4, 0.6, 0.3, [0.6, 0.85, 1]);
      if (!Z.nembo) { activateGroup(r.id); say(rods.filter((q) => q.full).length === rods.length - 1 ? "Ultimo parafulmine! Resta qui finché la cella è piena." : "Parafulmine acceso: ora attira i fulmini. Resta vicino e difenditi!"); }
      else sayOnce("nbRodOn", "Parafulmine acceso! Restagli vicino: il prossimo fulmine del Nembo finirà lì, e tornerà indietro.");
    } else if (a.kind === "shell") {
      const q = a.o;
      if (shellWet(q)) { say("È serrata: con l'acqua sopra le conchiglie restano chiuse. Aspetta la bassa marea.", true); return; }
      q.open = true; q.t = 0; SND.piece(); const gy = heightAt(q.x, q.z);
      burst(q.x, gy + 1.2, q.z, 40, 4, 1.1, 0.45, [0.7, 1, 1], 1, -1); light(q.x, gy + 1.5, q.z, 10, 1.2, 1.6, 1.8);
      addScore(400, q.x, gy + 2.2, q.z); activateGroup("s" + shells.indexOf(q));
      const n = shells.filter((k2) => k2.open).length;
      say(n < shells.length ? `Perla di marea presa: ${n} su ${shells.length}. Attento, qualcosa si è svegliato!` : "Ecco la terza perla! Ora ce ne andiamo… appena hai ripulito i dintorni.", true);
      zoneSave({});
    } else if (a.kind === "rune") runeAct(a.o);
    else if (a.kind === "fire") lightFire(a.o);
    else if (a.kind === "shrine") shrineAct(a.o);
    else if (a.kind === "tablet") {
      say("«Ogni pedana sveglia la sua luce, e anche le due vicine.» Le luci vanno in cerchio, come le pedane.", true);
      say("Pensaci così: salire su una pedana cambia tre luci. Prova a partire da quelle spente.");
    }
  }
  // a shell opens only when the water over it is shallow (low tide)
  const shellWet = (q) => SEA.lv - heightAt(q.x, q.z) > 0.2;
  function foundSecret(x, y, z) {
    secrets++; addScore(150, x, y + 0.6, z); light(x, y, z, 8, 1.5, 1.3, 0.6);
    say(`Segreto trovato! (${secrets}/${secretsTot})`);
    if (secrets >= secretsTot && secretsTot > 0) { feat("segreti"); addScore(300, x, y + 1.4, z); say("Hai trovato tutti i segreti della zona!"); }
  }

