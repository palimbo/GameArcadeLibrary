// The side missions: five on Vesper, opened by the main missions, and one buoy of the Pellicano on each other planet.
import { test, after } from 'node:test';
import assert from 'node:assert/strict';
import { apri, vesper, chiudiBrowser } from './aiuto.mjs';

after(chiudiBrowser);

// plays the side mission of this zone to the end, step by step, as a player would (going there, clearing the swarm,
// taking things, holding the place); gives back what happened at each step. With solo, it stops at a mission not in it
const GIOCA = (V, solo) => {
  const log = [];
  V.sqIntro(); V.sim(0.5);
  for (let n = 0; n < 40; n++) {
    const s = V.sq(); if (!s.cur || (solo && !solo.includes(s.cur))) break;
    const st = s.st; if (!st) { V.sqIntro(); V.sim(0.3); continue; }
    const id = s.cur, step = st.s, at = V.sqAt(id, step);
    log.push(s.label);
    if (Array.isArray(at[0])) { for (const p of at) { V.place(p[0] + 4, p[1], 0); V.sim(0.3); V.nuke(); V.sim(0.2); V.place(p[0], p[1], 0); V.sim(0.3); } continue; }
    V.place(at[0] + 3, at[1], 0); V.give({ hp: 999 }); V.sim(0.5);
    const lab = V.actNow();
    // the swarm of the step: clear it
    for (let k = 0; k < 6; k++) { V.nuke(); V.sim(0.3); }
    V.place(at[0] + 1.2, at[1], 0); V.sim(0.2);
    if (/prima via|Accendi|Prendi|Apri|Riaccendi|Ripesca/.test(V.actNow())) { log.push('act: ' + V.actNow() + ' / ' + lab); V.act(); V.sim(0.2); }
    // hold the place
    for (let k = 0; k < 45 && V.sq().cur === id && V.sq().st && V.sq().st.s === step; k++) { V.give({ hp: 999 }); V.sim(1); V.nuke(); }
  }
  return { log, sq: V.sq() };
};

test('su Vesper la prima missione secondaria si apre dopo la Piana: sonda, sciame, memoria, mappa', async () => {
  const g = await apri();
  await vesper(g, []);
  const r = await g.V((V) => {
    V.ow([0]); V.day(0.3); V.give({ cur: 0 });
    const prima = V.sq();
    V.sim(8);
    const dopo = V.sq(), msg = V.msg();
    // the first step: go to the probe
    const p = V.sqAt('sonda', 0); V.place(p[0] + 20, p[1], 0); V.sim(0.3);
    const lontano = V.sq().st.s;
    V.place(p[0] + 5, p[1], 0); V.sim(0.3);
    const arrivato = V.sq().st.s;
    V.sim(0.3); const sciame = V.sqMine().length;
    V.place(p[0] + 1.2, p[1], 0); V.sim(0.1); const conSciame = V.sq().st.s;
    V.nuke(); V.sim(0.5); const libero = V.sq().st.s;
    V.place(p[0] + 1.2, p[1], 0); V.sim(0.1); const label = V.actNow(); V.act(); V.sim(0.1);
    const presa = V.sq();
    const sh = V.ship(); V.place(sh[0] + 6, sh[1] + 6, 0); V.sim(0.5);
    return { prima, dopo, msg, lontano, arrivato, sciame, conSciame, libero, label, presa, fine: V.sq(), cur: V.s.cur, tro: V.tro(), diary: V.diary().log.map((e) => e.t) };
  });
  assert.equal(r.prima.cur, 'sonda');
  assert.equal(r.prima.st, undefined, 'all\'inizio ORA non ne ha ancora parlato');
  assert.deepEqual(r.dopo.st, { s: 0, got: 0, t: 0 }, 'dopo qualche secondo ORA la racconta');
  assert.match(r.msg, /sonda/);
  assert.equal(r.dopo.obj.on, true, 'segnata sulla bussola');
  assert.equal(r.lontano, 0);
  assert.equal(r.arrivato, 1, 'arrivato alla sonda');
  assert.ok(r.sciame >= 5, 'lo sciame si sveglia: ' + r.sciame);
  assert.equal(r.libero, 2, 'sciame cacciato');
  assert.equal(r.label, 'Prendi la memoria della sonda');
  assert.equal(r.presa.st.s, 3);
  assert.equal(r.fine.cur, null, 'compiuta, e la prossima non è ancora aperta');
  assert.ok(r.fine.all.sonda.done);
  assert.ok(r.cur >= 25, 'cristalli di ricompensa');
  assert.ok(r.tro.includes('q:sonda'), 'trofeo per la bacheca');
  assert.ok(r.diary.some((t) => /Missione secondaria compiuta: La sonda perduta/.test(t)), 'pagina del diario');
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});

test('una alla volta, nell\'ordine: le spore (raccogli e resisti) e il premio di salute', async () => {
  const g = await apri();
  await vesper(g, []);
  const r = await g.V((V) => {
    V.ow([0, 1]); V.sqSet({ sonda: { s: 4, got: 0, t: 0, done: true } }); V.day(0.3);
    const hp0 = V.comfort().maxHp;
    V.sqIntro(); V.sim(0.5);
    const cur = V.sq().cur;
    const sacs = V.sqAt('spore', 0);
    V.place(sacs[0][0] + 8, sacs[0][1], 0); V.sim(0.3); const guard = V.sqMine().length;
    V.place(sacs[0][0], sacs[0][1], 0); V.sim(0.2); const una = V.sq().label;
    for (const p of sacs) { V.place(p[0], p[1], 0); V.sim(0.2); }
    const dopo = V.sq().st;
    // hold the ship: away from it the work stops
    const sh = V.ship(); V.place(sh[0] + 40, sh[1] + 40, 0); V.sim(3); const via = V.sq().st.t;
    V.place(sh[0] + 6, sh[1] + 5, 0);
    for (let i = 0; i < 30 && V.sq().cur === 'spore'; i++) { V.give({ hp: 999 }); V.sim(1); V.nuke(); }
    return { cur, guard, una, dopo, via, fine: V.sq(), hp0, hp1: V.comfort().maxHp };
  });
  assert.equal(r.cur, 'spore');
  assert.ok(r.guard >= 2, 'ogni sacca ha le sue guardiane: ' + r.guard);
  assert.match(r.una, /\(1\/4\)/);
  assert.equal(r.dopo.s, 1, 'quattro sacche, poi alla navetta');
  assert.equal(r.via, 0, 'lontano dalla navetta ORA non lavora');
  assert.ok(r.fine.all.spore.done);
  assert.equal(r.hp1 - r.hp0, 20, '+20 di salute massima');
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});

test('tutte e cinque le missioni di Vesper si giocano fino in fondo', async () => {
  const g = await apri();
  await vesper(g, []);
  const r = await g.V((V, src) => {
    const gioca = (0, eval)('(' + src + ')');
    V.ow([0, 1, 2, 3]); V.day(0.3); V.evSet({ next: 1e9 });
    const out = gioca(V, ['sonda', 'spore', 'pellicano', 'custodi', 'uova']);
    return { out, lines: V.sq().lines, bon: V.sq().bon, tro: V.tro() };
  }, GIOCA.toString());
  for (const id of ['sonda', 'spore', 'pellicano', 'custodi', 'uova']) assert.ok(r.out.sq.all[id] && r.out.sq.all[id].done, id + ' compiuta: ' + r.out.log.join(' | '));
  assert.deepEqual(r.bon, { hp: 20, gren: 1, sh: 0, dmg: 0, arm: 0.15 });
  assert.equal(r.tro.filter((t) => t.startsWith('q:')).length, 5);
  assert.ok(r.lines.filter((l) => /compiuta/.test(l)).length === 5);
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});

test('le boe del Pellicano: una per pianeta, dopo il primo faro, e J apre le missioni secondarie', async () => {
  const g = await apri();
  const res = [];
  for (const z of [6, 8, 10, 12, 14, 16]) {
    const r = await g.V((V, [z, src]) => {
      const gioca = (0, eval)('(' + src + ')');
      V.go(z); V.sim(8);
      const prima = V.sq();
      V.go(z, { step: 1 });
      const out = gioca(V);
      return { z, prima: prima.st, out };
    }, [z, GIOCA.toString()]);
    res.push(r);
  }
  for (const r of res) {
    assert.equal(r.prima, undefined, `zona ${r.z}: prima del faro ORA non ne parla`);
    const id = Object.keys(r.out.sq.all)[0];
    assert.ok(id && r.out.sq.all[id].done, `zona ${r.z}: boa ritrovata (${r.out.log.join(' | ')})`);
  }
  const j = await g.V((V) => { V.go(6); V.sim(0.2); return null; });
  await g.page.keyboard.press('j');
  const txt = await g.page.locator('#overlay').innerText();
  assert.match(txt, /MISSIONI SECONDARIE/);
  assert.match(txt, /La boa delle maree/);
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});

test('i posti delle missioni sono tutti su terreno calpestabile', async () => {
  const g = await apri();
  const bad = await g.V((V) => {
    const out = [];
    const zones = { 5: ['sonda', 'spore', 'pellicano', 'custodi', 'uova'], 6: ['nerea'], 8: ['brontea'], 10: ['limora'], 12: ['zefira'], 14: ['arenia'], 16: ['ialina'] };
    for (const z in zones) {
      V.go(+z);
      for (const id of zones[z]) for (let s = 0; s < 4; s++) {
        let at; try { at = V.sqAt(id, s); } catch { break; }
        for (const p of Array.isArray(at[0]) ? at : [at]) if (V.walk(p[0], p[1]) < 1.5) out.push(`${id}:${s} ${p.map(Math.round)}`);
      }
    }
    return out;
  });
  assert.deepEqual(bad, []);
  await g.chiudi();
});
