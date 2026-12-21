  // ---------- sound (starts on the first click, as browsers require) ----------
  let audioCtx = null, noiseBuf = null, master = null;
  function audioOn() {
    if (!audioCtx) {
      try {
        audioCtx = new (window.AudioContext || window.webkitAudioContext)(); master = audioCtx.createGain(); master.gain.value = 0.8; master.connect(audioCtx.destination);
        noiseBuf = audioCtx.createBuffer(1, audioCtx.sampleRate * 0.6, audioCtx.sampleRate); const d = noiseBuf.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
      } catch { audioCtx = null; }
    }
    if (audioCtx && audioCtx.state === "suspended") audioCtx.resume();
  }
  function tone(freq, dur, type = "triangle", vol = 0.04, delay = 0, slide = 0) {
    if (!audioCtx) return;
    const t = audioCtx.currentTime + delay, o = audioCtx.createOscillator(), g = audioCtx.createGain();
    o.type = type; o.frequency.setValueAtTime(freq, t); if (slide) o.frequency.exponentialRampToValueAtTime(Math.max(30, freq * slide), t + dur);
    g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(vol, t + 0.006); g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    o.connect(g).connect(master); o.start(t); o.stop(t + dur + 0.02);
  }
  function noise(dur, vol = 0.05, f = 1200, q = 0.8, delay = 0, type = "lowpass") {
    if (!audioCtx || !noiseBuf) return;
    const t = audioCtx.currentTime + delay, s = audioCtx.createBufferSource(), fl = audioCtx.createBiquadFilter(), g = audioCtx.createGain();
    s.buffer = noiseBuf; s.loop = true; fl.type = type; fl.frequency.value = f; fl.Q.value = q;
    g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    s.connect(fl).connect(g).connect(master); s.start(t); s.stop(t + dur + 0.02);
  }
  let sndShotT = 0;
  const SND = {
    shot() { if (clock - sndShotT < 0.05) return; sndShotT = clock; tone(880, 0.09, "square", 0.018, 0, 0.35); noise(0.05, 0.02, 3000); },
    hit() { tone(320, 0.06, "square", 0.02, 0, 0.6); },
    clank() { tone(1400, 0.05, "square", 0.015, 0, 1.4); tone(2100, 0.04, "triangle", 0.012, 0.02); },
    die() { noise(0.25, 0.06, 900); tone(220, 0.2, "sawtooth", 0.02, 0, 0.4); },
    boom() { noise(0.7, 0.14, 500, 0.7); tone(70, 0.5, "sine", 0.1, 0, 0.5); },
    pick() { tone(1046, 0.07, "sine", 0.03); tone(1568, 0.09, "sine", 0.025, 0.05); },
    rare() { [784, 988, 1175, 1568].forEach((f, i) => tone(f, 0.14, "sine", 0.035, i * 0.07)); },
    hurt() { tone(180, 0.18, "sawtooth", 0.04, 0, 0.5); noise(0.12, 0.04, 700); },
    beacon() { [523, 659, 784, 1046].forEach((f, i) => tone(f, 0.3, "triangle", 0.035, i * 0.09)); },
    over() { noise(0.4, 0.05, 2500, 0.5, 0, "highpass"); tone(300, 0.3, "square", 0.02, 0, 0.5); },
    dodge() { noise(0.22, 0.05, 1500, 0.7, 0, "bandpass"); },
    tele() { tone(500, 0.18, "sawtooth", 0.012, 0, 1.6); },
    ora() { tone(1320, 0.05, "sine", 0.02); tone(990, 0.06, "sine", 0.02, 0.06); },
    piece() { [392, 523, 659, 784, 1046].forEach((f, i) => tone(f, 0.4, "triangle", 0.04, i * 0.1)); },
    roar() { noise(1.2, 0.12, 300, 1.5); tone(90, 1.0, "sawtooth", 0.05, 0, 0.6); },
    throw() { noise(0.15, 0.03, 900, 1, 0, "bandpass"); },
    step() { noise(0.05, 0.012, 300); },
    pad() { tone(660, 0.2, "sine", 0.04); tone(990, 0.3, "sine", 0.03, 0.08); },
    lift() { noise(3, 0.08, 220, 0.8); tone(55, 2.8, "sawtooth", 0.03, 0, 0.4); },
    launch() { noise(3.4, 0.15, 420, 0.6); noise(2.5, 0.05, 2400, 0.5, 0.2, "highpass"); tone(62, 3, "sawtooth", 0.05, 0, 2.2); },
    zap() { noise(0.6, 0.12, 2600, 0.5, 0, "highpass"); noise(0.9, 0.1, 160, 0.7, 0.05); tone(48, 0.8, "sawtooth", 0.04, 0.03, 0.5); },
  };

