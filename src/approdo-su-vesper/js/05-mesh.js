  // =====================================================================
  // 4. Low-poly meshes built in code (flat shaded: every triangle has its own normal)
  // =====================================================================
  // vertex: position 3, normal 3, colour 3, emission 1
  const STRIDE = 10;
  class MB {
    constructor() { this.v = []; this.m = m4(); this.base = m4(); this.jit = 0.07; this.p = [0, 0, 0, 0, 0, 0, 0, 0, 0]; this.sway = 0; }
    // plants: the normal is stretched by how high the vertex is above the plant's root, and the shader sways it
    swayK(y) { return this.sway > 0 ? 1 + Math.max(0, y - this.base[13]) * this.sway : 1; }
    reset() { this.v.length = 0; mIdent(this.m); mIdent(this.base); return this; }
    // relative to the base transform (set by put() when placing a decoration)
    rel(x, y, z, yaw = 0, sx = 1, sy = 1, sz = 1, pitch = 0, roll = 0) { const m = this.m; m.set(this.base); mT(m, x, y, z); mRY(m, yaw); mRX(m, pitch); mRZ(m, roll); mS(m, sx, sy, sz); return this; }
    at(x, y, z, yaw = 0, sx = 1, sy = 1, sz = 1, pitch = 0, roll = 0) { const m = mIdent(this.m); mT(m, x, y, z); mRY(m, yaw); mRX(m, pitch); mRZ(m, roll); mS(m, sx, sy, sz); return this; }
    tri(ax, ay, az, bx, by, bz, cx, cy, cz, col, e = 0) {
      const m = this.m, p = this.p;
      const t = (x, y, z, o) => { p[o] = m[0] * x + m[4] * y + m[8] * z + m[12]; p[o + 1] = m[1] * x + m[5] * y + m[9] * z + m[13]; p[o + 2] = m[2] * x + m[6] * y + m[10] * z + m[14]; };
      t(ax, ay, az, 0); t(bx, by, bz, 3); t(cx, cy, cz, 6);
      const ux = p[3] - p[0], uy = p[4] - p[1], uz = p[5] - p[2], vx = p[6] - p[0], vy = p[7] - p[1], vz = p[8] - p[2];
      let nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx; const l = Math.hypot(nx, ny, nz) || 1; nx /= l; ny /= l; nz /= l;
      const k = 1 + (R() - 0.5) * this.jit;
      for (let i = 0; i < 9; i += 3) { const w = this.swayK(p[i + 1]); this.v.push(p[i], p[i + 1], p[i + 2], nx * w, ny * w, nz * w, col[0] * k, col[1] * k, col[2] * k, e); }
    }
    quad(a, b, c, d, col, e) { this.tri(a[0], a[1], a[2], b[0], b[1], b[2], c[0], c[1], c[2], col, e); this.tri(a[0], a[1], a[2], c[0], c[1], c[2], d[0], d[1], d[2], col, e); }
    // box: centred on x and z, from y0 to y0 + h; top may be narrower (taper)
    box(w, h, d, col, e = 0, y0 = 0, taper = 1, colTop = col) {
      const x = w / 2, z = d / 2, tx = x * taper, tz = z * taper, y1 = y0 + h;
      const P = [[-x, y0, -z], [x, y0, -z], [x, y0, z], [-x, y0, z], [-tx, y1, -tz], [tx, y1, -tz], [tx, y1, tz], [-tx, y1, tz]];
      this.quad(P[0], P[1], P[2], P[3], col, e); this.quad(P[4], P[7], P[6], P[5], colTop, e);
      this.quad(P[0], P[4], P[5], P[1], col, e); this.quad(P[1], P[5], P[6], P[2], col, e);
      this.quad(P[2], P[6], P[7], P[3], col, e); this.quad(P[3], P[7], P[4], P[0], col, e);
    }
    // prism / cone / cylinder along +y
    prism(r0, r1, h, seg, col, e = 0, y0 = 0, rot = 0, colTop = col, caps = true) {
      for (let i = 0; i < seg; i++) {
        const a0 = rot + (i / seg) * TAU, a1 = rot + ((i + 1) / seg) * TAU;
        const c0 = Math.cos(a0), s0 = Math.sin(a0), c1 = Math.cos(a1), s1 = Math.sin(a1);
        if (r1 > 0) this.quad([c0 * r0, y0, s0 * r0], [c1 * r0, y0, s1 * r0], [c1 * r1, y0 + h, s1 * r1], [c0 * r1, y0 + h, s0 * r1], col, e);
        else this.tri(c0 * r0, y0, s0 * r0, c1 * r0, y0, s1 * r0, 0, y0 + h, 0, col, e);
        if (caps) { this.tri(0, y0, 0, c1 * r0, y0, s1 * r0, c0 * r0, y0, s0 * r0, col, e); if (r1 > 0) this.tri(0, y0 + h, 0, c0 * r1, y0 + h, s0 * r1, c1 * r1, y0 + h, s1 * r1, colTop, e); }
      }
    }
    // low-poly sphere (ellipsoid), optionally lumpy; centred at y0
    sphere(rx, ry, rz, sw, sh, col, e = 0, lump = 0, seed = 1, y0 = 0, colB = null, half = false) {
      const pts = [];
      for (let j = 0; j <= sh; j++) {
        const v = j / sh, phi = half ? v * Math.PI * 0.5 : v * Math.PI, row = [];
        for (let i = 0; i < sw; i++) {
          const th = (i / sw) * TAU + (j % 2) * (Math.PI / sw) * 0.5;
          const k = j === 0 || (!half && j === sh) ? 1 : 1 + (hash2(i, j, seed) - 0.5) * lump;
          row.push([Math.sin(phi) * Math.cos(th) * rx * k, y0 + Math.cos(phi) * ry * k, Math.sin(phi) * Math.sin(th) * rz * k]);
        }
        pts.push(row);
      }
      for (let j = 0; j < sh; j++) for (let i = 0; i < sw; i++) {
        const a = pts[j][i], b = pts[j][(i + 1) % sw], c = pts[j + 1][(i + 1) % sw], d = pts[j + 1][i];
        const cc = colB ? mixc(col, colB, j / sh) : col;
        if (j === 0) this.tri(a[0], a[1], a[2], c[0], c[1], c[2], d[0], d[1], d[2], cc, e);
        else if (!half && j === sh - 1) this.tri(a[0], a[1], a[2], b[0], b[1], b[2], d[0], d[1], d[2], cc, e);
        else this.quad(a, b, c, d, cc, e);
      }
    }
    crystal(r, h, col, e = 0.6, seg = 5) { this.prism(r, r * 0.85, h * 0.72, seg, col, e, 0, 0.3, col, false); for (let i = 0; i < seg; i++) { const a0 = 0.3 + (i / seg) * TAU, a1 = 0.3 + ((i + 1) / seg) * TAU; this.tri(Math.cos(a0) * r * 0.85, h * 0.72, Math.sin(a0) * r * 0.85, Math.cos(a1) * r * 0.85, h * 0.72, Math.sin(a1) * r * 0.85, 0, h, 0, col, e * 1.3); } }
    // a rigid model from Blender, placed with the current transform; its white parts take colour tA
    // and its magenta parts colour tB (the zone's rocks, a mushroom's cap...), the rest keep their own
    model(rg, tA = null, tB = null) {
      if (!rg) return;
      const m = this.m, v = rg.v, idx = rg.idx, P = rg.pal, cols = P.map((c) => (tA && c[0] === 1 && c[1] === 1 && c[2] === 1 ? tA : tB && c[0] === 1 && c[1] === 0 && c[2] === 1 ? tB : c));
      for (let t = 0; t < idx.length; t++) {
        const i = idx[t], k = i * SK, x = v[k], y = v[k + 1], z = v[k + 2], nx = v[k + 6], ny = v[k + 7], nz = v[k + 8];
        let ex = m[0] * nx + m[4] * ny + m[8] * nz, ey = m[1] * nx + m[5] * ny + m[9] * nz, ez = m[2] * nx + m[6] * ny + m[10] * nz; const l = Math.hypot(ex, ey, ez) || 1;
        const c = cols[rg.pi[i]], a = rg.ao[i];
        const wy = m[1] * x + m[5] * y + m[9] * z + m[13], w = this.swayK(wy) / l;
        this.v.push(m[0] * x + m[4] * y + m[8] * z + m[12], wy, m[2] * x + m[6] * y + m[10] * z + m[14], ex * w, ey * w, ez * w, c[0] * a, c[1] * a, c[2] * a, P[rg.pi[i]][3]);
      }
    }
    rock(r, seed, col, colB, squash = 0.7, sw = 7, sh = 5) { this.sphere(r, r * squash, r, sw, sh, col, 0, 0.45, seed, 0, colB); }
    upload() {
      if (!gl || !this.v.length) return { vbo: null, n: 0 };
      const vbo = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, vbo); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(this.v), gl.STATIC_DRAW);
      return { vbo, n: this.v.length / STRIDE };
    }
  }
  const mb = new MB();
  const mesh = (fn) => { mb.reset(); fn(mb); return mb.upload(); };

