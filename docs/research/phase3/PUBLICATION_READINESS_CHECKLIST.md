# Publication readiness checklist — MATHCRYPT 7.0.0 and manuscript v0.3 (28 Nov 2026)

## Verdict: **NOT publication-ready**
Several scientific and technical blockers remain (B1–B5). Most can be resolved by the author running the prepared
scripts on his own computer. Nothing has been pushed, merged, tagged, uploaded or submitted.

## Blockers (must be resolved before publication)

| # | Blocker | Why it blocks | How to resolve | Effort |
|---|---|---|---|---|
| B1 | **External systems not run** (SymPy, PARI/GP, SageMath) | The study's oracles are implementation-independent but not author-independent. This is the main check against common-mode errors, and Phase 3 already found two harness defects before any run | `bash external/run_external_wsl.sh --sage` (WSL) or `run_external_windows.ps1`, then send the zip back | 1–2 h |
| B2 | **Lean proofs not machine-checked** | The manuscript must not call anything formally verified. The section stays "prepared, not checked" until a build succeeds | `bash formal/lean/check_lean.sh`, then send `build_evidence/` back; any failing proof is repaired, never bypassed | 1 h (plus repair if needed) |
| B3 | **Only Chromium-based browsers tested; real online mode unverified** | Cross-engine compatibility and CDN-dependent features (three.js, fonts) are unverified | Open `site/index.html` in Firefox and Safari (macOS/iOS if available) and run the app's built-in test runner (or `M5.runTests()` in the browser console), online and offline; or run `node tests/run_builtin_suite_multi.js` after `npx playwright install firefox webkit` | 30 min |
| B4 | **Public repository history** | The private history names the expert. The publication-safe history exists, but publishing it is your decision | Inspect the prepared public branch (`public/v7.0.0` in the separate clone or bundle), re-run `verify_public_history.sh`, and push **only** that branch, if and when you decide | 15 min |
| B5 | **Reference [1] not re-fetched** | The Zenodo DOI page could not be reached from this environment | Open https://doi.org/10.5281/zenodo.24540765 and confirm title, version and date | 2 min |

## Should fix before release (not strictly blocking the manuscript)

| # | Item | Note |
|---|---|---|
| S1 | `primRoots(1)` returns `roots: []` but `count: 1` | Minor application defect. Fix in `m6.js`, then rebuild and re-run all suites. The expected-failure test will then flag the fix (strict xfail) and must be changed to a normal test |
| S2 | Second rater for the equivalent-mutant classification | Strengthens the blinded results |
| S3 | Public, time-stamped registration for any future blinded experiment | The present protocol is hash-committed locally only |
| S4 | Decide whether the field checks and `lucas_p2` become part of the default CI | Doing so does not change any reported score |

## Completed
- [x] Integrity of the Phase 1/2 materials; frozen data unchanged (`results/verification/`, `results/phase2/`)
- [x] Regression tests for `factorBig.probable` and other returned fields; post hoc detection of H40 and B093
- [x] Complete regression suite: pytest (31 passed, 1 expected failure), full differential (2 126 334 cases,
      0 failures), built-in suite 257/257 in two Chromium engines, online and offline
- [x] External-comparison harness fixed and packaged with Windows/WSL scripts and return instructions
- [x] Lean sources reviewed; `sprp` model corrected; axiom report; check scripts with sorry/admit/axiom guard
- [x] Methodology audit: wording corrected ("hash-committed", "procedurally blinded", "implementation-independent");
      cluster bootstrap; Holm adjustment; timeout counts
- [x] 22 references verified (McKeeman and SEC 2 resolved; unconfirmed DOI removed; [1] flagged)
- [x] Publication-safe history built and verified in a separate clone (0 matches over all objects); private bundle
      unchanged
- [x] Affiliation unified in new metadata and the manuscript; 6.0.0 record untouched; ORCID and AI disclosure kept;
      no 7.0.0 DOI invented
- [x] Manuscript v0.3 in Markdown, LaTeX, PDF and DOCX

## After the blockers are resolved
1. Add the external and Lean results to the manuscript (§14, §15). If a disagreement or proof failure appears,
   investigate it first.
2. Re-run `scripts/check_release_metadata.py` and `scripts/prepare_release.py`.
3. Then, and only with your explicit decision: push the public branch, create the GitHub release, deposit the new
   Zenodo version (which assigns the 7.0.0 DOI), update `CITATION.cff`, and submit.
