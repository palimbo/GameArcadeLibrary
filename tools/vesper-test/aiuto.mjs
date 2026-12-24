// Helpers for the automatic tests of Approdo su Vesper: they open the game in a real browser (Playwright, Chromium
// with software WebGL, so they also run on a machine without a graphics card) with the test hook #prova,
// which gives window.VESPER (see the end of src/approdo-su-vesper/js/47-ciclo.js).
import { createRequire } from 'module';
import path from 'path';

const { chromium, devices } = createRequire(import.meta.url)('playwright');
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..', '..');
export const URL_GIOCO = 'file://' + path.join(ROOT, 'games', 'approdo-su-vesper', 'index.html') + '#prova';
const ARGS = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'];

let browser = null;
export async function browserCondiviso() { return (browser ||= await chromium.launch({ args: ARGS })); }
export async function chiudiBrowser() { if (browser) await browser.close(); browser = null; }

// opens the game and starts a new game; telefono: a phone in portrait, played by touch
// the games still open: a test that fails before its chiudi() would leave its game running (and eating the CPU
// of the next tests), so apri() closes them first
const aperti = new Set();
export async function apri({ telefono = false } = {}) {
  const b = await browserCondiviso();
  for (const c of aperti) await c.close().catch(() => {});
  aperti.clear();
  const ctx = await b.newContext(telefono ? { ...devices['Pixel 7'], deviceScaleFactor: 1 } : { viewport: { width: 1280, height: 720 } });
  aperti.add(ctx);
  const page = await ctx.newPage();
  const errori = [];
  page.on('pageerror', (e) => errori.push(e.message));
  page.on('console', (m) => { if (m.type() === 'error' && !/Fetch API cannot load file|ERR_FILE_NOT_FOUND/.test(m.text())) errori.push(m.text()); });
  await page.goto(URL_GIOCO);
  const start = page.locator('[data-start]').first();
  await start.waitFor({ timeout: 20000 }).catch((e) => { throw new Error('il gioco non si è aperto' + (errori.length ? ': ' + errori.join(' | ') : '') + ' (' + e.message.split('\n')[0] + ')'); });
  if (telefono) await start.tap(); else await start.click();
  await page.waitForFunction(() => window.VESPER && window.VESPER.s.state === 'play');
  // V(fn, arg): runs fn(window.VESPER, arg) in the page and gives back its result
  const V = (fn, arg) => page.evaluate(([src, a]) => (0, eval)('(' + src + ')')(window.VESPER, a), [fn.toString(), arg]);
  return { page, V, errori, chiudi: () => { aperti.delete(ctx); return ctx.close(); } };
}

// walks for sec seconds of game time holding a key (w = forward, along the camera)
export async function cammina(g, sec, key = 'w') {
  await g.page.keyboard.down(key);
  await g.V((V, s) => V.sim(s), sec);
  await g.page.keyboard.up(key);
}

// the open planet, as after the first two missions, with a lot of minerals and in daylight
export async function vesper(g, base = []) {
  await g.V((V, base) => {
    V.go(5); V.ow([0, 1]);
    for (const [t, x, z, r, o] of base) V.build(t, x, z, r || 0, o);
    V.ow([0, 1]); V.give2({ fe: 60, cu: 60, qz: 60, ic: 60, ti: 20, am: 20 }); V.day(0.3);
  }, base);
}
