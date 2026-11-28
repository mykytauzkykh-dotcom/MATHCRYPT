# Reproducibility (MATHCRYPT 7.0 research materials)

Everything reported in `docs/research/` and `paper/` is produced by scripts in this repository from raw data in
`results/`. This page lists what to run, what you should get, and how to check it.

## 1. Environment used for the recorded results

| Item | Value |
|---|---|
| Date | 28 November 2026 |
| Hardware | Intel Xeon @ 2.10 GHz, 2 logical CPUs, 7.8 GB RAM (cloud container) |
| OS | Linux 6.18 x86-64 |
| Node.js / V8 | v22.23.5 / 12.4.254.21 (same engine family as Chrome) |
| Browser for the built-in suite | Chrome for Testing 153.0.8010.12 (Playwright) |
| Python | 3.13.18 — packages pinned in `requirements-research.txt` |
| Global seed | `20261128` (all PRNGs: mulberry32 in JS, `random.Random` and NumPy PCG64 in Python) |
| Source commit | the commit of the `research/v7.0` branch that contains this file (see `git log`) |

## 2. Commands (in order) and expected results

| Step | Command | Time (ref. machine) | Deterministic? | Expected |
|---|---|---|---|---|
| Build | `python3 source/build.py` | < 1 s | yes (byte-identical, tested) | `site/index.html` = `offline/mathcrypt.html` |
| App tests | `node tests/run_builtin_suite.js site/index.html` | ≈ 10 s | yes | all built-in tests pass |
| Repository tests | `python3 -m pytest tests/python` | ≈ 15 s | yes | all pass (includes the quick differential run) |
| Differential verification | `python3 verification/differential.py` | ≈ 70 s | yes | 20 properties, 2 126 334 cases, 0 failures |
| …on the v6.0.0 code | `git show v6.0.0:source/modules/<f>` into a folder, then `--src <folder> --label baseline_v6.0.0` | ≈ 45 s | yes | 7 failing properties (see `BASELINE_TEST_RESULTS.md`) |
| Verification study | `python3 verification/mutation_study.py --auto 60 --jobs 2` then `python3 scripts/analyze_verification.py` | ≈ 70–90 min | detection results yes; seconds no | `results/verification/verification_*.csv` |
| Complexity | `node benchmarks/complexity.js && python3 scripts/analyze_complexity.py` | ≈ 2 min | counts yes; times no | operation counts identical; times within noise |
| Comparison | `python3 benchmarks/compare_cpython.py` | ≈ 1 min | results yes; times no | `results_agree = True` everywhere |
| SAC / BIC | `python3 experiments/sac_bic.py` | ≈ 1 min | yes | identical CSVs |
| App data | `python3 scripts/export_lab_data.py && python3 source/build.py` | < 2 s | yes | Research Lab 2.0 shows the same tables |

"Deterministic" means byte-identical output for the same seed and software versions. Timings are never
byte-identical; compare medians and operation counts, not individual times.

## 3. Checking results

* `results/SHA256SUMS` lists SHA-256 checksums of every file in `results/`, `figures/` and the built application.
  Verify with `sha256sum -c results/SHA256SUMS` (Linux) or `shasum -a 256 -c` (macOS).
* Every recorded block shown in the app's *Research Lab 2.0* carries the SHA-256 of the CSV it came from.
* For deterministic outputs, re-run and compare checksums. For timings, compare the medians and the fitted slopes
  (`scaling_fits.csv`) — expect the slopes, not the absolute times, to transfer between machines.

## 4. What will differ on another machine
Absolute times; the time-based slopes may change by a few tenths (CPU, V8 version); the `seconds` column of the
verification study. Operation counts, verification outcomes, SAC/BIC statistics and all mathematical results must
not differ — if they do, please open an issue.
