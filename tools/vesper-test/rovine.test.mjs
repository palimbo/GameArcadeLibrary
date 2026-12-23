// The trials of the sanctuary in the Ancient Ruins: three inscriptions to decipher, four braziers in order, the portal.
import { test, after } from 'node:test';
import assert from 'node:assert/strict';
import { apri, chiudiBrowser } from './aiuto.mjs';

after(chiudiBrowser);

test('rovine: iscrizioni, bracieri in ordine e portale aprono la via al nucleo di rotta', async () => {
  const g = await apri();
  const r = await g.V((V) => {
    V.go(3); V.openDoor(); V.toStep('runes'); V.give({ hp: 9999 });
    const R = V.ruins(), out = {};
    // a rune is deciphered only while the astronaut stays near it
    const r0 = R.runes[0];
    V.place(r0.x + 2.2, r0.z, -Math.PI / 2); V.nuke(); V.act(); V.sim(1);
    V.place(r0.x + 8, r0.z, 0); V.sim(0.2); out.away = V.ruins().runes[0];
    // (the swarm of the side rooms is cleared while ORA reads: otherwise it can push the astronaut out of reach)
    for (const q of R.runes) { V.place(q.x + (q.x > 0 ? -2.2 : 2.2), q.z, 0); V.nuke(); V.give({ hp: 9999 }); V.sim(0.1); V.act(); for (let k = 0; k < 6; k++) { V.nuke(); V.sim(0.5); } }
    out.read = V.ruins().runes.map((q) => q.read); out.step1 = V.ruins().step;
    // the braziers: a wrong one puts them all out and wakes the swarm
    V.nuke(); V.fire(0); V.fire(2); out.wrong = { n: V.ruins().firesN, miss: V.ruins().fireMiss, en: V.enemies().length };
    V.nuke(); for (const k of [0, 1, 2, 3]) V.fire(k); V.sim(0.2); out.step2 = V.ruins().step;
    // the pads turn the rings: the portal opens only with the three symbols of the third inscription
    const rings = V.ruins().rings, step = (p) => { V.place(p.x, p.z + 3, Math.PI); V.sim(0.15); V.place(p.x, p.z, Math.PI); V.sim(0.15); V.place(p.x, p.z + 3, Math.PI); V.sim(0.15); };
    step(rings[0]); out.oneTurn = V.ruins().rings[0].top;
    step(rings[0]); step(rings[1]); step(rings[1]); out.notYet = V.ruins().portal.open;
    step(rings[2]); out.open = V.ruins().portal.open; out.step3 = V.ruins().step;
    return out;
  });
  assert.equal(r.away.read, false, 'allontanandosi la decifrazione non finisce');
  assert.equal(r.away.dec, 0, 'e ricomincia da capo');
  assert.deepEqual(r.read, [true, true, true], 'le tre iscrizioni decifrate');
  assert.equal(r.step1, 'fires');
  assert.equal(r.wrong.n, 0, 'il braciere sbagliato spegne tutto');
  assert.equal(r.wrong.miss, 1);
  assert.ok(r.wrong.en >= 2, 'e sveglia lo sciame');
  assert.equal(r.step2, 'portal', 'Sole, Onda, Luna, Occhio: il portale si sveglia');
  assert.equal(r.oneTurn, 1, 'una pedana gira il suo anello di un segno');
  assert.equal(r.notYet, false, 'con due anelli su tre il portale resta chiuso');
  assert.equal(r.open, true, 'con la Luna, l\'Occhio e il Sole si apre');
  assert.equal(r.step3, 'pick', 'e il nucleo di rotta si può prendere');
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});

test('rovine: bracieri e anelli si salvano, e i bracieri non si accendono prima del tempo', async () => {
  const g = await apri();
  const r = await g.V((V) => {
    V.go(3); V.openDoor(); V.toStep('kill');
    V.fire(0); const early = V.ruins().firesN;
    V.toStep('fires'); V.fire(0); V.fire(1);
    const saved = JSON.parse(localStorage.getItem('vesp-save') || 'null');
    return { early, fl: saved && saved.fl && { fi: saved.fl.fi, rg: saved.fl.rg } };
  });
  assert.equal(r.early, 0, 'prima di ripulire il santuario le braci sono fredde');
  assert.deepEqual(r.fl, { fi: 2, rg: [0, 0, 0] }, 'il salvataggio ricorda fuochi e anelli');
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});
