// Quick test of a game in a real browser, as a player would use it:
//  - desktop: title screen, Enter starts, P (or Esc) pauses, "Termina partita" ends the game;
//  - phone in portrait, by touch: the start button, the pause button, one touch never does two things;
//  - the hall: the game's card is there and opens the game.
// Screenshots go in .prove/ (not committed). Usage: node tools/nuovo-gioco/prova.mjs <id>
import fs from 'fs';
import { createRequire } from 'module';
import { at, readGames } from '../lib.mjs';
const { chromium } = createRequire(import.meta.url)('playwright');

const id = process.argv[2];
if (!id || !fs.existsSync(at('games', id, 'index.html'))) { console.error('uso: node tools/nuovo-gioco/prova.mjs <id>'); process.exit(1); }
const url = 'file://' + at('games', id, 'index.html');
fs.mkdirSync(at('.prove'), { recursive: true });
const shot = (p, name) => p.screenshot({ path: at('.prove', `${id}-${name}.png`) });
const fails = [], errors = [];
const check = (ok, msg) => { console.log(`${ok ? '✓' : '✗'} ${msg}`); if (!ok) fails.push(msg); };
// file:// pages cannot fetch, and a game without cover yet fails to load it in the hall: not the game's fault
const watch = (p) => {
  p.on('pageerror', (e) => errors.push(e.message));
  p.on('console', (m) => { if (m.type() === 'error' && !/Fetch API cannot load file|ERR_FILE_NOT_FOUND/.test(m.text())) errors.push(m.text()); });
};
const overlay = (p) => p.evaluate(() => { const o = document.getElementById('overlay'); return { shown: !o.classList.contains('hidden'), start: !!o.querySelector('[data-start]'), resume: !!o.querySelector('[data-resume]') }; });
const b = await chromium.launch();

// desktop, keyboard and mouse
let p = await b.newPage({ viewport: { width: 960, height: 540 } }); watch(p);
await p.goto(url); await p.waitForTimeout(500);
let o = await overlay(p); check(o.shown && o.start, 'computer: schermata iniziale con il pulsante per cominciare'); await shot(p, 'computer-titolo');
await p.keyboard.press('Enter'); await p.waitForTimeout(1500);
o = await overlay(p); check(!o.shown, 'computer: Invio fa partire la partita'); await shot(p, 'computer-gioco');
await p.keyboard.press('p'); await p.waitForTimeout(300);
if (!(await overlay(p)).resume) { await p.keyboard.press('Escape'); await p.waitForTimeout(300); }
o = await overlay(p); check(o.resume, 'computer: P o Esc mette in pausa');
const end = p.getByText('Termina partita');
if (await end.count()) { await end.first().click(); await p.waitForTimeout(800); o = await overlay(p); check(o.start, 'computer: «Termina partita» chiude la partita'); await shot(p, 'computer-fine'); }
else check(false, 'computer: nel menu di pausa manca «Termina partita»');
await p.close();

// phone in portrait, touch
const c = await b.newContext({ viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: true, deviceScaleFactor: 1 });
p = await c.newPage(); watch(p);
await p.goto(url); await p.waitForTimeout(500); await shot(p, 'telefono-titolo');
await p.locator('[data-start]').first().tap(); await p.waitForTimeout(1500);
o = await overlay(p); check(!o.shown, 'telefono: il pulsante fa partire la partita'); await shot(p, 'telefono-gioco');
// a menu that opens while the finger is down must not be pressed by that same touch (shared/iniziali.js)
const dito = await c.newCDPSession(p), premuto = async (at, apri) => {
  await dito.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [at] }); if (apri) await p.evaluate(() => window.__apri());
  await p.waitForTimeout(40); await dito.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] }); await p.waitForTimeout(100);
  return p.evaluate(() => window.__premuto);
};
await p.evaluate(() => {
  const o = document.getElementById('overlay'), prima = [o.innerHTML, o.className]; window.__premuto = 0;
  window.__apri = () => { o.innerHTML = '<button id="sonda" style="position:fixed;inset:0;width:100%;height:100%;z-index:99"></button>'; o.classList.remove('hidden'); document.getElementById('sonda').onclick = (e) => { e.stopPropagation(); window.__premuto++; }; };
  window.__rimetti = () => { [o.innerHTML, o.className] = prima; };
});
const dove = { x: 195, y: 440 }, colpo = await premuto(dove, true), vero = await premuto(dove, false);
check(colpo === 0 && vero === 1, 'telefono: il tocco che apre un menu non lo preme, quello dopo sì');
await p.evaluate(() => window.__rimetti());
const pause = p.locator('#pauseBtn');
check(await pause.isVisible(), 'telefono: il pulsante di pausa si vede');
if (await pause.isVisible()) { await pause.tap(); await p.waitForTimeout(300); check((await overlay(p)).resume, 'telefono: il pulsante di pausa funziona'); }
await c.close();

// the hall
p = await b.newPage({ viewport: { width: 1200, height: 800 } }); watch(p);
await p.goto('file://' + at('index.html')); await p.waitForTimeout(800);
// the hall shows a few games at a time: look for this one by name
const nome = (readGames().find((g) => g.id === id) || {}).title;
if (nome) await p.fill('#search', nome);
const link = p.locator(`.card a[href*="games/${id}/"]`);
check(await link.count() > 0, 'Sala Giochi: c\'è il cabinato del gioco');
if (await link.count()) { await link.first().click(); await p.waitForTimeout(600); check(p.url().includes(`games/${id}/`), 'Sala Giochi: «Gioca» apre il gioco'); }
await b.close();

check(!errors.length, errors.length ? `errori nella pagina:\n  ${[...new Set(errors)].join('\n  ')}` : 'nessun errore nella pagina');
console.log(fails.length ? `\n${fails.length} controlli non passati (schermate in .prove/)` : '\ntutto a posto (schermate in .prove/)');
process.exit(fails.length ? 1 : 0);
