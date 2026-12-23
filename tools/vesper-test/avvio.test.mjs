// The game starts, and every zone loads and runs a few seconds without errors.
import { test, after } from 'node:test';
import assert from 'node:assert/strict';
import { apri, chiudiBrowser } from './aiuto.mjs';

after(chiudiBrowser);

test('la pagina si apre e la partita comincia senza errori', async () => {
  const g = await apri();
  const s = await g.V((V) => { V.sim(1); return V.s; });
  assert.equal(s.state, 'play');
  assert.equal(s.zone, 0);
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});

test('ogni zona si carica e gira senza errori', async () => {
  const g = await apri();
  const n = await g.V((V) => V.zones());
  assert.ok(n >= 18, 'zone: ' + n);
  for (let z = 0; z < n; z++) {
    const s = await g.V((V, z) => { V.go(z); V.sim(2); return V.s; }, z);
    assert.equal(s.zone, z);
    assert.ok(Number.isFinite(s.x) && Number.isFinite(s.py), `zona ${z}: posizione ${s.x}, ${s.py}`);
    assert.deepEqual(g.errori, [], `zona ${z}`);
  }
  await g.chiudi();
});
