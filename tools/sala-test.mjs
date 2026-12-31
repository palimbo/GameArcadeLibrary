// Browser checks of the hall page: favourites, latest games, challenge of the day, copy of the progress.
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
ok(!errors.length, `nessun errore in pagina${errors.length ? ': ' + errors.join(' | ') : ''}`);
await b.close(); srv.close();
fs.rmSync(file);
console.log(bad ? `${bad} prove non passate` : 'tutte le prove passano');
process.exit(bad ? 1 : 0);
