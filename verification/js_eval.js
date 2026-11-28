// Batch evaluator: reads [{fn, args}] JSON (big integers as decimal strings) from a file,
// runs the shipped MATHCRYPT functions, writes results JSON. Used by differential.py.
// Usage: node js_eval.js tasks.json out.json [srcdir]
'use strict';
const fs = require('fs');
const srcdir = process.argv[4];
const M5 = require('./harness')(['core.js', 'adv.js', 'm6.js', 'm9g.js'], { quiet: true, dir: srcdir });
// m9g.js aborts early under the DOM stub; extract its self-contained RSA helper lines verbatim.
let rsaCalc2 = null;
{ const src = fs.readFileSync(require('path').join(srcdir || require('path').join(__dirname, '..', 'source', 'modules'), 'm9g.js'), 'utf8').split('\n');
  const pick = re => src.find(l => re.test(l));
  const code = [pick(/^const modpowB=/), pick(/^const xg=/), pick(/^function rsaCalc\(/)].join('\n');
  rsaCalc2 = new Function('M5', 'T', code + '\nreturn rsaCalc;')(M5, (u, e) => e); }
const B = s => BigInt(s), S = v => typeof v === 'bigint' ? v.toString() : v;
const F = {
  gcd: (a, b) => S(M5.gcd(B(a), B(b))),
  xgcd: (a, b) => { const r = M5.xgcd(B(a), B(b)); return [S(r.g), S(r.x), S(r.y)]; },
  modinv: (a, m) => { const r = M5.modinv(B(a), B(m)); return r === null ? null : S(r); },
  modpow: (b, e, m) => S(M5.modpow(B(b), B(e), B(m))),
  isPrime: n => M5.isPrime(B(n)),
  primality: n => M5.primality ? (r => ({ prime: r.prime, certainty: r.certainty }))(M5.primality(B(n))) : null,
  dio: (a, b, c) => { const r = M5.dio(B(a), B(b), B(c)); return r.ok ? (r.all ? { ok: true, all: true } : { ok: true, g: S(r.g), x0: S(r.x0), y0: S(r.y0), sx: S(r.sx), sy: S(r.sy) }) : { ok: false, g: S(r.g) }; },
  crt: eqs => { const r = M5.crtSolve(eqs.map(([r, m]) => ({ r: B(r), m: B(m) }))); return r.ok ? { ok: true, x: S(r.x), M: S(r.M) } : { ok: false }; },
  pell: D => { const r = M5.pellSolve(B(D), 300000, 20000); return r.square ? { square: true } : r.error ? { error: r.error } : { x: S(r.x), y: S(r.y) }; },
  factorBig: n => { const r = M5.factorBig(B(n)); return { list: r.list.map(([p, e]) => [S(p), e]), complete: r.complete, probable: r.probable }; },
  isqrt: n => S(M5.isqrt(B(n))),
  strongLucas: n => M5.strongLucas ? M5.strongLucas(B(n)) : null,
  phi: n => S(M5.phi(B(n))),
  carm: n => S(M5.carm(B(n))),
  jacobi: (a, n) => M5.jacobi(B(a), B(n)),
  rsa2: (p, q, e, m) => { const r = rsaCalc2(B(p), B(q), B(e), B(m)); return { d: S(r.d), c: S(r.c), m2: S(r.m2) }; },
};
const tasks = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const out = tasks.map(([fn, args]) => {
  try { return { ok: true, v: F[fn](...args) }; }
  catch (e) { return { ok: false, err: e.constructor.name + ': ' + e.message }; }
});
fs.writeFileSync(process.argv[3], JSON.stringify(out));
