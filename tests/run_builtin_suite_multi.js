// Phase 3, task 4: run the built-in MATHCRYPT suite (M5.runTests()) in every available Playwright engine,
// online and with ALL network access blocked (context.setOffline + abort every non-file request).
// Usage: node tests/run_builtin_suite_multi.js <page.html> <outdir> [engines=chromium-chrome,chromium-pw,firefox,webkit]
// An engine that cannot be launched is recorded as {available:false, reason} — it is never reported as passed.
// NOTE: Playwright "webkit" is the WebKit engine in Playwright's own build, NOT Apple Safari.
'use strict';
const path = require('path'), fs = require('fs');
const pw = require('playwright');
const [pageArg, outdir = 'results/phase3/browser', enginesArg] = process.argv.slice(2);
const pageFile = path.resolve(pageArg || 'site/index.html');
const ENGINES = (enginesArg || 'chromium-chrome,chromium-pw,firefox,webkit').split(',');
const launchers = {
  'chromium-chrome': () => pw.chromium.launch({ executablePath: process.env.CHROME_PATH || '/usr/bin/google-chrome' }),
  'chromium-pw': () => pw.chromium.launch(),
  firefox: () => pw.firefox.launch(),
  webkit: () => pw.webkit.launch(),
};
async function runOnce(browser, offline) {
  const ctx = await browser.newContext({ viewport: { width: 1400, height: 900 }, reducedMotion: 'reduce', offline });
  const blocked = [];
  if (offline) await ctx.route('**/*', r => { const u = r.request().url(); if (u.startsWith('file:')) return r.continue(); blocked.push(u); return r.abort(); });
  const page = await ctx.newPage(); const errors = [];
  page.on('pageerror', e => errors.push('PAGEERROR ' + e.message));
  page.on('console', m => { if (m.type() === 'error' && !/three|jsdelivr|fonts\.g|ERR_|Failed to load resource|NS_ERROR/.test(m.text())) errors.push('CONSOLE ' + m.text()); });
  await page.goto('file://' + pageFile); await page.waitForTimeout(1500);
  const t0 = Date.now(); const r = await page.evaluate(() => M5.runTests());
  const failed = r.filter(x => !x.ok);
  await ctx.close();
  return { mode: offline ? 'offline (all network blocked)' : 'online', total: r.length, passed: r.length - failed.length, duration_ms: Date.now() - t0,
           failed: failed.map(x => [x.n, String(x.a).slice(0, 80), String(x.b).slice(0, 80)]), errors, blocked_requests: blocked.length, results: r.map(x => [x.n, x.ok]) };
}
(async () => {
  fs.mkdirSync(outdir, { recursive: true });
  const tag = path.basename(pageFile, '.html'), summary = [];
  for (const e of ENGINES) {
    let browser;
    try { browser = await launchers[e](); } catch (err) {
      const rec = { engine: e, page: pageArg, available: false, reason: String(err.message).split('\n')[0] };
      summary.push(rec); console.log(`${e}: NOT AVAILABLE — ${rec.reason}`); continue; }
    const rec = { engine: e, page: pageArg, available: true, browser_version: browser.version(), date: new Date().toISOString(), runs: [] };
    for (const off of [false, true]) { const x = await runOnce(browser, off); rec.runs.push(x);
      console.log(`${e} ${browser.version()} [${x.mode}]: ${x.passed}/${x.total}${x.errors.length ? ' errors=' + x.errors.length : ''} blocked=${x.blocked_requests}`); }
    await browser.close(); summary.push(rec);
  }
  fs.writeFileSync(path.join(outdir, `builtin_${tag}_multi.json`), JSON.stringify(summary, null, 1));
  process.exit(summary.some(s => s.available && s.runs.some(r => r.passed !== r.total || r.errors.length)) ? 1 : 0);
})();
