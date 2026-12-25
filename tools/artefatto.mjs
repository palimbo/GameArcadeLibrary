// Prepares the copy of the Sala Giochi published as an artifact, in .artefatto/ (not committed).
// The artifact accepts at most ~500 files per version, so instead of one cover.jpg per game:
//  - covers.js     small covers (400×225) as data URIs, loaded first so the page shows them at once;
//  - covers-hd-N.js the original 640×360 cover.jpg files, split by initial letter and loaded afterwards,
//                   which replace the small ones as soon as they arrive;
//  - giochi/NNN.json the pages of the games under 100 KB, a few per file ({ id: html }): the hall reads the
//                   page from there and opens it as usual. Bigger games stay in games/<id>/index.html.
//                   The file is chosen from the id alone, so a new or changed game touches only one of them.
// Usage: node tools/artefatto.mjs                 (from the repository root)
//        node tools/artefatto.mjs --confronta F   F = saved answer of list_files for the artifact:
//                                                 prepares the copy again, then says which files to publish
//                                                 and which ones to remove
import fs from 'fs';
import path from 'path';
import crypto from 'crypto';
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const OUT = path.join(ROOT, '.artefatto');
const GAMES = path.join(ROOT, 'games');
// HD groups by initial letter: a new game only changes the group it falls in
const GROUPS = [/^[a-c]/, /^[d-l]/, /^[m-r]/, /^[s-z0-9]/];

// games packed together: small ones only, so that opening one never downloads much more than the game itself
const LIMITE = 100_000, PACCHI = 150;
const pagina = (id) => path.join(GAMES, id, 'index.html');
const pacchi = {};      // id -> number of its file
for (const id of fs.readdirSync(GAMES).sort()) {
  if (fs.existsSync(pagina(id)) && fs.statSync(pagina(id)).size < LIMITE) pacchi[id] = crypto.createHash('md5').update(id).digest().readUInt32BE(0) % PACCHI;
}
const nomePacco = (n) => `giochi/${String(n).padStart(3, '0')}.json`;

const iC = process.argv.indexOf('--confronta');
const elenco = iC > 0 ? leggiElenco(process.argv[iC + 1]) : null;   // read first: a wrong file stops here

// What the artifact must hold: served path -> file on disk
function attesi() {
  const m = new Map();
  for (const f of ['index.html', 'covers.js', ...GROUPS.map((_, i) => `covers-hd-${i + 1}.js`)]) m.set(f, path.join(OUT, f));
  for (const n of new Set(Object.values(pacchi))) m.set(nomePacco(n), path.join(OUT, nomePacco(n)));
  for (const f of fs.readdirSync(path.join(ROOT, 'shared'))) m.set(`shared/${f}`, path.join(ROOT, 'shared', f));
  for (const id of fs.readdirSync(GAMES)) if (fs.existsSync(pagina(id)) && !(id in pacchi)) m.set(`games/${id}/index.html`, pagina(id));
  return m;
}
// path -> sha256, from the answer of list_files however it was saved (indented, inside other text, escaped)
function leggiElenco(file) {
  if (!file || !fs.existsSync(file)) throw new Error('--confronta vuole il file con la risposta di list_files');
  const testo = fs.readFileSync(file, 'utf8').replace(/\\"/g, '"'), la = new Map();
  for (const m of testo.matchAll(/\{[^{}]*"path"\s*:\s*"([^"]+)"[^{}]*\}/g)) la.set(m[1], (m[0].match(/"sha256"\s*:\s*"([0-9a-f]{64})"/) || [])[1]);
  if (!la.size && !/"files"\s*:\s*\[\s*\]/.test(testo)) throw new Error('in ' + file + ' non trovo l\'elenco dei file: ci va la risposta intera di list_files');
  return la;
}
function confronta(la) {
  const qui = attesi(), pubblica = [], togli = [], ignoti = [];
  for (const [as, p] of qui) if (la.get(as) !== crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex')) pubblica.push({ as, path: p });
  for (const f of la.keys()) {
    if (qui.has(f)) continue;
    const id = (f.match(/^games\/([^/]+)\/index\.html$/) || [])[1];
    (id in pacchi || /^giochi\/\d+\.json$/.test(f) ? togli : ignoti).push(f);
  }
  const nuovi = pubblica.filter((f) => !la.has(f.as)).length;
  console.log(`\nnell'artefatto: ${la.size} file; dopo: ${la.size + nuovi - togli.length} (il limite è circa 500)`);
  if (!pubblica.length && !togli.length) console.log("l'artefatto è già aggiornato");
  // the server puts its own header around the page, so its hash never matches
  else if (!togli.length && pubblica.every((f) => f.as === 'index.html')) console.log("resta solo index.html, che risulta sempre diverso perché il server gli aggiunge un'intestazione: se l'hai appena ripubblicato, l'artefatto è già aggiornato");
  // one call takes at most 256 paths, files and removals together. Each group goes with the games it replaces, after the page
  // (which falls back to the single file), so that the hall works after every call and no version exceeds the limit
  const passi = [], peso = (p) => p.files.length + p.remove.length;
  const primi = pubblica.filter((f) => !f.as.startsWith('giochi/'));
  while (primi.length) passi.push({ files: primi.splice(0, 200), remove: [] });
  const metti = (files, remove) => {
    let p = passi.at(-1);
    if (!p || peso(p) + files.length + remove.length > 256) passi.push(p = { files: [], remove: [] });
    p.files.push(...files); p.remove.push(...remove);
  };
  const resto = new Set(togli);
  for (const f of pubblica) {
    if (!f.as.startsWith('giochi/')) continue;
    const suoi = togli.filter((g) => nomePacco(pacchi[g.split('/')[1]] ?? -1) === f.as);
    suoi.forEach((g) => resto.delete(g)); metti([f], suoi);
  }
  for (const g of resto) metti([], [g]);
  passi.forEach((p, i) => console.log(`\nCHIAMATA ${i + 1} di ${passi.length}\nfiles: ${JSON.stringify(p.files)}\nremove: ${JSON.stringify(p.remove)}`));
  if (ignoti.length) console.log(`\nATTENZIONE, file dell'artefatto che qui non risultano (un gioco tolto, o aggiunto da qualcuno più avanti di questo checkout?): guardali prima di toccarli\n${JSON.stringify(ignoti)}`);
}

fs.mkdirSync(OUT, { recursive: true });
const ids = fs.readdirSync(GAMES).filter((d) => fs.existsSync(path.join(GAMES, d, 'cover.jpg'))).sort();
const jpg = (id) => 'data:image/jpeg;base64,' + fs.readFileSync(path.join(GAMES, id, 'cover.jpg')).toString('base64');

// small covers
const b = await chromium.launch();
const p = await b.newPage();
const small = {};
for (const id of ids) {
  small[id] = await p.evaluate(async (src) => {
    const img = new Image(); img.src = src; await img.decode();
    const c = document.createElement('canvas'); c.width = 400; c.height = 225;
    c.getContext('2d').drawImage(img, 0, 0, 400, 225);
    return c.toDataURL('image/jpeg', 0.72);
  }, jpg(id));
}
await b.close();
const write = (name, text) => { fs.writeFileSync(path.join(OUT, name), text); console.log(name, (text.length / 1e6).toFixed(2), 'MB'); };
write('covers.js', '// Copertine piccole della Sala Giochi (generato da tools/artefatto.mjs)\nwindow.SALA_COVERS = ' + JSON.stringify(small) + ';\n');

// original covers, in groups
GROUPS.forEach((re, i) => {
  const part = {};
  for (const id of ids) if (re.test(id)) part[id] = jpg(id);
  write(`covers-hd-${i + 1}.js`,
    '// Copertine originali della Sala Giochi (generato da tools/artefatto.mjs)\n' +
    `(() => { const hd = ${JSON.stringify(part)};\n` +
    'window.SALA_HD = Object.assign(window.SALA_HD || {}, hd);\n' +
    'document.querySelectorAll("img[data-cover]").forEach((img) => { const s = hd[img.dataset.cover]; if (s) img.src = s; });\n})();\n');
});

// games, a few per file
fs.rmSync(path.join(OUT, 'giochi'), { recursive: true, force: true });
fs.mkdirSync(path.join(OUT, 'giochi'));
const gruppi = {};
for (const [id, n] of Object.entries(pacchi)) (gruppi[n] ||= {})[id] = fs.readFileSync(pagina(id), 'utf8');
let peso = 0, massimo = 0;
for (const [n, g] of Object.entries(gruppi)) {
  const t = JSON.stringify(g); peso += t.length; massimo = Math.max(massimo, t.length);
  fs.writeFileSync(path.join(OUT, nomePacco(n)), t);
}
console.log(`giochi/: ${Object.keys(pacchi).length} giochi in ${Object.keys(gruppi).length} file, ${(peso / 1e6).toFixed(2)} MB, il più grande ${(massimo / 1e3).toFixed(0)} KB`);

// the page: covers from the scripts, the file path only as a last resort
let s = fs.readFileSync(path.join(ROOT, 'index.html'), 'utf8');
const a = '<img src="games/${g.id}/cover.jpg"';
if (s.split(a).length !== 2) throw new Error('cover <img> not found in index.html');
s = s.replace(a, '<img data-cover="${g.id}" src="${(window.SALA_HD || {})[g.id] || (window.SALA_COVERS || {})[g.id] || `games/${g.id}/cover.jpg`}"');
s = s.replace('</head>', '<script src="covers.js"></script>\n</head>');
s = s.replace(/<\/body>(?![\s\S]*<\/body>)/, GROUPS.map((_, i) => `<script src="covers-hd-${i + 1}.js" async></script>\n`).join('') + '</body>');
// the games: from their group when they have one, from their own file otherwise (or if the group is older than the game)
const cambia = (vecchio, nuovo) => {
  if (s.split(vecchio).length !== 2) throw new Error('not found in index.html: ' + vecchio);
  s = s.replace(vecchio, () => nuovo);
};
cambia(`    const res = await fetch(href);
    if (!res.ok) throw new Error(res.status);
    let html = await res.text();
`, `    let html = await paginaGioco(href);
`);
cambia('  async function openGame(href) {', `  // Copy published as an artifact: small games are kept a few per file (generated by tools/artefatto.mjs)
  const PACCHI = ${JSON.stringify(pacchi)};
  async function paginaGioco(href) {
    const id = href.split("/")[1];
    if (id in PACCHI) {
      try {
        const r = await fetch("giochi/" + String(PACCHI[id]).padStart(3, "0") + ".json");
        const html = r.ok && (await r.json())[id];
        if (html) return html;
      } catch { /* try the game's own file */ }
    }
    const res = await fetch(href);
    if (!res.ok) throw new Error(res.status);
    return res.text();
  }
  function nonAperto() {
    document.getElementById("nonAperto")?.remove();
    const d = document.createElement("div");
    d.id = "nonAperto"; d.setAttribute("role", "alert");
    d.textContent = "Il gioco non si è aperto: controlla la connessione e riprova.";
    d.style.cssText = "position:fixed;left:50%;bottom:24px;transform:translateX(-50%);z-index:99;max-width:90vw;padding:12px 18px;border-radius:12px;background:#b3261e;color:#fff;font-weight:600;text-align:center";
    document.body.appendChild(d); setTimeout(() => d.remove(), 5000);
  }
  async function openGame(href) {`);
cambia('openGame(href).catch(() => { closeGame(); location.href = href; })', 'openGame(href).catch(() => { closeGame(); nonAperto(); })');
// a game kept in a group has no address of its own: a click with Ctrl or the middle button opens it here
cambia('if (e.ctrlKey || e.metaKey || e.shiftKey) { segnaRecente(id); return; }', 'if ((e.ctrlKey || e.metaKey || e.shiftKey) && !(id in PACCHI)) { segnaRecente(id); return; }');
cambia('  // back from a game opened as a page,', `  grid.addEventListener("auxclick", (e) => {
    const a = e.button === 1 && e.target.closest("a.play, a.cover"), id = a && a.getAttribute("href").split("/")[1];
    if (id && id in PACCHI) { e.preventDefault(); gioca(id); }
  });
  // back from a game opened as a page,`);
write('index.html', s);

if (elenco) confronta(elenco);
else console.log('\nI giochi piccoli si pubblicano dentro giochi/, non come games/<id>/index.html: per sapere quali file mandare usa --confronta (vedi CLAUDE.md)');
