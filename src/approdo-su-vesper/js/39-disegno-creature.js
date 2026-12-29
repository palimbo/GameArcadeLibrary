  // ---------- creatures ----------
  // six legs on the root (matrix 0): f(i, side) gives the hip position and the scale; the angles come from the pose
  function legs(A, po, b0, f, die = 0) {
    for (let i = 0; i < 6; i++) {
      const s = i < 3 ? 1 : -1, q = f(i, s), lg = mFrom(3, 0); mT(lg, q[0], q[1], q[2]); mS(lg, q[3], q[4], q[5]);
      mRY(lg, av(A, po, "leg" + i + ".ry")); mRZ(lg, av(A, po, "leg" + i + ".rz") + die); bone(b0 + i, lg);
    }
  }
  function drawEnemies() {
    for (const e of EN) {
      if (!e.on) continue;
      const fl = e.hit > 0 ? 1.4 : 0, tl = Math.max(0, e.tele), die = e.dead ? smooth(0, 0.7, e.dt) : 0, rise = e.st === "rise" ? 1 - e.rise : 0;
      const sc = (1 - die * 0.6) * (e.big || 1), y = e.y - rise * 1.6 - die * 0.4; // e.big: a champion of the arena
      const r = 1 + fl, g = 1 + fl, b = 1 + fl;
      // the gaits and the attacks are clips made in Blender (see loadAnims); squash, wind-up and death stay by hand
      const A = AN[e.type];
      if (e.type === "crab") {
        // the sciamino's skeleton and clips, a crab's body: the claws are on the head, so the lunge snaps them forward
        const As = AN.swarm, lunge = e.st === "lunge", po = animCreature(e, As, lunge ? "lunge" : "walk", lunge ? e.t * 1.6 : e.anim * (e.st === "tele" ? 0.6 : 1.3), animDt), v = (n) => av(As, po, n);
        const root = mAt(0, e.x, y, e.z, e.yaw); mS(root, sc * 1.3, sc * 1.3 * (1 - tl * 0.12), sc * 1.3); mRX(root, v("root.rx")); mRZ(root, v("root.rz"));
        const body = mFrom(1, 0); mT(body, 0, 0.45 + v("body.ty"), 0); mRX(body, v("body.rx")); mRZ(body, v("body.rz")); bone(0, body);
        const hd = mFrom(2, 1); mT(hd, 0, 0.05, 0.5); mRY(hd, v("head.ry") * 0.5); mRX(hd, v("head.rx") - tl * 0.4); bone(1, hd);
        legs(As, po, 2, (i, s2) => [s2 * 0.25, 0.45, ((i % 3) - 1) * 0.28, s2, 1, 1]);
        drawRig(RG.crab, r, g, b, tl * 0.8, 0.25);
        continue;
      }
      if (e.type === "gspider") {
        // the sciamino's skeleton and clips in glass; the shards on its back are pieces of their own, chipped off one by one
        const As = AN.swarm, lunge = e.st === "lunge", po = animCreature(e, As, lunge ? "lunge" : "walk", lunge ? e.t * 1.6 : e.anim * (e.st === "tele" ? 0.6 : 1.3), animDt), v = (n) => av(As, po, n);
        const root = mAt(0, e.x, y, e.z, e.yaw); mS(root, sc * 1.3, sc * 1.3 * (1 - tl * 0.12), sc * 1.3); mRX(root, v("root.rx")); mRZ(root, v("root.rz"));
        const body = mFrom(1, 0); mT(body, 0, 0.5 + v("body.ty"), 0); mRX(body, v("body.rx")); mRZ(body, v("body.rz")); bone(0, body);
        const hd = mFrom(2, 1); mT(hd, 0, 0.05, 0.5); mRY(hd, v("head.ry") * 0.5); mRX(hd, v("head.rx") - tl * 0.4); bone(1, hd);
        legs(As, po, 2, (i, s2) => [s2 * 0.25, 0.45, ((i % 3) - 1) * 0.28, s2, 1, 1]);
        drawRig(RG.gspider, r, g, b, tl * 1.2 + 0.15, 0.9);
        for (let k = 0; k < e.chips; k++) { const m = mFrom(3, 1); mT(m, (k - 1) * 0.17, 0.3, -0.25 - (k % 2) * 0.12); mRZ(m, (k - 1) * 0.45); mRX(m, -0.35); drawRigid(RG.gShard, m, 0.8 + fl, 0.85 + fl, 1.2 + fl, 0.4 + tl, 0.9); }
        continue;
      }
      if (e.type === "gmoth") {
        // the wings beat, fast while it gets ready; with a chipped wing it flutters crooked
        const amp = e.st === "dive" ? 0.15 : e.st === "tele" ? 0.75 : 0.55, flap = Math.sin(e.anim * (e.st === "tele" ? 16 : 9)) * amp + (e.st === "dive" ? 0.4 : 0);
        const m = mAt(0, e.x, y, e.z, e.yaw); mRX(m, e.st === "dive" ? Math.asin(clamp(-(e.ly || 0), -1, 1)) : 0); mRZ(m, e.chips ? 0 : Math.sin(e.anim * 3) * 0.2); const s = sc * 1.2; mS(m, s, s, s);
        drawRigid(RG.gmoth, m, r, g, b, tl * 1.2 + 0.2, 0.9);
        for (const sd of [1, -1]) { const w = mFrom(1, 0); mT(w, 0.14 * sd, 0.05, 0.12); mRZ(w, flap * sd); if (sd < 0) mS(w, -1, 1, 1); if (!e.chips && sd < 0) mS(w, 0.7, 1, 0.7); drawRigid(RG.gmothW, w, r, g, b, tl * 1.2 + 0.25, 0.9); }
        continue;
      }
      if (e.type === "plant") {
        // the stem rises out of the mud in a curve and the head leans over you; the snap throws it forward
        const up = smooth(0, 1, e.st === "rise" ? e.rise : e.st === "under" ? 0 : 1); if (up <= 0.01) continue;
        const sn = e.st === "snap" ? Math.sin(Math.min(1, e.t / 0.35) * Math.PI) : 0, yaw = e.yaw, sw = Math.sin(e.anim * 1.6) * 0.25 * (1 - sn);
        const hx = e.x + Math.sin(yaw) * (0.6 + sn * 1.8) + Math.cos(yaw) * sw, hz = e.z + Math.cos(yaw) * (0.6 + sn * 1.8) - Math.sin(yaw) * sw, hy = e.y + 2.3 * up - sn * 0.9 - die * 1.5;
        let px = e.x, py = e.y - 0.3, pz = e.z;
        for (let i = 1; i <= 5; i++) {
          const k = i / 5, nx = lerp(e.x, hx, k * k), nz = lerp(e.z, hz, k * k), ny = lerp(e.y - 0.3, hy, Math.sqrt(k)), dx = nx - px, dy = ny - py, dz = nz - pz, l = Math.hypot(dx, dy, dz) || 1;
          const m = mAt(0, (px + nx) / 2, (py + ny) / 2, (pz + nz) / 2, Math.atan2(dx, dz)); mRX(m, -Math.asin(clamp(dy / l, -1, 1))); mS(m, sc, sc, l);
          if (i < 5) drawRigid(RG.plantS, m, r, g, b, 0, 0.2);
          px = nx; py = ny; pz = nz;
        }
        const m = mAt(0, hx, hy, hz, yaw); mRX(m, 0.35 + sn * 0.3 - tl * 0.3); const hs = sc * 1.25 * (1 + tl * 0.15); mS(m, hs, hs, hs); drawRigid(RG.plantH, m, r, g, b, tl * 1.2, 0.3);
        continue;
      }
      if (e.type === "toad") {
        const hop = e.st === "hop" ? Math.sin(Math.min(1, e.t / 0.45) * Math.PI) : 0, crouch = e.st === "chase" ? smooth(0.6, 0.9, e.t) * 0.15 : 0;
        const m = mAt(0, e.x, y, e.z, e.yaw); mRX(m, -hop * 0.35); mS(m, sc * 1.15 * (1 + tl * 0.18), sc * 1.15 * (1 - crouch + hop * 0.15), sc * 1.15 * (1 + crouch * 0.5));
        drawRigid(RG.toad, m, r, g, b, tl * 1.2, 0.4);
        continue;
      }
      if (e.type === "ray") {
        // the body tilts into the dive; the wings beat, fast while it gets ready
        const amp = e.st === "dive" ? 0.12 : e.st === "tele" ? 0.6 : 0.45, flap = Math.sin(e.anim * (e.st === "tele" ? 10 : 4.5)) * amp + (e.st === "dive" ? 0.35 : 0);
        const m = mAt(0, e.x, y, e.z, e.yaw); mRX(m, e.st === "dive" ? 0.45 : e.st === "climb" ? -0.3 : 0); const s = sc * 1.15; mS(m, s, s, s);
        drawRigid(RG.ray, m, r, g, b, tl * 1.2, 0.4);
        for (const sd of [1, -1]) { const w = mFrom(1, 0); mT(w, 0.45 * sd, 0.02, 0.05); mRZ(w, flap * sd); if (sd < 0) mS(w, -1, 1, 1); drawRigid(RG.rayW, w, r, g, b, tl * 1.2, 0.4); }
        continue;
      }
      if (e.type === "puffer") {
        const sw = e.st === "tele" ? 1 + Math.min(1, e.t) * 0.45 : e.st === "blow" ? 1.45 - Math.min(1, e.t / 1.3) * 0.45 : 1 + Math.sin(e.anim * 2.2) * 0.04;
        const m = mAt(0, e.x, y, e.z, e.yaw); mRZ(m, Math.sin(e.anim * 0.9) * 0.15); const s = sc * 0.95 * sw; mS(m, s, s, s);
        drawRigid(RG.puffer, m, r, g, b, tl * 0.8 + (e.st === "blow" ? 0.3 : 0), 0.3);
        continue;
      }
      if (e.type === "spark") {
        const k = 1 + tl * 0.5 + Math.random() * 0.15, m = mAt(0, e.x, y, e.z, e.anim * 7); mRX(m, e.anim * 5); mS(m, sc * k, sc * k, sc * k);
        drawRigid(RG.spark, m, 0.8 + tl, 0.95, 1.3, 1.2 + tl * 1.5 + (Math.random() < 0.2 ? 0.8 : 0), 0);
        continue;
      }
      if (e.type === "beetle") {
        // the sciamino's skeleton and clips again, with a beetle's body: the coils glow while it charges
        const As = AN.swarm, po = animCreature(e, As, "walk", e.anim * (e.st === "tele" ? 0.3 : 0.9), animDt), v = (n) => av(As, po, n);
        const root = mAt(0, e.x, y, e.z, e.yaw); mS(root, sc * 1.35, sc * 1.35 * (1 - tl * 0.08), sc * 1.35); mRX(root, v("root.rx")); mRZ(root, v("root.rz"));
        const body = mFrom(1, 0); mT(body, 0, 0.45 + v("body.ty"), 0); mRX(body, v("body.rx")); mRZ(body, v("body.rz")); bone(0, body);
        const hd = mFrom(2, 1); mT(hd, 0, 0.05, 0.5); mRY(hd, v("head.ry") * 0.5); mRX(hd, v("head.rx")); bone(1, hd);
        legs(As, po, 2, (i, s2) => [s2 * 0.25, 0.45, ((i % 3) - 1) * 0.28, s2, 1, 1]);
        drawRig(RG.beetle, r, g, b, tl * 1.4 + (Math.random() < tl * 0.4 ? 0.8 : 0), 0.3);
        continue;
      }
      if (e.type === "scorp") {
        // the sciamino's skeleton and clips with a scorpion's body; the tail is a piece of its own on the back of the body
        const As = AN.swarm, sting = e.st === "sting", po = animCreature(e, As, sting ? "lunge" : "walk", sting ? e.t * 1.6 : e.anim * (e.st === "tele" ? 0.5 : 1.3), animDt), v = (n) => av(As, po, n);
        const root = mAt(0, e.x, y, e.z, e.yaw); mS(root, sc * 1.35, sc * 1.35 * (1 - tl * 0.08), sc * 1.35); mRX(root, v("root.rx")); mRZ(root, v("root.rz"));
        const body = mFrom(1, 0); mT(body, 0, 0.45 + v("body.ty"), 0); mRX(body, v("body.rx")); mRZ(body, v("body.rz")); bone(0, body);
        const hd = mFrom(2, 1); mT(hd, 0, 0.05, 0.5); mRY(hd, v("head.ry") * 0.5); mRX(hd, v("head.rx")); bone(1, hd);
        legs(As, po, 2, (i, s2) => [s2 * 0.25, 0.45, ((i % 3) - 1) * 0.28, s2, 1, 1]);
        drawRig(RG.scorp, r, g, b, tl * 0.8, 0.3);
        const tail = mFrom(4, 1); mT(tail, 0, 0.06, -0.58);
        mRX(tail, Math.sin(e.anim * 2.2) * 0.06 - tl * 0.35 + (sting ? Math.sin(Math.min(1, e.t / 0.45) * Math.PI) * 0.75 : 0) - die * 0.6);
        drawRigid(RG.scorpT, tail, r, g, b, tl * 1.4, 0.3);
        continue;
      }
      if (e.type === "worm") {
        // the head and seven segments rise out of the sand in an arc, swaying
        if (e.st === "under") continue;
        const gy = heightAt(e.x, e.z), up = clamp((e.y - (gy - 3)) / 3, 0, 1), yaw = e.yaw;
        let px = e.x - Math.sin(yaw) * 1, pz = e.z - Math.cos(yaw) * 1, py = gy - 2;
        for (let i = 0; i < 8; i++) {
          const k = i / 7, sw = Math.sin(e.anim * 4 - i * 0.8) * 0.18 * (1 - k * 0.5);
          const nx = e.x + Math.sin(yaw) * (k * 1.6 - 0.8) + Math.cos(yaw) * sw, nz = e.z + Math.cos(yaw) * (k * 1.6 - 0.8) - Math.sin(yaw) * sw, ny = gy - 2 + up * (Math.sin(k * 1.9) * 3.4 + k * 0.4) - die * 1.8;
          const dx = nx - px, dy = ny - py, dz = nz - pz, l = Math.hypot(dx, dy, dz) || 1;
          const m = mAt(0, nx, ny, nz, Math.atan2(dx, dz)); mRX(m, -Math.asin(clamp(dy / l, -1, 1)));
          if (i === 7) { mRX(m, 0.5 * (1 - up) + (e.st === "up" && !e.shot ? -0.4 : 0)); mS(m, sc * 1.35, sc * 1.35, sc * 1.35); drawRigid(RG.wormH, m, r, g, b, tl * 1.2, 0.3); }
          else { const q = (1 + k * 0.4) * sc; mS(m, q, q, q * 1.05); drawRigid(RG.wormS, m, r, g, b, tl * 0.6, 0.3); }
          px = nx; py = ny; pz = nz;
        }
        continue;
      }
      if (e.type === "eel") {
        // the head and six segments rise out of the water in an arc, swaying
        if (e.st === "under") continue;
        const lv = SEA.lv, up = clamp((e.y - (lv - 2.4)) / 2.1, 0, 1), yaw = e.yaw;
        let px = e.x - Math.sin(yaw) * 0.8, pz = e.z - Math.cos(yaw) * 0.8, py = lv - 1.2;
        for (let i = 0; i < 7; i++) {
          const k = i / 6, sw = Math.sin(e.anim * 4 - i * 0.8) * 0.15 * (1 - k * 0.5);
          const nx = e.x + Math.sin(yaw) * (k * 1.4 - 0.6) + Math.cos(yaw) * sw, nz = e.z + Math.cos(yaw) * (k * 1.4 - 0.6) - Math.sin(yaw) * sw, ny = lv - 1.4 + up * (Math.sin(k * 1.9) * 2.6 + k * 0.3) - die * 1.5;
          const dx = nx - px, dy = ny - py, dz = nz - pz, l = Math.hypot(dx, dy, dz) || 1;
          const m = mAt(0, nx, ny, nz, Math.atan2(dx, dz)); mRX(m, -Math.asin(clamp(dy / l, -1, 1)));
          if (i === 6) { mRX(m, 0.5 * (1 - up) + (e.st === "up" && !e.shot ? -0.35 : 0)); mS(m, sc * 1.1, sc * 1.1, sc * 1.1); drawRigid(RG.eelH, m, r, g, b, tl * 1.2, 0.3); }
          else { const q = (0.75 + k * 0.4) * sc; mS(m, q, q, q * 0.95); drawRigid(RG.eelS, m, r, g, b, tl * 0.6, 0.3); }
          px = nx; py = ny; pz = nz;
        }
        continue;
      }
      if (e.type === "jelly") {
        // the lantern's body, tinted electric violet; it lights up before the discharge
        const Aj = AN.jelly, po = animCreature(e, Aj, "swim", e.anim * 1.2, animDt), v = (n) => av(Aj, po, n);
        const root = mAt(0, e.x, y + rise * 1.2, e.z, e.yaw); mS(root, sc * 1.15, sc * 1.15, sc * 1.15);
        const pu = 1 + 0.07 * Math.sin((e.anim / 2) * TAU + 1.2) + tl * 0.12;
        const bl = mFrom(1, 0); mT(bl, 0, v("bell.ty"), 0); mRX(bl, v("bell.rx")); mRZ(bl, v("bell.rz")); mS(bl, pu, 1 / pu, pu); bone(0, bl);
        for (let i = 0; i < 4; i++) { const q = J_TENT[i], tm = mFrom(2, 1); mT(tm, q[0], q[1], q[2]); mRX(tm, v("t" + i + ".rx") + tl * 0.4); mRZ(tm, v("t" + i + ".rz")); bone(1 + i, tm); }
        drawRig(RG.jelly, 0.7 * r, 0.75 * g, 1.25 * b, 0.4 + tl * 1.6 + (Math.random() < tl * 0.3 ? 1 : 0), 0.4);
        continue;
      }
      if (e.type === "swarm") {
        const lunge = e.st === "lunge", po = animCreature(e, A, lunge ? "lunge" : "walk", lunge ? e.t * 1.6 : e.anim * (e.st === "tele" ? 0.6 : 1.5), animDt), v = (n) => av(A, po, n);
        const root = mAt(0, e.x, y, e.z, e.yaw); mS(root, sc, sc * (1 - tl * 0.18), sc); mRX(root, v("root.rx")); mRZ(root, v("root.rz"));
        const body = mFrom(1, 0); mT(body, 0, 0.45 + v("body.ty"), 0); mRX(body, v("body.rx")); mRZ(body, v("body.rz")); bone(0, body);
        const hd = mFrom(2, 1); mT(hd, 0, 0.05, 0.5); mRY(hd, v("head.ry")); mRX(hd, v("head.rx") - tl * 0.3); bone(1, hd);
        legs(A, po, 2, (i, s) => [s * 0.25, 0.45, ((i % 3) - 1) * 0.28, s, 1, 1]);
        drawRig(RG.swarm, r, g, b, tl * 0.8);
      } else if (e.type === "armor") {
        const c = e.st === "charge" ? "charge" : e.st === "stun" ? "stun" : "walk";
        const po = animCreature(e, A, c, e.anim * (e.st === "tele" ? 0.3 : 1), animDt), v = (n) => av(A, po, n);
        const root = mAt(0, e.x, y, e.z, e.yaw); mS(root, sc * 1.2, sc * 1.2, sc * 1.2); mRX(root, v("root.rx")); mRZ(root, v("root.rz"));
        const body = mFrom(1, 0); mT(body, 0, 0.55 + v("body.ty") / 1.2, 0); mRX(body, v("body.rx") - tl * 0.1); mRZ(body, v("body.rz"));
        bone(0, body);
        const wk = mFrom(2, 1); mT(wk, 0, 0.62, -0.95); const pul = 1 + Math.sin(clock * 6) * 0.08; mS(wk, pul, pul, pul); drawRigid(RG.weak, wk, 1 + fl, 1 + fl, 1 + fl, 0.4 + (e.st === "stun" ? 1 : 0));
        const hd = mFrom(2, 1); mT(hd, 0, -0.05, 1.05); mS(hd, 1.3, 1.3, 1.3); mRY(hd, v("head.ry")); mRX(hd, v("head.rx")); bone(1, hd);
        legs(A, po, 2, (i, s) => [s * 0.7, 0.55, ((i % 3) - 1) * 0.6, s * 1.5, 1.4, 1.5]);
        drawRig(RG.armor, r, g, b, tl * 1.2, 0.2);
      } else if (e.type === "spit") {
        const sw = 1 + tl * 0.35 + Math.sin(e.anim * 3) * 0.03, spit = e.st === "tele";
        const po = animCreature(e, A, spit ? "spit" : "walk", spit ? e.t * (A.clips.spit.dur / 0.75) : e.anim, animDt), v = (n) => av(A, po, n);
        const root = mAt(0, e.x, y, e.z, e.yaw); mS(root, sc, sc, sc);
        const body = mFrom(1, 0); mT(body, 0, 1.15 + v("body.ty"), 0); mRX(body, v("body.rx")); mRZ(body, v("body.rz")); mS(body, sw, sw, sw); bone(0, body);
        for (let i = 0; i < 3; i++) { const lg = mFrom(2, 0); mT(lg, 0, 0.9, 0); mRY(lg, (i / 3) * TAU + 0.5 + v("leg" + i + ".ry")); mRZ(lg, v("leg" + i + ".rz")); mS(lg, 1.6, 1.9, 1.6); bone(1 + i, lg); }
        drawRig(RG.spit, r, g, b, tl * 1.6, 0.15);
      } else if (e.type === "nest") {
        const pul = 1 + Math.sin(clock * 3 + e.anim) * 0.04 + tl * 0.12;
        const root = mAt(0, e.x, y - 0.3, e.z, e.yaw); mS(root, sc * pul, sc * pul * (1 - die * 0.5), sc * pul); drawRigid(RG.nest, root, r, g, b, tl * 1.4);
      } else if (e.type === "fly") {
        const root = mAt(0, e.x, y, e.z, e.yaw); mS(root, sc, sc, sc);
        if (e.st === "dive") mRX(root, Math.asin(clamp(-(e.ly || 0), -1, 1)));
        const dive = e.st === "dive", po = animCreature(e, A, dive ? "dive" : "fly", e.anim * (e.st === "tele" ? 1.7 : 1), animDt), v = (n) => av(A, po, n);
        const body = mFrom(1, 0); mT(body, 0, v("body.ty"), 0); mRX(body, v("body.rx")); mRZ(body, v("body.rz")); bone(0, body);
        for (let s = -1; s <= 1; s += 2) { const sd = s < 0 ? "L" : "R", w = mFrom(2, 1); mT(w, s * 0.2, 0.1, 0); mS(w, s, 1, 1); mRY(w, v("wing" + sd + ".ry")); mRZ(w, v("wing" + sd + ".rz")); bone(s < 0 ? 1 : 2, w); }
        drawRig(RG.fly, r, g, b, tl * 1.3, 0.15);
      }
    }
  }
  function drawBoss() {
    if (!Z.boss || !boss.on || (boss.under && boss.y < heightAt(boss.x, boss.z) - 6.5)) return;
    const b = boss, fl = b.hit > 0 ? 0.6 : 0, die = b.dead ? smooth(0, 3, b.dt) : 0;
    const root = mAt(0, b.x, b.y, b.z, b.yaw); mS(root, BS, BS, BS); mRZ(root, die * 0.3);
    const A = AN.boss, c = b.st === "walk" || b.st === "spin" || b.st === "tunnel" ? "walk" : b.st === "charge" ? "charge" : b.st === "roar" || b.st === "dig" || b.st === "emerge" ? "roar" : "idle";
    const po = animCreature(b, A, c, b.anim, animDt), v = (n) => av(A, po, n);
    const body = mFrom(1, 0); mT(body, 0, v("body.ty") / BS, -0.4); mRX(body, v("body.rx") - b.rear * 0.35); mT(body, 0, 0, 0.4);
    const th = mFrom(2, 1); mT(th, 0, 2.4, 1.0); mRX(th, v("tho.rx")); bone(0, th);
    const ab = mFrom(2, 1); mT(ab, 0, 2.6, -2.2); mRY(ab, v("abd.ry")); mRX(ab, v("abd.rx")); bone(1, ab);
    const hd = mFrom(2, 1); mT(hd, 0, 3.1, 2.4); mRY(hd, v("head.ry")); mRX(hd, v("head.rx") + (b.st === "volleyT" ? -0.4 : 0)); bone(2, hd);
    for (let i = 0; i < 3; i++) {
      const s = b.sacs[i]; if (!s.on) continue; const q = SAC_POS[i], m = mFrom(2, 1); mT(m, q[0], q[1], q[2]); const pul = 1.2 + Math.sin(clock * 5 + i) * 0.08 + (s.hit > 0 ? 0.15 : 0); mS(m, pul, pul, pul);
      drawRigid(RG.bsac, m, 1 + s.hit * 6, 1, 1, s.hit > 0 ? 1.5 : 0.55 + Math.sin(clock * 5 + i) * 0.2);
    }
    if (b.phase >= 2) { const m = mFrom(2, 1); mT(m, CORE_POS[0], CORE_POS[1], CORE_POS[2]); const o = b.phase >= 4 ? 1.15 + Math.sin(clock * 9) * 0.06 : b.open > 0 ? 1 : 0.35; mS(m, o, o, o); mRY(m, clock * (b.phase >= 4 ? 5 : 2)); drawRigid(RG.bcore, m, 1, 1, 1, b.open > 0 ? 1.4 + Math.sin(clock * 12) * 0.4 : 0); }
    legs(A, po, 3, (i, s) => [s * 0.9, 1.4, [1.2, 0, -1.4][i % 3], s, 1, 1], die * 0.6);
    drawRig(RG.boss, 1 + fl, 1 + fl, 1 + fl, (b.st === "roar" ? 0.4 : 0) + (b.st.endsWith("T") ? 0.3 : 0), 0.15);
  }
