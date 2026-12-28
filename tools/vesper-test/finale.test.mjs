// The end of the journey: Astrea, the lighthouse of the keepers. It opens from the journey menu after the bosses of
// the seven planets; on the plain the seven lenses call the echoes of their worlds, on the top of the lighthouse the
// Heart of the Lighthouse fights in three phases; the end brings the four of the lifeboat home to the base
// (src/approdo-su-vesper/js/30d-faro.js, the zones at the end of 09-zone.js).
import { test, after } from 'node:test';
import assert from 'node:assert/strict';
import { apri, vesper, chiudiBrowser } from './aiuto.mjs';

after(chiudiBrowser);
const vicinoNavetta = (g) => g.V((V) => { const s = V.ship(); V.place(s[0] + 4.5, s[1]); return V.journey(); });
const clic = async (g, sel) => { await g.page.waitForTimeout(700); await g.page.evaluate(() => { const m = document.getElementById('ai-modal'); if (m) m.remove(); }); await g.page.locator('#overlay ' + sel).click(); };

test('Astrea: si apre dal viaggio dopo i sette boss, e le lenti chiamano le eco dei loro mondi', async () => {
  const g = await apri();
  await vesper(g, [['solar', 3, 3]]);
  await g.V((V) => { V.journey({ reach: 6 }); for (let k = 0; k < 6; k++) V.tro('boss' + k); });
  await vicinoNavetta(g); await g.V((V) => V.act());
  assert.doesNotMatch(await g.page.locator('#overlay').innerText(), /ASTREA/, 'con sei boss la rotta è ancora chiusa');
  await clic(g, '[data-close]');
  assert.equal(await g.V((V) => { V.tro('boss6'); return V.ast().open; }), true, 'il settimo boss apre la rotta');
  assert.match(await g.V((V) => V.diary().next.map((q) => q.txt).join(' ')), /Astrea/, 'il diario lo dice');
  await vicinoNavetta(g); await g.V((V) => V.act());
  assert.match(await g.page.locator('#overlay').innerText(), /LA ROTTA DELLE STELLE/);
  await clic(g, '[data-astrea]');
  const a = await g.V((V) => V.ast());
  assert.equal(a.zone, a.z[0], 'si arriva sulla Piana delle Lenti');
  assert.deepEqual(a.steps, ['reach', 'kill', 'lenses', 'reach']);
  assert.equal(a.lenses.length, 7);
  // everything that matters is on walkable ground: the lenses, the lifeboat, the door of the lighthouse
  const walk = await g.V((V) => V.ast().lenses.map((q) => V.walk(q.x + 2.5, q.z)).concat([V.walk(-31, 44), V.walk(0, 10), V.walk(0, 22)]));
  assert.ok(walk.every((w) => w > 0.5), 'raggiungibili: ' + walk.map((w) => w.toFixed(1)));
  // the lifeboat, the echoes around it, then the lenses
  await g.V((V) => { V.give({ inv: 999 }); V.place(-31, 44, 0); V.sim(0.5); V.nuke(); V.sim(0.6); V.nuke(); V.sim(0.6); });
  assert.equal(await g.V((V) => V.ast().step), 2, 'scialuppa raggiunta e ripulita');
  const types = [['swarm', 'spit'], ['crab', 'jelly'], ['spark', 'beetle'], ['toad', 'plant'], ['ray', 'puffer'], ['scorp', 'worm'], ['gspider', 'gmoth']];
  for (let k = 0; k < 7; k++) {
    const r = await g.V((V, k) => {
      const L = V.ast().lenses[k]; V.place(L.x + 2.2, L.z, 0); V.sim(0.1);
      const act = V.journey().act; V.act(); V.sim(0.6);
      const foes = V.enemies().filter((e) => e.group === 'L' + k).map((e) => e.type);
      V.sim(11); V.nuke(); V.sim(0.8);
      return { act, foes, on: V.ast().lenses[k].on, obj: V.ast().obj };
    }, k);
    assert.equal(r.act, 'alens', `lente ${k}: si accende con AZIONE`);
    assert.ok(r.foes.length && r.foes.every((t) => types[k].includes(t)), `lente ${k}: le eco del suo mondo (${r.foes})`);
    assert.equal(r.on, true, `lente ${k} accesa`);
  }
  const fine = await g.V((V) => { V.place(0, 11, Math.PI); V.sim(0.5); return V.s.state; });
  assert.equal(fine, 'tally', 'con le sette lenti si entra nel faro');
  // the tally comes after the closing words: on a slow machine it can take a few seconds
  await g.page.waitForFunction(() => /ASTREA · ZONA 1 COMPLETATA/.test(document.querySelector('#overlay').innerText), null, { timeout: 15000 }).catch(() => {});
  assert.match(await g.page.locator('#overlay').innerText(), /ASTREA · ZONA 1 COMPLETATA/);
  await clic(g, '[data-next]');
  const cima = await g.V((V) => V.ast());
  assert.equal(cima.zone, cima.z[1], 'poi la Cima del Faro');
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});

test('Astrea: il Cuore del Faro, il raggio e i pilastri, le tre fasi e il ritorno a casa con la scialuppa', async () => {
  const g = await apri();
  await vesper(g, [['solar', 3, 3]]);
  await g.V((V) => { V.journey({ reach: 6 }); for (let k = 0; k < 7; k++) V.tro('boss' + k); V.journey({ zone: V.ast().z[1] }); V.calm(); V.place(0, 18, Math.PI); V.sim(8); });
  const b = await g.V((V) => V.fa());
  assert.equal(b.on, true, 'il Cuore si sveglia quando entri sulla terrazza');
  assert.equal(b.phase, 1);
  assert.equal(b.lens.length, 7);
  // the beam burns in the open, and stops at a pillar
  const raggio = await g.V((V) => {
    V.faSet({ bw: 1, bk: 0, spin: 0 }); V.place(0, 10, Math.PI); V.give({ hp: 100, inv: 0 }); V.sim(0.1); const open = V.s.hp;
    const a = (0.5 / 7) * Math.PI * 2; V.faSet({ bk: a }); V.place(Math.sin(a) * 19, Math.cos(a) * 19, 0); V.give({ hp: 100, inv: 0 }); V.sim(0.1); const hidden = V.s.hp;
    return { open, hidden, len: V.beamLen(a), free: V.beamLen(a + 0.2) };
  });
  assert.ok(raggio.open < 100, 'il raggio fa male allo scoperto: ' + raggio.open);
  assert.equal(raggio.hidden, 100, 'dietro un pilastro si è al riparo');
  assert.ok(raggio.len < 15 && raggio.free > 24, `il raggio si ferma al pilastro (${raggio.len.toFixed(1)}, libero ${raggio.free.toFixed(1)})`);
  // the lenses: four broken is phase 2, seven is phase 3
  const fasi = await g.V((V) => {
    V.faSet({ spin: 1 }); V.give({ inv: 999 });
    const o = [];
    for (let k = 0; k < 7; k++) { V.hitFa(k, 1e4); V.sim(0.05); o.push(V.fa().phase); }
    V.sim(2.5); return { o, f: V.fa() };
  });
  assert.deepEqual(fasi.o, [1, 1, 1, 2, 2, 2, 3]);
  assert.equal(fasi.f.beams, 3, 'nell\'ultima fase i raggi sono tre');
  // the Heart is closed until it sinks tired
  const cuore = await g.V((V) => {
    const h0 = V.fa().heart; V.hitFa(7, 100); const h1 = V.fa().heart;
    V.sim(9); const f = V.fa(); V.hitFa(7, 100);
    return { h0, h1, st: f.st, open: f.open, y: f.y, h2: V.fa().heart };
  });
  assert.equal(cuore.h1, cuore.h0, 'chiuso, il cuore non prende colpi');
  assert.equal(cuore.st, 'tired', 'i raggi si spengono e il Cuore scende');
  assert.ok(cuore.open > 0 && cuore.h2 < cuore.h0, 'stanco, il cuore è scoperto');
  // down it goes: the ship takes off, and the end of the journey brings everyone home
  await g.V((V) => { V.hitFa(7, 1e5); V.sim(5); V.sim(2.5); V.skip(); V.sim(1.5); });
  const txt = await g.page.locator('#overlay').innerText();
  assert.match(txt, /TUTTI A CASA/); assert.match(txt, /Dario Conti/); assert.match(txt, /TORNA SU VESPER/);
  const dopo = await g.V((V) => ({ won: V.ast().won, tro: V.tro() }));
  assert.equal(dopo.won, true);
  assert.equal(dopo.tro[0], 'faro', 'la lente del faro, prima nella bacheca');
  await clic(g, '[data-mode=resume]');
  const casa = await g.V((V) => { V.sim(1); return Object.assign(V.journey(), { crew: V.crew(), built: V.built().length }); });
  assert.equal(casa.zi, 5, 'di nuovo su Vesper');
  assert.equal(casa.built, 1, 'con la base');
  for (const id of ['dario', 'livia', 'irene', 'nico']) assert.equal(casa.crew[id].mode, 'home', id + ' vive alla base');
  assert.match(await g.V((V) => V.crewTalk('nico')), /Nico/);
  // Astrea stays in the journey menu
  await vicinoNavetta(g); await g.V((V) => V.act());
  assert.match(await g.page.locator('#overlay').innerText(), /già a casa/);
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});
