// The journey: the base is never thrown away by the end of the adventure or by the world picker, and from the ship
// one goes back to Vesper or to a planet already reached (src/approdo-su-vesper/js/45b-viaggio.js).
import { test, after } from 'node:test';
import assert from 'node:assert/strict';
import { apri, vesper, chiudiBrowser } from './aiuto.mjs';

after(chiudiBrowser);
const BASE = [['solar', 3, 3], ['gen', 6, 3]];
// next to the ship (runs in the page)
const vicinoNavetta = (g) => g.V((V) => { const s = V.ship(); V.place(s[0] + 4.5, s[1]); return V.journey(); });
// a click on the menu, past the card of the initials that a new record opens (it comes a moment after the record)
// (it may come up to a couple of seconds late on a slow machine: wait for it, if a record is coming, before the click)
const clic = async (g, sel) => {
  await g.page.waitForSelector('#ai-modal', { timeout: 2500 }).catch(() => {});
  await g.page.evaluate(() => { const m = document.getElementById('ai-modal'); if (m) m.remove(); });
  await g.page.locator('#overlay ' + sel).click();
};

test('viaggio: da Nerea si torna su Vesper con la base, e dalla navetta di Vesper si riparte', async () => {
  const g = await apri();
  await vesper(g, BASE);
  const prima = (await g.V((V) => V.journey({ reach: 0 })), await vicinoNavetta(g));
  assert.equal(prima.here, false, 'prima di Nerea la navetta non offre il viaggio');
  assert.notEqual(prima.act, 'ship');
  // the Mother falls: on to Nerea, the way the game does it
  await g.V((V) => { V.journey({ zone: 4 }); V.end(); });
  await clic(g, '[data-mode=resume]');
  const nerea = await vicinoNavetta(g);
  assert.equal(nerea.zi, 6, 'si arriva su Nerea');
  assert.equal(nerea.reach, 1);
  assert.ok(nerea.done.includes(4), 'il Cratere conta come missione compiuta');
  assert.equal(nerea.act, 'ship', 'vicino alla navetta di Nerea: «Navetta: viaggio»');
  await g.V((V) => V.act());
  const txt = await g.page.locator('#overlay').innerText();
  assert.match(txt, /VIAGGIO/); assert.match(txt, /VESPER/); assert.match(txt, /NEREA · SEI QUI/);
  await clic(g, '[data-travel="0"]');
  const torna = await g.V((V) => Object.assign(V.journey(), { built: V.built().map((b) => b.t) }));
  assert.equal(torna.zi, 5, 'di nuovo sul pianeta aperto');
  assert.equal(torna.state, 'play');
  assert.deepEqual(torna.built, ['solar', 'gen'], 'la base è ancora lì');
  const qui = await vicinoNavetta(g);
  assert.equal(qui.act, 'ship', 'anche la navetta di Vesper porta in viaggio');
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});

test('viaggio: finito Ialina il salvataggio torna su Vesper con la base; da capo chiede conferma; Scegli il mondo la tiene', async () => {
  const g = await apri();
  await vesper(g, BASE);
  await g.V((V) => { V.journey({ zone: 18 }); V.end(); });
  const fine = await g.page.locator('#overlay').innerText();
  assert.match(fine, /ADDIO, IALINA/); assert.match(fine, /TORNA SU VESPER/);
  const sv = await g.page.evaluate(() => Object.entries(localStorage).map(([k, v]) => { try { return JSON.parse(v); } catch { return null; } }).find((o) => o && o.ow));
  assert.equal(sv.z, 5, 'il salvataggio resta, sul pianeta aperto');
  assert.equal(sv.ow.base.length, 2);
  // a new adventure asks first, and "no" keeps everything
  await clic(g, '[data-mode=new]');
  assert.match(await g.page.locator('#overlay').innerText(), /DA CAPO\?/);
  await clic(g, '[data-keep]');
  assert.match(await g.page.locator('#overlay').innerText(), /TORNA SU VESPER/);
  await clic(g, '[data-mode=resume]');
  const r = await g.V((V) => Object.assign(V.journey(), { built: V.built().length }));
  assert.equal(r.zi, 5); assert.equal(r.built, 2, 'la base è tornata'); assert.equal(r.reach, 6, 'tutti e sette i pianeti raggiunti');
  // the world picker starts a new run of points but keeps the journey
  await g.page.reload();
  await clic(g, '[data-worlds]');
  await clic(g, '[data-zone="6"]');
  const p = await g.V((V) => V.journey());
  assert.equal(p.zi, 6); assert.equal(p.base, 2, 'Scegli il mondo non cancella la base'); assert.equal(p.reach, 6);
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});
