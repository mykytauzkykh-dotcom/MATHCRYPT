# Phase 4 progress log (final verification and release preparation)

Branch `research/v7.0-phase4`, created from `research/v7.0-phase3` (e0e2a4a). Earlier research branches are not
modified. Deliverables are collected outside the repository in `<workspace>/p4out` and listed in `SHA256SUMS_FINAL.txt`.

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
