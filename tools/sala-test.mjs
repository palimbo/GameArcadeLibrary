// Browser checks of the hall page: favourites, latest games, challenge of the day, copy of the progress.
// Usage: node tools/sala-test.mjs   (screenshots in .prove/)
import fs from 'fs';
import http from 'http';
import path from 'path';
import { createRequire } from 'module';
import { ROOT, at } from './lib.mjs';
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
const ok = (c, t) => { console.log(`${c ? '✓' : '✗'} ${t}`); if (!c) bad++; };
const errors = [];
async function hall(opts = {}) {
  const c = await b.newContext({ viewport: { width: 1280, height: 900 }, ...opts });
  await c.route(/fonts\./, (r) => r.abort());
  const p = await c.newPage();
  p.on('pageerror', (e) => errors.push(e.message));
  await p.goto(URL_);
  return p;
}
const get = (p, k) => p.evaluate((k) => localStorage.getItem(k), k);
const json = async (p, k) => JSON.parse(await get(p, k));
const set = (p, o) => p.evaluate((o) => { for (const k in o) localStorage.setItem(k, o[k]); }, o);
const day = (p, off) => p.evaluate((off) => { const d = new Date(); d.setDate(d.getDate() + off); return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`; }, off);
const shown = (p) => p.locator('.card:not(.hidden):not(.nomatch)').count();
fs.mkdirSync(at('.prove'), { recursive: true });

const p = await hall();
// favourites
await p.click('[data-star="scacchi"]');
await p.click('[data-filter="preferiti"]');
ok(await shown(p) === 1 && await p.locator('[data-star="scacchi"]').isVisible(), 'il filtro Preferiti mostra solo il gioco con la stella');
await p.reload();
ok(await shown(p) === 1, 'il preferito e il filtro restano dopo il ricarico');
await p.click('[data-star="scacchi"]');
ok(await shown(p) === 0 && await p.locator('#noresult').isVisible(), 'tolta la stella, il gioco sparisce dai preferiti');
await p.click('[data-filter=""]');
// random, inside the chosen genre; latest games
await p.click('#cats [data-cat="labirinti"]');
await p.click('#caso');
await p.waitForSelector('.game-frame');
const [primo] = await json(p, 'sala-recenti');
ok(await p.locator(`.card:not(.nomatch) [data-star="${primo}"]`).count() === 1, `«Scegli tu per me» resta nel genere scelto (${primo})`);
await p.evaluate(() => postMessage('sala-giochi:chiudi', '*'));
await p.waitForSelector('.game-frame', { state: 'detached' });
ok(await p.locator(`#recenti [data-gioca="${primo}"]`).isVisible(), 'il gioco aperto compare fra i recenti');
await p.click('#cats [data-cat=""]');
// challenge of the day
const s0 = await json(p, 'sala-sfida');
await p.click('#cambiaSfida');
const s1 = await json(p, 'sala-sfida');
ok(s1.id !== s0.id && await p.locator('#cambiaSfida').count() === 0, 'la sfida si cambia una volta sola al giorno');
await set(p, { 'sala-sfida': JSON.stringify({ ...s1, serie: 2, ultimo: await day(p, -1), migliore: 2 }) });
const recKey = await p.evaluate(async (id) => (await (await fetch(`games/${id}/index.html`)).text()).match(/data-record="([^"]+)"/)[1], s1.id);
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
await set(p, { 'scacchi-prova': 'partita A', 'serpente-best-facile': '500', 'serpente-best-facile-nome': 'AAA', 'serpente-best-normale': '10', 'serpente-best-normale-nome': 'AAA', 'corsa-tramonto-best-facile': '100.5', 'sala-preferiti': '["scacchi"]', 'sala-imprese': '["x:1","x:2"]', 'solo-qui': 'sì' });
await p.reload();
await p.click('#apriCopia');
await p.screenshot({ path: at('.prove', 'sala-copia.png') });
const [dl] = await Promise.all([p.waitForEvent('download'), p.click('#salvaFile')]);
const file = at('.prove', 'copia.json');
await dl.saveAs(file);
ok(JSON.parse(fs.readFileSync(file, 'utf8')).dati['serpente-best-facile'] === '500', `il file scaricato contiene i record (${dl.suggestedFilename()})`);
const q = await hall();
await set(q, { 'scacchi-prova': 'partita B', 'serpente-best-facile': '300', 'serpente-best-facile-nome': 'BBB', 'serpente-best-normale': '90', 'serpente-best-normale-nome': 'BBB', 'corsa-tramonto-best-facile': '200', 'sala-preferiti': '["dama"]', 'sala-imprese': '["x:2","x:3"]' });
await q.click('#apriCopia');
await q.setInputFiles('#fileCopia', file);
await q.waitForFunction(() => document.getElementById('esito').textContent.startsWith('Ripresi'));
ok(await get(q, 'serpente-best-facile') === '500' && await get(q, 'serpente-best-facile-nome') === 'AAA', 'il record migliore della copia entra, con le iniziali');
ok(await get(q, 'serpente-best-normale') === '90' && await get(q, 'serpente-best-normale-nome') === 'BBB', 'il record migliore di qui resta');
ok(await get(q, 'corsa-tramonto-best-facile') === '100.5', 'nei giochi a tempo vince il tempo più basso');
ok((await json(q, 'sala-imprese')).length === 3 && (await json(q, 'sala-preferiti')).length === 2, 'imprese e preferiti si sommano');
ok(await get(q, 'solo-qui') === 'sì' && await get(q, 'scacchi-prova') === 'partita B', 'le partite mancanti entrano, quelle già qui non si toccano');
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
await r.click('#apriCopia'); await r.click('#salvaFile');
await r.waitForFunction(() => document.getElementById('esito').textContent === 'File salvato.');
ok(await r.evaluate(() => window.salvato.filename.endsWith('.json') && JSON.parse(window.salvato.data).app === 'sala-giochi'), 'nell\'artefatto il file passa dal salvataggio del visualizzatore');

// phone: no sideways scroll, and pictures to look at
await p.click('#chiudiCopia');
await p.screenshot({ path: at('.prove', 'sala-computer.png') });
const t = await hall({ viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: true });
await set(t, { 'sala-recenti': '["scacchi","dama","serpentone","topo-goloso"]' }); await t.reload();
ok(await t.evaluate(() => innerWidth === 390 && document.documentElement.scrollWidth <= 390), 'sul telefono la pagina non scorre di lato');
ok(await t.evaluate(() => [...document.querySelectorAll('.sfida > img, .mini img')].every((i) => Math.abs(i.clientWidth / i.clientHeight - 16 / 9) < .05)), 'le copertine di sfida e recenti hanno le proporzioni giuste');
await t.screenshot({ path: at('.prove', 'sala-telefono.png'), clip: { x: 0, y: 0, width: 390, height: 1500 }, fullPage: true });
await t.tap('#apriCopia'); await t.screenshot({ path: at('.prove', 'sala-copia-telefono.png') });
ok(!errors.length, `nessun errore in pagina${errors.length ? ': ' + errors.join(' | ') : ''}`);
await b.close(); srv.close();
fs.rmSync(file);
console.log(bad ? `${bad} prove non passate` : 'tutte le prove passano');
process.exit(bad ? 1 : 0);
