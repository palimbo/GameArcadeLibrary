  // ---------- the astronaut ----------
  const TA = new Float32Array(64);
  let animDt = 0, animClock = 0;
  // the astronaut's pose from the Blender clips: locomotion by speed, then the one-shot moves on top
  function astroPose(p) {
    const a = AN.astro, po = a.po, C = a.clips;
    animSample(a, "idle", clock, po);
    const walkW = smooth(0.4, 3.2, p.spd), runW = smooth(4.4, 6.4, p.spd);
    if (walkW > 0) {
      const u = p.walk / TAU + 0.25; // the walk phase also drives the footsteps: contact at a quarter of the cycle
      animSample(a, "walk", u * C.walk.dur, po, walkW);
      animSample(a, "run", u * C.run.dur, po, runW);
    }
    if (p.airW > 0.01) {
      if (p.airT < C.jump.dur) animSample(a, "jump", p.airT, TA); else animSample(a, "air", p.airT - C.jump.dur, TA);
      for (let k = 0; k < a.n; k++) po[k] += (TA[k] - po[k]) * p.airW;
    }
    const one = (c, t, w) => { const d = C[c].dur; animSample(a, c, t, po, w * smooth(0, 0.05, t) * (1 - smooth(d - 0.1, d + 0.04, t))); };
    if (p.landT < C.land.dur + 0.05 && p.grounded) one("land", p.landT, 1 - walkW * 0.5);
    if (p.dodgeA < C.dodge.dur + 0.05) one("dodge", p.dodgeA, 1);
    if (p.hurtT > 0 && !p.dead) one("hurt", 0.35 - p.hurtT, 0.85);
    if (p.dead) animSample(a, "death", p.deadT, po, smooth(0, 0.08, p.deadT));
    return po;
  }
  function drawAstro() {
    if (ROV.on && !P.dead) return; // inside the rover's cab
    if (LIFT.on && LIFT.t > LT.cut) return; // aboard the ship that takes off
    const p = P, t = clock;
    const blink = p.inv > 0 && !p.dead && p.dodgeT <= 0 && Math.floor(t * 20) % 2 === 0;
    if (blink && p.inv < 1.6 && p.inv > 0.5) return;
    const hurt = p.hurtT > 0 ? p.hurtT / 0.35 : 0, hr = 1 + hurt * 0.8, hg = 1 - hurt * 0.4, hb = 1 - hurt * 0.4;
    const aiming = (touchMode ? AIM.on : true) && !p.dead;
    const aimK = aiming ? (clock - p.lastFire < 1.2 || touchMode ? 1 : 0.75) : 0;
    let aimPitch = 0;
    if (AIM.on) { const hd = Math.hypot(AIM.x - p.x, AIM.z - p.z) || 1; aimPitch = clamp(Math.atan2(AIM.y - (p.y + 1.3), hd), -0.5, 0.5); }
    if (!SHP) p.aimP = damp(p.aimP, aimPitch, 10, 1 / 60);
    const A = AN.astro, po = astroPose(p), v = (n) => av(A, po, n);
    const root = mAt(0, p.x, p.y, p.z, p.yaw); mT(root, 0, v("root.ty"), 0); mRX(root, v("root.rx"));
    const hips = mFrom(1, 0); mT(hips, 0, 0.98 + v("hips.ty"), 0); mRY(hips, v("hips.ry")); mRX(hips, v("hips.rx") - p.recoil * 0.05); mRZ(hips, v("hips.rz"));
    bone(0, hips);
    for (let s = -1; s <= 1; s += 2) {
      const sd = s < 0 ? "L" : "R";
      const th = mFrom(2, 1); mT(th, s * 0.14, -0.04, 0); mRX(th, v("thigh" + sd + ".rx")); mRZ(th, v("thigh" + sd + ".rz")); bone(s < 0 ? 1 : 3, th);
      const sh = mFrom(3, 2); mT(sh, 0, -0.42, 0); mRX(sh, v("shin" + sd + ".rx")); bone(s < 0 ? 2 : 4, sh);
    }
    const tor = mFrom(2, 1); mT(tor, 0, 0.1, 0); mRY(tor, v("torso.ry") * (1 - aimK * 0.8)); mRX(tor, v("torso.rx") * (1 - aimK * 0.5) - p.aimP * 0.45 - p.recoil * 0.04); mRZ(tor, v("torso.rz"));
    bone(5, tor);
    const pk = mFrom(3, 2); mT(pk, 0, 0.06, -0.29); mRX(pk, v("pack.rx")); bone(6, pk);
    const hd = mFrom(4, 2); mT(hd, 0, 0.6, 0.02); mRY(hd, v("head.ry") * (1 - aimK)); mRX(hd, v("head.rx") - p.aimP * 0.4);
    bone(7, hd); drawRigid(RG.visor, hd, 1, 1, 1, 0, 1); drawRigid(RG.lamp, hd, 1, 1, 1, torchOn ? 1.5 : 0);
    // torch position and direction for the shader
    const m = MS[4]; TP[0] = m[0] * 0.22 + m[4] * 0.33 + m[8] * 0.2 + m[12]; TP[1] = m[1] * 0.22 + m[5] * 0.33 + m[9] * 0.2 + m[13]; TP[2] = m[2] * 0.22 + m[6] * 0.33 + m[10] * 0.2 + m[14];
    const yaw = AIM.on ? AIM.yaw : p.yaw; TD[0] = Math.sin(yaw) * 0.97; TD[1] = -0.24 + p.aimP * 0.5; TD[2] = Math.cos(yaw) * 0.97; const tl = Math.hypot(TD[0], TD[1], TD[2]); TD[0] /= tl; TD[1] /= tl; TD[2] /= tl;
    // arms: the clips swing them; when aiming the right one holds the blaster and the left one steadies it
    const rec = p.recoil * 0.28;
    for (let s = -1; s <= 1; s += 2) {
      const sd = s < 0 ? "L" : "R";
      const ua = mFrom(5, 2); mT(ua, s * 0.37, 0.52, 0);
      if (s < 0) { mRX(ua, lerp(v("upperL.rx"), -(1.4 - rec) - p.aimP, aimK)); mRZ(ua, lerp(v("upperL.rz"), 0.08, aimK)); }
      else { mRX(ua, lerp(v("upperR.rx"), -(1.15 - rec) - p.aimP, aimK)); mRZ(ua, lerp(v("upperR.rz"), -0.6, aimK)); }
      bone(s < 0 ? 8 : 10, ua);
      const fa = mFrom(6, 5); mT(fa, 0, -0.34, 0); mRX(fa, lerp(v("fore" + sd + ".rx"), s < 0 ? -0.2 : -0.65, aimK)); if (s > 0) mRZ(fa, -0.35 * aimK);
      bone(s < 0 ? 9 : 11, fa);
      if (s < 0) {
        const gn = mFrom(7, 6); mT(gn, 0, -0.38, 0.02); mRX(gn, Math.PI / 2); mRY(gn, 0); mRZ(gn, 0.12 * aimK);
        const heatGlow = p.heat * 1.6 + (p.over ? Math.sin(t * 30) * 0.5 + 0.5 : 0);
        drawRigid(RG.gun, gn, 1 + p.heat * 0.8, 1 - p.heat * 0.3, 1 - p.heat * 0.6, heatGlow);
      }
    }
    const st = suitOf().t; drawRig(RG.astro, hr * st[0], hg * st[1], hb * st[2]);
  }
