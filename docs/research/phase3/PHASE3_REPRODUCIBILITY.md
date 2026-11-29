# Phase 3 reproducibility instructions

The environment is the same as in `REPRODUCIBILITY.md` §1 (Linux, 2 vCPU, Node.js 22 / V8 12.4, Python 3.13).
Phase 1 and Phase 2 instructions remain valid (`REPRODUCIBILITY.md`, `docs/research/phase2/PHASE2_REPRODUCIBILITY.md`).
All Phase 3 scripts use only the Python standard library and Node.js, apart from the optional external systems and
Lean.

## 0. Restore
```sh
git clone MATHCRYPT_research-v7.0-phase3.bundle MATHCRYPT && cd MATHCRYPT
git checkout research/v7.0-phase3
sha256sum -c results/SHA256SUMS
```
The bundle is the **private** history (it contains the expert's name in Phase 1/2 commits). For anything public use
the publication-safe history built in step 7 below.

## 1. Commands and expected results

| Task | Command | Time (ref.) | Deterministic | Expected |
|---|---|---|---|---|
| 1 Field checks | `python3 verification/phase3/field_checks.py` | ≈ 100 s | yes | 33 866 cases, `OK` |
| 1 Post hoc demonstration | `python3 verification/phase3/gap_demo.py` | ≈ 30–60 min | yes (timeouts are machine-dependent) | `results/phase3/field_gap_demo.csv`: H40 and B093 detected, control clean |
| 1 Regression suite | `python3 -m pytest -q tests/python` | ≈ 2 min | yes | all pass; 1 expected failure (`primRoots(1)`) |
| 1 Differential | `python3 verification/differential.py --out results/phase3/differential --label v7.0.0-phase3` | ≈ 70 s | yes | 2 126 334 cases, 0 failures; summary identical to Phase 2 |
| 4 Browsers | `node tests/run_builtin_suite_multi.js site/index.html results/phase3/browser` (and `offline/mathcrypt.html`) | ≈ 1 min | yes | 257/257 online and offline per available engine; unavailable engines recorded as such |
| 5 Methodology statistics | `python3 verification/phase3/methodology_stats.py` | ≈ 10 s | yes (seeded bootstrap) | `results/phase3/methodology_stats.json` |
| 2 External systems | `bash external/run_external_wsl.sh [--sage]` or `.\external\run_external_windows.ps1` | 5–60 min | yes | zip of `external/results/` to send back |
| 3 Lean | `cd formal/lean && bash check_lean.sh` (or `check_lean.ps1`) | 10–40 min | — | `build_evidence/` to send back |
| 7 Public history | `bash scripts/make_public_history.sh . <new-dir> private/name_patterns.txt` then `bash scripts/verify_public_history.sh <new-dir> private/name_patterns.txt` | < 1 min | yes (except the gc pack layout) | `RESULT: PASS`; commit map `<new-dir>.commit_map.tsv` |
| 8 Metadata | `python3 scripts/check_release_metadata.py` | < 1 s | yes | all rules PASS |
| 9 Manuscript | `sh paper/build_latex.sh`; `sh paper/build_docx.sh` | ≈ 1 min | text yes (PDF metadata no) | `paper/PAPER_DRAFT.pdf`, `paper/PAPER_DRAFT.docx`, `paper/latex/main.tex` |
| 10 Release archive | `python3 scripts/prepare_release.py` | < 10 s | yes | `release/v7.0.0/MATHCRYPT_7.0.0_source.zip` (no `private/`) |

## 2. Frozen data — do not regenerate
* `results/verification/` (Phase 1) and `results/phase2/` (Phase 2) are frozen.
* Phase 3 scripts only read them. `methodology_stats.py` re-analyses them; it writes only to `results/phase3/`.
* The blinded manifest and sealed file cite the **local** commit hashes 516d2e7 and c4397d9. In the public history
  these commits have new hashes; see the commit map.

## 3. Returning results from your computer
* **External systems:** attach the zip printed at the end of the script, `MATHCRYPT_external_results_<date>.zip`.
* **Lean:** zip `formal/lean/build_evidence/` and attach it.
* **Check before sending:** the inputs checksum must be `c6b77352…71bb` (the scripts check it). Lean's
  `build_evidence/environment.txt` must report the exit status of `lake build`.

Nothing returned will be reported until it has been read and checked against these hashes.
