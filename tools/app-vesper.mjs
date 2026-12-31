// Builds the installable version of Approdo su Vesper (a PWA) in app/approdo-su-vesper/, for GitHub Pages,
// the same way tools/app-isola.mjs does for L'Isola dei Gatti:
//  - index.html: the game of the hall without the hall's parts (link back, initials), with the manifest,
//    the icons and the service worker, plus an "Installa" button where the browser allows it;
//  - manifest.webmanifest, sw.js (works offline), privacy.html.
// The game is always read from games/approdo-su-vesper/index.html as it is now, so every change merged into
// the game reaches the app when this runs again. The GitHub workflow .github/workflows/app-vesper.yml runs it
// on every push that touches the game, and tools/verifica.mjs notices when the copy is out of date.
// The icons are drawn with a canvas (Playwright) only when they are missing, or with --icone.
// Usage: node tools/app-vesper.mjs [--icone]   (from the repository root)
import fs from 'fs';
import path from 'path';
import crypto from 'crypto';
import { createRequire } from 'module';

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const SRC = path.join(ROOT, 'games', 'approdo-su-vesper', 'index.html');
const OUT = path.join(ROOT, 'app', 'approdo-su-vesper');
const ICONS = ['icon-192.png', 'icon-512.png', 'icon-maskable-512.png', 'apple-touch-icon.png'];
const DESCRIPTION = "La navetta è precipitata su un pianeta alieno: un'avventura in 3D fra lo sciame, i minerali e la base da costruire.";
const sourceHash = (text) => crypto.createHash('sha1').update(text).digest('hex').slice(0, 12);

const src = fs.readFileSync(SRC, 'utf8');
const hash = sourceHash(src);
let s = src;
const swap = (a, b) => { if (!s.includes(a)) throw new Error('not found in the game: ' + a.slice(0, 60)); s = s.replace(a, b); };
swap('<a id="homeLink" href="../../index.html">← Sala Giochi</a>\n', '');
swap('<script src="../../shared/preferenze.js"></script>\n', '');
swap('<script src="../../shared/iniziali.js" data-record="vesp-best-" data-kind="score"></script>\n', '<script>/* finché il gioco è aperto la Sala Giochi non cambia persona (vedi shared/iniziali.js) */try { navigator.locks.request("sala-gioco", { mode: "shared" }, () => new Promise(() => {})).catch(() => {}); } catch { /* ignore */ }</script>\n');
swap('<title>Approdo su Vesper</title>', `<title>Approdo su Vesper</title>
<!-- generato da tools/app-vesper.mjs da games/approdo-su-vesper/index.html (${hash}): non modificare a mano -->
<meta name="description" content="${DESCRIPTION}">
<meta name="theme-color" content="#120c1e">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="Vesper">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" href="icon-192.png">
<link rel="apple-touch-icon" href="apple-touch-icon.png">`);
swap('</style>', `  #overlay button.install { border-color: #7ef0d8; color: #7ef0d8; }
  #overlay p.ios { font-size: 13px; color: var(--muted); }
</style>`);
// the install button: shown under the start buttons when the browser offers it (Chrome, Edge, Android);
// on iPhone and iPad, where only Safari's Share menu can do it, a line explains how
const install = `<script>
(() => {
  "use strict";
  if ("serviceWorker" in navigator) addEventListener("load", () => navigator.serviceWorker.register("sw.js").catch(() => {}));
  const standalone = matchMedia("(display-mode: standalone)").matches || navigator.standalone;
  const ios = /iphone|ipad|ipod/i.test(navigator.userAgent) || (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1);
  let prompt = null;
  addEventListener("beforeinstallprompt", (e) => { e.preventDefault(); prompt = e; add(); });
  addEventListener("appinstalled", () => { prompt = null; add(); });
  const ov = document.getElementById("overlay");
  function add() {
    const start = ov.querySelector("[data-start]");
    ov.querySelectorAll(".install, .ios").forEach((n) => n.remove());
    if (!start || standalone || !ov.querySelector("h1")) return;
    const after = start.closest(".row") || start;
    if (prompt) {
      const b = document.createElement("button"); b.type = "button"; b.className = "install"; b.textContent = "📲 INSTALLA COME APP";
      b.addEventListener("click", async (e) => { e.stopPropagation(); const p = prompt; prompt = null; p.prompt(); try { await p.userChoice; } catch {} add(); });
      after.insertAdjacentElement("afterend", b);
    } else if (ios) {
      const p = document.createElement("p"); p.className = "ios"; p.textContent = "Per averlo come app: tocca Condividi in Safari, poi «Aggiungi alla schermata Home».";
      after.insertAdjacentElement("afterend", p);
    }
  }
  new MutationObserver(() => { if (!ov.querySelector(".install, .ios")) add(); }).observe(ov, { childList: true });
  add();
})();
</script>
</body>`;
s = s.replace(/<\/body>(?![\s\S]*<\/body>)/, install);

fs.mkdirSync(OUT, { recursive: true });
const write = (name, data) => { fs.writeFileSync(path.join(OUT, name), data); console.log('app/approdo-su-vesper/' + name); };
write('index.html', s);
write('manifest.webmanifest', JSON.stringify({
  name: 'Approdo su Vesper', short_name: 'Vesper', lang: 'it',
  description: DESCRIPTION,
  start_url: './', scope: './', display: 'fullscreen', orientation: 'any',
  background_color: '#120c1e', theme_color: '#120c1e', categories: ['games'],
  icons: [
    { src: 'icon-192.png', sizes: '192x192', type: 'image/png' },
    { src: 'icon-512.png', sizes: '512x512', type: 'image/png' },
    { src: 'icon-maskable-512.png', sizes: '512x512', type: 'image/png', purpose: 'maskable' },
  ],
}, null, 2) + '\n');
// the privacy notice, a page of its own: the stores ask for its address
write('privacy.html', `<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Approdo su Vesper · Informativa sulla privacy</title>
<!-- generato da tools/app-vesper.mjs: non modificare a mano -->
<style>
  body { margin: 0; padding: 32px 20px 48px; background: #120c1e; color: #f2f4f8; font: 16px/1.6 system-ui, -apple-system, "Segoe UI", sans-serif; }
  main { max-width: 640px; margin: 0 auto; }
  h1 { font: 900 32px/1.2 system-ui, sans-serif; letter-spacing: 2px; color: #7ef0d8; margin: 0 0 4px; }
  h2 { font-size: 15px; letter-spacing: 2px; text-transform: uppercase; color: #ffb35a; margin: 28px 0 6px; }
  p, li { color: #dde2ee; }
  .muted { color: #b9c2d8; font-size: 14px; }
  a { color: #7ef0d8; }
</style>
</head>
<body>
<main>
  <h1>Approdo su Vesper</h1>
  <p class="muted">Informativa sulla privacy · aggiornata a dicembre 2026</p>
  <h2>In breve</h2>
  <p>Approdo su Vesper, un gioco di Gigimbo, non raccoglie, non invia e non condivide dati personali.</p>
  <h2>Cosa resta sul tuo dispositivo</h2>
  <ul>
    <li>La partita salvata: zona, pianeta, zaino, base costruita, potenziamenti.</li>
    <li>I record, uno per difficoltà, e le impostazioni (difficoltà, musica e suoni).</li>
  </ul>
  <p>Questi dati restano nella memoria del browser o dell'app sul tuo dispositivo e non arrivano a nessun server.</p>
  <h2>Cosa il gioco non fa</h2>
  <ul>
    <li>Niente account, registrazioni o accessi.</li>
    <li>Niente pubblicità e niente acquisti nel gioco.</li>
    <li>Niente statistiche, cookie di terze parti o tracciamento.</li>
    <li>Non chiede accesso a fotocamera, microfono, posizione o contatti.</li>
  </ul>
  <h2>Come cancellare i dati</h2>
  <p>Basta cancellare i dati del sito nelle impostazioni del browser, oppure disinstallare l'app.</p>
  <h2>Bambini</h2>
  <p>Il gioco non raccoglie dati di nessuno, quindi nemmeno dei bambini.</p>
  <h2>Modifiche</h2>
  <p>Se un giorno il gioco cambiasse questo comportamento, questa pagina sarà aggiornata prima.</p>
  <p class="muted">© 2026 Gigimbo. Tutti i diritti riservati. · <a href="./">Torna al gioco</a></p>
</main>
</body>
</html>
`);
const files = ['./', 'index.html', 'privacy.html', 'manifest.webmanifest', ...ICONS];
write('sw.js', `// Service worker of Approdo su Vesper (generato da tools/app-vesper.mjs): the game works offline.
// A new version of the game changes the cache name, so the old files are thrown away.
const CACHE = "approdo-su-vesper-${sourceHash(s)}";
const FILES = ${JSON.stringify(files)};
self.addEventListener("install", (e) => { e.waitUntil(caches.open(CACHE).then((c) => c.addAll(FILES)).then(() => self.skipWaiting())); });
self.addEventListener("activate", (e) => {
  e.waitUntil(caches.keys().then((keys) => Promise.all(keys.filter((k) => k.startsWith("approdo-su-vesper-") && k !== CACHE).map((k) => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener("fetch", (e) => {
  if (e.request.method !== "GET") return;
  e.respondWith(caches.match(e.request, { ignoreSearch: true }).then((hit) => hit || fetch(e.request)));
});
`);

// icons: the violet night of Vesper, the planet's rim glowing teal, and the astronaut's helmet with its visor
if (process.argv.includes('--icone') || ICONS.some((n) => !fs.existsSync(path.join(OUT, n)))) {
  const { chromium } = createRequire(import.meta.url)('playwright');
  const b = await chromium.launch();
  const p = await b.newPage();
  for (const [name, size, pad, round] of [['icon-192.png', 192, 0, true], ['icon-512.png', 512, 0, true], ['icon-maskable-512.png', 512, 0.12, false], ['apple-touch-icon.png', 180, 0, false]]) {
    const data = await p.evaluate(([size, pad, round]) => {
      const c = document.createElement('canvas'); c.width = c.height = size; const x = c.getContext('2d');
      const S = size, k = S / 100;
      x.save();
      if (round) { x.beginPath(); x.roundRect(0, 0, S, S, S * 0.22); x.clip(); }
      const sky = x.createRadialGradient(50 * k, 30 * k, 0, 50 * k, 40 * k, 80 * k); sky.addColorStop(0, '#3a2260'); sky.addColorStop(1, '#0c0816');
      x.fillStyle = sky; x.fillRect(0, 0, S, S);
      // stars, always in the same places
      let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
      for (let i = 0; i < 40; i++) { x.fillStyle = `rgba(255,255,255,${0.3 + rnd() * 0.6})`; x.beginPath(); x.arc(rnd() * S, rnd() * 62 * k, (0.25 + rnd() * 0.5) * k, 0, Math.PI * 2); x.fill(); }
      // the planet's rim at the bottom, lit teal
      const pg = x.createLinearGradient(0, 70 * k, 0, S); pg.addColorStop(0, '#3a8a86'); pg.addColorStop(0.25, '#28405a'); pg.addColorStop(1, '#160e26');
      x.fillStyle = pg; x.beginPath(); x.ellipse(50 * k, 132 * k, 110 * k, 60 * k, 0, 0, Math.PI * 2); x.fill();
      x.strokeStyle = 'rgba(126,240,216,.9)'; x.lineWidth = 1.6 * k; x.beginPath(); x.ellipse(50 * k, 132 * k, 110 * k, 60 * k, 0, Math.PI * 1.08, Math.PI * 1.92); x.stroke();
      x.translate(S / 2, S / 2); x.scale(1 - pad * 2, 1 - pad * 2); x.translate(-S / 2, -S / 2);
      // the helmet
      const cx = 50 * k, cy = 47 * k, r = 26 * k;
      x.fillStyle = 'rgba(0,0,0,.35)'; x.beginPath(); x.ellipse(cx + 2 * k, cy + 3 * k, r, r, 0, 0, Math.PI * 2); x.fill();
      const hg = x.createRadialGradient(cx - r * 0.4, cy - r * 0.5, r * 0.1, cx, cy, r * 1.05); hg.addColorStop(0, '#ffffff'); hg.addColorStop(0.6, '#dfe4ee'); hg.addColorStop(1, '#8a90a8');
      x.fillStyle = hg; x.beginPath(); x.arc(cx, cy, r, 0, Math.PI * 2); x.fill();
      // collar
      x.fillStyle = '#ffb35a'; x.beginPath(); x.ellipse(cx, cy + r * 0.9, r * 0.75, r * 0.2, 0, 0, Math.PI * 2); x.fill();
      x.fillStyle = '#c47a2a'; x.beginPath(); x.ellipse(cx, cy + r * 0.95, r * 0.75, r * 0.12, 0, 0, Math.PI); x.fill();
      // visor
      const vg = x.createLinearGradient(cx - r, cy - r * 0.5, cx + r, cy + r * 0.5); vg.addColorStop(0, '#7ef0d8'); vg.addColorStop(0.45, '#1a6a78'); vg.addColorStop(1, '#2a1450');
      x.fillStyle = vg; x.beginPath(); x.ellipse(cx, cy - r * 0.02, r * 0.72, r * 0.5, 0, 0, Math.PI * 2); x.fill();
      x.strokeStyle = '#4a5068'; x.lineWidth = 2 * k; x.stroke();
      // reflections on the visor
      x.fillStyle = 'rgba(255,255,255,.75)'; x.beginPath(); x.ellipse(cx - r * 0.35, cy - r * 0.22, r * 0.18, r * 0.07, -0.5, 0, Math.PI * 2); x.fill();
      x.fillStyle = 'rgba(255,179,90,.85)'; x.beginPath(); x.arc(cx + r * 0.38, cy + r * 0.2, r * 0.06, 0, Math.PI * 2); x.fill();
      // a small lamp on the side
      x.fillStyle = '#7ef0d8'; x.beginPath(); x.arc(cx + r * 0.9, cy - r * 0.35, r * 0.1, 0, Math.PI * 2); x.fill();
      x.restore();
      return c.toDataURL('image/png').split(',')[1];
    }, [size, pad, round]);
    write(name, Buffer.from(data, 'base64'));
  }
  await b.close();
}
