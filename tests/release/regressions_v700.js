// MATHCRYPT 7.0.0 release regression probe (Node; loads the SHIPPED modules through verification/harness.js).
// Prints one JSON object with MATHCRYPT's answers; tests/python/test_release_v700.py compares them with
// expectations computed independently in Python. Usage: node tests/release/regressions_v700.js <inputs.json>
'use strict';
const fs = require('fs'), path = require('path');
const M = require(path.join(__dirname, '..', '..', 'verification', 'harness'))(['core.js', 'adv.js', 'm6.js'], { quiet: true });
const inp = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const S = x => JSON.parse(JSON.stringify(x, (k, v) => typeof v === 'bigint' ? v.toString() : v));
const tryRun = f => { try { return { ok: true, v: S(f()) }; } catch (e) { return { ok: false, err: String(e.message || e) }; } };
const out = { primality: {}, isPrime: {}, factorBig: {}, modpow: {}, isqrt: {}, primRoots1: null };
for (const n of inp.numbers) { const b = BigInt(n); out.primality[n] = tryRun(() => M.primality(b)); out.isPrime[n] = tryRun(() => M.isPrime(b)); }
for (const n of inp.factor) out.factorBig[n] = tryRun(() => M.factorBig(BigInt(n)));
for (const [b, e, m] of inp.modpow) out.modpow[[b, e, m].join(',')] = tryRun(() => M.modpow(BigInt(b), BigInt(e), BigInt(m)));
for (const n of inp.isqrt) out.isqrt[n] = tryRun(() => M.isqrt(BigInt(n)));
out.primRoots1 = tryRun(() => M.primRoots(1n, 30)); // maxList = 30 as in the UI; without maxList no roots are listed for any n (display limit)
process.stdout.write(JSON.stringify(out));
