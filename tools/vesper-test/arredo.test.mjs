// More furniture: rug, floor lamp, picture of the planets, trophy case, ORA's antenna; the comfort they give, the trophies, the eras.
import { test, after } from 'node:test';
import assert from 'node:assert/strict';
import { apri, vesper, chiudiBrowser } from './aiuto.mjs';

after(chiudiBrowser);

test('il tappeto sta sotto: sopra ci va altro arredo, ma non un secondo tappeto', async () => {
  const g = await apri();
  await vesper(g, [['rug', 20, 8]]);
  const r = await g.V((V) => {
    V.place(20, 11.5, Math.PI); V.sim(0.1);
    // the ghost goes about 3.5 m in front of the player (not where the mouse aims): on the rug
    const tavolo = V.ghost('table', 0, Math.PI), tappeto = V.ghost('rug', 0, Math.PI);
    return { tavolo, tappeto };
  });
  assert.ok(Math.hypot(r.tavolo.x - 20, r.tavolo.z - 8) < 1.2, 'il fantasma è sul tappeto: ' + JSON.stringify(r.tavolo));
  assert.ok(r.tavolo.ok, 'il tavolo si posa sul tappeto: ' + r.tavolo.why);
  assert.equal(r.tappeto.ok, false, 'due tappeti uno sopra l\'altro no');
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});

test('l\'arredo nuovo conta nella comodità, e i trofei in bacheca anche', async () => {
  const g = await apri();
  await vesper(g, []);
  const r = await g.V((V) => {
    const c0 = V.comfort().n;
    V.build('rug', 20, 8); V.build('flamp', 23, 8); V.build('paint', 26, 8); const c1 = V.comfort().n;
    V.build('troph', 20, 14); const c2 = V.comfort().n;
    V.tro('meteore'); V.tro('capsula'); const c3 = V.comfort().n;
    V.build('gen', 30, 14); V.build('ant', 26, 14); V.sim(0.2); const c4 = V.comfort().n;
    return { c0, c1, c2, c3, c4, tro: V.tro() };
  });
  assert.equal(r.c1 - r.c0, 9, 'tappeto, lampada e quadro: 3 di comodità ciascuno');
  // the case is worth 3, plus one for each trophy: the two missions of vesper() are already there
  assert.equal(r.c2 - r.c1, 5);
  assert.equal(r.c3 - r.c2, 2, 'un punto per ogni trofeo nuovo');
  assert.equal(r.c4 - r.c3, 2, 'l\'antenna');
  assert.deepEqual(r.tro, ['m0', 'm1', 'meteore', 'capsula']);
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});

test('gli eventi superati e i boss danno trofei, e restano nel salvataggio', async () => {
  const g = await apri();
  await vesper(g, [['troph', 20, 14]]);
  const r = await g.V((V) => {
    V.place(40, 40, 0); V.give({ cur: 0 });
    V.event('capsula'); V.sim(5); V.nuke(); V.sim(2);
    const e = V.ev(); V.place(e.x + 1.5, e.z, 0); V.sim(0.1); V.nuke(); V.act(); V.sim(0.3);
    const dopo = V.tro();
    V.ow([0, 1]); const ricaricato = V.tro();
    return { dopo, ricaricato };
  });
  assert.ok(r.dopo.includes('capsula'), 'aprire la capsula vale un trofeo: ' + r.dopo);
  assert.ok(r.ricaricato.includes('capsula'), 'il trofeo resta');
  // the end of a planet: the boss goes in the case
  const boss = await g.V((V) => { V.end(); return JSON.parse(localStorage.getItem(Object.keys(localStorage).find((k) => /save/i.test(k) && localStorage.getItem(k).includes('"ow"')))).ow.tro; });
  assert.ok(boss.includes('boss0'), 'la Madre dello Sciame in bacheca: ' + boss);
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});

test('l\'antenna di ORA: un consiglio, e una volta al giorno una vena rara segnata sulla mappa', async () => {
  const g = await apri();
  await vesper(g, [['gen', 26, 8], ['ant', 22, 8]]);
  const r = await g.V((V) => {
    V.place(22, 10.5, Math.PI); V.sim(0.3);
    const a = V.talk(); V.sim(0.1); const b = V.talk();
    return { a, b };
  });
  assert.ok(r.a.pin, 'il primo rapporto del giorno segna una vena: ' + r.a.msg);
  assert.match(r.a.msg, /Rapporto dall'orbita: c'è una vena di (titanio|ambra)/);
  assert.ok(r.b.msg.length > 10 && !/Rapporto/.test(r.b.msg), 'la seconda volta solo un consiglio: ' + r.b.msg);
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});

test('le ere chiedono cose che su Vesper si possono fare: le quattro missioni e i trofei', async () => {
  const g = await apri();
  await vesper(g, [['troph', 20, 14]]);
  const r = await g.V((V) => {
    V.ow([0, 1, 2, 3]); V.era(2); const citta = V.eraNeeds();
    V.era(3); const maestra = V.eraNeeds();
    for (const t of ['meteore', 'carovana']) V.tro(t); const maestra2 = V.eraNeeds();
    return { citta, maestra, maestra2 };
  });
  const miss = r.citta.find((q) => /missioni/.test(q.txt));
  assert.ok(miss.ok, 'le quattro missioni di Vesper bastano per la Città: ' + miss.txt);
  const tro = r.maestra.find((q) => /trofei/.test(q.txt));
  assert.equal(tro.ok, false, 'per la Maestra servono 6 trofei: ' + tro.txt);
  assert.ok(r.maestra2.find((q) => /trofei/.test(q.txt)).ok, 'con 6 trofei in bacheca sì');
  assert.ok(!r.maestra.some((q) => /pianeti/.test(q.txt)), 'niente più campi sugli altri pianeti, da Vesper non si raggiungono');
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});

test('con comodità 40 la base è una dimora da maestro: ogni mattina 5 cristalli', async () => {
  const g = await apri();
  const base = []; let k = 0;
  for (const t of ['flag', 'table', 'crates', 'plant', 'rug', 'flamp', 'paint']) for (let i = 0; i < 4; i++) base.push([t, 30 + (k % 7) * 3, 10 + Math.floor(k++ / 7) * 3]);
  base.push(['troph', 20, 22], ['bed', 22, 8]);
  await vesper(g, base);
  const r = await g.V((V) => {
    V.give({ cur: 0 }); V.day(0.8); V.place(22, 10, Math.PI); V.sim(0.2);
    const c = V.comfort(); V.act(); V.sim(0.2);
    return { c, cur: V.s.cur };
  });
  assert.ok(r.c.n >= 40 && r.c.tier === 4, 'comodità: ' + JSON.stringify(r.c));
  assert.equal(r.cur, 5, 'i cristalli di ORA dopo la notte nella branda');
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});
