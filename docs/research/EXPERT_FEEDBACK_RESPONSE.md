# Response to the feedback of an external expert

The seven recommendations are paraphrased from the author's summary (the original e-mail is private and is not
quoted). The expert's feedback is advice; it is **not** an endorsement of MATHCRYPT, and the expert is not a
co-author.

> **Naming policy (Phase 2):** the expert is not named in any file intended for publication. Only if the expert gives
> explicit permission may the name be added here, in
> `RESEARCH_QUESTIONS.md` and in `CHANGELOG.md`.

Status values: Completed · Partially completed · Pending · Not applicable (with justification).
"Completed" is used only where the result was checked by running code.

---

## Recommendation 1 — Define specific research questions

* **Remark.** Narrow the area; separate implementing known algorithms, confirming known results, and new results.
* **Problems found.** README "research objectives" described features; no measurable outcome; known results
  (e.g. 6ζ(3)/π² solvability density) were not labelled as confirmations.
* **Changes.** Two research questions with hypotheses, variables, controls and criteria; explicit table separating
  implementation / confirmation / potential novelty; literature positioning.
* **Mathematical justification.** n/a (methodological).
* **Experiments.** RQ1 → verification study; RQ2 → complexity experiments.
* **Real results.** See Recommendations 5 and 7.
* **Files.** `RESEARCH_QUESTIONS.md`, `RESEARCH_METHODOLOGY.md`.
* **Remaining limitations.** Literature search was targeted, not systematic; novelty is case-study scale and not
  established beyond this project.
* **Status: Completed** (as a research design; novelty itself is *not* claimed).

## Recommendation 2 — Compare with existing platforms

* **Remark.** Objective comparison with SageMath, PARI/GP, CrypTool.
* **Problems found.** No comparison existed.
* **Changes.** Functional comparison (from official documentation, with sources and dates) separated from performance;
  performance comparison MATHCRYPT vs CPython integers on identical inputs with fixed versions; exact commands to extend
  it to PARI/GP and SageMath.
* **Experiments / results.** `results/benchmarks/benchmark_comparison.csv` (see `PLATFORM_COMPARISON.md`).
* **Files.** `PLATFORM_COMPARISON.md`, `comparison_methodology.md`, `benchmark_comparison.csv`.
* **Remaining limitations.** SageMath, PARI/GP and SymPy could not be installed in the working environment (package
  downloads blocked), so **no** performance numbers are reported for them. MATHCRYPT is not claimed to be better.
* **Status: Partially completed.**

## Recommendation 3 — Mathematical correctness and Miller–Rabin

* **Remark.** Possible mismatch between the number of Miller–Rabin bases and the claimed deterministic bound.
* **Problems found.** Confirmed (Critical, M-1): 12 bases 2…37 with the 13-base bound 3.3·10²⁴. The composite
  ψ₁₂ = 318 665 857 834 031 151 167 461 = 399 165 290 221 · 798 330 580 441 was reported prime, and the factoriser then
  returned it as a prime factor (M-2). Also found: `modpow` with negative exponent (M-3), `isqrt` overflow above
  2¹⁰²⁴ (M-4), a duplicated RSA routine without primality check (M-5).
* **Changes.** 13 bases (2…41) ⇒ deterministic for n < ψ₁₃ = 3 317 044 064 679 887 385 961 981; above ψ₁₃, strong Lucas
  test and the label "probable (not a proof)"; consistent thresholds; input validation; 9 regression tests.
* **Mathematical justification.** Sorenson & Webster, Math. Comp. 86 (2017) 985–1003, Thm 1.1 (values of ψ₁₂, ψ₁₃);
  Baillie & Wagstaff, Math. Comp. 35 (1980) 1391–1417 (strong Lucas test). The bound is tied to the base *set*; the
  count of bases alone is not a justification. Adding base 41 alone is insufficient above ψ₁₃ (ψ₁₃ passes all 13).
* **Experiments.** Independent differential verification: 20 properties, 2 126 334 cases (sieve to 2·10⁶, strong
  pseudoprimes and Carmichael numbers, ψ₁…ψ₁₃, random 64-bit numbers against a different deterministic base set,
  Mersenne primes, Euclid/Bézout/CRT/Diophantine/Pell/φ/Jacobi/λ/RSA).
* **Real results.** v6.0.0: 96 failing cases from real defects; v7.0: 0 failing cases.
* **Files.** `MATHEMATICAL_ISSUES.md`, `MATHEMATICAL_VERIFICATION.md`, `verification/differential.py`,
  `results/verification/differential_*`.
* **Remaining limitations.** No primality certificate above ψ₁₃; no formal proofs; PARI/GP/SageMath not used as oracles.
* **Status: Completed** (for the defects and checks listed).

## Recommendation 4 — SAC and BIC

* **Remark.** Go beyond average avalanche; implement SAC and BIC with proper statistics.
* **Problems found.** Only the average share of changed bits for SHA via Web Crypto existed.
* **Changes.** SAC matrices, deviations, Wilson CIs, exact/normal tests with Holm and BH corrections; BIC via φ
  coefficients; N = 10³, 10⁴, 10⁵ with fixed seeds; exhaustive AES S-box; negative control; Research Lab 2.0 runs SAC
  and BIC live in the browser. RSA and classical ciphers explicitly excluded with justification.
* **Real results.** SHA-256 and MATHCRYPT's mulberry32 pass SAC (0 Holm rejections at every N); the negative control
  fails (994/1 024). mulberry32 **fails BIC**: output bits j and j + 14 are perfectly correlated for flips of high
  input bits — explained by its final `t ^ (t >>> 14)` step. Passing SAC/BIC is not presented as proof of security.
* **Files.** `SAC_EXPERIMENTS.md`, `BIC_EXPERIMENTS.md`, `results/sac_bic/*.csv`, `figures/sac_*.png`.
* **Remaining limitations.** Only 32/64-bit-input functions; no higher-order criteria.
* **Status: Completed.**

## Recommendation 5 — Computational complexity

* **Remark.** Separate theoretical complexity, operation counts, bit complexity and time.
* **Problems found.** These were mixed in UI texts and the benchmark tab.
* **Changes.** Separate measurement of each quantity; instrumented copies asserted equal to shipped functions;
  medians, IQR, bootstrap CIs; factorisation with hard time limit; environment captured.
* **Real results.** Operation counts linear (slopes 1.00); constants match theory (Euclid 0.588 vs 0.584 steps/bit —
  a confirmation of a known result); measured time exponents 1.33 (Euclid), 2.13 (modpow) — below the schoolbook
  2 and 3 in this size range; no asymptotic conclusion drawn from them. Pollard ρ: 2 of 5 80-bit semiprimes correctly
  reported incomplete within 10 s.
* **Files.** `COMPLEXITY_ANALYSIS.md`, `BENCHMARK_METHODOLOGY.md`, `results/benchmarks/*`, `figures/complexity_*.png`.
* **Additional result.** The strong Lucas step costs 19–26 % of primality time above ψ₁₃ (`lucas_share.csv`).
* **Remaining limitations.** One machine; random inputs only for timing.
* **Status: Completed.**

## Recommendation 6 — Reproducibility and open source

* **Changes.** Pinned versions, seeds, raw data, scripts, SHA-256 manifest, CI job for the research layer,
  REPRODUCIBILITY.md, DATA_AVAILABILITY.md, updated README/README_UK/CHANGELOG/SECURITY/CONTRIBUTING/notices; release
  notes, source archive script and CITATION draft for v7.0.0.
* **Not done (by instruction).** No push, no merge, no GitHub Release, no Zenodo upload, no DOI invented; 6.0.0 untouched.
* **Files.** root files, `release/v7.0.0/`, `.github/workflows/ci.yml`.
* **Status: Completed** (publication **Pending** the author's permission).

## Recommendation 7 — Verification of AI-assisted mathematical code

* **Changes.** Controlled study: 7 strategies × (4 real defects + hand and automatic mutants) + unmutated control;
  mutants applied only to temporary copies; metrics: detection, mutation score, false-positive/negative rates, cost,
  McNemar tests.
* **Real results.** Control: 0 false positives (after one oracle defect, found by the control, was fixed).
  The project's own 192 unit tests detected **0 of 4** real defects but 57 % of 93 non-equivalent mutants.
  Literature-derived boundary tests: 81 % of mutants (79 % of randomly sampled operator mutants) and 4/4 real defects
  — partly by construction (written after the defects were known; stated as a bias). Differential 68 %, bounded
  exhaustive 70 %, property 57 %, metamorphic 46 %, invariant checks 33 %; all strategies together 84 %.
  8 of 101 mutants were equivalent. *(Phase 2 correction: six mutants located in the strong-Lucas code survived — the
  five detected post hoc by the full differential suite plus A022; all six are detected by the Phase 2 Lucas suite.)*
  Strong-Lucas mutants survived all strategies because the only large primes
  were Mersenne primes; a component-level oracle detects them.
* **Files.** `AI_VERIFICATION_STUDY.md`, `MUTATION_CATALOG.md`, `VERIFICATION_METHODOLOGY.md`,
  `results/verification/verification_results.csv`, `verification_raw_data.csv`.
* **Remaining limitations.** One project; hand mutants written by the same AI assistant; no formal-verification arm;
  manual analysis used only to classify survivors.
* **Status: Completed** (formal verification arm: **Pending**).
