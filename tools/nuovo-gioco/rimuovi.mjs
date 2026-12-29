// Removes a game from the collection: its folder, its entry in index.html, its trophies and feats,
// and its place in README.md (list of games, numbers, list of games with feats).
// Usage: node tools/nuovo-gioco/rimuovi.mjs <id>
import fs from 'fs';
import { at, read, write, readGames, readFeats, syncCounts, withIndex, buildIndex } from '../lib.mjs';

const id = process.argv[2];
const stop = (msg) => { console.error(`${msg}: non ho cambiato niente`); process.exit(1); };
let html = read('index.html');
const games = readGames(html), g = games.find((x) => x.id === id);
if (!g) stop(`${id} non è nella Sala Giochi`);

// an entry goes from its own line to the next entry, or to the end of the list: how it closes varies
// (`} },`, `}, phone: true },`, `}, pos: "50% 40%" },`), so its last line is no landmark
const entryEnd = (from) => {
  const ends = [html.indexOf('\n    { id: "', from), html.indexOf('\n  ];', from)].filter((i) => i >= 0);
  if (!ends.length) stop('index.html: non trovo la fine della scheda');
  return Math.min(...ends) + 1;
};
const start = html.indexOf(`    { id: "${id}",`);
if (start < 0) stop(`index.html: non trovo la scheda di ${id}`);
const isPhone = (from) => /, phone: true \},\n$/.test(html.slice(from, entryEnd(from)));
const phone = isPhone(start);
html = html.slice(0, start) + html.slice(entryEnd(start));

// a removed "Nuovo" game hands the badge back to the next newest game without one on its own shelf
// (arcade hall or Telefonino: see integra.mjs)
if (g.badge === 'Nuovo') {
  const plain = /^    \{ id: "[^"]+", title: "(?:[^"\\]|\\.)*", genre: "(?:[^"\\]|\\.)*", cat: \[[^\]]*\], hue: "[^"]*",(?! badge)/gm;
  const next = [...html.matchAll(plain)].find((m) => isPhone(m.index) === phone);
  if (next) {
    const i = next.index + next[0].length;
    html = html.slice(0, i) + ' badge: "Nuovo", featured: true,' + html.slice(i);
  }
}
// exactly this game must be gone, and the others still there in the same order
const left = readGames(html);
if (left.map((x) => x.id).join() !== games.filter((x) => x !== g).map((x) => x.id).join())
  stop(`index.html: i giochi passerebbero da ${games.length} a ${left.length}, invece di perdere solo ${id}`);

const k = g.key.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
const trophies = read('shared/trofei.js').replace(new RegExp(`^    "${k}": [^\\n]*\\n`, 'm'), '');
const feats = read('shared/imprese.js').replace(new RegExp(`^    "${k}": \\[[^\\n]*\\n(?:      \\{[^\\n]*\\n)*    \\],\\n`, 'm'), '');
// the list of games with feats: "*A*, *B* e *C*)"
const t = g.title.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
let readme = read('README.md').replace(new RegExp(`, \\*${t}\\*(?=,| e )`), '').replace(new RegExp(`, \\*([^*]+)\\* e \\*${t}\\*\\)`), ' e *$1*)');
const c = syncCounts(html, readme, left, readFeats(feats));
readme = withIndex(c.readme, buildIndex(left));

// everything is ready and checked: only now the files change
write('index.html', c.html);
write('shared/trofei.js', trophies);
write('shared/imprese.js', feats);
write('README.md', readme);
fs.rmSync(at('games', id), { recursive: true, force: true });
console.log(`${g.title} rimosso: ora i giochi sono ${left.length}`);
