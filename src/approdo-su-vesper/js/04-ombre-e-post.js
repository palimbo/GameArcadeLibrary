  // ---------- WebGL2 extras: real sun shadows and the post pass (bloom, soft highlights, colour grade) ----------
  // without WebGL2, or if anything here fails, the game draws as before: straight to the screen, blob shadows only
  const FX = { on: false, sh: false, exp: 1, msaa: 0, hdr: false, w: 0, h: 0, shRes: 2048, shTex: null, shFbo: null, LVP: new Float32Array(16), S: 26 };
  if (gl && typeof WebGL2RenderingContext !== "undefined" && gl instanceof WebGL2RenderingContext) {
    try {
      PMD = makeProgram(VS_MAIN, FS_DEPTH); PSKD = makeProgram(VS_SKIN, FS_DEPTH);
      PQ = { bright: makeProgram(VS_POST, FS_BRIGHT), blur: makeProgram(VS_POST, FS_BLUR), fin: makeProgram(VS_POST, FS_FINAL) };
      const small = Math.min(screen.width, screen.height) < 600 || /Android|iPhone|iPad/i.test(navigator.userAgent);
      FX.shRes = Math.min(small ? 1024 : 2048, gl.getParameter(gl.MAX_TEXTURE_SIZE));
      FX.shTex = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, FX.shTex);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.DEPTH_COMPONENT24, FX.shRes, FX.shRes, 0, gl.DEPTH_COMPONENT, gl.UNSIGNED_INT, null);
      for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.NEAREST], [gl.TEXTURE_MAG_FILTER, gl.NEAREST], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v);
      FX.shFbo = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, FX.shFbo);
      gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, FX.shTex, 0);
      FX.sh = gl.checkFramebufferStatus(gl.FRAMEBUFFER) === gl.FRAMEBUFFER_COMPLETE;
      gl.bindFramebuffer(gl.FRAMEBUFFER, null);
      FX.hdr = !!gl.getExtension("EXT_color_buffer_float");
      FX.msaa = Math.min(4, gl.getParameter(gl.MAX_SAMPLES) || 0);
      FX.on = true; FX.exp = FX.hdr ? 1 : 0.5; // without float pictures, half the light keeps room for the glow
    } catch (e) { FX.on = false; FX.sh = false; FX.exp = 1; }
  }
  function fxTex(w, h, fmt) {
    const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t);
    if (fmt === "hdr") gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA16F, w, h, 0, gl.RGBA, gl.HALF_FLOAT, null);
    else gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, w, h, 0, gl.RGBA, gl.UNSIGNED_BYTE, null);
    for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v);
    const f = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0);
    return { t, f, w, h };
  }
  // the pictures of the post pass follow the size of the 3D canvas
  function fxSize() {
    const w = canvas.width, h = canvas.height;
    if (FX.w === w && FX.h === h) return FX.on;
    const del = (o) => { if (o) { gl.deleteTexture(o.t); gl.deleteFramebuffer(o.f); } };
    del(FX.scene); del(FX.b1); del(FX.b2); del(FX.b2t); del(FX.b3); del(FX.b3t);
    if (FX.msFbo) { gl.deleteFramebuffer(FX.msFbo); gl.deleteRenderbuffer(FX.msCol); gl.deleteRenderbuffer(FX.msDep); FX.msFbo = null; }
    if (FX.dep) { gl.deleteRenderbuffer(FX.dep); FX.dep = null; }
    try {
      const fmt = FX.hdr ? "hdr" : "ldr", ifmt = FX.hdr ? gl.RGBA16F : gl.RGBA8;
      FX.scene = fxTex(w, h, fmt);
      FX.b1 = fxTex(Math.max(1, w >> 2), Math.max(1, h >> 2), fmt); FX.b2 = fxTex(Math.max(1, w >> 3), Math.max(1, h >> 3), fmt);
      FX.b2t = fxTex(FX.b1.w, FX.b1.h, fmt); FX.b3 = fxTex(FX.b2.w, FX.b2.h, fmt); FX.b3t = fxTex(FX.b2.w, FX.b2.h, fmt);
      if (FX.msaa > 1) {
        FX.msFbo = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, FX.msFbo);
        FX.msCol = gl.createRenderbuffer(); gl.bindRenderbuffer(gl.RENDERBUFFER, FX.msCol); gl.renderbufferStorageMultisample(gl.RENDERBUFFER, FX.msaa, ifmt, w, h);
        gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.RENDERBUFFER, FX.msCol);
        FX.msDep = gl.createRenderbuffer(); gl.bindRenderbuffer(gl.RENDERBUFFER, FX.msDep); gl.renderbufferStorageMultisample(gl.RENDERBUFFER, FX.msaa, gl.DEPTH_COMPONENT24, w, h);
        gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, FX.msDep);
        if (gl.checkFramebufferStatus(gl.FRAMEBUFFER) !== gl.FRAMEBUFFER_COMPLETE) { gl.deleteFramebuffer(FX.msFbo); FX.msFbo = null; FX.msaa = 0; }
      }
      if (!FX.msFbo) { // no multisampling: depth goes with the picture itself
        gl.bindFramebuffer(gl.FRAMEBUFFER, FX.scene.f);
        FX.dep = gl.createRenderbuffer(); gl.bindRenderbuffer(gl.RENDERBUFFER, FX.dep); gl.renderbufferStorage(gl.RENDERBUFFER, gl.DEPTH_COMPONENT24, w, h);
        gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, FX.dep);
      }
      for (const o of [FX.scene, FX.b1, FX.b2, FX.b2t, FX.b3, FX.b3t]) { gl.bindFramebuffer(gl.FRAMEBUFFER, o.f); if (gl.checkFramebufferStatus(gl.FRAMEBUFFER) !== gl.FRAMEBUFFER_COMPLETE) throw new Error("fbo"); }
      FX.w = w; FX.h = h;
    } catch (e) { FX.on = false; FX.exp = 1; }
    gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.bindRenderbuffer(gl.RENDERBUFFER, null);
    return FX.on;
  }
  canvas.addEventListener("webglcontextlost", (e) => { e.preventDefault(); glLost = true; }, false);
  let glLost = false;

