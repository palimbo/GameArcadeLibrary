// Sounds and music: footsteps that change with the ground, a voice for every creature, a theme for every
// zone (with drums when a fight starts), sounds placed left or right, and the Music / Sounds buttons.
import { test, after } from 'node:test';
import assert from 'node:assert/strict';
import { apri, chiudiBrowser } from './aiuto.mjs';

after(chiudiBrowser);

test('suono: i passi cambiano col terreno', async (t) => {
  const g = await apri(); t.after(() => g.chiudi().catch(() => {})); // closed even when the test fails, so the next one has the machine free
  const r = await g.V((V) => {
    const out = {};
    for (const z of [0, 1, 2, 3, 4, 8, 12]) { V.go(z); out[z] = V.audio().step; }
    V.go(5); V.ow([0, 1]);
    out.bio = [[0, 0], [-112, 38], [18, -124], [110, 72], [112, -98]].map(([x, z]) => V.stepAt(x, z));
    // Nerea: in the sea the steps splash; Limora: in the swamp they squelch
    V.go(6); const a = V.audio(); out.nerea = a.step;
    return out;
  });
  assert.equal(r[0], 'cristallo'); assert.equal(r[1], 'muschio'); assert.equal(r[2], 'ghiaccio'); assert.equal(r[3], 'pietra');
  assert.equal(r[4], 'ghiaia'); assert.equal(r[8], 'ferro'); assert.equal(r[12], 'erba');
  assert.deepEqual(r.bio, ['sabbia', 'muschio', 'ghiaccio', 'pietra', 'ghiaia'], 'il pianeta aperto: il terreno del bioma');
  assert.ok(['sabbia', 'acqua'].includes(r.nerea), 'Nerea: sabbia o acqua');
  // a step in the water and one in the mud, then the landing
  const w = await g.V((V) => {
    V.go(6); const p = V.s; const out = [];
    for (let i = 0; i < 400 && out.length < 2; i++) { const x = (Math.random() - 0.5) * 120, z = (Math.random() - 0.5) * 120; const k = V.stepAt(x, z); if (!out.includes(k)) out.push(k); }
    V.go(10); for (let i = 0; i < 400 && out.length < 4; i++) { const x = (Math.random() - 0.5) * 120, z = (Math.random() - 0.5) * 120; const k = V.stepAt(x, z); if (!out.includes(k)) out.push(k); }
    return out;
  });
  assert.ok(w.includes('acqua'), 'nel mare di Nerea i passi sono nell\'acqua: ' + w);
  assert.ok(w.includes('fango'), 'nella palude di Limora i passi sono nel fango: ' + w);
  // walking plays the steps of the ground
  await g.V((V) => { V.go(1); });
  await g.page.keyboard.down('w'); await g.V((V) => V.sim(1.5)); await g.page.keyboard.up('w');
  assert.equal((await g.V((V) => V.audio())).last, 'muschio', 'camminando nella giungla');
  assert.deepEqual(g.errori, []);
});

test('suono: ogni creatura ha la sua voce, e i suoni vengono da destra o da sinistra', async (t) => {
  const g = await apri(); t.after(() => g.chiudi().catch(() => {})); // closed even when the test fails, so the next one has the machine free
  const r = await g.V((V) => { V.go(0); V.sim(0.2); const a = V.audio(); return { voices: a.voices, types: a.types }; });
  for (const t of r.types) assert.ok(r.voices.includes(t), 'la voce di ' + t);
  assert.ok(r.voices.includes('grazer') && r.voices.includes('lantern'), 'anche gli animali del pianeta aperto');
  // a point on the right of the screen is heard on the right
  const p = await g.V((V) => {
    V.go(0); V.sim(0.3); const s = V.s;
    const out = [];
    for (const [dx, dz] of [[6, 0], [-6, 0], [0, 6], [0, -6]]) { const q = V.proj(s.x + dx, s.py + 1, s.z + dz); if (q) out.push({ sx: q[0], pan: V.pan(s.x + dx, s.z + dz) }); }
    return { out, mid: innerWidth / 2 };
  });
  const side = p.out.filter((q) => Math.abs(q.sx - p.mid) > 60);
  assert.ok(side.length >= 1, 'un punto di lato sullo schermo');
  for (const q of side) assert.equal(Math.sign(q.pan), Math.sign(q.sx - p.mid), 'destra sullo schermo, destra nelle orecchie');
  // creatures call, warn and cry without errors
  await g.V((V) => { V.give({ hp: 9999 }); const s = V.s; for (const t of ['swarm', 'crab', 'toad', 'ray', 'beetle']) V.spawn(t, s.x + 4, s.z + 4); V.sim(6); V.nuke(); V.sim(1); });
  assert.deepEqual(g.errori, []);
});

test('suono: un tema per ogni zona, e la battaglia porta i tamburi', async (t) => {
  const g = await apri(); t.after(() => g.chiudi().catch(() => {})); // closed even when the test fails, so the next one has the machine free
  const themes = await g.V((V) => { const out = []; for (let z = 0; z < 14; z++) if (z !== 5) out.push(V.themeOf(z)); return out; });
  assert.ok(themes.every(Boolean), 'ogni zona ha un tema: ' + themes);
  assert.equal(new Set(themes).size, themes.length, 'tutti diversi');
  await g.V((V) => { V.go(2); });
  await g.page.waitForFunction(() => window.VESPER.audio().theme === 'z2', null, { timeout: 20000 });
  const n0 = (await g.V((V) => V.audio())).notes;
  // the music goes on (on a slow machine a frame can take more than a second, so wait for the next notes)
  await g.page.waitForFunction((n0) => window.VESPER.audio().notes > n0 + 4, n0, { timeout: 20000 });
  const a = await g.V((V) => V.audio());
  assert.equal(a.fight, 0, 'nessuna battaglia');
  await g.V((V) => { V.give({ hp: 9999 }); const s = V.s; V.spawn('swarm', s.x + 5, s.z + 5); V.sim(0.1); });
  await g.page.waitForFunction(() => window.VESPER.audio().fight === 1, null, { timeout: 10000 });
  // the open planet: the theme follows the biome
  await g.V((V) => { V.nuke(); V.go(5); V.ow([0, 1]); V.stepAt(-112, 38); });
  await g.page.waitForFunction(() => window.VESPER.audio().theme === 'z1', null, { timeout: 25000 });
  assert.deepEqual(g.errori, []);
});

test('suono: i pulsanti Musica e Suoni spengono e si ricordano', async (t) => {
  const g = await apri(); t.after(() => g.chiudi().catch(() => {})); // closed even when the test fails, so the next one has the machine free
  await g.V((V) => { V.go(0); });
  await g.page.waitForFunction(() => window.VESPER.audio().theme === 'z0', null, { timeout: 20000 });
  await g.page.keyboard.press('p');
  await g.page.locator('[data-music]').click();
  await g.page.locator('[data-sfx]').click();
  const a = await g.V((V) => V.audio());
  assert.equal(a.music, false); assert.equal(a.sfx, false);
  assert.match(await g.page.locator('[data-music]').innerText(), /NO/);
  assert.equal(await g.page.evaluate(() => localStorage.getItem('vesp-musica')), '0');
  assert.equal(await g.page.evaluate(() => localStorage.getItem('vesp-suoni')), '0');
  await g.page.waitForFunction(() => window.VESPER.audio().theme === '' && window.VESPER.audio().vol < 0.02, null, { timeout: 6000 });
  await g.page.locator('[data-music]').click();
  await g.page.locator('[data-sfx]').click();
  assert.equal((await g.V((V) => V.audio())).music, true);
  assert.deepEqual(g.errori, []);
});
