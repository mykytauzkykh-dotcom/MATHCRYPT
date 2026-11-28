// MATHCRYPT 7.0 — computational complexity experiment (Recommendation 5 / RQ2).
// Times the shipped functions (source/modules via verification/harness.js) and separately counts
// operations with instrumented copies that must return identical results (asserted).
// Usage: node benchmarks/complexity.js [--quick] [outdir]
'use strict';
const fs = require('fs'), os = require('os'), path = require('path');
const { Worker } = require('worker_threads');
const QUICK = process.argv.includes('--quick');
const OUT = process.argv.filter(a => !a.startsWith('--'))[2] || path.join(__dirname, '..', 'results', 'benchmarks');
fs.mkdirSync(OUT, { recursive: true });
const M5 = require('../verification/harness')(['core.js', 'adv.js', 'm6.js'], { quiet: true });
const SEED = 20261128;
function rng(seed) { let a = seed >>> 0; return () => { a = (a + 0x6D2B79F5) >>> 0; let t = a; t = Math.imul(t ^ t >>> 15, t | 1); t ^= t + Math.imul(t ^ t >>> 7, t | 61); return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
function rbits(r, bits) { let x = 1n, i = 1; while (i < bits) { const k = Math.min(24, bits - i); x = (x << BigInt(k)) | BigInt(Math.floor(r() * (1 << k))); i += k; } return x; } // exactly `bits` bits
const blen = x => x === 0n ? 0 : x.toString(2).length;
const now = () => process.hrtime.bigint();

// ---------- instrumented copies (operation counts + bit-cost model) ----------
// Bit-cost model (schoolbook): division of A by B costs len(B)*(len(A)-len(B)+1); product A*B costs len(A)*len(B);
// reduction of a product modulo m is charged as a division. This is a MODEL, not a measurement.
function gcdCount(a, b) { a = a < 0n ? -a : a; b = b < 0n ? -b : b; let it = 0, bit = 0;
  while (b) { const la = blen(a), lb = blen(b); bit += lb * Math.max(1, la - lb + 1); [a, b] = [b, a % b]; it++; } return { v: a, ops: it, bitops: bit }; }
function xgcdCount(a, b) { let or = a, r = b, os = 1n, s = 0n, ot = 0n, t = 1n, it = 0, bit = 0;
  while (r !== 0n) { const lo = blen(or < 0n ? -or : or), lr = blen(r < 0n ? -r : r), d = or / r, ld = blen(d < 0n ? -d : d);
    bit += lr * Math.max(1, lo - lr + 1) + ld * (blen(s < 0n ? -s : s) + blen(t < 0n ? -t : t) + 2);
    [or, r] = [r, or - d * r]; [os, s] = [s, os - d * s]; [ot, t] = [t, ot - d * t]; it++; }
  return { v: or < 0n ? -or : or, ops: it, bitops: bit }; }
function modpowCount(b, e, m) { let r = 1n, mul = 0, bit = 0; const k = blen(m); b %= m;
  while (e > 0n) { if (e & 1n) { r = r * b % m; mul++; bit += 2 * k * k; } b = b * b % m; mul++; bit += 2 * k * k; e >>= 1n; }
  return { v: r, ops: mul, bitops: bit }; }
const SP = [2n, 3n, 5n, 7n, 11n, 13n, 17n, 19n, 23n, 29n, 31n, 37n, 41n];
function mrCount(n) { // counts modular multiplications of the 13 Miller-Rabin rounds only (not the Lucas step)
  let mul = 0; const k = blen(n); for (const p of SP) { if (n === p) return { v: true, ops: 0, bitops: 0 }; if (n % p === 0n) return { v: false, ops: 0, bitops: 0 }; }
  let d = n - 1n, s = 0; while (!(d & 1n)) { d >>= 1n; s++; }
  for (const a of SP) { const r = modpowCount(a, d, n); mul += r.ops; let x = r.v; if (x === 1n || x === n - 1n) continue; let c = false;
    for (let i = 1; i < s; i++) { x = x * x % n; mul++; if (x === n - 1n) { c = true; break; } } if (!c) return { v: false, ops: mul, bitops: 2 * mul * k * k }; }
  return { v: true, ops: mul, bitops: 2 * mul * k * k }; }

// ---------- inputs ----------
const BITS = QUICK ? [8, 32, 128, 512] : [8, 16, 32, 64, 128, 256, 512, 1024, 2048];
// fewer inputs/trials for the largest sizes to keep the run under ~15 min on a laptop-class CPU
const NINf = b => QUICK ? 20 : b >= 2048 ? 10 : b >= 1024 ? 20 : b >= 512 ? 50 : 100;
const TRIALSf = b => QUICK ? 7 : b >= 1024 ? 11 : 31, WARM = QUICK ? 2 : 3;
function nextPrime(r, bits) { for (;;) { let c = rbits(r, bits) | 1n; for (let g = 0; g < 20000; g++, c += 2n) { if (blen(c) !== bits) break; if (M5.isPrime(c)) return c; } } }
const tasks = {
  euclid_gcd: { f: (a, b) => M5.gcd(a, b), cnt: gcdCount, gen: (r, n) => [rbits(r, n), rbits(r, n)], theory: 'Iterations O(n) (Lamé: ≤ log_φ(min)+O(1) ≈ 1.44·n); bit complexity O(n²) with schoolbook division' },
  extended_euclid: { f: (a, b) => M5.xgcd(a, b).g, cnt: xgcdCount, gen: (r, n) => [rbits(r, n), rbits(r, n)], theory: 'Iterations O(n); bit complexity O(n²) with schoolbook arithmetic' },
  modpow: { f: (b, e, m) => M5.modpow(b, e, m), cnt: modpowCount, gen: (r, n) => [rbits(r, n), rbits(r, n), rbits(r, n) | 1n], theory: '≤ 2n modular multiplications (square-and-multiply, ≈1.5n on average); bit complexity O(n³) schoolbook, O(n^(2+log₂3−1))… depends on multiplication algorithm' },
  miller_rabin_prime: { f: n => M5.isPrime(n), cnt: mrCount, gen: (r, n) => [n <= 8 ? [131n, 137n, 139n, 149n, 151n, 157n, 163n, 167n, 173n, 179n, 181n, 191n, 193n, 197n, 199n, 211n, 223n, 227n, 229n, 233n, 239n, 241n, 251n][Math.floor(r() * 23)] : nextPrime(r, n)], theory: 'Primes (worst case): 13 rounds × O(n) multiplications ⇒ O(n) multiplications, O(n³) bit ops schoolbook; for n ≥ 82 bits a strong Lucas test is added' },
  miller_rabin_random_odd: { f: n => M5.isPrime(n), cnt: mrCount, gen: (r, n) => [rbits(r, n) | 1n], theory: 'Random odd inputs: most are rejected by trial division by 13 small primes or by the first MR round' },
};
const env = { date: new Date().toISOString(), node: process.version, v8: process.versions.v8, platform: `${os.type()} ${os.release()} ${os.arch()}`,
  cpu: os.cpus()[0] && os.cpus()[0].model, logical_cpus: os.cpus().length, total_mem_gb: +(os.totalmem() / 2 ** 30).toFixed(1), seed: SEED,
  bits: BITS, inputs_per_size: Object.fromEntries(BITS.map(b => [b, NINf(b)])), trials: Object.fromEntries(BITS.map(b => [b, TRIALSf(b)])), warmup_trials: WARM, timer: 'process.hrtime.bigint (ns)', quick: QUICK };

const raw = [['algorithm', 'bits', 'trial', 'inputs', 'calls', 'ns_total', 'ns_per_call']];
const opsRows = [['algorithm', 'bits', 'input_index', 'ops', 'bitops_model', 'result_matches_shipped']];
let sink = 0n;
for (const [name, T] of Object.entries(tasks)) {
  for (const bits of BITS) {
    const r = rng(SEED ^ (bits * 7919) ^ name.length * 104729);
    const NIN = NINf(bits), TRIALS = TRIALSf(bits);
    const ins = Array.from({ length: NIN }, () => T.gen(r, bits));
    ins.forEach((a, i) => { const c = T.cnt(...a), v = T.f(...a); const same = String(c.v) === String(v);
      if (!same) throw Error(`instrumented copy disagrees for ${name} ${bits}: ${a}`); opsRows.push([name, bits, i, c.ops, c.bitops, same]); });
    // calls per trial so that a trial lasts ≳ 2 ms
    let reps = 1; for (;;) { const t0 = now(); for (let k = 0; k < reps; k++) for (const a of ins) { const v = T.f(...a); sink ^= typeof v === 'bigint' ? v & 1n : (v ? 1n : 0n); } const dt = Number(now() - t0); if (dt > 2e6 || reps > 1e5) break; reps *= 2; }
    for (let t = -WARM; t < TRIALS; t++) {
      const t0 = now(); for (let k = 0; k < reps; k++) for (const a of ins) { const v = T.f(...a); sink ^= typeof v === 'bigint' ? v & 1n : (v ? 1n : 0n); }
      const dt = Number(now() - t0); if (t >= 0) raw.push([name, bits, t, NIN, reps * NIN, dt, +(dt / (reps * NIN)).toFixed(3)]);
    }
    process.stdout.write(`${name} ${bits}b `);
  }
  console.log();
}
// ---------- factorisation with a hard time limit (worker thread, terminated on timeout) ----------
const FBITS = QUICK ? [16, 24, 32] : [16, 24, 32, 40, 48, 56, 64, 72, 80];
const FLIM_MS = QUICK ? 2000 : 10000, FIN = QUICK ? 2 : 5;
const fact = [['algorithm', 'bits', 'input_index', 'n', 'status', 'ms', 'factors']];
async function runFactor(n) {
  return new Promise(res => {
    const w = new Worker(`const M5=require(${JSON.stringify(path.join(__dirname, '..', 'verification', 'harness.js'))})(['core.js','adv.js','m6.js'],{quiet:true});
      const {parentPort,workerData}=require('worker_threads');const t0=process.hrtime.bigint();const r=M5.factorBig(BigInt(workerData));
      parentPort.postMessage({ms:Number(process.hrtime.bigint()-t0)/1e6,f:r.list.map(([p,e])=>p+'^'+e).join('*'),complete:r.complete});`, { eval: true, workerData: n.toString() });
    const to = setTimeout(() => { w.terminate(); res({ status: 'timeout', ms: FLIM_MS, f: '' }); }, FLIM_MS);
    w.on('message', m => { clearTimeout(to); w.terminate(); res({ status: m.complete ? 'complete' : 'incomplete', ms: m.ms, f: m.f }); });
    w.on('error', e => { clearTimeout(to); res({ status: 'error:' + e.message, ms: NaN, f: '' }); });
  });
}
(async () => {
  for (const bits of FBITS) {
    const r = rng(SEED + bits);
    for (let i = 0; i < FIN; i++) {
      const h = bits >> 1; const p = nextPrime(r, h); let q = nextPrime(r, bits - h); if (q === p) q = nextPrime(r, bits - h);
      const n = p * q, out = await runFactor(n);
      fact.push(['factorBig (trial division to 1e5 + Pollard rho)', blen(n), i, n.toString(), out.status, +out.ms.toFixed(3), out.f]);
    }
    process.stdout.write(`factor ${bits}b `);
  }
  console.log();
  const w = (f, rows) => fs.writeFileSync(path.join(OUT, f), rows.map(r => r.join(',')).join('\n') + '\n');
  w('benchmark_raw_data.csv', raw); w('operation_counts.csv', opsRows); w('factorization_timeouts.csv', fact);
  fs.writeFileSync(path.join(OUT, 'environment.json'), JSON.stringify({ ...env, factor_time_limit_ms: FLIM_MS, factor_inputs_per_size: FIN, theory: Object.fromEntries(Object.entries(tasks).map(([k, v]) => [k, v.theory])), sink: String(sink & 1n) }, null, 1));
  console.log('written to', OUT);
})();
