  // ---------- the animations, keyframed in Blender (data in the "vesper-animazioni" block) ----------
  // each character has a list of channels ("hips.rx", "leg0.ry"…): an angle or a lift for one bone;
  // each clip is fps, loop, then one row of channels per frame. The game samples the clips, blends them
  // (idle → walk → run, then jump, landing, dodge, hurt and death on top) and adds the aim by hand.
  const AN = {};
  function loadAnims() {
    const el = document.getElementById("vesper-animazioni"); if (!el) return;
    const data = JSON.parse(el.textContent);
    for (const k in data) {
      const d = data[k], n = d.ch.length, ix = {}, clips = {};
      d.ch.forEach((c, i) => (ix[c] = i));
      for (const c in d.c) { const [fps, loop, flat] = d.c[c], f = flat.length / n; clips[c] = { fps, loop: !!loop, f, dur: (loop ? f : f - 1) / fps, d: Float32Array.from(flat) }; }
      AN[k] = { n, ix, clips, po: new Float32Array(n) };
    }
  }
  // the value of a channel in a pose (0 when the character does not have it)
  const av = (a, po, name) => { const i = a.ix[name]; return i === undefined ? 0 : po[i]; };
  // samples clip c at time t into po, blending with weight w over what is already there
  function animSample(a, c, t, po, w = 1) {
    const cl = a.clips[c]; if (!cl || w <= 0) return;
    const n = a.n, nf = cl.f; let f = t * cl.fps;
    if (cl.loop) { f %= nf; if (f < 0) f += nf; } else f = clamp(f, 0, nf - 1);
    const i0 = Math.floor(f), i1 = cl.loop ? (i0 + 1) % nf : Math.min(i0 + 1, nf - 1), u = f - i0, d = cl.d, o0 = i0 * n, o1 = i1 * n;
    for (let k = 0; k < n; k++) { const v = d[o0 + k] + (d[o1 + k] - d[o0 + k]) * u; po[k] = w >= 1 ? v : po[k] + (v - po[k]) * w; }
  }
  // a creature's pose: its clip changes with its state, with a short crossfade from the pose it had
  function animCreature(o, a, c, t, dt) {
    if (!o.po || o.po.length !== a.n) { o.po = new Float32Array(a.n); o.pf = new Float32Array(a.n); o.pc = c; o.pk = 1; }
    if (o.pc !== c) { o.pf.set(o.po); o.pc = c; o.pk = 0; }
    o.pk = Math.min(1, o.pk + dt / 0.18);
    animSample(a, c, t, o.po);
    if (o.pk < 1) { const k = smooth(0, 1, o.pk), po = o.po, pf = o.pf; for (let i = 0; i < a.n; i++) po[i] = pf[i] + (po[i] - pf[i]) * k; }
    return o.po;
  }

