// Shared helpers for the repository tools: where things are and how to read the list of games.
import fs from 'fs';
import path from 'path';

export const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
export const at = (...p) => path.join(ROOT, ...p);
export const read = (...p) => fs.readFileSync(at(...p), 'utf8');
export const write = (p, text) => { fs.mkdirSync(path.dirname(at(p)), { recursive: true }); fs.writeFileSync(at(p), text); };

const STR = '"((?:[^"\\\\]|\\\\.)*)"';
const unq = (s) => JSON.parse(`"${s}"`);

// The games as listed in GAMES in index.html (the hall's order: newest first).
export function readGames(html = read('index.html')) {
  const re = new RegExp(`\\{ id: ${STR}, title: ${STR}, genre: ${STR}, cat: (\\[[^\\]]*\\]), hue: ${STR}(, badge: ${STR})?(, featured: true)?,[\\s\\S]*?rec: \\{ key: ${STR}`, 'g');
  return [...html.matchAll(re)].map((m) => ({
    id: unq(m[1]), title: unq(m[2]), genre: unq(m[3]), cat: JSON.parse(m[4]), hue: m[5],
    badge: m[7] ? unq(m[7]) : '', featured: !!m[8], key: unq(m[9]),
  }));
}

// The genre families (CATS in index.html), in their order.
export function readCats(html = read('index.html')) {
  const block = html.slice(html.indexOf('const CATS = {'), html.indexOf('};', html.indexOf('const CATS = {')));
  return [...block.matchAll(/(\w+): \{ name: "([^"]+)", icon: "([^"]+)" \}/g)].map((m) => ({ id: m[1], name: m[2], icon: m[3] }));
}

// The list of games in README.md, between two markers, rebuilt from index.html:
// one table per family, each game under its main (first) family, linked to its folder.
export const INDEX_START = '<!-- elenco-giochi: generato da tools/indice-giochi.mjs, non modificare a mano -->';
export const INDEX_END = '<!-- fine elenco-giochi -->';
export function buildIndex(games = readGames(), cats = readCats()) {
  const esc = (s) => s.replace(/\|/g, '\\|');
  const parts = [];
  for (const c of cats) {
    const list = games.filter((g) => g.cat[0] === c.id).sort((a, b) => a.title.localeCompare(b.title, 'it'));
    if (!list.length) continue;
    parts.push(`### ${c.icon} ${c.name} (${list.length})\n\n| Gioco | Genere |\n| --- | --- |\n` +
      list.map((g) => `| [${esc(g.title)}](games/${g.id}/) | ${esc(g.genre)} |`).join('\n'));
  }
  return `${INDEX_START}\n\n${parts.join('\n\n')}\n\n${INDEX_END}`;
}
export function withIndex(readme, index = buildIndex()) {
  const a = readme.indexOf(INDEX_START), b = readme.indexOf(INDEX_END);
  if (a < 0 || b < 0) throw new Error('README.md: elenco-giochi markers not found');
  return readme.slice(0, a) + index + readme.slice(b + INDEX_END.length);
}

// Trophy thresholds and feats by record key, as written in shared/trofei.js and shared/imprese.js.
export function readTrophies(js = read('shared/trofei.js')) {
  return Object.fromEntries([...js.matchAll(/^    "([^"]+)": (\[[^\]]*\])/gm)].map((m) => [m[1], m[2]]));
}
export function readFeats(js = read('shared/imprese.js')) {
  const out = {};
  for (const m of js.matchAll(/^    "([^"]+)": \[[^\n]*\n((?:      \{[^\n]*\n)*)    \],/gm))
    out[m[1]] = [...m[2].matchAll(/\{ id: "([^"]+)"/g)].map((f) => f[1]);
  return out;
}

// The numbers written in the hall's header and in README.md, recomputed from the data.
export function syncCounts(html, readme, games = readGames(html), feats = readFeats()) {
  const n = games.length, fe = Object.values(feats);
  html = html.replace(/<b>\d+ giochi arcade<\/b>/, `<b>${n} giochi arcade</b>`);
  readme = readme.replace(/tutti i \d+ giochi/, `tutti i ${n} giochi`).replace(/\(su \d+\)/, `(su ${n * 3})`)
    .replace(/le \d+ imprese di \d+ giochi/, `le ${fe.flat().length} imprese di ${fe.length} giochi`);
  return { html, readme };
}
