// ORA's shop, the second page of the beacon: suits, rare minerals on the open planet, a lost reserve back.
import { test, after } from 'node:test';
import assert from 'node:assert/strict';
import { apri, vesper, chiudiBrowser } from './aiuto.mjs';

after(chiudiBrowser);

test('bottega di ORA: la tuta si compra una volta e poi si cambia gratis', async () => {
  const g = await apri();
  await vesper(g);
  await g.V((V) => { V.give({ cur: 500 }); V.shop(); });
  await g.page.locator('[data-shop-tab="bot"]').click();
  const ambra = g.page.locator('[data-suit="ambra"]');
  assert.match(await ambra.textContent(), /◆ 80/);
  await ambra.click();
  let s = await g.V((V) => V.shop('bot'));
  assert.equal(s.suit, 'ambra'); assert.deepEqual(s.suits, ['ambra']); assert.equal(s.cur, 420);
  assert.ok(await ambra.isDisabled(), 'la tuta indossata non si ricompra');
  await g.page.locator('[data-suit="bianca"]').click();
  await ambra.click();
  s = await g.V((V) => V.shop('bot'));
  assert.equal(s.suit, 'ambra'); assert.equal(s.cur, 420, 'rimettersi una tuta già comprata non costa');
  assert.ok(await g.page.locator('[data-suit="astrea"]').isDisabled(), "l'Oro di Astrea costa più dei cristalli che restano");
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});

test('bottega di ORA: titanio e ambra sul pianeta aperto, finché lo zaino ha posto', async () => {
  const g = await apri();
  await vesper(g);
  const prima = await g.V((V) => { V.give({ cur: 300 }); return V.shop('bot'); });
  await g.page.locator('[data-shop-min="ti"]').click();
  await g.page.locator('[data-shop-min="am"]').click();
  const dopo = await g.V((V) => V.shop('bot'));
  assert.equal(dopo.inv.ti, prima.inv.ti + 5); assert.equal(dopo.inv.am, prima.inv.am + 5);
  assert.equal(dopo.cur, 300 - 50 - 60);
  const pieno = await g.V((V) => { const c = V.rules().cap(); V.give2({ ti: c - 2 }); V.shop('bot'); return c; });
  assert.ok(pieno > 0);
  assert.ok(await g.page.locator('[data-shop-min="ti"]').isDisabled(), 'zaino pieno');
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});

test('bottega di ORA: torna una riserva persa, non una in più; i minerali solo sul pianeta aperto', async () => {
  const g = await apri();
  const max = await g.V((V) => { const m = V.s.lives; V.give({ cur: 100, lives: m - 1 }); V.shop('bot'); return m; });
  assert.equal(await g.page.locator('[data-shop-min]').count(), 0, 'nelle zone non ci sono minerali da comprare');
  const life = g.page.locator('[data-life]');
  await life.click();
  const s = await g.V((V) => V.s);
  assert.equal(s.lives, max); assert.equal(s.cur, 60);
  assert.ok(await life.isDisabled(), 'riserve al completo');
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});
