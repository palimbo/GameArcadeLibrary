// On a phone in portrait, by touch: the BASE menu and level II.
import { test, after } from 'node:test';
import assert from 'node:assert/strict';
import { apri, vesper, chiudiBrowser } from './aiuto.mjs';

after(chiudiBrowser);

test('telefono: il menu BASE e il pulsante MIGLIORA funzionano col tocco', async () => {
  const g = await apri({ telefono: true });
  await g.V((V) => V.touch(true));
  await vesper(g, [['bench', 18, 6], ['turret', 17, 11]]);
  await g.V((V) => { V.place(15.5, 11, Math.PI / 2); V.sim(0.2); });
  await g.page.keyboard.press('b');
  const bottone = g.page.locator('[data-upgrade]');
  assert.match(await bottone.textContent(), /MIGLIORA TORRETTA/);
  await bottone.tap();
  const t = await g.V((V) => V.built().find((b) => b.t === 'turret'));
  assert.equal(t.l, 2);
  await g.page.locator('[data-close]').tap();
  const s = await g.V((V) => V.s);
  assert.equal(s.state, 'play');
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});
