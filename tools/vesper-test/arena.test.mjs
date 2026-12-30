// The Arena of the Echoes: it opens in the journey menu after the Mother of the Swarm; rounds of echoes that grow,
// the creatures of the planets reached, a champion every five rounds, a gift after each round, crystals, minerals,
// trophies and a record of its own; falling there costs no reserve (src/approdo-su-vesper/js/30e-arena.js).
import { test, after } from 'node:test';
import assert from 'node:assert/strict';
import { apri, vesper, chiudiBrowser } from './aiuto.mjs';

after(chiudiBrowser);
const clic = async (g, sel) => { await g.page.waitForTimeout(500); await g.page.evaluate(() => { const m = document.getElementById('ai-modal'); if (m) m.remove(); }); await g.page.locator('#overlay ' + sel).click(); };
// wins the round in course: the echoes fall as they come out, until the gifts are offered
const vinciRound = (g) => g.V((V) => { for (let i = 0; i < 60 && V.arena().st === 'fight'; i++) { V.nuke(); V.sim(0.5); } V.sim(2); return Object.assign(V.arena(), { state: V.s.state }); });

test('arena: si apre dal viaggio dopo la Madre, i round crescono, i doni e il record', async () => {
  const g = await apri();
  await vesper(g, [['solar', 3, 3]]);
  await g.V((V) => V.journey({ reach: 2 }));
  assert.equal(await g.V((V) => V.arena().open), false, 'prima della Madre l\'arena è chiusa');
  await g.V((V) => { const s = V.ship(); V.place(s[0] + 4.5, s[1]); V.act(); });
  assert.doesNotMatch(await g.page.locator('#overlay').innerText(), /ARENA DELLE ECO/);
  await clic(g, '[data-close]');
  // the Mother is down: the journey menu shows the arena
  await g.V((V) => { V.tro('boss0'); V.act(); });
  assert.match(await g.page.locator('#overlay').innerText(), /ARENA DELLE ECO/);
  await clic(g, '[data-arena]');
  const a = await g.V((V) => Object.assign(V.arena(), { zone: V.s.zone, lives: V.s.lives, here: V.journey().here }));
  assert.equal(a.zone, a.z, 'si arriva nell\'arena');
  assert.equal(a.st, 'wait', 'il primo round aspetta che entri');
  assert.equal(a.here, true, 'dalla navetta dell\'arena si riparte');
  // into the ring: round 1, only sciamini
  await g.V((V) => { V.place(0, 6); V.sim(4); });
  let r = await g.V((V) => Object.assign(V.arena(), { types: [...new Set(V.enemies().map((e) => e.type))] }));
  assert.equal(r.round, 1); assert.equal(r.st, 'fight');
  assert.deepEqual(r.types, ['swarm'], 'al primo round solo sciamini');
  const cur0 = await g.V((V) => V.s.cur);
  r = await vinciRound(g);
  assert.equal(r.won, 1); assert.equal(r.state, 'shop', 'dopo il round si sceglie un dono');
  assert.equal(r.pick.length, 3, 'tre doni fra cui scegliere');
  assert.equal(await g.V((V) => V.s.cur), cur0 + 3, 'cristalli per il round');
  assert.equal(r.best, 1, 'il record si salva subito');
  // the gift of damage, when it is offered (else the first one)
  const k = Math.max(0, r.pick.indexOf('dmg'));
  const dmg0 = await g.V((V) => V.bru().dmg);
  await clic(g, `[data-arbonus="${k}"]`);
  r = await g.V((V) => Object.assign(V.arena(), { state: V.s.state, dmg: V.bru().dmg }));
  assert.equal(r.state, 'play'); assert.equal(r.st, 'count');
  assert.ok(Object.values(r.b).some((v) => v > 0) || r.gifts[0] === 'cura piena', 'il dono vale');
  if (r.b.dmg) assert.ok(r.dmg > dmg0, 'il blaster fa più danni');
  // the next round comes after the breath, and only inside the ring
  await g.V((V) => { const s = V.ship(); V.place(s[0] + 3, s[1]); V.sim(10); });
  assert.equal(await g.V((V) => V.arena().round), 1, 'fuori dall\'arena il round aspetta');
  await g.V((V) => { V.place(0, 6); V.sim(9); });
  assert.equal(await g.V((V) => V.arena().round), 2);
  // to round 5: the champion, bigger and tougher, comes last
  await g.V((V) => { V.nuke(); V.arena({ round: 4, q: [] }); V.sim(1); });
  for (let i = 0; i < 3 && (await g.V((V) => V.arena().st)) !== 'count'; i++) await g.V((V) => { V.nuke(); V.sim(2); if (V.s.state === 'shop') V.arPick(0); });
  await g.V((V) => { V.place(0, 6); V.sim(9); });
  r = await g.V((V) => V.arena());
  assert.equal(r.round, 5);
  await g.V((V) => { for (let i = 0; i < 40 && !V.arena().champ; i++) { V.nuke(); V.sim(0.5); } });
  r = await g.V((V) => V.arena());
  assert.ok(r.champ, 'al quinto round arriva un campione');
  assert.ok(r.champ.max > 400 && r.champ.r > 1.5, `il campione è grosso e tosto (${Math.round(r.champ.max)}, ${r.champ.r})`);
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});

test('arena: le creature dei pianeti raggiunti arrivano ogni tre round', async () => {
  const g = await apri();
  const t = await g.V((V) => { V.journey({ reach: 0 }); const a = V.arTypes(12); V.journey({ reach: 6 }); return { solo: a, r4: V.arTypes(4), r10: V.arTypes(10), r19: V.arTypes(19), q: V.arQueue(20).length }; });
  assert.deepEqual(t.solo, ['swarm', 'spit', 'fly', 'armor'], 'senza altri pianeti solo le creature di Vesper');
  assert.ok(t.r4.includes('armor') && t.r4.includes('crab'), 'al round 4 il corazzato e Nerea');
  assert.ok(t.r10.includes('toad') && !t.r10.includes('ray'), 'al round 10 Limora, Zefira dopo');
  assert.ok(t.r19.includes('gspider'), 'al round 19 Ialina');
  assert.ok(t.q > 12 && t.q <= 40, 'i round alti sono affollati ma non troppo: ' + t.q);
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});

test('arena: cadere chiude la partita senza perdere riserve, con trofeo, minerali e punti a parte', async () => {
  const g = await apri();
  await vesper(g, [['solar', 3, 3]]);
  const s0 = await g.V((V) => { V.tro('boss0'); V.journey({ reach: 1 }); V.journey({ zone: V.arena().z }); V.place(0, 6); V.sim(4); return V.s.score; });
  // straight to round 10: the bronze trophy, minerals for the base and the feat
  const inv0 = await g.V((V) => V.inv());
  await g.V((V) => { V.nuke(); V.arena({ round: 9, q: [] }); V.sim(1); });
  for (let i = 0; i < 4 && (await g.V((V) => V.arena().st)) !== 'count'; i++) await g.V((V) => { V.nuke(); V.sim(2); if (V.s.state === 'shop') V.arPick(0); });
  await g.V((V) => { V.place(0, 6); V.sim(9); });
  assert.equal(await g.V((V) => V.arena().round), 10);
  const r = await vinciRound(g);
  assert.equal(r.won, 10);
  assert.ok((await g.V((V) => V.tro())).includes('arena10'), 'il trofeo di bronzo in bacheca');
  const inv = await g.V((V) => V.inv());
  assert.ok(Object.values(r.min).reduce((a, b) => a + b, 0) > 0 && (inv.fe || 0) > (inv0.fe || 0) - 1, 'i minerali vanno nello zaino');
  await g.V((V) => V.arPick(0));
  // the echoes win: no reserve lost, the end of the run, the points stay in the arena
  const lives = await g.V((V) => V.s.lives);
  await g.V((V) => { V.give({ hp: 1, inv: 0 }); V.spawn('swarm', V.s.x + 1, V.s.z); for (let i = 0; i < 400 && !V.s.dead; i++) V.sim(0.05); V.sim(4); });
  const end = await g.V((V) => ({ state: V.s.state, lives: V.s.lives, score: V.s.score, best: V.arena().best, rec: localStorage.getItem('vesp-arena-normale') }));
  assert.equal(end.state, 'end');
  assert.equal(end.lives, lives, 'nell\'arena non si perdono riserve');
  assert.equal(end.score, s0, 'i punti dell\'arena non contano nell\'avventura');
  assert.equal(end.rec, '10');
  const txt = await g.page.locator('#overlay').innerText();
  assert.match(txt, /10 ROUND SUPERATI/); assert.match(txt, /RIPROVA/);
  // again, then home
  await clic(g, '[data-arena-again]');
  assert.deepEqual(await g.V((V) => ({ st: V.arena().st, state: V.s.state, zone: V.s.zone === V.arena().z })), { st: 'wait', state: 'play', zone: true });
  await g.V((V) => { V.place(0, 6); V.sim(4); V.give({ hp: 1, inv: 0 }); V.spawn('swarm', V.s.x + 1, V.s.z); for (let i = 0; i < 400 && !V.s.dead; i++) V.sim(0.05); V.sim(4); });
  await clic(g, '[data-start][data-mode=resume]');
  assert.equal(await g.V((V) => V.journey().open), true, 'si torna sul pianeta aperto');
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});

test('arena: al telefono, in verticale e col tocco', async () => {
  const g = await apri({ telefono: true });
  await g.V((V) => { V.go(5); V.tro('boss0'); V.journey({ reach: 1 }); V.journey({ zone: V.arena().z }); V.place(0, 6); V.sim(4); V.sim(2); });
  const r = await g.V((V) => V.arena());
  assert.equal(r.st, 'fight');
  await g.page.screenshot({ path: '.prove/arena-telefono.png' }).catch(() => {});
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});

test('arena: la prova da Scegli il mondo entra subito e non tocca la partita salvata', async () => {
  const g = await apri();
  await vesper(g, [['solar', 3, 3]]);
  const prima = await g.V(() => ({ save: localStorage.getItem('vesp-save'), rec: localStorage.getItem('vesp-arena-normale') }));
  // to the title, then Scegli il mondo: the trial is there even before the Mother
  await g.page.evaluate(() => { const o = document.getElementById('overlay'); o.innerHTML = '<button data-back>x</button>'; o.classList.remove('hidden'); });
  await clic(g, '[data-back]');
  await clic(g, '[data-worlds]');
  assert.match(await g.page.locator('#overlay').innerText(), /PROVA L'ARENA/);
  await clic(g, '[data-arena-trial]');
  const a = await g.V((V) => Object.assign(V.arena(), { zone: V.s.zone, state: V.s.state, here: V.journey().here, t4: V.arTypes(19) }));
  assert.equal(a.zone, a.z); assert.equal(a.state, 'play'); assert.equal(a.st, 'wait');
  assert.equal(a.here, false, 'dalla prova non si viaggia');
  assert.ok(a.t4.includes('gspider'), 'nella prova ci sono le creature di tutti i pianeti');
  // a round won, then the pause menu ends the trial: nothing saved
  await g.V((V) => { V.place(0, 6); V.sim(4); });
  await vinciRound(g);
  await g.V((V) => V.arPick(0));
  await g.page.keyboard.press('Escape');
  await g.page.evaluate(() => window.dispatchEvent(new Event('sala:termina')));
  const txt = await g.page.locator('#overlay').innerText();
  assert.match(txt, /PROVA/); assert.match(txt, /1 ROUND SUPERATO/);
  const dopo = await g.V(() => ({ save: localStorage.getItem('vesp-save'), rec: localStorage.getItem('vesp-arena-normale') }));
  assert.deepEqual(dopo, prima, 'salvataggio e record restano com\'erano');
  await clic(g, '[data-back]');
  assert.match(await g.page.locator('#overlay').innerText(), /RIPRENDI/);
  assert.deepEqual(g.errori, []);
  await g.chiudi();
});
