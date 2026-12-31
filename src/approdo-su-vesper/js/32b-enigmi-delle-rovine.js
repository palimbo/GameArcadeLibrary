  // =====================================================================
  // 20b. The trials of the sanctuary (Ancient Ruins): three inscriptions to decipher in the side rooms,
  // four braziers to light in the order they tell, and the round portal with three rings of symbols
  // =====================================================================
  // the four symbols: 0 the Sun, 1 the Wave, 2 the Moon, 3 the Eye
  const GLYPH = ["il Sole", "l'Onda", "la Luna", "l'Occhio"], GLYPH_DI = ["del Sole", "dell'Onda", "della Luna", "dell'Occhio"];
  const GLYPH_COL = [[1, 0.78, 0.3], [0.35, 0.85, 1], [0.85, 0.85, 1], [0.55, 1, 0.55]];
  // what the inscriptions say, and the symbol each one shows when it is deciphered
  const RUNE_TXT = [
    { g: 0, s: "«Quando il santuario dorme, sveglialo col fuoco. Il primo fuoco è del Sole, il secondo dell'Onda.»" },
    { g: 1, s: "«Dopo l'Onda brucia la Luna. L'Occhio si accende per ultimo, e veglia sul cancello.»" },
    { g: 2, s: "«Il cancello ricorda tre segni, dall'anello grande al piccolo: la Luna, poi l'Occhio, poi il Sole.»" },
  ];
  const FIRE_ORDER = [0, 1, 2, 3];        // Sun, Wave, Moon, Eye
  const RING_CODE = [2, 3, 0];            // outer ring the Moon, middle the Eye, inner the Sun
  const RING_PERM = [[0, 1, 2, 3], [2, 0, 3, 1], [3, 0, 1, 2]]; // the symbol on each socket of each ring
  const RING_R = [2.25, 1.55, 0.85], PORTAL_Y = 3.4, RUNE_T = 2.6;
  let runes = [], fires = [], rings = [], portal = null, firesN = 0, fireMiss = 0;
  const ringTop = (k) => RING_PERM[k][((rings[k].i % 4) + 4) % 4];
  const ringsOk = () => rings.filter((r, k) => ringTop(k) === RING_CODE[k]).length;
  const stepIs = (t) => Z.steps[stepI] && Z.steps[stepI].t === t;
  const stepBefore = (t) => { const k = Z.steps.findIndex((s) => s.t === t); return k >= 0 && stepI < k; };

  function startRuins(fl) {
    runes = (Z.runes || []).map((q, k) => ({ x: q[0], z: q[1], yaw: q[2], read: !!(fl.ru && fl.ru[k]), dec: 0, k }));
    for (const r of runes) addCol(r.x, r.z, 0.9, 2);
    fires = (Z.fires || []).map((q) => ({ x: q[0], z: q[1], g: q[2], lit: false, glow: 0, flick: 0 }));
    firesN = fl.fi || 0; fireMiss = fl.fm || 0;
    for (const f of fires) { f.lit = FIRE_ORDER.indexOf(f.g) < firesN; f.glow = f.lit ? 1 : 0; addCol(f.x, f.z, 0.55, 3.1); }
    portal = null; rings = [];
    if (Z.portal) {
      const [x, z] = Z.portal;
      portal = { x, z, open: !!fl.po, t: fl.po ? 1 : 0, wake: firesN >= 4 ? 1 : 0, cols: [] };
      addCol(x - 3.25, z, 0.75, 7); addCol(x + 3.25, z, 0.75, 7);
      for (let q = -2.4; q <= 2.41; q += 0.8) portal.cols.push(addCol(x + q, z, 0.55, 6.5, !portal.open));
      rings = Z.ringPads.map((p, k) => ({ x: p[0], z: p[1], i: fl.rg ? fl.rg[k] : 0, a: fl.rg ? fl.rg[k] : 0, inside: false, glow: 0 }));
    }
  }
  function ruinsSave() { return { ru: runes.map((r) => (r.read ? 1 : 0)), fi: firesN, fm: fireMiss, rg: rings.map((r) => r.i), po: portal ? portal.open : false }; }

  // ---------- the inscriptions: ORA deciphers them while the astronaut stays near ----------
  function runeAct(r) {
    if (r.read) { say("ORA: " + RUNE_TXT[r.k].s, true); return; }
    if (r.dec > 0) return;
    r.dec = 0.01; SND.ora(); say("Scansiono i segni… resta vicino all'iscrizione mentre la decifro.", true);
  }
  function runeLabel(r) { return r.read ? "Rileggi l'iscrizione" : r.dec > 0 ? `ORA decifra… ${Math.round(r.dec * 100)}%` : "Decifra l'iscrizione"; }
  function runeDone(r) {
    r.read = true; r.dec = 0; SND.rare(); const gy = heightAt(r.x, r.z);
    burst(r.x, gy + 1.2, r.z, 24, 3, 0.8, 0.3, GLYPH_COL[RUNE_TXT[r.k].g], 1, -1);
    addScore(200, r.x, gy + 2.2, r.z);
    const n = runes.filter((q) => q.read).length;
    say("Decifrata! " + RUNE_TXT[r.k].s, true);
    if (n < runes.length) say(`Iscrizioni decifrate: ${n} su ${runes.length}. Le altre sono nelle stanze laterali.`);
    zoneSave({});
  }

  // ---------- the braziers: lit by a shot or by hand, in the order of the inscriptions ----------
  function fireLabel(f) { return f.lit ? "Braciere acceso" : "Accendi il braciere " + GLYPH_DI[f.g]; }
  function lightFire(f) {
    if (f.lit || P.dead) return;
    if (!stepIs("fires")) {
      if (stepBefore("fires")) sayOnce("coldFire", runes.every((r) => r.read) ? "Le braci rispondono solo quando il santuario è libero dallo sciame." : "Braci fredde. Prima scopriamo cosa dicono le iscrizioni.");
      return;
    }
    const gy = heightAt(f.x, f.z);
    if (FIRE_ORDER[firesN] === f.g) {
      f.lit = true; firesN++; SND.beacon(); addScore(150, f.x, gy + 3.6, f.z);
      burst(f.x, gy + 3.1, f.z, 20, 3, 0.6, 0.35, [1, 0.6, 0.25], 1, -2);
      if (firesN < 4) say(`Il fuoco ${GLYPH_DI[f.g]} brucia: ${firesN} su 4.`);
      else {
        SND.piece(); addScore(400, portal.x, heightAt(portal.x, portal.z) + 6, portal.z); shake = 0.35;
        if (!fireMiss) sayOnce("fireClean", "Quattro fuochi al primo colpo, senza sbagliare un braciere!");
      }
    } else {
      // the wrong fire: every brazier goes out and the sanctuary sends its guards
      for (const q of fires) { if (q.lit) burst(q.x, heightAt(q.x, q.z) + 3, q.z, 10, 2, 0.6, 0.3, [0.5, 0.45, 0.4], 0, -1); q.lit = false; }
      firesN = 0; fireMiss++; SND.over(); shake = 0.25;
      burst(f.x, gy + 3, f.z, 16, 3, 0.7, 0.4, [0.6, 0.3, 1], 1, 3);
      for (let i = 0; i < 2 + Math.min(2, fireMiss - 1); i++) { const a = fr(0, TAU); spawnEnemy("swarm", f.x + Math.cos(a) * 4, f.z + Math.sin(a) * 4, null); }
      say(`${GLYPH[f.g][0].toUpperCase() + GLYPH[f.g].slice(1)} non era il fuoco giusto: si spengono tutti, e lo sciame si sveglia!`, true);
      if (fireMiss >= 2) say("Te lo ricordo io: prima il Sole, poi l'Onda, poi la Luna, e l'Occhio per ultimo.");
    }
    zoneSave({});
  }
  // a bolt that hits the bowl of a brazier lights it
  function brazierBolt(ox, oy, oz, b) {
    for (const f of fires) {
      const gy = heightAt(f.x, f.z);
      if (segPoint(ox, oy, oz, b.x, b.y, b.z, f.x, gy + 2.85, f.z) < 0.8) { lightFire(f); burst(b.x, b.y, b.z, 5, 2, 0.3, 0.2, [1, 0.7, 0.3], 1, 4); return true; }
    }
    return false;
  }

  // ---------- each frame: deciphering, flames, the rings of the portal ----------
  function updateRuins(dt) {
    for (const r of runes) {
      if (r.dec > 0 && !r.read) {
        if (Math.hypot(P.x - r.x, P.z - r.z) > 3.6 || P.dead) { r.dec = 0; say("Ti sei allontanato: la decifrazione ricomincia da capo.", true); }
        else { r.dec += dt / RUNE_T; if (Math.random() < 0.3) emit(r.x + fr(-0.5, 0.5), heightAt(r.x, r.z) + fr(0.5, 1.4), r.z + fr(-0.5, 0.5), 0, 0.6, 0, 0.6, 0.18, 0.5, 1, 0.9, 1, 1, 0); if (r.dec >= 1) runeDone(r); }
      }
      if (r.read || r.dec > 0) { const c = GLYPH_COL[RUNE_TXT[r.k].g]; light(r.x + Math.sin(r.yaw) * 0.8, heightAt(r.x, r.z) + 1.3, r.z + Math.cos(r.yaw) * 0.8, 5, c[0], c[1], c[2]); }
    }
    for (const f of fires) {
      f.glow = damp(f.glow, f.lit ? 1 : 0, 4, dt);
      if (f.glow > 0.05) light(f.x, heightAt(f.x, f.z) + 3.3, f.z, 9 * f.glow, 1.5, 0.9, 0.35);
    }
    if (!portal) return;
    portal.wake = damp(portal.wake, firesN >= 4 ? 1 : 0, 1.5, dt);
    portal.t = damp(portal.t, portal.open ? 1 : 0, 1.4, dt);
    const gy = heightAt(portal.x, portal.z);
    if (portal.wake > 0.05) light(portal.x, gy + PORTAL_Y, portal.z + 1.2, 10, 0.4 * portal.wake, 1.1 * portal.wake, 1.3 * portal.wake);
    for (let k = 0; k < rings.length; k++) {
      const p = rings[k], inside = Math.hypot(P.x - p.x, P.z - p.z) < 1.4 && !P.dead;
      p.a = damp(p.a, p.i, 6, dt);
      const ok = ringTop(k) === RING_CODE[k];
      p.glow = damp(p.glow, portal.open ? 1 : stepIs("portal") ? (ok ? 1 : 0.45) : 0, 5, dt);
      if (inside && !p.inside && !portal.open) {
        if (stepIs("portal")) {
          p.i++; SND.pad(); sayOnce("ringPad", "Ogni pedana gira il suo anello: quella a sinistra il grande, quella in mezzo il medio, quella a destra il piccolo.");
          if (ringsOk() === rings.length) openPortal();
          else zoneSave({});
        } else sayOnce("ringCold", "Le pedane del portale dormono. Si sveglieranno con i fuochi del santuario.");
      }
      p.inside = inside;
    }
    if (portal.open && portal.t < 0.95 && Math.random() < 0.7) { const a = fr(0, TAU); emit(portal.x + Math.cos(a) * 2.4, gy + PORTAL_Y + Math.sin(a) * 2.4, portal.z + 0.3, -Math.cos(a) * 2, -Math.sin(a) * 2, 1, 0.8, 0.4, 0.5, 1, 1, 1, 1, 0); }
  }
  function openPortal() {
    portal.open = true; for (const c of portal.cols) c.on = false;
    SND.piece(); SND.beacon(); shake = 0.45; const gy = heightAt(portal.x, portal.z);
    addScore(500, portal.x, gy + 6.5, portal.z); burst(portal.x, gy + PORTAL_Y, portal.z + 0.5, 50, 6, 1.2, 0.45, [0.6, 1, 1], 1, 0);
    if (!fireMiss) feat("archeologo");
    say("I tre segni sono al loro posto: il portale si apre!", true);
    zoneSave({});
  }

  // ---------- drawing ----------
  function glyphAt(g, x, y, z, yaw, s, k) { const m = at(x, y, z, yaw, s); const c = GLYPH_COL[g]; draw(ME.glyph[g], m, lerp(0.35, c[0], k), lerp(0.3, c[1], k), lerp(0.28, c[2], k), 1, k * 1.4); }
  function drawRuins(t) {
    for (const r of runes) {
      const gy = heightAt(r.x, r.z); draw(ME.tablet, at(r.x, gy, r.z, r.yaw));
      const k = r.read ? 1 : r.dec > 0 ? 0.3 + 0.5 * r.dec + Math.sin(t * 12) * 0.1 : 0;
      glyphAt(RUNE_TXT[r.k].g, r.x + Math.sin(r.yaw) * 0.2, gy + 1.62, r.z + Math.cos(r.yaw) * 0.2, r.yaw, 0.42, k);
    }
    for (const f of fires) {
      const gy = heightAt(f.x, f.z), face = portal ? Math.atan2(portal.x - f.x, portal.z + 28 - f.z) : 0; // the symbol looks towards the way in
      draw(ME.brazier, at(f.x, gy, f.z));
      glyphAt(f.g, f.x + Math.sin(face) * 0.36, gy + 1.55, f.z + Math.cos(face) * 0.36, face, 0.5, f.lit ? 1 : stepIs("fires") ? 0.45 + Math.sin(t * 3 + f.g) * 0.1 : 0.1);
      if (f.glow > 0.05) {
        const m = at(f.x, gy + Math.sin(t * 9 + f.g) * 0.04, f.z, t * 2, 1); mS(m, f.glow, f.glow * (1 + Math.sin(t * 13 + f.g) * 0.1), f.glow); draw(ME.flame, m, 1.4, 0.8, 0.3, 1, 1.4);
        if (!SHP && Math.random() < 0.4) emit(f.x + fr(-0.2, 0.2), gy + 3.2, f.z + fr(-0.2, 0.2), fr(-0.3, 0.3), fr(1.5, 2.5), fr(-0.3, 0.3), 0.6, 0.35, 1, 0.6, 0.2, 1, 1, 0);
      }
    }
    if (!portal) return;
    const gy = heightAt(portal.x, portal.z), cy = gy + PORTAL_Y, w = portal.wake;
    draw(ME.portal, at(portal.x, gy, portal.z));
    for (let k = 0; k < rings.length; k++) {
      // once open, the rings spin and widen into the stone frame, leaving the way free
      const p = rings[k], sc = 1 + smooth(0, 1, portal.t) * (2.85 / RING_R[k] - 1), R = RING_R[k] * sc, spin = portal.t * t * (k % 2 ? -0.8 : 0.6);
      const ang = -p.a * Math.PI / 2 + spin, m = at(portal.x, cy, portal.z + 0.05 + k * 0.04); mRZ(m, -ang); mS(m, sc, sc, 1);
      draw(ME["portalR" + k], m, 1, 1, 1, 1, 0.05 + w * 0.15);
      for (let j = 0; j < 4; j++) {
        const a = Math.PI / 2 + j * Math.PI / 2 + ang, g = RING_PERM[k][j], top = Math.abs(angDiff(a, Math.PI / 2)) < 0.3;
        if (portal.t < 0.9) glyphAt(g, portal.x + Math.cos(a) * R, cy + Math.sin(a) * R, portal.z + 0.3 + k * 0.04, 0, (0.5 - k * 0.06) * (1 - portal.t), w * (top ? (ringTop(k) === RING_CODE[k] ? 1 : 0.75) : 0.3));
      }
      // the pad that turns this ring
      const py = heightAt(p.x, p.z); draw(ME.pedestal, at(p.x, py, p.z));
      draw(ME.pedGlyph, at(p.x, py, p.z), lerp(0.35, 0.5, p.glow), lerp(0.3, 1.1, p.glow), lerp(0.3, 1.2, p.glow), 1, p.glow * 1.1 + (p.inside ? 0.3 : 0));
    }
    // the veil that seals the portal until the three symbols are right
    if (portal.t < 0.99 && !SHP) {
      const m = at(portal.x, cy, portal.z - 0.05); mRX(m, Math.PI / 2); mS(m, 2.6 * (1 - portal.t), 1, 2.6 * (1 - portal.t));
      draw(ME.disc, m, 0.06 + w * 0.08, 0.16 + w * 0.2, 0.26 + w * 0.22, 1, 0.12 + w * 0.1 + Math.sin(t * 2.5) * 0.04, 0, 2);
    }
  }
