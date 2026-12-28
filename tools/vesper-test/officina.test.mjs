// Bruno's workshop: a post at the base for the engineer of the Pellicano. It is built once Bruno is safe, Bruno moves
// next to it, and there he recycles minerals, gives back everything you dismantle and improves blaster and suit.
import { test, after } from 'node:test';
import assert from 'node:assert/strict';
import { apri, vesper, chiudiBrowser } from './aiuto.mjs';

after(chiudiBrowser);

const SALVO = { sonda: { s: 4, done: true }, spore: { s: 2, done: true }, pellicano: { s: 4, done: true }, bruno: { s: 4, done: true }, reattore: { s: 2, done: true } };

test("officina di Bruno: si costruisce solo dopo averlo salvato, e Bruno ci va a vivere accanto", async () => {
  const g = await apri();
  await vesper(g);
  const r = await g.V((V, SALVO) => {
    V.evSet({ next: 1e9 }); V.place(30, 30, 0); V.sim(0.2);
    const prima = V.ghost('bruno', 0, 0).why;
    V.sqSet(SALVO); V.sim(0.3);
    const dopo = V.ghost('bruno', 0, 0).why;
    const casa0 = V.crew().bruno;
    V.build('bruno', 22, 18); V.sim(0.1);
    // a placed workshop moves Bruno's home: the test calls what the placement does
    V.sqSet(SALVO); V.ow([0, 1]); V.sqSet(SALVO); V.sim(4);
    const c = V.crew().bruno;
    return { prima, dopo, casa0, c, shop: V.bru().shop };
  }, SALVO);
  assert.match(r.prima, /prima salva Bruno/);
  assert.doesNotMatch(r.dopo, /Bruno/, 'salvato Bruno, la si può costruire');
  assert.equal(r.c.mode, 'home'); assert.ok(r.shop);
  assert.ok(Math.hypot(r.c.hx - 22, r.c.hz - 18) < 4, 'Bruno abita accanto alla sua officina: ' + JSON.stringify(r.c));
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});

test("officina di Bruno: parlandogli si apre l'officina, e ricicla quello che avanza", async () => {
  const g = await apri();
  await vesper(g);
  const r = await g.V((V, SALVO) => {
    V.evSet({ next: 1e9 }); V.sqSet(SALVO); V.build('bruno', 22, 18); V.ow([0, 1]); V.sqSet(SALVO); V.sim(2);
    const c = V.crew().bruno; V.place(c.x + 1.5, c.z, 0); V.sim(0.1);
    const label = V.crew().bruno.label;
    V.give2({ fe: 30, cu: 5, qz: 5, ic: 2, ti: 0, am: 0 });
    V.crewTalk('bruno'); const state = V.s.state;
    const a = V.recycle('qz'), b = V.recycle('ti');
    return { label, state, a, b };
  }, SALVO);
  assert.match(r.label, /Bruno/);
  assert.equal(r.state, 'shop', "parlare con Bruno apre l'officina");
  assert.equal(r.a.fe, 27); assert.equal(r.a.qz, 7, '3 di ferrite, quella che avanza di più, diventano 2 di quarzo');
  assert.equal(r.b.fe, 19); assert.equal(r.b.ti, 1, '8 di ferrite diventano 1 di titanio');
  const btn = g.page.locator('[data-ricicla="ic"]');
  assert.match(await btn.textContent(), /\+2 GHIACCIO/);
  await btn.click();
  const inv = await g.V((V) => V.inv());
  assert.equal(inv.ic, 4); assert.equal(inv.fe, 16);
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});

test("officina di Bruno: blaster e tuta migliorano con i minerali, un'era per livello", async () => {
  const g = await apri();
  await vesper(g);
  const r = await g.V((V, SALVO) => {
    V.evSet({ next: 1e9 }); V.sqSet(SALVO); V.build('bruno', 22, 18); V.ow([0, 1]); V.sqSet(SALVO); V.era(0); V.sim(0.2);
    const base = V.bru();
    const l1 = V.bru('canna'), l2no = V.bru('canna');
    V.era(1); const l2 = V.bru('canna');
    const hp = V.bru('piastre'), fr = V.bru('freddo');
    return { base, l1, l2no, l2, hp, fr };
  }, SALVO);
  assert.equal(r.l1.up.canna, 1);
  assert.ok(Math.abs(r.l1.dmg / r.base.dmg - 1.08) < 1e-6, 'canna I: +8% di danni');
  assert.equal(r.base.inv.fe - r.l1.inv.fe, 4); assert.equal(r.base.inv.ti - r.l1.inv.ti, 1);
  assert.equal(r.l2no.up.canna, 1, "il livello II aspetta l'era Avamposto");
  assert.equal(r.l2.up.canna, 2); assert.equal(r.l1.inv.fe - r.l2.inv.fe, 8, 'il livello II costa il doppio');
  assert.equal(r.hp.maxHp - r.l2.maxHp, 10, 'piastre I: +10 di salute massima');
  assert.ok(r.fr.heat < r.hp.heat, 'col raffreddamento il blaster scalda meno');
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});

test("officina di Bruno: smontando con l'officina tornano tutti i minerali, senza solo la metà", async () => {
  const g = await apri();
  await vesper(g);
  const r = await g.V((V, SALVO) => {
    V.evSet({ next: 1e9 }); V.sqSet(SALVO); V.ow([0, 1]); V.sqSet(SALVO); V.sim(0.2);
    const R = V.rules(), cost = R.BI.gen.cost;
    V.build('gen', 30, 30); V.place(31.5, 30, 0); V.give2({ fe: 10, cu: 10, am: 5 });
    V.dismantle(); const meta = V.inv();
    V.build('bruno', 22, 18); V.build('gen', 30, 30); V.place(31.5, 30, 0); V.give2({ fe: 10, cu: 10, am: 5 });
    V.dismantle(); const tutto = V.inv();
    return { cost, meta, tutto };
  }, SALVO);
  assert.equal(r.meta.fe, 10 + Math.floor(r.cost.fe / 2));
  assert.equal(r.tutto.fe, 10 + r.cost.fe); assert.equal(r.tutto.cu, 10 + r.cost.cu); assert.equal(r.tutto.am, 5 + r.cost.am);
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});
