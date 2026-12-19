  // ---------- the characters modelled in Blender (data in the "vesper-modelli" block) ----------
  // per vertex on the card: position in the bone space (and in the second bone's, where two bones meet),
  // normal, colour from a small palette with its emission, the two bones and their weight, ambient occlusion
  const SK = 16; // floats per vertex: pos 3, pos1 3, normal 3, colour 3, emission 1, bones and weight 3
  function loadRig(b64) {
    const s = atob(b64), u8 = new Uint8Array(s.length);
    for (let i = 0; i < s.length; i++) u8[i] = s.charCodeAt(i);
    const dv = new DataView(u8.buffer); let o = 0;
    const nb = dv.getUint8(o++), np = dv.getUint8(o++), nv = dv.getUint16(o, true), nbl = dv.getUint16(o + 2, true), nt = dv.getUint16(o + 4, true), sc = dv.getFloat32(o + 6, true) / 32767; o += 10;
    const pal = []; for (let i = 0; i < np; i++) { pal.push([u8[o] / 255, u8[o + 1] / 255, u8[o + 2] / 255, u8[o + 3] / 40]); o += 4; }
    const v = new Float32Array(nv * SK), pi = new Uint8Array(nv), aoV = new Float32Array(nv);
    for (let i = 0; i < nv; i++) {
      const k = i * SK;
      for (let j = 0; j < 3; j++) { v[k + j] = v[k + 3 + j] = dv.getInt16(o, true) * sc; o += 2; }
      for (let j = 0; j < 3; j++) v[k + 6 + j] = dv.getInt8(o++) / 127;
      pi[i] = u8[o]; const c = pal[u8[o++]], bb = u8[o++], w = u8[o++] / 255, ao = u8[o++] / 255; aoV[i] = ao;
      v[k + 9] = c[0] * ao; v[k + 10] = c[1] * ao; v[k + 11] = c[2] * ao; v[k + 12] = c[3];
      v[k + 13] = bb >> 4; v[k + 14] = bb & 15; v[k + 15] = w;
    }
    for (let i = 0; i < nbl; i++) for (let j = 0; j < 3; j++) { v[i * SK + 3 + j] = dv.getInt16(o, true) * sc; o += 2; }
    const idx = new Uint16Array(nt * 3); for (let i = 0; i < nt * 3; i++) { idx[i] = dv.getUint16(o, true); o += 2; }
    const vbo = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, vbo); gl.bufferData(gl.ARRAY_BUFFER, v, gl.STATIC_DRAW);
    const ibo = gl.createBuffer(); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, ibo); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, idx, gl.STATIC_DRAW);
    return { vbo, ibo, n: nt * 3, nb, v, idx, pal, pi, ao: aoV };
  }
  const RG = {}, TOPH = {}; // TOPH: how tall each base piece is (for the badge of level II)
  function loadRigs() {
    const el = document.getElementById("vesper-modelli"), data = el ? JSON.parse(el.textContent) : {};
    for (const k in data) RG[k] = loadRig(data[k]);
  }

