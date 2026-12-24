// Arenia, the planet of the dunes: the heat and the shade, the sandstorms, the drifting dunes, the solar mirrors,
// the sand worms and the dune scorpions, and the Divoradune in the Conca delle Ossa.
import { test, after } from 'node:test';
import assert from 'node:assert/strict';
import { apri, chiudiBrowser } from './aiuto.mjs';

after(chiudiBrowser);

test('caldo: sale al sole, passa all\'ombra di una roccia a ombrello e di notte; pieno fa male', async () => {
  const g = await apri();
  const r = await g.V((V) => {
    V.go(14); V.sim(0.5);
    const out = {};
    V.place(0, 20, 0); V.dset({ hot: 0, t: 0.3 }); V.sim(10); out.sun = V.dune().hot; out.shadeSun = V.dune().shade;
    V.calm(); V.place(-22, 30, 0); out.inShade = V.dune().shade; V.sim(5); out.shade = V.dune().hot;
    V.place(0, 20, 0); V.dset({ hot: 60, t: 0.85 }); V.sim(5); out.night = V.dune().hot; out.dayK = V.dune().day;
    V.dset({ hot: 100, t: 0.3 }); const hp0 = V.s.hp; V.sim(2); out.hurt = hp0 - V.s.hp;
    return out;
  });
  assert.equal(r.shadeSun, false);
  assert.ok(r.sun > 10 && r.sun < 25, 'al sole sale in circa un minuto: ' + r.sun);
  assert.ok(r.inShade, 'sotto la roccia a ombrello è ombra');
  assert.ok(r.shade < 1, 'all\'ombra passa in fretta: ' + r.shade);
  assert.ok(r.dayK < 0.2 && r.night < 60, 'di notte scende: ' + r.night);
  assert.ok(r.hurt > 3, 'il colpo di calore fa male: ' + r.hurt);
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});

test('tempesta di sabbia: bussola spenta, poi passa; le dune molli rallentano', async () => {
  const g = await apri();
  const r = await g.V((V) => {
    V.go(14); V.sim(0.5);
    const a = V.s.obj.on;
    V.dset({ storm: true }); V.sim(2);
    const b = { storm: V.dune().stormOn, obj: V.s.obj.on };
    V.sim(20);
    const c = { storm: V.dune().storm, obj: V.s.obj.on };
    const d = V.dune().drifts[0]; V.place(d[0], d[1], 0); V.sim(0.05);
    return { a, b, c, slow: V.dune().slow };
  });
  assert.equal(r.a, true);
  assert.equal(r.b.storm, true);
  assert.equal(r.b.obj, false, 'nella tempesta la bussola non prende');
  assert.equal(r.c.storm, false, 'la tempesta passa');
  assert.equal(r.c.obj, true);
  assert.ok(r.slow < 0.85, 'in mezzo alla duna si va piano: ' + r.slow);
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});

test('specchi solari: si dissotterrano restando vicino, svegliano le guardie, restano accesi nel salvataggio', async () => {
  const g = await apri();
  await g.V((V) => { V.go(14); V.toStep('mirrors'); V.sim(0.2); const m = V.dune().mirrors[0]; V.place(m.x + 2, m.z, 0); V.sim(0.1); });
  // the action label is written by the HUD, frame by frame: wait for it (slow machines draw few frames)
  await g.page.waitForFunction(() => window.VESPER.s.act !== '', null, { timeout: 15000 }).catch(() => {});
  const r = await g.V((V) => {
    const label = V.s.act;
    V.act(); V.sim(0.2);
    const dig = V.dune().mirrors[0].st;
    // the guards push the astronaut around: he goes back next to the mirror every second
    const m = V.dune().mirrors[0];
    for (let i = 0; i < 11 && V.dune().mirrors[0].st !== 'on'; i++) { V.place(m.x + 2, m.z, 0); V.sim(1); }
    return { label, dig, on: V.dune().mirrors[0].st, obj: V.s.obj.label };
  });
  assert.match(r.label, /Dissotterra lo specchio/);
  assert.equal(r.dig, 'dig');
  assert.equal(r.on, 'on');
  assert.match(r.obj, /1\/3/);
  const sv = await g.page.evaluate(() => JSON.parse(localStorage.getItem('vesp-save')));
  assert.deepEqual(sv.fl.mi, [1, 0, 0], 'lo specchio acceso resta nel salvataggio');
  const all = await g.V((V) => { V.digAll(); V.sim(0.5); return V.s.step; });
  assert.ok(all > 3, 'con tre specchi il passo è fatto');
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});

test('vermi delle sabbie e scorpioni delle dune attaccano senza errori', async () => {
  const g = await apri();
  const r = await g.V((V) => {
    V.go(14); V.sim(0.3); V.place(0, 20, 0);
    V.spawn('worm', 4, 20); V.spawn('scorp', -3, 22); V.spawn('scorp', 3, 17);
    const hp0 = V.s.hp; V.sim(12);
    return { hurt: hp0 - V.s.hp };
  });
  assert.ok(r.hurt > 0, 'lo hanno colpito: ' + r.hurt);
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});

test('Divoradune: sacche solo fuori dalla sabbia, gola solo aperta, furia con la tempesta, poi la fine', async () => {
  const g = await apri();
  const a = await g.V((V) => { V.go(15); V.place(0, 14, Math.PI); V.sim(6); return V.dv(); });
  assert.equal(a.on, true, 'esce quando entri nella conca');
  assert.equal(a.phase, 1);
  // under the sand nothing can be hit
  const under = await g.V((V) => { V.dvSet({ st: 'swim', cd: 9, y: -5 }); V.sim(0.5); const d = V.dv(); return { y: d.y, parts: d.parts.length }; });
  assert.ok(under.y < -2);
  assert.equal(under.parts, 0, 'sotto la sabbia le sacche non si vedono');
  // reared up: the sacs are out
  const rear = await g.V((V) => { V.dvSet({ st: 'rearT', ax: 4, az: -4, mode: 'spit', t: 0, k: 0 }); V.sim(2.8); const d = V.dv(); return { st: d.st, parts: d.parts.map((p) => p[0]) }; });
  assert.equal(rear.st, 'rear');
  assert.ok(rear.parts.length >= 2, 'le sacche sono scoperte: ' + rear.parts);
  const p2 = await g.V((V) => { for (let i = 0; i < 3; i++) V.hitDv(i, 9999); V.sim(0.1); const d = V.dv(); V.hitDv(3, 100); return { phase: d.phase, core: V.dv().core }; });
  assert.equal(p2.phase, 2);
  assert.equal(p2.core, 520, 'con la bocca chiusa la gola non si colpisce');
  const p3 = await g.V((V) => { V.sim(3); V.dvOpen(); V.hitDv(3, 300); V.sim(2); const d = V.dv(); return { phase: d.phase, storm: V.dune().stormOn }; });
  assert.equal(p3.phase, 3);
  assert.equal(p3.storm, true, 'nella furia c\'è la tempesta');
  const feats = await g.page.evaluate(() => { window.__imp = []; window.addEventListener('sala:impresa', (e) => window.__imp.push(e.detail)); return true; });
  assert.ok(feats);
  const end = await g.V((V) => { V.dvOpen(); V.hitDv(3, 9999); V.sim(6); return { dv: V.dv().dead, state: V.s.state }; });
  assert.equal(end.dv, true);
  assert.ok(await g.page.evaluate(() => window.__imp.includes('divoradune')), 'impresa "divoradune"');
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});

test('Divoradune: carica contro una roccia a ombrello e resta stordito', async () => {
  const g = await apri();
  const r = await g.V((V) => {
    V.go(15); V.place(0, 14, Math.PI); V.sim(8);
    for (let i = 0; i < 3; i++) V.hitDv(i, 9999); V.sim(5);
    V.place(13, 8.5, 0); V.dvSet({ st: 'swim', cnt: 0, cd: 0 }); V.sim(0.05);
    const st0 = V.dv().st;
    const ax = -17.9, az = -11, l = Math.hypot(13 - ax, 8.5 - az);
    V.dvSet({ x: ax, z: az, lx: (13 - ax) / l, lz: (8.5 - az) / l, yaw: Math.atan2(13 - ax, 8.5 - az) });
    V.sim(4);
    const d = V.dv(); return { st0, st: d.st, open: d.open, core: d.parts.some((p) => p[0] === 3) };
  });
  assert.equal(r.st0, 'chargeT');
  assert.equal(r.st, 'stun');
  assert.ok(r.open > 0 && r.core, 'stordito, con la gola scoperta');
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});
