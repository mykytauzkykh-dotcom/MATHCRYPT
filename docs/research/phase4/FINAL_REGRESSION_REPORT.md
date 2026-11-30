# Final regression report — release candidate 7.0.0-rc.1 (Phase 4)

**Tested application code:** commit 1d3ca08. After it, `source/`, `site/` and `offline/` are unchanged
(`git diff 1d3ca08 HEAD -- source site offline` is empty). Later commits, up to 8857e3a, changed only documentation,
tests, harness and scripts. pytest and the metadata checks were re-run on 8857e3a.

## Phase 4 results (this phase's executions — not historical)
| Check | Result |
|---|---|
| pytest (`tests/python`) | **32 passed**, 0 failed, 0 expected failures |
| Output-field checks | **33 867 cases, 0 failures** |
| Full differential verification | **2 126 334 cases, 0 failures**; summary CSV byte-identical to Phase 3 |
| Built-in suite, Chrome 153 and Chromium 158, online and offline, both builds | **257/257** in all 8 runs |
| UI smoke: 44 tabs × (online, offline) × (desktop, 390 px) × 2 engines × 2 builds | 0 page or console errors; 0 overflow; CSV export exact |
| Release metadata (`check_release_metadata.py`) | 16/16 PASS |
| External harness self-test | 2 340 cases, 0 disagreements (**plumbing only**) |

## Historical results (Phases 1–3) — preserved, not re-labelled
* 2 126 334 differential cases with 0 failures (Phases 1, 2 and 3).
* 33 866 output-field checks (Phase 3).
* 257/257 in the Chromium-based environments (Phase 3).
* 31 passed and 1 expected failure in pytest before the fix (Phase 3).

These values remain in their original files. The comparison is in `results/phase4/REGRESSION_COMPARISON.csv`.

## Integrity of research data
* `results/verification/` (Phase 1), `results/phase2/` and `results/phase3/` are unchanged since Phase 3: the
  git diff from e0e2a4a to HEAD is empty. Phase 4 writes only to `results/phase4/`.
* `results/SHA256SUMS` verifies.
* The mutation datasets (`verification_raw_data.csv`, `blinded_raw_results.csv`, `SEALED_MUTANTS.json`,
  `FREEZE_MANIFEST.json`) are unchanged.
  * Because `m6.js` changed (S1), the blinded freeze manifest no longer matches the current tree. This is expected
    and documented. The experiment remains reproducible from commits 516d2e7 and c4397d9.

## Discrepancies
* **New:** none. The two expected changes are explained in the CSV: the pytest count (S1) and the field-check case
  count (n = 1 added).
* **Not executed:** external systems, Lean, Firefox, WebKit, Edge, Safari, and real online use. These are recorded,
  not silently skipped.

## Archive ↔ commit correspondence
The release archives are built with `git archive` from the final Phase 4 commit. Their SHA-256 values and the commit
hash are listed in `SHA256SUMS_FINAL.txt`.
