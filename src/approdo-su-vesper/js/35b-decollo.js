  // =====================================================================
  // 16b. The take-off: when the last boss of a planet falls, the repaired ship lifts off in 3D
  // =====================================================================
  // the ship of the last zone of each planet is drawn on its own (not baked into the ground) so that it can fly;
  // on Vesper it carries the four recovered pieces. The scene, in seconds: fade to black and cut to the ship,
  // the engines start, the ship rises on its jets, then it noses up and shoots into the sky; a white flash and
  // the farewell card. A key, a click or a tap skips it.
  const LIFT = { on: false, t: 0, x: 0, y: 0, z: 0, yaw: 0, pitch: 0, roll: 0, v: 0, gy: 0, ang: 0, cx: 0, cy: 0, cz: 0, tx: 0, ty: 0, tz: 0, said: 0 };
  const LT = { cut: 0.6, lit: 1.3, rise: 3.4, climb: 6.2, white: 8.8, end: 9.8 };
  const LIFT_UP = 1.3; // the whole ship stands this high on its legs
  const _lm = m4(), _lp = [0, 0, 0], _le = [0, 0, 0];
  // the ship that can fly away: the intact one in the last zone of a planet
  function liftShip() { return !Z.open && Z.ship && !Z.ship[3] && (Z.boss || Z.last) ? Z.ship : null; }
  // where the ship is now (standing still until the take-off)
  function liftPose(m) {
    const s = Z.ship; let x = s[0], z = s[1], y = heightAt(x, z) + LIFT_UP, yaw = s[2], pitch = 0, roll = 0;
    if (LIFT.on && LIFT.t > LT.cut) { x = LIFT.x; y = LIFT.y; z = LIFT.z; pitch = LIFT.pitch; roll = LIFT.roll; }
    mIdent(m); mT(m, x, y, z); mRY(m, yaw); mRX(m, -pitch); mRZ(m, roll);
    return m;
  }
  // a point of the ship (in its own frame) in the world
  function liftPoint(m, x, y, z, o) { o[0] = m[0] * x + m[4] * y + m[8] * z + m[12]; o[1] = m[1] * x + m[5] * y + m[9] * z + m[13]; o[2] = m[2] * x + m[6] * y + m[10] * z + m[14]; return o; }
  function liftStart() {
    const s = liftShip(); if (!s || LIFT.on) return;
    Object.assign(LIFT, { on: true, t: 0, x: s[0], z: s[1], gy: heightAt(s[0], s[1]), yaw: s[2], pitch: 0, roll: 0, v: 0, said: 0 });
    LIFT.y = LIFT.gy + LIFT_UP;
    keysUp(); if (document.pointerLockElement) document.exitPointerLock();
    syncControls();
  }
  function liftEye(a, o) {
    const s = Z.ship, gy = heightAt(s[0], s[1]), D = portrait ? 17 : 12.5, x = s[0] + Math.sin(a) * D, z = s[1] + Math.cos(a) * D;
    o[0] = x; o[1] = Math.max(gy, heightAt(x, z)) + 2.6; o[2] = z; return o;
  }
  function liftClear(a) {
    const s = Z.ship, e = liftEye(a, [0, 0, 0]), ty = heightAt(s[0], s[1]) + 1.5;
    if (Math.abs(e[0]) > HALF - 3 || Math.abs(e[2]) > HALF - 3) return false;
    for (let i = 0; i <= 12; i++) { const k = i / 12, x = e[0] + (s[0] - e[0]) * k * 0.8, z = e[2] + (s[1] - e[2]) * k * 0.8, y = e[1] + (ty - e[1]) * k * 0.8; if (camBlocked(x, y, z) || camBlocked(x, y + 2, z)) return false; }
    return true;
  }
  function liftSkip() { if (LIFT.on && LIFT.t > LT.lit && LIFT.t < LT.white) LIFT.t = LT.white; }
  function updateLift(dt) {
    const L = LIFT, t0 = L.t; L.t += dt; const t = L.t;
    if (t0 < LT.cut && t >= LT.cut) {
      // the cut: the astronaut is aboard, what was left of the fight goes away
      for (const e of EN) e.on = false;
      for (const q of ES) q.on = false;
      if (Z.boss) resetArena(); // the crystal pillars of the Mother's arena sink back
      // the camera stands on the side of the ship that looks into the arena, a little in front of it,
      // or as near to there as it can see the whole ship without rocks in the way
      const s = Z.ship, a0 = Math.atan2(-s[0], -s[1]) + 0.55; L.ang = a0;
      for (let k = 0; k < 16; k++) {
        const a = a0 + (k % 2 ? 1 : -1) * Math.ceil(k / 2) * 0.3;
        if (liftClear(a)) { L.ang = a; break; }
      }
    }
    if (t0 < LT.lit && t >= LT.lit) SND.lift();
    if (t0 < LT.climb && t >= LT.climb) SND.launch();
    if (t > LT.rise && t < LT.climb) {
      // straight up on the jets, rocking a little
      const u = (t - LT.rise) / (LT.climb - LT.rise);
      L.y = L.gy + LIFT_UP + smooth(0, 1, u) * 7; L.roll = Math.sin(t * 2.3) * 0.05 * (1 - u);
    } else if (t >= LT.climb) {
      // nose up and away, faster and faster
      const u = t - LT.climb; L.pitch = smooth(0, 1.6, u) * 1.05; L.roll = 0; L.v += dt * (6 + u * 26);
      const cp = Math.cos(L.pitch);
      L.x += Math.sin(L.yaw) * cp * L.v * dt; L.z += Math.cos(L.yaw) * cp * L.v * dt; L.y += Math.sin(L.pitch) * L.v * dt + dt * 3;
    }
    // jets: dust on the ground while it is low, then the long trail
    if (t > LT.lit && t < LT.white + 0.5) {
      const m = liftPose(_lm), k = smooth(LT.lit, LT.rise, t);
      for (const sx of [-1, 1]) {
        liftPoint(m, sx, 0, -3.9, _lp);
        const n = t < LT.climb ? 2 : 4;
        for (let i = 0; i < n; i++) {
          const bx = m[8], by = m[9], bz = m[10]; // the ship's forward axis: the flame goes the other way
          const sp = t < LT.climb ? 3 + k * 4 : 10;
          emit(_lp[0] + fr(-0.2, 0.2), _lp[1] + fr(-0.2, 0.2), _lp[2] + fr(-0.2, 0.2), -bx * sp + fr(-1, 1), -by * sp - (t < LT.climb ? 4 * k : 0) + fr(-1, 1), -bz * sp + fr(-1, 1), fr(0.3, 0.6), fr(0.5, 0.9) * (0.5 + k * 0.5), 1, 0.65, 0.3, 1, 1, 0);
          if (t > LT.climb) emit(_lp[0], _lp[1], _lp[2], fr(-0.6, 0.6), fr(-0.3, 0.6), fr(-0.6, 0.6), fr(1.4, 2.4), fr(1.2, 2), 0.75, 0.72, 0.7, 0.55, 0, -0.2);
        }
      }
      // dust blown away from under the ship, while it is near the ground
      const h = L.y - L.gy - LIFT_UP, dc = PAL.dust || [0.8, 0.7, 0.6];
      if (h < 6 && Math.random() < k) for (let i = 0; i < 3; i++) {
        const a = fr(0, TAU), r = fr(1, 3);
        emit(L.x + Math.cos(a) * r, L.gy + 0.3, L.z + Math.sin(a) * r, Math.cos(a) * fr(4, 9), fr(0.3, 1.5), Math.sin(a) * fr(4, 9), fr(0.8, 1.6), fr(0.9, 1.6), dc[0] * 0.8, dc[1] * 0.8, dc[2] * 0.8, 0.5, 0, 0.5);
      }
      // the light of the jets on the ground and on the ship
      for (const sx of [-1, 1]) { liftPoint(m, sx, 0, -4.4, _lp); light(_lp[0], _lp[1], _lp[2], 9 + k * 6, 1.6 * k, 0.9 * k, 0.4 * k); }
      if (t < LT.climb + 1) shake = Math.max(shake, 0.15 + k * 0.25);
    }
    if (t > LT.end) { L.on = false; finishAdventure(); return; }
    liftCam(dt);
  }
  // the camera of the scene: low beside the ship, turning slowly, then looking up after it
  function liftCam(dt) {
    const L = LIFT;
    L.ang += dt * 0.05;
    const e = liftEye(L.ang, _le), x = e[0], z = e[2], y = e[1] + smooth(LT.climb, LT.white, L.t) * 3;
    const tx = L.x, ty = L.y + 0.5, tz = L.z;
    if (L.t < LT.cut + 0.05 || !L.cx) { L.cx = x; L.cy = y; L.cz = z; L.tx = tx; L.ty = ty; L.tz = tz; }
    else { const k = 1 - Math.exp(-6 * dt); L.cx += (x - L.cx) * k; L.cy += (y - L.cy) * k; L.cz += (z - L.cz) * k; const k2 = 1 - Math.exp(-5 * dt); L.tx += (tx - L.tx) * k2; L.ty += (ty - L.ty) * k2; L.tz += (tz - L.tz) * k2; }
    let sx = 0, sy = 0;
    if (shake > 0) { shake = Math.max(0, shake - dt * 1.6); if (!window.SalaCalma) { sx = fr(-1, 1) * shake * 0.2; sy = fr(-1, 1) * shake * 0.2; } }
    if (L.t < LT.cut) return; // until the cut the view stays on the astronaut
    cam.x = L.cx; cam.y = L.cy; cam.z = L.cz; cam.tx = L.tx; cam.ty = L.ty; cam.tz = L.tz;
    mLookAt(VM, cam.x + sx, cam.y + sy, cam.z, cam.tx, cam.ty, cam.tz);
    mPersp(PMx, portrait ? 1.22 : 0.96, W / H, 0.1, 600);
    mMul(VP, PMx, VM); mInvert(IVP, VP);
  }
  // the ship itself, every frame (with its jets and, on Vesper, the four pieces fixed in their places)
  function drawLiftShip(t) {
    if (!liftShip() || !ME.ship) return;
    const m = liftPose(_lm); draw(ME.ship, m);
    if (Z.boss) for (let q = 0; q < 4; q++) {
      const L = SHIP_MOUNT[q], m2 = mIdent(PM2); m2.set(m); mT(m2, L[0], L[1] - 0.15, L[2]); mS(m2, L[3] * 0.8, L[3] * 0.8, L[3] * 0.8);
      draw(ME['piece' + q], m2, 1, 1, 1, 1, 0.15 + Math.sin(t * 2 + q) * 0.08);
    }
    if (!LIFT.on || LIFT.t < LT.lit) return;
    const k = smooth(LT.lit, LT.rise, LIFT.t) * (LIFT.t > LT.climb ? 1.5 : 1);
    for (const sx of [-1, 1]) {
      const m2 = mIdent(PM2); m2.set(m); mT(m2, sx, 0, -3.75 - 0.9 * k); mS(m2, 0.55, 0.55, 0.9 + k * 1.6 + Math.random() * 0.3);
      draw(ME.orb, m2, 1, 0.6 + Math.random() * 0.1, 0.3, 1, 1.5, 0, 2);
    }
  }
  // the words of ORA during the scene, by planet
  const LIFT_SAY = {
    vesper: ["Stabilizzatore, cella, antenna e nucleo di rotta: tutti al loro posto.", "Motori accesi. Reggiti forte!", "Si vola! Addio, Vesper."],
    other: ["Ci siamo tutti? Bene.", "Motori accesi. Reggiti forte!", "Si vola!"],
  };
  // over the scene: black bands, ORA's line, the fades and how to skip
  function liftHud() {
    const L = LIFT, t = L.t, bar = Math.round(H * 0.11) * smooth(LT.cut, LT.lit, t);
    hc.fillStyle = "#000"; hc.fillRect(0, 0, W, bar); hc.fillRect(0, H - bar, W, bar);
    const lines = LIFT_SAY[ZI === 4 ? "vesper" : "other"], i = t < LT.rise ? 0 : t < LT.climb ? 1 : 2;
    if (t > LT.lit && t < LT.white) {
      const a = clamp(Math.min(t - LT.lit, LT.white - t) * 2, 0, 1); hc.globalAlpha = a; hc.textAlign = "center";
      hc.font = `700 ${portrait ? 13 : 14}px system-ui, sans-serif`;
      wrapLines("ORA: «" + lines[i] + "»", W - 40).forEach((s, j, all) => textS(s, W / 2, H - bar * 0.5 - (all.length - 1 - j) * 17, "#bff4ff"));
      hc.font = "600 11px system-ui, sans-serif"; hc.globalAlpha = a * 0.7;
      textS(touchMode ? "Tocca per saltare" : "Un tasto o un clic per saltare", W / 2, bar * 0.5, "#ffffff");
      hc.globalAlpha = 1;
    }
    // to black and back at the cut, to white at the end
    const blk = t < LT.cut ? t / LT.cut : 1 - (t - LT.cut) / (LT.lit - LT.cut);
    if (blk > 0) { hc.fillStyle = `rgba(0,0,0,${clamp(blk, 0, 1)})`; hc.fillRect(0, 0, W, H); }
    const wh = clamp((t - LT.white) / (LT.end - LT.white - 0.2), 0, 1);
    if (wh > 0) { hc.fillStyle = `rgba(255,240,220,${wh})`; hc.fillRect(0, 0, W, H); }
  }
  function wrapLines(s, maxW) {
    const out = []; let cur = "";
    for (const w of s.split(" ")) { const tr = cur ? cur + " " + w : w; if (hc.measureText(tr).width > maxW && cur) { out.push(cur); cur = w; } else cur = tr; }
    if (cur) out.push(cur); return out;
  }
  stage.addEventListener("pointerdown", (e) => { if (LIFT.on && state === "play" && e.target !== pauseBtn) liftSkip(); });
