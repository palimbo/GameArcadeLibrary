  // ---------- characters with a skeleton ----------
  const BONES = new Float32Array(12 * 16), BONE1 = new Float32Array(16);
  const bone = (i, M) => BONES.set(M, i * 16);
  function drawSkin(rg, B, r, g, b, emit, spec) {
    if (!rg) return;
    const u = PSK.u, a = PSK.a;
    gl.uniformMatrix4fv(u.uB, false, B.subarray(0, rg.nb * 16)); gl.uniform4f(u.uTint, r, g, b, 1); gl.uniform1f(u.uEmit, emit); gl.uniform1f(u.uSpec, spec);
    gl.bindBuffer(gl.ARRAY_BUFFER, rg.vbo); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, rg.ibo);
    ap(a.aPos, 3, SK * 4, 0); ap(a.aPos1, 3, SK * 4, 12); ap(a.aNor, 3, SK * 4, 24); ap(a.aCol, 3, SK * 4, 36); ap(a.aEmi, 1, SK * 4, 48); ap(a.aBW, 3, SK * 4, 52);
    gl.drawElements(gl.TRIANGLES, rg.n, gl.UNSIGNED_SHORT, 0);
  }
  // the whole skeleton set with bone(); a piece moving with one matrix only
  const drawRig = (rg, r = 1, g = 1, b = 1, emit = 0, spec = 0) => drawSkin(rg, BONES, r, g, b, emit, spec);
  const drawRigid = (rg, M, r = 1, g = 1, b = 1, emit = 0, spec = 0) => { BONE1.set(M); drawSkin(rg, BONE1, r, g, b, emit, spec); };
  // the light, fog and camera of the frame, for one program
  function frameUniforms(prog) {
    const u = prog.u;
    gl.uniformMatrix4fv(u.uVP, false, VP);
    gl.uniform3fv(u.uSunDir, C3.sunDir); gl.uniform3fv(u.uSunCol, C3.sun); gl.uniform3fv(u.uSkyAmb, C3.skyAmb); gl.uniform3fv(u.uGndAmb, C3.gndAmb);
    gl.uniform3fv(u.uFogCol, C3.fog); gl.uniform3fv(u.uFogSun, C3.fogSun); gl.uniform1f(u.uFogDen, PAL.fogDen * (1 + storm.k * (Z.dune ? 3.2 : 1.6))); gl.uniform3f(u.uCam, cam.x, cam.y, cam.z); gl.uniform3fv(u.uSkyTop, C3.skyTop);
    gl.uniform4fv(u.uPL, PLv); gl.uniform3fv(u.uPLC, PLc);
    gl.uniform4f(u.uTorch, TP[0], TP[1], TP[2], torchOn); gl.uniform3f(u.uTorchDir, TD[0], TD[1], TD[2]);
    gl.uniform1f(u.uCut, 0); gl.uniform3f(u.uHead, P.x, P.y + 1.0, P.z);
    gl.uniform1f(u.uExp, FX.exp); gl.uniform2f(u.uRip, PAL.rip || 0, 3.2);
    gl.uniform3f(u.uWind, WIND[0], WIND[1], clock); gl.uniform4f(u.uFx, clock, 0, PAL.gloss || 0, lavaNow()); gl.uniform1f(u.uRim, prog === PSK ? 0.3 : 0);
    if (u.uWater) gl.uniform4f(u.uWater, SEA.lv, Z.sea ? 1 : 0, Z.lev ? 0.8 : Z.swamp ? 0.35 : 0.45, Z.swamp ? 1 : 0);
    const shOn = FX.sh && shadowsNow();
    gl.uniform4f(u.uShP, shOn ? 1 : 0, 1 / FX.shRes, 0.0006, 0.06);
    // the shadow map always sits on unit 0 (never the post picture, which may be the one being drawn)
    if (FX.on) { gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, FX.sh ? FX.shTex : null); gl.uniform1i(u.uShadow, 0); }
    if (shOn) gl.uniformMatrix4fv(u.uLVP, false, FX.LVP);
  }
  function useProgram(prog) {
    for (let i = 0; i < 8; i++) gl.disableVertexAttribArray(i);
    gl.useProgram(prog.p); for (const k in prog.a) if (prog.a[k] >= 0) gl.enableVertexAttribArray(prog.a[k]);
  }
  let torchOn = 0; const TP = [0, 0, 0], TD = [0, 0, 1];
  function pickLights() {
    // the four lights nearest to the player (plus a little weight for strength)
    for (let i = 0; i < nLI; i++) { const l = LI[i]; l.d = Math.hypot(l.x - P.x, l.z - P.z) - l.r * 0.6; }
    for (let k = 0; k < 4; k++) {
      let bi = -1, bd = 1e9; for (let i = 0; i < nLI; i++) if (LI[i].d < bd) { bd = LI[i].d; bi = i; }
      if (bi >= 0 && bd < 40) { const l = LI[bi]; PLv[k * 4] = l.x; PLv[k * 4 + 1] = l.y; PLv[k * 4 + 2] = l.z; PLv[k * 4 + 3] = l.r; PLc[k * 3] = l.c0; PLc[k * 3 + 1] = l.c1; PLc[k * 3 + 2] = l.c2; l.d = 1e9; }
      else { PLv[k * 4 + 3] = 0.001; PLc[k * 3] = PLc[k * 3 + 1] = PLc[k * 3 + 2] = 0; }
    }
  }
  // the sun shadows: none in the caves (there the "sun" is only the dim light from the cracks)
  let SHP = false;
  const shadowsNow = () => !Z.cave && PAL.sunK > 0.25;
  const LV = m4(), LO = m4();
  function shadowPass() {
    if (!FX.sh || !shadowsNow()) return;
    // a square of the ground around the astronaut, pushed a little ahead of the camera, seen from the sun
    const S = FX.S, fx0 = cam.tx - cam.x, fz0 = cam.tz - cam.z, fl0 = Math.hypot(fx0, fz0) || 1;
    const cx = P.x + fx0 / fl0 * S * 0.45, cz = P.z + fz0 / fl0 * S * 0.45, cy = heightAt(P.x, P.z), sd = C3.sunDir, D = 70;
    mLookAt(LV, cx + sd[0] * D, cy + sd[1] * D, cz + sd[2] * D, cx, cy, cz);
    mIdent(LO); LO[0] = 1 / S; LO[5] = 1 / S; LO[10] = -2 / 149; LO[14] = -151 / 149;
    mMul(FX.LVP, LO, LV);
    // snap to whole texels, so the shadow edges do not crawl while walking
    const L = FX.LVP, half = FX.shRes / 2, ox = L[12] * half, oy = L[13] * half;
    L[12] += (Math.round(ox) - ox) / half; L[13] += (Math.round(oy) - oy) / half;
    gl.bindFramebuffer(gl.FRAMEBUFFER, FX.shFbo); gl.viewport(0, 0, FX.shRes, FX.shRes);
    gl.clear(gl.DEPTH_BUFFER_BIT); gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LEQUAL); gl.depthMask(true); gl.disable(gl.BLEND);
    gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(1.6, 3);
    const keepPM = PM, keepPSK = PSK, keepVP = VPsave; VPsave.set(VP); VP.set(FX.LVP);
    SHP = true; PM = PMD; PSK = PSKD;
    useProgram(PM); gl.uniformMatrix4fv(PM.u.uVP, false, VP); gl.uniform3f(PM.u.uWind, WIND[0], WIND[1], clock); curMode = 0;
    const R2 = S * 1.45 + CSZ * 0.75;
    for (const c of chunks) if (c.n && Math.hypot(c.x - cx, c.z - cz) < R2) draw(c, IDM);
    drawProps();
    useProgram(PSK); gl.uniformMatrix4fv(PSK.u.uVP, false, VP);
    const keepDt = animDt; animDt = 0; drawEnemies(); drawAnimals(); drawBoss(); drawLev(); drawCrew(); drawAstro(); animDt = keepDt;
    SHP = false; PM = keepPM; PSK = keepPSK; VP.set(keepVP);
    gl.disable(gl.POLYGON_OFFSET_FILL); curMode = -1;
    gl.bindFramebuffer(gl.FRAMEBUFFER, null);
  }
  const VPsave = m4();
  // the post pass: bright parts to a small picture, blurred twice, then everything on the screen with the grade
  function postPass() {
    const w = FX.w, h = FX.h, q = PQ, fx = PAL.fx || {};
    if (FX.msFbo) {
      gl.bindFramebuffer(gl.READ_FRAMEBUFFER, FX.msFbo); gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, FX.scene.f);
      gl.blitFramebuffer(0, 0, w, h, 0, 0, w, h, gl.COLOR_BUFFER_BIT, gl.NEAREST);
      gl.bindFramebuffer(gl.READ_FRAMEBUFFER, null); gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, null);
    }
    gl.disable(gl.DEPTH_TEST); gl.disable(gl.BLEND); gl.depthMask(false);
    const quad = (prog, out) => {
      gl.bindFramebuffer(gl.FRAMEBUFFER, out ? out.f : null); gl.viewport(0, 0, out ? out.w : canvas.width, out ? out.h : canvas.height);
      gl.bindBuffer(gl.ARRAY_BUFFER, skyBuf); gl.vertexAttribPointer(prog.a.aP, 2, gl.FLOAT, false, 0, 0); gl.drawArrays(gl.TRIANGLES, 0, 3);
    };
    const tex = (u, unit, o) => { gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(gl.TEXTURE_2D, o.t); gl.uniform1i(u, unit); };
    useProgram(q.bright); tex(q.bright.u.uT, 0, FX.scene); gl.uniform2f(q.bright.u.uPx, 1 / w, 1 / h);
    gl.uniform2f(q.bright.u.uThr, fx.thr || 1.0, 0.35); gl.uniform1f(q.bright.u.uInv, 1 / FX.exp); quad(q.bright, FX.b1);
    useProgram(q.blur); const ub = q.blur.u;
    tex(ub.uT, 0, FX.b1); gl.uniform2f(ub.uDir, 1 / FX.b1.w, 0); quad(q.blur, FX.b2t);
    tex(ub.uT, 0, FX.b2t); gl.uniform2f(ub.uDir, 0, 1 / FX.b1.h); quad(q.blur, FX.b1);
    tex(ub.uT, 0, FX.b1); gl.uniform2f(ub.uDir, 2 / FX.b1.w, 0); quad(q.blur, FX.b2t);
    tex(ub.uT, 0, FX.b2t); gl.uniform2f(ub.uDir, 0, 2 / FX.b1.h); quad(q.blur, FX.b2);
    tex(ub.uT, 0, FX.b2); gl.uniform2f(ub.uDir, 1.5 / FX.b2.w, 0); quad(q.blur, FX.b3t);
    tex(ub.uT, 0, FX.b3t); gl.uniform2f(ub.uDir, 0, 1.5 / FX.b2.h); quad(q.blur, FX.b3);
    useProgram(q.fin); const uf = q.fin.u;
    tex(uf.uT, 0, FX.scene); tex(uf.uB1, 1, FX.b1); tex(uf.uB2, 2, FX.b3);
    gl.uniform1f(uf.uInv, 1 / FX.exp); gl.uniform1f(uf.uBloom, fx.bloom === undefined ? 0.6 : fx.bloom);
    gl.uniform4f(uf.uGrade, fx.sat || 1.08, fx.con || 1.06, fx.vig === undefined ? 0.28 : fx.vig, 0);
    const tc = fx.tint || [1, 1, 1]; gl.uniform3f(uf.uTintC, tc[0], tc[1], tc[2]); gl.uniform2f(uf.uRes, canvas.width, canvas.height);
    let rays = 0, sx = 0, sy = 0;
    if (fx.rays && !Z.cave) {
      const sd = C3.sunDir, X = cam.x + sd[0] * 300, Y = cam.y + sd[1] * 300, Zz = cam.z + sd[2] * 300, m = VP;
      const cw = m[3] * X + m[7] * Y + m[11] * Zz + m[15];
      if (cw > 0) {
        sx = (m[0] * X + m[4] * Y + m[8] * Zz + m[12]) / cw * 0.5 + 0.5; sy = (m[1] * X + m[5] * Y + m[9] * Zz + m[13]) / cw * 0.5 + 0.5;
        const off = Math.max(Math.abs(sx - 0.5), Math.abs(sy - 0.5)); rays = fx.rays * (1 - smooth(0.6, 1.3, off)) * (1 - storm.k * 0.7);
      }
    }
    gl.uniform3f(uf.uSunUV, sx, sy, rays);
    quad(q.fin, null);
    gl.activeTexture(gl.TEXTURE0); gl.depthMask(true); gl.enable(gl.DEPTH_TEST);
  }
  // the sky of the open planet: the colours of the biome around the player, the sun crossing the sky, then the night
  const OWP = [ZONES[0].pal,
    { skyTop: "#2a2a70", fog: "#7a5aa8", fogSun: "#d09ae0", fogDen: 0.013, sunCol: "#e8c0ff", sunK: 0.85, skyAmb: "#8a7ad0", skyAmbK: 0.62, gndAmb: "#2a6a60", gndAmbK: 0.5, dust: [0.5, 1, 0.8] },
    { skyTop: "#3a6ac0", fog: "#c0d8ec", fogSun: "#fff0d8", fogDen: 0.012, sunCol: "#fff0e0", sunK: 1.0, skyAmb: "#9ab8e0", skyAmbK: 0.72, gndAmb: "#6a88a8", gndAmbK: 0.5, dust: [0.85, 0.92, 1] },
    ZONES[3].pal, ZONES[4].pal];
  const OWN = ZONES[1].pal, OWC = {};
  const DAY = 360; // seconds for a whole day
  function owSky() {
    const w = bioW(P.x, P.z); let bk = 0; for (let k = 1; k < 5; k++) if (w[k] > w[bk]) bk = k; AZ = BIO[bk].z;
    const t = ((OW.day % 1) + 1) % 1, dayK = dayAt(OW.day), nk = 1 - dayK; // day from 0 to 0.66, then night
    OWDAY = dayK;
    const mixP = (key, k) => { let c = [0, 0, 0]; for (let i = 0; i < 5; i++) { if (w[i] < 0.01) continue; const q = hex(OWP[i][key], OWP[i][key + "K"] || 1); c[0] += q[0] * w[i]; c[1] += q[1] * w[i]; c[2] += q[2] * w[i]; } const n = hex(OWN[key], OWN[key + "K"] || 1); return [lerp(c[0], n[0], k), lerp(c[1], n[1], k), lerp(c[2], n[2], k)]; };
    C3.skyTop = mixP("skyTop", nk); C3.fog = mixP("fog", nk); C3.fogSun = mixP("fogSun", nk); C3.skyAmb = mixP("skyAmb", nk); C3.gndAmb = mixP("gndAmb", nk);
    let sk = 0; for (let i = 0; i < 5; i++) sk += OWP[i].sunK * w[i];
    const sc = mixP("sunCol", nk), sunK = lerp(sk, OWN.sunK, nk); C3.sun = [sc[0] * sunK, sc[1] * sunK, sc[2] * sunK];
    // the sun rises in the east and sets in the west; at night the light comes from the moon-planet
    const a = clamp(t / 0.66, 0, 1) * Math.PI, sd = [Math.cos(a) * 0.8, 0.12 + Math.sin(a) * 0.85, 0.45], md = [0.3, 0.75, 0.4];
    const dx = lerp(sd[0], md[0], nk), dy = lerp(sd[1], md[1], nk), dz = lerp(sd[2], md[2], nk), l = Math.hypot(dx, dy, dz); C3.sunDir = [dx / l, dy / l, dz / l];
    let fd = 0; for (let i = 0; i < 5; i++) fd += OWP[i].fogDen * w[i];
    PAL.fogDen = lerp(fd * 0.85, OWN.fogDen * 0.9, nk); PAL.sunK = sunK; PAL.stars = nk; PAL.torch = nk > 0.5 ? 0.75 : 0;
    PAL.dust = OWP[bk].dust || ZONES[BIO[bk].z].pal.dust; PAL.storms = bk === 0 && dayK > 0.9;
    const f0 = ZONES[BIO[bk].z].pal.fx, f1 = OWN.fx; for (const k2 of ["bloom", "thr", "sat", "con", "vig"]) OWC[k2] = lerp(f0[k2], f1[k2], nk); OWC.tint = f0.tint; OWC.rays = (f0.rays || 0.3) * dayK; PAL.fx = OWC;
  }
  function render() {
    if (!gl || glLost) return;
    if (Z.open) owSky();
    if (Z.dune) duneSky();
    animDt = clamp(clock - animClock, 0, 0.05); animClock = clock;
    const post = FX.on && fxSize();
    shadowPass();
    gl.bindFramebuffer(gl.FRAMEBUFFER, post ? (FX.msFbo || FX.scene.f) : null);
    gl.viewport(0, 0, canvas.width, canvas.height);
    gl.clearColor(0, 0, 0, 1); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LEQUAL); gl.disable(gl.CULL_FACE);
    // sky (in a cave only where the roof has an open point)
    if (!Z.cave || Z.hole) {
      useProgram(PS); const u = PS.u; gl.depthMask(false); gl.disable(gl.BLEND);
      gl.uniformMatrix4fv(u.uInv, false, IVP); gl.uniform3fv(u.uSkyTop, C3.skyTop); gl.uniform3fv(u.uFogCol, C3.fog); gl.uniform3fv(u.uFogSun, C3.fogSun);
      gl.uniform3fv(u.uSunDir, C3.sunDir); gl.uniform3fv(u.uSunCol, C3.sun); gl.uniform3fv(u.uSun2, C3.sun2); gl.uniform4fv(u.uPlanet, PAL.planet);
      gl.uniform3fv(u.uPlCol, C3.plCol); gl.uniform3fv(u.uPlCol2, C3.plCol2); gl.uniform1f(u.uStars, PAL.stars); gl.uniform1f(u.uTime, clock); gl.uniform1f(u.uExp, FX.exp);
      gl.uniform2f(u.uCloud, PAL.clouds || 0, storm.k * 0.6);
      gl.bindBuffer(gl.ARRAY_BUFFER, skyBuf); gl.vertexAttribPointer(PS.a.aP, 2, gl.FLOAT, false, 0, 0); gl.drawArrays(gl.TRIANGLES, 0, 3);
      gl.depthMask(true);
    }
    // main pass
    useProgram(PM); curMode = -1;
    pickLights(); torchOn = PAL.torch && !P.dead ? PAL.torch : 0;
    frameUniforms(PM);
    // static world, chunk by chunk (skipping the ones behind the camera or lost in the fog)
    const fx = cam.tx - cam.x, fz = cam.tz - cam.z, fl = Math.hypot(fx, fz) || 1, far = 2.3 / PAL.fogDen + CSZ;
    if (state === "play" && !P.dead && seeThrough) gl.uniform1f(PM.u.uCut, 1);
    gl.uniform4f(PM.u.uFx, clock, 1, PAL.gloss || 0, lavaNow());
    for (const c of chunks) {
      if (!c.n) continue; const dx = c.x - cam.x, dz = c.z - cam.z, d = Math.hypot(dx, dz);
      if (d > far || (dx * fx + dz * fz) / fl < -CSZ * 0.8) continue;
      draw(c, IDM);
    }
    gl.uniform4f(PM.u.uFx, clock, 0, PAL.gloss || 0, lavaNow());
    gl.uniform1f(PM.u.uCut, 0);
    if (farMesh && farMesh.n) draw(farMesh, IDM);
    drawProps();
    // the characters, with their skeletons
    useProgram(PSK); frameUniforms(PSK); gl.uniform1f(PSK.u.uMode, 0); gl.disable(gl.BLEND); gl.depthMask(true); gl.disable(gl.POLYGON_OFFSET_FILL);
    drawEnemies(); drawAnimals(); drawBoss(); drawLev(); drawNembo(); drawGorgo(); drawVelara(); drawDivo(); drawColosso(); drawCrew(); drawAstro();
    useProgram(PM); curMode = -1;
    drawShadows();
    if (Z.sea && waterMesh) { const m = mIdent(PM2); mT(m, 0, SEA.lv, 0); draw(waterMesh, m, 1, 1, 1, 1, 0, 0, 3); }
    drawGlow();
    drawParticles();
    if (post) postPass();
  }

