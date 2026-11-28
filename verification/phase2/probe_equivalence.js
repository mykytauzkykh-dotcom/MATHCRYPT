// Phase 2: behavioural comparison of a mutated source tree against the reference tree on a targeted domain.
// Compares COMPLETE outputs (all fields, step texts, thrown error class and message).
// Usage: node probe_equivalence.js <refdir> <mutdir> <probe> [maxDiffs]
// Prints one JSON line: {probe, n, diffs:[{input, ref, mut, fields}], refMs, mutMs}
'use strict';
const path = require('path');
const load = require(path.join(__dirname, '..', 'harness'));
const [refdir, mutdir, probe, maxD = '5'] = process.argv.slice(2);
const FILES = ['core.js', 'adv.js', 'm6.js'];
const R = load(FILES, { quiet: true, dir: refdir }), M = load(FILES, { quiet: true, dir: mutdir });
const ser = v => JSON.stringify(v, (k, x) => typeof x === 'bigint' ? x.toString() + 'n' : x instanceof Map ? [...x] : x);
function call(f) { try { return { v: f() }; } catch (e) { return { err: e.constructor.name, msg: e.message }; } }
function fieldsDiff(a, b) {
  if (a.err || b.err) return ['<exception>'];
  if (a.v === null || b.v === null || typeof a.v !== 'object' || typeof b.v !== 'object') return ['<value>'];
  const ks = new Set([...Object.keys(a.v), ...Object.keys(b.v)]);
  return [...ks].filter(k => ser(a.v[k]) !== ser(b.v[k]));
}
let s = 20261128 >>> 0;
const rnd = () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
const rbig = bits => { let x = 0n; for (let i = 0; i < bits; i += 30) x = (x << 30n) | BigInt(Math.floor(rnd() * 2 ** 30)); return x & ((1n << BigInt(bits)) - 1n) | (1n << BigInt(bits - 1)); };
const smallPrimes = lim => { const sv = new Uint8Array(lim + 1), p = []; for (let i = 2; i <= lim; i++) if (!sv[i]) { p.push(i); for (let j = i * i; j <= lim; j += i) sv[j] = 1; } return p; };

const P = {
  crt: function* () {
    for (let m1 = 1n; m1 <= 12n; m1++) for (let m2 = 1n; m2 <= 12n; m2++) for (let r1 = 0n; r1 < m1; r1++) for (let r2 = 0n; r2 < m2; r2++)
      yield [`crt(${r1},${m1};${r2},${m2})`, X => X.crtSolve([{ r: r1, m: m1 }, { r: r2, m: m2 }])];
    for (let i = 0; i < 5000; i++) { const e = [0, 1, 2].map(() => { const m = BigInt(1 + Math.floor(rnd() * 30)); return { r: BigInt(Math.floor(rnd() * 60) - 30), m }; });
      yield [`crt(${e.map(q => q.r + ',' + q.m).join(';')})`, X => X.crtSolve(e)]; }
  },
  strongLucas: function* () { for (let n = 0n; n <= 200000n; n++) yield [`strongLucas(${n})`, X => X.strongLucas(n)]; },
  primality: function* () {
    for (let n = 0n; n <= 200000n; n++) yield [`primality(${n})`, X => (r => ({ prime: r.prime, certainty: r.certainty, method: r.method }))(X.primality(n))];
    for (let i = 0; i < 4000; i++) { const n = rbig(40 + Math.floor(rnd() * 120)) | 1n; yield [`primality(${n})`, X => (r => ({ prime: r.prime, certainty: r.certainty, method: r.method }))(X.primality(n))]; }
  },
  factor: function* () {
    const pr = smallPrimes(10000000).filter(p => p > 100000);
    for (let n = 1n; n <= 30000n; n++) yield [`factorBig(${n})`, X => X.factorBig(n)];
    for (let i = 0; i < pr.length && i < 60000; i += 20) { const p = BigInt(pr[i]); yield [`factorBig(${p})`, X => X.factorBig(p)]; }
    for (let i = 0; i < 400; i++) { const p = BigInt(pr[i * 7]); yield [`factorBig(${p}^2)`, X => X.factorBig(p * p)]; }
    for (let i = 0; i < 1500; i++) { const p = BigInt(pr[Math.floor(rnd() * pr.length)]), q = BigInt(pr[Math.floor(rnd() * pr.length)]);
      yield [`factorBig(${p}*${q})`, X => X.factorBig(p * q)]; }
  },
  pell: function* () { for (let D = 2n; D <= 3000n; D++) yield [`pellSolve(${D})`, X => X.pellSolve(D, 300000, 20000)]; },
  isqrt: function* () {
    for (let n = -3n; n <= 100000n; n++) yield [`isqrt(${n})`, X => X.isqrt(n)];
    for (let i = 0; i < 3000; i++) { const n = rbig(2 + Math.floor(rnd() * 6000)); yield [`isqrt(rand ${i})`, X => X.isqrt(n)]; }
    for (let i = 0; i < 500; i++) { const r = rbig(2 + Math.floor(rnd() * 3000)); for (const n of [r * r - 1n, r * r, r * r + 1n]) yield [`isqrt(r^2 ${i})`, X => X.isqrt(n)]; }
  },
  jacobi: function* () { for (let a = -60n; a <= 60n; a++) for (let n = -5n; n <= 300n; n++) yield [`jacobi(${a},${n})`, X => X.jacobi(a, n)]; },
  modinv: function* () { for (let a = -60n; a <= 60n; a++) for (let m = -3n; m <= 40n; m++) yield [`modinv(${a},${m})`, X => X.modinv(a, m)]; },
};
const diffs = []; let n = 0, tr = 0, tm = 0;
const now = () => Number(process.hrtime.bigint()) / 1e6;
for (const [label, f] of P[probe]()) {
  n++;
  let t = now(); const a = call(() => f(R)); tr += now() - t;
  t = now(); const b = call(() => f(M)); tm += now() - t;
  if (ser(a) !== ser(b)) { diffs.push({ input: label, ref: ser(a).slice(0, 200), mut: ser(b).slice(0, 200), fields: fieldsDiff(a, b) }); if (diffs.length >= +maxD) break; }
}
console.log(JSON.stringify({ probe, n, diffs, refMs: Math.round(tr), mutMs: Math.round(tm) }));
