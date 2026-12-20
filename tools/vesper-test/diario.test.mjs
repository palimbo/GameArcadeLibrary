// The diary of the base: what comes next, and the pages written day by day.
import { test, after } from 'node:test';
import assert from 'node:assert/strict';
import { apri, vesper, chiudiBrowser } from './aiuto.mjs';

after(chiudiBrowser);

test('il diario si apre con J e dal menu BASE, e dice cosa viene dopo', async () => {
  const g = await apri();
  await vesper(g, [['bench', 18, 6], ['gen', 18, 10]]);
  await g.V((V) => { V.place(16, 14, 0); V.sim(0.2); });
  await g.page.keyboard.press('j');
  const testo = await g.page.locator('#overlay').textContent();
  assert.match(testo, /DIARIO DELLA BASE/);
  assert.match(testo, /Giorno 1 su Vesper/);
  assert.match(testo, /Era Avamposto: le macchine arrivano al livello III\. Manca: 8 macchine/);
  assert.match(testo, /Il garage dà il rover/, 'col banco di lavoro: il prossimo passo è il garage');
  assert.doesNotMatch(testo, /Il banco di lavoro sblocca/, 'il banco c\'è già');
  assert.match(testo, /Pezzi che non hai mai costruito: [^.]*serra/);
  assert.match(testo, /Arredo che non hai ancora: [^.]*pianta di Vesper/);
  assert.match(testo, /Trofei ancora da vincere: la missione Grotte di Ghiaccio, la missione Rovine Antiche/);
  // to the BASE menu and back
  await g.page.locator('[data-build-menu]').click();
  assert.match(await g.page.locator('#overlay h2').textContent(), /BASE/);
  await g.page.locator('[data-diary]').click();
  assert.match(await g.page.locator('#overlay h2').textContent(), /DIARIO/);
  await g.page.locator('[data-close]').click();
  assert.equal(await g.V((V) => V.s.state), 'play');
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});

test('le pagine: il primo pezzo di ogni tipo, i trofei, le ere, una volta sola', async () => {
  const g = await apri();
  await vesper(g, []);
  await g.V((V) => { V.place(30, 30, 0); V.sim(0.2); });
  // build two lamps from the BASE menu (placing goes on after the first): the diary writes it once
  await g.page.keyboard.press('b');
  await g.page.evaluate(() => document.querySelector('[data-build="lamp"]').click()); // the menu is long: no need to scroll
  for (let i = 0; i < 2; i++) await g.V((V, i) => { V.place(30 + i * 4, 30, 0); V.sim(0.1); V.placeNow(); V.sim(0.1); }, i);
  await g.page.keyboard.press('b'); // done placing
  const r = await g.V((V) => { V.tro('meteore'); V.tro('meteore'); V.day(1.3); V.tro('carovana'); return { d: V.diary(), lamps: V.built().filter((b) => b.t === 'lamp').length }; });
  assert.equal(r.lamps, 2);
  const t = r.d.log.map((e) => e.t);
  assert.equal(t.filter((x) => /prima volta: lampione/.test(x)).length, 1, 'il primo lampione, una volta: ' + t.join(' / '));
  assert.equal(t.filter((x) => /pioggia di meteoriti/.test(x)).length, 1);
  const car = r.d.log.find((e) => /carovana/.test(e.t));
  assert.equal(car.d, 2, 'la carovana il secondo giorno');
  await g.page.keyboard.press('j');
  const testo = await g.page.locator('#overlay').textContent();
  assert.match(testo, /Giorno 2Un trofeo per la bacheca: la carovana salvata/);
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});
