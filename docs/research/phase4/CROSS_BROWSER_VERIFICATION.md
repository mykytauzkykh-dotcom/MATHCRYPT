# Cross-browser verification (B3) — Phase 4

**Status: PARTIALLY RESOLVED.** Only Chromium-based engines could be run. Firefox, WebKit, Edge, a real Safari, and
operation with a working internet connection remain **untested**.

**Release candidate tested:** 7.0.0-rc.1, `site/index.html` and `offline/mathcrypt.html` (byte-identical builds).
Data: `results/phase4/browser/` (`browser_results.json`, per-run JSON).

## Results

**Built-in mathematical test suite** (`tests/run_builtin_suite_multi.js`, 257 tests):

| Engine | Online | Offline (every non-file request aborted, context offline) |
|---|---|---|
| Chrome for Testing 153.0.8010.12 | 257/257 | 257/257 |
| Playwright Chromium 158.0.8127.36 | 257/257 | 257/257 |

The results are identical for both builds.

**UI smoke test** (`tests/ui_smoke_phase4.js`, new in Phase 4). Each engine was run in 4 configurations: online and
offline, each at desktop 1400×900 and at phone width 390×844.

| Check | Result in every engine and configuration |
|---|---|
| Tabs opened and rendered with content (all modules, navigation) | 44/44 |
| Uncaught page errors and console errors (CDN failures counted separately) | 0 |
| Horizontal document overflow at 390 px (no `overflow-x: hidden` on the root) | 0 tabs |
| CSV data export: `M5.dl(M5.csv(...))` downloads byte-exact content, with BOM, quoting and CRLF | correct |
| three.js loaded | no — see below |

**Visualisations.** Canvas and SVG elements are counted per tab in the JSON. They render without errors in the
Chromium engines. Their visual correctness was not judged in Phase 4.

## Not tested — explicitly
| Target | Reason |
|---|---|
| Firefox | Playwright's Firefox build cannot be downloaded (CDN blocked); not installed |
| WebKit (Playwright) | as above. **Even when tested, Playwright WebKit is not Safari** |
| Microsoft Edge | not installed (`channel: msedge` unavailable) |
| Safari on an Apple device | no device accessible |
| Real online operation | the environment has no internet. The two CDN resources — three.js r150, used only for a decorative background (the app states that its tools work without it), and the Anton web font — were never loaded, so their behaviour and appearance are unverified |

## Author steps to resolve B3
1. **On a computer with internet:**
   ```sh
   npx playwright install firefox webkit
   node tests/run_builtin_suite_multi.js site/index.html results/phase4/browser
   node tests/ui_smoke_phase4.js site/index.html results/phase4/browser chromium-chrome,firefox,webkit,msedge
   ```
   Repeat both runs with `offline/mathcrypt.html`.
2. **Safari on a Mac or iPhone:** open `site/index.html`, then in the browser console run `M5.runTests()` and check
   that 257/257 pass. Also open the three.js background once, with internet access. Note the Safari and OS version.
3. **Return** the new JSON files from `results/phase4/browser/` and the Safari notes.
