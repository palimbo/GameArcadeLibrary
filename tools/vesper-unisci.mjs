// Builds the page of Approdo su Vesper, games/approdo-su-vesper/index.html, from its sources in src/approdo-su-vesper/:
// pagina.html is the page with a line "@@ <file>" wherever a source file goes (the style, the models, the animations,
// and the code in js/, in the order the lines give), and "@@#" lines that are notes for whoever reads it.
// The game still ships as one file with no external dependencies: the sources are only for working on it.
// Usage (from the repository root):
//   node tools/vesper-unisci.mjs              rebuilds the page
//   node tools/vesper-unisci.mjs --controlla  only checks that the page matches the sources (exit code 1 if not)
import fs from 'fs';
import path from 'path';

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
export const SRC = path.join(ROOT, 'src', 'approdo-su-vesper');
export const PAGE = path.join(ROOT, 'games', 'approdo-su-vesper', 'index.html');

export function unisci() {
  const out = [];
  for (const line of fs.readFileSync(path.join(SRC, 'pagina.html'), 'utf8').split('\n')) {
    if (line.startsWith('@@#')) continue;
    if (!line.startsWith('@@ ')) { out.push(line); continue; }
    const file = path.join(SRC, line.slice(3).trim());
    if (!fs.existsSync(file)) throw new Error('manca il file ' + path.relative(ROOT, file));
    const text = fs.readFileSync(file, 'utf8');
    out.push(text.endsWith('\n') ? text.slice(0, -1) : text);
  }
  return out.join('\n');
}

if (process.argv[1] && path.resolve(process.argv[1]) === path.resolve(new URL(import.meta.url).pathname)) {
  const page = unisci();
  if (process.argv.includes('--controlla')) {
    const now = fs.readFileSync(PAGE, 'utf8');
    if (now !== page) { console.error('games/approdo-su-vesper/index.html non corrisponde a src/approdo-su-vesper/: lancia node tools/vesper-unisci.mjs (e modifica i sorgenti, non la pagina)'); process.exit(1); }
    console.log('✓ la pagina di Approdo su Vesper corrisponde ai sorgenti');
  } else {
    fs.writeFileSync(PAGE, page);
    console.log('✓ games/approdo-su-vesper/index.html rifatta dai sorgenti (' + Math.round(page.length / 1024) + ' KB)');
  }
}
