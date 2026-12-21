// The balance of the base: simulated games (tools/vesper-bilancia.mjs) reach every era within the target minutes.
import { test, after } from 'node:test';
import assert from 'node:assert/strict';
import { apri, chiudiBrowser } from './aiuto.mjs';
import { bot, OBIETTIVI } from '../vesper-bilancia.mjs';

after(chiudiBrowser);

test('partite simulate: le ere arrivano nei tempi giusti, senza blocchi', async () => {
  const all = [];
  for (const seed of [1, 2, 3]) {
    const g = await apri();
    await g.V((V) => { V.go(5); V.ow([0]); });
    all.push(await g.V(bot, { seed }));
    assert.deepEqual(g.errori, []);
    await g.chiudi();
  }
  for (const [era, [lo, hi]] of Object.entries(OBIETTIVI)) {
    for (const r of all) assert.ok(r.eras[era], `l'era ${era} si raggiunge: ` + JSON.stringify(r.stuck));
    const avg = all.reduce((a, r) => a + r.eras[era], 0) / all.length;
    assert.ok(avg >= lo && avg <= hi, `${era} in media a ${avg.toFixed(1)}′, l'obiettivo è ${lo}-${hi}′`);
  }
});
