  // =====================================================================
  // 6. Building a zone: terrain from noise, cliffs, decoration in a few buffers
  // =====================================================================
  // the grids follow the size of the zone: 144 m for the missions, 360 m for the open planet
  const CELL = 2;
  let HALF = 72, NG = 72, NV = NG + 1, WN = 145;
  let WG = new Float32Array(WN * WN), HG = new Float32Array(NV * NV), CG = new Float32Array(NV * NV);
  let Z = ZONES[0], ZI = 0, ZK = 0, PAL = null; // ZK: the zone whose look and sounds this one borrows (a secret zone: its boss zone)
  const cols = []; // colliders: { x, z, r, h, on }
  let CH = 6, CSZ = (HALF * 2) / CH; // 6×6 chunks (12×12 on the open planet)
  const chunks = []; let farMesh = null, ceilOn = false;
  const chunkB = []; for (let i = 0; i < CH * CH; i++) chunkB.push(new MB());
  function sizeGrids(half, ch) {
    if (half === HALF && ch === CH) return;
    HALF = half; NG = half; NV = NG + 1; WN = half * 2 + 1; CH = ch; CSZ = (HALF * 2) / CH;
    WG = new Float32Array(WN * WN); HG = new Float32Array(NV * NV); CG = new Float32Array(NV * NV);
    while (chunkB.length < CH * CH) chunkB.push(new MB());
    chunkB.length = CH * CH;
  }

  function segDist(px, pz, x1, z1, x2, z2) {
    const dx = x2 - x1, dz = z2 - z1, l2 = dx * dx + dz * dz; let t = l2 ? ((px - x1) * dx + (pz - z1) * dz) / l2 : 0; t = clamp(t, 0, 1);
    return Math.hypot(px - x1 - dx * t, pz - z1 - dz * t);
  }
  function walkRaw(x, z) {
    if (Z.open) return openWalk(x, z);
    let best = -99;
    for (const r of Z.rooms) best = Math.max(best, r[2] - Math.hypot(x - r[0], z - r[1]));
    for (const h of Z.halls) best = Math.max(best, h[4] / 2 - segDist(x, z, h[0], h[1], h[2], h[3]));
    if (Z.sky) return best + 1.2 + (fbm(x * 0.13, z * 0.13, Z.seed + 3) - 0.5) * 0.5; // a margin past the rim: step off and you fall
    return best + (fbm(x * 0.13, z * 0.13, Z.seed + 3) - 0.5) * 2.2;
  }
  function gridAt(G, n, cell, x, z) {
    const gx = clamp((x + HALF) / cell, 0, n - 1.001), gz = clamp((z + HALF) / cell, 0, n - 1.001);
    const ix = gx | 0, iz = gz | 0, fx = gx - ix, fz = gz - iz, i = iz * n + ix;
    return lerp(lerp(G[i], G[i + 1], fx), lerp(G[i + n], G[i + n + 1], fx), fz);
  }
  const walkAt = (x, z) => gridAt(WG, WN, 1, x, z);
  const heightAt = (x, z) => gridAt(HG, NV, CELL, x, z);
  const ceilAt = (x, z) => (ceilOn ? gridAt(CG, NV, CELL, x, z) : 999);
  // the open planet: mountains where a slow noise is high, valleys that always lead from the wreck to the missions
  function openWalk(x, z) {
    let w = (0.6 - fbm(x * 0.017, z * 0.017, Z.seed + 1)) * 75;
    for (const s of Z.sites) w = Math.max(w, 8 - segDist(x, z, 0, 0, s.x, s.zz) * 0.9, 18 - Math.hypot(x - s.x, z - s.zz));
    w = Math.max(w, 26 - Math.hypot(x, z));
    w = Math.min(w, HALF - 16 - Math.max(Math.abs(x), Math.abs(z)));
    return clamp(w, -30, 12) + (fbm(x * 0.13, z * 0.13, Z.seed + 3) - 0.5) * 2.2;
  }
  // Nerea: islands with a flat top and beaches, sandbars a little under the middle of the tide, the sea floor deep around them
  const smax = (a, b, k) => { const d = Math.max(k - Math.abs(a - b), 0) / k; return Math.max(a, b) + d * d * k * 0.25; };
  function seaHeight(x, z) {
    let h = -7.5 + (fbm(x * 0.05, z * 0.05, Z.seed + 8) - 0.5) * 3;
    for (const r of Z.rooms) {
      const d = Math.hypot(x - r[0], z - r[1]), top = r[3] || 0, inner = r[2] - 4.5;
      const hill = (fbm(x * 0.08, z * 0.08, Z.seed + 2) - 0.35) * 1.8 * smooth(0, 3, inner - d) * (inner > 3 ? 1 : 0);
      h = smax(h, top + hill - Math.max(0, d - inner) * 0.5, 1.5);
    }
    for (const q of Z.halls) h = smax(h, (q[5] || 0) - Math.max(0, segDist(x, z, q[0], q[1], q[2], q[3]) - q[4] / 2 + 1.2) * 0.45, 1.2);
    return h + (fbm(x * 0.21, z * 0.21, Z.seed + 4) - 0.5) * 0.35;
  }
  // Zefira: islands with a gently rolling top and a rim of cliffs that drop into the clouds; bridges of stone between them
  function skyHeight(x, z) {
    let h = -60;
    for (const r of Z.rooms) {
      const d = Math.hypot(x - r[0], z - r[1]), inner = r[2] - 1.2, top = r[3] || 0, e = d - inner;
      const hill = (fbm(x * 0.08, z * 0.08, Z.seed + 2) - 0.4) * 1.2 * smooth(0, 4, -e) * (inner > 6 ? 1 : 0.3);
      h = Math.max(h, e <= 0 ? top + hill : top - e * 3 - e * e * 2.2);
    }
    for (const q of Z.halls) {
      const dx = q[2] - q[0], dz = q[3] - q[1], l2 = dx * dx + dz * dz || 1, t = clamp(((x - q[0]) * dx + (z - q[1]) * dz) / l2, 0, 1), d = Math.hypot(x - q[0] - dx * t, z - q[1] - dz * t), e = d - q[4] / 2 + 0.2;
      const hh = lerp(q[5] || 0, q[6] === undefined ? q[5] || 0 : q[6], smooth(0, 1, t));
      h = Math.max(h, e <= 0 ? hh : hh - e * 3 - e * e * 2.2);
    }
    return h + (fbm(x * 0.21, z * 0.21, Z.seed + 4) - 0.5) * 0.3;
  }
  function heightRaw(x, z, w) {
    if (Z.sky) return skyHeight(x, z);
    if (Z.sea) { const e = Math.max(Math.abs(x), Math.abs(z)) - (HALF - 10); return seaHeight(x, z) - Math.max(0, e) * 0.3; }
    let h = (fbm(x * 0.045, z * 0.045, Z.seed) - 0.5) * 2.2;
    if (Z.open) h += (fbm(x * 0.011, z * 0.011, Z.seed + 7) - 0.5) * 9;
    if (Z.dune) h += duneH(x, z) * smooth(-3, 3, w);
    const t = smooth(0, 7, -w);
    if (t > 0) {
      const hw = Z.wallH * (0.55 + 0.75 * fbm(x * 0.07, z * 0.07, Z.seed + 5));
      h += t * hw;
      if (Z.open) h += Math.max(0, -w - 7) * 0.9 * (0.6 + 0.8 * fbm(x * 0.05, z * 0.05, Z.seed + 11)); // peaks
      if (Z.terrace) h = lerp(h, Math.round(h / 2.2) * 2.2, 0.8 * t);
    }
    const e = Math.max(Math.abs(x), Math.abs(z)) - (HALF - 10); if (e > 0) h += e * 1.6;
    return h;
  }
  // can a body of radius r stand here?
  function freeAt(x, z, r) {
    if (walkAt(x, z) < r * 0.8) return false;
    for (let i = 0; i < cols.length; i++) { const c = cols[i]; if (!c.on) continue; const dx = x - c.x, dz = z - c.z, rr2 = c.r + r; if (dx * dx + dz * dz < rr2 * rr2) return false; }
    return true;
  }
  // slide a body out of colliders and away from the cliffs
  function resolve(o, r) {
    for (let i = 0; i < cols.length; i++) {
      const c = cols[i]; if (!c.on) continue; const dx = o.x - c.x, dz = o.z - c.z, rr2 = c.r + r, d2 = dx * dx + dz * dz;
      if (d2 < rr2 * rr2) { const d = Math.sqrt(d2) || 0.001, push = rr2 - d; o.x += (dx / d) * push; o.z += (dz / d) * push; }
    }
    const w = walkAt(o.x, o.z);
    if (w < r * 0.8) {
      const e = 0.5, gx = walkAt(o.x + e, o.z) - walkAt(o.x - e, o.z), gz = walkAt(o.x, o.z + e) - walkAt(o.x, o.z - e), gl2 = Math.hypot(gx, gz) || 1;
      const push = Math.min(0.6, r * 0.8 - w); o.x += (gx / gl2) * push; o.z += (gz / gl2) * push;
    }
  }
  function moveBody(o, dx, dz, r) {
    const nx = o.x + dx, nz = o.z + dz;
    if (walkAt(nx, nz) >= r * 0.8) { o.x = nx; o.z = nz; }
    else if (walkAt(nx, o.z) >= r * 0.8) o.x = nx;
    else if (walkAt(o.x, nz) >= r * 0.8) o.z = nz;
    resolve(o, r);
  }
  const addCol = (x, z, r, h = 3, on = true) => { const c = { x, z, r, h, on }; cols.push(c); return c; };

  function chunkOf(x, z) { const cx = clamp(Math.floor((x + HALF) / CSZ), 0, CH - 1), cz = clamp(Math.floor((z + HALF) / CSZ), 0, CH - 1); return chunkB[cz * CH + cx]; }
  // place a decoration: builder transform at (x, ground, z)
  function put(x, z, yaw, s, fn, colR = 0, colH = 3, sy = s, dy = 0) {
    const b = chunkOf(x, z); b.at(x, heightAt(x, z) + dy, z, yaw, s, sy, s); b.base.set(b.m); b.sway = 0; fn(b); b.sway = 0;
    if (colR) addCol(x, z, colR * s, colH);
  }
  const SCAT = { k: 1, tries: 30, reg: null }; // on the open planet: more of everything, each biome in its own region
  function scatter(n, minW, maxW, fn, tries = 30) {
    n = Math.round(n * SCAT.k); tries = Math.max(tries, SCAT.tries);
    for (let i = 0; i < n; i++) for (let k = 0; k < tries; k++) {
      const x = rr(-HALF + 4, HALF - 4), z = rr(-HALF + 4, HALF - 4), w = walkAt(x, z);
      if (w >= minW && w <= maxW && (!SCAT.reg || SCAT.reg(x, z))) { fn(x, z, w); break; }
    }
  }
  // keep decorations away from the key places of the zone
  let keep = [];
  const clear = (x, z, r) => { for (const k of keep) if (Math.hypot(x - k[0], z - k[1]) < k[2] + r) return false; return true; };

  function shipInto(b, x, z, yaw, broken) {
    // the ship is modelled in Blender (whole, or crashed with a wing torn off): here it is only placed, tilted when crashed
    const y = heightAt(x, z), tilt = broken ? 0.18 : 0, roll = broken ? -0.22 : 0, lift = broken ? 0.4 : 1.3;
    const m = mIdent(b.m); mT(m, x, y + lift, z); mRY(m, yaw); mRX(m, tilt); mRZ(m, roll);
    if (!liftShip()) b.model(broken ? RG.shipK : RG.ship); // the ship that will take off is drawn on its own
    for (let k = -2; k <= 2; k++) addCol(x + Math.sin(yaw) * k * 1.7, z + Math.cos(yaw) * k * 1.7, 1.8, 3);
    addCol(x + Math.cos(yaw) * 3.5, z - Math.sin(yaw) * 3.5, 1.2, 2); addCol(x - Math.cos(yaw) * 3.5, z + Math.sin(yaw) * 3.5, 1.2, 2);
  }

  // zone-specific scenery
  // the swamp: dead trees on the islands, reeds on the shores, lily pads and logs on the mud, spore mushrooms
  function swampDecor() {
    const rockA = hex(PAL.r1), rockB = hex(PAL.r2), H = (x, zz) => heightAt(x, zz), lv = Z.tide.mid;
    const rock = (b, seed, squash) => { mS(b.m, 1, squash, 1); mT(b.m, 0, -0.45, 0); b.model(RG["rock" + (seed & 3)], rockA, rockB); };
    scatter(Z.gorgo ? 8 : 40, 0.5, 14, (x, zz) => { if (!clear(x, zz, 2.5) || H(x, zz) < 1.0) return; const s = rr(0.8, 1.3); put(x, zz, rr(0, TAU), s, (b) => { b.sway = 0.03; b.model(RG.deadT, mixc(hex("#4a3e2e"), hex("#6a5a44"), R()), mixc(hex("#5a7a3a"), hex("#7a8a4a"), R())); }, 0.45, 4, s, -0.2); });
    scatter(Z.gorgo ? 20 : 50, -9, -1.2, (x, zz) => { if (H(x, zz) > -1.2) return; const s = rr(0.9, 1.5); put(x, zz, rr(0, TAU), s, (b) => b.model(RG.deadT, hex("#3a3226"), hex("#4a6a2a")), 0, 0, s, -0.5); });
    scatter(Z.gorgo ? 40 : 160, -3, 3, (x, zz) => { const h = H(x, zz); if (h > lv + 0.5 || h < lv - 1.2 || !clear(x, zz, 1)) return; put(x, zz, rr(0, TAU), rr(0.8, 1.3), (b) => { b.sway = 0.5; b.model(RG.reeds); }); });
    scatter(Z.gorgo ? 40 : 120, -9, -0.5, (x, zz) => { const h = H(x, zz); if (h > lv - 0.4 || h < -4) return; const s = rr(0.6, 1.4); put(x, zz, rr(0, TAU), s, (b) => b.model(RG.lily), 0, 0, s, lv + 0.04 - h); });
    scatter(Z.gorgo ? 6 : 24, -2, 2, (x, zz) => { const h = H(x, zz); if (h > lv + 0.3 || h < lv - 1.5 || !clear(x, zz, 2)) return; const s = rr(0.8, 1.3); put(x, zz, rr(0, TAU), s, (b) => b.model(RG.log), 0, 0, s, lv - 0.15 - h); });
    scatter(Z.gorgo ? 8 : 50, 0.5, 14, (x, zz) => { if (!clear(x, zz, 1.5) || H(x, zz) < 0.8) return; const c = R() < 0.5 ? hex("#e8e0c0") : hex("#c8a8d8"); put(x, zz, rr(0, TAU), rr(0.7, 1.4), (b) => { b.sway = 0.05; b.model(RG.spore, c); }); });
    scatter(Z.gorgo ? 10 : 30, -1, 3, (x, zz) => { if (!clear(x, zz, 2)) return; const s = rr(0.5, 1.2); put(x, zz, rr(0, TAU), s, (b) => rock(b, (R() * 1000) | 0, rr(0.5, 0.9)), 0.85, 2, s, -0.2); });
    scatter(Z.gorgo ? 60 : 220, 0.3, 14, (x, zz) => { if (H(x, zz) < lv + 0.15) return; put(x, zz, rr(0, TAU), rr(0.6, 1.2), (b) => { b.sway = 0.9; const c = mixc(hex("#5a7a2a"), hex("#8a9a3a"), R()); b.tri(-0.25, 0, 0, 0.25, 0, 0, rr(-0.1, 0.1), rr(0.3, 0.6), 0.05, c); b.tri(0, 0, -0.25, 0, 0, 0.25, 0.05, rr(0.3, 0.6), rr(-0.1, 0.1), c); }); });
  }
  function seaDecor() {
    const rockA = hex(PAL.r1), rockB = hex(PAL.r2);
    const rock = (b, seed, squash) => { mS(b.m, 1, squash, 1); mT(b.m, 0, -0.45, 0); b.model(RG["rock" + (seed & 3)], rockA, rockB); };
    const H = (x, zz) => heightAt(x, zz);
    const leafs = [hex("#3a9a5a"), hex("#58b860"), hex("#2a8a6a")], trunk = hex("#9a7a5a");
    // palms and rocks on the islands, kelp in the shallows, corals along the sandbars, rocks breaking the surface
    scatter(Z.lev ? 10 : 46, 0.5, 14, (x, zz) => { if (!clear(x, zz, 2.5) || H(x, zz) < 1.3) return; put(x, zz, rr(0, TAU), rr(0.8, 1.25), (b) => { b.sway = 0.12; b.model(RG.palm, leafs[(R() * 3) | 0], trunk); }, 0.35, 5); });
    scatter(Z.lev ? 14 : 40, -1, 3, (x, zz) => { if (!clear(x, zz, 2)) return; const s = rr(0.5, 1.3); put(x, zz, rr(0, TAU), s, (b) => rock(b, (R() * 1000) | 0, rr(0.5, 0.9)), 0.85, 2, s, -0.2); });
    scatter(Z.lev ? 30 : 70, -9, -1.5, (x, zz) => { const h = H(x, zz); if (h > -0.6 || h < -6) return; const s = rr(2, 4.5); put(x, zz, rr(0, TAU), s, (b) => rock(b, (R() * 1000) | 0, rr(0.6, 1.4)), 0, 0, s, -0.5); });
    scatter(Z.lev ? 70 : 120, -8, -0.5, (x, zz) => { const h = H(x, zz); if (h > -1.8 || h < -6) return; const n = 2 + ((R() * 3) | 0); for (let i = 0; i < n; i++) put(x + rr(-0.8, 0.8), zz + rr(-0.8, 0.8), rr(0, TAU), clamp(-h / 3.6, 0.45, 1.3) * rr(0.75, 1), (b) => { b.sway = 0.45; b.model(RG.kelp, mixc(hex("#4a8a3a"), hex("#8a9a3a"), R()), hex("#3a5a2a")); }); });
    const corA = [hex("#ff7a9a"), hex("#ffb060"), hex("#7af0e0"), hex("#c890ff")];
    scatter(Z.lev ? 50 : 120, -5, 2, (x, zz) => { const h = H(x, zz); if (h > 0.4 || h < -3 || !clear(x, zz, 1.2)) return; const c = corA[(R() * 4) | 0]; const fan = R() < 0.3; put(x, zz, rr(0, TAU), fan ? rr(0.45, 0.8) : rr(0.6, 1.3), (b) => { if (fan) b.model(RG.coral1, null, mixc(c, [1, 1, 1], 0.25)); else b.model(RG.coral0, c); }); });
    // grass tufts on the islands
    scatter(Z.lev ? 40 : 200, 0.5, 14, (x, zz) => { if (H(x, zz) < 1.5) return; put(x, zz, rr(0, TAU), rr(0.6, 1.2), (b) => { b.sway = 0.9; const c = mixc(hex("#5aa860"), hex("#a0c060"), R()); b.tri(-0.25, 0, 0, 0.25, 0, 0, rr(-0.1, 0.1), rr(0.3, 0.6), 0.05, c); b.tri(0, 0, -0.25, 0, 0, 0.25, 0.05, rr(0.3, 0.55), rr(-0.1, 0.1), c); }); });
  }
  // the plateaus of Brontea: spires and antenna trees of metal, broken plating, blue crystals, the canopies
  function stormDecor() {
    const p = PAL, rockA = hex(p.r1), rockB = hex(p.r2), cop = hex("#b86a3a"), metal = hex("#7a7e8a"), crA = hex("#8ae8ff"), crB = hex("#c8a0ff");
    const rock = (b, seed, cA, cB, squash, r = 1, sink = 0.45) => { mS(b.m, r, r * squash, r); mT(b.m, 0, -sink, 0); b.model(RG["rock" + (seed & 3)], cA, cB); };
    scatter(26, -0.5, 2.5, (x, zz) => { if (!clear(x, zz, 2)) return; const s = rr(0.6, 1.5); put(x, zz, rr(0, TAU), s, (b) => rock(b, (R() * 1000) | 0, rockA, rockB, rr(0.5, 0.9)), 0.85, 2, s, -0.2); });
    scatter(40, -6, -1, (x, zz) => { const s = rr(2, 4.5); put(x, zz, rr(0, TAU), s, (b) => rock(b, (R() * 1000) | 0, rockA, rockB, rr(0.6, 1.1)), 0, 0, s, -0.5); });
    scatter(Z.nembo ? 30 : 64, -8, -0.8, (x, zz) => { const s = rr(0.8, 1.7); put(x, zz, rr(0, TAU), s, (b) => { b.m = mRZ(mRX(b.m, rr(-0.15, 0.15)), rr(-0.15, 0.15)); b.model(RG.spire, mixc(metal, rockA, R() * 0.6), cop); }, 0, 0, s, -0.3); });
    scatter(Z.nembo ? 0 : 10, 2, 9, (x, zz) => { if (!clear(x, zz, 2.5)) return; const s = rr(0.55, 0.85); put(x, zz, rr(0, TAU), s, (b) => b.model(RG.spire, metal, cop), 1.0, 6, s, -0.2); });
    scatter(Z.nembo ? 10 : 40, -2, 1.2, (x, zz) => { if (!clear(x, zz, 1.5)) return; const s = rr(0.8, 1.3); put(x, zz, rr(0, TAU), s, (b) => { b.sway = 0.04; b.model(RG.coilT, metal, R() < 0.5 ? crA : crB); }, 0.3, 3, s); });
    scatter(Z.nembo ? 16 : 50, 0.5, 14, (x, zz) => { if (!clear(x, zz, 1.6)) return; const s = rr(0.7, 1.2); put(x, zz, rr(0, TAU), s, (b) => b.model(RG.plate, mixc(metal, rockB, R() * 0.5), cop), 0, 0, s, -0.15); });
    scatter(36, -6, -0.5, (x, zz) => { const n = 2 + ((R() * 3) | 0), col = R() < 0.6 ? crA : crB; for (let i = 0; i < n; i++) put(x + rr(-1, 1), zz + rr(-1, 1), rr(0, TAU), rr(1.2, 2.6), (b) => { b.m = mRZ(mRX(b.m, rr(-0.35, 0.35)), rr(-0.35, 0.35)); mS(b.m, 1, 1, 1); b.model(RG["crys" + (i & 1)], col); }, 0, 0, rr(1.2, 2.6), -0.2); });
    scatter(160, 0.3, 14, (x, zz) => put(x, zz, rr(0, TAU), rr(0.5, 1), (b) => { b.sway = 0.6; const c = mixc(hex("#5a6a8a"), hex("#8a8aa8"), R()); b.tri(-0.2, 0, 0, 0.2, 0, 0, rr(-0.1, 0.1), rr(0.25, 0.5), 0.05, c); b.tri(0, 0, -0.2, 0, 0, 0.2, 0.05, rr(0.25, 0.5), rr(-0.1, 0.1), c); }));
    for (const q of Z.shelters || []) put(q[0], q[1], q[2], 1, (b) => b.model(RG.shelter, metal, cop));
  }
  function decorate(z = ZI) {
    if (Z.sky) { skyDecor(); return; }
    if (Z.sea) { if (Z.swamp) swampDecor(); else seaDecor(); return; }
    if (Z.storm) { stormDecor(); return; }
    if (Z.dune) { duneDecor(); return; }
    if (Z.crystal) { crystalDecor(); return; }
    if (Z.faro) { faroDecor(); return; }
    if (Z.arena) { arenaDecor(); return; }
    const p = PAL;
    const crysA = hex(z === 2 ? "#7ad8ff" : z === 4 ? "#ff5a5a" : "#4ff0e0"), crysB = hex(z === 2 ? "#c8f0ff" : z === 4 ? "#ffa040" : "#ff6ad5");
    const rockA = hex(p.r1), rockB = hex(p.r2);
    // the scenery pieces are modelled in Blender (see tools/vesper-modelli/scenario.py): here they are only placed and coloured
    const rock = (b, seed, cA, cB, squash, r = 1, sink = 0.45) => { mS(b.m, r, r * squash, r); mT(b.m, 0, -sink, 0); b.model(RG["rock" + (seed & 3)], cA, cB); };
    const crys = (b, col, k, sx = 1, sy = 1) => { mS(b.m, sx, sy, sx); b.model(RG["crys" + (k & 1)], col); };
    // boulders inside and at the edge of the walkable ground
    scatter(z === 2 ? 26 : 34, -0.5, 2.5, (x, zz) => { if (!clear(x, zz, 2)) return; const s = rr(0.6, 1.6); put(x, zz, rr(0, TAU), s, (b) => rock(b, (R() * 1000) | 0, rockA, rockB, rr(0.5, 0.9)), 0.85, 2, s, -0.2); });
    scatter(40, -6, -1, (x, zz) => { const s = rr(2, 4.5); put(x, zz, rr(0, TAU), s, (b) => rock(b, (R() * 1000) | 0, rockA, rockB, rr(0.6, 1.1)), 0, 0, s, -0.5); });
    if (z === 0 || z === 4 || z === 2) {
      // crystal formations on the slopes and a few in the open
      scatter(z === 2 ? 70 : 46, -7, -0.6, (x, zz) => {
        const n = 2 + ((R() * 4) | 0), big = rr(1.2, z === 2 ? 2.2 : 3.2), col = R() < 0.55 ? crysA : crysB;
        for (let i = 0; i < n; i++) put(x + rr(-1, 1), zz + rr(-1, 1), rr(0, TAU), big * rr(0.5, 1), (b) => { b.m = mRZ(mRX(b.m, rr(-0.35, 0.35)), rr(-0.35, 0.35)); crys(b, col, i); }, 0, 0, big * rr(0.5, 1), -0.2);
      });
      scatter(z === 2 ? 30 : 14, 1, 6, (x, zz) => { if (!clear(x, zz, 2)) return; const s = rr(0.6, 1.3), col = R() < 0.5 ? crysA : crysB; for (let i = 0; i < 3; i++) put(x + rr(-0.6, 0.6), zz + rr(-0.6, 0.6), rr(0, TAU), s * rr(0.6, 1), (b) => { b.m = mRZ(mRX(b.m, rr(-0.4, 0.4)), rr(-0.4, 0.4)); crys(b, col, i, 0.86, 0.75); }); addCol(x, zz, 0.7 * s, 2); });
    }
    if (z === 0) {
      // tube plants with glowing tips, little tufts
      scatter(60, 0.5, 9, (x, zz) => { if (!clear(x, zz, 1)) return; const n = 3 + ((R() * 4) | 0); for (let i = 0; i < n; i++) put(x + rr(-0.5, 0.5), zz + rr(-0.5, 0.5), 0, 1, (b) => { b.sway = 0.35; const h = rr(0.5, 1.4); b.m = mRZ(mRX(b.m, rr(-0.3, 0.3)), rr(-0.3, 0.3)); mS(b.m, 0.8 + 0.2 * h, h, 0.8 + 0.2 * h); b.model(RG.tube); }); });
      scatter(150, 0.3, 12, (x, zz) => { put(x, zz, rr(0, TAU), rr(0.6, 1.2), (b) => { b.sway = 0.9; const c = mixc(hex("#e8986a"), hex("#ffc070"), R()); b.tri(-0.25, 0, 0, 0.25, 0, 0, rr(-0.1, 0.1), rr(0.3, 0.6), 0.05, c); b.tri(0, 0, -0.25, 0, 0, 0.25, 0.05, rr(0.3, 0.55), rr(-0.1, 0.1), c); }); });
      // natural arches over the paths
      for (const a of Z.open ? [] : [[-10, 8, 0.9], [6, -38, 0.2], [-12, -14, 2.2]]) {
        const [ax, az, yaw] = a, c = Math.cos(yaw), s = Math.sin(yaw);
        for (const sd of [-1, 1]) put(ax + c * 5 * sd, az - s * 5 * sd, 0, 1, (b) => { rock(b, 77 + sd, rockA, rockB, 3.5, 1.3); }, 1.2, 5, 1);
        put(ax, az, yaw, 1, (b) => { b.at(ax, heightAt(ax, az) + 6.2, az, yaw, 6.5, 1.1, 1.6, 0, 0); rock(b, 98, rockB, rockA, 1, 1, 0.62); });
      }
    }
    if (z === 1) {
      // giant glowing mushrooms, small ones, ferns and bulbs
      const capC = [hex("#3ae8c0"), hex("#ff6ad5"), hex("#8a7aff")];
      const shroom = (x, zz, s, inside) => put(x, zz, rr(0, TAU), s, (b) => { b.sway = 0.03;
        const h = rr(3, 6), c = capC[(R() * 3) | 0];
        b.rel(0, 0, 0, 0, 1, h, 1); b.model(RG.shroomS);
        b.rel(0, h, 0, rr(0, TAU)); b.model(RG.shroomC, c, mixc(c, [0.1, 0.05, 0.2], 0.6));
      }, inside ? 0.5 : 0, 6);
      scatter(40, -7, -0.5, (x, zz) => shroom(x, zz, rr(1, 2.2), false));
      scatter(10, 2, 7, (x, zz) => { if (clear(x, zz, 3)) shroom(x, zz, rr(0.7, 1.1), true); });
      scatter(120, 0.2, 10, (x, zz) => { if (!clear(x, zz, 1)) return; const n = 2 + ((R() * 3) | 0), c = capC[(R() * 3) | 0]; for (let i = 0; i < n; i++) put(x + rr(-0.6, 0.6), zz + rr(-0.6, 0.6), rr(0, TAU), rr(0.6, 1.4), (b) => { b.sway = 0.25; mS(b.m, 0.85, 0.85, 0.85); b.model(RG.mush, c, mixc(c, [0.2, 0.1, 0.2], 0.5)); }); });
      scatter(160, 0, 14, (x, zz) => put(x, zz, rr(0, TAU), rr(0.7, 1.5), (b) => { b.sway = 0.55; b.model(RG.fern, mixc(hex("#1a6a5a"), hex("#2a8a6a"), R())); }));
      scatter(40, 0.5, 9, (x, zz) => { if (!clear(x, zz, 1)) return; put(x, zz, rr(0, TAU), rr(0.8, 1.3), (b) => { b.sway = 0.35; b.model(RG.bulb); }); });
    }
    if (z === 2) {
      // ice cave: stalagmites, ice crystals, frozen pools; stalactites hang from the ceiling
      scatter(70, -5, 1.5, (x, zz) => { if (!clear(x, zz, 1.5)) return; const s = rr(0.6, 1.6); put(x, zz, rr(0, TAU), s, (b) => { const c = mixc(rockA, hex("#9ec8e0"), 0.4); mS(b.m, 1, rr(2, 4.5), 1); b.model(RG.stal, c, mixc(c, hex("#e0f8ff"), 0.5)); }, 0.6, 4); });
      if (ceilOn) scatter(110, -8, 0, (x, zz) => { const c = ceilAt(x, zz); const b = chunkOf(x, zz); b.at(x, c + 0.3, zz, rr(0, TAU), rr(0.6, 1.8), rr(0.8, 2.2), rr(0.6, 1.8), Math.PI); const ic = mixc(rockB, hex("#bfe4ff"), 0.35); mS(b.m, 0.86, rr(2, 4), 0.86); b.model(RG.stal, ic, mixc(ic, hex("#e0f8ff"), 0.5)); });
      if (ceilOn) scatter(260, -4, 8, (x, zz) => { const c = ceilAt(x, zz); const b = chunkOf(x, zz); b.at(x, c + 0.2, zz, rr(0, TAU), rr(0.3, 0.8), rr(0.6, 1.6), rr(0.3, 0.8), Math.PI); b.prism(0.5, 0, rr(1.5, 3), 5, R() < 0.25 ? hex("#9adcff") : mixc(rockB, hex("#9ec8e0"), 0.3), R() < 0.25 ? 0.6 : 0); });
      scatter(12, 2, 8, (x, zz) => { if (!clear(x, zz, 3)) return; put(x, zz, rr(0, TAU), rr(1.5, 3), (b) => b.prism(1, 1, 0.06, 7, hex("#c8f0ff"), 0.25, 0.02)); });
    }
    if (z === 3) {
      // pillars, walls, alien trees, plants
      const stone = hex("#c8b090"), stoneD = hex("#a08868");
      const pillar = (x, zz, h, broken) => put(x, zz, rr(0, 1), 1, (b) => {
        const y = heightAt(x, zz), yw = rr(0, 1); b.model(RG.colB);
        b.at(x, y + 0.5, zz, yw, 1, h, 1); b.model(RG.colS); b.at(x, y + 0.5 + h, zz, yw); b.model(broken ? RG.colX : RG.colT);
      }, 0.8, h + 1);
      if (Z.open) scatter(30, 0.5, 12, (x, zz) => { if (clear(x, zz, 2)) { const br = R() < 0.55; pillar(x, zz, br ? rr(1.5, 3.5) : rr(4.5, 6.5), br); } });
      if (!Z.open) for (let i = 0; i < 12; i++) { const a = (i / 12) * TAU + 0.26, x = Math.cos(a) * 15.5, zz = 18 + Math.sin(a) * 15.5; if (Math.abs(x) < 5 && (zz > 28 || zz < 8)) continue; pillar(x, zz, i % 3 === 1 ? rr(1.5, 3) : 6, i % 3 === 1); }
      if (!Z.open) for (let i = 0; i < 4; i++) for (const s of [-1, 1]) pillar(s * 5.4, 46 - i * 6, i === 2 ? 2.5 : 5.5, i === 2);
      if (!Z.open) for (let i = 0; i < 3; i++) for (const s of [-1, 1]) pillar(s * 4.6, -10 - i * 7, 6, false);
      // the small shrines of the open planet: a ring of old pillars, open towards the way in
      if (Z.open && Z.shrines) for (const q of Z.shrines) for (let i = 0; i < 7; i++) { const a = q.yaw + ((i + 1) / 8) * TAU; pillar(q.x + Math.sin(a) * 6.4, q.z + Math.cos(a) * 6.4, i % 3 === 1 ? rr(1.5, 2.8) : rr(3.8, 5), i % 3 === 1); }
      // sanctuary walls
      if (!Z.open) for (let i = 0; i < 14; i++) { const a = (i / 14) * TAU, x = Math.cos(a) * 14.5, zz = -38 + Math.sin(a) * 14.5; if (zz > -28 && Math.abs(x) < 6) continue; put(x, zz, -a, 1, (b) => { mS(b.m, 1, rr(3, 6) / 1.5, 1); b.model(RG.wall); }, 1.6, 5); }
      // the arch at the entrance
      if (!Z.open) put(0, 33, 0, 1, (b) => b.model(RG.gate));
      scatter(30, -6, -0.8, (x, zz) => put(x, zz, rr(0, TAU), rr(1, 1.8), (b) => { b.sway = 0.05; const c = mixc(hex("#2a8a7a"), hex("#4ab08a"), R()); b.model(RG.tree, c, mixc(c, hex("#1a5a50"), 0.4)); }));
      scatter(60, -1, 4, (x, zz) => { if (!clear(x, zz, 1)) return; put(x, zz, rr(0, TAU), rr(1, 2.4), (b) => b.model(RG.block, R() < 0.5 ? stone : stoneD, hex("#8a7050"))); });
      scatter(220, 0.3, 14, (x, zz) => put(x, zz, rr(0, TAU), rr(0.6, 1.3), (b) => { b.sway = 0.9; const c = mixc(hex("#4a9a6a"), hex("#a0b050"), R()); b.tri(-0.25, 0, 0, 0.25, 0, 0, rr(-0.1, 0.1), rr(0.3, 0.6), 0.05, c); b.tri(0, 0, -0.25, 0, 0, 0.25, 0.05, rr(0.3, 0.55), rr(-0.1, 0.1), c); }));
    }
    if (z === 4) {
      scatter(36, -6, -0.5, (x, zz) => { const n = 2 + ((R() * 3) | 0); for (let i = 0; i < n; i++) put(x + rr(-1, 1), zz + rr(-1, 1), rr(0, TAU), rr(1.2, 2.8), (b) => { b.m = mRZ(mRX(b.m, rr(-0.4, 0.4)), rr(-0.4, 0.4)); crys(b, R() < 0.6 ? crysA : crysB, i); }, 0, 0, 1, -0.2); });
      scatter(30, 1, 20, (x, zz) => { if (!clear(x, zz, 2)) return; put(x, zz, rr(0, TAU), rr(0.4, 0.9), (b) => rock(b, (R() * 99) | 0, hex("#2a1a1a"), hex("#5a2a20"), 0.6)); });
    }
  }
  // the sea of Nerea: a grid at y = 0 that the game lifts to the level of the tide; each vertex keeps the height
  // of the ground below it (in the red channel), so the shader knows how deep the water is: foam on the shore
  let waterMesh = null;
  function buildWater() {
    if (waterMesh && waterMesh.vbo) gl.deleteBuffer(waterMesh.vbo);
    waterMesh = null; if (!Z.sea) return;
    const v = [], enc = (h) => clamp((h + 20) / 40, 0, 1);
    const vert = (x, z, h) => v.push(x, 0, z, 0, 1, 0, enc(h), 0, 0, 0);
    const S = 2, E = HALF;
    for (let z = -E; z < E; z += S) for (let x = -E; x < E; x += S) {
      const a = heightAt(x, z), b = heightAt(x + S, z), c = heightAt(x + S, z + S), d = heightAt(x, z + S);
      if (Math.min(a, b, c, d) > 4) continue;
      vert(x, z, a); vert(x, z + S, d); vert(x + S, z + S, c); vert(x, z, a); vert(x + S, z + S, c); vert(x + S, z, b);
    }
    // a wide skirt of open sea out to the horizon
    const F = 900, sk = [[-F, -F, F, -E], [-F, E, F, F], [-F, -E, -E, E], [E, -E, F, E]];
    for (const [x0, z0, x1, z1] of sk) { vert(x0, z0, -20); vert(x0, z1, -20); vert(x1, z1, -20); vert(x0, z0, -20); vert(x1, z1, -20); vert(x1, z0, -20); }
    const vbo = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, vbo); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(v), gl.STATIC_DRAW);
    waterMesh = { vbo, n: v.length / STRIDE };
  }
  // the tide: up and down with a slow sine; the Leviathan can push it higher
  const SEA = { lv: -99, t: 0, mid: 0, amp: 0, T: 40, add: 0, addK: 0, rising: false, warned: 0 };
  function startTide() {
    const td = Z.tide || { mid: -99, amp: 0, T: 40 };
    SEA.mid = td.mid; SEA.amp = td.amp; SEA.T = td.T; SEA.t = td.T * 0.75; SEA.add = 0; SEA.addK = 0; SEA.warned = 0;
    SEA.lv = Z.sea ? td.mid + td.amp * Math.sin((SEA.t / SEA.T) * TAU) : -99;
  }
  const tideK = () => (SEA.amp > 0 ? clamp((SEA.lv - (SEA.mid - SEA.amp)) / (2 * SEA.amp + SEA.addK), 0, 1) : 0);
  function updateTide(dt) {
    if (!Z.sea) { SEA.lv = -99; return; }
    SEA.t += dt; SEA.addK = damp(SEA.addK, SEA.add, 0.5, dt);
    const ph = (SEA.t / SEA.T) * TAU, prev = SEA.lv;
    SEA.lv = SEA.mid + SEA.amp * Math.sin(ph) + SEA.addK;
    const rising = Math.cos(ph) > 0;
    if (rising !== SEA.rising && state === "play" && !Z.lev && !Z.swamp) {
      SEA.rising = rising; SEA.warned++;
      if (SEA.warned > 1 && SEA.warned < 6) say(rising ? "La marea sta salendo: i banchi di sabbia finiranno sott'acqua." : "La marea scende: i banchi di sabbia tornano fuori.");
    }
    SEA.rising = rising;
    // the sea breathes: spray where the waves break on the shore near the astronaut
    if (Math.random() < 0.5) {
      const a = fr(0, TAU), r = fr(3, 16), x = P.x + Math.cos(a) * r, z = P.z + Math.sin(a) * r, d = SEA.lv - heightAt(x, z);
      if (d > 0 && d < 0.35) emit(x, SEA.lv + 0.05, z, fr(-0.5, 0.5), fr(0.6, 1.6), fr(-0.5, 0.5), 0.7, 0.3, 0.9, 1, 1, 0.6, 0, 4);
    }
    return prev;
  }
  const waterDepth = (x, z) => SEA.lv - heightAt(x, z);
  // far scenery: a ring of mesas or spires beyond the cliffs
  function buildFar() {
    const b = mb.reset(), c = hex(PAL.far), c2 = mixc(c, [0, 0, 0], 0.3);
    if (Z.cave) return mesh(() => {});
    for (let i = 0; i < 34; i++) {
      const a = (i / 34) * TAU + rr(-0.05, 0.05), d = rr(HALF + 23, HALF + 68) * (Z.open ? 1.05 : 1), x = Math.cos(a) * d, z = Math.sin(a) * d, s = rr(8, 22) * (Z.open ? 1.8 : 1);
      b.at(x, -2, z, rr(0, TAU), s, s * rr(0.8, 2.2), s);
      if (ZI === 1) { b.prism(0.12, 0.08, 1, 6, c2); b.at(x, -2 + s * 2, z, 0, s * 0.9, s * 0.5, s * 0.9); b.sphere(1, 0.6, 1, 8, 3, mixc(c, hex("#3a1a5a"), 0.4), 0.3, 0, i, 0, null, true); }
      else if (ZK === 4) b.prism(1, 0.12, 1.4, 6, c2, 0, 0, rr(0, 1), c);
      else if (Z.sky) { b.at(x, rr(-8, 20), z, rr(0, TAU), s * 0.55, s * rr(0.4, 0.6), s * 0.55); b.model(RG.skyRk, mixc(c, hex(PAL.r1), 0.4)); }
      else if (Z.sea) { b.at(x, -9, z, rr(0, TAU), s * 0.55, s * rr(0.9, 2.4), s * 0.55); b.prism(1, 0.7, 1, 7, c, 0, 0, rr(0, 1), mixc(c, [1, 1, 1], 0.15)); b.at(x, -9 + s * 0.9, z, rr(0, TAU), s * 0.9, s * 0.25, s * 0.9); b.sphere(1, 1, 1, 7, 3, mixc(hex(PAL.top), c, 0.5), 0, 0.3, i, 0, null, true); }
      else { b.prism(1, 0.75, 0.8, 7, c, 0, 0, rr(0, 1), mixc(c, [1, 1, 1], 0.15)); b.at(x, -2 + s * 0.8 * rr(0.8, 2.2), z, rr(0, TAU), s * 0.7, s * 0.4, s * 0.7); }
    }
    return b.upload();
  }

  function buildTerrain() {
    const p = PAL, g1 = hex(p.g1), g2 = hex(p.g2), top = hex(p.top), r1 = hex(p.r1), r2 = hex(p.r2);
    const tcolP = (x, y, z, ny, g1, g2, top, r1, r2, low) => {
      const g = fbm(x * 0.09, z * 0.09, Z.seed + 33);
      if (ny > 0.8 && y < low) return mixc(g1, g2, smooth(0.35, 0.65, g));
      if (ny > 0.82) return mixc(top, g1, g * 0.5);
      return mixc(r1, r2, (Math.sin(y * 1.25 + g * 3) + 1) / 2);
    };
    const BP = BIO.map((b) => { const q = ZONES[b.z].pal; return [hex(q.g1), hex(q.g2), hex(q.top), hex(q.r1), hex(q.r2)]; });
    const bed = hex(p.bed || "#2a5a66");
    const seaCol = (x, y, z, ny) => {
      const g = fbm(x * 0.09, z * 0.09, Z.seed + 33);
      if (ny < 0.72) return mixc(r1, r2, (Math.sin(y * 1.25 + g * 3) + 1) / 2);
      if (y < -1.2) return mixc(bed, g2, clamp(smooth(-5, -1.2, y) * 0.55 + g * 0.2, 0, 1));
      if (y < 1.4) return mixc(g2, g1, clamp(smooth(-0.6, 1.0, y) * (0.7 + g * 0.3), 0, 1));
      return mixc(g1, top, clamp(smooth(1.4, 2.0, y) * (0.6 + g * 0.5), 0, 1));
    };
    const tcol = (x, y, z, ny) => {
      if (Z.sea) return seaCol(x, y, z, ny);
      if (!Z.open) return tcolP(x, y, z, ny, g1, g2, top, r1, r2, 2.2);
      // on the open planet the ground is a blend of the biomes; the plains lie at many heights, so the "low ground" follows the walk map
      const w = bioW(x, z), c = [0, 0, 0], low = walkAt(x, z) > 0 ? 999 : -999;
      for (let k = 0; k < 5; k++) { if (w[k] < 0.02) continue; const b = BP[k], q = tcolP(x, y, z, ny, b[0], b[1], b[2], b[3], b[4], low); c[0] += q[0] * w[k]; c[1] += q[1] * w[k]; c[2] += q[2] * w[k]; }
      return c;
    };
    const V = (i, j) => [i * CELL - HALF, HG[j * NV + i], j * CELL - HALF];
    // per grid point: a smooth normal and how open to the sky it is (hollows and the foot of the cliffs get darker)
    const hg = (i, j) => HG[clamp(j, 0, NV - 1) * NV + clamp(i, 0, NV - 1)];
    const SN = new Float32Array(NV * NV * 3), AO = new Float32Array(NV * NV);
    for (let j = 0; j < NV; j++) for (let i = 0; i < NV; i++) {
      const dx = (hg(i + 1, j) - hg(i - 1, j)) / (2 * CELL), dz = (hg(i, j + 1) - hg(i, j - 1)) / (2 * CELL), l = Math.hypot(dx, 1, dz), o = (j * NV + i) * 3;
      SN[o] = -dx / l; SN[o + 1] = 1 / l; SN[o + 2] = -dz / l;
      const h0 = hg(i, j); let occ = 0;
      for (let k = 0; k < 8; k++) {
        const a = (k / 8) * TAU, ca = Math.cos(a), sa = Math.sin(a); let best = 0;
        for (const r of [1, 2, 4]) { const t = (hg(Math.round(i + ca * r), Math.round(j + sa * r)) - h0) / (r * CELL); if (t > best) best = t; }
        occ += best / Math.sqrt(1 + best * best);
      }
      AO[j * NV + i] = clamp(1 - (occ / 8) * 0.75, 0.5, 1);
    }
    const soften = (B, ny0) => { // the last triangle written: normals up, blended with the smooth ones, occlusion on the colour
      const v = B.v, o0 = v.length - 30, sg = ny0 < 0 ? -1 : 1;
      for (let o = o0; o < v.length; o += 10) {
        const gi = clamp(Math.round((v[o] + HALF) / CELL), 0, NV - 1), gj = clamp(Math.round((v[o + 2] + HALF) / CELL), 0, NV - 1), g = gj * NV + gi;
        let nx = v[o + 3] * sg * 0.45 + SN[g * 3] * 0.55, ny = v[o + 4] * sg * 0.45 + SN[g * 3 + 1] * 0.55, nz = v[o + 5] * sg * 0.45 + SN[g * 3 + 2] * 0.55; const l = Math.hypot(nx, ny, nz) || 1;
        v[o + 3] = nx / l; v[o + 4] = ny / l; v[o + 5] = nz / l; v[o + 6] *= AO[g]; v[o + 7] *= AO[g]; v[o + 8] *= AO[g];
      }
    };
    for (let j = 0; j < NG; j++) for (let i = 0; i < NG; i++) {
      const a = V(i, j), b2 = V(i + 1, j), c = V(i + 1, j + 1), d = V(i, j + 1), cx = a[0] + 1, cz = a[2] + 1;
      const B = chunkOf(cx, cz); mIdent(B.m);
      const flip = (i + j) % 2 === 0;
      const tris = flip ? [[a, d, c], [a, c, b2]] : [[a, d, b2], [b2, d, c]];
      for (const t of tris) {
        const ux = t[1][0] - t[0][0], uy = t[1][1] - t[0][1], uz = t[1][2] - t[0][2], vx = t[2][0] - t[0][0], vy = t[2][1] - t[0][1], vz = t[2][2] - t[0][2];
        let ny = uz * vx - ux * vz; const l = Math.hypot(uy * vz - uz * vy, ny, ux * vy - uy * vx) || 1; ny = Math.abs(ny / l);
        const y = (t[0][1] + t[1][1] + t[2][1]) / 3;
        B.tri(t[0][0], t[0][1], t[0][2], t[1][0], t[1][1], t[1][2], t[2][0], t[2][1], t[2][2], tcol(cx, y, cz, ny), -1);
        soften(B, B.v[B.v.length - 26]);
      }
    }
    if (ceilOn) {
      const cc1 = hex("#2a4462"), cc2 = hex("#18283a");
      for (let j = 0; j < NG; j++) for (let i = 0; i < NG; i++) {
        const q = (ii, jj) => [ii * CELL - HALF, CG[jj * NV + ii], jj * CELL - HALF];
        const a = q(i, j), b2 = q(i + 1, j), c = q(i + 1, j + 1), d = q(i, j + 1);
        const fl = Math.min(HG[j * NV + i], HG[j * NV + i + 1], HG[(j + 1) * NV + i], HG[(j + 1) * NV + i + 1]);
        if (Math.max(a[1], b2[1], c[1], d[1]) < fl) continue;
        if (Math.max(a[1], b2[1], c[1], d[1]) > 200) continue; // the open point of the roof
        const B = chunkOf(a[0] + 1, a[2] + 1); mIdent(B.m);
        const col = mixc(cc1, cc2, fbm(a[0] * 0.1, a[2] * 0.1, 5));
        B.tri(a[0], a[1], a[2], c[0], c[1], c[2], d[0], d[1], d[2], col); B.tri(a[0], a[1], a[2], b2[0], b2[1], b2[2], c[0], c[1], c[2], col);
      }
    }
  }

  function owGenerate() {
    const spot = (k, minW, far0, tries = 400) => {
      for (let t = 0; t < tries; t++) {
        const b = BIO[k], a = R() * TAU, d = Math.sqrt(R()) * b.r * 0.95, x = b.x + Math.cos(a) * d, z = b.zz + Math.sin(a) * d;
        if (Math.abs(x) > HALF - 20 || Math.abs(z) > HALF - 20) continue;
        if (walkAt(x, z) < minW || Math.hypot(x, z) < far0 || bioAt(x, z) !== k) continue;
        if (Z.sites.some((s) => Math.hypot(x - s.x, z - s.zz) < 12)) continue;
        return [x, z];
      }
      return null;
    };
    Z.beacons = [[7, 9]]; for (const s of Z.sites) Z.beacons.push([s.x + 7, s.zz + 7]);
    owVeins();
    Z.crystals = []; Z.rares = []; Z.groups = [];
    for (let k = 0; k < 5; k++) {
      for (let i = 0; i < (k === 0 ? 16 : 9); i++) { const q = spot(k, 2, 12); if (q) Z.crystals.push([q[0], q[1], 1 + ((R() * 3) | 0)]); }
      for (let i = 0; i < 2; i++) { const q = spot(k, 0.6, 30); if (q && walkAt(q[0], q[1]) < 3) Z.rares.push(q); else if (q) Z.rares.push(q); }
      const src = ZONES[BIO[k].z].groups.filter((g) => g.t);
      for (let i = 0; i < (k === 0 ? 5 : 6); i++) {
        const q = spot(k, 4, 38); if (!q || !src.length) continue;
        const g = src[(R() * src.length) | 0], gr = { id: `w${k}.${i}`, x: q[0], z: q[1], trig: 13, t: g.t };
        if (R() < 0.3) { const a = R() * TAU; gr.nest = [q[0] + Math.cos(a) * 6, q[1] + Math.sin(a) * 6]; }
        Z.groups.push(gr);
      }
    }
    // the swarm's nests to clear (they stay cleared) and the broken beacons on the ridges
    Z.nests = []; Z.broken = [];
    for (let k = 0; k < 5; k++) {
      const src = ZONES[BIO[k].z].groups.filter((g) => g.t);
      for (let i = 0; i < 2; i++) {
        const q = spot(k, 4, 45); if (!q || !src.length) continue;
        const g = src[(R() * src.length) | 0], t = {}; for (const ty in g.t) if (ty !== "nest") t[ty] = Math.max(1, Math.round(g.t[ty] * 0.7));
        const id = `n${k}.${i}`; Z.groups.push({ id, x: q[0], z: q[1], trig: 16, t, nest: [q[0], q[1]] }); Z.nests.push(id);
      }
    }
    for (const k of [0, 2, 3]) {
      let best = null, bh = -1e9;
      for (let t = 0; t < 60; t++) { const q = spot(k, 2, 40, 80); if (!q) continue; const h = heightAt(q[0], q[1]); if (h > bh) { bh = h; best = q; } }
      if (best) { Z.broken.push(Z.beacons.length); Z.beacons.push(best); }
    }
    // the animals: herds of grazers on the plains and the plateau, jellies floating over the jungle and the glaciers
    Z.herds = []; Z.jellies = [];
    for (const k of [0, 0, 0, 3, 3, 3, 4]) { const q = spot(k, 3, 25); if (q) Z.herds.push([q[0], q[1], 3 + ((R() * 3) | 0)]); }
    for (const k of [1, 1, 1, 2, 2, 2, 1, 2]) { const q = spot(k, 0, 25); if (q) Z.jellies.push([q[0], q[1], 2 + ((R() * 2) | 0)]); }
    owShrines();
  }
  // the small shrines scattered on the plateau of the ruins: open flat ground, away from the mission, the nests,
  // the beacons and each other. They have their own random numbers, so the rest of the planet stays where it was.
  function owShrines() {
    const r = mulberry(Z.seed * 31 + 7), b = BIO[3], far = (x, z, q, d) => Math.hypot(x - q[0], z - q[1]) < d;
    Z.shrines = [];
    for (let k = 0; k < 3; k++) {
      for (let t = 0; t < 600; t++) {
        const a = r() * TAU, d = (0.25 + 0.65 * Math.sqrt(r())) * b.r, x = b.x + Math.cos(a) * d, z = b.zz + Math.sin(a) * d;
        if (Math.abs(x) > HALF - 24 || Math.abs(z) > HALF - 24 || bioAt(x, z) !== 3) continue;
        let ok = walkAt(x, z) >= 6; // the whole shrine on walkable ground, and not on a slope
        for (let j = 0; ok && j < 8; j++) { const c = Math.cos(j * TAU / 8) * 6.5, s = Math.sin(j * TAU / 8) * 6.5; if (walkAt(x + c, z + s) < 2 || Math.abs(heightAt(x + c, z + s) - heightAt(x, z)) > 1.2) ok = false; }
        if (!ok || Z.sites.some((s) => Math.hypot(x - s.x, z - s.zz) < 26)) continue;
        if (Z.groups.some((g) => far(x, z, [g.x, g.z], 18)) || Z.beacons.some((q) => far(x, z, q, 12)) || Z.shrines.some((q) => far(x, z, [q.x, q.z], 34))) continue;
        Z.shrines.push({ k, x, z, yaw: Math.atan2(b.x - x, b.zz - z) + (r() - 0.5), g: (r() * 4) | 0 });
        break;
      }
    }
  }
