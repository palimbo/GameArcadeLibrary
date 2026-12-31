  // ---------- sound (starts on the first click, as browsers require) ----------
  // master ← sfx (effects, creature voices, footsteps) and mus (the music, with its own echo).
  // Music and sounds can each be turned off from the title and pause menus; the choice is remembered.
  const MUS_KEY = "vesp-musica", SFX_KEY = "vesp-suoni";
  let audioCtx = null, noiseBuf = null, master = null, sfxBus = null, musBus = null, musDry = null, musEcho = null;
  let musicOn = load(MUS_KEY) !== "0", sfxOn = load(SFX_KEY) !== "0";
  let OUT = null; // where tone() and noise() send their sound: the effects bus, or a positioned voice (see soundAt())
  function audioOn() {
    if (!audioCtx) {
      try {
        audioCtx = new (window.AudioContext || window.webkitAudioContext)(); master = audioCtx.createGain(); master.gain.value = 0.8; master.connect(audioCtx.destination);
        noiseBuf = audioCtx.createBuffer(1, audioCtx.sampleRate * 0.6, audioCtx.sampleRate); const d = noiseBuf.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
        sfxBus = audioCtx.createGain(); sfxBus.gain.value = sfxOn ? 1 : 0; sfxBus.connect(master);
        musBus = audioCtx.createGain(); musBus.gain.value = 0; musBus.connect(master);
        musDry = audioCtx.createGain(); musDry.connect(musBus);
        // the echo of the music: a delay that feeds back on itself, darker at every repeat
        const dl = audioCtx.createDelay(1), fb = audioCtx.createGain(), lp = audioCtx.createBiquadFilter();
        dl.delayTime.value = 0.36; fb.gain.value = 0.38; lp.type = "lowpass"; lp.frequency.value = 2400;
        musEcho = audioCtx.createGain(); musEcho.connect(dl); dl.connect(lp).connect(fb).connect(dl); lp.connect(musBus);
      } catch { audioCtx = null; }
    }
    if (audioCtx && audioCtx.state === "suspended" && !document.hidden) audioCtx.resume();
  }
  // a hidden page stays silent
  document.addEventListener("visibilitychange", () => { if (!audioCtx) return; if (document.hidden) audioCtx.suspend(); else audioCtx.resume(); });
  function setMusic(on) { musicOn = on; store(MUS_KEY, on ? "1" : "0"); }
  function setSfx(on) { sfxOn = on; store(SFX_KEY, on ? "1" : "0"); if (sfxBus) sfxBus.gain.setTargetAtTime(on ? 1 : 0, audioCtx.currentTime, 0.05); }
  const soundButtons = () => `<div class="row"><button class="alt" type="button" data-music>MUSICA: ${musicOn ? "SÌ" : "NO"}</button><button class="alt" type="button" data-sfx>SUONI: ${sfxOn ? "SÌ" : "NO"}</button></div>`;
  function tone(freq, dur, type = "triangle", vol = 0.04, delay = 0, slide = 0) {
    if (!audioCtx) return;
    const t = audioCtx.currentTime + delay, o = audioCtx.createOscillator(), g = audioCtx.createGain();
    o.type = type; o.frequency.setValueAtTime(freq, t); if (slide) o.frequency.exponentialRampToValueAtTime(Math.max(30, freq * slide), t + dur);
    g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(vol, t + 0.006); g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    o.connect(g).connect(OUT || sfxBus); o.start(t); o.stop(t + dur + 0.02);
  }
  function noise(dur, vol = 0.05, f = 1200, q = 0.8, delay = 0, type = "lowpass") {
    if (!audioCtx || !noiseBuf) return;
    const t = audioCtx.currentTime + delay, s = audioCtx.createBufferSource(), fl = audioCtx.createBiquadFilter(), g = audioCtx.createGain();
    s.buffer = noiseBuf; s.loop = true; s.loopStart = Math.random() * 0.3; fl.type = type; fl.frequency.value = f; fl.Q.value = q;
    g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    s.connect(fl).connect(g).connect(OUT || sfxBus); s.start(t, s.loopStart); s.stop(t + dur + 0.02);
  }
  const jit = () => 0.92 + Math.random() * 0.16; // a little different every time, so repeated sounds don't sound like a machine
  // a sound that comes from a place: softer far from the astronaut, to the left or right as the camera sees it.
  // fn plays it with tone() and noise(); nothing is played beyond range
  function soundAt(x, y, z, fn, range = 30, k = 1) {
    if (!audioCtx || !sfxOn) return false;
    const dx = x - P.x, dz = z - P.z, d = Math.hypot(dx, dz, (y - P.y) * 0.5);
    if (d > range) return false;
    const g = audioCtx.createGain(); g.gain.value = k * (1 - d / range) / (1 + (d / 9) * (d / 9));
    let out = g;
    if (audioCtx.createStereoPanner) {
      const pn = audioCtx.createStereoPanner(); pn.pan.value = panOf(x, z);
      g.connect(pn); pn.connect(sfxBus);
    } else g.connect(sfxBus);
    OUT = out; try { fn(); } finally { OUT = null; }
    return true;
  }
  // -1 left … 1 right, as the camera looks
  function panOf(x, z) {
    const fx = cam.tx - cam.x, fz = cam.tz - cam.z, fl = Math.hypot(fx, fz) || 1, l = Math.hypot(x - cam.x, z - cam.z) || 1;
    return clamp(((x - cam.x) * -fz + (z - cam.z) * fx) / (fl * l) * PAN, -0.85, 0.85);
  }
  const PAN = 1; // the sign that puts the right of the screen in the right ear (checked by the tests)

  // ---------- footsteps: each ground has its own ----------
  // the ground of each zone (by index in ZONES); the open planet takes the one of the biome under your feet
  const STEP_ZONE = ["cristallo", "muschio", "ghiaccio", "pietra", "ghiaia", "sabbia", "sabbia", "sabbia", "ferro", "ferro", "muschio", "muschio", "erba", "erba", "sabbia", "sabbia", "cristallo", "cristallo", "cristallo"];
  STEP_ZONE[AST_Z[0]] = STEP_ZONE[AST_Z[1]] = "pietra"; // Astrea
  function stepKind(p = P) {
    if (Z.sea && SEA.lv > p.y + 0.02) return Z.swamp ? "fango" : "acqua";
    if (p.y - heightAt(p.x, p.z) > 0.12) return Z.open ? "metallo" : "pietra"; // on something built: floors, bridges, platforms
    if (Z.open) { const bk = bioAt(p.x, p.z); return bk ? STEP_ZONE[BIO[bk].z] : "sabbia"; }
    return STEP_ZONE[ZK] || "sabbia";
  }
  const STEPS = {
    sabbia(k) { noise(0.08 * k, 0.016 * k, 1500 * jit(), 0.7, 0, "bandpass"); noise(0.05, 0.012 * k, 260); },
    cristallo(k) { STEPS.sabbia(k); if (Math.random() < 0.3) tone(2600 + Math.random() * 1400, 0.12, "sine", 0.004 * k); },
    muschio(k) { noise(0.1 * k, 0.02 * k, 420 * jit(), 0.9); tone(150 * jit(), 0.08, "sine", 0.01 * k, 0, 0.6); },
    ghiaccio(k) { noise(0.05 * k, 0.012 * k, 4200 * jit(), 0.8, 0, "highpass"); tone(1700 * jit(), 0.05, "triangle", 0.005 * k, 0.005, 0.8); noise(0.04, 0.01 * k, 300); },
    pietra(k) { noise(0.035 * k, 0.022 * k, 2300 * jit(), 1.6, 0, "bandpass"); tone(210 * jit(), 0.05, "sine", 0.014 * k, 0, 0.7); },
    ghiaia(k) { noise(0.06, 0.018 * k, 1100 * jit(), 1, 0, "bandpass"); noise(0.05, 0.014 * k, 1700 * jit(), 1, 0.03, "bandpass"); noise(0.05, 0.01 * k, 250); },
    ferro(k) { STEPS.pietra(k); tone(880 * jit(), 0.12, "triangle", 0.003 * k, 0.01); },
    metallo(k) { tone(470 * jit(), 0.09, "square", 0.004 * k, 0, 0.9); tone(1240 * jit(), 0.16, "triangle", 0.006 * k); noise(0.03, 0.014 * k, 3200, 1, 0, "bandpass"); },
    acqua(k) { noise(0.16 * k, 0.03 * k, 900 * jit(), 0.6, 0, "bandpass"); tone(380 * jit(), 0.07, "sine", 0.008 * k, 0.03, 2.4); },
    fango(k) { noise(0.14 * k, 0.03 * k, 340 * jit(), 3); tone(95 * jit(), 0.12, "sine", 0.02 * k, 0.02, 1.9); },
    erba(k) { noise(0.07 * k, 0.012 * k, 3000 * jit(), 0.7, 0, "highpass"); noise(0.05, 0.01 * k, 380); },
  };
  let stepT = 0, lastStep = "";

  // ---------- the voices of the creatures: a call now and then, a warning before they attack, a cry when they fall ----------
  const VOICE = {
    swarm: { call() { for (let i = 0; i < 3; i++) tone(1900 * jit(), 0.03, "square", 0.006, i * 0.045, 1.25); }, warn() { tone(700, 0.25, "sawtooth", 0.01, 0, 2.2); }, die() { tone(2400, 0.12, "square", 0.008, 0, 0.3); } },
    nest: { call() { tone(62, 0.6, "sine", 0.05, 0, 1.15); noise(0.5, 0.02, 220, 2); }, warn() { tone(62, 0.4, "sine", 0.05); }, die() { noise(0.6, 0.06, 400, 1.5); tone(80, 0.6, "sine", 0.05, 0, 0.4); } },
    armor: { call() { tone(85 * jit(), 0.35, "sawtooth", 0.02, 0, 0.75); noise(0.3, 0.02, 300, 2); }, warn() { tone(70, 0.5, "sawtooth", 0.03, 0, 1.4); noise(0.4, 0.03, 500, 1.2); }, die() { tone(110, 0.5, "sawtooth", 0.03, 0, 0.35); } },
    spit: { call() { [0, 0.07, 0.14].forEach((d) => tone(260 * jit(), 0.06, "sine", 0.02, d, 1.8)); }, warn() { tone(180, 0.45, "sine", 0.03, 0, 3); }, die() { noise(0.3, 0.04, 800, 2, 0, "bandpass"); tone(400, 0.2, "sine", 0.02, 0, 0.3); } },
    fly: { call() { tone(880 * jit(), 0.3, "triangle", 0.012, 0, 1.35); tone(1320 * jit(), 0.2, "sine", 0.006, 0.08, 0.8); }, warn() { tone(1200, 0.4, "triangle", 0.02, 0, 0.5); }, die() { tone(1500, 0.3, "triangle", 0.02, 0, 0.25); } },
    crab: { call() { tone(2600 * jit(), 0.02, "square", 0.01); tone(2300 * jit(), 0.02, "square", 0.01, 0.09); }, warn() { [0, 0.06, 0.12, 0.18].forEach((d) => tone(2400, 0.02, "square", 0.012, d)); }, die() { noise(0.2, 0.05, 1800, 1.5, 0, "bandpass"); } },
    eel: { call() { noise(0.4, 0.015, 3000, 0.7, 0, "highpass"); tone(120, 0.4, "square", 0.006, 0, 1.1); }, warn() { tone(110, 0.5, "square", 0.015, 0, 2); noise(0.5, 0.03, 2500, 0.7, 0, "highpass"); }, die() { tone(300, 0.4, "square", 0.012, 0, 0.3); } },
    jelly: { call() { tone(520 * jit(), 0.4, "sine", 0.015, 0, 0.5); }, warn() { for (let i = 0; i < 5; i++) noise(0.03, 0.03, 5000, 1, i * 0.07, "highpass"); }, die() { tone(700, 0.5, "sine", 0.02, 0, 0.3); } },
    spark: { call() { for (let i = 0; i < 3; i++) noise(0.02, 0.025, 6000, 1, Math.random() * 0.2, "highpass"); }, warn() { tone(400, 0.3, "sawtooth", 0.015, 0, 4); }, die() { noise(0.25, 0.06, 3000, 0.6, 0, "highpass"); } },
    beetle: { call() { tone(60, 0.4, "sawtooth", 0.015, 0, 1); tone(120, 0.4, "square", 0.006); }, warn() { tone(900, 0.6, "sine", 0.015, 0, 3.5); }, die() { tone(2000, 0.4, "sine", 0.015, 0, 0.1); noise(0.3, 0.05, 1500, 1); } },
    plant: { call() { tone(170 * jit(), 0.4, "sawtooth", 0.008, 0, 0.8); noise(0.15, 0.015, 700, 3, 0.1, "bandpass"); }, warn() { tone(150, 0.4, "sawtooth", 0.012, 0, 1.6); }, die() { noise(0.3, 0.05, 600, 3, 0, "bandpass"); tone(220, 0.4, "sawtooth", 0.015, 0, 0.3); } },
    toad: { call() { [0, 0.07, 0.14].forEach((d) => tone(120 * jit(), 0.06, "square", 0.012, d, 1.3)); }, warn() { tone(90, 0.4, "square", 0.015, 0, 2.6); }, die() { tone(160, 0.3, "square", 0.015, 0, 0.4); } },
    ray: { call() { tone(640 * jit(), 0.5, "sine", 0.015, 0, 1.5); tone(960 * jit(), 0.35, "triangle", 0.006, 0.1, 1.3); }, warn() { tone(500, 0.6, "sine", 0.02, 0, 2.4); }, die() { tone(900, 0.6, "sine", 0.02, 0, 0.3); } },
    worm: { call() { noise(0.5, 0.02, 300, 1, 0, "bandpass"); }, warn() { noise(0.9, 0.05, 220, 0.7); tone(70, 0.6, "sawtooth", 0.015, 0, 1.4); }, die() { noise(0.4, 0.06, 500, 1.5); tone(140, 0.3, "sawtooth", 0.02, 0, 0.4); } },
    scorp: { call() { [0, 0.05, 0.1, 0.15].forEach((d) => tone(2400 * jit(), 0.02, "square", 0.004, d, 1)); }, warn() { tone(1800, 0.3, "square", 0.008, 0, 0.5); noise(0.3, 0.03, 3500, 1, 0, "highpass"); }, die() { noise(0.25, 0.05, 2000, 1); } },
    gspider: { call() { [0, 0.04, 0.08].forEach((d) => tone(2600 * jit(), 0.03, "sine", 0.006, d, 1.3)); }, warn() { tone(1900, 0.35, "sine", 0.012, 0, 1.4); tone(2850, 0.3, "triangle", 0.005, 0.05, 1.3); }, die() { for (let i = 0; i < 5; i++) tone(1800 + Math.random() * 2200, 0.25, "sine", 0.012, i * 0.03, 0.6); noise(0.2, 0.04, 4000, 1, 0, "highpass"); } },
    gmoth: { call() { tone(1400 * jit(), 0.4, "sine", 0.008, 0, 1.2); tone(2100 * jit(), 0.3, "sine", 0.004, 0.08, 0.9); }, warn() { tone(1200, 0.5, "sine", 0.015, 0, 2); }, die() { for (let i = 0; i < 4; i++) tone(2000 + Math.random() * 2000, 0.3, "sine", 0.012, i * 0.04, 0.5); } },
    puffer: { call() { noise(0.4, 0.015, 600, 1, 0, "bandpass"); tone(220 * jit(), 0.3, "sine", 0.01, 0, 1.4); }, warn() { tone(160, 0.6, "sine", 0.02, 0, 3); noise(0.6, 0.03, 900, 0.8, 0, "bandpass"); }, die() { noise(0.3, 0.06, 1200, 0.8); } },
    // the animals of the open planet: the grazers low in the herd and a yelp when they bolt, the sky lanterns ring softly
    grazer: { call() { tone(170 * jit(), 0.55, "sine", 0.03, 0, 0.82); tone(340 * jit(), 0.4, "triangle", 0.006, 0.05, 0.85); }, warn() { tone(420 * jit(), 0.14, "triangle", 0.02, 0, 1.5); }, die() {} },
    lantern: { call() { const f = [1046, 1175, 1318, 1568][(Math.random() * 4) | 0]; tone(f, 0.9, "sine", 0.012); tone(f * 1.5, 0.6, "sine", 0.004, 0.05); }, warn() {}, die() {} },
  };
  // the bosses: each roars in its own way
  const ROARS = {
    madre() { noise(1.2, 0.12, 300, 1.5); tone(90, 1.0, "sawtooth", 0.05, 0, 0.6); for (let i = 0; i < 6; i++) tone(1700 * jit(), 0.04, "square", 0.008, 0.3 + i * 0.06, 1.3); },
    lev() { tone(110, 1.6, "sine", 0.09, 0, 0.55); tone(165, 1.4, "triangle", 0.03, 0.1, 0.6); noise(1.6, 0.08, 250, 0.8); },
    nembo() { noise(1.8, 0.16, 180, 0.6); noise(0.5, 0.08, 3000, 0.5, 0, "highpass"); tone(55, 1.4, "sawtooth", 0.04, 0, 0.7); },
    gorgo() { noise(1.2, 0.1, 260, 3); for (let i = 0; i < 6; i++) tone(90 + Math.random() * 60, 0.1, "sine", 0.03, i * 0.12, 2); tone(70, 1.1, "sawtooth", 0.05, 0, 0.6); },
    velara() { tone(700, 0.9, "sine", 0.04, 0, 1.6); tone(1050, 0.7, "triangle", 0.02, 0.1, 0.7); noise(1.2, 0.06, 1400, 0.6, 0, "bandpass"); },
    faro() { tone(98, 1.8, "sine", 0.07, 0, 0.6); tone(147, 1.6, "triangle", 0.03, 0.05, 0.6); for (let i = 0; i < 7; i++) tone([523, 659, 784, 988, 1175, 1319, 1568][i], 0.9, "sine", 0.014, 0.15 + i * 0.09, 0.8); noise(1.0, 0.05, 500, 0.8); },
    colosso() { tone(110, 1.6, "sawtooth", 0.05, 0, 0.6); tone(220, 1.2, "square", 0.015, 0.1, 0.7); for (let i = 0; i < 7; i++) tone(1200 + Math.random() * 2400, 0.5, "sine", 0.015, 0.2 + i * 0.08, 0.7); noise(1.2, 0.08, 300, 0.7); },
    divo() { noise(1.8, 0.14, 160, 0.7); tone(48, 1.6, "sawtooth", 0.06, 0, 0.5); tone(72, 1.2, "square", 0.02, 0.15, 0.6); noise(0.8, 0.06, 900, 1.2, 0.3, "bandpass"); },
  };
  // now and then one creature near you lets itself be heard (one at a time, more often when there are many)
  let callT = 2, aniT = 3;
  function updateVoices(dt) {
    if (!audioCtx || !sfxOn) return;
    if ((callT -= dt) <= 0) {
      let n = 0, pick = null;
      for (const e of EN) {
        if (!e.on || e.dead || hidden(e) || !VOICE[e.type]) continue;
        if (Math.abs(e.x - P.x) > 28 || Math.abs(e.z - P.z) > 28) continue;
        n++; if (Math.random() * n < 1) pick = e;
      }
      callT = n ? fr(1.4, 3) / Math.min(3, 1 + n * 0.25) : 1.5;
      if (pick) soundAt(pick.x, pick.y, pick.z, VOICE[pick.type].call, 30, 1.2);
    }
    if (Z.open && (aniT -= dt) <= 0) {
      aniT = fr(2.5, 6);
      const a = ANI[(Math.random() * ANI.length) | 0];
      if (a && !a.far) soundAt(a.x, a.y, a.z, a.k === "j" ? VOICE.lantern.call : a.st === "flee" ? VOICE.grazer.warn : VOICE.grazer.call, 40, 1.2);
    }
  }

  let sndShotT = 0;
  const SND = {
    shot() { if (clock - sndShotT < 0.05) return; sndShotT = clock; tone(880, 0.09, "square", 0.018, 0, 0.35); noise(0.05, 0.02, 3000); },
    hit() { tone(320, 0.06, "square", 0.02, 0, 0.6); },
    clank() { tone(1400, 0.05, "square", 0.015, 0, 1.4); tone(2100, 0.04, "triangle", 0.012, 0.02); },
    // e: the creature that falls, which adds its own cry
    die(e) { noise(0.25, 0.06, 900); tone(220, 0.2, "sawtooth", 0.02, 0, 0.4); if (e && VOICE[e.type]) soundAt(e.x, e.y, e.z, VOICE[e.type].die, 40, 1.6); },
    boom() { noise(0.7, 0.14, 500, 0.7); tone(70, 0.5, "sine", 0.1, 0, 0.5); },
    pick() { tone(1046, 0.07, "sine", 0.03); tone(1568, 0.09, "sine", 0.025, 0.05); },
    rare() { [784, 988, 1175, 1568].forEach((f, i) => tone(f, 0.14, "sine", 0.035, i * 0.07)); },
    hurt() { tone(180, 0.18, "sawtooth", 0.04, 0, 0.5); noise(0.12, 0.04, 700); },
    beacon() { [523, 659, 784, 1046].forEach((f, i) => tone(f, 0.3, "triangle", 0.035, i * 0.09)); },
    over() { noise(0.4, 0.05, 2500, 0.5, 0, "highpass"); tone(300, 0.3, "square", 0.02, 0, 0.5); },
    dodge() { noise(0.22, 0.05, 1500, 0.7, 0, "bandpass"); },
    // the warning before an attack stays the same for all (it is a signal to the player), with the creature's voice on top
    tele(e) { tone(500, 0.18, "sawtooth", 0.012, 0, 1.6); if (e && VOICE[e.type]) soundAt(e.x, e.y, e.z, VOICE[e.type].warn, 34, 1.4); },
    ora() { tone(1320, 0.05, "sine", 0.02); tone(990, 0.06, "sine", 0.02, 0.06); },
    piece() { [392, 523, 659, 784, 1046].forEach((f, i) => tone(f, 0.4, "triangle", 0.04, i * 0.1)); },
    roar() { (Z.lev ? ROARS.lev : Z.nembo ? ROARS.nembo : Z.gorgo ? ROARS.gorgo : Z.velara ? ROARS.velara : Z.divo ? ROARS.divo : Z.colosso ? ROARS.colosso : Z.faro ? ROARS.faro : ROARS.madre)(); },
    throw() { noise(0.15, 0.03, 900, 1, 0, "bandpass"); },
    // a footstep on the ground under the astronaut (kind: one of STEPS), k louder for a landing
    step(kind, k = 1) { if (clock - stepT < 0.08) return; stepT = clock; lastStep = kind || stepKind(); STEPS[lastStep](k); },
    land() { stepT = 0; SND.step(stepKind(), 1.8); },
    pad() { tone(660, 0.2, "sine", 0.04); tone(990, 0.3, "sine", 0.03, 0.08); },
    lift() { noise(3, 0.08, 220, 0.8); tone(55, 2.8, "sawtooth", 0.03, 0, 0.4); },
    launch() { noise(3.4, 0.15, 420, 0.6); noise(2.5, 0.05, 2400, 0.5, 0.2, "highpass"); tone(62, 3, "sawtooth", 0.05, 0, 2.2); },
    zap() { noise(0.6, 0.12, 2600, 0.5, 0, "highpass"); noise(0.9, 0.1, 160, 0.7, 0.05); tone(48, 0.8, "sawtooth", 0.04, 0.03, 0.5); },
  };

  // ---------- music: a theme for every zone, played on the fly ----------
  // Each theme: tempo, root (MIDI note of the bass), scale, the chord of each bar (degrees of the scale), and its
  // instruments: a pad that holds the chord, a bass on a 16-step pattern, a melody made up bar by bar (the same
  // 8 bars come back, so it sounds like a tune), arpeggios or bells. Drums come in when a fight starts near you
  // (in the boss zones they are always there).
  const NOTE = (m) => 440 * Math.pow(2, (m - 69) / 12);
  const SCALES = { maj: [0, 2, 4, 5, 7, 9, 11], min: [0, 2, 3, 5, 7, 8, 10], dor: [0, 2, 3, 5, 7, 9, 10], lyd: [0, 2, 4, 6, 7, 9, 11], phr: [0, 1, 3, 5, 7, 8, 10], mix: [0, 2, 4, 5, 7, 9, 10], hmin: [0, 2, 3, 5, 7, 8, 11] };
  const B_SLOW = [1, 0, 0, 0, 0, 0, 0, 0, 5, 0, 0, 0, 0, 0, 0, 0], B_WALK = [1, 0, 0, 0, 5, 0, 0, 0, 8, 0, 0, 0, 5, 0, 0, 0];
  const B_SWAY = [1, 0, 0, 0, 0, 0, 5, 0, 0, 0, 8, 0, 0, 0, 5, 0], B_DRIVE = [1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 5, 0, 8, 0], B_PULSE = [1, 0, 0, 1, 0, 0, 1, 0, 1, 0, 0, 1, 0, 0, 5, 0];
  const BOSS = { bpm: 128, sc: "hmin", prog: [0, 0, 5, 4], pad: "sawtooth", padV: 0.006, bass: B_DRIVE, bassT: "sawtooth", bassV: 0.03, lead: "square", leadV: 0.009, dens: 0.55, drums: "rock", always: true, echo: 0.15 };
  const THEMES = {
    // the title screen and the world picker: wide and hopeful
    titolo: { bpm: 72, root: 50, sc: "lyd", prog: [0, 4, 5, 3], pad: "triangle", bass: B_SLOW, lead: "sine", leadV: 0.016, dens: 0.3, bell: 0.2, echo: 0.45, seed: 1 },
    // Vesper: the open planet around the base
    vesper: { bpm: 80, root: 43, sc: "maj", prog: [0, 5, 3, 4], pad: "triangle", bass: B_WALK, lead: "triangle", leadV: 0.014, dens: 0.35, arp: "sine", echo: 0.3, drums: "soft", seed: 2 },
    // Piana dei Cristalli: bright, with crystal bells
    z0: { bpm: 92, root: 50, sc: "lyd", prog: [0, 1, 0, 4], pad: "triangle", bass: B_WALK, lead: "sine", leadV: 0.016, dens: 0.45, bell: 0.35, echo: 0.35, drums: "soft", seed: 3 },
    // Giungla dei Funghi: mysterious, woody plucks and hand drums
    z1: { bpm: 84, root: 40, sc: "dor", prog: [0, 3, 0, 6], pad: "sine", padV: 0.016, bass: B_SWAY, lead: "triangle", leadV: 0.016, dens: 0.4, pluck: true, arp: "sine", echo: 0.25, drums: "hand", seed: 4 },
    // Grotte di Ghiaccio: slow, glassy, a long echo and no drums
    z2: { bpm: 64, root: 45, sc: "min", prog: [0, 5, 2, 6], pad: "sine", padV: 0.018, bass: B_SLOW, lead: "sine", leadV: 0.014, dens: 0.25, bell: 0.5, echo: 0.6, drums: "soft", seed: 5 },
    // Rovine Antiche: an old scale, a plucked string and a frame drum
    z3: { bpm: 78, root: 50, sc: "phr", prog: [0, 1, 0, 6], pad: "triangle", padV: 0.01, bass: B_SWAY, lead: "triangle", leadV: 0.018, dens: 0.45, pluck: true, echo: 0.3, drums: "hand", seed: 6 },
    // Cratere dello Schianto: the Mother of the Swarm
    z4: { ...BOSS, root: 36, seed: 7 },
    // the crater seen from the open planet: the same tune, without the fight
    z4q: { ...BOSS, root: 36, bpm: 100, bass: B_PULSE, pad: "triangle", padV: 0.01, lead: "triangle", always: false, dens: 0.35, seed: 7 },
    // Nerea, Isole delle Maree: a gentle sway and the sea
    z6: { bpm: 88, root: 41, sc: "maj", prog: [0, 3, 4, 3], pad: "sine", padV: 0.016, bass: B_SWAY, lead: "sine", leadV: 0.016, dens: 0.4, arp: "triangle", echo: 0.4, swell: [700, 0.02], drums: "soft", seed: 8 },
    z7: { ...BOSS, root: 41, sc: "min", prog: [0, 5, 3, 4], swell: [600, 0.025], seed: 9 },
    // Brontea, Altopiani di Ferro: stormy, low toms
    z8: { bpm: 100, root: 35, sc: "min", prog: [0, 5, 6, 4], pad: "sawtooth", padV: 0.006, bass: B_PULSE, bassT: "sawtooth", bassV: 0.03, lead: "square", leadV: 0.008, dens: 0.4, echo: 0.25, drums: "tom", seed: 10 },
    z9: { ...BOSS, root: 35, bpm: 132, prog: [0, 6, 5, 4], seed: 11 },
    // Limora, Paludi di Spore: slow and wobbly, bubbles in the mud
    z10: { bpm: 72, root: 43, sc: "dor", prog: [0, 3, 6, 3], pad: "triangle", padV: 0.012, bass: B_SWAY, bassV: 0.06, lead: "triangle", leadV: 0.014, dens: 0.3, pluck: true, echo: 0.35, bubbles: true, drums: "hand", seed: 12 },
    z11: { ...BOSS, root: 43, bpm: 116, sc: "phr", prog: [0, 1, 0, 6], bubbles: true, seed: 13 },
    // Zefira, Arcipelago dei Venti: airy, high arpeggios and the wind
    z12: { bpm: 96, root: 45, sc: "lyd", prog: [0, 4, 1, 4], pad: "sine", padV: 0.016, bass: B_WALK, lead: "sine", leadV: 0.016, dens: 0.45, arp: "sine", bell: 0.2, echo: 0.45, swell: [1600, 0.012], drums: "soft", seed: 14 },
    z13: { ...BOSS, root: 45, bpm: 126, sc: "min", prog: [0, 5, 6, 4], swell: [1600, 0.015], seed: 15 },
    // Arenia, Mare delle Dune: hot and slow, a plucked string, hand drums and the wind over the sand
    z14: { bpm: 76, root: 40, sc: "hmin", prog: [0, 1, 0, 6], pad: "triangle", padV: 0.012, bass: B_SWAY, lead: "triangle", leadV: 0.016, dens: 0.4, pluck: true, echo: 0.4, swell: [500, 0.014], drums: "hand", seed: 16 },
    z15: { ...BOSS, root: 40, bpm: 120, prog: [0, 1, 6, 5], swell: [400, 0.02], seed: 17 },
    // Ialina, Foresta di Cristallo: glassy bells over a slow pad, a soft echo, very little drums
    z16: { bpm: 72, root: 50, sc: "lyd", prog: [0, 5, 3, 4], pad: "sine", padV: 0.016, bass: B_SWAY, lead: "sine", leadV: 0.014, dens: 0.35, arp: "sine", bell: 0.35, echo: 0.55, swell: [2200, 0.01], drums: "soft", seed: 18 },
    z17: { bpm: 66, root: 47, sc: "dor", prog: [0, 3, 5, 4], pad: "sine", padV: 0.018, bass: B_SLOW, lead: "sine", leadV: 0.013, dens: 0.28, arp: "sine", bell: 0.55, echo: 0.65, swell: [1800, 0.01], drums: "soft", seed: 21 },
    z18: { ...BOSS, root: 50, bpm: 128, sc: "min", prog: [0, 6, 5, 4], swell: [2000, 0.015], seed: 19 },
  };
  // Astrea: the plain of the lenses, still and bright with bells; the top of the lighthouse, the last fight
  THEMES["z" + AST_Z[0]] = { bpm: 70, root: 47, sc: "lyd", prog: [0, 4, 5, 3], pad: "sine", padV: 0.018, bass: B_SLOW, lead: "sine", leadV: 0.015, dens: 0.32, arp: "sine", bell: 0.45, echo: 0.6, swell: [1800, 0.01], drums: "soft", seed: 22 };
  THEMES["z" + AST_Z[1]] = { ...BOSS, root: 47, bpm: 132, sc: "min", prog: [0, 5, 3, 6], bell: 0.3, swell: [1800, 0.012], seed: 23 };
  // the Arena of the Echoes: drums and a low, steady pulse
  THEMES["z" + AR_Z] = { ...BOSS, root: 38, bpm: 124, sc: "phr", prog: [0, 1, 5, 6], swell: [900, 0.014], seed: 24 };
  // which theme fits the moment
  function musicWant() {
    if (state === "menu") return "titolo";
    if (state === "over" || state === "end" || !Z) return "";
    if (Z.open) { const bk = bioAt(P.x, P.z); return bk ? (BIO[bk].z === 4 ? "z4q" : "z" + BIO[bk].z) : "vesper"; }
    return THEMES["z" + ZK] ? "z" + ZK : "vesper";
  }
  // fight: drums when creatures hunt you nearby (or a boss is out)
  function musicFight() {
    if (boss.on || LEV.on || NB.on || GG.on || VL.on || DV.on || CO.on || FA.on) return true;
    for (const e of EN) if (e.on && !e.dead && !hidden(e) && e.st !== "flee" && Math.abs(e.x - P.x) < 22 && Math.abs(e.z - P.z) < 22) return true;
    return false;
  }
  const MU = { key: "", want: "", wantT: 0, fade: 0, next: 0, step: 0, mel: null, fight: 0, fightT: 0, last: 0, notes: 0 };
  // one note of the music: attack, hold, release; echo: how much of it goes to the echo
  function mnote(freq, t, dur, type, vol, att = 0.01, rel = 0.1, echo = 0) {
    const o = audioCtx.createOscillator(), g = audioCtx.createGain();
    o.type = type; o.frequency.value = freq;
    g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(vol, t + att); g.gain.setValueAtTime(vol, t + Math.max(att, dur)); g.gain.linearRampToValueAtTime(0, t + Math.max(att, dur) + rel);
    o.connect(g).connect(musDry);
    if (echo > 0) { const s = audioCtx.createGain(); s.gain.value = echo; g.connect(s).connect(musEcho); }
    o.start(t); o.stop(t + Math.max(att, dur) + rel + 0.05); MU.notes++;
  }
  // a plucked note: falls away at once, like a string or a wooden bar
  function mpluck(freq, t, type, vol, echo, len = 0.35) {
    const o = audioCtx.createOscillator(), g = audioCtx.createGain();
    o.type = type; o.frequency.value = freq;
    g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(vol, t + 0.004); g.gain.exponentialRampToValueAtTime(0.0001, t + len);
    o.connect(g).connect(musDry);
    if (echo > 0) { const s = audioCtx.createGain(); s.gain.value = echo; g.connect(s).connect(musEcho); }
    o.start(t); o.stop(t + len + 0.05); MU.notes++;
  }
  function mnoise(t, dur, vol, f, q, type = "lowpass", att = 0.002) {
    const s = audioCtx.createBufferSource(), fl = audioCtx.createBiquadFilter(), g = audioCtx.createGain();
    s.buffer = noiseBuf; s.loop = true; fl.type = type; fl.frequency.value = f; fl.Q.value = q;
    g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(vol, t + att); g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    s.connect(fl).connect(g).connect(musDry); s.start(t, Math.random() * 0.3); s.stop(t + dur + 0.05); MU.notes++;
  }
  function mdrum(f, t, dur, vol, slide = 0.4, type = "sine") {
    const o = audioCtx.createOscillator(), g = audioCtx.createGain();
    o.type = type; o.frequency.setValueAtTime(f, t); o.frequency.exponentialRampToValueAtTime(Math.max(30, f * slide), t + dur);
    g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    o.connect(g).connect(musDry); o.start(t); o.stop(t + dur + 0.05); MU.notes++;
  }
  // the melody of one bar: a walk on the scale, on a chord note at the start of each half bar; the
  // fourth bar of every four comes home to the root. The same 8 bars come back, so the tune can be learnt
  function barMelody(th, bar, deg) {
    const r = mulberry(th.seed * 977 + (bar % 8) * 131), out = new Array(16).fill(null);
    let d = deg + [0, 2, 4][(r() * 3) | 0];
    const home = bar % 4 === 3;
    for (let i = 0; i < 16; i += 2) {
      const strong = i % 8 === 0;
      if (home && i > 8) break;
      if (r() > (strong ? th.dens + 0.35 : th.dens)) continue;
      d += [-2, -1, -1, 0, 1, 1, 2][(r() * 7) | 0];
      if (strong) { let best = d, bd = 99; for (const c of [deg, deg + 2, deg + 4, deg + 7, deg - 3]) if (Math.abs(c - d) < bd) { bd = Math.abs(c - d); best = c; } d = best; }
      d = clamp(d, deg - 3, deg + 9);
      out[i] = [home && i === 8 ? deg + 7 : d, home && i === 8 ? 8 : r() < 0.3 ? 4 : 2];
    }
    return out;
  }
  function musicStep(th, s, t) {
    const i16 = s % 16, bar = (s / 16) | 0, sc = SCALES[th.sc], deg = th.prog[bar % th.prog.length], s16 = 60 / th.bpm / 4;
    const pitch = (d, oct) => NOTE(th.root + 12 * oct + sc[((d % 7) + 7) % 7] + 12 * Math.floor(d / 7));
    const fight = th.always || MU.fight > 0.5, echo = th.echo || 0;
    if (i16 === 0) {
      MU.mel = th.lead ? barMelody(th, bar, deg) : null;
      if (th.pad) for (const k of [0, 2, 4]) { mnote(pitch(deg + k, 1), t, s16 * 15, th.pad, th.padV ?? 0.012, s16 * 4, s16 * 5, echo * 0.5); if (th.pad !== "sawtooth") mnote(pitch(deg + k, 1) * 1.004, t, s16 * 15, th.pad, (th.padV ?? 0.012) * 0.6, s16 * 5, s16 * 5); }
      if (th.swell && bar % 2 === 0) mnoise(t, s16 * 30, th.swell[1], th.swell[0], 0.7, "bandpass", s16 * 12);
    }
    const b = th.bass && (fight && th.drums && !th.always && th.bass[i16] === 0 && i16 % 4 === 2 ? 0 : th.bass[i16]);
    if (b) mnote(pitch(deg + (b === 5 ? 4 : 0), 0) * (b === 8 ? 2 : 1), t, s16 * (th.bass === B_DRIVE ? 1.2 : 3), th.bassT || "triangle", th.bassV ?? 0.05, 0.006, 0.08);
    const m = MU.mel && MU.mel[i16];
    if (m) {
      const f = pitch(m[0], th.lead === "square" || th.lead === "sawtooth" ? 2 : 3);
      if (th.pluck) mpluck(f, t, th.lead, (th.leadV ?? 0.016) * 1.4, echo, s16 * m[1] * 1.2);
      else mnote(f, t, s16 * m[1] * 0.85, th.lead, th.leadV ?? 0.016, 0.02, s16 * 1.5, echo);
    }
    if (th.arp && i16 % 2 === 0 && (bar % 2 === 1 || fight)) mpluck(pitch(deg + [0, 2, 4, 7, 4, 2, 0, 4][(i16 / 2) | 0], 3), t, th.arp, 0.006, echo, s16 * 2);
    if (th.bell && i16 % 4 === 0 && mulberry(th.seed * 31 + s)() < th.bell) mpluck(pitch(deg + [0, 2, 4, 7][(i16 / 4) | 0], 4), t, "sine", 0.008, Math.max(echo, 0.4), s16 * 8);
    if (th.bubbles && mulberry(th.seed * 7 + s)() < 0.12) mdrum(180 + (s * 37 % 140), t, 0.09, 0.012, 2.2);
    if (!fight || !th.drums) return;
    const D = th.drums;
    if (D === "soft") { if (i16 === 0 || i16 === 8) mdrum(110, t, 0.25, 0.06, 0.35); if (i16 % 4 === 2) mnoise(t, 0.04, 0.008, 7000, 0.7, "highpass"); }
    else if (D === "hand") { if (i16 === 0 || i16 === 6 || i16 === 10) mdrum(190, t, 0.14, 0.05, 0.6); if (i16 === 4 || i16 === 12) { mdrum(330, t, 0.08, 0.035, 0.7); mnoise(t, 0.06, 0.015, 2500, 1.5, "bandpass"); } if (i16 % 2 === 1) mnoise(t, 0.03, 0.005, 6000, 0.7, "highpass"); }
    else if (D === "tom") { if (i16 === 0 || i16 === 3 || i16 === 8) mdrum(95, t, 0.3, 0.07, 0.4); if (i16 === 10 || i16 === 14) mdrum(140, t, 0.2, 0.05, 0.5); if (i16 % 2 === 0) mnoise(t, 0.03, 0.006, 8000, 0.7, "highpass"); }
    else if (D === "rock") { if (i16 === 0 || i16 === 6 || i16 === 8 || i16 === 11) mdrum(120, t, 0.22, 0.09, 0.3); if (i16 === 4 || i16 === 12) { mnoise(t, 0.14, 0.04, 1800, 0.8, "bandpass"); mdrum(200, t, 0.08, 0.03, 0.6, "triangle"); } if (i16 % 2 === 0) mnoise(t, 0.03, 0.009, 8000, 0.7, "highpass"); }
  }
  // every frame: picks the theme, fades between themes and schedules the next notes a little ahead
  function musicTick() {
    if (!audioCtx || audioCtx.state !== "running") return;
    const now = audioCtx.currentTime, dt = Math.min(1, now - (MU.last || now)); MU.last = now;
    const want = musicOn ? musicWant() : "";
    if (want !== MU.want) { MU.want = want; MU.wantT = 0; } else MU.wantT += dt;
    // a new theme waits a moment (crossing the edge of a biome back and forth doesn't change it), then the old one fades out
    if (MU.key !== MU.want && (MU.wantT > 1.5 || !MU.key || !MU.want || state === "menu")) MU.fade = Math.max(MU.fade, 0.001);
    if (MU.fade > 0) {
      MU.fade += dt;
      if (MU.fade > 1.2 || !MU.key) { MU.fade = 0; MU.key = MU.want; MU.step = 0; MU.next = now + 0.1; MU.mel = null; }
    }
    const th = THEMES[MU.key];
    const f = musicFight(); MU.fightT = f ? 0 : MU.fightT + dt; MU.fight = f ? 1 : MU.fightT > 6 ? 0 : MU.fight;
    const vol = !th || MU.fade > 0 ? 0 : state === "paused" || state === "shop" || MAP.open ? 0.25 : 0.55;
    musBus.gain.setTargetAtTime(vol, now, MU.fade > 0 ? 0.3 : 0.5);
    if (!th) return;
    if (MU.next < now - 0.3) MU.next = now + 0.05; // after a pause of the page: start again from now, not with a burst of late notes
    const ahead = clamp(dt * 2, 0.2, 0.7); // further ahead when frames come slowly, so no note is late
    while (MU.next < now + ahead) { musicStep(th, MU.step, MU.next); MU.next += 60 / th.bpm / 4; MU.step++; }
  }
