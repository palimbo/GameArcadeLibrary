// Prepares the copy of the Sala Giochi published as an artifact, in .artefatto/ (not committed).
// The artifact accepts at most ~500 files per version, so instead of one cover.jpg per game:
//  - covers.js     small covers (400×225) as data URIs, loaded first so the page shows them at once;
//  - covers-hd-N.js the original 640×360 cover.jpg files, split by initial letter and loaded afterwards,
//                   which replace the small ones as soon as they arrive.
// Usage: node tools/artefatto.mjs   (from the repository root)
import fs from 'fs';
import path from 'path';
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const OUT = path.join(ROOT, '.artefatto');
const GAMES = path.join(ROOT, 'games');
// HD groups by initial letter: a new game only changes the group it falls in
const GROUPS = [/^[a-c]/, /^[d-l]/, /^[m-r]/, /^[s-z0-9]/];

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

// the page: covers from the scripts, the file path only as a last resort
let s = fs.readFileSync(path.join(ROOT, 'index.html'), 'utf8');
const a = '<img src="games/${g.id}/cover.jpg"';
if (s.split(a).length !== 2) throw new Error('cover <img> not found in index.html');
s = s.replace(a, '<img data-cover="${g.id}" src="${(window.SALA_HD || {})[g.id] || (window.SALA_COVERS || {})[g.id] || `games/${g.id}/cover.jpg`}"');
s = s.replace('</head>', '<script src="covers.js"></script>\n</head>');
s = s.replace(/<\/body>(?![\s\S]*<\/body>)/, GROUPS.map((_, i) => `<script src="covers-hd-${i + 1}.js" async></script>\n`).join('') + '</body>');
write('index.html', s);
