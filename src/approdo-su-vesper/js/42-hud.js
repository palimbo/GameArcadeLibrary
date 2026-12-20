  // =====================================================================
  // 19. HUD (a 2D canvas over the 3D one)
  // =====================================================================
  const SP = [0, 0, 0];
  function project(x, y, z) {
    const m = VP, cx = m[0] * x + m[4] * y + m[8] * z + m[12], cy = m[1] * x + m[5] * y + m[9] * z + m[13], cw = m[3] * x + m[7] * y + m[11] * z + m[15];
    if (cw < 0.2) return false; SP[0] = (cx / cw * 0.5 + 0.5) * W; SP[1] = (0.5 - cy / cw * 0.5) * H; SP[2] = cw; return true;
  }
  const LIVES = []; for (let i = 0; i < 8; i++) LIVES.push(`riserve ${i}`);
  const livesStr = () => LIVES[clamp(lives, 0, 7)];
  let lastScore = -1, scoreStr = "0", lastCur = -1, curStr = "0", titleT = 9, lastObj = "", objStr = "";
  function rr2(x, y, w, h, r) { hc.beginPath(); hc.roundRect(x, y, w, h, r); }
  function bar(x, y, w, h, k, col, back = "rgba(0,0,0,0.45)") {
    rr2(x, y, w, h, h / 2); hc.fillStyle = back; hc.fill();
    if (k > 0) { rr2(x, y, Math.max(h, w * clamp(k, 0, 1)), h, h / 2); hc.fillStyle = col; hc.fill(); }
  }
  function textS(s, x, y, col = "#fff") { hc.fillStyle = "rgba(0,0,0,0.6)"; hc.fillText(s, x + 1, y + 1); hc.fillStyle = col; hc.fillText(s, x, y); }
  function wrap(s, maxW) {
    const words = s.split(" "), lines = []; let cur2 = "";
    for (const w of words) { const t = cur2 ? cur2 + " " + w : w; if (hc.measureText(t).width > maxW && cur2) { lines.push(cur2); cur2 = w; } else cur2 = t; }
    if (cur2) lines.push(cur2); return lines;
  }
  let wrapCache = { s: "", w: 0, lines: [] };
