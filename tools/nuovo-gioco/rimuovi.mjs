// Removes a game from the collection: its folder, its entry in index.html, its trophies and feats,
// and its place in README.md (list of games, numbers, list of games with feats).
// Usage: node tools/nuovo-gioco/rimuovi.mjs <id>
import fs from 'fs';
import { at, read, write, readGames, syncCounts, withIndex, buildIndex } from '../lib.mjs';

const id = process.argv[2];
let html = read('index.html');
const g = readGames(html).find((x) => x.id === id);
if (!g) { console.error(`${id} non è nella Sala Giochi`); process.exit(1); }
const start = html.indexOf(`    { id: "${id}",`), end = html.indexOf('} },\n', start) + 5;
html = html.slice(0, start) + html.slice(end);
// a removed "Nuovo" game hands the badge back to the next newest game without one
if (g.badge === 'Nuovo') {
  const next = html.match(/\{ id: "[^"]+", title: "(?:[^"\\]|\\.)*", genre: "(?:[^"\\]|\\.)*", cat: \[[^\]]*\], hue: "[^"]*",(?! badge)/);
  if (next) html = html.replace(next[0], next[0] + ' badge: "Nuovo", featured: true,');
}
const strip = (file, re) => write(file, read(file).replace(re, ''));
const k = g.key.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
strip('shared/trofei.js', new RegExp(`^    "${k}": [^\\n]*\\n`, 'm'));
strip('shared/imprese.js', new RegExp(`^    "${k}": \\[[^\\n]*\\n(?:      \\{[^\\n]*\\n)*    \\],\\n`, 'm'));
// the list of games with feats: "*A*, *B* e *C*)"
const t = g.title.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
let readme = read('README.md').replace(new RegExp(`, \\*${t}\\*(?=,| e )`), '').replace(new RegExp(`, \\*([^*]+)\\* e \\*${t}\\*\\)`), ' e *$1*)');
const c = syncCounts(html, readme);
write('index.html', c.html);
write('README.md', withIndex(c.readme, buildIndex(readGames(c.html))));
fs.rmSync(at('games', id), { recursive: true, force: true });
console.log(`${g.title} rimosso: ora i giochi sono ${readGames(c.html).length}`);
