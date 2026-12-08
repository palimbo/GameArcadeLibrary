// Takes a fresh screenshot of the hall for the top of README.md (hall.png, 1280×900).
// Usage: node tools/foto-sala.mjs
import { createRequire } from 'module';
import { at } from './lib.mjs';
const { chromium } = createRequire(import.meta.url)('playwright');

const b = await chromium.launch();
const p = await b.newPage({ viewport: { width: 1280, height: 900 } });
await p.goto('file://' + at('index.html'));
await p.waitForLoadState('networkidle');
// the web fonts and the first covers must be in before the picture (only the visible ones: the cards on the
// other shelf are hidden, and a hidden lazy image never loads)
await p.evaluate(() => document.fonts.ready);
await p.evaluate(() => Promise.all([...document.images].filter((i) => i.offsetParent && i.getBoundingClientRect().top < innerHeight).map((i) => i.complete ? 0 : new Promise((r) => { i.onload = i.onerror = r; }))));
await p.waitForTimeout(500);
const fonts = await p.evaluate(() => document.fonts.check('40px "Bungee"'));
await p.screenshot({ path: at('hall.png') });
await b.close();
console.log(fonts ? 'hall.png aggiornato' : 'hall.png aggiornato, ma i caratteri della sala non si sono caricati (rete assente?): controlla l\'immagine');
