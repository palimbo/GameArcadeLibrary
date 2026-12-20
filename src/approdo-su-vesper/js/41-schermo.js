  // =====================================================================
  // 18. Screen size: 640×360 landscape, 360×640 portrait
  // =====================================================================
  let W = 640, H = 360, hudScale = 1, glScale = 1, resK = 1;
  const PIX_BUDGET = 1280 * 720;
  function resize() {
    portrait = window.innerHeight > window.innerWidth * 1.05;
    W = portrait ? 360 : 640; H = portrait ? 640 : 360;
    const s = Math.max(0.2, Math.min((window.innerWidth - 4) / W, (window.innerHeight - 4) / H));
    const dpr = window.devicePixelRatio || 1;
    const cw = W * s, ch = H * s;
    stage.style.width = cw + "px"; stage.style.height = ch + "px";
    for (const c of [canvas, hudC]) { c.style.width = cw + "px"; c.style.height = ch + "px"; }
    glScale = Math.max(0.6, Math.min(s * dpr, Math.sqrt(PIX_BUDGET / (W * H))) * resK);
    const gw = Math.round(W * glScale), gh = Math.round(H * glScale);
    if (canvas.width !== gw || canvas.height !== gh) { canvas.width = gw; canvas.height = gh; }
    hudScale = Math.min(2, s * dpr);
    const hw = Math.round(W * hudScale), hh = Math.round(H * hudScale);
    if (hudC.width !== hw || hudC.height !== hh) { hudC.width = hw; hudC.height = hh; }
    touchEl.classList.toggle("small", Math.min(window.innerWidth, window.innerHeight) < 420);
  }
  window.addEventListener("resize", () => syncControls());

