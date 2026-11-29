// Phase 4, task B3: UI smoke test of the built application in every available Playwright engine.
// For each engine x {online, offline (all non-file requests aborted)} x {desktop 1400x900, mobile 390x844}:
//   * opens every tab (all buttons #tabs button[data-t]) and records: visible section, non-empty content,
//     number of canvas/svg elements, uncaught page errors and console errors (expected CDN failures are listed
//     separately, not hidden);
//   * mobile: horizontal overflow of the document (scrollWidth > innerWidth + 1) per tab;
//   * data export: M5.dl() of a CSV built with M5.csv() must produce a download with the exact content;
//   * three.js: whether window.THREE is defined after load (it is loaded from a CDN).
// Unavailable engines are recorded as {available:false}. Screenshots are saved only for tabs with errors.
// Usage: node tests/ui_smoke_phase4.js <page.html> <outdir> [engines]
'use strict';
const path = require('path'), fs = require('fs'), pw = require('playwright');
const [pageArg, outdir = 'results/phase4/browser', enginesArg] = process.argv.slice(2);
const pageFile = path.resolve(pageArg || 'site/index.html');
const ENGINES = (enginesArg || 'chromium-chrome,chromium-pw,firefox,webkit,msedge').split(',');
const L = {
  'chromium-chrome': () => pw.chromium.launch({ executablePath: process.env.CHROME_PATH || '/usr/bin/google-chrome' }),
  'chromium-pw': () => pw.chromium.launch(), firefox: () => pw.firefox.launch(), webkit: () => pw.webkit.launch(),
  msedge: () => pw.chromium.launch({ channel: 'msedge' }),
};
const CDN = /three|jsdelivr|cdnjs|unpkg|fonts\.g|ERR_|Failed to load resource|NS_ERROR|net::/;
async function run(browser, engine, offline, mobile) {
  const ctx = await browser.newContext({ viewport: mobile ? { width: 390, height: 844 } : { width: 1400, height: 900 },
    reducedMotion: 'reduce', offline, acceptDownloads: true, isMobile: false });
  const blocked = [];
  if (offline) await ctx.route('**/*', r => { const u = r.request().url(); if (u.startsWith('file:') || u.startsWith('blob:') || u.startsWith('data:')) return r.continue(); blocked.push(u); return r.abort(); });
  const page = await ctx.newPage();
  let cur = 'load'; const errs = [], cdn = [];
  page.on('pageerror', e => errs.push({ tab: cur, kind: 'pageerror', msg: String(e.message).slice(0, 200) }));
  page.on('console', m => { if (m.type() !== 'error') return; (CDN.test(m.text()) ? cdn : errs).push({ tab: cur, kind: 'console', msg: m.text().slice(0, 200) }); });
  await page.goto('file://' + pageFile); await page.waitForTimeout(1500);
  const three = await page.evaluate(() => typeof window.THREE !== 'undefined');
  const ids = await page.$$eval('#tabs button[data-t]', bs => bs.map(b => b.dataset.t));
  const tabs = [];
  for (const id of ids) {
    cur = id; const before = errs.length;
    await page.evaluate(t => M5.openTab(t, true), id); await page.waitForTimeout(250);
    const info = await page.evaluate(t => { const s = document.getElementById('t-' + t); const r = s ? s.getBoundingClientRect() : null;
      return { visible: !!s && s.classList.contains('on') && r.height > 0, chars: s ? s.innerText.length : 0,
               canvas: s ? s.querySelectorAll('canvas').length : 0, svg: s ? s.querySelectorAll('svg').length : 0,
               overflow: document.documentElement.scrollWidth > window.innerWidth + 1 }; }, id);
    info.id = id; info.errors = errs.length - before; tabs.push(info);
    if (info.errors) { fs.mkdirSync(path.join(outdir, 'screenshots'), { recursive: true });
      await page.screenshot({ path: path.join(outdir, 'screenshots', `${engine}_${offline ? 'off' : 'on'}_${mobile ? 'm' : 'd'}_${id}.png`) }); }
  }
  // data export
  cur = 'export';
  const dlP = page.waitForEvent('download', { timeout: 5000 }).catch(() => null);
  await page.evaluate(() => M5.dl('phase4_export_test.csv', M5.csv([['n', 'phi'], ['10', '4'], ['a,b', 'x"y']]), 'text/csv'));
  const dl = await dlP; let exportOk = false, exportText = null;
  if (dl) { const p = await dl.path(); exportText = fs.readFileSync(p, 'utf8'); exportOk = exportText === '﻿n,phi\r\n10,4\r\n"a,b","x""y"'; }
  await ctx.close();
  return { mode: offline ? 'offline' : 'online(no internet in this environment)', viewport: mobile ? 'mobile 390x844' : 'desktop 1400x900',
    three_loaded: three, tabs_total: tabs.length, tabs_visible: tabs.filter(t => t.visible && t.chars > 0).length,
    tabs_with_errors: tabs.filter(t => t.errors).map(t => t.id), tabs_overflowing: mobile ? tabs.filter(t => t.overflow).map(t => t.id) : [],
    errors: errs, cdn_failures: cdn.length, blocked_requests: blocked.length, export_ok: exportOk, tabs };
}
(async () => {
  fs.mkdirSync(outdir, { recursive: true }); const out = [];
  for (const e of ENGINES) {
    let b; try { b = await L[e](); } catch (err) { out.push({ engine: e, available: false, reason: String(err.message).split('\n')[0] }); console.log(e, 'NOT AVAILABLE'); continue; }
    const rec = { engine: e, available: true, version: b.version(), runs: [] };
    for (const off of [false, true]) for (const mob of [false, true]) { const r = await run(b, e, off, mob); rec.runs.push(r);
      console.log(`${e} ${b.version()} ${r.mode} ${r.viewport}: tabs ${r.tabs_visible}/${r.tabs_total}, errors ${r.errors.length}, overflow ${r.tabs_overflowing.length}, export ${r.export_ok}, three ${r.three_loaded}`); }
    await b.close(); out.push(rec);
  }
  fs.writeFileSync(path.join(outdir, `ui_smoke_${path.basename(pageFile, '.html')}.json`), JSON.stringify(out, null, 1));
})();
