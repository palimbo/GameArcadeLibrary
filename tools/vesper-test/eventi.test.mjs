// The events of the open planet: meteor shower, caravan of the grazers, ORA's supply capsule.
import { test, after } from 'node:test';
import assert from 'node:assert/strict';
import { apri, vesper, chiudiBrowser } from './aiuto.mjs';

after(chiudiBrowser);

test('pioggia di meteoriti: avvisi, impatti, e i frammenti danno minerali rari', async () => {
  const g = await apri();
  await vesper(g, []);
  const r = await g.V((V) => {
    V.place(40, 40, 0); V.day(0.8); V.give2({ ti: 0, am: 0 });
    const ok = V.event('meteore'); V.sim(3);
    const durante = V.ev();
    for (let i = 0; i < 36; i++) { V.give({ hp: 100 }); V.sim(1); } const fine = V.ev();
    const met = V.pickups().filter((p) => p.kind === 'met');
    // walk over every fragment
    for (const p of met) { V.place(p.x, p.z, 0); V.sim(0.4); }
    return { ok, durante, fine, met: met.length, inv: V.inv(), hp: V.s.hp };
  });
  assert.ok(r.ok);
  assert.equal(r.durante.k, 'meteore');
  assert.equal(r.fine.k, null, 'la pioggia finisce');
  assert.ok(r.met > 0, 'almeno un frammento a terra');
  assert.ok((r.inv.ti || 0) + (r.inv.am || 0) > 0, 'titanio o ambra dai frammenti: ' + JSON.stringify(r.inv));
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});

test('carovana: attraversa la piana, lo sciame la attacca, chi arriva paga in cristalli', async () => {
  const g = await apri();
  await vesper(g, []);
  const r = await g.V((V) => {
    V.place(40, 40, 0); V.give({ cur: 0 });
    const ok = V.event('carovana'); const s0 = V.ev();
    // the swarm that comes for the herd is cleared at once (as a player defending it would)
    let hunts = 0;
    for (let i = 0; i < 160 && V.ev().k; i++) { V.sim(1); V.nuke(); hunts = Math.max(hunts, V.ev().hunts); }
    return { ok, s0, hunts, end: V.ev(), cur: V.s.cur };
  });
  assert.ok(r.ok, 'la carovana parte');
  assert.equal(r.s0.herd, 7);
  assert.equal(r.end.k, null, 'l\'evento finisce');
  assert.ok(r.hunts >= 1, 'lo sciame l\'ha attaccata');
  assert.ok(r.cur >= 12, 'cristalli di ricompensa: ' + r.cur);
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});

test('capsula: cade, lo sciame la difende, poi si apre', async () => {
  const g = await apri();
  await vesper(g, []);
  const r = await g.V((V) => {
    V.place(40, 40, 0); V.give({ cur: 0 });
    const ok = V.event('capsula'); V.sim(5);
    const e = V.ev(), guard = V.enemies().length;
    V.place(e.x + 1.5, e.z, 0); V.sim(0.1);
    const label1 = V.actNow();
    V.nuke(); V.sim(2); V.place(e.x + 1.5, e.z, 0); V.sim(0.1);
    const label2 = V.actNow(); V.act(); V.sim(0.2);
    return { ok, e, guard, label1, label2, after: V.ev(), cur: V.s.cur };
  });
  assert.ok(r.ok);
  assert.ok(r.e.landed, 'atterrata');
  assert.ok(r.guard >= 4, 'lo sciame arriva: ' + r.guard);
  assert.match(r.label1, /prima via lo sciame/);
  assert.equal(r.label2, 'Apri la capsula');
  assert.ok(r.after.open);
  assert.ok(r.cur >= 15, 'cristalli: ' + r.cur);
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});

test('gli eventi arrivano da soli col tempo', async () => {
  const g = await apri();
  await vesper(g, []);
  const k = await g.V((V) => { V.place(40, 40, 0); V.evSet({ next: 1 }); V.sim(2); return V.ev().k; });
  assert.ok(['meteore', 'carovana', 'capsula'].includes(k), 'evento: ' + k);
  await g.chiudi();
});
