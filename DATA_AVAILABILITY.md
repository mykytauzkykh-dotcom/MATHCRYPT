# Data availability

> **Status (Phase 3, 28 Nov 2026): not yet public.** These data sets are part of the unpushed local branch
> `research/v7.0-phase3` and of the archived source snapshot. They become public only when the author approves the
> 7.0.0 release (GitHub + new Zenodo version). Until then, statements such as "in this repository" refer to the
> author's local repository, which is available on request.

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
| Phase 2: differential + browser reruns | `results/phase2/differential/`, `results/phase2/browser/` | `verification/differential.py`, `tests/run_builtin_suite.js` | full reruns on v7 and v6.0.0 |
| Phase 2: strong Lucas | `results/phase2/lucas/` | `verification/phase2/lucas_expansion.py` | inputs, Pocklington certificates, standard primes, survivor re-evaluation |
| Phase 2: blinded mutation study | `results/phase2/blinded/` | `verification/phase2/blinded_study.py`, `analyze_blinded.py` | freeze manifest, sealed mutants, raw results, revealed catalogue |
| Phase 2: equivalence | `results/phase2/equivalence/` | `verification/phase2/equivalence_review.py`, `sensitivity.py` | behavioural comparison, sensitivity scenarios |
| Phase 3: field checks, browsers, methodology statistics, differential rerun | `results/phase3/` | `verification/phase3/*`, `tests/run_builtin_suite_multi.js` | post hoc field-gap demonstration, multi-engine browser runs, cluster bootstrap |
| Phase 2: external tools | `external/results/` | `external/compare_external.py` | self-test only; status files for SymPy/PARI/Sage = not available |

No personal data are contained in any data set. No data were collected from people.
Where data are *not* available: performance data for SageMath, PARI/GP and SymPy (not run; see
`docs/research/PLATFORM_COMPARISON.md`).
