// The base on Vesper: energy and batteries, level II, the upper floor with its stairs, comfort, saving.
import { test, after } from 'node:test';
import assert from 'node:assert/strict';
import { apri, cammina, vesper, chiudiBrowser } from './aiuto.mjs';

after(chiudiBrowser);

// a 4 × 4 m upper floor on four floor tiles, walls on two sides, and stairs that climb to it from the west
const CASA = [
  ['floor', 11, 11], ['floor', 11, 13], ['floor', 13, 11], ['floor', 13, 13],
  ['roof', 11, 11], ['roof', 11, 13], ['roof', 13, 11], ['roof', 13, 13],
  ['wall', 13, 10, 0], ['wall', 14, 11, 1], ['wall', 14, 13, 1], ['stairs', 9, 13, 3], ['bench', 18, 6],
];

test('energia: i pannelli solo di giorno, la batteria copre la notte', async () => {
  const g = await apri();
  await vesper(g, [['solar', 18, 10], ['solar', 18, 13], ['batt', 20, 16, 0, { c: 1 }], ['turret', 22, 10], ['radar', 22, 14]]);
  const giorno = await g.V((V) => { V.sim(0.5); return V.energy(); });
  assert.equal(giorno.make, 4);
  assert.equal(giorno.use, 2);
  const notte = await g.V((V) => { V.day(0.8); V.sim(0.5); return V.energy(); });
  assert.equal(notte.make, 0);
  assert.equal(notte.bat, 2, 'la batteria dà quello che manca');
  assert.equal(notte.use, 2);
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});

test('livello II: dal menu BASE, più energia, e resta dopo il ricaricamento', async () => {
  const g = await apri();
  await vesper(g, [['bench', 18, 6], ['gen', 18, 10]]);
  await g.V((V) => { V.place(16, 10, 0); V.sim(0.2); });
  await g.page.keyboard.press('b');
  const bottone = g.page.locator('[data-upgrade]');
  assert.match(await bottone.textContent(), /MIGLIORA GENERATORE/);
  const prima = await g.V((V) => V.inv());
  await bottone.click();
  await g.page.locator('[data-close]').click();
  const dopo = await g.V((V) => { V.sim(0.5); return { inv: V.inv(), en: V.energy(), gen: V.built().find((b) => b.t === 'gen') }; });
  assert.equal(dopo.gen.l, 2);
  assert.equal(dopo.en.make, 7);
  assert.equal(prima.fe - dopo.inv.fe, 8, 'costa il doppio');
  // in the first era level II is the highest: level III waits for the Avamposto
  await g.page.keyboard.press('b');
  assert.ok(await g.page.locator('[data-upgrade]').isDisabled());
  await g.page.locator('[data-close]').click();
  const ricaricato = await g.V((V) => { V.ow([0, 1]); V.sim(0.2); return V.built().find((b) => b.t === 'gen'); });
  assert.equal(ricaricato.l, 2);
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});

test('solaio e scala: si sale dalla scala, sotto si resta a terra', async () => {
  const g = await apri();
  await vesper(g, CASA);
  const terra = await g.V((V) => { V.place(6.5, 13, Math.PI / 2); V.cam(Math.PI / 2, true); V.sim(0.2); return V.s.py; });
  await cammina(g, 1.0);
  const su = await g.V((V) => V.s);
  assert.ok(su.py > terra + 2.3, `sul solaio: y ${su.py} (a terra ${terra})`);
  assert.ok(su.x > 10 && su.x < 14, 'sopra il solaio: x ' + su.x);
  // up there: a turret yes, a garage no, and not beyond the edge
  const ghost = await g.V((V) => { V.cam(Math.PI / 2, true); return { t: V.ghost('turret'), g: V.ghost('garage') }; });
  assert.match(ghost.g.why, /lassù vanno solo/);
  // under the roof the astronaut stays on the ground
  const sotto = await g.V((V) => { V.place(12, 12, 0); V.sim(0.5); return V.s.py; });
  assert.ok(sotto < terra + 0.6, 'sotto il solaio: y ' + sotto);
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});

test('i pezzi sul solaio restano lassù, e la torretta di sopra spara', async () => {
  const g = await apri();
  await vesper(g, [...CASA, ['gen', 18, 15]]);
  const r = await g.V((V) => {
    const top = V.roofTop(11, 11);
    V.build('turret', 11, 11, 0, { u: top, l: 2 }); V.ow([0, 1]); V.day(0.3);
    const t = V.built().find((b) => b.t === 'turret');
    V.place(-10, -10, 0); V.spawn('swarm', 11, 30); V.sim(5);
    return { top, t, nemici: V.enemies().length };
  });
  assert.ok(r.top > 2, 'altezza del solaio ' + r.top);
  assert.ok(Math.abs(r.t.u - r.top) < 0.01, `torretta a ${r.t.u}, solaio a ${r.top}`);
  assert.equal(r.t.l, 2);
  assert.equal(r.nemici, 0, 'la torretta ha abbattuto lo sciame');
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});

test('comodità: l\'arredo alza la salute massima', async () => {
  const g = await apri();
  await vesper(g, []);
  const zero = await g.V((V) => V.comfort());
  assert.equal(zero.tier, 0);
  assert.equal(zero.maxHp, 100);
  const tanti = await g.V((V) => {
    for (const [t, x, z] of [['table', 22, 4], ['crates', 24, 8], ['plant', 22, 8], ['bed', 24, 12], ['flag', 26, 4], ['lamp', 26, 8], ['plant', 26, 12], ['door', 13, 14]]) V.build(t, x, z);
    return V.comfort();
  });
  assert.ok(tanti.n >= 16, 'comodità ' + tanti.n);
  assert.equal(tanti.tier, 2);
  assert.equal(tanti.maxHp, 115);
  await g.chiudi();
});
