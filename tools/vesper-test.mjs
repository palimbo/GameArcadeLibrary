// Runs the automatic tests of Approdo su Vesper (tools/vesper-test/*.test.mjs) one file at a time:
// each opens the game in a real browser with Playwright. Usage: node tools/vesper-test.mjs [name ...]
// (with names, only the files whose name contains one of them, e.g. node tools/vesper-test.mjs base rover)
import fs from 'fs';
import path from 'path';
import { spawnSync } from 'child_process';

const DIR = path.join(path.dirname(new URL(import.meta.url).pathname), 'vesper-test');
const want = process.argv.slice(2);
const files = fs.readdirSync(DIR).filter((f) => f.endsWith('.test.mjs') && (!want.length || want.some((w) => f.includes(w)))).sort().map((f) => path.join(DIR, f));
if (!files.length) { console.error('nessun file di test trovato'); process.exit(1); }
const r = spawnSync(process.execPath, ['--test', '--test-concurrency=1', '--test-reporter=spec', ...files], { stdio: 'inherit' });
process.exit(r.status ?? 1);
