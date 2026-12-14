// Packs the rigs exported from Blender into a compact binary (base64) for the game.
// Per rig: u8 bones, u8 palette, u16 verts, u16 blended verts, u16 tris, f32 scale,
// palette (r, g, b, emission*40: u8 each), vertices (p0 i16x3, normal i8x3, palette u8, bones u8 (b0<<4|b1), weight u8, ao u8,
// then p1 i16x3 for the blended ones, which come first), indices u16x3.
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';
const D = path.join(path.dirname(fileURLToPath(import.meta.url)), '..', '..', '.prove', 'vesper-modelli') + '/';
const names = process.argv.slice(2);
const out = {};
let total = 0;
for (const name of names) {
  const r = JSON.parse(fs.readFileSync(D + name + '.json', 'utf8'));
  // blended vertices first
  const order = r.v.map((v, i) => i).sort((a, b) => (r.v[a].w < 0.999 ? 0 : 1) - (r.v[b].w < 0.999 ? 0 : 1) || a - b);
  const remap = new Map(order.map((o, i) => [o, i]));
  const V = order.map((i) => r.v[i]);
  const nb = V.filter((v) => v.w < 0.999).length;
  let sc = 0; for (const v of V) for (const k of [...v.p0, ...v.p1]) sc = Math.max(sc, Math.abs(k));
  sc *= 1.0001;
  if (r.bones.length > 16 || r.pal.length > 255 || V.length > 65535) throw new Error(name + ': too big');
  const size = 12 + r.pal.length * 4 + V.length * 13 + nb * 6 + r.t.length * 6;
  const buf = Buffer.alloc(size); let o = 0;
  buf.writeUInt8(r.bones.length, o++); buf.writeUInt8(r.pal.length, o++);
  buf.writeUInt16LE(V.length, o); o += 2; buf.writeUInt16LE(nb, o); o += 2; buf.writeUInt16LE(r.t.length, o); o += 2; buf.writeFloatLE(sc, o); o += 4;
  for (const p of r.pal) { for (let k = 0; k < 3; k++) buf.writeUInt8(Math.round(p[k] * 255), o++); buf.writeUInt8(Math.min(255, Math.round(p[3] * 40)), o++); }
  const q = (x) => Math.max(-32767, Math.min(32767, Math.round((x / sc) * 32767)));
  const qn = (x) => Math.max(-127, Math.min(127, Math.round(x * 127)));
  for (const v of V) {
    for (let k = 0; k < 3; k++) { buf.writeInt16LE(q(v.p0[k]), o); o += 2; }
    for (let k = 0; k < 3; k++) buf.writeInt8(qn(v.n[k]), o++);
    buf.writeUInt8(v.c, o++); buf.writeUInt8((v.b[0] << 4) | v.b[1], o++);
    buf.writeUInt8(Math.round(v.w * 255), o++); buf.writeUInt8(Math.round(Math.max(0, Math.min(1, v.ao)) * 255), o++);
  }
  for (let i = 0; i < nb; i++) for (let k = 0; k < 3; k++) { buf.writeInt16LE(q(V[i].p1[k]), o); o += 2; }
  for (const t of r.t) for (const k of t) { buf.writeUInt16LE(remap.get(k), o); o += 2; }
  if (o !== size) throw new Error('size mismatch');
  out[name] = buf.toString('base64'); total += out[name].length;
  console.log(name, 'bones', r.bones.join(','), 'verts', V.length, 'blend', nb, 'tris', r.t.length, 'b64', out[name].length);
}
fs.writeFileSync(D + 'modelli.json', JSON.stringify(out));
console.log('total base64', total);
