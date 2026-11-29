// Rebuilds the list of games in README.md from GAMES in index.html.
// Usage: node tools/indice-giochi.mjs
import { read, write, withIndex } from './lib.mjs';
write('README.md', withIndex(read('README.md')));
console.log('README.md: elenco dei giochi aggiornato');
