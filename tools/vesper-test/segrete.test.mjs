// The secret zones: after the boss of a planet the journey menu opens its secret zone, with two grottoes of guardians
// and the boss again, stronger; winning gives a trophy and goes home to Vesper (src/approdo-su-vesper/js/09-zone.js,
// the end of the file, and 45b-viaggio.js).
import { test, after } from 'node:test';
import assert from 'node:assert/strict';
import { apri, vesper, chiudiBrowser } from './aiuto.mjs';

after(chiudiBrowser);
const vicinoNavetta = (g) => g.V((V) => { const s = V.ship(); V.place(s[0] + 4.5, s[1]); return V.journey(); });
const clic = async (g, sel) => { await g.page.waitForTimeout(700); await g.page.evaluate(() => { const m = document.getElementById('ai-modal'); if (m) m.remove(); }); await g.page.locator('#overlay ' + sel).click(); };

test('zone segrete: una per pianeta, con le due grotte raggiungibili a piedi e il boss più forte', async () => {
  const g = await apri();
  const n = await g.V((V) => V.secret(0).n);
  assert.equal(n, 7, 'una zona segreta per pianeta');
  const base = await g.V((V) => { V.go(4); return V.secret(0); });
  for (let k = 0; k < n; k++) {
    const r = await g.V((V, k) => {
      const z = V.secret(k).z; V.journey({ zone: z }); V.sim(1);
      const d = V.zdata(), s = V.secret(k), sh = d.ship;
      // the grottoes and their treasure are on walkable ground, and so is the way from the landing to the arena
      const walk = d.rares.concat([s.reach]).map((q) => V.walk(q[0], q[1]));
      return { s, walk, enemies: V.enemies().length, ship: sh };
    }, k);
    assert.equal(r.s.zone, r.s.z, `zona segreta ${k}`);
    assert.deepEqual(r.s.steps.slice(0, 3), ['kill', 'kill', 'reach'], `zona ${k}: due grotte e poi l'arena`);
    assert.ok(r.walk.every((w) => w > 0.5), `zona ${k}: i segreti delle grotte si raggiungono (${r.walk.map((w) => w.toFixed(1))})`);
    assert.ok(r.s.ehp > base.ehp * 1.5 && r.s.edmg > base.edmg * 1.2, `zona ${k}: nemici più forti`);
    assert.ok(r.enemies > 0, `zona ${k}: i guardiani della prima grotta sono svegli`);
  }
  // back to a normal zone, the difficulty is the one chosen
  const dopo = await g.V((V) => { V.journey({ zone: 7 }); return V.secret(1); });
  assert.equal(dopo.ehp, base.ehp);
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});

test('zone segrete: si aprono dal viaggio dopo il boss, il boss più forte dà un trofeo e si torna su Vesper', async () => {
  const g = await apri();
  await vesper(g, [['solar', 3, 3]]);
  // the Mother falls: on to Nerea, the way the game does it, and the end screen speaks of the secret zone
  await g.V((V) => { V.journey({ zone: 4 }); V.end(); });
  assert.match(await g.page.locator('#overlay').innerText(), /NIDO PROFONDO/i);
  await clic(g, '[data-mode=resume]');
  const nerea = await vicinoNavetta(g);
  assert.equal(nerea.zi, 6);
  assert.equal(await g.V((V) => V.secret(0).open), true, 'battuta la Madre si apre il Nido Profondo');
  assert.equal(await g.V((V) => V.secret(1).open), false, 'quella di Nerea aspetta il Leviatano');
  await g.V((V) => V.act());
  const menu = await g.page.locator('#overlay').innerText();
  assert.match(menu, /ZONE SEGRETE/); assert.match(menu, /NIDO PROFONDO/); assert.doesNotMatch(menu, /ABISSO DELLE MAREE/);
  await clic(g, '[data-secret="0"]');
  const dentro = await g.V((V) => V.secret(0));
  assert.equal(dentro.zone, dentro.z, 'si arriva nel Nido Profondo');
  assert.equal(dentro.name, 'Nido Profondo');
  // the two grottoes, then the arena, then the boss
  await g.V((V) => { V.nuke(); V.sim(0.5); V.nuke(); V.sim(0.5); });
  assert.equal(await g.V((V) => V.secret(0).step), 2, 'due grotte ripulite');
  // from the ship of the secret zone one can always leave
  assert.equal((await vicinoNavetta(g)).here, true, 'dalla navetta della zona segreta si riparte');
  await g.V((V) => { V.toStep('boss'); V.sim(6); });
  const b = await g.V((V) => V.bs());
  assert.ok(b.coreMax > 520 * 1.5, 'la Madre Antica ha più salute: ' + b.coreMax);
  const bar = await g.V((V) => { V.end(); return document.getElementById('overlay').innerText; });
  assert.match(bar, /LA MADRE ANTICA È CADUTA/); assert.match(bar, /TORNA SU VESPER/); assert.match(bar, /1 su 7/);
  assert.ok((await g.V((V) => V.tro())).includes('eco0'), 'un trofeo nuovo per la bacheca');
  await clic(g, '[data-mode=resume]');
  const casa = await g.V((V) => Object.assign(V.journey(), { won: V.secret(0).won, built: V.built().length }));
  assert.equal(casa.zi, 5, 'di nuovo sul pianeta aperto');
  assert.equal(casa.built, 1, 'con la base');
  assert.equal(casa.won, true);
  // the journey menu says it is won
  await vicinoNavetta(g); await g.V((V) => V.act());
  assert.match(await g.page.locator('#overlay').innerText(), /già sconfitt/);
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});
