// Prepares the copy of the Sala Giochi published as an artifact, in .artefatto/ (not committed).
// The artifact accepts at most ~500 files per version, so instead of one cover.jpg per game:
//  - copertine/NNN.jpg        sheets of 20 small covers (400×225), for the list and the strips;
//  - copertine/grandi/NNN.jpg sheets of 12 covers at full size (640×360), for the card of a game.
//                   The page shows one tile of a sheet, and the browser downloads a sheet only when one of its
//                   covers comes near the screen. Sheets are filled from the oldest game to the newest, so a new
//                   game changes only the last one of each kind, and the games near each other in the list share one;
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
import { readGames } from './lib.mjs';
const { chromium } = createRequire(import.meta.url)('playwright');

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const OUT = path.join(ROOT, '.artefatto');
const GAMES = path.join(ROOT, 'games');
// the two kinds of sheets: how many tiles, how big, and the margin around each one (its own edge repeated, so
// that a tile drawn smaller doesn't take in a line of the next one)
const FOGLI = {
  piccole: { dir: 'copertine', colonne: 4, righe: 5, w: 400, h: 225, passoW: 416, passoH: 240, qualita: 0.76 },
  grandi: { dir: 'copertine/grandi', colonne: 3, righe: 4, w: 640, h: 360, passoW: 656, passoH: 376, qualita: 0.84 },
};
const VECCHI = /^covers(-hd-\d+)?\.js$/;      // how the covers were published before
const dalPrimo = readGames().map((g) => g.id).reverse();
const nomeFoglio = (f, n) => `${f.dir}/${String(n).padStart(3, '0')}.jpg`;
const nFogli = (f) => Math.ceil(dalPrimo.length / (f.colonne * f.righe));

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
  m.set('index.html', path.join(OUT, 'index.html'));
  for (const f of Object.values(FOGLI)) for (let n = 0; n < nFogli(f); n++) m.set(nomeFoglio(f, n), path.join(OUT, nomeFoglio(f, n)));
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
    (id in pacchi || /^giochi\/\d+\.json$/.test(f) || /^copertine\/(grandi\/)?\d+\.jpg$/.test(f) || VECCHI.test(f) ? togli : ignoti).push(f);
  }
  const nuovi = pubblica.filter((f) => !la.has(f.as)).length;
  console.log(`\nnell'artefatto: ${la.size} file; dopo: ${la.size + nuovi - togli.length} (il limite è circa 500)`);
  if (!pubblica.length && !togli.length) console.log("l'artefatto è già aggiornato");
  // the server puts its own header around the page, so its hash never matches
  else if (!togli.length && pubblica.every((f) => f.as === 'index.html')) console.log("resta solo index.html, che risulta sempre diverso perché il server gli aggiunge un'intestazione: se l'hai appena ripubblicato, l'artefatto è già aggiornato");
  // one call takes at most 256 paths, files and removals together, and 64 MB. Each group goes with the games it replaces, after the page
  // (which falls back to the single file), so that the hall works after every call and no version exceeds the limit
  const passi = [], peso = (p) => p.files.length + p.remove.length;
  const primi = pubblica.filter((f) => !f.as.startsWith('giochi/'));
  const byte = (l) => l.reduce((n, f) => n + fs.statSync(f.path).size, 0), PIENO = 50e6;
  while (primi.length) {
    let n = 1; while (n < Math.min(200, primi.length) && byte(primi.slice(0, n + 1)) <= PIENO) n++;
    passi.push({ files: primi.splice(0, n), remove: [] });
  }
  const metti = (files, remove) => {
    let p = passi.at(-1);
    if (!p || peso(p) + files.length + remove.length > 256 || byte([...p.files, ...files]) > PIENO) passi.push(p = { files: [], remove: [] });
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
const jpg = (id) => 'data:image/jpeg;base64,' + fs.readFileSync(path.join(GAMES, id, 'cover.jpg')).toString('base64');
const write = (name, text) => { fs.writeFileSync(path.join(OUT, name), text); console.log(name, (text.length / 1e6).toFixed(2), 'MB'); };

// the covers, in sheets
for (const f of fs.readdirSync(OUT)) if (VECCHI.test(f)) fs.rmSync(path.join(OUT, f));
fs.rmSync(path.join(OUT, 'copertine'), { recursive: true, force: true });
fs.mkdirSync(path.join(OUT, 'copertine', 'grandi'), { recursive: true });
const b = await chromium.launch();
const p = await b.newPage();
for (const f of Object.values(FOGLI)) {
  const per = f.colonne * f.righe;
  let peso = 0, massimo = 0;
  for (let n = 0; n < nFogli(f); n++) {
    const url = await p.evaluate(async ({ f, src }) => {
      const c = document.createElement('canvas'); c.width = f.colonne * f.passoW; c.height = f.righe * f.passoH;
      const x = c.getContext('2d'); x.fillStyle = '#0b0614'; x.fillRect(0, 0, c.width, c.height);
      x.imageSmoothingQuality = 'high';
      const mx = (f.passoW - f.w) / 2, my = Math.floor((f.passoH - f.h) / 2);
      for (const [i, s] of src.entries()) {
        const img = new Image(); img.src = s; await img.decode();
        const px = (i % f.colonne) * f.passoW, py = Math.floor(i / f.colonne) * f.passoH;
        x.drawImage(img, px, py, f.passoW, f.passoH);      // the margin: the picture itself, a little bigger, underneath
        x.drawImage(img, px + mx, py + my, f.w, f.h);
      }
      return c.toDataURL('image/jpeg', f.qualita);
    }, { f, src: dalPrimo.slice(n * per, (n + 1) * per).map(jpg) });
    const dati = Buffer.from(url.split(',')[1], 'base64');
    fs.writeFileSync(path.join(OUT, nomeFoglio(f, n)), dati);
    peso += dati.length; massimo = Math.max(massimo, dati.length);
  }
  console.log(`${f.dir}/: ${nFogli(f)} fogli, ${(peso / 1e6).toFixed(2)} MB, il più grande ${(massimo / 1e3).toFixed(0)} KB`);
}
await b.close();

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

// the page: a cover is one tile of its sheet
let s = fs.readFileSync(path.join(ROOT, 'index.html'), 'utf8');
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
cambia('  const copertina = (g, grande = false) => `<span class="cov"><img src="games/${g.id}/cover.jpg" alt="" loading="lazy"></span>`;', `  // Copy published as an artifact: the covers are tiles of a few big pictures (generated by tools/artefatto.mjs)
  const FOGLI = ${JSON.stringify(FOGLI)};
  const posto = new Map(GAMES.map((g, i) => [g.id, GAMES.length - 1 - i]));
  function copertina(g, grande = false) {
    const f = grande ? FOGLI.grandi : FOGLI.piccole, per = f.colonne * f.righe, k = posto.get(g.id), i = k % per;
    const x = (i % f.colonne) * f.passoW + (f.passoW - f.w) / 2, y = Math.floor(i / f.colonne) * f.passoH + Math.floor((f.passoH - f.h) / 2);
    const pc = (n) => (n * 100).toFixed(4) + "%";
    const img = '<img class="foglio" src="' + f.dir + "/" + String(Math.floor(k / per)).padStart(3, "0") + '.jpg" alt="" loading="lazy" style="object-fit:fill;width:' + pc(f.colonne * f.passoW / f.w) + ";height:" + pc(f.righe * f.passoH / f.h) + ";left:-" + pc(x / f.w) + ";top:-" + pc(y / f.h) + '">';
    return grande ? copertina(g).replace("</span>", img + "</span>") : '<span class="cov">' + img + "</span>";     // the small one shows while the big one arrives
  }`);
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
cambia('  // back from a game opened as a page,', `  document.addEventListener("auxclick", (e) => {
    const a = e.button === 1 && e.target.closest("a.play"), id = a && a.getAttribute("href").split("/")[1];
    if (id && id in PACCHI) { e.preventDefault(); gioca(id); }
  });
  // back from a game opened as a page,`);
write('index.html', s);

if (elenco) confronta(elenco);
else console.log('\nI giochi piccoli si pubblicano dentro giochi/, non come games/<id>/index.html: per sapere quali file mandare usa --confronta (vedi CLAUDE.md)');
