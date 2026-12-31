// Suono e movimento, scelti una volta per tutti i giochi nelle Opzioni della Sala Giochi (il volume anche dalla pausa).
// Va caricato in <head>, prima di ogni altro script: <script src="../../shared/preferenze.js"></script>
//  - "sala-volume": da 0 (silenzio) a 1. Quello che un gioco manda all'uscita audio passa da un volume generale,
//    anche la voce che legge; il gioco non se ne accorge e il suo tasto dell'audio, se ce l'ha, continua a valere.
//  - "sala-movimento": "meno" o "tutto"; senza una scelta vale quella del dispositivo. La preferenza
//    prefers-reduced-motion, letta dal codice o dagli stili, risponde di conseguenza.
// Un gioco che scuote lo schermo lo fa solo se window.SalaCalma non è vero.
(() => {
  "use strict";
  const VOLUME = "sala-volume", MOVIMENTO = "sala-movimento", LIVELLI = [[0, "Silenzio", "🔇"], [0.25, "Basso", "🔈"], [0.5, "Medio", "🔉"], [1, "Pieno", "🔊"]];
  const leggi = (k) => { try { return localStorage.getItem(k); } catch { return null; } };
  const scrivi = (k, v) => { try { localStorage.setItem(k, v); } catch { /* it lasts until the page is closed */ } };
  let volume = 1, calma = false, scelta = null;

  // ---------- Sound ----------
  // the "destination" a game asks for is a gain node of ours, connected to the real one
  const generali = new Set(), diContesto = new WeakMap();
  let proto = window.AudioContext || window.webkitAudioContext; proto = proto && proto.prototype;
  while (proto && !Object.getOwnPropertyDescriptor(proto, "destination")) proto = Object.getPrototypeOf(proto);
  const vera = proto && Object.getOwnPropertyDescriptor(proto, "destination");
  if (vera && vera.get && vera.configurable) Object.defineProperty(proto, "destination", {
    ...vera,
    get() {
      const d = vera.get.call(this);
      if (window.OfflineAudioContext && this instanceof OfflineAudioContext) return d;
      let g = diContesto.get(this);
      if (!g) {
        try { g = this.createGain(); g.gain.value = volume; g.connect(d); } catch { return d; }
        diContesto.set(this, g); generali.add(g);
      }
      return g;
    },
  });
  // the voice that reads aloud: the utterance is still "spoken", so the game gets its events as usual
  const voce = window.speechSynthesis, sue = new WeakMap();
  if (voce && window.SpeechSynthesis) {
    const parla = SpeechSynthesis.prototype.speak;
    SpeechSynthesis.prototype.speak = function (u) {
      try { if (!sue.has(u)) sue.set(u, u.volume); u.volume = sue.get(u) * volume; } catch { /* ignore */ }
      return parla.call(this, u);
    };
  }

  // ---------- Motion ----------
  const DOMANDA = "(prefers-reduced-motion: reduce)", SEMPLICE = /^\s*\(\s*prefers-reduced-motion\s*(:\s*(reduce|no-preference)\s*)?\)\s*$/;
  const nativa = window.matchMedia ? window.matchMedia.bind(window) : null, dispositivo = nativa && nativa(DOMANDA), risposte = new Map();
  if (nativa) window.matchMedia = (q) => {
    const m = SEMPLICE.exec(q);
    if (!m) return nativa(q);
    const no = m[2] === "no-preference", chiave = no ? "no" : "si";
    if (!risposte.has(chiave)) {
      const r = new EventTarget();
      Object.defineProperties(r, { matches: { get: () => calma !== no }, media: { value: nativa(q).media } });
      r.onchange = null;
      r.addListener = (f) => r.addEventListener("change", f); r.removeListener = (f) => r.removeEventListener("change", f);
      risposte.set(chiave, r);
    }
    return risposte.get(chiave);
  };
  // the style sheets ask the device by themselves: when the hall has its own choice, their question is answered here
  const comeEra = new WeakMap();
  function stili(regole) {
    for (const r of regole) {
      if (r.media && r.cssRules) {
        const testo = comeEra.get(r) || r.media.mediaText;
        if (/prefers-reduced-motion/.test(testo)) {
          comeEra.set(r, testo);
          const nuovo = scelta === null ? testo : testo.replace(/\(\s*prefers-reduced-motion\s*(?::\s*(reduce|no-preference)\s*)?\)/g, (_, v) => ((v === "no-preference") !== calma ? "(min-width: 0px)" : "(max-width: 0px)"));
          if (r.media.mediaText !== nuovo) r.media.mediaText = nuovo;
        }
      }
      if (r.cssRules) stili(r.cssRules);
    }
  }
  function fogli() {
    document.documentElement.classList.toggle("sala-calma", calma);
    for (const f of document.styleSheets) try { stili(f.cssRules); } catch { /* a sheet from another site */ }
  }

  // ---------- The two choices ----------
  function rileggi() {
    const v = leggi(VOLUME), m = leggi(MOVIMENTO), era = calma;
    volume = v !== null && v !== "" && Number(v) >= 0 && Number(v) <= 1 ? Number(v) : 1;
    for (const g of generali) if (g.context.state === "closed") generali.delete(g); else g.gain.value = volume;
    scelta = m === "meno" ? true : m === "tutto" ? false : null;
    calma = scelta === null ? !!(dispositivo && dispositivo.matches) : scelta;
    fogli();
    if (calma !== era) for (const r of risposte.values()) {
      const e = new Event("change"); Object.defineProperties(e, { matches: { value: r.matches }, media: { value: r.media } });
      r.dispatchEvent(e); if (typeof r.onchange === "function") r.onchange(e);
    }
    window.dispatchEvent(new CustomEvent("sala:preferenze"));
  }
  Object.defineProperty(window, "SalaCalma", { get: () => calma });
  window.SalaPreferenze = {
    LIVELLI, rileggi,
    livello: () => LIVELLI.reduce((a, b) => (Math.abs(b[0] - volume) < Math.abs(a[0] - volume) ? b : a)),
    metti: (v) => { scrivi(VOLUME, String(v)); rileggi(); },
    muovi: (meno) => { scrivi(MOVIMENTO, meno ? "meno" : "tutto"); rileggi(); },
  };
  window.addEventListener("storage", (e) => { if (e.key === VOLUME || e.key === MOVIMENTO || e.key === null) rileggi(); });
  if (dispositivo && dispositivo.addEventListener) dispositivo.addEventListener("change", rileggi);
  document.addEventListener("DOMContentLoaded", fogli);
  rileggi();
})();
