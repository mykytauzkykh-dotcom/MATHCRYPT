// Checks that a browser which installed the PREVIOUS (6.0) service worker gets the NEW app after deployment.
// Serves <oldDir> on http://127.0.0.1, lets the 6.0 worker install and cache the shell, then switches the served
// directory to <newDir>, triggers the browser's service-worker update check explicitly (registration.update(), which
// browsers otherwise run on their own schedule, at the latest after 24 h) and reloads. Usage: node tests/release/sw_update_check.js <oldDir> <newDir> <out.json>
'use strict';
const http = require('http'), fs = require('fs'), path = require('path'), pw = require('playwright');
const [oldDir, newDir, out] = process.argv.slice(2); let root = path.resolve(oldDir);
const T = { '.html': 'text/html', '.js': 'text/javascript', '.webmanifest': 'application/manifest+json', '.png': 'image/png' };
const srv = http.createServer((q, r) => { let u = decodeURIComponent(q.url.split('?')[0]); if (u.endsWith('/')) u += 'index.html';
  const f = path.join(root, u); if (!f.startsWith(root) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); }
  r.writeHead(200, { 'Content-Type': T[path.extname(f)] || 'application/octet-stream', 'Cache-Control': 'no-cache' }); fs.createReadStream(f).pipe(r); });
(async () => {
  await new Promise(r => srv.listen(0, '127.0.0.1', r)); const url = `http://127.0.0.1:${srv.address().port}/`;
  const b = await pw.chromium.launch({ executablePath: process.env.CHROME_PATH || '/usr/bin/google-chrome' });
  const c = await b.newContext(); const p = await c.newPage();
  const head = () => p.evaluate(() => (document.querySelector('header') || document.body).textContent.replace(/\s+/g, ' ').slice(0, 200));
  await p.goto(url); await p.waitForFunction(() => navigator.serviceWorker && navigator.serviceWorker.controller, null, { timeout: 15000 }).catch(() => p.reload());
  await p.waitForTimeout(1500); await p.reload(); await p.waitForTimeout(1500);
  const before = { header: await head(), controlled: await p.evaluate(() => !!navigator.serviceWorker.controller), caches: await p.evaluate(() => caches.keys()) };
  root = path.resolve(newDir);                                       // "deploy" the new version
  await p.reload(); await p.waitForTimeout(1500);
  const servedBeforeUpdateCheck = await head();                      // what a returning visitor sees first
  await p.evaluate(async () => { const r = await navigator.serviceWorker.getRegistration(); await r.update().catch(() => {}); });
  await p.waitForTimeout(3000);
  const after = [];
  for (let i = 0; i < 3; i++) { await p.reload(); await p.waitForTimeout(2000);
    after.push({ reload: i + 1, header: await head(), caches: await p.evaluate(() => caches.keys()) }); }
  const res = { oldDir, newDir, before, servedBeforeUpdateCheck, after, newVersionShownAfterReloads: after.map(a => /version 7\.0\.0/.test(a.header)) };
  fs.writeFileSync(out, JSON.stringify(res, null, 1)); console.log(JSON.stringify(res.newVersionShownAfterReloads), JSON.stringify(after.map(a => a.caches)));
  await b.close(); srv.close();
})();
