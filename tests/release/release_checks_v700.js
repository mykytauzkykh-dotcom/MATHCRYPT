// MATHCRYPT 7.0.0 release checks in a real browser (Playwright). Added 2026-12-02 (branch release/v7.0.0-final).
// Usage: node tests/release/release_checks_v700.js <page.html> <out.json> [online|offline]
// Checks: displayed version = internal version; English-mode regressions (task generator hang, theory selection,
// Advanced-Diophantine hint markup); Pell table does not clip the y-column; no Ukrainian text in the English
// interface of the translated tabs (sample inputs excepted); M-5 (dashboard RSA rejects composite/equal p, q);
// built-in suite in Ukrainian and English; export integrity (CSV bytes, project JSON round trip).
'use strict';
const pw = require('playwright'), fs = require('fs'), path = require('path');
const [pageArg, outArg = 'release_checks.json', mode = 'offline'] = process.argv.slice(2);
const file = path.resolve(pageArg);
const CYR = /[А-Яа-яІіЇїЄєҐґ]/;
const ALLOWED = new Set(['Привіт, світе!']);           // default sample message demonstrating UTF-8 (input value)
async function newPage(b, lang, width = 1400) {
  const c = await b.newContext({ viewport: { width, height: 900 }, acceptDownloads: true, reducedMotion: 'reduce' });
  if (mode === 'offline') await c.route('**/*', r => { const u = r.request().url(); return /^(file|blob|data):/.test(u) ? r.continue() : r.abort(); });
  await c.addInitScript(l => { try { localStorage.setItem('mc5_lang', l) } catch (e) {} window.confirm = () => true; window.alert = () => {}; }, lang);
  const p = await c.newPage(); const errs = [];
  p.on('pageerror', e => errs.push(e.message));
  p.on('console', m => { if (m.type() === 'error' && !/three|jsdelivr|fonts\.g|ERR_|Failed to load resource|net::/.test(m.text())) errs.push(m.text()); });
  await p.goto('file://' + file); await p.waitForTimeout(1200);
  return { c, p, errs };
}
const race = (pr, ms, v) => Promise.race([pr, new Promise(r => setTimeout(() => r(v), ms))]);
(async () => {
  const b = process.env.CHROME_PATH === 'playwright' ? await pw.chromium.launch() : await pw.chromium.launch({ executablePath: process.env.CHROME_PATH || '/usr/bin/google-chrome' });
  const R = { page: pageArg, mode, browser: (process.env.CHROME_PATH === 'playwright' ? 'Playwright Chromium ' : 'Chrome ') + b.version(), date: new Date().toISOString(), checks: {} };
  const ck = (k, ok, detail) => { R.checks[k] = { ok: !!ok, detail }; };
  for (const lang of ['uk', 'en']) {
    const { c, p, errs } = await newPage(b, lang);
    const v = await p.evaluate(() => ({ ver: M5.ver, header: document.querySelector('header').textContent }));
    ck(`${lang}: header shows internal version`, v.header.includes('version ' + v.ver) && v.ver === '7.0.0' && !/7\.0\.0-dev|rc\.1|published version: 6/.test(v.header), v);
    for (const i of [0, 1, 2]) {
      await p.evaluate(() => M5.openTab('gen', true));
      await p.evaluate(i => { document.getElementById('gl').selectedIndex = i; setTimeout(() => document.getElementById('gnew').click(), 0); }, i);
      await p.waitForTimeout(300);
      const g = await race(p.evaluate(() => document.getElementById('gp').textContent), 5000, '<<page hung>>');
      ck(`${lang}: task generator level ${i} responds`, /x \+ \(-?\d+\)y = -?\d+/.test(g), g);
    }
    for (const i of [0, 1, 2]) {
      const t = await p.evaluate(i => { M5.openTab('theory', true); const s = document.getElementById('ts'); s.selectedIndex = i; s.dispatchEvent(new Event('change')); return document.getElementById('tout').textContent; }, i);
      ck(`${lang}: theory topic ${i} shown in the interface language`, t.length > 100 && (lang === 'en' ? !CYR.test(t) : CYR.test(t)), t.slice(0, 60));
    }
    const hint = await p.evaluate(() => { M5.openTab('dioadv', true); return [...document.querySelectorAll('#t-dioadv p.mut')].map(e => e.textContent).find(t => /One line|Один рядок/.test(t)); });
    ck(`${lang}: Advanced Diophantine hint markup`, lang === 'en' ? hint === 'One line per equation: coefficients separated by spaces, then | and the right-hand side. Example: 2 3 5 | 11 (the equation 2x₁ + 3x₂ + 5x₃ = 11).' : hint === 'Один рядок — одне рівняння: коефіцієнти через пробіл, потім | і права частина. Приклад: 2 3 5 | 11 (рівняння 2x₁ + 3x₂ + 5x₃ = 11).', hint);
    const m5 = await p.evaluate(() => { const t = f => { try { f(); return 'accepted' } catch (e) { return 'rejected' } };
      return { composite: t(() => M5.def2.rsa(15n, 17n, 7n, 2n)), equal: t(() => M5.def2.rsa(17n, 17n, 5n, 2n)), valid: t(() => M5.def2.rsa(17n, 19n, 5n, 2n)) }; });
    ck(`${lang}: M-5 dashboard RSA rejects composite and equal p, q`, m5.composite === 'rejected' && m5.equal === 'rejected' && m5.valid === 'accepted', m5);
    const suite = await p.evaluate(async () => { const r = await M5.runTests(); return { total: r.length, passed: r.filter(x => x.ok).length, failed: r.filter(x => !x.ok).map(x => x.n) }; });
    ck(`${lang}: built-in suite`, suite.total === 257 && suite.passed === 257, suite);
    if (lang === 'en') {
      const tabs = ['dio', 'rsa', 'anim', 'prime', 'gen', 'theory', 'prac', 'hist', 'math', 'lab', 'proofs', 'viz', 'dioadv', 'dash', 'graph'];
      const left = {};
      for (const t of tabs) {
        await p.evaluate(t => M5.openTab(t, true), t); await p.waitForTimeout(150);
        if (t === 'prime') { await p.evaluate(() => { document.getElementById('pn').value = '360'; document.getElementById('pgo').click(); }); }
        if (t === 'proofs') { await p.evaluate(() => { const b = [...document.querySelectorAll('#t-proofs button')].find(x => x.offsetParent && /demo|Демо|Run|Check|Перевір/i.test(x.textContent)); b && b.click(); }); }
        const found = await p.evaluate(([t, re]) => { const R = new RegExp(re), out = []; const s = document.getElementById('t-' + t);
          const w = document.createTreeWalker(s, NodeFilter.SHOW_TEXT); let n; while (n = w.nextNode()) { const v = n.nodeValue.trim(); const el = n.parentElement;
            if (v && R.test(v) && el && el.offsetParent && !el.closest('#hl,#hd')) out.push(v.slice(0, 80)); }
          s.querySelectorAll('input').forEach(i => { if (i.offsetParent && (R.test(i.placeholder || '') || R.test(i.value || ''))) out.push('[input] ' + (i.value || i.placeholder)); });
          return out; }, [t, CYR.source]);
        const bad = found.filter(x => !ALLOWED.has(x.replace('[input] ', '')));
        if (bad.length) left[t] = bad;
      }
      ck('en: no Ukrainian text in translated tabs (history list excluded: entries keep their original language)', !Object.keys(left).length, left);
    }
    // Pell table: y-column must stay visible
    const pell = await p.evaluate(() => { M5.openTab('pell', true); document.getElementById('pld').value = '61'; document.getElementById('pln').value = '8';
      const btn = [...document.querySelectorAll('#t-pell button')].find(x => x.classList.contains('m')); btn.click();
      const sec = document.getElementById('t-pell'), tb = document.querySelector('#pltb table'), sr = sec.getBoundingClientRect(), tr = tb.getBoundingClientRect();
      const tds = [...tb.querySelectorAll('td')]; return { tableRight: Math.round(tr.right), sectionRight: Math.round(sr.right), clipped: tds.filter(td => td.scrollWidth > td.clientWidth + 1).length, rows: tb.querySelectorAll('tbody tr').length }; });
    ck(`${lang}: Pell table (D = 61, 8 solutions) fits the section`, pell.rows === 8 && pell.tableRight <= pell.sectionRight && pell.clipped === 0, pell);
    // export integrity
    const dlP = p.waitForEvent('download', { timeout: 5000 }).catch(() => null);
    await p.evaluate(() => M5.dl('release_export_test.csv', M5.csv([['n', 'phi'], ['10', '4'], ['a,b', 'x"y'], ['ψ₁₂', '318665857834031151167461']]), 'text/csv'));
    const dl = await dlP; let csv = null; if (dl) csv = fs.readFileSync(await dl.path(), 'utf8');
    ck(`${lang}: CSV export bytes exact`, csv === '﻿n,phi\r\n10,4\r\n"a,b","x""y"\r\nψ₁₂,318665857834031151167461', csv);
    const rt = await p.evaluate(() => { M5.openTab('hist', true); document.getElementById('da').value = '5'; document.getElementById('db').value = '288'; document.getElementById('dc').value = '1';
      document.getElementById('pex').click(); const txt = document.getElementById('pj').value; const j = JSON.parse(txt);
      document.getElementById('da').value = '1'; document.getElementById('pim').click();
      return { format: j.format, dio: j.diophantine, restoredA: document.getElementById('da').value, status: document.getElementById('pst').textContent }; });
    ck(`${lang}: project JSON export/import round trip`, rt.format === 'MATHCRYPT_PROJECT_V1' && rt.dio.a === '5' && rt.restoredA === '5', rt);
    ck(`${lang}: no page or console errors`, errs.length === 0, errs);
    await c.close();
  }
  const all = Object.values(R.checks); R.summary = { total: all.length, passed: all.filter(x => x.ok).length };
  fs.writeFileSync(outArg, JSON.stringify(R, null, 1));
  console.log(`${R.browser} ${mode}: ${R.summary.passed}/${R.summary.total} release checks passed`);
  for (const [k, v] of Object.entries(R.checks)) if (!v.ok) console.log('FAIL', k, JSON.stringify(v.detail).slice(0, 300));
  await b.close(); process.exit(R.summary.passed === R.summary.total ? 0 : 1);
})();
