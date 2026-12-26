// Runs the automatic tests of Approdo su Vesper (tools/vesper-test/*.test.mjs) one file at a time:
// each opens the game in a real browser with Playwright. Usage: node tools/vesper-test.mjs [name ...] [--parte k/n]
// (with names, only the files whose name contains one of them, e.g. node tools/vesper-test.mjs base rover).
// With --parte k/n the files are shared out among n machines, longest first to the least busy one (the seconds of
// each file are in vesper-test/tempi.json; a file not listed there counts 15 seconds per test), and only the k-th
// share runs: GitHub runs the n shares side by side (.github/workflows/test-vesper.yml).
import fs from 'fs';
import path from 'path';
import { spawnSync } from 'child_process';

const DIR = path.join(path.dirname(new URL(import.meta.url).pathname), 'vesper-test');
const args = process.argv.slice(2);
const pi = args.indexOf('--parte');
const parte = pi >= 0 ? args.splice(pi, 2)[1] : null;
const want = args;
let files = fs.readdirSync(DIR).filter((f) => f.endsWith('.test.mjs') && (!want.length || want.some((w) => f.includes(w)))).sort();
if (parte) {
  const m = /^(\d+)\/(\d+)$/.exec(parte || ''); if (!m || +m[1] < 1 || +m[1] > +m[2]) { console.error('--parte vuole k/n, per esempio --parte 1/4'); process.exit(1); }
  const k = +m[1], n = +m[2], tempi = JSON.parse(fs.readFileSync(path.join(DIR, 'tempi.json'), 'utf8'));
  const sec = (f) => tempi[f] ?? 15 * Math.max(1, (fs.readFileSync(path.join(DIR, f), 'utf8').match(/^\s*test\(/gm) || []).length);
  const bins = Array.from({ length: n }, () => ({ t: 0, f: [] }));
  for (const f of [...files].sort((a, b) => sec(b) - sec(a) || a.localeCompare(b))) { const b = bins.reduce((x, y) => (y.t < x.t ? y : x)); b.t += sec(f); b.f.push(f); }
  files = bins[k - 1].f.sort();
  console.log(`parte ${k} di ${n}: ${files.join(', ') || 'nessun file'} (circa ${Math.round(bins[k - 1].t)} secondi)`);
  if (!files.length) process.exit(0);
}
if (!files.length) { console.error('nessun file di test trovato'); process.exit(1); }
const r = spawnSync(process.execPath, ['--test', '--test-concurrency=1', '--test-reporter=spec', ...files.map((f) => path.join(DIR, f))], { stdio: 'inherit' });
process.exit(r.status ?? 1);
