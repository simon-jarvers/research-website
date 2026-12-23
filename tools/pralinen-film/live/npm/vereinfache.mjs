// node vereinfache.mjs <in> <out> <share>: fewer triangles, outline and texture seams kept. File: vertex count, triangle count, positions, normals, uv, indices
import { MeshoptSimplifier as M } from 'meshoptimizer';
import fs from 'fs';
await M.ready;
const [, , ein, aus, anteil] = process.argv,
  b = fs.readFileSync(ein),
  a = b.buffer.slice(b.byteOffset, b.byteOffset + b.length),
  [n, f] = new Uint32Array(a, 0, 2),
  P = new Float32Array(a, 8, n * 3),
  A = new Float32Array(a, 8 + n * 12, n * 5),
  I = new Uint32Array(a, 8 + n * 32, f * 3);
const [J, fehler] = M.simplifyWithAttributes(I, P, 3, A, 5, [0.35, 0.35, 0.35, 1.2, 1.2], null, Math.floor(f * +anteil) * 3, 0.012, []),
  K = Uint32Array.from(J),
  [remap, m] = M.compactMesh(K),
  Q = new Float32Array(m * 8);
for (let i = 0; i < remap.length; i++)
  if (remap[i] !== 0xffffffff) {
    Q.set(P.subarray(i * 3, i * 3 + 3), remap[i] * 3);
    Q.set(A.subarray(i * 5, i * 5 + 5), m * 3 + remap[i] * 5);
  }
fs.writeFileSync(
  aus,
  Buffer.concat([Buffer.from(new Uint32Array([m, K.length / 3]).buffer), Buffer.from(Q.buffer), Buffer.from(K.buffer)]),
);
console.log(ein.split('/').pop(), n, f, '->', m, K.length / 3, 'error', fehler.toFixed(4));
