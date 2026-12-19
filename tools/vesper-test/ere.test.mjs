// The eras of the base: what the next era asks, moving on from the BASE menu, the levels each era allows.
import { test, after } from 'node:test';
import assert from 'node:assert/strict';
import { apri, vesper, chiudiBrowser } from './aiuto.mjs';

after(chiudiBrowser);

// eight machines and a few pieces of furniture: enough for the Avamposto (with the two missions of vesper())
const BASE = [
  ['bench', 18, 6], ['turret', 18, 10, 0, { l: 2 }], ['gen', 18, 14], ['solar', 18, 18], ['solar', 21, 18], ['store', 22, 6], ['radar', 22, 10], ['batt', 22, 14],
  ['table', 26, 4], ['crates', 26, 8], ['plant', 26, 12], ['flag', 26, 16],
];

test('si parte nell\'era Primordiale, con le macchine fino al livello II', async () => {
  const g = await apri();
  await vesper(g, [['bench', 18, 6], ['turret', 18, 10, 0, { l: 2 }]]);
  const e = await g.V((V) => V.era());
  assert.equal(e.name, 'Primordiale');
  assert.equal(e.maxL, 2);
  assert.ok(e.tower, 'la torre della base accanto alla navetta');
  await g.V((V) => { V.place(16, 10, 0); V.sim(0.2); });
  await g.page.keyboard.press('b');
  const up = g.page.locator('[data-upgrade]');
  assert.ok(await up.isDisabled(), 'il livello III aspetta l\'era Avamposto');
  assert.match(await up.textContent(), /serve l'era Avamposto/);
  assert.ok(await g.page.locator('[data-era]').isDisabled(), 'per l\'Avamposto manca ancora qualcosa');
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});

test('con i requisiti si passa all\'Avamposto, e la torretta arriva al livello III', async () => {
  const g = await apri();
  await vesper(g, BASE);
  await g.V((V) => { V.give({ cur: 40 }); V.place(16, 10, 0); V.sim(0.2); });
  await g.page.keyboard.press('b');
  const testo = await g.page.locator('#overlay').textContent();
  assert.match(testo, /Era della base: Primordiale/);
  assert.doesNotMatch(testo, /✗/, 'tutti i requisiti a posto: ' + testo.match(/per l'era[^;]*/)?.[0]);
  await g.page.locator('[data-era]').click();
  const e = await g.V((V) => V.era());
  assert.equal(e.name, 'Avamposto');
  assert.equal(e.maxL, 3);
  const up = g.page.locator('[data-upgrade]');
  assert.match(await up.textContent(), /LIVELLO III/);
  await up.click();
  const t = await g.V((V) => V.built().find((b) => b.t === 'turret'));
  assert.equal(t.l, 3);
  // the era stays after reloading the planet
  const dopo = await g.V((V) => { V.ow([0, 1]); return V.era().name; });
  assert.equal(dopo, 'Avamposto');
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});

test('nell\'era Maestra più salute e zaino più grande', async () => {
  const g = await apri();
  await vesper(g, []);
  const prima = await g.V((V) => V.comfort().maxHp);
  const dopo = await g.V((V) => { V.era(4); return V.comfort().maxHp; });
  assert.equal(dopo - prima, 15);
  await g.chiudi();
});
