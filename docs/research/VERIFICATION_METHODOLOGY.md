# Verification methodology (Recommendation 7, RQ1)

Implementation: `verification/mutation_study.py`, `verification/js_eval.js`, `verification/builtin_unit.js`,
`verification/harness.js`. Analysis: `scripts/analyze_verification.py`. Raw data:
`results/verification/verification_raw_data.csv`; summary: `results/verification/verification_results.csv`.

## 1. Objects of study (variants)

| Kind | Count | How produced | Purpose |
|---|---|---|---|
| CONTROL | 1 | unmodified v7.0 code | false-positive measurement |
| REAL | 4 | each independent v6.0 defect (M-1, M-3, M-4, M-5) re-introduced *alone* into v7.0 | ground truth: faults that really occurred in this AI-assisted code |
| HAND | 41 | hand-written mutants in 8 error classes (C1–C8), see `MUTATION_CATALOG.md` | targeted error classes |
| AUTO | 60 | sampled with seed 20261128 from all operator mutations (relational, arithmetic, equality, logical, BigInt constants 0n/1n/2n) on the lines of the number-theory functions | reduces the bias of hand-written mutants |

M-2 (`factorBig`) is not a separate REAL variant: in isolation its threshold change is harmless; it was a consequence
of M-1. **Isolation:** every variant is a patched copy of `source/modules` in a temporary directory, deleted after use.
No mutant is ever written to `source/` or shipped. Mutants that do not parse are excluded and counted.

## 2. Strategies

All strategies except `unit` call the *same* evaluator (`js_eval.js`) with a fixed task list, so every variant sees
exactly the same inputs.

| Strategy | Oracle? | Inputs | Size (calls / checks) |
|---|---|---|---|
| unit | expected values written by the developer | the project's own built-in tests (192 that run headless; v7 regression tests excluded) | 192 tests |
| boundary | yes (Python) | curated edge cases from the literature: 0, ±1, m = 1, invalid input, ψ₁…ψ₁₃, Carmichael numbers, 2¹²⁰⁰, perfect squares, inconsistent CRT, composite RSA primes | 111 / 111 |
| invariant | no (postconditions only) | textbook inputs (240/46, 35x + 22y = 1, Sunzi, D = 61, RSA 61·53) | 17 / 16 |
| property | no (postconditions only) | 150 random inputs per function | 2 048 / 2 048 |
| metamorphic | no (relations between outputs) | random inputs and transformed copies (symmetry, scaling, periodicity, multiplicativity, permutation) | 2 318 / 856 |
| differential | yes (independent Python implementations) | 150 random inputs per function | 1 865 / 1 865 |
| exhaustive (bounded) | yes (brute force) | all small inputs within fixed bounds | 39 423 / 39 423 |

**Mutation testing** is the *measurement* (mutation score = detected / non-equivalent mutants), not an eighth strategy.
**Formal verification** was not technically possible here (no proof assistant offline) — status *Pending*.
**Manual mathematical analysis** cannot be measured blind by the person who wrote the mutants; it was used to
*classify* survivors (equivalent or not), and a blind protocol for a second person is given in §6.

## 3. Detection rule

A variant is detected by a strategy if at least one check fails, or the run crashes, or it exceeds the time limit
(90 s per strategy, 180 s for unit). A hang is an observable failure in practice, so it counts as detection.

## 4. Metrics

* detection rate per strategy and class (detected / variants), Wilson 95 % CI;
* mutation score = detected / (all − equivalent) over HAND + AUTO;
* false-positive rate = detections on CONTROL (must be 0; any detection there is a defect of the strategy);
* false-negative rate = 1 − detection rate on non-equivalent variants;
* cost: checks executed and wall-clock seconds (two variants evaluated in parallel on 2 vCPUs, so absolute times are
  inflated; relative costs are meaningful);
* paired comparison: exact McNemar test on the variants where two strategies disagree.

## 5. Equivalent mutants

A mutant that no strategy detects is examined by hand. It is classified **equivalent** only with a written argument
that it computes the same function on the whole input domain; otherwise **not detected** (a false negative of every
strategy). The argument for each survivor is in `MUTATION_CATALOG.md`.

## 6. Blind manual-review protocol (for future work)
A second person (teacher or classmate) receives 10 random variants and the clean code without labels, has 15 minutes
per variant to find the change by mathematical reasoning only, and records found/not found and time. Compare with
the automated strategies on the same 10 variants.

## 7. Bias and validity
The hand mutants were written *after* the real defects were known, by the same AI assistant that helped write the
code. They therefore over-represent C6 (primality) and may be easier for strategies designed by the same person.
The AUTO mutants and the REAL defects are reported separately for that reason. Mutants are not representative of all
AI-generated errors (Just et al. 2014 showed that a share of real faults is not coupled to standard mutants).
