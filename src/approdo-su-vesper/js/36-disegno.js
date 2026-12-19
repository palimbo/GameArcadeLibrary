  // =====================================================================
  // 17. Drawing the 3D world
  // =====================================================================
  const PLv = new Float32Array(16), PLc = new Float32Array(12);
  let curMode = -1;
  const C3 = {};
  function frameColors() {
    const p = PAL, k = (c, m) => hex(c, m);
    C3.skyTop = k(p.skyTop, 1); C3.fog = k(p.fog, 1); C3.fogSun = k(p.fogSun, 1); C3.sun = k(p.sunCol, p.sunK);
    C3.skyAmb = k(p.skyAmb, p.skyAmbK); C3.gndAmb = k(p.gndAmb, p.gndAmbK); C3.plCol = k(p.plCol, 1); C3.plCol2 = k(p.plCol2, 1);
    const s = p.sunDir, l = Math.hypot(s[0], s[1], s[2]); C3.sunDir = [s[0] / l, s[1] / l, s[2] / l];
    const s2 = p.sun2, l2 = Math.hypot(s2[0], s2[1], s2[2]) || 1; C3.sun2 = [s2[0] / l2, s2[1] / l2, s2[2] / l2]; if (!s2[0] && !s2[1] && !s2[2]) C3.sun2 = [0, 0, 0];
  }
  const ap = (loc, n, stride, off) => { if (loc !== undefined && loc >= 0) gl.vertexAttribPointer(loc, n, gl.FLOAT, false, stride, off); };
  function bindMain(m) {
    const a = PM.a; gl.bindBuffer(gl.ARRAY_BUFFER, m.vbo);
    ap(a.aPos, 3, 40, 0); ap(a.aNor, 3, 40, 12); ap(a.aCol, 3, 40, 24); ap(a.aEmi, 1, 40, 36);
  }
  const IDM = m4();
  // one draw call: mesh, model matrix, tint and alpha, extra emission, gloss, mode (0 lit, 1 multiply, 2 additive)
  function draw(m, M, r = 1, g = 1, b = 1, a = 1, emit = 0, spec = 0, mode = 0) {
    if (!m.vbo || (SHP && mode)) return; // in the shadow pass only solid things count
    const u = PM.u;
    if (mode !== curMode) {
      curMode = mode; gl.uniform1f(u.uMode, mode);
      if (mode === 0) { gl.disable(gl.BLEND); gl.depthMask(true); gl.disable(gl.POLYGON_OFFSET_FILL); }
      else if (mode === 1) { gl.enable(gl.BLEND); gl.blendFunc(gl.DST_COLOR, gl.ZERO); gl.depthMask(false); gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(-2, -4); }
      else if (mode === 3) { gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA); gl.depthMask(false); gl.disable(gl.POLYGON_OFFSET_FILL); }
      else { gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE); gl.depthMask(false); gl.disable(gl.POLYGON_OFFSET_FILL); }
    }
    gl.uniformMatrix4fv(u.uM, false, M); gl.uniform4f(u.uTint, r, g, b, a); gl.uniform1f(u.uEmit, emit); gl.uniform1f(u.uSpec, spec);
    bindMain(m); gl.drawArrays(gl.TRIANGLES, 0, m.n);
  }
