// The posts of the four of the lifeboat (Dario, Livia, Irene, Nico): built once they live at the base after Astrea, each one
// moves next to their own, and there they do their job: defence and raid warnings, a place on the map, rare minerals, a dish.
import { test, after } from 'node:test';
import assert from 'node:assert/strict';
import { apri, vesper, chiudiBrowser } from './aiuto.mjs';

after(chiudiBrowser);

const POSTI = [['cmd', 'dario', 22, 18], ['maps', 'livia', -22, 18], ['lab', 'irene', 22, -18], ['cook', 'nico', -22, -18]];

test("postazioni: si costruiscono solo quando l'equipaggio della scialuppa è a Vesper, e ognuno va a vivere accanto alla sua", async () => {
  const g = await apri();
  await vesper(g);
  const r = await g.V((V, POSTI) => {
    V.evSet({ next: 1e9 }); V.place(30, 30, 0); V.sim(0.2);
    const prima = POSTI.map(([t]) => V.ghost(t, 0, 0).why);
    V.fin(1); V.sim(0.1);
    const dopo = POSTI.map(([t]) => V.ghost(t, 0, 0).why);
    for (const [t, , x, z] of POSTI) V.build(t, x, z);
    V.ow([0, 1]); V.sim(3);
    const c = V.crew();
    return { prima, dopo, casa: POSTI.map(([t, id, x, z]) => ({ id, mode: c[id].mode, d: Math.hypot(c[id].hx - x, c[id].hz - z) })) };
  }, POSTI);
  for (const w of r.prima) assert.match(w, /non è ancora a Vesper/);
  for (const w of r.dopo) assert.doesNotMatch(w, /Vesper/);
  for (const q of r.casa) { assert.equal(q.mode, 'home', q.id); assert.ok(q.d < 4, q.id + ' accanto alla sua postazione: ' + q.d); }
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});

test("postazioni: Nico cucina un piatto al giorno, che dura fino al mattino dopo", async () => {
  const g = await apri();
  await vesper(g);
  const r = await g.V((V) => {
    V.evSet({ next: 1e9 }); V.fin(1); V.build('cook', -22, -18); V.ow([0, 1]); V.day(3.3); V.sim(0.2);
    const base = V.meal('x');
    const open = V.post('nico').state;
    const a = V.meal('stufato'), b = V.meal('spiedini');
    V.day(4.2); const domani = V.meal('x');
    V.day(4.3); const c = V.meal('spiedini');
    return { base, open, a, b, domani, c };
  });
  assert.equal(r.open, 'shop', "parlando con Nico si apre la cucina");
  assert.equal(r.a.maxHp - r.base.maxHp, 25, 'stufato: +25 di salute massima');
  assert.equal(r.b.meal.k, 'stufato', 'un piatto solo al giorno');
  assert.equal(r.domani.maxHp, r.base.maxHp, 'il giorno dopo è finito');
  assert.ok(Math.abs(r.c.dmg / r.base.dmg - 1.15) < 1e-6, 'spiedini: +15% di danni');
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});

test("postazioni: Livia segna un posto sulla mappa e Irene dà titanio o ambra, una volta al giorno", async () => {
  const g = await apri();
  await vesper(g);
  const r = await g.V((V) => {
    V.evSet({ next: 1e9 }); V.fin(1); V.build('maps', -22, 18); V.build('lab', 22, -18); V.ow([0, 1]); V.day(3.3); V.sim(0.2);
    V.give2({ ti: 0, am: 0 });
    const l1 = V.post('livia'), l2 = V.post('livia');
    const i1 = V.post('irene'), i2 = V.post('irene');
    V.day(4.3); const i3 = V.post('irene');
    return { l1, l2, i1, i2, i3 };
  });
  assert.ok(r.l1.pin, 'Livia mette una bandierina: ' + r.l1.msg);
  assert.match(r.l1.msg, /Livia: «C'è/);
  assert.match(r.l2.msg, /Torna domani/);
  assert.equal(r.i1.inv.ti, 2); assert.equal(r.i2.inv.ti, 2, 'una volta al giorno');
  assert.equal(r.i3.inv.am, 2, "il giorno dopo tocca all'ambra");
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});

test("postazioni: col posto di comando Dario avvisa prima dell'incursione e le difese fanno più danni", async () => {
  const g = await apri();
  await vesper(g);
  const r = await g.V((V) => {
    V.evSet({ next: 1e9 }); V.fin(1); V.day(0.3);
    V.build('solar', 26, 4); V.build('gen', 26, -2); V.build('store', 30, 1); V.ow([0, 1]); V.place(10, 0, 0); V.sim(0.2);
    const k0 = V.defK();
    V.raid(18); V.sim(0.5); const senza = V.raid();
    V.build('cmd', 22, 18); V.ow([0, 1]); V.place(10, 0, 0); V.sim(0.2);
    V.raid(21); V.sim(1.5); const avviso = V.raid(), msg = V.msg();
    V.sim(20); const dopo = V.raid(), en = V.enemies();
    return { k0, k1: V.defK(), senza, avviso, msg, dopo, en: en.length, ex: en.length && Math.atan2(en[0].z, en[0].x) };
  });
  assert.equal(r.k0, 1); assert.equal(r.k1, 1.2);
  assert.equal(r.senza.a, null, 'senza Dario nessun avviso');
  assert.ok(r.avviso.a !== null && r.avviso.pin, 'Dario avvisa e segna il lato sulla mappa');
  assert.match(r.msg, /Dario: «Incursione in arrivo/);
  assert.ok(r.en > 0, "l'incursione arriva");
  const da = Math.abs(Math.atan2(Math.sin(r.ex - r.avviso.a), Math.cos(r.ex - r.avviso.a)));
  assert.ok(da < 0.6, "dal lato annunciato: " + da);
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});
