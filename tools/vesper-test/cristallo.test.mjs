// Ialina, the planet of crystal: the beams of light and the prisms, the gates of light, the glass creatures that chip,
// the resonance of the crystals, the pure crystal, and the Colosso di Cristallo in the Cuore della Geode.
import { test, after } from 'node:test';
import assert from 'node:assert/strict';
import { apri, chiudiBrowser } from './aiuto.mjs';

after(chiudiBrowser);

test('porte di luce: chiuse all\'inizio, si aprono con la luce sull\'occhio e restano aperte nel salvataggio', async () => {
  const g = await apri();
  const r = await g.V((V) => {
    V.go(16); V.sim(1);
    const a = V.lux();
    V.sim(5); const b = V.lux().gates.map((q) => q.open);
    // the first puzzle: one prism, from north (0) to south-west (5)
    for (let i = 0; i < 5; i++) { V.turn(0); V.sim(0.3); }
    V.sim(2);
    return { start: a.gates.map((q) => q.open), b, dir: V.lux().prisms[0].dir, after: V.lux().gates.map((q) => q.open), hits: a.hits.map((h) => h[0]) };
  });
  assert.deepEqual(r.start, [false, false, false]);
  assert.deepEqual(r.b, [false, false, false], 'con i prismi come all\'inizio nessuna porta si apre');
  assert.equal(r.dir, 5);
  assert.deepEqual(r.after, [true, false, false], 'la luce sull\'occhio apre la prima porta');
  const sv = await g.page.evaluate(() => JSON.parse(localStorage.getItem('vesp-save')));
  assert.deepEqual(sv.fl.lx, [1, 0, 0], 'la porta aperta resta nel salvataggio');
  assert.equal(sv.fl.pd[0], 5, 'anche il prisma resta girato');
  const all = await g.V((V) => { V.luxSolve(1); V.sim(2); V.luxSolve(2); V.sim(2); return V.lux().gates.map((q) => q.open); });
  assert.deepEqual(all, [true, true, true], 'le soluzioni delle altre due porte funzionano');
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});

test('prismi: un colpo li gira di un ottavo, e anche con il tasto di azione', async () => {
  const g = await apri();
  await g.V((V) => { V.go(16); V.sim(0.5); const p = V.lux().prisms[0]; V.place(p.x - 2, p.z, Math.PI / 2); V.sim(0.1); });
  await g.page.waitForFunction(() => window.VESPER.s.act !== '', null, { timeout: 15000 }).catch(() => {});
  const r = await g.V((V) => {
    const label = V.s.act, p = V.lux().prisms[0], d0 = p.dir;
    V.act(); V.sim(0.3); const d1 = V.lux().prisms[0].dir;
    V.bolt(p.x - 4, 2.2 + 0.5, p.z, p.x, 1.35 + 0.5, p.z); V.sim(0.5); const d2 = V.lux().prisms[0].dir;
    return { label, d0, d1, d2 };
  });
  assert.match(r.label, /Gira il prisma/);
  assert.equal(r.d1, (r.d0 + 1) % 8, '@act lo gira');
  assert.equal(r.d2, (r.d0 + 2) % 8, 'un colpo lo gira');
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});

test('creature di vetro: ogni colpo stacca una scheggia, nel raggio di luce il vetro si spacca', async () => {
  const g = await apri();
  const r = await g.V((V) => {
    V.go(16); V.sim(0.3); V.place(0, 56, 0);
    V.spawn('gspider', 0, 30); V.sim(0.05);
    let e = V.enemies().find((q) => q.type === 'gspider'); const hp0 = e.hp, c0 = e.chips;
    return { hp0, c0 };
  });
  assert.equal(r.c0, 3, 'il ragno ha tre schegge');
  // the beam of the first light well runs along z = 44: a spider in it burns fast, and also loses its shards
  const b = await g.V((V) => {
    V.spawn('gspider', -2, 44); V.spawn('gmoth', 2, 49); V.sim(0.02);
    const inBeam = V.lux().hits.some((h) => h[0] === 'enemy');
    const sp = () => V.enemies().filter((q) => q.type === 'gspider').sort((p, q) => Math.abs(p.z - 44) - Math.abs(q.z - 44))[0];
    const hp0 = sp().hp; V.sim(0.2); const e = sp();
    return { moth: V.enemies().some((q) => q.type === 'gmoth'), inBeam, hp0, hp1: e ? e.hp : 0 };
  });
  assert.equal(b.moth, true);
  assert.ok(b.inBeam, 'il ragno ferma il raggio');
  assert.ok(b.hp0 - b.hp1 >= 8, 'nel raggio il vetro si spacca: ' + b.hp0 + ' → ' + b.hp1);
  // a shot: one shard less, and little damage
  const c = await g.V((V) => {
    V.place(0, 20, 0); V.sim(0.1); V.spawn('gmoth', 0, 26); V.sim(0.02);
    const m = () => V.enemies().find((q) => q.type === 'gmoth' && q.z > 22);
    const e = m(); const hp0 = e.hp, c0 = e.chips;
    V.bolt(e.x, e.y + 1.2, e.z - 3, e.x, e.y + 0.3, e.z); V.sim(0.1); const f = m();
    return { hp0, c0, hp1: f.hp, c1: f.chips };
  });
  assert.equal(c.c0, 1);
  assert.equal(c.c1, 0, 'il colpo stacca la scheggia');
  assert.ok(c.hp0 - c.hp1 <= 10, 'e fa poco danno: ' + (c.hp0 - c.hp1));
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});

test('risonanza: i cristalli cantano, poi le schegge escono dal terreno', async () => {
  const g = await apri();
  const r = await g.V((V) => {
    V.go(16); V.sim(0.3); V.place(0, 20, 0);
    V.res('calm', 0.01); V.sim(0.1); const warn = V.lux().res;
    V.sim(4); const burst = V.lux().res, spikes = V.lux().spikes;
    V.sim(12); const calm = V.lux().res;
    return { warn, burst, spikes, calm };
  });
  assert.equal(r.warn, 'warn');
  assert.equal(r.burst, 'burst');
  assert.ok(r.spikes > 0, 'schegge dal terreno: ' + r.spikes);
  assert.equal(r.calm, 'calm');
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});

test('foresta: dopo l\'ultima porta si scende nelle caverne', async () => {
  const g = await apri();
  const r = await g.V((V) => {
    V.go(16); V.sim(0.3); for (let k = 0; k < 3; k++) V.luxSolve(k); V.sim(2.5); V.toStep('reach'); V.sim(0.3);
    const obj = V.s.obj.label, before = { state: V.s.state, step: V.s.step, x: V.s.x, z: V.s.z }; V.place(0, -57, Math.PI); V.sim(0.5);
    return { obj, before, zone: V.s.zone, state: V.s.state };
  });
  assert.match(r.obj, /caverne/, JSON.stringify(r.before));
  assert.ok(r.state !== 'play' || r.zone === 17, 'la foresta è finita: ' + r.state + ' ' + r.zone);
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});

test('caverne: il punto aperto nel soffitto, la luce del cielo apre due porte una dopo l\'altra, il pilastro la ferma', async () => {
  const g = await apri();
  const r = await g.V((V) => {
    V.go(17); V.sim(1);
    const l = V.lux();
    const out = { hole: V.ceil(0, 24), roof: V.ceil(0, 50), wells: l.segs > 0, gates: l.gates.length, open0: l.gates.map((q) => q.open) };
    V.luxSolve(0); V.sim(2.5); out.open1 = V.lux().gates.map((q) => q.open);
    // past the first gate the same beam goes on: straight south it stops on the crystal pillar
    V.luxSet(3, 4); V.sim(0.3); out.pillar = V.lux().hits[0];
    V.luxSolve(1); V.sim(2.5); out.open2 = V.lux().gates.map((q) => q.open);
    return out;
  });
  assert.ok(r.hole > 100, 'sopra la lente non c\'è soffitto: ' + r.hole);
  assert.ok(r.roof < 30, 'altrove sì: ' + r.roof);
  assert.ok(r.wells, 'la luce del cielo fa il raggio');
  assert.equal(r.gates, 2);
  assert.deepEqual(r.open0, [false, false]);
  assert.deepEqual(r.open1, [true, false], 'la prima porta');
  assert.equal(r.pillar[0], 'wall'); assert.ok(Math.abs(r.pillar[2] - -8) < 3, 'il pilastro ferma il raggio: ' + r.pillar);
  assert.deepEqual(r.open2, [true, true], 'poi la seconda, con lo stesso raggio');
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});

test('cristallo puro: si prende in fondo alle caverne, e si passa alla geode', async () => {
  const g = await apri();
  await g.V((V) => { V.go(17); V.sim(0.3); V.luxSolve(0); V.sim(2.5); V.luxSolve(1); V.sim(2.5); V.toStep('heart'); V.place(0, -45, Math.PI); V.sim(0.1); });
  await g.page.waitForFunction(() => window.VESPER.s.act !== '', null, { timeout: 15000 }).catch(() => {});
  const r = await g.V((V) => { const label = V.s.act; V.act(); V.sim(1); return { label, heart: V.lux().heart, state: V.s.state }; });
  assert.match(r.label, /Prendi il cristallo puro/);
  assert.equal(r.heart, false);
  assert.notEqual(r.state, 'play', 'la zona è finita');
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});

test('Colosso di Cristallo: la luce lo mette in ginocchio e spacca le piastre, il cuore solo scoperto, poi la fine', async () => {
  const g = await apri();
  const a = await g.V((V) => { V.go(18); V.place(0, 14, Math.PI); V.sim(7); return V.co(); });
  assert.equal(a.on, true, 'si alza quando entri nella geode');
  assert.equal(a.phase, 1);
  assert.equal(a.st, 'walk');
  // the light of the well, straight south through the prisms at (0, 10) and (0, -10): it stands in it
  const lit = await g.V((V) => { V.luxSet(0, 4); V.luxSet(3, 4); V.coSet({ x: 0, z: -3, cd: 99 }); V.place(0, 16, Math.PI); V.sim(2.5); const c = V.co(); V.hitCo(4, 100); return { st: c.st, plates: c.plates.filter((q) => q > 0).length, heart: V.co().heart }; });
  assert.equal(lit.st, 'stun', 'sovraccarico di luce');
  assert.equal(lit.plates, 2, 'due piastre in pezzi');
  assert.equal(lit.heart, 480, 'con la corazza il cuore non si colpisce');
  const p2 = await g.V((V) => { V.sim(5); V.coSet({ x: 0, z: -3, cd: 99, st: 'walk' }); V.sim(2.5); V.sim(2.5); return V.co(); });
  assert.equal(p2.phase, 2, 'senza piastre: la seconda fase');
  const closed = await g.V((V) => { V.luxSet(0, 0); V.coSet({ st: 'walk', cd: 99, open: 0 }); V.sim(0.1); V.hitCo(4, 100); return V.co().heart; });
  assert.equal(closed, 480, 'a cuore chiuso non si colpisce');
  const p3 = await g.V((V) => { V.coSet({ st: 'slamT', t: 0 }); V.sim(0.3); const open = V.co().open; V.hitCo(4, 300); V.sim(0.5); return { open, phase: V.co().phase }; });
  assert.ok(p3.open > 0, 'quando alza i pugni il cuore è scoperto');
  assert.equal(p3.phase, 3);
  await g.page.evaluate(() => { window.__imp = []; window.addEventListener('sala:impresa', (e) => window.__imp.push(e.detail)); });
  const end = await g.V((V) => { V.sim(2.5); V.coSet({ st: 'stun', t: 0 }); V.sim(0.1); V.hitCo(4, 9999); V.sim(6); return V.co().dead; });
  assert.equal(end, true);
  assert.ok(await g.page.evaluate(() => window.__imp.includes('colosso')), 'impresa "colosso"');
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});

test('Colosso di Cristallo: nella furia attacca e ferisce, senza errori', async () => {
  const g = await apri();
  const r = await g.V((V) => {
    V.go(18); V.place(0, 14, Math.PI); V.sim(7);
    for (let j = 0; j < 4; j++) V.hitCo(j, 1000); V.sim(3); V.coSet({ heart: V.co().heart * 0.4, open: 1 }); V.hitCo(4, 1); V.sim(3); const ph = V.co().phase; V.place(0, 2, Math.PI); const hp0 = V.s.hp;
    const sts = new Set(); for (let i = 0; i < 60; i++) { V.sim(0.25); sts.add(V.co().st); }
    return { ph, hurt: hp0 - V.s.hp, sts: [...sts] };
  });
  assert.equal(r.ph, 3, 'la furia');
  assert.ok(r.hurt > 0, 'lo ha colpito: ' + r.hurt);
  assert.ok(r.sts.includes('slamT') || r.sts.includes('throwT'), 'attacca: ' + r.sts);
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});
