# MATHCRYPT 7.0 — Phase 4 final audit report

**Dates:** 29–30 November 2026
**Branch:** `research/v7.0-phase4` (local), built on `research/v7.0-phase3` (e0e2a4a).
**Release candidate:** 7.0.0-rc.1.
**Status:** nothing published, pushed, merged, tagged, uploaded or submitted.
**Preparation:** by an AI assistant (Claude, Anthropic) under the author's direction. This audit is AI-assisted and
is not independent human review.

## 1. What was actually executed
* **Verification of the Phase 3 deliverables:** 13/13 checksums, both bundles, both zips, the repository result
  checksums, and the unchanged frozen data.
* **S1 fix in `m6.js`**, the rebuild, and conversion of the expected-failure test into a normal test. The test was
  checked against the old and the new code.
* **Regression on rc.1:**
  * pytest: 32 passed;
  * field checks: 33 867 cases;
  * full differential: 2 126 334 cases;
  * built-in suite: 257/257 × 8 runs;
  * UI smoke: 44 tabs × 16 configurations;
  * release-metadata checks: 16/16.
* **External-comparison harness:** adapter review, one adapter fix, and three new operations. Self-test and mock
  plumbing tests ran on 2 340 cases. Attempted runs of SymPy, PARI, Sage and gp each failed as unavailable, and the
  failures are recorded.
* **Lean:** an attempted `check_lean.sh` run failed at the download (HTTP 403); the log is real. Static
  sorry/admit/axiom guard.
* **Zenodo:** the 6.0.0 record was retrieved (record page and DataCite API) and compared with reference [1] and
  `CITATION.cff`.
* **Secret scan** of every blob and commit identity; a publication-safe history rebuilt and verified.
* **SoftwareX:** the requirements available online were retrieved (journal page, the official update template, DOAJ
  for the APC). The Guide for Authors itself could not be fetched.
* **Manuscript v0.4** built as PDF and DOCX; release, Zenodo and journal documents; release-candidate archives.

## 2. What was successfully verified
* **Mathematical outputs are unchanged** apart from the intended `primRoots(1)` fix: the differential summary is
  byte-identical to Phase 3, and there are no field-check failures.
* **Browsers:** all 44 UI tabs render without page or console errors in Chrome 153 and Chromium 158, online (without
  internet) and offline, at desktop and phone widths. CSV export is byte-exact.
* **Reference [1]** matches the published Zenodo record. B5 is resolved.
* **The public history** contains no expert name, private files, secrets or workspace paths. B4 is resolved.
* **Frozen data:** the Phase 1–3 research data are unchanged.

## 3. What was corrected
| Item | Kind |
|---|---|
| `primRoots(1)` returned `roots: []` with `count: 1` | application defect (S1) — fixed |
| SymPy xgcd adapter used the polynomial `sympy.gcdex` | reference-adapter defect — fixed before any external run |
| External harness lacked factorisation, primitive roots and Pell; recorded only disagreements | harness gap — fixed |
| Workspace path in the progress log; history redaction did not cover paths | privacy hygiene — fixed (relative paths; redactor and scanner extended) |
| README / README_UK described an unreleased research branch and used "independent verification" | wording — fixed |
| THIRD_PARTY_NOTICES said 6.0.0 and omitted the optional verification tools | documentation — fixed |
| A limitation in the v0.4 draft said "eight" undecided survivors | my drafting error — corrected to five (H39, A054, A046, B008, B049) before the build |

## 4. What could not be executed
* SymPy, PARI/GP and SageMath (no package or network access).
* `lake build` (HTTP 403 when downloading the toolchain).
* Firefox, WebKit, Edge, Safari, and real online operation with the CDN resources.
* The SoftwareX Guide for Authors page; CI on GitHub.

## 5. Scientific limitations that remain
* **One project:** one code base, one engine family, four real defects.
* **Oracles:** implementation-independent but not author-independent; the author-independent external comparison is
  still missing.
* **Blinding:** procedural only, with local hash commitments (not pre-registration); seed grinding is not excluded.
* **Equivalence decisions:** one rater; five survivors undecided.
* **Clustered mutants:** the middle of the strategy ranking is not statistically resolved.
* **Timeouts:** counted as detections (7 of 82 in Phase 1, 12 of 71 in Phase 2).
* **Formal results:** unchecked; they concern models, not the JavaScript code.

## 6. Blocker status
| ID | Status |
|---|---|
| B1 | UNRESOLVED |
| B2 | UNRESOLVED |
| B3 | PARTIALLY RESOLVED |
| B4 | RESOLVED |
| B5 | RESOLVED |
| S1 | RESOLVED |
| S2 | UNRESOLVED |
| S3 | NOT APPLICABLE to the completed experiment (future only) |
| S4 | PARTIALLY RESOLVED |
| J1 (journal format) | UNRESOLVED |

Details: `REMAINING_BLOCKERS.md`.

## 7. Verdicts
Details: `PUBLICATION_READINESS_FINAL.md`.

| Target | Verdict |
|---|---|
| GitHub release | READY WITH DOCUMENTED LIMITATIONS (strongly recommended: B3 browser check first) |
| Zenodo final deposit | NOT READY; release candidate only |
| Preprint | READY WITH DOCUMENTED LIMITATIONS (after the code is public) |
| SoftwareX | NOT READY |

## 8. Archive safety
* The public bundle and the release-candidate archives are safe with respect to privacy and secrets.
* The private research bundles must never be published.

## 9. Exact next steps for the author
1. Run `bash external/run_external_wsl.sh --sage` (WSL) or `external\run_external_windows.ps1`; return the zip.
2. Run `bash formal/lean/check_lean.sh`; return `formal/lean/build_evidence/`.
3. Run `npx playwright install firefox webkit` and both browser scripts; run `M5.runTests()` in Safari with internet;
   return the JSON files and notes.
4. Decide:
   * the commit e-mail in the public history;
   * the supervisor contributor;
   * the portfolio link;
   * funding;
   * the version label (rc.1 pre-release or 7.0.0).
5. When satisfied, follow `release/v7.0.0/GITHUB_RELEASE_INSTRUCTIONS.md`, then
   `ZENODO_UPLOAD_INSTRUCTIONS.md`.
6. For a journal: rewrite as a SoftwareX OSP (≤ 3000 words, official template) after checking the Guide for Authors,
   or choose another venue for the full case study.
