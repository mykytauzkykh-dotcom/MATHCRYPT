// Runs MATHCRYPT's own built-in test suite (M5.tests()) in Node against a given source directory.
// Only synchronous tests are executed; async tests (IndexedDB, Web Crypto, Workers, DOM) need a browser.
// Usage: node builtin_unit.js [srcdir|-] [only.json]  -> JSON {name: true|false|"error"|"async"} on stdout
// only.json: optional JSON array of test names to run (others are skipped).
'use strict';
const L = ['core.js','lab.js','bench.js','adv.js','crypto.js','report.js','m6.js','m7a.js','m7b.js','m7c.js','m7d.js','m8a.js','m8b.js','m8c.js','m9a.js','m9b.js','m9c.js','m9d.js','m9e.js','m9f.js','m9g.js','m9h.js','m9i.js','m9j.js'];
const dir = process.argv[2] && process.argv[2] !== '-' ? process.argv[2] : undefined;
const only = process.argv[3] ? new Set(JSON.parse(require('fs').readFileSync(process.argv[3], 'utf8'))) : null;
process.on('unhandledRejection', () => {});
const M5 = require('./harness')(L, { quiet: true, dir });
const out = {};
for (const [n, f] of (M5.tests ? M5.tests() : [])) {
  if (only && !only.has(n)) continue;
  if (f.constructor.name === 'AsyncFunction') { out[n] = 'async'; continue; }
  try { const r = f(); if (r && typeof r.then === 'function') { r.catch(() => {}); out[n] = 'async'; continue; }
    out[n] = String(r[0]) === String(r[1]); }
  catch (e) { out[n] = 'error'; }
}
process.stdout.write(JSON.stringify(out));
