  // =====================================================================
  // 15. Camera over the shoulder, aim
  // =====================================================================
  const cam = { x: 0, y: 5, z: 0, yaw: 0, pitch: 0.2, dist: 5, tx: 0, ty: 0, tz: 0, snap: true, fov: 1, lock: false };
  const WIND = [0.8, 0.6], storm = { on: false, t: 90, k: 0 };
  let camRov = 1, camZoom = 1, seeThrough = true; // only the automatic tests change them
  // free orbit: drag with the right (or middle) mouse button, or a finger on a free part of the screen;
  // the turn keeps a little inertia when released, the wheel brings the camera nearer or farther
  const ORB = { id: null, x: 0, y: 0, t: 0, v: 0, userT: -9, zoom: 1, edgeV: 0 };
  const VM = m4(), PMx = m4(), VP = m4(), IVP = m4();
  let portrait = false;
  function camBlocked(x, y, z) {
    if (y < heightAt(x, z) + 0.35 || y > ceilAt(x, z) - 0.35) return true;
    for (let i = 0; i < cols.length; i++) { const c = cols[i]; if (!c.on || c.r < 0.7) continue; const dx = x - c.x, dz = z - c.z, r = c.r + 0.25; if (dx * dx + dz * dz < r * r && y < heightAt(c.x, c.z) + c.h) return true; }
    return false;
  }
  function updateCamera(dt) {
    // free mouse: the view turns when the pointer sits near the side edges (easing in and out)
    let edge = 0;
    if (!touchMode && !cam.lock && state === "play" && mouseIn && ORB.id === null) {
      const ex = Math.abs(mouseNX) - 0.6;
      if (ex > 0) edge = -Math.sign(mouseNX) * Math.pow(ex / 0.4, 1.4) * 2.2;
    }
    ORB.edgeV = damp(ORB.edgeV, edge, 7, dt); cam.yaw += ORB.edgeV * dt;
    // the inertia of a free turn, once the drag is over
    if (ORB.id === null && ORB.v) { cam.yaw += ORB.v * dt; ORB.v *= Math.exp(-5 * dt); if (Math.abs(ORB.v) < 0.02) ORB.v = 0; }
    // after a while without free turns the view slowly goes back to its usual height
    if (ORB.id === null && clock - ORB.userT > 3 && !cam.lock) cam.pitch = damp(cam.pitch, LEV.on && !LEV.dead ? 0.04 : NB.on && !NB.dead ? -0.06 : VL.on && !VL.dead ? -0.03 : 0.2, 0.8, dt); // against the Leviathan the view looks up a little
    if (touchMode && state === "play" && ORB.id === null && clock - ORB.userT > 2) {
      if (IN.aimOn) cam.yaw += clamp(angDiff(cam.yaw, AIM.yaw), -1, 1) * 1.6 * dt;
      else if (P.spd > 1 && IN.mz > -0.3) cam.yaw += clamp(angDiff(cam.yaw, Math.atan2(P.vx, P.vz)), -1, 1) * 0.9 * dt * Math.min(1, P.spd / 6);
    }
    camRov = damp(camRov, ROV.on ? 1.5 : 1, 2, dt); // further back while driving the rover
    const zk = camZoom * ORB.zoom * camRov;
    const dist = (portrait ? 7.4 : 5.2) * zk, height = (portrait ? 2.9 : 2.0) * zk, side = (portrait ? 0.55 : 1.0) * zk * (2 - camRov) * (2 - camRov);
    const s = Math.sin(cam.yaw), c = Math.cos(cam.yaw), rx = -c, rz = s;
    const deadOff = P.dead ? smooth(0, 2, P.deadT) * 2.5 : 0;
    const px = P.x, py = P.y + 1.55, pz = P.z;
    const pitch = cam.pitch;
    // desired position, then shortened if the line from the head would cross the ground or a rock
    const back = dist + deadOff, up2 = height + deadOff * 0.6 + Math.sin(pitch - 0.2) * back;
    const dxw = -s * back + rx * side, dzw = -c * back + rz * side, dyw = up2 - 1.55 + 0.4;
    let k = 1;
    for (let i = 1; i <= 14; i++) { const t = i / 14; if (camBlocked(px + dxw * t, py + dyw * t, pz + dzw * t)) { k = Math.max(0.18, (i - 1) / 14); break; } }
    cam.k = cam.snap ? k : k < (cam.k || 1) ? k : damp(cam.k || 1, k, 2.5, dt);
    const tx = px + dxw * cam.k, ty = py + dyw * cam.k, tz = pz + dzw * cam.k;
    const lx = px + s * 6 + rx * side * 0.6, lz = pz + c * 6 + rz * side * 0.6, ly = P.y + 1.4 - Math.tan(pitch - 0.2) * 6 + (portrait ? 0.4 : 0);
    if (cam.snap) { cam.x = tx; cam.y = ty; cam.z = tz; cam.tx = lx; cam.ty = ly; cam.tz = lz; cam.snap = false; }
    else { const kk = 1 - Math.exp(-9 * dt); cam.x += (tx - cam.x) * kk; cam.y += (ty - cam.y) * kk; cam.z += (tz - cam.z) * kk; const kt = 1 - Math.exp(-10 * dt); cam.tx += (lx - cam.tx) * kt; cam.ty += (ly - cam.ty) * kt; cam.tz += (lz - cam.tz) * kt; }
    let sx = 0, sy = 0;
    if (shake > 0) { shake = Math.max(0, shake - dt * 1.6); if (!window.SalaCalma) { sx = fr(-1, 1) * shake * 0.25; sy = fr(-1, 1) * shake * 0.25; } }
    mLookAt(VM, cam.x + sx, cam.y + sy, cam.z, cam.tx, cam.ty, cam.tz);
    const fovy = portrait ? 1.22 : 0.96;
    mPersp(PMx, fovy, W / H, 0.1, Z.cave ? 120 : 400);
    mMul(VP, PMx, VM); mInvert(IVP, VP);
  }
  const RO = [0, 0, 0], RD = [0, 0, 0];
  function screenRay(nx, ny) {
    const m = IVP;
    const w0 = m[3] * nx + m[7] * ny - m[11] + m[15], w1 = m[3] * nx + m[7] * ny + m[11] + m[15];
    const ax = (m[0] * nx + m[4] * ny - m[8] + m[12]) / w0, ay = (m[1] * nx + m[5] * ny - m[9] + m[13]) / w0, az = (m[2] * nx + m[6] * ny - m[10] + m[14]) / w0;
    const bx = (m[0] * nx + m[4] * ny + m[8] + m[12]) / w1, by = (m[1] * nx + m[5] * ny + m[9] + m[13]) / w1, bz = (m[2] * nx + m[6] * ny + m[10] + m[14]) / w1;
    RO[0] = ax; RO[1] = ay; RO[2] = az; const l = Math.hypot(bx - ax, by - ay, bz - az); RD[0] = (bx - ax) / l; RD[1] = (by - ay) / l; RD[2] = (bz - az) / l;
  }
  function assist(yaw, cone, range) {
    let best = null, bs = 1e9;
    for (const e of EN) {
      if (!e.on || e.dead || hidden(e)) continue; const dx = e.x - P.x, dz = e.z - P.z, d = Math.hypot(dx, dz); if (d > range || d < 0.5) continue;
      const a = Math.abs(angDiff(yaw, Math.atan2(dx, dz))); if (a > cone) continue; const sc = a * 8 + d * 0.15; if (sc < bs) { bs = sc; best = e; }
    }
    return best;
  }
  function aimAtEnemy(e) { AIM.x = e.x; AIM.z = e.z; AIM.y = e.y + e.T.h * 0.5; AIM.yaw = Math.atan2(e.x - P.x, e.z - P.z); AIM.enemy = e; }
  function bossAim() {
    if (!boss.on || boss.dead || boss.under) return false;
    let best = -1, bd = 1e9;
    const test = (i, lx, ly, lz) => { bossPoint(lx, ly, lz, _bp); const vx = _bp[0] - RO[0], vy = _bp[1] - RO[1], vz = _bp[2] - RO[2], t = vx * RD[0] + vy * RD[1] + vz * RD[2]; if (t < 0) return; const qx = RO[0] + RD[0] * t - _bp[0], qy = RO[1] + RD[1] * t - _bp[1], qz = RO[2] + RD[2] * t - _bp[2]; if (qx * qx + qy * qy + qz * qz < 2.2 && t < bd) { bd = t; best = i; AIM.x = _bp[0]; AIM.y = _bp[1]; AIM.z = _bp[2]; } };
    for (let i = 0; i < 3; i++) if (boss.sacs[i].on) test(i, SAC_POS[i][0], SAC_POS[i][1], SAC_POS[i][2]);
    if (boss.open > 0) test(3, CORE_POS[0], CORE_POS[1], CORE_POS[2]);
    if (best >= 0) { AIM.yaw = Math.atan2(AIM.x - P.x, AIM.z - P.z); return true; }
    return false;
  }
  function updateAim() {
    AIM.enemy = null;
    if (P.dead) { AIM.on = false; return; }
    if (touchMode) {
      AIM.on = IN.aimOn;
      if (!AIM.on) return;
      const s = Math.sin(cam.yaw), c = Math.cos(cam.yaw), ax = IN.aimX, ay = -IN.aimY;
      const wx = s * ay - c * ax, wz = c * ay + s * ax, yaw = Math.atan2(wx, wz);
      const e = assist(yaw, diff.tassist, 24);
      if (e) aimAtEnemy(e);
      else if (levTouch(yaw) || nbTouch(yaw) || ggTouch(yaw) || vlTouch(yaw) || dvTouch(yaw) || coTouch(yaw) || faTouch(yaw)) AIM.yaw = Math.atan2(AIM.x - P.x, AIM.z - P.z);
      else if (boss.on && !boss.dead && !boss.under && Math.abs(angDiff(yaw, Math.atan2(boss.x - P.x, boss.z - P.z))) < 0.7) {
        let bi = -1, bd = 1e9; for (let i = 0; i < 4; i++) { if (i < 3 && !boss.sacs[i].on) continue; if (i === 3 && boss.open <= 0) continue; const q = i < 3 ? SAC_POS[i] : CORE_POS; bossPoint(q[0], q[1], q[2], _bp); const a = Math.abs(angDiff(yaw, Math.atan2(_bp[0] - P.x, _bp[2] - P.z))); if (a < bd) { bd = a; bi = i; AIM.x = _bp[0]; AIM.y = _bp[1]; AIM.z = _bp[2]; } }
        if (bi >= 0 && bd < 0.6) AIM.yaw = Math.atan2(AIM.x - P.x, AIM.z - P.z); else { AIM.yaw = yaw; AIM.x = P.x + Math.sin(yaw) * 14; AIM.z = P.z + Math.cos(yaw) * 14; AIM.y = P.y + 1.3; }
      } else { AIM.yaw = yaw; AIM.x = P.x + Math.sin(yaw) * 14; AIM.z = P.z + Math.cos(yaw) * 14; AIM.y = P.y + 1.3; }
      return;
    }
    AIM.on = true;
    if (cam.lock) screenRay(0, 0.12); else screenRay(mouseNX, mouseNY);
    // creatures along the ray first
    let bt = 1e9, be = null;
    for (const e of EN) {
      if (!e.on || e.dead || hidden(e)) continue; const cy = e.y + e.T.h * 0.5, r = e.T.r + 0.45;
      const vx = e.x - RO[0], vy = cy - RO[1], vz = e.z - RO[2], t = vx * RD[0] + vy * RD[1] + vz * RD[2]; if (t < 0) continue;
      const qx = RO[0] + RD[0] * t - e.x, qy = RO[1] + RD[1] * t - cy, qz = RO[2] + RD[2] * t - e.z; if (qx * qx + qy * qy * 0.5 + qz * qz < r * r && t < bt) { bt = t; be = e; }
    }
    if (be) { aimAtEnemy(be); return; }
    if (bossAim() || levAim() || nbAim() || ggAim() || vlAim() || dvAim() || coAim() || faAim()) return;
    // else where the ray meets the ground (or chest height, far away)
    const plane = P.y + 1.2; let hx = 0, hy = 0, hz = 0, found = false;
    for (let t = 2; t < 70; t += 1.5) { const x = RO[0] + RD[0] * t, y = RO[1] + RD[1] * t, z = RO[2] + RD[2] * t; if (y < heightAt(x, z) + 0.2) { hx = x; hy = y; hz = z; found = true; break; } if (RD[1] < 0 && y < plane) { hx = x; hy = plane; hz = z; found = true; break; } }
    if (!found) { const t = 40; hx = RO[0] + RD[0] * t; hy = RO[1] + RD[1] * t; hz = RO[2] + RD[2] * t; }
    if (Math.hypot(hx - P.x, hz - P.z) < 1.2) { hx = P.x + Math.sin(P.yaw) * 3; hz = P.z + Math.cos(P.yaw) * 3; }
    AIM.x = hx; AIM.y = Math.max(hy, heightAt(hx, hz) + 0.6); AIM.z = hz; AIM.yaw = Math.atan2(hx - P.x, hz - P.z);
    if (diff.assist > 0) { const e = assist(AIM.yaw, diff.assist, 26); if (e) aimAtEnemy(e); }
  }

