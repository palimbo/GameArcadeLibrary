// The machines break: the raids of the swarm go for the machines of the base, a broken machine stays off (and stays broken
// in the save) until it is repaired, by you at the machine for half of its cost or by Bruno's workshop for a quarter.
import { test, after } from 'node:test';
import assert from 'node:assert/strict';
import { apri, vesper, chiudiBrowser } from './aiuto.mjs';

after(chiudiBrowser);

const SALVO = { sonda: { s: 4, done: true }, spore: { s: 2, done: true }, pellicano: { s: 4, done: true }, bruno: { s: 4, done: true }, reattore: { s: 2, done: true } };

test("guasti: in un'incursione lo sciame va contro le macchine più vicine di te, e le rompe", async () => {
  const g = await apri();
  await vesper(g);
  const r = await g.V((V) => {
    V.evSet({ next: 1e9 }); V.day(0.3);
    V.build('solar', 26, 4); V.build('gen', 26, -2); V.build('store', 30, 1); V.build('refin', 22, 8);
    V.place(-40, 0, 0); V.sim(0.2);
    V.raidNow(); V.sim(0.1);
    // the raid comes from a random side: you stand beyond the machines, on the far side from the swarm, so they are closer
    for (let i = 0; i < 90; i++) {
      const en = V.enemies(); if (en.length) { let cx = 0, cz = 0; for (const e of en) { cx += e.x; cz += e.z; } cx /= en.length; cz /= en.length; const dx = 26 - cx, dz = 2 - cz, l = Math.hypot(dx, dz) || 1; V.place(26 + dx / l * 30, 2 + dz / l * 30, 0); }
      V.give({ hp: 999 }); V.sim(1); if (V.machines().some((q) => q.broken)) break;
    }
    return { m: V.machines(), msg: V.msg(), enemies: V.enemies().length };
  });
  const hit = r.m.filter((q) => q.hp < 100);
  assert.ok(hit.length > 0, 'lo sciame ha morso qualche macchina: ' + JSON.stringify(r));
  assert.ok(r.m.some((q) => q.broken), 'e almeno una si è rotta: ' + JSON.stringify(r.m));
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});

test("guasti: la macchina rotta si spegne, resta rotta nel salvataggio e si ripara da soli per metà del costo", async () => {
  const g = await apri();
  await vesper(g);
  const r = await g.V((V) => {
    V.evSet({ next: 1e9 }); V.day(0.3);
    V.build('gen', 26, -2); V.place(26, 0.5, Math.PI); V.sim(0.3);
    const e0 = V.energy().make;
    V.hurtMachine(0, 500); V.sim(0.3);
    const e1 = V.energy().make, label = V.actNow();
    V.ow([0, 1]); V.sim(0.2); const dopo = V.machines()[0];
    V.place(26, 0.5, Math.PI); V.sim(0.1);
    V.give2({ fe: 10, cu: 10, am: 5 }); V.act(); V.sim(0.3);
    return { e0, e1, label, dopo, m: V.machines()[0], inv: V.inv(), e2: V.energy().make };
  });
  assert.ok(r.e0 >= 4 && r.e1 === 0, 'rotto, il generatore non dà energia: ' + JSON.stringify(r));
  assert.match(r.label, /Ripara generatore \(2 ferrite, 1 rame, 1 ambra\)/);
  assert.ok(r.dopo.broken && r.dopo.hp === 0, 'resta rotto nel salvataggio');
  assert.ok(!r.m.broken && r.m.hp === 100 && r.e2 >= 4, 'riparato funziona di nuovo');
  assert.equal(r.inv.fe, 8); assert.equal(r.inv.cu, 9); assert.equal(r.inv.am, 4);
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});

test("guasti: Bruno ripara tutto dalla sua officina per un quarto del costo, e i graffi gratis", async () => {
  const g = await apri();
  await vesper(g);
  const r = await g.V((V, SALVO) => {
    V.evSet({ next: 1e9 }); V.sqSet(SALVO); V.day(0.3);
    V.build('bruno', 22, 18); V.build('gen', 26, -2); V.build('turret', 30, 4); V.build('solar', 26, 8);
    V.ow([0, 1]); V.sqSet(SALVO); V.sim(0.2);
    V.hurtMachine(1, 500); V.hurtMachine(2, 500); V.hurtMachine(3, 40);
    V.give2({ fe: 20, cu: 20, ti: 5, am: 5, qz: 5 });
    V.openBruno(); const html = document.querySelector('#overlay').textContent;
    const inv = V.bruFix();
    return { html, inv, m: V.machines() };
  }, SALVO);
  assert.match(r.html, /RIPARA TUTTO · 2 MACCHINE ROTTE/);
  // a quarter: generator fe 4 cu 2 am 1 → 1, 1, 1; turret fe 5 cu 2 ti 1 → 2, 1, 1
  assert.equal(r.inv.fe, 17); assert.equal(r.inv.cu, 18); assert.equal(r.inv.am, 4); assert.equal(r.inv.ti, 4);
  assert.ok(r.m.every((q) => !q.broken && q.hp === 100), JSON.stringify(r.m));
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});
