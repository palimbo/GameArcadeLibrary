// The survivors of the Pellicano: three pods on Vesper, the walk back to the base, life at the base, their own missions
// and their voice on the radio when a buoy lights up on another planet.
import { test, after } from 'node:test';
import assert from 'node:assert/strict';
import { apri, vesper, chiudiBrowser } from './aiuto.mjs';

after(chiudiBrowser);

// plays the side mission now on to the end, as a player would; the walks with a survivor go to the ship a few steps at
// a time, waiting for her when she is behind. When no mission is on, it talks to the survivor who has one to give.
const GIOCA = (V) => {
  const log = [];
  V.sqIntro(); V.sim(0.5);
  for (let n = 0; n < 250; n++) {
    let s = V.sq();
    if (!s.cur || !s.st) {
      V.sim(0.1); // a survivor just brought home moves in at the next frame
      const c = V.crew(), who = Object.keys(c).find((id) => /incarico/.test(c[id].label));
      if (!s.cur && !who) break;
      if (who && !s.st) { V.crewTalk(who); V.sim(0.2); log.push('talk ' + who); continue; }
      V.sqIntro(); V.sim(0.3); continue;
    }
    const id = s.cur, step = s.st.s, at = V.sqAt(id, step);
    log.push(s.label);
    if (/^Accompagna/.test(s.label)) {
      const sh = V.ship(), who = Object.keys(V.crew()).find((k) => V.crew()[k].mode === 'follow');
      for (let k = 0; k < 400 && V.sq().cur === id && V.sq().st && V.sq().st.s === step; k++) {
        const p = V.view(), c = V.crew()[who], d = Math.hypot(sh[0] - p.x, sh[1] - p.z);
        if (Math.hypot(c.x - p.x, c.z - p.z) < 6 && d > 3) { const m = Math.min(2.5, d); V.place(p.x + (sh[0] - p.x) / d * m, p.z + (sh[1] - p.z) / d * m, 0); }
        V.give({ hp: 999 }); V.sim(0.5); V.nuke();
      }
      continue;
    }
    if (Array.isArray(at[0])) { for (const p of at) { V.place(p[0] + 4, p[1], 0); V.sim(0.3); V.nuke(); V.sim(0.2); V.place(p[0], p[1], 0); V.sim(0.3); } continue; }
    V.place(at[0] + 3, at[1], 0); V.give({ hp: 999 }); V.sim(0.5);
    for (let k = 0; k < 6; k++) { V.nuke(); V.sim(0.3); }
    V.place(at[0] + 1.2, at[1], 0); V.sim(0.2);
    if (/Libera|Accendi|Prendi|Apri/.test(V.actNow())) { log.push('act: ' + V.actNow()); V.act(); V.sim(0.2); }
    for (let k = 0; k < 45 && V.sq().cur === id && V.sq().st && V.sq().st.s === step; k++) { V.give({ hp: 999 }); V.sim(1); V.nuke(); }
  }
  return { log, sq: V.sq() };
};
const PRIME5 = { sonda: { s: 4, done: true }, spore: { s: 2, done: true }, pellicano: { s: 4, done: true }, custodi: { s: 4, done: true }, uova: { s: 3, done: true } };

test('dopo il relitto del Pellicano ORA trova la capsula di Mira: sciame, risveglio, scorta fino alla base', async () => {
  const g = await apri();
  await vesper(g, []);
  const r = await g.V((V, PRIME5) => {
    V.ow([0, 1, 2]); V.sqSet({ sonda: PRIME5.sonda, spore: PRIME5.spore }); V.day(0.3); V.evSet({ next: 1e9 });
    const prima = V.sq().cur;
    V.sqSet({ sonda: PRIME5.sonda, spore: PRIME5.spore, pellicano: PRIME5.pellicano });
    V.sqIntro(); V.sim(0.5);
    const dopo = V.sq(), msg = V.msg(), crew0 = V.crew().mira.mode;
    const pod = V.sqAt('mira', 0);
    // to the pod, the swarm, the wake-up
    V.place(pod[0] + 5, pod[1], 0); V.sim(0.3); const arrivato = V.sq().st.s;
    V.sim(0.3); const sciame = V.sqMine().length; V.nuke(); V.sim(0.5);
    V.place(pod[0] + 3, pod[1], 0);
    for (let i = 0; i < 30 && V.sq().st.s === 2; i++) { V.give({ hp: 999 }); V.sim(1); V.nuke(); }
    const sveglia = V.sq(), c1 = V.crew().mira;
    // too far ahead: she waits, and the compass points at her
    V.place(pod[0] + 40, pod[1], 0); V.sim(0.6); const lontano = V.crew().mira, bussola = V.sq().obj;
    V.place(pod[0] + 3, pod[1], 0); V.sim(1.5); const vicino = V.crew().mira;
    return { prima, dopo, msg, crew0, arrivato, sciame, sveglia, c1, pod, lontano, bussola, vicino };
  }, PRIME5);
  assert.equal(r.prima, 'pellicano', 'prima il relitto del Pellicano, poi la capsula');
  assert.equal(r.dopo.cur, 'mira');
  assert.match(r.msg, /capsule di ibernazione/);
  assert.equal(r.crew0, 'none', 'Mira dorme ancora');
  assert.equal(r.arrivato, 1);
  assert.ok(r.sciame >= 5, 'lo sciame attorno alla capsula: ' + r.sciame);
  assert.equal(r.sveglia.st.s, 3, 'sveglia: ora la scorta');
  assert.match(r.sveglia.label, /Accompagna Mira/);
  assert.equal(r.c1.mode, 'follow');
  assert.ok(Math.hypot(r.c1.x - r.pod[0], r.c1.z - r.pod[1]) < 5, 'si sveglia accanto alla capsula');
  assert.equal(r.lontano.wait, true, 'se corri troppo avanti ti aspetta');
  assert.ok(Math.hypot(r.bussola.x - r.lontano.x, r.bussola.z - r.lontano.z) < 1, 'e la bussola indica lei');
  assert.equal(r.vicino.wait, false);
  assert.deepEqual(g.errori, []);

  // the walk to the base, with the swarm on the way
  const r2 = await g.V((V, src) => {
    const gioca = (0, eval)('(' + src + ')');
    const tro0 = V.tro().length;
    gioca(V);
    return { all: V.sq().all, crew: V.crew(), tro: V.tro(), tro0, ship: V.ship(), cur: V.sq().cur };
  }, GIOCA.toString());
  assert.ok(r2.all.mira.done, 'Mira è alla base');
  assert.ok(r2.all.giardino && r2.all.giardino.done, 'e il suo giardino, affidato parlandole, è fatto');
  assert.equal(r2.crew.mira.mode, 'home');
  assert.ok(Math.hypot(r2.crew.mira.hx - r2.ship[0], r2.crew.mira.hz - r2.ship[1]) < 20, 'vive vicino alla navetta');
  assert.ok(r2.tro.includes('q:mira') && r2.tro.includes('q:giardino'));
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});

test('Mira affida la sua missione solo quando le parli, poi ti cura', async () => {
  const g = await apri();
  await vesper(g, [['green', 10, 8]]);
  const r = await g.V((V, PRIME5) => {
    V.ow([0, 1]); V.sqSet({ sonda: PRIME5.sonda, spore: PRIME5.spore, pellicano: PRIME5.pellicano, mira: { s: 4, done: true } }); V.day(0.3); V.evSet({ next: 1e9 });
    V.sim(10);
    const c = V.crew().mira, aspetta = V.sq();
    // she lives by the greenhouse
    V.place(c.x + 1.5, c.z, 0); V.sim(0.2); const label = V.actNow();
    V.act(); V.sim(0.2); const dopo = V.sq(), msg = V.msg();
    // while her mission is on, she reminds you of it
    const ricorda = V.crewTalk('mira');
    V.sqSet({ sonda: PRIME5.sonda, spore: PRIME5.spore, pellicano: PRIME5.pellicano, mira: { s: 4, done: true }, giardino: { s: 2, done: true } });
    V.give({ hp: 12 }); const cura = V.crewTalk('mira'); const hp = V.s.hp;
    return { c, aspetta, label, dopo, msg, ricorda, cura, hp, max: V.comfort().maxHp };
  }, PRIME5);
  assert.equal(r.c.mode, 'home');
  assert.ok(Math.hypot(r.c.hx - 10, r.c.hz - 8) < 4, 'abita accanto alla serra: ' + [r.c.hx, r.c.hz].map(Math.round));
  assert.equal(r.aspetta.cur, null, 'la sua missione non parte da sola');
  assert.equal(r.label, 'Parla con Mira (ha un incarico)');
  assert.equal(r.dopo.cur, 'giardino');
  assert.ok(r.dopo.st, 'parlandole comincia');
  assert.match(r.msg, /bulbi/);
  assert.match(r.ricorda, /Raccogli i bulbi/);
  assert.match(r.cura, /come nuovo/);
  assert.equal(r.hp, r.max, 'Mira ti cura');
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});

test('i tre superstiti e le loro missioni si giocano fino in fondo: premi, impresa, rover e lancio di Tea', async () => {
  const g = await apri();
  await vesper(g, [['garage', 14, -12]]);
  await g.page.evaluate(() => { window.__imprese = []; window.addEventListener('sala:impresa', (e) => window.__imprese.push(e.detail)); });
  const r = await g.V((V, [src, prime]) => {
    const gioca = (0, eval)('(' + src + ')');
    V.ow([0, 1, 2, 3]); V.sqSet(Object.assign({}, prime)); V.day(0.3); V.evSet({ next: 1e9 });
    const out = gioca(V);
    const s = V.sq();
    V.give({ hp: 999 }); const gren = V.crewTalk('bruno');
    const lancio = V.crewTalk('tea'), ev = V.ev().k;
    return { out, all: s.all, bon: s.bon, crew: V.crew(), lines: s.lines, gren, lancio, ev, tro: V.tro() };
  }, [GIOCA.toString(), PRIME5]);
  for (const id of ['mira', 'giardino', 'bruno', 'reattore', 'tea', 'radio']) assert.ok(r.all[id] && r.all[id].done, id + ' compiuta: ' + r.out.log.join(' | ') + JSON.stringify([r.all, r.crew, r.out.sq.cur]));
  assert.deepEqual(r.bon, { hp: 20 + 15, gren: 1 + 1, sh: 20, dmg: 0, arm: 0.15 });
  for (const id of ['mira', 'bruno', 'tea']) assert.equal(r.crew[id].mode, 'home', id + ' alla base');
  assert.ok(r.lines.filter((l) => /compiuta/.test(l)).length >= 11);
  assert.match(r.lancio, /Corri a prenderlo/);
  assert.equal(r.ev, 'capsula', 'Tea guida un lancio di rifornimenti');
  const imprese = await g.page.evaluate(() => window.__imprese);
  assert.ok(imprese.includes('equipaggio'), 'impresa Nessuno resta indietro: ' + imprese);
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});

test('in rover la superstite sale con te; dopo un viaggio in una missione ti è di nuovo accanto', async () => {
  const g = await apri();
  await vesper(g, [['garage', 14, -12]]);
  const r = await g.V((V) => {
    V.ow([0, 1, 2]); V.sqSet({ sonda: { s: 4, done: true }, spore: { s: 2, done: true }, pellicano: { s: 4, done: true }, mira: { s: 3, got: 0, t: 0 } }); V.day(0.3); V.evSet({ next: 1e9 });
    V.sim(0.3);
    const p0 = V.view(), c0 = V.crew().mira;
    const rv = V.rover();
    for (let k = 1; k <= 12; k++) { const p = V.view(), dx = rv.x + 1.5 - p.x, dz = rv.z - p.z, d = Math.hypot(dx, dz), m = Math.min(2.5, d); if (d > 0.1) V.place(p.x + dx / d * m, p.z + dz / d * m, 0); V.sim(0.6); V.nuke(); } // the swarm on the way: she stops while it is on her
    V.place(rv.x + 1.5, rv.z, 0); V.sim(1.5); V.nuke(); V.sim(0.3);
    const prima = V.actNow(); V.act(); V.sim(0.5);
    const dentro = V.crew().mira, sale = V.rover().on, pr = V.view();
    V.act(); V.sim(0.3);
    const fuori = V.crew().mira, p1 = V.view();
    return { p0, c0, prima, dentro, sale, fuori, p1, pr, rv: V.rover() };
  });
  assert.equal(r.c0.mode, 'follow');
  assert.ok(Math.hypot(r.c0.x - r.p0.x, r.c0.z - r.p0.z) < 4, 'ripartendo dal pianeta aperto è accanto a te');
  assert.equal(r.prima, 'Sali sul rover');
  assert.equal(r.sale, true);
  assert.equal(r.dentro.inRov, true, 'sale sul rover con te: ' + JSON.stringify(r));
  assert.equal(r.fuori.inRov, false);
  assert.ok(Math.hypot(r.fuori.x - r.p1.x, r.fuori.z - r.p1.z) < 4, 'e scende accanto a te');
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});

test('a ogni boa del Pellicano un superstite parla dalla base, alla radio', async () => {
  const g = await apri();
  const r = await g.V((V, src) => {
    const gioca = (0, eval)('(' + src + ')');
    V.go(6, { step: 1 }); V.sqSet({ mira: { s: 4, done: true }, tea: { s: 4, done: true } });
    let radio = '';
    const out = gioca(V);
    for (let i = 0; i < 40 && !radio; i++) { if (/alla radio/.test(V.msg())) radio = V.msg(); V.sim(0.5); }
    return { out, radio };
  }, GIOCA.toString());
  assert.ok(r.out.sq.all.nerea && r.out.sq.all.nerea.done, r.out.log.join(' | '));
  assert.match(r.radio, /Tea alla radio/);
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});

test('le capsule e le missioni dei superstiti sono su terreno calpestabile, e le case anche', async () => {
  const g = await apri();
  const bad = await g.V((V) => {
    const out = [];
    V.ow([0, 1, 2, 3]);
    for (const id of ['mira', 'giardino', 'bruno', 'reattore', 'tea', 'radio']) for (let s = 0; s < 4; s++) {
      let at; try { at = V.sqAt(id, s); } catch { break; }
      for (const p of Array.isArray(at[0]) ? at : [at]) if (V.walk(p[0], p[1]) < 1.5) out.push(`${id}:${s} ${p.map(Math.round)}`);
    }
    return out;
  });
  assert.deepEqual(bad, []);
  await g.chiudi();
});
