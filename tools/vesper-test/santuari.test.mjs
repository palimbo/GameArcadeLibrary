// The scattered shrines of the open planet: three on the plateau of the ruins, one short puzzle each,
// crystals, titanium or amber and a trophy when solved; they stay solved.
import { test, after } from 'node:test';
import assert from 'node:assert/strict';
import { apri, chiudiBrowser } from './aiuto.mjs';

after(chiudiBrowser);

test('santuari: tre sull\'altopiano delle rovine, su terreno libero', async () => {
  const g = await apri();
  const r = await g.V((V) => { V.go(5); V.ow([0]); return { s: V.shrines(), sites: V.rules().sites }; });
  assert.equal(r.s.length, 3, 'tre santuari');
  assert.deepEqual(r.s.map((s) => s.k), [0, 1, 2], 'tavola, braciere, anello');
  for (const s of r.s) {
    assert.equal(s.bio, 3, 'sull\'altopiano delle rovine');
    assert.ok(s.walk >= 6, 'su terreno calpestabile');
    for (const q of r.sites) assert.ok(Math.hypot(s.x - q.x, s.z - q.zz) > 20, 'lontano dalle missioni');
  }
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});

test('santuari: tavola, braciere e anello danno il loro dono e un trofeo, e restano risolti', async () => {
  const g = await apri();
  const r = await g.V((V) => {
    V.go(5); V.ow([0]); V.give({ hp: 9999 }); V.give2({ fe: 0, cu: 0, qz: 0, ic: 0, ti: 0, am: 0 });
    const S = V.shrines(), out = {}, cr0 = V.s.cur;
    // the tablet: ORA deciphers it while the astronaut stays near, and the swarm comes
    const t = S[0];
    V.place(t.x + Math.sin(t.yaw) * 2, t.z + Math.cos(t.yaw) * 2, t.yaw + Math.PI); V.nuke(); V.sim(0.1); V.act(); V.sim(0.2);
    out.swarm = V.enemies().length;
    V.place(t.x + Math.sin(t.yaw) * 9, t.z + Math.cos(t.yaw) * 9, 0); V.sim(1); out.away = V.shrines()[0].dec;
    V.place(t.x + Math.sin(t.yaw) * 2, t.z + Math.cos(t.yaw) * 2, t.yaw + Math.PI);
    for (let i = 0; i < 12 && !V.shrines()[0].done; i++) { V.nuke(); V.give({ hp: 9999 }); V.sim(1); }
    out.tab = V.shrines()[0].done;
    // the brazier: lit when the light is on the wrong stone, it wakes the swarm; on the right one it burns
    const b = S[1], stone = (j) => Math.PI / 4 + j * Math.PI / 2;
    V.place(b.x + Math.sin(b.yaw) * 1.8, b.z + Math.cos(b.yaw) * 1.8, b.yaw + Math.PI); V.nuke(); V.sim(0.1);
    V.shrineSet(1, { a: stone((b.g + 1) % 4) }); V.act(); out.wrong = { done: V.shrines()[1].done, en: V.enemies().length, cool: V.shrines()[1].cool > 0 };
    V.nuke(); V.shrineSet(1, { cool: 0, a: stone(b.g) }); V.act(); out.fire = V.shrines()[1].done;
    // the ring: one turn at each press of the pad, the veil opens on the symbol of the riddle
    const q = S[2];
    V.place(q.tab[0], q.tab[1], q.yaw + Math.PI); V.nuke(); V.sim(0.1); V.act(); out.read = V.shrines()[2].read;
    V.place(q.pad[0], q.pad[1], q.yaw + Math.PI); V.sim(0.1);
    const tops = []; for (let i = 0; i < 4 && !V.shrines()[2].done; i++) { V.act(); tops.push(V.shrines()[2].ring); }
    out.tops = tops; out.ring = V.shrines()[2].done; out.g = q.g;
    out.cr = V.s.cur - cr0; out.inv = V.inv(); out.tro = V.tro();
    // they stay solved
    V.ow([0]); out.after = V.shrines().map((s) => s.done);
    return out;
  });
  assert.ok(r.swarm >= 3, 'mentre ORA decifra arriva lo sciame');
  assert.ok(r.away > 0 && r.away < 0.5, 'lontano dalla tavola la decifrazione si ferma, ma non riparte da capo');
  assert.equal(r.tab, true, 'la tavola decifrata');
  assert.equal(r.wrong.done, false, 'la luce sul segno sbagliato non accende il braciere');
  assert.ok(r.wrong.en >= 2 && r.wrong.cool, 'sveglia lo sciame e il braciere si raffredda');
  assert.equal(r.fire, true, 'sul segno giusto il braciere si accende');
  assert.equal(r.read, true, 'l\'enigma si legge sulla tavola accanto');
  assert.equal(r.tops[r.tops.length - 1], r.g, 'il velo si apre col segno dell\'enigma in alto');
  assert.ok(r.tops.length >= 1 && r.tops.length <= 3, 'ogni giro sposta l\'anello di un segno');
  assert.equal(r.ring, true);
  assert.ok(r.cr >= 45 && r.cr < 60, 'quindici cristalli per santuario (più qualcuno raccolto lì intorno)');
  assert.equal(r.inv.ti, 5, 'titanio dalla tavola e dall\'anello');
  assert.equal(r.inv.am, 5, 'ambra dal braciere e dall\'anello');
  for (const id of ['shr0', 'shr1', 'shr2']) assert.ok(r.tro.includes(id), 'trofeo ' + id);
  assert.deepEqual(r.after, [true, true, true], 'tornando sul pianeta restano risolti');
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});
