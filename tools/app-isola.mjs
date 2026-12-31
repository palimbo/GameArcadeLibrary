// Builds the installable version of L'Isola dei Gatti (a PWA) in app/isola-dei-gatti/, for GitHub Pages:
//  - index.html: the game of the hall without the hall's parts (link back, initials), with the manifest,
//    the icons and the service worker, plus an "Installa" button where the browser allows it;
//  - manifest.webmanifest, sw.js (works offline), and the icons drawn here with a canvas.
// The game stays the one in games/isola-dei-gatti/index.html: change that, then run this again
// (tools/verifica.mjs notices when the copy is out of date).
// Usage: node tools/app-isola.mjs   (from the repository root)
import fs from 'fs';
import path from 'path';
import crypto from 'crypto';
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const SRC = path.join(ROOT, 'games', 'isola-dei-gatti', 'index.html');
const OUT = path.join(ROOT, 'app', 'isola-dei-gatti');
const sourceHash = (text) => crypto.createHash('sha1').update(text).digest('hex').slice(0, 12);

const src = fs.readFileSync(SRC, 'utf8');
const hash = sourceHash(src);
let s = src;
const swap = (a, b) => { if (!s.includes(a)) throw new Error('not found in the game: ' + a.slice(0, 60)); s = s.replace(a, b); };
swap('<a id="homeLink" href="../../index.html">← Sala Giochi</a>\n', '');
swap('<script src="../../shared/preferenze.js"></script>\n', '');
swap('<script src="../../shared/iniziali.js" data-record="micio-best-" data-kind="score"></script>\n', '<script>/* finché il gioco è aperto la Sala Giochi non cambia persona (vedi shared/iniziali.js) */try { navigator.locks.request("sala-gioco", { mode: "shared" }, () => new Promise(() => {})).catch(() => {}); } catch { /* ignore */ }</script>\n');
swap('<span>TELEFONINO · IDLE</span>', '<span>UN GIOCO IDLE</span>');
swap('<p class="muted">L\'isola è salvata. Se chiudi la giornata, il totale dei pesci vale come record.</p>', '<p class="muted">L\'isola è salvata.</p>');
swap('<title>L\'Isola dei Gatti</title>', `<title>L'Isola dei Gatti</title>
<!-- generato da tools/app-isola.mjs da games/isola-dei-gatti/index.html (${hash}): non modificare a mano -->
<meta name="description" content="Un'isoletta in mezzo al mare e una colonia di gatti pescatori: un gioco idle che continua anche quando non ci sei.">
<meta name="theme-color" content="#14203a">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="Isola dei Gatti">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" href="icon-192.png">
<link rel="apple-touch-icon" href="apple-touch-icon.png">`);
swap('</style>', `  #overlay button.install { border-color: #8fe0c8; color: #8fe0c8; }
  #overlay p.ios { font-size: 13px; color: var(--muted); }
</style>`);
// the install button: shown under the start button when the browser offers it (Chrome, Edge, Android);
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
    if (prompt) {
      const b = document.createElement("button"); b.type = "button"; b.className = "install"; b.textContent = "📲 INSTALLA SUL TELEFONO";
      b.addEventListener("click", async (e) => { e.stopPropagation(); const p = prompt; prompt = null; p.prompt(); try { await p.userChoice; } catch {} add(); });
      start.insertAdjacentElement("afterend", b);
    } else if (ios) {
      const p = document.createElement("p"); p.className = "ios"; p.textContent = "Per averlo come app: tocca Condividi in Safari, poi «Aggiungi alla schermata Home».";
      start.insertAdjacentElement("afterend", p);
    }
  }
  new MutationObserver(() => { if (!ov.querySelector(".install, .ios")) add(); }).observe(ov, { childList: true });
  add();
})();
</script>
</body>`;
s = s.replace(/<\/body>(?![\s\S]*<\/body>)/, install);

fs.mkdirSync(OUT, { recursive: true });
const write = (name, data) => { fs.writeFileSync(path.join(OUT, name), data); console.log('app/isola-dei-gatti/' + name); };
write('index.html', s);
write('manifest.webmanifest', JSON.stringify({
  name: "L'Isola dei Gatti", short_name: 'Isola Gatti', lang: 'it',
  description: "Un'isoletta in mezzo al mare e una colonia di gatti pescatori: un gioco idle che continua anche quando non ci sei.",
  start_url: './', scope: './', display: 'standalone', orientation: 'any',
  background_color: '#14203a', theme_color: '#14203a', categories: ['games'],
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
<title>L'Isola dei Gatti · Informativa sulla privacy</title>
<!-- generato da tools/app-isola.mjs: non modificare a mano -->
<style>
  body { margin: 0; padding: 32px 20px 48px; background: #14203a; color: #fff6e4; font: 16px/1.6 system-ui, -apple-system, "Segoe UI", sans-serif; }
  main { max-width: 640px; margin: 0 auto; }
  h1 { font: italic 700 32px/1.2 Georgia, "Times New Roman", serif; color: #fff3d6; margin: 0 0 4px; }
  h2 { font-size: 15px; letter-spacing: 2px; text-transform: uppercase; color: #ffd27a; margin: 28px 0 6px; }
  p, li { color: #e8dcc6; }
  .muted { color: #b9ad98; font-size: 14px; }
  a { color: #ffd27a; }
</style>
</head>
<body>
<main>
  <h1>L'Isola dei Gatti</h1>
  <p class="muted">Informativa sulla privacy · aggiornata a dicembre 2026</p>
  <h2>In breve</h2>
  <p>L'Isola dei Gatti, un gioco di Gigimbo, non raccoglie, non invia e non condivide dati personali.</p>
  <h2>Cosa resta sul tuo dispositivo</h2>
  <ul>
    <li>L'isola salvata (pesci, gatti, costruzioni, album, tappe), una per difficoltà.</li>
    <li>I record e le impostazioni (difficoltà, musica e suoni).</li>
  </ul>
  <p>Questi dati restano nella memoria del browser o dell'app sul tuo dispositivo e non arrivano a nessun server. Il codice «Esporta l'isola» lo vedi e lo copi solo tu.</p>
  <h2>Cosa il gioco non fa</h2>
  <ul>
    <li>Niente account, registrazioni o accessi.</li>
    <li>Niente pubblicità e niente acquisti nel gioco.</li>
    <li>Niente statistiche, cookie di terze parti o tracciamento.</li>
    <li>Non chiede accesso a fotocamera, microfono, posizione o contatti. L'immagine di «Mostra la mia isola» viene creata sul dispositivo e la condividi solo se lo scegli tu.</li>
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
const files = ['./', 'index.html', 'privacy.html', 'manifest.webmanifest', 'icon-192.png', 'icon-512.png', 'icon-maskable-512.png', 'apple-touch-icon.png'];
write('sw.js', `// Service worker of L'Isola dei Gatti (generato da tools/app-isola.mjs): the game works offline.
// A new version of the game changes the cache name, so the old files are thrown away.
const CACHE = "isola-dei-gatti-${sourceHash(s)}";
const FILES = ${JSON.stringify(files)};
self.addEventListener("install", (e) => { e.waitUntil(caches.open(CACHE).then((c) => c.addAll(FILES)).then(() => self.skipWaiting())); });
self.addEventListener("activate", (e) => {
  e.waitUntil(caches.keys().then((keys) => Promise.all(keys.filter((k) => k.startsWith("isola-dei-gatti-") && k !== CACHE).map((k) => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener("fetch", (e) => {
  if (e.request.method !== "GET") return;
  e.respondWith(caches.match(e.request, { ignoreSearch: true }).then((hit) => hit || fetch(e.request)));
});
`);

// icons: sky, sea, the green island and a cat's head, in the colours of the game
const b = await chromium.launch();
const p = await b.newPage();
for (const [name, size, pad, round] of [['icon-192.png', 192, 0, true], ['icon-512.png', 512, 0, true], ['icon-maskable-512.png', 512, 0.12, false], ['apple-touch-icon.png', 180, 0, false]]) {
  const data = await p.evaluate(([size, pad, round]) => {
    const c = document.createElement('canvas'); c.width = c.height = size; const x = c.getContext('2d');
    const S = size, k = S / 100;
    x.save();
    if (round) { x.beginPath(); x.roundRect(0, 0, S, S, S * 0.22); x.clip(); }
    const sky = x.createLinearGradient(0, 0, 0, S); sky.addColorStop(0, '#26306c'); sky.addColorStop(0.45, '#bc788e'); sky.addColorStop(0.62, '#f6ac7a'); sky.addColorStop(0.62, '#3e88aa'); sky.addColorStop(1, '#1d4f74');
    x.fillStyle = sky; x.fillRect(0, 0, S, S);
    x.fillStyle = 'rgba(255,220,170,.85)'; x.beginPath(); x.arc(72 * k, 30 * k, 9 * k, 0, Math.PI * 2); x.fill();
    x.translate(S / 2, S / 2); x.scale(1 - pad * 2, 1 - pad * 2); x.translate(-S / 2, -S / 2);
    // island
    x.fillStyle = '#ecd8a6'; x.beginPath(); x.ellipse(50 * k, 66 * k, 40 * k, 9 * k, 0, 0, Math.PI * 2); x.fill();
    x.fillStyle = '#7fb456'; x.beginPath(); x.moveTo(12 * k, 64 * k); x.quadraticCurveTo(40 * k, 30 * k, 60 * k, 40 * k); x.quadraticCurveTo(80 * k, 46 * k, 88 * k, 64 * k); x.closePath(); x.fill();
    x.fillStyle = 'rgba(40,80,60,.3)'; x.beginPath(); x.moveTo(60 * k, 40 * k); x.quadraticCurveTo(80 * k, 46 * k, 88 * k, 64 * k); x.lineTo(62 * k, 64 * k); x.closePath(); x.fill();
    // cat's head
    const cx = 50 * k, cy = 50 * k, r = 17 * k;
    x.fillStyle = '#eca45e';
    x.beginPath(); x.moveTo(cx - r * 0.95, cy - r * 0.15); x.lineTo(cx - r * 0.75, cy - r * 1.45); x.lineTo(cx - r * 0.1, cy - r * 0.75); x.fill();
    x.beginPath(); x.moveTo(cx + r * 0.95, cy - r * 0.15); x.lineTo(cx + r * 0.75, cy - r * 1.45); x.lineTo(cx + r * 0.1, cy - r * 0.75); x.fill();
    x.beginPath(); x.ellipse(cx, cy, r, r * 0.88, 0, 0, Math.PI * 2); x.fill();
    x.fillStyle = '#b9703a'; x.save(); x.beginPath(); x.ellipse(cx, cy, r, r * 0.88, 0, 0, Math.PI * 2); x.clip(); x.beginPath(); x.ellipse(cx + r * 0.6, cy + r * 0.4, r * 0.8, r * 0.8, 0, 0, Math.PI * 2); x.fill(); x.restore();
    x.fillStyle = '#e8a0a0'; x.beginPath(); x.moveTo(cx - r * 0.72, cy - r * 0.45); x.lineTo(cx - r * 0.66, cy - r * 1.15); x.lineTo(cx - r * 0.32, cy - r * 0.7); x.fill();
    x.fillStyle = '#1c1820'; for (const ex of [-0.38, 0.38]) { x.beginPath(); x.ellipse(cx + ex * r, cy - r * 0.05, r * 0.12, r * 0.18, 0, 0, Math.PI * 2); x.fill(); }
    x.fillStyle = '#fff'; for (const ex of [-0.42, 0.34]) { x.beginPath(); x.arc(cx + ex * r, cy - r * 0.12, r * 0.05, 0, Math.PI * 2); x.fill(); }
    x.fillStyle = '#d86a7a'; x.beginPath(); x.ellipse(cx, cy + r * 0.25, r * 0.09, r * 0.07, 0, 0, Math.PI * 2); x.fill();
    x.strokeStyle = '#ffe0b0'; x.lineWidth = Math.max(1, 1.4 * k); x.beginPath(); x.ellipse(cx, cy, r * 0.93, r * 0.82, 0, Math.PI, Math.PI * 1.6); x.stroke();
    // a fish leaping
    x.fillStyle = '#ffd860'; x.beginPath(); x.ellipse(78 * k, 74 * k, 6 * k, 2.8 * k, -0.6, 0, Math.PI * 2); x.fill();
    x.beginPath(); x.moveTo(82 * k, 70 * k); x.lineTo(87 * k, 66 * k); x.lineTo(86 * k, 72 * k); x.fill();
    x.restore();
    return c.toDataURL('image/png').split(',')[1];
  }, [size, pad, round]);
  write(name, Buffer.from(data, 'base64'));
}
await b.close();
