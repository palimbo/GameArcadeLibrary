// Adds a finished game to the collection, from its card (scheda) in JSON:
//  - its entry in GAMES in index.html, first in the list, with the "Nuovo" badge (the older of the two
//    newest games loses it), and the count of games;
//  - its trophies in shared/trofei.js and its feats in shared/imprese.js;
//  - its page games/<id>/README.md, the list of games and the numbers in README.md.
// Usage: node tools/nuovo-gioco/integra.mjs <scheda.json>     (see scheda-esempio.json)
import fs from 'fs';
import { read, write, readGames, syncCounts, withIndex, buildIndex } from '../lib.mjs';

const sp = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
for (const k of ['id', 'title', 'genre', 'cat', 'hue', 'key', 'desc', 'chips', 'trophies', 'tnote', 'feats', 'readme'])
  if (sp[k] === undefined) { console.error(`scheda: manca "${k}"`); process.exit(1); }
if (!fs.existsSync(`games/${sp.id}/index.html`)) { console.error(`games/${sp.id}/index.html non c'è`); process.exit(1); }
// the labels of the filters in the hall (VITA in index.html): see tools/README.md
const v = sp.vita || {}, bimbi = sp.cat.includes('bambini');
if (![3, 10, 30].includes(v.min) || ![2, 8, 11].includes(v.eta) || typeof v.mano !== 'boolean' || typeof v.audio !== 'boolean' || (v.eta === 2) !== bimbi) {
  console.error('scheda: "vita" dev\'essere come in scheda-esempio.json: min 3, 10 o 30; eta 2 (solo e sempre per i giochi «bambini»), 8 o 11; mano e audio true o false');
  process.exit(1);
}
let html = read('index.html');
if (readGames(html).some((g) => g.key === sp.key)) { console.error(`la chiave ${sp.key} è già usata da un altro gioco`); process.exit(1); }
if (readGames(html).some((g) => g.id === sp.id)) { console.error(`${sp.id} è già nella Sala Giochi`); process.exit(1); }

// GAMES: the new entry goes first (the hall shows the first ones as «Novità», and the covers of the artifact are
// grouped in this order); an older game loses "Nuovo"
// ("phone": true in the card puts the game on the Telefonino shelf of the hall)
const s = JSON.stringify;
const NEW = /\{ id: "[^"]+", title: "(?:[^"\\]|\\.)*", genre: "(?:[^"\\]|\\.)*", cat: \[[^\]]*\], hue: "[^"]*", badge: "Nuovo", featured: true,/g;
const isPhone = (x) => /phone: true/.test(html.slice(x.index, html.indexOf('\n    {', x.index + 1)));
const all = [...html.matchAll(NEW)], m = all.filter((x) => !isPhone(x)), mp = all.filter(isPhone);
if (m.length < 2) throw new Error('index.html: expected at least two games with the "Nuovo" badge');
const entry = `    { id: ${s(sp.id)}, title: ${s(sp.title)}, genre: ${s(sp.genre)}, cat: ${s(sp.cat).replace(/,/g, ', ')}, hue: ${s(sp.hue)}, badge: "Nuovo", featured: true,\n` +
  `      desc: ${s(sp.desc)},\n      chips: ${s(sp.chips).replace(/","/g, '", "')}, rec: { key: ${s(sp.key)}, kind: "score" }, vita: { min: ${v.min}, eta: ${v.eta}${v.mano ? ', mano: true' : ''}${v.audio ? ', audio: true' : ''} }${sp.phone ? ', phone: true' : ''} },\n`;
// each shelf (arcade and Telefonino) keeps "Nuovo" on its own two newest games
const old = sp.phone ? mp[1] : m[1];
const lineStart = html.indexOf('  const GAMES = [\n') + '  const GAMES = [\n'.length;
html = html.slice(0, lineStart) + entry + html.slice(lineStart);
if (old) {
  const at2 = old.index + (old.index >= lineStart ? entry.length : 0);
  html = html.slice(0, at2) + old[0].replace(', badge: "Nuovo", featured: true,', ',') + html.slice(at2 + old[0].length);
}

const t = read('shared/trofei.js'), a = '  const DATA = {\n';
write('shared/trofei.js', t.replace(a, `${a}    ${s(sp.key)}: ${s(sp.trophies).replace(/,/g, ', ')},   // ${sp.id} (${sp.tnote})\n`));
if (sp.feats.length) {
  const im = read('shared/imprese.js'), b = '  const LIST = {\n';
  const feats = sp.feats.map(([id, name, desc]) => `      { id: ${s(id)}, name: ${s(name)}, desc: ${s(desc)} },\n`).join('');
  write('shared/imprese.js', im.replace(b, `${b}    ${s(sp.key)}: [   // ${sp.id}\n${feats}    ],\n`));
}

let readme = read('README.md');
if (sp.feats.length) {
  // the list of games with feats, in the Imprese paragraph
  const mm = readme.match(/\*([^*]+)\* e \*([^*]+)\*\): i giochi nuovi/);
  if (!mm) throw new Error('README.md: list of games with feats not found');
  readme = readme.replace(mm[0], `*${mm[1]}*, *${mm[2]}* e *${sp.title}*): i giochi nuovi`);
}
const c = syncCounts(html, readme);
write('index.html', c.html);
write('README.md', withIndex(c.readme, buildIndex(readGames(c.html))));
write(`games/${sp.id}/README.md`, `# ${sp.title}\n\n${sp.readme.trim()}\n\nPer giocare apri [\`index.html\`](index.html) nel browser, oppure scegli il gioco dalla Sala Giochi (\`index.html\` nella cartella principale).\n\n[← Tutti i giochi](../../README.md)\n`);
console.log(`${sp.title} aggiunto: ora i giochi sono ${readGames(c.html).length}`);
