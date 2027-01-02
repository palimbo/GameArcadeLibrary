// Browser checks of the hall page: search, favourites, latest games, challenge of the day, copy of the progress, people, thumbs and notes, volume and movement, board and weekly challenge.
// Usage: node tools/sala-test.mjs   (screenshots in .prove/)
import fs from 'fs';
import http from 'http';
import path from 'path';
import { createRequire } from 'module';
import { ROOT, at, readGames } from './lib.mjs';
const { chromium } = createRequire(import.meta.url)('playwright');

const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.jpg': 'image/jpeg' };
const srv = http.createServer((q, r) => {
  const f = path.join(ROOT, decodeURIComponent(new URL(q.url, 'http://x').pathname));
  if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); r.end(); return; }
  r.writeHead(200, { 'content-type': TYPES[path.extname(f)] || 'application/octet-stream' }); r.end(fs.readFileSync(f));
}).listen(0, '127.0.0.1');
await new Promise((ok) => srv.once('listening', ok));
const URL_ = `http://127.0.0.1:${srv.address().port}/index.html`;
const b = await chromium.launch();
let bad = 0;
const GIOCHI = readGames(), TOTALE = GIOCHI.length;
const ok = (c, t) => { console.log(`${c ? '✓' : '✗'} ${t}`); if (!c) bad++; };
const errors = [];
async function hall(opts = {}) {
  const c = await b.newContext({ viewport: { width: 1280, height: 900 }, ...opts });
  await c.route(/fonts\./, (r) => r.abort());
  c.setDefaultTimeout(10000);
  const p = await c.newPage();
  p.on('pageerror', (e) => errors.push(e.message));
  await p.goto(URL_);
  return p;
}
const get = (p, k) => p.evaluate((k) => localStorage.getItem(k), k);
const json = async (p, k) => JSON.parse(await get(p, k));
const set = (p, o) => p.evaluate((o) => { for (const k in o) localStorage.setItem(k, o[k]); }, o);
const day = (p, off) => p.evaluate((off) => { const d = new Date(); d.setDate(d.getDate() + off); return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`; }, off);
const shown = (p) => p.locator('.card').count();
const nomi = (p) => p.locator('.card .nome').allInnerTexts();
const quanti = (p) => p.evaluate(() => Number(document.querySelector('#titoloElenco small').textContent));
const cerca = async (p, q) => { await p.fill('#search', q); return nomi(p); };
const apriCopia = async (p) => { await p.click('#apriOpzioni'); await p.click('#apriCopia'); };
fs.mkdirSync(at('.prove'), { recursive: true });

// who is playing: each person has their own progress, and the games know nothing about it
async function provePersone() {
  const u = await hall();
  const tutto = (q) => q.evaluate(() => JSON.stringify(Object.entries(localStorage).sort()));
  const chi = (q) => q.locator('#apriChi').innerText();
  const siede = async (q, nome) => { await q.click('#apriChi'); await q.locator('[data-persona]', { hasText: nome }).click(); await q.waitForSelector('#persone', { state: 'hidden' }); };
  const aggiungi = async (q, nome, piccolo) => { await q.click('#nuovaPersona'); await q.fill('#personaNome', nome); if (piccolo) await q.check('#personaPiccolo'); await q.click('#personaForm [type=submit]'); };
  await set(u, { 'altrosito': 'x', 'altro-sito': 'y', 'serpente-best-facile': '300', 'serpente-best-facile-nome': 'PAP', 'scacchi-prova': 'di papà', 'sala-preferiti': '["dama"]', 'sala-comandi': 'frecce', 'sala-volume': '0.5', 'sala-genere': 'sport' });
  await u.reload();
  ok(await get(u, 'sala-chi') === null && (await chi(u)).includes('Chi gioca?'), 'senza persone non cambia niente');
  await u.click('#apriChi');
  await u.click('[data-modifica]'); await u.fill('#personaNome', 'Papà'); await u.click('#personaForm [type=submit]');
  await aggiungi(u, 'Anna'); await aggiungi(u, 'Ugo', true);
  await u.click('#nuovaPersona'); await u.fill('#personaNome', 'ANNA'); await u.click('#personaForm [type=submit]');
  ok((await u.locator('#personeEsito').innerText()).includes('c\'è già'), 'due persone non possono avere lo stesso nome');
  await u.click('#personaAnnulla');
  await u.screenshot({ path: at('.prove', 'sala-persone.png') });
  await u.click('#chiudiPersone');
  ok((await chi(u)).includes('Papà') && await get(u, 'serpente-best-facile') === '300', 'i progressi di prima restano a chi c\'era');
  await siede(u, 'Anna');
  ok((await chi(u)).includes('Anna') && await get(u, 'serpente-best-facile') === null && await get(u, 'scacchi-prova') === null && await u.locator('#stelle').isHidden() && await quanti(u) === TOTALE, 'chi arriva comincia da capo, nella sala intera');
  ok(await get(u, 'sala-comandi') === 'frecce' && await get(u, 'sala-volume') === '0.5' && await get(u, 'sala-giochi-iniziali') === 'ANN', 'si tiene i comandi e il volume di casa e ha le sue iniziali');
  await set(u, { 'serpente-best-facile': '50', 'scacchi-prova': 'di Anna' });
  await siede(u, 'Papà');
  ok(await get(u, 'serpente-best-facile') === '300' && await get(u, 'serpente-best-facile-nome') === 'PAP' && await get(u, 'scacchi-prova') === 'di papà' && await u.locator('#cats [data-cat="sport"]').getAttribute('aria-pressed') === 'true', 'tornando si ritrova tutto, anche il genere scelto');
  await u.click('#cats [data-cat=""]');
  ok(await get(u, 'altrosito') === 'x' && await get(u, 'altro-sito') === 'y' && await u.evaluate(() => !Object.keys(localStorage).some((k) => k.includes('altro') && k.startsWith('chi:'))), 'la memoria di altri siti non si tocca');
  // a game open in another tab
  const giocoFuori = await u.context().newPage(); await giocoFuori.goto(URL_.replace('index.html', 'games/dama/index.html')); await giocoFuori.waitForTimeout(400);
  await u.click('#apriChi'); await u.locator('[data-persona]', { hasText: 'Anna' }).click(); await u.waitForTimeout(1300);
  ok((await u.locator('#personeEsito').innerText()).includes('altra scheda') && await get(u, 'serpente-best-facile') === '300', 'con un gioco aperto in un\'altra scheda non si cambia persona');
  await giocoFuori.close(); await u.waitForTimeout(200); await u.click('#chiudiPersone');
  // right after a game closed in the hall, and a hall open in another tab
  const u2 = await u.context().newPage(); u2.on('pageerror', (e) => errors.push(e.message)); await u2.goto(URL_); await u.bringToFront();
  await u.click('#novita .mini'); await u.click('#dettagli .play'); await u.waitForSelector('.game-frame'); await u.waitForTimeout(500);
  await u.evaluate(() => postMessage('sala-giochi:chiudi', '*')); await u.waitForSelector('.game-frame', { state: 'detached' });
  await siede(u, 'Anna'); await u2.waitForTimeout(300);
  ok((await chi(u2)).includes('Anna'), 'chiuso il gioco si cambia, e l\'altra scheda della sala segue');
  await u2.close();
  // a move cut short, at every point, is finished at the next opening; a move without room goes back
  const interrotti = await u.evaluate(() => { const c = JSON.parse(localStorage.getItem('sala-chi')); return { P: c.persone.find((x) => x.nome === 'Papà').id, A: c.attivo, prima: Object.entries(localStorage) }; });
  const guasti = [];
  for (const n of [1, 2, 3, 5, 8, 9, 11, 13, 15, 17, 19]) for (const come of ['taglio', 'spazio']) {
    await u.evaluate((prima) => { localStorage.clear(); for (const [k, v] of prima) localStorage.setItem(k, v); }, interrotti.prima);
    await u.reload(); const era = await tutto(u);
    await u.click('#apriChi');
    await u.evaluate(({ n, come }) => {
      // "taglio": from the n-th write on, nothing is written any more (the page was closed); "spazio": the n-th copy fails, as when the room is over
      const set = Storage.prototype.setItem, rem = Storage.prototype.removeItem; let i = 0;
      Storage.prototype.setItem = function (k, v) { i++; if (come === 'taglio' ? i > n : i === n) { if (come === 'taglio') return; throw new DOMException('pieno', 'QuotaExceededError'); } set.call(this, k, v); };
      Storage.prototype.removeItem = function (k) { if (come === 'taglio' && i > n) return; rem.call(this, k); };
    }, { n, come });
    await u.locator('[data-persona]', { hasText: 'Papà' }).click(); await u.waitForTimeout(60);
    const subito = await tutto(u);
    await u.reload();
    const c = JSON.parse(await get(u, 'sala-chi')), papa = c.attivo === interrotti.P, v = await get(u, 'scacchi-prova'), r = await get(u, 'serpente-best-facile');
    const altra = await get(u, `chi:${papa ? interrotti.A : interrotti.P}:scacchi-prova`);
    const bene = !c.passo && v === (papa ? 'di papà' : 'di Anna') && r === (papa ? '300' : '50') && altra === (papa ? 'di Anna' : 'di papà') && await u.evaluate((id) => !Object.keys(localStorage).some((k) => k.startsWith(`chi:${id}:`)), c.attivo);
    if (!bene || (come === 'spazio' && !papa && subito !== era)) guasti.push(`${come} ${n}`);
  }
  ok(!guasti.length, `un cambio interrotto o senza spazio non perde e non mescola niente${guasti.length ? ': ' + guasti.join(', ') : ''}`);
  await u.evaluate((prima) => { localStorage.clear(); for (const [k, v] of prima) localStorage.setItem(k, v); }, interrotti.prima); await u.reload();
  // the copy has everybody
  await apriCopia(u);
  const [sc] = await Promise.all([u.waitForEvent('download'), u.click('#salvaFile')]);
  const tuttaCasa = fs.readFileSync(await sc.path(), 'utf8');
  const w = await hall();
  await set(w, { 'serpente-best-facile': '10' }); await w.reload();
  await apriCopia(w); await w.fill('#testoCopia', tuttaCasa); await w.click('#riprendiTesto');
  ok((await w.locator('#esito').innerText()).includes('Papà, Ugo') && (await w.locator('#apriChi').innerText()).includes('Anna') && await get(w, 'serpente-best-facile') === '50', 'la copia porta tutte le persone su un altro dispositivo');
  await w.click('#chiudiCopia'); await siede(w, 'Papà');
  ok(await get(w, 'serpente-best-facile') === '300' && await get(w, 'scacchi-prova') === 'di papà' && await get(w, 'sala-preferiti') === '["dama"]', 'ognuna con le sue cose');
  const casa1 = await tutto(w); await apriCopia(w); await w.fill('#testoCopia', tuttaCasa); await w.click('#riprendiTesto'); await w.click('#chiudiCopia');
  ok(JSON.parse(await get(w, 'sala-chi')).persone.length === 3 && JSON.stringify(JSON.parse(await tutto(w)).filter(([k]) => !/sfida|settimana/.test(k))) === JSON.stringify(JSON.parse(casa1).filter(([k]) => !/sfida|settimana/.test(k))), 'riprenderla due volte non raddoppia nessuno');
  await u.click('#chiudiCopia'); await siede(u, 'Papà');
  await u.click('#apriChi'); await u.locator('li', { hasText: 'Anna' }).locator('[data-modifica]').click();
  await u.click('#personaElimina'); ok(JSON.parse(await get(u, 'sala-chi')).persone.length === 3, 'per eliminare una persona serve la conferma');
  await u.click('#personaElimina');
  ok(await u.evaluate(() => JSON.parse(localStorage['sala-chi']).persone.length === 2 && !Object.values(localStorage).includes('di Anna') && localStorage['scacchi-prova'] === 'di papà'), 'eliminata una persona spariscono solo le sue cose');
  await u.click('#chiudiPersone');
  // the little ones' door
  const nBimbi = GIOCHI.filter((g) => [].concat(g.cat).includes('bambini')).length;
  for (const [q, tocco] of [[u, false], [await hall({ viewport: { width: 390, height: 760 }, isMobile: true, hasTouch: true }), true]]) {
    const dove = tocco ? 'telefono' : 'computer';
    if (tocco) { await q.tap('#apriChi'); await q.screenshot({ path: at('.prove', 'sala-persone-telefono.png') }); await aggiungi(q, 'Ugo', true); await q.click('#chiudiPersone'); }
    await siede(q, 'Ugo');
    await q.reload();
    ok(await q.locator('#giochini button').count() === nBimbi && !(await q.locator('#search').isVisible()) && !(await q.locator('.elenco').isVisible()) && !(await q.locator('#apriOpzioni').isVisible()) && !(await q.locator('#ingresso').isVisible()), `${dove}: un bambino piccolo trova solo i suoi ${nBimbi} giochi, anche dopo il ricarico`);
    await q.waitForTimeout(400); await q.screenshot({ path: at('.prove', `sala-porta-${dove}.png`) });
    ok(await q.evaluate(() => document.documentElement.scrollWidth <= innerWidth), `${dove}: la porta non scorre di lato`);
    await q.locator('#giochini button').first().click(); await q.waitForSelector('.game-frame'); await q.waitForTimeout(400);
    await q.evaluate(() => postMessage('sala-giochi:chiudi', '*')); await q.waitForSelector('.game-frame', { state: 'detached' });
    ok(await q.locator('#porta').isVisible(), `${dove}: finito il gioco torna alla sua porta`);
    await q.click('#grandi'); await q.waitForTimeout(1700);
    ok(!(await q.locator('#persone').isVisible()), `${dove}: un tocco non basta per uscire`);
    await q.locator('#grandi').scrollIntoViewIfNeeded(); const r = await q.locator('#grandi').boundingBox();
    await q.mouse.move(r.x + 40, r.y + 20); await q.mouse.down(); await q.waitForTimeout(1700); await q.mouse.up();
    ok(await q.locator('#persone').isVisible(), `${dove}: tenendo premuto si apre «Chi gioca?»`);
    await q.locator('[data-persona]').first().click(); await q.waitForSelector('#persone', { state: 'hidden' });
    ok(await q.locator('#search').isVisible() && !(await q.locator('#porta').isVisible()) && await q.locator('#ingresso').isVisible(), `${dove}: e la sala torna intera`);
  }
}
// they run beside the others, in browsers of their own
const persone = provePersone().catch((e) => { ok(false, `chi gioca: ${e.message.split('\n').slice(0, 3).join(' ')}`); });

// ---------- "How was it?" ----------
async function proveComera() {
  const u = await hall({ permissions: ['clipboard-read', 'clipboard-write'] });
  const gioco = async (q, id, secondi) => {
    await q.fill('#search', id.replace(/-/g, ' ')); await q.locator(`.card[data-id="${id}"] .play`).click(); await q.waitForSelector('.game-frame'); await q.waitForTimeout(200);
    await q.evaluate((s) => { const ora = Date.now; Date.now = () => ora() + s * 1000; postMessage('sala-giochi:chiudi', '*'); }, secondi);
    await q.waitForSelector('.game-frame', { state: 'detached' });
  };
  const chiede = (q) => q.locator('#comera').isVisible(), voti = async (q) => JSON.parse(await get(q, 'sala-voti') || '{}');
  await gioco(u, 'dama', 5);
  ok(!(await chiede(u)), 'chiuso subito un gioco, non chiede niente');
  await gioco(u, 'dama', 90);
  ok(await chiede(u) && (await u.locator('#comera').innerText()).includes('Dama'), 'dopo un minuto di gioco chiede com\'era');
  await u.click('#comera [data-pollice="1"]'); await u.fill('#comera input', 'Bella, ma <b>lenta</b> "a Facile"'); await u.press('#comera input', 'Enter');
  ok(!(await chiede(u)) && (await voti(u)).dama.v === 1 && (await voti(u)).dama.t.includes('<b>lenta</b>'), 'pollice e nota si salvano');
  ok((await u.locator('.card[data-id="dama"] .sotto').innerText()).includes('👍'), 'il pollice si vede sotto la copertina');
  await gioco(u, 'dama', 90);
  ok(!(await chiede(u)), 'dello stesso gioco non lo chiede due volte');
  await gioco(u, 'scacchi', 90); await u.click('#comera [data-basta]'); await gioco(u, 'scacchi', 90);
  ok(!(await chiede(u)), 'chi chiude senza rispondere non se lo sente richiedere');
  await gioco(u, 'mancala', 90); await gioco(u, 'reversi', 5);
  ok(!(await chiede(u)), 'aperto un altro gioco, la domanda di prima sparisce');
  await gioco(u, 'tombola', 90); await u.fill('#comera input', 'lunga'); await u.reload();
  ok((await voti(u)).tombola.t === 'lunga', 'una nota scritta e non salvata resta anche ricaricando la pagina');
  await u.evaluate(() => { const v = JSON.parse(localStorage['sala-voti']); delete v.tombola; localStorage['sala-voti'] = JSON.stringify(v); });
  // from the card of a game
  await u.fill('#search', 'filetto'); await u.locator('.card[data-id="filetto"] .apri').click();
  await u.click('#dettagli [data-pollice="-1"]'); await u.fill('#dettagli .voto input', 'troppo difficile'); await u.keyboard.press('Escape');
  await u.waitForSelector('#dettagli', { state: 'hidden' }); await u.waitForTimeout(50);
  ok((await voti(u)).filetto.v === -1 && (await voti(u)).filetto.t === 'troppo difficile', 'si giudica anche dalla scheda, e la nota resta anche chiudendo senza «Salva»');
  await u.fill('#search', '');
  await u.click('#apriOpzioni'); await u.click('#apriGiudizi');
  ok(await u.locator('#listaGiudizi li').count() === 2 && (await u.locator('#listaGiudizi').innerText()).includes('<b>lenta</b>') && (await u.locator('#giudiziInfo').innerText()).includes('👍 1 · 👎 1'), 'l\'elenco ha solo i giochi giudicati');
  await u.screenshot({ path: at('.prove', 'sala-giudizi.png') });
  await u.click('#copiaGiudizi'); await u.waitForFunction(() => document.getElementById('esitoGiudizi').textContent);
  const testo = await u.evaluate(() => navigator.clipboard.readText());
  ok(/👎 Filetto: troppo difficile \(\d\d\/\d\d\/\d{4}, computer\)/.test(testo) && /👍 Dama: Bella/.test(testo) && !/Scacchi/.test(testo), 'il testo da incollare ha giochi, note e giorno');
  await u.click('#listaGiudizi [data-apri="filetto"]'); await u.click('#dettagli [data-pollice="-1"]'); await u.fill('#dettagli .voto input', ''); await u.click('#dettagli .voto [type=submit]'); await u.click('#dettagli .chiudi');
  ok(await u.locator('#listaGiudizi li').count() === 1, 'cambiata idea, l\'elenco segue');
  await u.click('#chiudiGiudizi');
  // switched off
  await u.click('#apriOpzioni'); await u.uncheck('#chiedi'); await u.click('#chiudiOpzioni'); await gioco(u, 'domino', 90);
  ok(!(await chiede(u)), 'spento nelle Opzioni, non chiede più');
  await u.click('#apriOpzioni'); ok(!(await u.isChecked('#chiedi')), 'e l\'opzione resta spenta'); await u.check('#chiedi'); await u.click('#chiudiOpzioni');
  // the copy: the latest judgement of each game stays
  await apriCopia(u); await u.fill('#testoCopia', JSON.stringify({ app: 'sala-giochi', dati: { 'sala-voti': JSON.stringify({ dama: { v: -1, t: 'vecchio', g: '2020-01-01' }, reversi: { v: 1, t: 'nuovo', g: '2026-01-01' }, 'non-esiste': { v: 1 }, tombola: 7 }) } })); await u.click('#riprendiTesto'); await u.click('#chiudiCopia');
  const dopo = await voti(u);
  ok(dopo.dama.v === 1 && dopo.reversi.t === 'nuovo' && !dopo['non-esiste'] && !dopo.tombola, 'nella copia vince il giudizio più recente di ogni gioco');
  // everybody has their own; nothing is asked to the little ones
  const voltiPrima = await get(u, 'sala-voti');
  await u.click('#apriChi'); await u.click('#nuovaPersona'); await u.fill('#personaNome', 'Ugo'); await u.check('#personaPiccolo'); await u.click('#personaForm [type=submit]');
  await u.locator('[data-persona]', { hasText: 'Ugo' }).click(); await u.waitForSelector('#porta');
  await u.locator('#giochini button').first().click(); await u.waitForSelector('.game-frame'); await u.waitForTimeout(200);
  await u.evaluate(() => { const ora = Date.now; Date.now = () => ora() + 90000; postMessage('sala-giochi:chiudi', '*'); }); await u.waitForSelector('.game-frame', { state: 'detached' });
  ok(!(await chiede(u)) && await get(u, 'sala-voti') === null && await u.evaluate((v) => Object.values(localStorage).includes(v), voltiPrima), 'ai bambini piccoli non chiede niente, e ognuno ha i suoi giudizi');
  // on a phone
  const t = await hall({ viewport: { width: 320, height: 640 }, isMobile: true, hasTouch: true });
  await gioco(t, 'dama', 90); await t.waitForTimeout(200);
  const r = await t.locator('#comera').boundingBox();
  ok(r.x >= 0 && r.x + r.width <= 320 && r.y + r.height <= 640 && r.height < 260 && await t.evaluate(() => document.documentElement.scrollWidth <= innerWidth && document.activeElement.tagName !== 'INPUT'), 'sul telefono la domanda sta nello schermo e non apre la tastiera');
  await t.screenshot({ path: at('.prove', 'sala-comera-telefono.png') });
  await t.tap('#comera [data-pollice="1"]');
  ok((await voti(t)).dama.tel === true, 'si segna se si è giocato sul telefono');
}
const comera = proveComera().catch((e) => { ok(false, `com'era: ${e.message.split('\n').slice(0, 3).join(' ')}`); });

// ---------- Volume and movement, once for every game ----------
async function proveSuono() {
  const u = await hall(), opzioni = (q) => q.click('#apriOpzioni'), chiudi = (q) => q.click('#chiudiOpzioni');
  const acceso = (q) => q.locator('#volume [aria-pressed="true"]').innerText();
  // how loud a note sent to "destination" really is
  const forte = (f) => f.evaluate(async () => {
    const c = window.provaC || (window.provaC = new AudioContext()); await c.resume();
    const a = c.createAnalyser(), o = c.createOscillator(), g = c.createGain(); a.fftSize = 2048; g.gain.value = 0.5;
    c.destination.connect(a); o.connect(g).connect(c.destination); o.start(); await new Promise((ok) => setTimeout(ok, 250));
    const d = new Float32Array(2048); a.getFloatTimeDomainData(d); o.stop(); c.destination.disconnect(a);
    return Math.max(...d.map(Math.abs));
  });
  const vicino = (a, b) => Math.abs(a - b) < 0.02;
  await opzioni(u);
  ok(await acceso(u) === 'Pieno' && !(await u.isChecked('#calma')), 'il volume parte pieno e il movimento com\'è');
  await u.click('#volume [data-volume="0.5"]');
  ok(await get(u, 'sala-volume') === '0.5' && await acceso(u) === 'Medio' && vicino(await forte(u), 0.25), 'a metà volume i suoni sono davvero la metà');
  await chiudi(u);
  // inside a game: the choice made in the hall, and the button of the pause
  const apri = async (q, id) => { await q.fill('#search', id.replace(/-/g, ' ')); await q.locator(`.card[data-id="${id}"] .play`).click(); await q.waitForSelector('.game-frame'); const f = q.frameLocator('.game-frame'); await f.locator('#overlay [data-start]').first().click(); return q.frames().at(-1); };
  let f = await apri(u, 'spaccamattoni');
  ok(vicino(await forte(f), 0.25), 'il gioco sente il volume della sala');
  await u.keyboard.press('p'); const v = f.locator('[data-sala-volume]'); await v.waitFor();
  const prima = await v.innerText(); await v.click(); await v.click();
  ok(prima.includes('VOLUME MEDIO') && (await v.innerText()).includes('SILENZIO') && await get(u, 'sala-volume') === '0' && await forte(f) === 0, 'dalla pausa si arriva al silenzio, ed è silenzio vero');
  ok(await f.evaluate(() => { const x = new SpeechSynthesisUtterance('prova'); x.volume = 0.8; speechSynthesis.speak(x); speechSynthesis.cancel(); return x.volume; }) === 0, 'tace anche la voce che legge');
  await u.evaluate(() => postMessage('sala-giochi:chiudi', '*')); await u.waitForSelector('.game-frame', { state: 'detached' });
  await opzioni(u); ok(await acceso(u) === 'Silenzio', 'il volume cambiato in pausa si vede nelle Opzioni');
  await u.screenshot({ path: at('.prove', 'sala-opzioni.png') });
  // less movement: code, style sheets and games
  await u.check('#calma'); await chiudi(u);
  const fermi = (q) => q.evaluate(() => [matchMedia('(prefers-reduced-motion: reduce)').matches, matchMedia('(prefers-reduced-motion: no-preference)').matches, window.SalaCalma, getComputedStyle(document.querySelector('.bulbs')).animationName].join());
  ok(await get(u, 'sala-movimento') === 'meno' && await fermi(u) === 'true,false,true,none', '«Meno movimento» vale per il codice e per gli stili');
  await cerca(u, 'telegrafista'); await u.locator('.card[data-id="telegrafista"] .apri').click();
  ok(/sala è in silenzio/.test(await u.locator('#dettagli .partita').innerText()), 'la scheda di un gioco che serve sentire avvisa del silenzio'); await u.keyboard.press('Escape');
  f = await apri(u, 'spaccamattoni');
  ok(await f.evaluate(() => { let n = 0; matchMedia('(prefers-reduced-motion: reduce)').addEventListener('change', () => n++); window.provaN = () => n; return matchMedia('(prefers-reduced-motion: reduce)').matches && window.SalaCalma; }), 'e vale dentro i giochi');
  await u.evaluate(() => window.SalaPreferenze.muovi(false)); await f.waitForFunction(() => window.provaN() === 1);
  ok(await f.evaluate(() => !window.SalaCalma), 'un gioco aperto segue la scelta');
  await u.context().close();
  // the device asks for less movement: it counts until the hall says otherwise
  const d = await hall({ reducedMotion: 'reduce' });
  await opzioni(d); const era = await fermi(d) === 'true,false,true,none' && await d.isChecked('#calma') && await get(d, 'sala-movimento') === null;
  await d.uncheck('#calma'); await chiudi(d); const mosso = await fermi(d); await d.reload();
  ok(era && /^false,true,false,(?!none)/.test(mosso) && await fermi(d) === mosso, 'senza una scelta vale quella del dispositivo, e in sala si può dire il contrario');
  await d.context().close();
  // on a narrow phone the four levels fit
  const t = await hall({ viewport: { width: 320, height: 640 }, hasTouch: true, isMobile: true });
  await t.tap('#apriOpzioni'); const r = await t.locator('#volume .seg').boundingBox();
  const tagliati = await t.evaluate(() => [...document.querySelectorAll('#volume button')].filter((b) => b.scrollWidth > b.clientWidth || b.getBoundingClientRect().right > b.parentNode.getBoundingClientRect().right + 0.5).length);
  ok(!tagliati && r.x >= 0 && r.x + r.width <= 320 && r.height < 60 && await t.evaluate(() => document.documentElement.scrollWidth <= 320), 'su un telefono stretto i livelli stanno in una riga');
  await t.screenshot({ path: at('.prove', 'sala-opzioni-telefono.png') });
  await t.context().close();
}
const suono = proveSuono().catch((e) => { ok(false, `suono: ${e.message.split('\n').slice(0, 3).join(' ')}`); });

// ---------- Board of the trophies, "almost there", challenge of the week ----------
async function proveBacheca() {
  const u = await hall(), sett = (q = u) => json(q, 'sala-settimana');
  const D = await u.evaluate(() => ({ s: window.SalaTrofei.DATA, f: window.SalaImprese.LIST }));
  const lunedi = await day(u, -((new Date().getDay() + 6) % 7)), chiave = (id) => GIOCHI.find((g) => g.id === id).key;
  ok(await u.locator('#vicini').isHidden(), 'senza record non manca poco a niente');
  await u.click('[data-bacheca]');
  ok((await u.locator('#viciniInfo').innerText()).includes('Segna un record') && await u.locator('#totali b').allInnerTexts().then((l) => l.length === 5 && l.every((x) => x === '0')), 'la bacheca vuota dice come si comincia');
  await u.click('#chiudiBacheca');
  // how close: points, times, the last feat
  const [b, s] = D.s['serpente-best-'], tempo = D.s['corsa-tramonto-best-'], imp = D.f['serpente-best-'] ? 'serpente-best-' : Object.keys(D.f).at(-1), dama = D.f['dama-best-'];
  await set(u, { 'serpente-best-facile': String(b - 1), 'corsa-tramonto-best-normale': String(tempo[0] + 8), 'scacchi-best-facile': '1', 'sala-imprese': JSON.stringify(dama.slice(1).map((f) => `dama-best-:${f.id}`)) });
  await u.evaluate(() => localStorage.removeItem('sala-settimana')); await u.reload();     // as if they were there since before Monday
  const v = await u.locator('#vicini .mini').allInnerTexts();
  ok(v.length === 3 && v.some((x) => /Bronzo: ancora 1 punto a Facile/.test(x)) && v.some((x) => /Bronzo: 8 secondi in meno a Normale/.test(x)) && v.some((x) => x.includes(`Ultima impresa: ${dama[0].desc}`)), 'dice quanto manca: punti, secondi, l\'ultima impresa');
  ok(/ancora 1 punto/.test(v[0]), 'prima quello più vicino');
  await u.click('#vicini [data-bacheca]');
  ok(await u.locator('#viciniLista li').count() === 3 && (await u.locator('#ultime').innerText()).includes(dama.at(-1).name), 'la bacheca li elenca, con le ultime imprese');
  await u.locator('#viciniLista button').first().click();
  ok(await u.locator('#dettagli .traguardi li').count() === 3 + (D.f['serpente-best-'] || []).length && (await u.locator('#dettagli .traguardi').innerText()).includes('in qualsiasi difficoltà'), 'la scheda del gioco dice che cosa chiede ogni traguardo');
  await u.click('#dettagli .chiudi');
  // the album: every trophy and every feat, once
  const somma = await u.evaluate(() => { let t = 0, f = 0; document.querySelectorAll('#album > details > summary').forEach((x) => { x.click(); }); document.querySelectorAll('#album .traguardi i').forEach((i) => { if (i.textContent === '🏅') f++; else t++; }); return [t, f, document.querySelectorAll('#album details details').length]; });
  ok(somma[0] === TOTALE * 3 && somma[1] === Object.values(D.f).flat().length && somma[2] === TOTALE, 'l\'album ha tutti i giochi una volta sola, con tutti i trofei e le imprese');
  await u.screenshot({ path: at('.prove', 'sala-bacheca.png') });
  await u.click('#chiudiBacheca');
  // the week: three different games of the genre, each better than on Monday
  const w0 = await sett(); ok(w0.lun === lunedi && w0.giochi.length === 0 && !w0.fatta, 'la settimana comincia di lunedì, e i record di prima non contano');
  await u.click('#cambiaSettimana'); const w1 = await sett();
  ok(w1.cat !== w0.cat && w1.cambiato && await u.locator('#cambiaSettimana').count() === 0, 'il genere si cambia una volta sola');
  const suoi = await u.evaluate((c) => [...document.querySelectorAll('#settimana [data-vai]')].map((x) => x.dataset.vai).includes(c), w1.cat);
  await u.click('#settimana [data-vai]'); const ids = await u.locator('.card').evaluateAll((l) => l.map((x) => x.dataset.id)); await u.click(`#cats [data-cat="${w1.cat}"]`);
  ok(suoi && ids.length >= 7 && await u.locator('#settimana').isVisible(), '«Vedi i giochi» mostra quelli del genere');
  const segna = async (id, x) => { const g = chiave(id), t = !!D.s[g][3]; await set(u, { [g + 'facile']: String(t ? 1000 - x : x) }); await u.reload(); };
  const liberi = ids.filter((id) => !['serpente', 'corsa-al-tramonto', 'scacchi', 'dama'].includes(id) && !GIOCHI.find((g) => g.id === id).sd);
  await segna(liberi[0], 5); await segna(liberi[0], 9); await segna(liberi[1], 5);
  const w2 = await sett(); ok(w2.giochi.length === 2 && !w2.fatta && (await u.locator('#settimana').innerText()).includes('2 su 3'), 'lo stesso gioco conta una volta');
  await segna(liberi[2], 5); await u.reload();
  const w3 = await sett(); ok(w3.fatta && w3.timbri[w3.cat] === 1 && await u.locator('#settimana.fatta .posti button').count() === 3, 'con tre giochi la sfida è riuscita e il timbro è uno solo');
  await u.locator('#settimana').scrollIntoViewIfNeeded(); await u.screenshot({ path: at('.prove', 'sala-settimana.png') });
  await u.click('.summary [data-bacheca]'); ok(await u.locator('#timbri .got').count() === 1, 'il timbro è sulla tessera'); await u.click('#chiudiBacheca');
  // a new week: another genre, the stamps stay
  await set(u, { 'sala-settimana': JSON.stringify({ ...w3, lun: await day(u, -((new Date().getDay() + 6) % 7) - 7) }) }); await u.reload();
  const w4 = await sett(); ok(w4.cat === w0.cat && !w4.fatta && !w4.giochi.length && w4.timbri[w3.cat] === 1, 'la settimana dopo si ricomincia, e i timbri restano');
  // 24 weeks bring all the genres
  const giro = await u.evaluate(async (n) => { const visti = new Set(), D0 = Date; for (let k = 0; k < n; k++) { const t = D0.now() + k * 7 * 864e5; window.Date = class extends D0 { constructor(...a) { if (a.length) super(...a); else super(t); } static now() { return t; } }; document.dispatchEvent(new Event('visibilitychange')); visti.add(JSON.parse(localStorage['sala-settimana']).cat); } window.Date = D0; return visti.size; }, 24);
  ok(giro === 24, 'in 24 settimane passano tutti i generi');
  // the copy of the progress keeps the higher count of each stamp
  await set(u, { 'sala-settimana': JSON.stringify({ ...w3, timbri: { [w3.cat]: 2, sport: 1 } }) }); await u.reload();
  await apriCopia(u); const [dl] = await Promise.all([u.waitForEvent('download'), u.click('#salvaFile')]);
  const o = await hall(); await set(o, { 'sala-settimana': JSON.stringify({ ...(await sett(o)), timbri: { sport: 3 } }) }); await o.reload();
  await apriCopia(o); await o.setInputFiles('#fileCopia', await dl.path()); await o.waitForFunction(() => /Ripresi/.test(document.getElementById('esito').textContent));
  const c = await sett(o); ok(c.timbri[w3.cat] === (w3.cat === 'sport' ? 3 : 2) && c.timbri.sport === 3 && c.fatta && c.cat === w3.cat && c.giochi.length === 3, 'la copia porta timbri e settimana, senza contarli due volte');
  await o.context().close(); await u.context().close();
  const t = await hall({ viewport: { width: 320, height: 640 }, hasTouch: true, isMobile: true });
  await set(t, { 'serpente-best-facile': String(b - 1), 'spaccamattoni-best-facile': '4990' }); await t.reload();
  await t.tap('.summary [data-bacheca]'); await t.locator('#album summary').first().tap(); await t.locator('#album details details summary').first().tap();
  ok(await t.evaluate(() => { const d = document.getElementById('bacheca'); return document.documentElement.scrollWidth <= 320 && d.scrollWidth <= d.clientWidth; }), 'la bacheca sta in un telefono stretto');
  await t.context().close();
}
const bacheca = proveBacheca().catch((e) => { ok(false, `bacheca: ${e.message.split('\n').slice(0, 3).join(' ')}`); });

const p = await hall();
// favourites
await cerca(p, 'scacchi');
await p.hover('.card[data-id="scacchi"]'); await p.click('.card[data-id="scacchi"] .star');
await p.fill('#search', '');
ok(await p.locator('#stelle [data-apri="scacchi"]').isVisible(), 'il preferito compare nella striscia in cima');
await p.click('[data-filter="preferiti"]');
ok(await shown(p) === 1 && await p.locator('.card [data-star="scacchi"]').isVisible(), 'il filtro Preferiti mostra solo il gioco con la stella');
await p.reload();
ok(await shown(p) === 1, 'il preferito e il filtro restano dopo il ricarico');
await p.click('.card [data-star="scacchi"]');
ok(await shown(p) === 0 && await p.locator('#noresult').isVisible(), 'tolta la stella, il gioco sparisce dai preferiti');
await p.click('[data-filter=""]');
// ---------- Filters: time, age, sound, one hand ----------
{
  const n = () => p.locator('#titoloElenco small').innerText().then(Number), tutti = await n();
  const giochi = await p.evaluate(async () => {
    const t = await (await fetch('index.html')).text();
    return [...t.matchAll(/vita: \{ min: (\d+), eta: (\d+)(, mano: true)?(, audio: true)? \}/g)].map((m) => ({ min: +m[1], eta: +m[2], mano: !!m[3], audio: !!m[4] }));
  });
  const attesi = (f) => giochi.filter(f).length;
  ok(giochi.length === tutti && await p.locator('#vita').isHidden(), 'ogni gioco ha le etichette, e il pannello dei filtri comincia chiuso');
  await p.click('[data-vita-apri]');
  await p.click('[data-vita="tempo:3"]');
  ok(await n() === attesi((g) => g.min <= 3) && await p.locator('#ingresso').isHidden(), `«3 minuti» lascia i giochi brevi (${await n()})`);
  await p.click('[data-vita="tempo:10"]');
  ok(await n() === attesi((g) => g.min <= 10), 'un tempo prende il posto dell\'altro');
  const scritto = Number(await p.locator('[data-vita="mano:una"] small').innerText());
  await p.click('[data-vita="mano:una"]');
  ok(await n() === scritto && scritto === attesi((g) => g.min <= 10 && g.mano), 'il numero sul filtro è quello dei giochi che restano');
  await p.click('[data-vita="eta:8"]'); await p.click('[data-vita="audio:no"]');
  ok(await n() === attesi((g) => g.min <= 10 && g.mano && g.eta === 8 && !g.audio) && /4/.test(await p.locator('[data-vita-apri]').innerText()), `i filtri si sommano (${await n()})`);
  const conFiltri = await n();
  await p.fill('#search', 'scacchi');
  ok(await p.locator('.card[data-id="scacchi"]').count() === 1, 'una ricerca guarda in tutta la sala, anche con i filtri accesi');
  await p.fill('#search', '');
  ok(await n() === conFiltri, 'finita la ricerca i filtri tornano');
  await p.reload(); await p.waitForSelector('.card');
  ok(await n() === conFiltri && await p.locator('#vita').isVisible(), 'ricaricando la pagina i filtri restano, e si vedono');
  await p.click('.card .apri'); ok(/basta una mano/.test(await p.locator('#dettagli .partita').innerText()), 'la scheda del gioco dice durata, età e comandi'); await p.keyboard.press('Escape');
  await p.click('[data-vita=""]');
  ok(await n() === tutti && await p.locator('#ingresso').isVisible(), '«Togli i filtri» rimette tutto');
  await p.click('[data-vita-apri]');
  ok(await p.locator('#vita').isHidden(), 'il pannello si richiude');
}
// random, inside the chosen genre; latest games
await p.click('#cats [data-cat="labirinti"]');
await p.click('#caso');
await p.waitForSelector('.game-frame');
const [primo] = await json(p, 'sala-recenti');
ok(await p.locator(`.card[data-id="${primo}"]`).count() === 1, `«Scegli tu per me» resta nel genere scelto (${primo})`);
await p.evaluate(() => postMessage('sala-giochi:chiudi', '*'));
await p.waitForSelector('.game-frame', { state: 'detached' });
await p.click('#cats [data-cat=""]');
ok(await p.locator(`#recenti [data-gioca="${primo}"]`).isVisible(), 'il gioco aperto compare in «Riprendi»');
// one hall: every game, a few at a time
ok(await shown(p) === 48 && await quanti(p) === TOTALE, `la sala mostra tutti i giochi, 48 alla volta (${TOTALE})`);
await p.click('#altri');
ok(await shown(p) === 96, '«Mostra altri» ne aggiunge 48');
ok(await p.locator('#cats [data-cat="bambini"]').isVisible() && await p.locator('#cats [data-cat="relax"]').isVisible(), 'i generi del Telefonino si vedono subito');
await p.click('[data-scheda="telefonino"]');
const nTel = await quanti(p); await p.reload();
ok(nTel < TOTALE && await quanti(p) === nTel && !(await p.locator('#ingresso').isVisible()), 'la scheda Telefonino restringe l\'elenco e resta dopo il ricarico');
// the search looks everywhere, whatever is chosen, and gives everything back at the end
ok((await cerca(p, 'scacchi'))[0] === 'Scacchi', 'dal Telefonino la ricerca trova anche i giochi arcade');
ok(await p.locator('#cats button').count() < 26, 'i generi contano solo i giochi trovati');
await p.fill('#search', '');
ok(await quanti(p) === nTel, 'svuotata la ricerca torna la scelta di prima');
await p.click('[data-scheda="tutti"]');
for (const [q, atteso] of [['telaio', 'Il Telaio'], ['ruote', 'Ruote Buffe'], ['TÈLAIO', 'Il Telaio'], ['telao', 'Il Telaio'], ['calzini spaiti', 'I Calzini Spaiati'], ['treni', 'Il Treno di Mezzanotte'], ['due giocatori', 'Sfide a Due'], ['matematica', 'Tabelline in Volo'], ['cucina', 'Trattoria di Corsa'], ['senza leggere', 'Il Bagnetto'], ['relx', 'Il Giardino Zen'], ['zucca volante', 'Rampa Volante']]) {
  const l = await cerca(p, q);
  ok(l.includes(atteso), `cercando «${q}» si trova ${atteso} (${l.length} giochi, primo: ${l[0]})`);
}
const senza = [];
for (const g of GIOCHI) { const l = await p.evaluate((t) => { const b = document.getElementById('search'); b.value = t; b.dispatchEvent(new Event('input')); return document.querySelector('.card') && document.querySelector('.card').dataset.id; }, g.title); if (l !== g.id) senza.push(`${g.title} → ${l}`); }
ok(!senza.length, `ogni gioco, cercato per nome, è il primo risultato${senza.length ? ': ' + senza.slice(0, 8).join(', ') : ''}`);
ok(!(await cerca(p, 'qwxzkj')).length && await p.locator('#noresult').isVisible(), 'una parola senza senso non trova niente, e lo dice');
await cerca(p, 'scacchi'); await p.press('#search', 'Enter'); await p.waitForSelector('.game-frame');
ok((await json(p, 'sala-recenti'))[0] === 'scacchi', 'Invio apre il primo trovato');
await p.evaluate(() => postMessage('sala-giochi:chiudi', '*')); await p.waitForSelector('.game-frame', { state: 'detached' });
await p.press('#search', 'Escape');
ok(await quanti(p) === TOTALE && await p.locator('#ingresso').isVisible(), 'Esc svuota la ricerca');
// the card of a game
await p.click('#novita .mini'); 
ok(await p.locator('#dettagli').isVisible() && await p.locator('#dettagli .desc').isVisible(), 'un tocco sulla copertina apre la scheda del gioco');
await p.keyboard.press('Escape');
ok(!(await p.locator('#dettagli').isVisible()), 'Esc chiude la scheda');
await p.click('#novita .mini'); await p.mouse.click(5, 450);
ok(!(await p.locator('#dettagli').isVisible()), 'anche un clic fuori la chiude');
await p.click('#novita .mini'); await p.click('#dettagli .fams button');
ok(!(await p.locator('#dettagli').isVisible()) && await p.locator('#cats [aria-pressed="true"]:not([data-cat=""])').count() === 1, 'il genere nella scheda mostra tutti i suoi giochi');
await p.click('#cats [data-cat=""]');
await p.click('#novita .mini'); await p.click('#dettagli .play'); await p.waitForSelector('.game-frame');
ok(!(await p.locator('#dettagli').isVisible()), '«Gioca» nella scheda apre il gioco');
await p.evaluate(() => postMessage('sala-giochi:chiudi', '*')); await p.waitForSelector('.game-frame', { state: 'detached' });
await p.click('#piccoli [data-vai]');
ok(await p.locator('#titoloElenco').innerText().then((t) => /bambini/i.test(t)), '«Vedi tutti» dei bambini mostra il loro genere');
await p.click('#cats [data-cat="bambini"]');
// challenge of the day
const s0 = await json(p, 'sala-sfida');
await p.click('#cambiaSfida');
const s1 = await json(p, 'sala-sfida');
ok(s1.id !== s0.id && await p.locator('#cambiaSfida').count() === 0, 'la sfida si cambia una volta sola al giorno');
await set(p, { 'sala-sfida': JSON.stringify({ ...s1, serie: 2, ultimo: await day(p, -1), migliore: 2 }) });
// Space Defender (data-sd) keeps its old keys: «chiave-facile» instead of «chiave» + «facile»
const recKey = await p.evaluate(async (id) => { const t = await (await fetch(`games/${id}/index.html`)).text(); return t.match(/data-record="([^"]+)"/)[1] + (/data-sd\b/.test(t) ? '-' : ''); }, s1.id);
await p.reload();
ok(!(await p.locator('#sfida.fatta').count()), 'senza un record nuovo la sfida non è fatta');
await set(p, { [recKey + 'facile']: '77' });
await p.reload();
const s2 = await json(p, 'sala-sfida');
ok(await p.locator('#sfida.fatta').count() === 1 && s2.serie === 3 && s2.migliore === 3, 'un record nuovo compie la sfida e allunga la serie');
await p.reload();
ok((await json(p, 'sala-sfida')).serie === 3, 'la serie conta il giorno una volta sola');
await set(p, { 'sala-sfida': JSON.stringify({ ...s2, ultimo: await day(p, -2) , base: [77, 0, 0] }) });
await p.reload();
ok((await p.locator('#sfida').innerText()).includes('0 giorni'), 'un giorno saltato azzera la serie');

// copy of the progress: file from one browser, merged into another
await set(p, { 'scacchi-prova': 'partita A', 'serpente-best-facile': '500', 'serpente-best-facile-nome': 'AAA', 'serpente-best-normale': '10', 'serpente-best-normale-nome': 'AAA', 'corsa-tramonto-best-facile': '100.5', 'sala-preferiti': '["scacchi"]', 'sala-imprese': '["x:1","x:2"]', 'dama-solo-qui': 'sì' });
await p.reload();
await apriCopia(p);
await p.screenshot({ path: at('.prove', 'sala-copia.png') });
const [dl] = await Promise.all([p.waitForEvent('download'), p.click('#salvaFile')]);
const file = at('.prove', 'copia.json');
await dl.saveAs(file);
ok(JSON.parse(fs.readFileSync(file, 'utf8')).dati['serpente-best-facile'] === '500', `il file scaricato contiene i record (${dl.suggestedFilename()})`);
const q = await hall();
await set(q, { 'scacchi-prova': 'partita B', 'serpente-best-facile': '300', 'serpente-best-facile-nome': 'BBB', 'serpente-best-normale': '90', 'serpente-best-normale-nome': 'BBB', 'corsa-tramonto-best-facile': '200', 'sala-preferiti': '["dama"]', 'sala-imprese': '["x:2","x:3"]' });
await apriCopia(q);
await q.setInputFiles('#fileCopia', file);
await q.waitForFunction(() => document.getElementById('esito').textContent.startsWith('Ripresi'));
ok(await get(q, 'serpente-best-facile') === '500' && await get(q, 'serpente-best-facile-nome') === 'AAA', 'il record migliore della copia entra, con le iniziali');
ok(await get(q, 'serpente-best-normale') === '90' && await get(q, 'serpente-best-normale-nome') === 'BBB', 'il record migliore di qui resta');
ok(await get(q, 'corsa-tramonto-best-facile') === '100.5', 'nei giochi a tempo vince il tempo più basso');
ok((await json(q, 'sala-imprese')).length === 3 && (await json(q, 'sala-preferiti')).length === 2, 'imprese e preferiti si sommano');
ok(await get(q, 'dama-solo-qui') === 'sì' && await get(q, 'scacchi-prova') === 'partita B', 'le partite mancanti entrano, quelle già qui non si toccano');
await q.click('#usaFile');
ok(await get(q, 'scacchi-prova') === 'partita A', '«Usa le partite della copia» le sostituisce');
const primaDi = await q.evaluate(() => JSON.stringify(localStorage));
for (const t of ['', 'ciao', '{}', '{"app":"sala-giochi","dati":[1]}', 'null']) { await q.fill('#testoCopia', t); await q.click('#riprendiTesto'); }
ok(await q.evaluate(() => JSON.stringify(localStorage)) === primaDi && (await q.locator('#esito').innerText()).includes('non è una copia'), 'un testo sbagliato non cambia niente');
await q.fill('#testoCopia', fs.readFileSync(file, 'utf8')); await q.click('#riprendiTesto');
ok((await q.locator('#esito').innerText()).startsWith('Ripresi: 0 record, 0 imprese'), 'si può riprendere anche dal testo, e due volte non cambia niente');
// inside the artifact: files go through the viewer
const r = await hall();
await r.evaluate(() => { window.claude = { use: async () => ({ save: async (x) => { window.salvato = x; } }) }; });
await apriCopia(r); await r.click('#salvaFile');
await r.waitForFunction(() => document.getElementById('esito').textContent === 'File salvato.');
ok(await r.evaluate(() => window.salvato.filename.endsWith('.json') && JSON.parse(window.salvato.data).app === 'sala-giochi'), 'nell\'artefatto il file passa dal salvataggio del visualizzatore');

// phone: no sideways scroll, and pictures to look at
await p.click('#chiudiCopia');
await p.screenshot({ path: at('.prove', 'sala-computer.png') });
const t = await hall({ viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: true });
await set(t, { 'sala-recenti': '["scacchi","dama","serpentone","topo-goloso"]' }); await t.reload();
const y1 = await t.evaluate(() => document.querySelector('.mini').getBoundingClientRect().bottom);
ok(y1 < 844, `sul telefono i primi giochi sono già nella prima schermata (${Math.round(y1)} di 844)`);
ok(await t.evaluate(() => [...document.querySelectorAll('button, a, input')].filter((e) => e.getClientRects().length && getComputedStyle(e).pointerEvents !== 'none').every((e) => e.getBoundingClientRect().height >= 40)), 'sul telefono i pulsanti sono alti almeno 40 punti');
ok(await t.evaluate(() => innerWidth === 390 && document.documentElement.scrollWidth <= 390), 'sul telefono la pagina non scorre di lato');
ok(await t.evaluate(() => [...document.querySelectorAll('.sfida > .cov, .mini .cov, .card .cov')].every((i) => Math.abs(i.clientWidth / i.clientHeight - 16 / 9) < .05)), 'le copertine di sfida e recenti hanno le proporzioni giuste');
await t.screenshot({ path: at('.prove', 'sala-telefono.png'), clip: { x: 0, y: 0, width: 390, height: 1500 }, fullPage: true });
await t.tap('#apriOpzioni'); await t.tap('#apriCopia'); await t.screenshot({ path: at('.prove', 'sala-copia-telefono.png') });
await persone; await comera; await suono; await bacheca;
ok(!errors.length, `nessun errore in pagina${errors.length ? ': ' + errors.join(' | ') : ''}`);
await b.close(); srv.close();
fs.rmSync(file);
console.log(bad ? `${bad} prove non passate` : 'tutte le prove passano');
process.exit(bad ? 1 : 0);
