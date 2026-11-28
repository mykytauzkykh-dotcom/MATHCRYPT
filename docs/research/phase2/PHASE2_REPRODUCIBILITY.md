# Phase 2 reproducibility instructions

Phase 2 re-uses the environment of `REPRODUCIBILITY.md` §1 (Linux, 2 vCPU, Node.js 22 / V8 12.4, Python 3.13,
Chrome for Testing 153). The Phase 1 steps in `REPRODUCIBILITY.md` §2 remain valid and were re-run. All Phase 2
scripts use only the Python standard library, except the external comparison (optional SymPy / cypari2 / Sage) and
the Lean sources (Lean 4 + Mathlib).

## 0. Restore the repository

```sh
git clone MATHCRYPT_research-v7.0-phase2.bundle MATHCRYPT && cd MATHCRYPT
git checkout research/v7.0-phase2
git log --oneline -12          # Phase 1 commits followed by the Phase 2 commits
sha256sum -c results/SHA256SUMS
```

The source zip (`release/v7.0.0/MATHCRYPT_7.0.0_source.zip`, built by `scripts/prepare_release.py`) contains the
same tree without git history and without `private/`.

## 1. Commands and expected results

| Task | Command | Time (ref.) | Deterministic | Expected |
|---|---|---|---|---|
| 1 Differential, v7 | `python3 verification/differential.py --out results/phase2/differential --label v7` | ≈ 70 s | yes | 20 properties, 2 126 334 cases, 0 failures; summary byte-identical to `results/verification/differential_summary.csv` |
| 1 Differential, v6.0.0 | extract `git show v6.0.0:source/modules/*` into a folder; `--src <folder> --label baseline_v6.0.0` | ≈ 45 s | yes | 15 102 failing cases: 14 998 (`strongLucas` absent) + 8 (`primality` absent) + 96 |
| 1 Browser suite | `CHROME_PATH=/path/to/chrome node tests/run_builtin_suite.js site/index.html` (and `offline/mathcrypt.html`) | ≈ 15 s | yes | 257/257 (v7), 248/248 (v6.0.0 build) |
| 2 Strong Lucas | `python3 -m verification.phase2.lucas_expansion` | ≈ 3 min | yes (fixed seed) | 187 inputs, 0 disagreements; certificates verified; survivors H20, A010, A022, A028, A050, A060 all detected |
| 2 Lucas tests | `python3 -m pytest tests/python` | ≈ 20 s | yes | all pass (30) |
| 3 Blinded: freeze | `python3 verification/phase2/blinded_study.py freeze` then **commit** | < 1 min | yes | `FREEZE_MANIFEST.json`; the recorded manifest hash is `2b725a17…` |
| 3 Blinded: seal | `python3 verification/phase2/blinded_study.py seal` then **commit** | ≈ 10 s | yes | refuses unless the manifest is committed and the suite unchanged; sealed hash `bab1acfb…67f2` |
| 3 Blinded: evaluate | `python3 verification/phase2/blinded_study.py evaluate --jobs 2` | ≈ 60–90 min | detection yes; seconds no | `blinded_raw_results.csv` |
| 3 Blinded: reveal + analysis | `… blinded_study.py reveal`; classify survivors in `equivalence_phase2.json`; `python3 verification/phase2/analyze_blinded.py` | < 1 min | yes | `blinded_scores.csv`, `blinded_summary.json` |
| 4 External comparison | `python3 external/compare_external.py export` then `run --tool selftest|sympy|pari|sage` | 1–5 min | yes | see `external/README_EXTERNAL.md`; only `selftest` was run here (1 996 cases, 0 disagreements) |
| 5 Lean | `cd formal/lean && lake exe cache get && lake build` | 10–40 min first time | — | **not run here**; see `formal/README.md` |
| 6 Equivalence | `python3 verification/phase2/equivalence_review.py`; `python3 verification/phase2/sensitivity.py` | ≈ 5 min | yes | `results/phase2/equivalence/*` |
| 8 Metadata | `python3 scripts/check_release_metadata.py` | < 1 s | yes | `release/v7.0.0/metadata_check.json`, all rules pass |
| 9 Release archive | `python3 scripts/prepare_release.py` | < 10 s | yes for content | `release/v7.0.0/MATHCRYPT_7.0.0_source.zip` (no `private/`) |

To repeat the blinded experiment with **new** mutants, do not reuse the recorded manifest: change nothing in the
frozen files, run `freeze`, commit, `seal`, commit, then evaluate. A different commit gives a different manifest
hash only if the frozen content changed; the seed depends on the manifest hash, so an unchanged suite reproduces
the same sample exactly — this is intended, and lets a third party verify the sample.

## 2. Windows / WSL

Recommended: WSL 2 with Ubuntu 24.04 (`wsl --install -d Ubuntu-24.04`), then inside WSL:

```sh
sudo apt update && sudo apt install -y python3 python3-pip nodejs npm git pari-gp
python3 -m pip install --user -r requirements-research.txt
```

Node 22 is required (`node -v`); if the distribution ships an older one, install it with `nvm install 22`. Chrome for
the browser suite: `npx playwright install chrome` or set `CHROME_PATH`. Native Windows also works for every Python
and Node step (use `py -3` and PowerShell paths); the shell lines above become e.g.
`py -3 verification\differential.py`. Installation of SymPy, PARI/GP, SageMath and Lean is described step by step in
`external/README_EXTERNAL.md` and `formal/README.md`.

## 3. What must and must not match
Must match exactly: differential summaries, built-in test outcome lists, Lucas inputs/certificates/verdicts,
`FREEZE_MANIFEST.json` content hashes (on the recorded commit), `SEALED_MUTANTS.json`, detection columns of
`blinded_raw_results.csv`, all analysis outputs. May differ: `seconds` columns, `created_utc` timestamps and timing
logs. A timeout counts as detection; on a much slower machine a timeout could flip a detection — compare the
`failing_checks` column (a timeout appears as text there).
