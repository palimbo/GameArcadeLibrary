// The camps on the other planets: their build menu, paid in crystals, with the pieces of the planet.
import { test, after } from 'node:test';
import assert from 'node:assert/strict';
import { apri, chiudiBrowser } from './aiuto.mjs';

after(chiudiBrowser);

const CAMPI = { 6: ['Nerea', 'PALAFITTA'], 8: ['Brontea', 'TETTOIA'], 10: ['Limora', 'FILTRO'], 12: ['Zefira', 'ANCORA'], 14: ['Arenia', 'TENDA'], 16: ['Ialina', 'SMORZATORE'] };

for (const [z, [nome, pezzo]] of Object.entries(CAMPI)) {
  test(`campo su ${nome}: menu coi cristalli e i pezzi del pianeta`, async () => {
    const g = await apri();
    const ship = await g.V((V, z) => { V.go(z); V.give({ cur: 50 }); V.sim(0.3); return V.ship(); }, Number(z));
    await g.V((V, s) => { V.place(s[0] + 9, s[1] + 3, 0); V.sim(0.2); }, ship);
    await g.page.keyboard.press('b');
    const menu = await g.page.locator('#overlay').textContent();
    assert.match(menu, new RegExp('CAMPO SU ' + nome.toUpperCase()));
    assert.match(menu, new RegExp(pezzo));
    assert.match(menu, /◆/);
    assert.doesNotMatch(menu, /GARAGE|STALLA|RAFFINERIA/, 'i pezzi di Vesper non ci sono');
    assert.deepEqual(g.errori, []);
    await g.chiudi();
  });
}
