// Loads MATHCRYPT's real browser modules into Node with a minimal DOM stub,
// so the *shipped* mathematical functions can be tested without a browser.
// Usage: const M5 = require('./harness')(['core.js','adv.js','m6.js']);
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm');
function stub() {
  const f = function () { return P; };
  const P = new Proxy(f, {
    get: (t, k) => k === Symbol.toPrimitive ? () => '' : k === 'length' ? 0 :
      k === Symbol.iterator ? function* () {} : (k === 'then' ? undefined : P),
    apply: () => P, construct: () => P, set: () => true, has: () => true,
  });
  return P;
}
module.exports = function load(files, opts = {}) {
  const dir = opts.dir || path.join(__dirname, '..', 'source', 'modules');
  const S = stub();
  const document = new Proxy({}, { get: (t, k) => k === 'querySelectorAll' ? () => [] :
      k === 'querySelector' || k === 'getElementById' ? () => (opts.domNull ? null : S) : S });
  const window = { };
  const ctx = vm.createContext({
    window, document, console, BigInt, Math, Number, String, Array, Object, JSON, Map, Set,
    WeakMap, Proxy, Symbol, Error, RangeError, TypeError, Date, Uint8Array, Uint32Array, Float64Array,
    Int32Array, Promise, RegExp, isFinite, isNaN, parseInt, parseFloat, setTimeout, clearTimeout,
    localStorage: { getItem: () => null, setItem: () => {} },
    navigator: {}, location: { hash: '' }, performance: { now: () => Number(process.hrtime.bigint()) / 1e6 },
    crypto: { getRandomValues: a => require('crypto').randomFillSync(a), subtle: S },
    NodeFilter: { SHOW_TEXT: 4 }, CustomEvent: function () {}, Blob: function () {}, URL: S,
    requestAnimationFrame: () => 0, addEventListener: () => {}, matchMedia: () => ({ matches: false }),
    TextEncoder, TextDecoder,
  });
  window.window = window; window.document = document;
  for (const f of files) {
    const src = fs.readFileSync(path.join(dir, f), 'utf8');
    try { vm.runInContext(src, ctx, { filename: f }); }
    catch (e) { if (!opts.quiet) console.error('[harness] ' + f + ': ' + e.message); }
  }
  return window.M5;
};
