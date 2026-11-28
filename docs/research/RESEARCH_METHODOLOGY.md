# Research methodology

This document describes *how* every number in the v7.0 research materials was produced. Detailed protocols:
`VERIFICATION_METHODOLOGY.md` (RQ1), `BENCHMARK_METHODOLOGY.md` (RQ2), `SAC_EXPERIMENTS.md` / `BIC_EXPERIMENTS.md`,
`comparison_methodology.md`.

## 1. Principles

1. **Test the shipped code.** Experiments load the real `source/modules/*.js` into Node through
   `verification/harness.js` (a minimal DOM stub). No re-implementation of MATHCRYPT is measured in its place.
2. **Independent oracles.** Expected values come from Python code that shares no code with MATHCRYPT
   (built-in `pow`, `math.gcd`, `math.isqrt`, sieves, brute force, Korselt's criterion, a different Miller–Rabin base
   set, a linear-recurrence Lucas oracle). Where an oracle uses the *same algorithm family* as the code under test
   this is stated (e.g. Miller–Rabin vs Miller–Rabin with different bases).
3. **Seeds and versions are recorded.** Seed 20261128 everywhere unless stated; software versions are written to
   `results/*/environment.json` or the CSV metadata.
4. **Raw data first.** Every summary table is computed by a script from a raw CSV in `results/`; the scripts are in
   the repository. Figures are produced from the same CSVs.
5. **Negative results are kept.** Failed hypotheses, oracle errors and timeouts are reported (e.g. V-1 in
   `MATHEMATICAL_ISSUES.md`, the boundary-oracle defect in `AI_VERIFICATION_STUDY.md`).
6. **Known vs new.** Known mathematical results are cited, not re-claimed. Nothing in these materials is presented as
   a new theorem.

## 2. Separation of quantities (RQ2)

| Quantity | How obtained | Unit |
|---|---|---|
| Theoretical complexity | literature (Knuth; Crandall & Pomerance) | asymptotic class |
| Arithmetic operation count | instrumented copies of the algorithms, asserted to return the same value as the shipped function on every input | divisions / modular multiplications |
| Bit complexity (estimate) | schoolbook cost model applied to the actual operand sizes during the run | modelled bit operations |
| Empirical time | `process.hrtime.bigint()` around batches of calls to the shipped function; no rendering, no counting inside the timed loop | ns per call |

## 3. Statistics

* Timing: median of ≥ 11 trials per point (31 for ≤ 512 bits), IQR, percentile bootstrap 95 % CI of the median
  (2 000 resamples). Scaling: OLS of log₂(y) on log₂(bits) over 128–2048 bits with a t-based 95 % CI. The slope is
  descriptive only.
* SAC: per cell exact binomial test of p = ½ (normal approximation for N > 20 000), Wilson 95 % CI.
  BIC: φ coefficient between binary avalanche variables; z = φ√N. Multiple comparisons: Holm (family-wise error)
  and Benjamini–Hochberg (false discovery rate), α = 0.05. Exhaustive cases report exact values without tests.
* Verification study: detection is binary per variant × strategy; rates with Wilson 95 % CIs; paired strategy
  comparison with the exact McNemar test on discordant pairs.

## 4. Threats to validity (summary; details in the paper draft)

* **Construct.** Mutants approximate real faults only partly (Just et al. 2014). Hand-written mutants were written by
  the same assistant that found the real defects.
* **Internal.** Oracle defects can create false alarms — one was found by the control run and fixed (documented).
  Timing on a shared 2-CPU container is noisy; this is why medians and CIs are reported.
* **External.** One code base, one runtime (V8). No claim transfers to GMP-based systems without new measurements.
* **Conclusion.** Small numbers of real defects (4) — percentages on them are anecdotal and reported as counts.

## 5. Reproduction

`REPRODUCIBILITY.md` at the repository root lists the commands, expected run times and checksums.
