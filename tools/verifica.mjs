// Checks that the collection is consistent; run it before every commit.
// Usage: node tools/verifica.mjs        (exit code 1 if something is wrong)
import fs from 'fs';
import { at, read, readGames, readCats, readTrophies, readFeats, syncCounts, withIndex } from './lib.mjs';

const problems = [];
const bad = (msg) => problems.push(msg);
const html = read('index.html'), readme = read('README.md');
const games = readGames(html), cats = new Set(readCats(html).map((c) => c.id));
const trophies = readTrophies(), feats = readFeats();
const dirs = fs.readdirSync(at('games')).filter((d) => fs.statSync(at('games', d)).isDirectory());

if (games.length !== (html.match(/^    \{ id: "/gm) || []).length) bad('index.html: una voce di GAMES non si legge (forma diversa dalle altre)');
const dup = (list) => list.filter((x, i) => list.indexOf(x) !== i);
for (const d of dup(games.map((g) => g.id))) bad(`id ripetuto in GAMES: ${d}`);
for (const d of dup(games.map((g) => g.key))) bad(`chiave del record ripetuta: ${d}`);

// JPEG size from its SOF marker
function jpegSize(file) {
  const b = fs.readFileSync(file);
  if (b[0] !== 0xff || b[1] !== 0xd8) return null;
  for (let i = 2; i < b.length - 9;) {
    if (b[i] !== 0xff) return null;
    const mk = b[i + 1], len = b.readUInt16BE(i + 2);
    if (mk >= 0xc0 && mk <= 0xcf && ![0xc4, 0xc8, 0xcc].includes(mk)) return [b.readUInt16BE(i + 7), b.readUInt16BE(i + 5)];
    i += 2 + len;
  }
  return null;
}

for (const g of games) {
  const dir = at('games', g.id);
  if (!fs.existsSync(dir)) { bad(`${g.id}: è in index.html ma la cartella games/${g.id} non c'è`); continue; }
  for (const f of fs.readdirSync(dir)) if (!['index.html', 'cover.jpg', 'README.md'].includes(f)) bad(`${g.id}: file in più ${f}`);
  for (const f of ['index.html', 'cover.jpg', 'README.md']) if (!fs.existsSync(at('games', g.id, f))) bad(`${g.id}: manca ${f}`);
  if (fs.existsSync(at('games', g.id, 'cover.jpg'))) {
    const sz = jpegSize(at('games', g.id, 'cover.jpg'));
    if (!sz) bad(`${g.id}: cover.jpg non è un JPEG`); else if (sz[0] !== 640 || sz[1] !== 360) bad(`${g.id}: la copertina è ${sz.join('×')} invece di 640×360`);
  }
  if (fs.existsSync(at('games', g.id, 'index.html'))) {
    const page = read('games', g.id, 'index.html');
    const rec = page.match(/<script src="\.\.\/\.\.\/shared\/iniziali\.js" data-record="([^"]+)"/);
    if (!rec) bad(`${g.id}: la pagina non carica shared/iniziali.js`);
    else if (rec[1] !== g.key) bad(`${g.id}: data-record="${rec[1]}" ma in index.html la chiave è "${g.key}"`);
    // the volume and the movement chosen in the hall
    if (!page.includes('<head>\n<meta charset="UTF-8">\n<script src="../../shared/preferenze.js"></script>\n')) bad(`${g.id}: dopo <meta charset="UTF-8"> manca <script src="../../shared/preferenze.js"></script>`);
    if (/new Audio\(|<audio|<video/.test(page)) bad(`${g.id}: usa <audio> o <video>, che non sentono il volume della sala: i suoni si fanno con AudioContext`);
    if (/(local|session)Storage\.clear\(/.test(page)) bad(`${g.id}: svuota tutta la memoria del browser, anche quella degli altri giochi e delle altre persone`);
    if (!page.includes('href="../../index.html"')) bad(`${g.id}: manca il link alla Sala Giochi`);
  }
  if (!g.cat.length || g.cat.some((c) => !cats.has(c))) bad(`${g.id}: famiglia di genere sconosciuta (${g.cat.join(', ')})`);
  // the labels of the hall's filters
  const v = html.slice(html.indexOf(`{ id: "${g.id}",`)).split('\n    { id: "')[0].match(/, vita: \{ min: (\d+), eta: (\d+)(, mano: true)?(, audio: true)? \}/);
  if (!v || !['3', '10', '30'].includes(v[1]) || !['2', '8', '11'].includes(v[2])) bad(`${g.id}: mancano le etichette dei filtri (vita: durata, età, una mano, audio)`);
  else if ((v[2] === '2') !== g.cat.includes('bambini')) bad(`${g.id}: l'età 2 va a tutti e soli i giochi «Bambini piccoli»`);
  if (!trophies[g.key]) bad(`${g.id}: nessun trofeo in shared/trofei.js per "${g.key}"`);
  if (!feats[g.key]) bad(`${g.id}: nessuna impresa in shared/imprese.js per "${g.key}"`);
  else for (const d of dup(feats[g.key])) bad(`${g.id}: impresa ripetuta ${d}`);
}
// other localStorage keys of a game (the chosen difficulty, options): no two games may share one
const owner = {};
for (const g of games) if (fs.existsSync(at('games', g.id, 'index.html')))
  for (const [, k] of read('games', g.id, 'index.html').matchAll(/"([a-z0-9]+-(?:difficulty|difficolta|opzioni|options))"/g)) {
    // the hall moves the keys of a person by their prefix (see PREFISSI in index.html)
    if (!games.some((x) => x.key.split('-')[0] === k.split('-')[0]) && !k.startsWith('pioggia-')) bad(`${g.id}: la chiave "${k}" non comincia con il prefisso del record ("${g.key.split('-')[0]}-")`);
    if (owner[k] && owner[k] !== g.id) bad(`la chiave "${k}" è usata sia da ${owner[k]} sia da ${g.id}`);
    owner[k] = g.id;
  }
for (const d of dirs) if (!games.some((g) => g.id === d)) bad(`games/${d}: la cartella non è in index.html`);
const keys = new Set(games.map((g) => g.key));
for (const k of Object.keys(trophies)) if (!keys.has(k)) bad(`shared/trofei.js: "${k}" non è la chiave di nessun gioco`);
for (const k of Object.keys(feats)) if (!keys.has(k)) bad(`shared/imprese.js: "${k}" non è la chiave di nessun gioco`);

// Approdo su Vesper is written in src/approdo-su-vesper/: the page must be the one its sources make
if (fs.existsSync(at('src', 'approdo-su-vesper', 'pagina.html'))) {
  const { unisci } = await import('./vesper-unisci.mjs');
  if (unisci() !== read('games', 'approdo-su-vesper', 'index.html')) bad('games/approdo-su-vesper/index.html: non corrisponde ai sorgenti in src/approdo-su-vesper/ (si modificano i sorgenti, poi node tools/vesper-unisci.mjs)');
}
// the installable copies of the games (app/) must come from the current game
for (const [id, tool] of [['isola-dei-gatti', 'app-isola'], ['approdo-su-vesper', 'app-vesper']]) {
  if (!fs.existsSync(at('app', id, 'index.html'))) continue;
  const { createHash } = await import('crypto');
  const h = createHash('sha1').update(read('games', id, 'index.html')).digest('hex').slice(0, 12);
  if (!read('app', id, 'index.html').includes(`(${h})`)) bad(`app/${id}: la versione da installare non è aggiornata (node tools/${tool}.mjs)`);
}
const c = syncCounts(html, readme, games, feats);
if (c.html !== html) bad('index.html: il numero dei giochi non torna');
if (c.readme !== readme) bad('README.md: i numeri (giochi, trofei o imprese) non tornano');
try { if (withIndex(readme) !== readme) bad('README.md: l\'elenco dei giochi non è aggiornato (node tools/indice-giochi.mjs)'); } catch (e) { bad(e.message); }
const featured = games.filter((g) => g.badge === 'Nuovo' && g.featured).length;
if (featured < 2) bad('index.html: servono almeno due giochi con il bollino "Nuovo"');

if (problems.length) { console.log(`✗ ${problems.length} problemi:\n- ` + problems.join('\n- ')); process.exit(1); }
const nf = Object.values(feats);
console.log(`✓ tutto in ordine: ${games.length} giochi, ${games.length * 3} trofei, ${nf.flat().length} imprese di ${nf.length} giochi`);
