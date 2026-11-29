// Starts a new game from the template: games/<id>/index.html, ready to be rewritten.
// Usage: node tools/nuovo-gioco/crea.mjs <id> <prefisso> "<Titolo>" [sfondo] [colore] [ombra]
//   <prefisso>  short name for the localStorage keys: records in "<prefisso>-best-<difficoltà>"
//   sfondo, colore, ombra  page background, accent colour of the menus, shadow of the big title
import fs from 'fs';
import { at, read, write } from '../lib.mjs';
const [id, prefix, title, bg = '#1a2a3a', gold = '#ffd25a', shadow = '#2a5ad8'] = process.argv.slice(2);
if (!id || !prefix || !title || !/^[a-z0-9-]+$/.test(id) || !/^[a-z0-9]+$/.test(prefix)) {
  console.error('uso: node tools/nuovo-gioco/crea.mjs <id> <prefisso> "<Titolo>" [sfondo] [colore] [ombra]'); process.exit(1);
}
if (fs.existsSync(at('games', id))) { console.error(`games/${id} esiste già`); process.exit(1); }
if (read('shared/trofei.js').includes(`"${prefix}-best-"`)) { console.error(`il prefisso ${prefix} è già usato`); process.exit(1); }
const s = read('tools/nuovo-gioco/modello.html')
  .replace('<title>Gioco Modello</title>', `<title>${title}</title>`)
  .replace('--bg: #1a2a3a', `--bg: ${bg}`).replace('--gold: #ffd25a', `--gold: ${gold}`).replace('3px 3px 0 #2a5ad8', `3px 3px 0 ${shadow}`)
  .replaceAll('modello-', `${prefix}-`);
write(`games/${id}/index.html`, s);
console.log(`creato games/${id}/index.html (record in "${prefix}-best-<difficoltà>")`);
