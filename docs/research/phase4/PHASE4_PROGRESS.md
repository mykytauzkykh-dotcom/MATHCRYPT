# Phase 4 progress log (final verification and release preparation)

Branch `research/v7.0-phase4`, created from `research/v7.0-phase3` (e0e2a4a). Earlier research branches are not
modified. Deliverables are collected outside the repository (in the session's deliverables folder) and listed in `SHA256SUMS_FINAL.txt`.

## Resume instructions (always valid)
```sh
cd <repository root> && git checkout research/v7.0-phase4 && git log --oneline -3
cat docs/research/phase4/PHASE4_PROGRESS.md      # last entry = last completed step
```

## Environment facts (checked 29 Nov 2026)
* Network: the shell's allowlist blocks PyPI, files.pythonhosted.org, the Playwright CDN, conda-forge,
  raw.githubusercontent.com, Zenodo and the PARI site (curl status 000). GitHub returns 403. apt has no `pari-gp`.
* Local tools: Python 3.13 and Node 22. Playwright has Chromium 158 and Chrome for Testing 153 only — no Firefox,
  WebKit or Edge. No SymPy, cypari2, gp, Sage, Lean or elan.
* Consequence: B1 (external systems), B2 (Lean) and the Firefox/WebKit/Edge/Safari parts of B3 **cannot be executed
  here**. They are prepared for the author.

---
## Step 1 — restore and verify Phase 3 (done)
* Commit: e0e2a4a (research/v7.0-phase3); new branch research/v7.0-phase4.
* Commands:
  * `sha256sum -c SHA256SUMS_deliverables.txt`
  * `git bundle verify` on both bundles
  * `zipfile.testzip` on both zips
  * `sha256sum -c results/SHA256SUMS`
  * `git diff e0e2a4a -- results/verification results/phase2`
* Results:
  * all 13 deliverable checksums OK;
  * both bundles "okay";
  * source zip with 351 entries and raw-data zip with 23, no CRC errors;
  * repository results checksums OK;
  * frozen Phase 1/2 data unchanged.
* Remaining: steps 2–13.

## Step 7 (S1) + step 8 regression + step 4 browsers in this environment (done) — commit 1d3ca08
* **Fix.** `source/modules/m6.js` primRoots: for n = 1, roots = [0] (the trivial group (Z/1Z)^x = {[0]} is generated
  by [0]); count stays 1. Version label set to 7.0.0-rc.1 (core.js, package.json). Rebuilt with
  `python3 source/build.py`; site/index.html is byte-identical to offline/mathcrypt.html.
* **Tests.** The strict-xfail test became a normal test. It fails on the Phase 3 m6.js and passes after the fix.
  primRoots(1) was added to the field-check domain.
* **Results:**
  * pytest: 32 passed, 0 xfail;
  * field checks: 33 867 cases OK;
  * full differential: 2 126 334 cases, 0 failures, summary byte-identical to Phase 3;
  * built-in suite: 257/257 in Chrome 153 and Chromium 158, online and offline, on both builds;
  * UI smoke (tests/ui_smoke_phase4.js): 44/44 tabs, 0 page/console errors, 0 mobile overflow, CSV export exact,
    in both engines × online/offline × desktop/mobile.
  * Firefox, WebKit and Edge: NOT AVAILABLE. three.js (decorative) and the web font are not loaded (no internet).
* **Note.** m6.js is listed in the Phase 2 freeze manifest (source_modules_under_test). The blinded experiment is
  therefore reproducible from its historical commits (516d2e7/c4397d9), not from the rc.1 tree.
* **Files:** results/phase4/{field_checks_rc1.txt, differential/, browser/}.
* **Remaining:** B1 harness review/extension, B2 documentation, B4, B5, manuscript, release packages, audit.

## Step 2 — B1 external verification (UNRESOLVED; prepared) — commit c5d2099
* Commands:
  * `python3 external/compare_external.py export`
  * `run --tool selftest|sympy|pari|sage|gp`
  * mock gp: `GP_EXE=<mock> run --tool gp`
* Results:
  * no external tool available (attempt files in results/phase4/external/);
  * SymPy xgcd adapter defect fixed;
  * factor, primroots, primroots_n1 and pell added (344 inputs; the old 1 996 unchanged; old MATHCRYPT outputs
    unchanged);
  * self-test 2 340 cases / 0 disagreements; mock gp 2 340 / 0 (plumbing only);
  * new input checksum c6b77352…71bb written into both scripts.
* Files:
  * docs/research/phase4/EXTERNAL_VERIFICATION_FINAL.md
  * results/phase4/external/external_verification_results.json
  * external/results/selftest_raw.jsonl
  * results/phase4/external/MOCK_gp_*
* Blocker: B1 needs the author's run.

## Steps 3, 4, 6 — B2 / B3 / B5 — commit b6ec3e6
* **B2 (UNRESOLVED).** `check_lean.sh` was attempted and failed with curl 403 before `lake build`. The real log is
  in results/phase4/lean/. No sorry, admit or axiom. Theorem statements are listed verbatim. Docs:
  LEAN_VERIFICATION_FINAL.md, AXIOM_REPORT.md (expected axioms, not observed).
* **B3 (PARTIAL).** Chromium-based engines only; Firefox, WebKit, Edge, Safari and real online use untested.
  CROSS_BROWSER_VERIFICATION.md; results/phase4/browser/browser_results.json.
* **B5 (RESOLVED).** The Zenodo page and the DataCite API were fetched and reference [1] matches. Discrepancy: the
  6.0.0 record has no ORCID. A supervisor contributor exists in 6.0.0 → author decision.
  release/v7.0.0/ZENODO_METADATA_FINAL.{md,json}.

## Steps 5 (B4 preparation), 8–13 — documents (done)
* **Secret scan.** `scripts/scan_public_secrets.py` reviewed all hits:
  * three false positives (Diffie–Hellman UI text) and one code fragment;
  * one workspace path → redactor extended and the progress log changed to relative paths;
  * commit e-mail identities → author decision.
* **Manuscript v0.4:** targeted edits to the phases table, the abstract, §12–§15, limitations, reproducibility
  (Phase 4 regression table), availability, the reference note and the AI disclosure. PDF (17 pp.) and DOCX built.
* **Release documents:**
  * README / README_UK / THIRD_PARTY_NOTICES / CHANGELOG;
  * GITHUB_RELEASE_NOTES_v7.0.0.md, GITHUB_RELEASE_INSTRUCTIONS.md;
  * ZENODO_DESCRIPTION.md, ZENODO_UPLOAD_INSTRUCTIONS.md, ZENODO_METADATA_FINAL.*.
* **SoftwareX:** checklist, cover letter, highlights and file inventory. The Guide for Authors was not retrievable,
  so its items are marked [verify].
* **Regression:**
  * pytest 32/32 re-run on the final documentation commit;
  * 16/16 metadata checks;
  * frozen data unchanged;
  * FINAL_REGRESSION_REPORT.md, FINAL_TEST_RESULTS.json, REGRESSION_COMPARISON.csv.
* **Audit:** PHASE4_FINAL_AUDIT_REPORT.md, PUBLICATION_READINESS_FINAL.md, REMAINING_BLOCKERS.md.
* **Remaining:**
  * build the release-candidate archives (`git archive`);
  * rebuild and verify the public history from the final commit;
  * write PUBLIC_HISTORY_FINAL_VERIFICATION.md and SHA256SUMS_FINAL.txt (deliverables folder only, because they
    describe the final commit).
