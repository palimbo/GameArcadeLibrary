// The blaster shoots, with the mouse and with the touch aim stick, in the zones and in the Arena of the Echoes.
// It once stopped shooting everywhere because a second function with the same name (the braziers of the ruins
// had their own fireBolt) took the place of the player's: all the files of src/approdo-su-vesper/js/ share one
// scope, so the first test makes sure no two functions there have the same name.
import { test, after } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'fs';
import path from 'path';
import { apri, vesper, chiudiBrowser } from './aiuto.mjs';

after(chiudiBrowser);
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..', '..');

test('colpi: nessuna funzione ha lo stesso nome di un\'altra', () => {
  const dir = path.join(ROOT, 'src', 'approdo-su-vesper', 'js'), dove = {};
  for (const f of fs.readdirSync(dir).filter((f) => f.endsWith('.js')).sort()) {
    for (const m of fs.readFileSync(path.join(dir, f), 'utf8').matchAll(/^ {2}(?:async )?function\s+([\w$]+)/gm)) (dove[m[1]] ||= []).push(f);
  }
  const doppi = Object.entries(dove).filter(([, fs]) => fs.length > 1).map(([n, fs]) => `${n} (${fs.join(', ')})`);
  assert.deepEqual(doppi, [], 'una funzione con lo stesso nome prende il posto dell\'altra');
});

test('colpi: col mouse il blaster spara, anche nell\'arena', async () => {
  const g = await apri();
  await g.V((V) => V.go(1));
  const box = await g.page.locator('canvas').first().boundingBox();
  await g.page.mouse.move(box.x + box.width / 2, box.y + box.height * 0.4);
  await g.page.mouse.down();
  const z1 = await g.V((V) => { V.sim(0.4); return V.view().shots; });
  await g.page.mouse.up();
  assert.ok(z1 > 0, 'nella zona 1 partono dei colpi');
  // the arena: an echo in front of the astronaut, hit by holding the button
  await vesper(g);
  await g.V((V) => { V.arena({}); V.go(V.arena().z); V.place(0, 6); V.sim(1); V.nuke(); V.spawn('swarm', 0, 0); });
  await g.page.mouse.down();
  const a = await g.V((V) => { let shots = 0; for (let i = 0; i < 20; i++) { V.sim(0.1); shots = Math.max(shots, V.view().shots); } return { shots, kills: V.s.kills }; });
  await g.page.mouse.up();
  assert.ok(a.shots > 0, 'nell\'arena partono dei colpi');
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});

test('colpi: col tocco la levetta di mira spara, nella prova dell\'arena', async () => {
  const g = await apri({ telefono: true });
  const p = g.page;
  await p.evaluate(() => { const o = document.getElementById('overlay'); o.innerHTML = '<button data-back>x</button>'; o.classList.remove('hidden'); });
  await p.locator('#overlay [data-back]').tap();
  await p.locator('#overlay [data-worlds]').tap();
  await p.locator('#overlay [data-arena-trial]').tap();
  await p.waitForFunction(() => window.VESPER.s.state === 'play' && window.VESPER.arena().on);
  await g.V((V) => { V.place(0, 6); V.sim(1); });
  // a finger on the aim stick, pushed forward and held
  const b = await p.locator('.astick').first().boundingBox();
  const cdp = await p.context().newCDPSession(p), x = b.x + b.width / 2, y = b.y + b.height / 2;
  await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x, y, id: 1 }] });
  await cdp.send('Input.dispatchTouchEvent', { type: 'touchMove', touchPoints: [{ x, y: y - b.height * 0.4, id: 1 }] });
  const shots = await g.V((V) => { let n = 0; for (let i = 0; i < 10; i++) { V.sim(0.05); n = Math.max(n, V.view().shots); } return n; });
  await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
  assert.ok(shots > 0, 'col dito sulla levetta di mira partono dei colpi');
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});

// the other name that was taken twice: the Arena of the Echoes had its own updateArena, and the stone pillars
// of the Mother of the Swarm stopped rising from the ground
test('colpi: nella seconda fase della Madre dello Sciame si alzano i pilastri', async () => {
  const g = await apri();
  const pil = await g.V((V) => { V.go(4); V.boss(2); V.sim(8); return V.bs().pil.map((q) => q.up); });
  assert.ok(pil.length > 0 && pil.every((u) => u > 0.9), 'i pilastri sono alzati: ' + pil.join(', '));
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});
