# Data availability

All data underlying the MATHCRYPT 7.0 research materials are in this repository under `results/` (raw and summary
CSV/JSON) and `figures/` (PNG generated from those CSVs). They are licensed CC BY 4.0 (like the documentation);
the code that produced them is MIT.

| Data set | Path | Produced by | Contents |
|---|---|---|---|
| Baseline (v6.0.0) | `results/baseline/` | `tests/run_builtin_suite.js` | built-in suite result before any change |
| Differential verification | `results/verification/differential_*` | `verification/differential.py` | per-property cases/failures; failing examples (JSON) |
| Verification study | `results/verification/verification_raw_data.csv` (+ summaries) | `verification/mutation_study.py`, `scripts/analyze_verification.py` | one row per variant × strategy |
| Complexity | `results/benchmarks/benchmark_raw_data.csv`, `operation_counts.csv`, `factorization_timeouts.csv` (+ summaries) | `benchmarks/complexity.js`, `scripts/analyze_complexity.py` | every timed trial; every input's operation count |
| Comparison | `results/benchmarks/benchmark_comparison.csv`, `comparison_inputs.json` | `benchmarks/compare_cpython.py` | identical inputs and timings for MATHCRYPT and CPython |
| SAC / BIC | `results/sac_bic/*.csv` | `experiments/sac_bic.py` | full SAC matrices, BIC summaries and significant pairs |

No personal data are contained in any data set. No data were collected from people.
Where data are *not* available: performance data for SageMath, PARI/GP and SymPy (not run; see
`docs/research/PLATFORM_COMPARISON.md`).
