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
