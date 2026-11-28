// Isolates the cost of the strong Lucas step in M5.primality for primes above psi_13 (H2.3).
// Times (a) the full shipped M5.primality(n) and (b) M5.strongLucas(n) alone on the same random primes.
// Usage: node benchmarks/lucas_share.js [outdir]
'use strict';
const fs = require('fs'), path = require('path');
const OUT = process.argv[2] || path.join(__dirname, '..', 'results', 'benchmarks');
const M5 = require('../verification/harness')(['core.js'], { quiet: true });
function rng(seed) { let a = seed >>> 0; return () => { a = (a + 0x6D2B79F5) >>> 0; let t = a; t = Math.imul(t ^ t >>> 15, t | 1); t ^= t + Math.imul(t ^ t >>> 7, t | 61); return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
const r = rng(20261128);
const rb = b => { let x = 1n, i = 1; while (i < b) { const k = Math.min(24, b - i); x = (x << BigInt(k)) | BigInt(Math.floor(r() * (1 << k))); i += k; } return x; };
const now = () => process.hrtime.bigint();
const rows = [['bits', 'inputs', 'median_ns_primality', 'median_ns_strongLucas', 'lucas_share']];
for (const bits of [64, 96, 128, 256, 512, 1024]) {
  const K = bits >= 1024 ? 6 : 20, P = [];
  while (P.length < K) { let c = rb(bits) | 1n; while (!M5.isPrime(c)) c += 2n; if (c.toString(2).length === bits) P.push(c); }
  const time = f => { const ts = []; for (let t = -2; t < 11; t++) { const t0 = now(); for (const p of P) f(p); const dt = Number(now() - t0) / P.length; if (t >= 0) ts.push(dt); } ts.sort((a, b) => a - b); return ts[5]; };
  const full = time(p => M5.primality(p)), luc = time(p => M5.strongLucas(p));
  const above = P[0] >= M5.PSI13;
  rows.push([bits, K, full.toFixed(0), luc.toFixed(0), above ? (luc / full).toFixed(3) : 'n/a (below psi13: Lucas not called)']);
  console.log(rows[rows.length - 1].join(','));
}
fs.writeFileSync(path.join(OUT, 'lucas_share.csv'), rows.map(x => x.join(',')).join('\n') + '\n');
