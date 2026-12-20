  // ---------- the animals of the open planet: harmless, they live their life ----------
  let ANI = [];
  const G_HIPS = [[0.3, 1.15, 0.55], [0.3, 1.15, -0.55], [-0.3, 1.15, 0.55], [-0.3, 1.15, -0.55]];
  const J_TENT = [0.785, 2.356, 3.927, 5.498].map((a) => [Math.cos(a) * 0.3, -0.05, Math.sin(a) * 0.3]);
  function startAnimals() {
    ANI = []; EV.k = null; EV.herd = []; EV.meteors = []; EOBJ.on = false; if (!Z.open) return;
    for (const [hx, hz, n] of Z.herds || []) for (let i = 0; i < n; i++) {
      const a = fr(0, TAU), r = fr(1, 5), x = hx + Math.cos(a) * r, z = hz + Math.sin(a) * r;
      ANI.push({ k: "g", x, z, y: heightAt(x, z), yaw: fr(0, TAU), hx, hz, st: "graze", t: fr(2, 8), tx: x, tz: z, spd: 0, anim: fr(0, 5), s: fr(0.85, 1.1) });
    }
    for (const [hx, hz, n] of Z.jellies || []) for (let i = 0; i < n; i++) {
      const x = hx + fr(-5, 5), z = hz + fr(-5, 5);
      ANI.push({ k: "j", x, z, y: heightAt(x, z) + 5, yaw: fr(0, TAU), hx, hz, h: fr(3.5, 6.5), anim: fr(0, 5), ph: fr(0, TAU), s: fr(0.8, 1.25) });
    }
  }
  function updateAnimals(dt) {
    if (!Z.open) return;
    for (const a of ANI) {
      const dp = Math.hypot(a.x - P.x, a.z - P.z); a.far = dp > 110; if (a.far) continue;
      if (a.k === "j") {
        a.anim += dt; const w = clock * 0.08 + a.ph;
        a.x += (Math.sin(w) * 0.5 + WIND[0] * 0.3 + (a.hx - a.x) * 0.02) * dt; a.z += (Math.cos(w * 1.3) * 0.5 + WIND[1] * 0.3 + (a.hz - a.z) * 0.02) * dt;
        a.yaw += dt * 0.15; a.y = damp(a.y, heightAt(a.x, a.z) + a.h + Math.sin(clock * 0.5 + a.ph) * 0.4, 1, dt);
        if (dp < 30) sayOnce("jelly", "Lanterne del cielo! Galleggiano sopra la giungla e i ghiacciai, innocue. Di notte fanno luce.");
        if (OWDAY < 0.5 && dp < 30) light(a.x, a.y, a.z, 6, 1.0, 0.5, 0.9);
        continue;
      }
      // grazers: graze, look around, wander near home; they run away from you and from the swarm
      if (dp < 22) sayOnce("grazer", "Quelli sono brucatori: innocui, pascolano in branco. Se arrivi di corsa scappano.");
      let fx = 0, fz = 0, scare = false;
      if (dp < (P.spd > 5 ? 9 : 4.5) && !P.dead) { fx = a.x - P.x; fz = a.z - P.z; scare = true; }
      for (const e of EN) if (e.on && !e.dead && e.type !== "nest" && Math.abs(e.x - a.x) < 10 && Math.abs(e.z - a.z) < 10) { fx += a.x - e.x; fz += a.z - e.z; scare = true; }
      if (scare) { const l = Math.hypot(fx, fz) || 1; a.st = "flee"; a.t = fr(2.5, 4); a.tx = a.x + fx / l * 18; a.tz = a.z + fz / l * 18; }
      a.t -= dt;
      if (a.t <= 0) {
        if (a.st === "flee" || a.st === "walk") { a.st = Math.random() < 0.6 ? "graze" : "idle"; a.t = fr(4, 9); }
        else if (a.st === "graze") { a.st = Math.random() < 0.5 ? "idle" : "walk"; a.t = fr(3, 6); }
        else { a.st = "walk"; a.t = fr(4, 8); }
        if (a.st === "walk") { const q = fr(0, TAU), r = a.pen ? fr(0.5, 4) : fr(2, 12); a.tx = a.hx + Math.cos(q) * r; a.tz = a.hz + Math.sin(q) * r; }
      }
      const want = a.st === "flee" ? 6.5 : a.st === "walk" ? 1.5 : 0;
      a.spd = damp(a.spd, want, a.st === "flee" ? 4 : 2, dt);
      const dx = a.tx - a.x, dz = a.tz - a.z, d = Math.hypot(dx, dz);
      if (d < 0.8 && a.st === "walk") { a.st = "idle"; a.t = fr(2, 5); }
      if (a.spd > 0.05) {
        if (d > 0.3) a.yaw += angDiff(a.yaw, Math.atan2(dx, dz)) * Math.min(1, dt * (a.st === "flee" ? 5 : 2));
        const nx = a.x + Math.sin(a.yaw) * a.spd * dt, nz = a.z + Math.cos(a.yaw) * a.spd * dt;
        if (walkAt(nx, nz) > 1.2 && Math.abs(nx) < HALF - 8 && Math.abs(nz) < HALF - 8 && freeAt(nx, nz, 0.7)) { a.x = nx; a.z = nz; }
        else { a.yaw += 1.6; a.tx = a.x + Math.sin(a.yaw) * 8; a.tz = a.z + Math.cos(a.yaw) * 8; }
      }
      a.y = heightAt(a.x, a.z);
      a.anim += dt * (a.spd > 3.5 ? a.spd / 6.5 : a.spd > 0.3 ? a.spd / 1.5 : 1);
      a.clip = a.spd > 3.5 ? "run" : a.spd > 0.3 ? "walk" : a.st === "graze" ? "graze" : "idle";
    }
  }
  function drawAnimals() {
    if (!Z.open || !RG.grazer || !AN.grazer) return;
    const glow = OWDAY < 0.5 ? 0.5 : 0;
    for (const a of ANI) {
      if (a.far) continue;
      const dc = Math.hypot(a.x - cam.x, a.z - cam.z); if (dc > 95 || (SHP && dc > 45)) continue;
      if (a.k === "g") {
        const A = AN.grazer, po = animCreature(a, A, a.clip || "graze", a.anim, animDt), v = (n) => av(A, po, n);
        const root = mAt(0, a.x, a.y, a.z, a.yaw); mS(root, a.s, a.s, a.s);
        const body = mFrom(1, 0); mT(body, 0, 1.25 + v("body.ty"), 0); mRX(body, v("body.rx")); mRZ(body, v("body.rz")); bone(0, body);
        const nk = mFrom(2, 1); mT(nk, 0, 0.25, 0.75); mRY(nk, v("neck.ry")); mRX(nk, v("neck.rx")); bone(1, nk);
        const tl = mFrom(2, 1); mT(tl, 0, 0.1, -0.8); mRY(tl, v("tail.ry")); mRX(tl, v("tail.rx")); bone(2, tl);
        for (let i = 0; i < 4; i++) {
          const h = G_HIPS[i], th = mFrom(3, 0); mT(th, h[0], h[1], h[2]); mRX(th, v("thigh" + i + ".rx")); bone(3 + i, th);
          const sh = mFrom(4, 3); mT(sh, 0, -0.55, 0); mRX(sh, v("shin" + i + ".rx")); bone(7 + i, sh);
        }
        if (a.car) drawRig(RG.grazer, 1.15, 1.0, 0.72, glow * 0.6 + 0.05); else drawRig(RG.grazer, 1, 1, 1, glow * 0.6); // the caravan: golden migrants
      } else {
        const A = AN.jelly, po = animCreature(a, A, "swim", a.anim, animDt), v = (n) => av(A, po, n);
        const root = mAt(0, a.x, a.y, a.z, a.yaw); mS(root, a.s, a.s, a.s);
        const pu = 1 + 0.07 * Math.sin((a.anim / 2) * TAU + 1.2);
        const bl = mFrom(1, 0); mT(bl, 0, v("bell.ty"), 0); mRX(bl, v("bell.rx")); mRZ(bl, v("bell.rz")); mS(bl, pu, 1 / pu, pu); bone(0, bl);
        for (let i = 0; i < 4; i++) { const q = J_TENT[i], tm = mFrom(2, 1); mT(tm, q[0], q[1], q[2]); mRX(tm, v("t" + i + ".rx")); mRZ(tm, v("t" + i + ".rz")); bone(1 + i, tm); }
        drawRig(RG.jelly, 1, 1, 1, 0.2 + glow, 0.4);
      }
    }
  }
