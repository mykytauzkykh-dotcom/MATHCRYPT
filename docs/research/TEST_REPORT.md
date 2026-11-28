# Test report — MATHCRYPT 7.0.0-dev (final QA, 28 November 2026)

All results below were produced by running the commands on the final state of branch `research/v7.0`
(Chrome for Testing 153.0.8010.12, Node v22.23.5, Python 3.13.18). Nothing here is copied from earlier runs.

| Suite | Command | Result |
|---|---|---|
| JavaScript syntax (26 modules) | `node tests/check_syntax.js` | all parse |
| Built-in suite (Chromium) | `node tests/run_builtin_suite.js site/index.html` | **257 / 257 passed**, 0 page errors (`results/v7_builtin_results_chromium.json`) — 248 original + 7 mathematical regression tests + 2 Research Lab 2.0 tests |
| pytest | `python3 -m pytest tests/python` | **29 / 29 passed** (28 original + quick differential run) |
| Independent differential verification | `python3 verification/differential.py --label v7.0.0-final` | **20 properties, 2 126 334 cases, 0 failures** |
| Same, on v6.0.0 code | `--src <v6 modules> --label baseline_v6.0.0` | 7 failing properties (96 cases from real defects; 15 006 from features absent in v6) |
| Duplicate DOM ids | `node tests/t9.js site/index.html` | none |
| Mobile layout (390 px, all 44 tabs) | `node tests/t29.js` | no horizontal overflow (one overflow in the new tab was found and fixed during QA) |
| Hostile-input audit | `node tests/t26.js` | no injected script executed |
| Reproducible build | pytest `test_build_is_byte_reproducible` | byte-identical; `site/index.html` = `offline/mathcrypt.html` |
| Research Lab 2.0 in the browser | scripted clicks on every live experiment, EN and UK, 1400 px and 390 px | all outputs rendered; 0 errors; live BIC reproduces the k − j = 14 pairs |
| Verification study control | `verification/mutation_study.py` | 0 false positives in all 7 strategies |

## Changes to existing tests
None of the 248 original tests was removed, weakened or given a new expected value.
`tests/test_results.json` (the recorded 6.0.0 run, 248 tests) is kept unchanged as a historical record; the v7 run
is stored separately.

## Defects found and their status
See `MATHEMATICAL_ISSUES.md`: M-1 … M-5 fixed and covered by regression tests; M-6 … M-8 documented, not changed.
Issues found *in the verification tooling itself* (V-1 specification error; boundary-oracle defect) are documented
in `MATHEMATICAL_ISSUES.md` and `AI_VERIFICATION_STUDY.md`.

## Not tested
Firefox and Safari; Service-Worker offline mode for the new tab (`tests/t24.js` needs a local HTTP server and was not
re-run); PDF export of Research Lab 2.0 results (not implemented — CSV/JSON/PNG only).
