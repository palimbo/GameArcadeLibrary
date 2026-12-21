// The take-off: when the last boss of a planet falls, the repaired ship lifts off in 3D before the farewell card.
import { test, after } from 'node:test';
import assert from 'node:assert/strict';
import { apri, chiudiBrowser } from './aiuto.mjs';

after(chiudiBrowser);

test('decollo da Vesper: la navetta si alza, punta il cielo e poi arriva il saluto', async () => {
  const g = await apri();
  const r = await g.V((V) => {
    const crash = (V.go(0), V.lift().ship);
    V.go(4); V.boss(4); V.sim(0.5);
    const before = V.lift();
    V.bset({ st: 'die', dead: true, dt: 0 });
    let on = null; for (let i = 0; i < 80 && !on; i++) { V.sim(0.1); if (V.lift().on) on = V.lift(); }
    V.sim(1); const cut = V.lift();
    V.sim(4); const up = V.lift();
    V.sim(3); const away = V.lift();
    V.sim(3);
    return { crash, before, on, cut, up, away, state: V.s.state };
  });
  assert.equal(r.crash, false, 'la navetta schiantata della prima zona non vola');
  assert.ok(r.before.ship && !r.before.on, 'nel Cratere la navetta è pronta, ferma');
  assert.ok(r.on, 'dopo la Madre parte la scena del decollo');
  assert.equal(r.cut.astro, false, "l'astronauta è a bordo");
  assert.ok(r.up.y > r.up.gy + 4, 'la navetta si è alzata: ' + (r.up.y - r.up.gy).toFixed(1));
  assert.ok(r.away.pitch > 0.5 && r.away.y > r.up.y + 10, 'poi punta il muso in alto e sale');
  assert.equal(r.state, 'end', 'alla fine il riquadro «Addio, Vesper»');
  assert.match(await g.page.locator('#overlay').innerText(), /ADDIO, VESPER/);
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});

test('decollo: un tasto lo salta, e vale per gli altri pianeti (Nerea)', async () => {
  const g = await apri();
  await g.V((V) => { V.go(7); V.lev(3); V.lset({ dead: true, st: 'die', dt: 0 }); for (let i = 0; i < 80 && !V.lift().on; i++) V.sim(0.1); V.sim(2); });
  assert.ok((await g.V((V) => V.lift())).on, 'su Nerea la navetta decolla dopo il leviatano');
  await g.page.keyboard.press('x');
  const r = await g.V((V) => { const t = V.lift().t; V.sim(1.2); return { t, state: V.s.state }; });
  assert.ok(r.t > 8, 'saltata fino al bagliore: ' + r.t);
  assert.equal(r.state, 'end');
  assert.match(await g.page.locator('#overlay').innerText(), /ADDIO, NEREA/);
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});
