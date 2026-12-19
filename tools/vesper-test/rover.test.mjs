// The garage and the rover: get on, drive, get off.
import { test, after } from 'node:test';
import assert from 'node:assert/strict';
import { apri, cammina, vesper, chiudiBrowser } from './aiuto.mjs';

after(chiudiBrowser);

test('si sale sul rover, si guida e si scende', async () => {
  const g = await apri();
  await vesper(g, [['bench', 12, 4], ['garage', 14, 20, 0]]);
  const sale = await g.V((V) => { V.place(14, 24, Math.PI); V.sim(0.1); const a = V.actNow(); V.act(); V.sim(0.1); V.cam(0, true); return { a, rov: V.rover() }; });
  assert.ok(sale.rov.on, 'sul rover (azione: ' + sale.a + ')');
  await cammina(g, 3);
  const dopo = await g.V((V) => V.rover());
  assert.ok(Math.hypot(dopo.x - sale.rov.x, dopo.z - sale.rov.z) > 10, `il rover si è mosso: ${dopo.x}, ${dopo.z}`);
  const scende = await g.V((V) => { V.sim(1.5); V.act(); V.sim(0.1); return { rov: V.rover(), s: V.s }; });
  assert.equal(scende.rov.on, false);
  assert.ok(Math.hypot(scende.s.x - scende.rov.x, scende.s.z - scende.rov.z) > 1, 'sceso accanto al rover');
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});

test('officina del rover: il motore si migliora al garage, il livello II aspetta l\'era', async () => {
  const g = await apri();
  await vesper(g, [['bench', 12, 4], ['garage', 14, 20, 0]]);
  await g.V((V) => { V.place(14, 24, Math.PI); V.sim(0.2); });
  await g.page.keyboard.press('b');
  const mot = g.page.locator('[data-rov="mot"]');
  assert.match(await mot.textContent(), /MOTORE · LIVELLO I(?!I)/);
  await mot.click();
  assert.equal((await g.V((V) => V.rover())).up.mot, 1);
  assert.ok(await mot.isDisabled(), 'il livello II del motore aspetta l\'Avamposto');
  assert.match(await mot.textContent(), /serve l'era Avamposto/);
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});

test('NOS: tenuto premuto spinge oltre la velocità massima e consuma il serbatoio', async () => {
  const g = await apri();
  await vesper(g, [['bench', 12, 4], ['garage', 14, 20, 0]]);
  await g.V((V) => { V.rovUp({ nos: 1 }); V.place(14, 24, Math.PI); V.sim(0.1); V.act(); V.sim(0.1); V.cam(0, true); });
  await g.page.keyboard.down('w');
  const senza = await g.V((V) => { V.sim(2.5); return V.rover(); });
  await g.page.keyboard.down(' ');
  const con = await g.V((V) => { V.sim(1.2); return V.rover(); });
  await g.page.keyboard.up(' '); await g.page.keyboard.up('w');
  assert.ok(senza.v < 15.5, 'senza NOS: ' + senza.v);
  assert.ok(con.v > 18, 'con il NOS: ' + con.v);
  assert.ok(con.nos < senza.nos - 0.8, `serbatoio da ${senza.nos} a ${con.nos}`);
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});

test('la torretta del rover spara allo sciame', async () => {
  const g = await apri();
  await vesper(g, [['bench', 12, 4], ['garage', 14, 20, 0]]);
  const n = await g.V((V) => { V.rovUp({ tor: 3 }); V.place(14, 24, Math.PI); V.sim(0.1); V.act(); V.sim(0.1); const r = V.rover(); V.spawn('swarm', r.x + 8, r.z + 6); V.sim(5); return V.enemies().length; });
  assert.equal(n, 0);
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});
