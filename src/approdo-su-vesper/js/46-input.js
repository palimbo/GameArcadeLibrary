  // =====================================================================
  // 21. Input: keyboard, mouse and touch
  // =====================================================================
  const keys = {};
  let mouseNX = 0.15, mouseNY = 0, mouseIn = false, mouseDown = false;
  function keysUp() { for (const k in keys) keys[k] = false; mouseDown = false; IN.fire = false; IN.gren = false; }
  window.addEventListener("keydown", (e) => {
    const k = e.key.length === 1 ? e.key.toLowerCase() : e.key;
    if ((state === "menu" || state === "over" || state === "end") && e.key === "Enter") { const sv = readSave(); startGame(sv && state !== "end" ? "resume" : "new"); return; }
    if (state === "tally" && e.key === "Enter") { nextZone(); return; }
    if ((k === "p" || e.key === "Escape") && !e.repeat) { togglePause(); return; }
    if (LIFT.on) { if (state === "play" && !e.repeat) liftSkip(); return; }
    if (k === "m" && !e.repeat && (state === "play" || MAP.open)) { if (MAP.open) closeMap(); else openMap(); return; }
    if (state !== "play") return;
    if (k === " " && !e.repeat) IN.dodge = true;
    if (k === "e" && !e.repeat) IN.act = true;
    if (k === "c" && !e.repeat) toggleLock();
    if (k === "f" && !e.repeat && !placing) toggleMining();
    if (k === "b" && !e.repeat) { if (placing) cancelPlace(); else openBuild(); }
    if (k === "r" && !e.repeat && placing) placeR = (placeR + 1) % 4;
    if (k === "j" && !e.repeat && !placing) openDiary();
    keys[k] = true;
    if (e.key.startsWith("Arrow") || k === " ") e.preventDefault();
  });
  window.addEventListener("keyup", (e) => { keys[e.key.length === 1 ? e.key.toLowerCase() : e.key] = false; });
  window.addEventListener("blur", () => { keysUp(); if (state === "play") togglePause(); });
  function toggleLock() {
    if (touchMode) return;
    if (document.pointerLockElement) { document.exitPointerLock(); return; }
    try { const r = canvas.requestPointerLock(); if (r && r.catch) r.catch(() => {}); } catch { /* not available */ }
  }
  document.addEventListener("pointerlockchange", () => {
    const was = cam.lock; cam.lock = document.pointerLockElement === canvas;
    if (cam.lock) { cam.pitch = 0.2; sayOnce("lock", "Visuale bloccata: il mouse gira la telecamera. C o Esc per liberarlo."); }
    if (was && !cam.lock && state === "play" && !lockQuiet) togglePause();
    lockQuiet = false;
  });
  let lockQuiet = false;
  window.addEventListener("pointermove", (e) => {
    if (e.pointerType !== "mouse") return;
    if (cam.lock) { cam.yaw -= e.movementX * 0.0032; cam.pitch = clamp(cam.pitch + e.movementY * 0.0025, -0.25, 0.75); return; }
    const r = stage.getBoundingClientRect();
    mouseNX = clamp(((e.clientX - r.left) / r.width) * 2 - 1, -1, 1); mouseNY = clamp(1 - ((e.clientY - r.top) / r.height) * 2, -1, 1);
    mouseIn = e.clientX >= r.left && e.clientX <= r.right && e.clientY >= r.top && e.clientY <= r.bottom;
  });
  canvas.addEventListener("pointerdown", (e) => { if (e.pointerType !== "mouse") return; e.preventDefault(); if (e.button === 0) { mouseDown = true; audioOn(); } else if (e.button === 1 || e.button === 2) orbitStart(e); });
  window.addEventListener("pointerup", (e) => { if (e.pointerType === "mouse" && e.button === 0) mouseDown = false; orbitEnd(e); });
  window.addEventListener("pointercancel", orbitEnd);
  // free orbit around the astronaut (mouse: right or middle button; touch: a finger away from the sticks and buttons)
  function orbitStart(e) {
    if (state !== "play" || cam.lock || ORB.id !== null) return;
    ORB.id = e.pointerId; ORB.x = e.clientX; ORB.y = e.clientY; ORB.t = performance.now(); ORB.v = 0; ORB.userT = clock;
    try { canvas.setPointerCapture(e.pointerId); } catch { /* ignore */ }
  }
  function orbitMove(e) {
    if (e.pointerId !== ORB.id) return;
    const r = stage.getBoundingClientRect(), sc = 1 / Math.max(240, Math.min(r.width, r.height));
    const dx = e.clientX - ORB.x, dy = e.clientY - ORB.y, now = performance.now(), dts = Math.max(0.008, (now - ORB.t) / 1000);
    ORB.x = e.clientX; ORB.y = e.clientY; ORB.t = now; ORB.userT = clock;
    const dyaw = -dx * sc * 2.8; cam.yaw += dyaw;
    cam.pitch = clamp(cam.pitch + dy * sc * 1.8, -0.15, 0.75);
    ORB.v = damp(ORB.v, clamp(dyaw / dts, -5, 5), 18, dts);
  }
  function orbitEnd(e) { if (e.pointerId !== ORB.id) return; ORB.id = null; ORB.userT = clock; if (performance.now() - ORB.t > 90) ORB.v = 0; }
  canvas.addEventListener("pointermove", orbitMove);
  canvas.addEventListener("pointerdown", (e) => { if (e.pointerType === "touch") orbitStart(e); });
  canvas.addEventListener("wheel", (e) => { if (state !== "play") return; e.preventDefault(); ORB.zoom = clamp(ORB.zoom * Math.exp(e.deltaY * 0.0012), 0.7, 1.4); }, { passive: false });
  canvas.addEventListener("contextmenu", (e) => e.preventDefault());
  document.addEventListener("mouseleave", () => { mouseIn = false; });
  // the first real touch switches to touch play (sticks, pause button, touch hints)
  window.addEventListener("pointerdown", (e) => { if (e.pointerType === "touch" && !touchMode) { touchMode = true; syncControls(); if (menu) menu(); } else if (e.pointerType === "mouse" && touchMode && state !== "play") { touchMode = false; syncControls(); if (menu) menu(); } }, true);
  // sticks
  const STK = {};
  for (const el of touchEl.querySelectorAll(".stick, .astick")) {
    const which = el.dataset.stick, knob = el.querySelector(".knob"), s = (STK[which] = { id: null, x: 0, y: 0, cx: 0, cy: 0, r: 50, el, knob });
    const set = (e) => { let dx = e.clientX - s.cx, dy = e.clientY - s.cy; const l = Math.hypot(dx, dy); if (l > s.r) { dx *= s.r / l; dy *= s.r / l; } s.x = dx / s.r; s.y = dy / s.r; knob.style.transform = `translate(${dx}px, ${dy}px)`; };
    el.addEventListener("pointerdown", (e) => { e.preventDefault(); if (s.id !== null) return; const r = el.getBoundingClientRect(); s.cx = r.left + r.width / 2; s.cy = r.top + r.height / 2; s.r = r.width * 0.4; s.id = e.pointerId; try { el.setPointerCapture(e.pointerId); } catch { /* ignore */ } set(e); });
    el.addEventListener("pointermove", (e) => { if (e.pointerId === s.id) set(e); });
    const end = (e) => { if (e.pointerId !== s.id) return; s.id = null; s.x = 0; s.y = 0; knob.style.transform = ""; };
    el.addEventListener("pointerup", end); el.addEventListener("pointercancel", end);
  }
  function resetSticks() { for (const k in STK) { const s = STK[k]; s.id = null; s.x = 0; s.y = 0; s.knob.style.transform = ""; } btnGren = false; btnNos = false; }
  let btnGren = false, btnNos = false;
  for (const el of touchEl.querySelectorAll("[data-btn]")) {
    const b = el.dataset.btn;
    el.addEventListener("pointerdown", (e) => { e.preventDefault(); audioOn(); el.classList.add("on"); if (b === "dodge") IN.dodge = true; else if (b === "nos") btnNos = true; else if (b === "act") { if (placing) placeReq = true; else IN.act = true; } else if (b === "gren") { if (placing) cancelPlace(); else btnGren = true; } else if (b === "mine") { if (placing) placeR = (placeR + 1) % 4; else toggleMining(); } else if (b === "build") { if (placing) cancelPlace(); else openBuild(); } });
    const up2 = () => { el.classList.remove("on"); if (b === "gren") btnGren = false; if (b === "nos") btnNos = false; };
    el.addEventListener("pointerup", up2); el.addEventListener("pointercancel", up2); el.addEventListener("pointerleave", up2);
  }
  let BOT = null;
  function readInput() {
    if (BOT) { BOT(IN); return; }
    const kx = (keys.d || keys.ArrowRight ? 1 : 0) - (keys.a || keys.ArrowLeft ? 1 : 0), kz = (keys.w || keys.ArrowUp ? 1 : 0) - (keys.s || keys.ArrowDown ? 1 : 0);
    const mv = STK.move, am = STK.aim;
    IN.boost = !!(keys[" "] || keys.Shift || btnNos); // the rover's NOS, held
    if (mv && mv.id !== null) { IN.mx = mv.x; IN.mz = -mv.y; } else { IN.mx = kx; IN.mz = kz; }
    if (touchMode) {
      const l = am ? Math.hypot(am.x, am.y) : 0;
      IN.aimOn = am && am.id !== null && l > 0.22; IN.aimX = IN.aimOn ? am.x / l : 0; IN.aimY = IN.aimOn ? am.y / l : 0; IN.fire = IN.aimOn;
    } else { IN.aimOn = true; IN.fire = mouseDown; }
    IN.gren = !!keys.q || btnGren;
  }

