// Phase 3 evaluator: like js_eval.js, but returns COMPLETE outputs (every returned field, including step texts),
// so that tests can check fields that the Phase 1/2 evaluator interface did not expose.
// Usage: node field_eval.js tasks.json out.json [srcdir]
'use strict';
const fs = require('fs'), path = require('path');
const M5 = require(path.join(__dirname, '..', 'harness'))(['core.js', 'adv.js', 'm6.js'], { quiet: true, dir: process.argv[4] });
const B = s => BigInt(s);
const ser = v => JSON.parse(JSON.stringify(v, (k, x) => typeof x === 'bigint' ? x.toString() : x instanceof Map ? undefined : x));
const F = {
  factorBig: n => ser(M5.factorBig(B(n))),
  crt: eqs => ser(M5.crtSolve(eqs.map(([r, m]) => ({ r: B(r), m: B(m) })))),
  pell: D => ser(M5.pellSolve(B(D), 300000, 20000)),
  primality: n => ser(M5.primality(B(n))),
  mu: n => ser(M5.mu(B(n))), tau: n => ser(M5.tau(B(n))), sigma: n => ser(M5.sigma(B(n))),
  legendre: (a, p) => M5.legendre(B(a), B(p)),
  primRoots: n => ser(M5.primRoots(B(n), 100000)),
  cfRational: (p, q) => ser(M5.cfRational(B(p), B(q)).a),
  convergents: a => ser(M5.convergents(a.map(B))),
  fibLuc: n => ser(M5.fibLuc(B(n))),
  carm: n => ser(M5.carm(B(n))), phi: n => ser(M5.phi(B(n))),
  sieveE: N => Array.from(M5.sieveE(N)),
};
const tasks = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
fs.writeFileSync(process.argv[3], JSON.stringify(tasks.map(([fn, args]) => {
  try { return { ok: true, v: F[fn](...args) }; } catch (e) { return { ok: false, err: e.constructor.name + ': ' + e.message }; }
})));
