---
title: "Mathematical Verification and Computational Analysis of AI-Assisted Cryptographic Software: A MATHCRYPT Case Study"
author: "Mykyta Uzkykh"
subtitle: "Kharkiv Collegium Private Lyceum, Kharkiv, Ukraine · ORCID 0009-0001-7704-8083"
date: "Draft v0.2 (Phase 2 revision) — 28 November 2026 — not peer reviewed — not submitted"
---

<!-- Note for the author (remove before submission): only you are listed as author. An external expert gave written
feedback; the expert is not a co-author and is not named anywhere without permission. The Phase 1 text of this
draft (v0.1) is preserved in paper/history_PAPER_DRAFT_v0.1.md; every change is listed in
docs/research/phase2/PHASE2_AUDIT_REPORT.md §9. -->

# Abstract {.unnumbered}

MATHCRYPT is a browser-based educational and research platform for Diophantine equations, number theory and
cryptography, developed by a secondary-school student with the help of AI coding assistants. Version 6.0.0 shipped
with 248 passing automated tests. Its Miller–Rabin test used the first 12 prime bases but claimed the deterministic
bound that holds only for the first 13. As a result, the strong pseudoprime ψ₁₂ = 318 665 857 834 031 151 167 461
was reported prime. Four further defects concerned input validation, very large integers and a duplicated RSA
routine. The shipped tests detected none of them.

We correct the defects and verify the number-theoretic core against independent oracles on 2 126 334 cases. This
run was repeated in full in an independent second phase, with identical results. We then examine three further
questions:

* **Verification strategies.** We compare seven strategies on the real defects and on 101 seeded mutants. We
  report scores as ranges over all defensible equivalent-mutant decisions: 0.74–0.90 for literature-derived
  boundary tests and 0.53–0.64 for the project's own unit tests. To reduce investigator bias, a pre-registered
  *blinded* experiment froze the test suite (hash-committed) before 100 fresh evaluation mutants were generated
  from a seed derived from that commitment.
* **Complexity.** We separate theoretical complexity, operation counts, a bit-cost model and measured time.
* **Avalanche criteria.** We distinguish average avalanche, SAC and BIC for the platform's pseudo-random generator.

On 100 blinded mutants, boundary tests again rank first (0.64, range 0.54–0.75) and textbook invariants last, but
the middle of the ranking changes, and five of the seven scores are lower than on the Phase 1 mutants. One blinded mutant
reveals a real oracle gap: no strategy checks the "probable" flag of the factorisation routine. Every strong-Lucas mutant that had survived the first phase is detected once the suite includes
52 Pocklington-certified non-Mersenne primes. The first phase had used only Mersenne primes, for which the Lucas
ladder is empty. Lean 4 formalisations of three models were written but could not be machine-checked in our
environment. We report them as unverified.

All results come from a single project. Code and data will be published with release 7.0.0 and are not yet public.

**Keywords:** AI-assisted software, mathematical software verification, mutation testing, blinded evaluation,
equivalent mutants, differential testing, Miller–Rabin, strong Lucas test, strong pseudoprimes, computational
complexity, strict avalanche criterion, bit independence criterion, reproducibility.

# Introduction {#sec:intro}

AI coding assistants make it possible for a single student to build a large interactive mathematics application.
They also make it easy to produce code whose documentation states guarantees that the code does not meet. In
mathematical and cryptographic software such mismatches are dangerous because they are invisible on ordinary inputs:
a primality test that is wrong only on rare structured composites passes every textbook example.

MATHCRYPT 6.0.0 [1] illustrates the problem. It was deposited on Zenodo with 248 passing tests. After expert
feedback suggested a closer look at the Miller–Rabin bound, an audit confirmed a false guarantee
(Section [7](#sec:defects)). This paper turns the episode into two research questions:

* **RQ1.** How effective are different verification strategies at detecting mathematical and implementation errors
  in AI-assisted number-theoretic and cryptographic software?
* **RQ2.** How do theoretical complexity, arithmetic operation counts, bit complexity and empirical time relate in
  selected number-theoretic algorithms?

We also extend the platform's avalanche analysis from a single average to SAC and BIC (Section [9](#sec:sacbic)).
The work was carried out in two phases:

* **Phase 1** produced the fixes, the verification study and the experiments.
* **Phase 2** was an independent re-verification. It completed the runs that an external audit could not finish,
  closed the coverage gap behind the surviving Lucas mutants, ran a blinded mutation experiment, re-examined every
  equivalent-mutant decision, and attempted formal verification.

## Contributions {.unnumbered}

Every contribution is empirical or methodological, and its scope is one code base. No new mathematical theorem is
claimed.

1. **Documented real defects** in AI-assisted number-theoretic code, with fixes, independent re-verification, and a
   precise mapping between the five documented defects and the four that are evaluated experimentally
   (Section [7](#sec:defects)).
2. **A controlled comparison of seven verification strategies** with real defects as ground truth. Results are
   reported as ranges over equivalent-mutant decisions, not as single points (Section [10](#sec:rq1)).
3. **A blinded mutation experiment** that separates test design from mutant generation through commitment and a
   hash-derived seed. To our knowledge this is uncommon in single-project case studies (Section [11](#sec:blinded)).
4. **A coverage-gap analysis:** "special" inputs, here Mersenne primes, can make a component's core loop trivially
   empty. We close the gap with certified non-Mersenne primes (Section [11](#sec:blinded)).
5. **A four-way separation of complexity measures** (Section [8](#sec:complexity)), and **a SAC/BIC analysis** in
   which SAC passes and BIC fails for a structural reason (Section [9](#sec:sacbic)).

# Related work {#sec:related}

* **Primality testing.** Miller's test [2] and Rabin's probabilistic version [3] underlie most practical primality
  tests. For a fixed base set the test is deterministic below the smallest strong pseudoprime to all bases in the set.
  These values ψₘ were extended by Jaeschke [4] and, for m = 12 and 13, by Sorenson and Webster [5]. The
  Baillie–PSW test combines a strong base-2 test with a strong Lucas test [6]; no counterexample is known.
  Pocklington-style certificates [13] and Maurer's construction of provable primes [15] give independently checkable
  primality proofs.
* **Verification techniques.** Mutation analysis [7] measures test-suite strength by seeded faults. Just et al. [8]
  showed that mutants are a useful but imperfect substitute for real faults. Equivalent mutants are undecidable in
  general and are usually classified by hand [16]. Metamorphic testing [9] addresses the oracle problem,
  property-based testing originates with QuickCheck [10], and differential testing [11] compares independent
  implementations. Interactive theorem provers such as Lean 4 [17] with Mathlib [18] allow machine-checked proofs.
* **Complexity.** Average-case analysis of Euclid's algorithm (Heilbronn, Dixon) and classical bit-complexity bounds
  are surveyed by Knuth [12] and by Crandall and Pomerance [13].
* **Avalanche criteria.** SAC and BIC were introduced by Webster and Tavares [14].

To our knowledge, based on a targeted but not systematic search of 28 November 2026, no prior work compares these
verification strategies on *AI-assisted number-theoretic* code using its own real defects as ground truth. We
position this paper as a small case study, not as a general result.

# Mathematical foundations {#sec:foundations}

* **Diophantine equations.** Linear equations ax + by = c are solvable iff g = gcd(a, b) divides c, and all solutions
  are (x₀ + (b/g)t, y₀ − (a/g)t). The extended Euclidean algorithm yields Bézout coefficients. The RSA private
  exponent is the solution d of ed − φ(n)k = 1.
* **CRT.** Congruences x ≡ rᵢ (mod mᵢ) can be merged when rᵢ ≡ rⱼ (mod gcd(mᵢ, mⱼ)).
* **Pell's equation.** x² − Dy² = 1 is solved by the continued fraction of √D.
* **Miller–Rabin.** For odd n with n − 1 = 2ˢd, a base a is a witness unless aᵈ ≡ 1 or a^(2ʲd) ≡ −1 (mod n) for
  some j < s.
* **Strong Lucas test** (Selfridge parameters P = 1, Q = (1 − D)/4, Jacobi(D, n) = −1). With n + 1 = 2ˢd, d odd, n
  passes if U_d ≡ 0 or V_{d·2ʳ} ≡ 0 (mod n) for some 0 ≤ r < s [6]. For a Mersenne number n = 2ᵖ − 1, n + 1 is a
  power of two, so d = 1 and the binary ladder that computes U_d, V_d performs no steps. This fact matters in
  Section [11](#sec:blinded).
* **Pocklington's theorem** [13, 15]. If n − 1 = F·R with F > √n fully factored, a^(n−1) ≡ 1 (mod n) and
  gcd(a^((n−1)/q) − 1, n) = 1 for every prime q | F, then n is prime.

Pre- and postconditions and invariants for every algorithm are in `docs/research/MATHEMATICAL_VERIFICATION.md`.

# Research questions and hypotheses {#sec:rq}

| Hypothesis | Statement |
|---|---|
| H1.1 | Example-based unit tests detect fewer mathematical-guarantee defects than oracle-based strategies. |
| H1.2 | Oracle-free strategies (property, metamorphic) catch most arithmetic-logic defects but miss defects on rare structured inputs. |
| H1.3 | Literature-derived boundary tests detect the real defects at a fraction of the cost. |
| H1.4 (Phase 2) | The ranking of strategies is robust to equivalent-mutant decisions and persists on blinded, independently generated mutants. |
| H2.1 | Operation counts are linear in bit length. |
| H2.2 | Over 128–2048 bits, measured time grows with an exponent below the schoolbook bit-complexity exponent. |
| H2.3 | Primality testing becomes measurably slower above ψ₁₃. |

# Methodology {#sec:method}

* **Code under test.** The shipped JavaScript modules are loaded into Node.js 22 (V8 12.4, the engine family of
  Chrome) with a minimal DOM stub; no re-implementation is measured. The built-in test suite also runs in Chrome for
  Testing 153.
* **Oracles.** Python 3.13 code that shares no code with MATHCRYPT:
  * built-in arbitrary-precision arithmetic, sieves, brute force and Korselt's criterion;
  * a deterministic 64-bit Miller–Rabin with a *different* base set;
  * two Lucas oracles: a linear recurrence (Phase 1) and 2×2 matrix powers (Phase 2), neither using the binary
    ladder of the code under test;
  * Pocklington certificates checked by a separate verifier.
* **Variants (RQ1).**
  * four real v6.0.0 defects, re-introduced one at a time into the corrected code;
  * 41 hand-written mutants in eight error classes;
  * 60 operator mutants sampled with a fixed seed;
  * in Phase 2, 100 blinded mutants from a separate operator catalogue (Section [11](#sec:blinded));
  * the unmodified code as a negative control.
* **Metrics.** Detection rate with Wilson intervals, mutation score, false positives on the control, cost, exact
  McNemar tests, and sensitivity of every score to equivalent-mutant decisions.
* **Complexity (RQ2).**
  * batched timing with warm-up, 11–31 trials, medians with bootstrap CIs;
  * operation counts from instrumented copies that are verified to return identical results;
  * a schoolbook bit-cost model.
* **SAC/BIC.** Exact or sampled estimation (N = 10³, 10⁴, 10⁵), binomial tests, φ coefficients, Holm and
  Benjamini–Hochberg corrections.

Seed 20261128 is used throughout. Details are in `docs/research/*METHODOLOGY.md` and
`docs/research/phase2/BLINDED_MUTATION_PROTOCOL.md`.

# Software architecture {#sec:arch}

MATHCRYPT is a single static HTML file, built from 26 JavaScript modules by a standard-library Python script. It
uses BigInt arithmetic, works offline as a PWA and has a bilingual UI. The v7.0 research layer adds `verification/`,
`benchmarks/`, `experiments/`, `scripts/`, `external/` and `formal/`, all of which are for development only. It
also adds an in-app *Research Lab 2.0* that labels every result as live, recorded (with the SHA-256 of its source
file) or theoretical.

# Mathematical verification: defects found {#sec:defects}

Table: Documented defects of v6.0.0 and their experimental counterparts.

| ID | Defect | Consequence | Evaluated as |
|---|---|---|---|
| M-1 | 12 MR bases, bound of 13 bases claimed | ψ₁₂ (= 399 165 290 221 · 798 330 580 441) reported prime | R1 |
| M-2 | factorisation trusted M-1 | wrong "complete" factorisation of ψ₁₂ | covered by R1 |
| M-3 | `modpow` with e < 0 returned 1 | silent wrong value | R2 |
| M-4 | `isqrt` seeded with `Number(n)` | crash for n > 2¹⁰²⁴ | R3 |
| M-5 | second RSA routine skipped the primality check | silent wrong decryption for composite p | R4 |

**Five documented defects, four evaluated variants.** M-2 is not an independent fault. The factorisation routine is
correct given a correct primality test, and it fails only because it calls the faulty test of M-1. Re-introducing
M-1 (variant R1) therefore reproduces M-2. A separate "M-2 only" variant would be identical to the corrected code, so
the RQ1 study evaluates four real variants (R1–R4) that cover all five documented defects.

The fix uses 13 bases, which are deterministic below ψ₁₃ = 3 317 044 064 679 887 385 961 981 [5]. Above ψ₁₃ it adds a
strong Lucas test and labels the answer *probable*. Adding base 41 alone would not suffice, because ψ₁₃ passes all
13 bases.

**Differential verification.** The corrected code agrees with the oracles on all 2 126 334 cases (20 properties).
An external audit had re-executed 2 080 666 of these cases before its time limit. Phase 2 completed the full run in
67.5 s and reproduced the Phase 1 summary byte-for-byte. On the v6.0.0 code:

* the properties whose functions exist in v6.0.0 fail on 96 cases, all attributable to M-1…M-5;
* the two properties for functions introduced in 7.0 (`primality`, `strongLucas`) fail by absence on 8 and 14 998
  cases respectively;
* the total is 15 102 failing cases (Phase 1 and Phase 2 agree).

# Computational complexity analysis {#sec:complexity}

![Measured time relative to 128 bits versus schoolbook bit-complexity scaling (dashed); Node/V8, medians.](figures/complexity_theory_vs_empirical.png){#fig:complexity width=70%}

Table: Fitted log–log slopes over 128–2048 bits (from `results/benchmarks/scaling_fits.csv`).

| Algorithm | ops/bit at 2048 bits | slope of ops | slope of time [95 % CI] | schoolbook bit exponent |
|---|---|---|---|---|
| Euclid | 0.588 | 1.002 | 1.33 [1.30, 1.36] | 2 |
| Extended Euclid | 0.587 | 1.002 | 1.26 [1.17, 1.35] | 2 |
| modpow | 1.503 | 1.002 | 2.13 [1.69, 2.56] | 3 |
| Miller–Rabin (primes) | 19.48 | 1.001 | 2.11 [1.64, 2.58] | 3 |

* **H2.1 is supported**, with constants that match theory: Euclid's mean is 12 ln 2 · ln 2 / π² ≈ 0.584 steps per
  bit [12]; modpow uses 1.5 multiplications per exponent bit; Miller–Rabin uses 13 × 1.5.
* **H2.2 is supported in this range.** V8 operates on 2–32 limbs here and per-call overheads dominate. This does not
  contradict the asymptotic bounds; a timing curve over one size range can neither confirm nor refute an asymptotic
  statement.
* **H2.3 holds, but weakly.** For prime inputs, time grows ×9.0 from 64 to 128 bits while Miller–Rabin
  multiplications grow ×2.03. This is consistent with the added Lucas test above ψ₁₃ ≈ 2⁸¹·⁵. However, the Lucas step
  alone accounts for only 19–26 % of the total above ψ₁₃, so most of the jump comes from Miller–Rabin on two-limb
  operands.

Pollard ρ completed all semiprimes up to 72 bits. At 80 bits it gave up on 2 of 5 within a 10 s limit and correctly
flagged them as incomplete.

# Cryptographic statistical analysis {#sec:sacbic}

![SAC estimates p(i, j); grey = 0.5 (ideal). Left to right: MATHCRYPT mulberry32, negative control, SHA-256 (64 input bits), AES S-box (exact).](figures/sac_heatmaps.png){#fig:sac width=100%}

Table: Average avalanche, SAC and BIC; N = 100 000 unless noted (from `results/sac_bic/`).

| Function | average avalanche | max \|p − ½\| | SAC cells rejected (Holm) | BIC pairs rejected (Holm) |
|---|---|---|---|---|
| mulberry32 output (MATHCRYPT) | 0.5000 | 0.0051 | 0 / 1 024 | 31 / 15 872 |
| SHA-256, 64-bit inputs | 0.5000 | 0.0059 | 0 / 16 384 | 0 / 2 088 960 |
| x·2654435761 mod 2³² (control) | 0.2705 | 0.5000 | 994 / 1 024 | 2 142 / 15 872 |
| AES S-box (exhaustive, exact) | 0.5049 | 0.0625 | — | — (max \|φ\| = 0.134) |

The generator's average avalanche and SAC are indistinguishable from ideal, yet BIC finds pairs with |φ| = 1.
Output bits j and j + 14 change together when a high input bit is flipped, because the last step XORs t with
t >>> 14.

This is a property of a non-cryptographic generator used only for reproducible experiments, not a security
vulnerability in MATHCRYPT. It shows concretely why an average avalanche value cannot substitute for SAC and BIC.
RSA and classical ciphers are excluded because the criteria are not meaningful for them.

# AI-assisted code verification (RQ1) {#sec:rq1}

![Share of non-equivalent variants detected, by strategy and error class (Phase 1).](figures/verification_heatmap.png){#fig:verif width=75%}

Table: Phase 1 detection results. The score is shown under the Phase 1 equivalence decisions (93 non-equivalent mutants) and as a range over all scenarios S4–S3 of Section [10.1](#sec:sensitivity).

| Strategy | Real (of 4) | Score, Phase 1 decisions [95 % CI] | Range S4–S3 | Checks |
|---|---|---|---|---|
| unit (project's 192 tests) | 0 | 0.570 [0.468, 0.666] | 0.525–0.639 | 192 |
| boundary (literature-derived) | 4\* | 0.806 [0.715, 0.874] | 0.743–0.904 | 111 |
| invariant (textbook inputs) | 0 | 0.333 [0.246, 0.434] | 0.307–0.373 | 16 |
| property-based | 1 | 0.570 [0.468, 0.666] | 0.525–0.639 | 2 048 |
| metamorphic | 1 | 0.462 [0.365, 0.563] | 0.426–0.518 | 856 |
| differential | 1 | 0.677 [0.577, 0.764] | 0.624–0.759 | 1 865 |
| bounded exhaustive | 1 | 0.699 [0.599, 0.783] | 0.644–0.783 | 39 423 |
| any strategy | 4 | 0.839 [0.751, 0.900] | 0.772–0.940 | — |

\* The boundary set was written after the real defects were known, so its result on real defects is partly circular.
The blinded experiment (Section [11](#sec:blinded)) addresses this bias.

**False alarms.** No strategy raised a false alarm on the unmodified code. This holds after the control run exposed
one defect in our own boundary oracle, which we fixed and report.

**Comparisons.**

* The unit suite tied with property-based testing overall (exact McNemar p = 1). However, it missed every real
  defect and 5 of 6 primality mutants.
* Boundary testing beat every other strategy (exact McNemar p ≤ 0.021 in all six comparisons).

**Survivors in the Lucas component.** Six mutants survived all seven strategies: H20, A010, A022, A028, A050 and
A060. v0.1 of this draft said "five"; the five it meant are those detected post hoc by the full differential suite,
and A022 is a sixth that changes only `strongLucas(3)`.

## Sensitivity to equivalent-mutant decisions {#sec:sensitivity}

Phase 2 re-examined all 23 Phase 1 survivors (`docs/research/phase2/EQUIVALENCE_REVIEW.md`).

* **The eight Phase 1 equivalents are confirmed by proof.** For H14 the earlier argument assumed Newton convergence
  within 200 iterations; a new integer AM–GM argument removes that assumption. A behavioural comparison on targeted domains found no input that separates any of the eight from the original code. It confirmed H40 as non-equivalent with a prime just above ψ₁₃: the factorisation routine's `probable` flag differs, and no strategy checks that flag.
* **Equivalence changes only the denominator**, because equivalent mutants are undetected by definition. We
  therefore recompute every score under five scenarios:
  * S4: no equivalents (101 mutants);
  * S0/S1: the Phase 1 decisions (93);
  * S2: also mutants that differ only outside the evaluator interface or the documented preconditions (86);
  * S3: also the three undecided mutants (83).
* **The ranking of all seven strategies is identical in every scenario.** Absolute scores move by up to ±0.10, which
  is why Table 4 reports ranges.

# Phase 2: closing the Lucas gap and blinded evaluation {#sec:blinded}

## Strong Lucas coverage {.unnumbered}

All large primes used in Phase 1 were Mersenne primes. For these, d = 1, so the binary Lucas ladder computing U_d and
V_d never executes (Section [3](#sec:foundations)). Phase 2 added three groups of inputs.

* **52 non-Mersenne primes from 84 to 2048 bits, all above ψ₁₃.** Each was generated with a Pocklington
  certificate [15] and re-checked by a separate verifier. The 2-adic valuation s of n + 1 ranges from 1 to 224, so
  the ladder and the squaring loop both execute.
* **10 primes from published specifications** [19, 20, 21]. Two of these were also re-proved here by Pocklington
  certificates. The remaining eight are supported by the specifications and an independent BPSW-style test; they are
  not proved here.
* **125 structured composites:**
  * ψ₁₂ and ψ₁₃;
  * all 25 strong Lucas pseudoprimes below 2·10⁵, found by an independent matrix-power oracle; the list starts
    5459, 5777, 10877 and agrees with OEIS A217255;
  * balanced semiprimes of certified primes;
  * twin-prime products;
  * Chernick Carmichael numbers above ψ₁₃;
  * prime squares and cubes;
  * Proth-form composites;
  * multiples of small Selfridge D values.

**Results.** The shipped 7.0 code agreed with the oracles on all 187 inputs and on a small-n API contract
(1001 values). Every Lucas-located Phase 1 survivor is now detected:

* H20, A010, A028 and A050 are detected end-to-end through `primality()` on certified primes;
* A022 and A060 are detected only through the exported `strongLucas` function, because inside `primality()` the
  inputs that distinguish them never reach the Lucas step.

## Blinded mutation experiment {.unnumbered}

**Protocol** (pre-registered and committed before any evaluation mutant existed):

1. The full test suite was serialised and hashed: the seven Phase 1 strategies plus a new component strategy
   `lucas_p2`. The manifest was committed to git.
2. A separate operator catalogue (AOR, ROR, LCR, SOR, RVR, UOI, SDL) was applied to all lines of the number-theory
   functions, with no hand-picked lines. This produced 319 candidates, from which the Phase 1 mutants were excluded.
3. 100 mutants were sampled with a seed equal to SHA-256 of the committed manifest. Their specifications were sealed
   and committed before evaluation.
4. Results carry only opaque IDs until reveal.

**Execution.**

* All 100 sampled mutants compiled.
* The control run raised no false alarm in any of the eight strategies.
* After reveal, the 29 mutants that no strategy detected were classified by the pre-registered rules, supported by
  behavioural probes that compare complete outputs:

  | Category | Count |
  |---|---|
  | proved equivalent | 16 |
  | differ only outside the evaluator interface or the documented precondition | 10 |
  | not equivalent | 1 |
  | undecided | 2 |

Table: Blinded mutation scores. Main column: proved equivalents removed (denominator 84). Range: from no equivalents (100) to proved, restricted and undecided all removed (72).

| Strategy | Detected (of 100) | Score [95 % CI] | Range | Phase 1 (S0) |
|---|---|---|---|---|
| boundary | 54 | 0.643 [0.536, 0.737] | 0.540–0.750 | 0.806 |
| differential | 47 | 0.559 [0.453, 0.661] | 0.470–0.653 | 0.677 |
| metamorphic | 44 | 0.524 [0.418, 0.627] | 0.440–0.611 | 0.462 |
| bounded exhaustive | 41 | 0.488 [0.384, 0.593] | 0.410–0.569 | 0.699 |
| property-based | 40 | 0.476 [0.373, 0.582] | 0.400–0.556 | 0.570 |
| unit | 38 | 0.452 [0.350, 0.559] | 0.380–0.528 | 0.570 |
| invariant | 27 | 0.321 [0.231, 0.427] | 0.270–0.375 | 0.333 |
| `lucas_p2` (Phase 2) | 36 | 0.429 [0.328, 0.535] | 0.360–0.500 | — |
| any Phase 1 strategy | 57 | 0.679 [0.573, 0.769] | 0.570–0.792 | 0.839 |
| any strategy | 71 | 0.845 [0.753, 0.907] | 0.710–0.986 | — |

**Findings.**

* **Ranking.** The order of the seven Phase 1 strategies is identical in all four equivalence scenarios. Against
  Phase 1, the extremes are preserved: boundary testing is first, and textbook invariants are last. The middle
  changes: differential and metamorphic testing move up, exhaustive and unit testing move down (Spearman ρ ≈ 0.70
  between the two rankings). H1.4 is therefore only partially supported.
* **Absolute scores are mostly lower** than on the Phase 1 mutants: lower by 0.09–0.21 for five strategies, about
  equal for invariants (−0.01), and higher for metamorphic testing (+0.06). This is consistent with the design bias
  that the blinded experiment was meant to remove.
* **Boundary testing** detected more blinded mutants than unit, invariant, property-based, exhaustive and
  metamorphic testing (exact McNemar p ≤ 0.013, unadjusted). Against differential testing the difference was not
  significant (p = 0.065). Unit and property-based testing tied again (p = 0.77).
* **The Lucas gap is confirmed on mutants that did not exist when the suite was frozen.** Fourteen mutants, all in
  the strong Lucas and Jacobi code, are detected only by `lucas_p2`. The union rises from 57 to 71 of 100
  (p = 0.0001).
* **B093 exposes an oracle gap.** The mutant inverts the `probable` flag of `factorBig` (for example, 17 becomes
  "probable"), and no strategy checks that flag.
* **Value-only oracles miss user-visible errors.** Several restricted survivors change what a learner sees: the
  displayed period length of √D, CRT step texts, or a Pell step value. In an educational tool these are real
  defects.
* **Timeouts.** Twelve mutants were detected only through timeouts (hangs or large slowdowns; the control never
  timed out). Without them the union falls to 0.70. Boundary testing still ranks first and invariant testing last.

Full details are in `docs/research/phase2/BLINDED_RESULTS.md`.

# Comparison with existing platforms {#sec:platforms}

MATHCRYPT differs from SageMath, PARI/GP, CrypTool and SymPy in purpose: education, a single offline file, and
bilingual step-by-step explanations. It is weaker in scope and rigour: no primality certificates in the application,
factorisation limited to about 80-bit semiprimes, and a young single-author code base.

* **Performance** was measured only against CPython integers on identical inputs (`PLATFORM_COMPARISON.md`).
* **SymPy, PARI/GP and SageMath could not be installed** in either phase, because the environment had no network
  access. Phase 2 provides a ready comparison harness (`external/compare_external.py`) and installation instructions
  for Windows/WSL. Its plumbing was checked against Python built-ins (1 996 cases, 0 disagreements). **No result is
  reported for systems that were not run.**

# Formal verification {#sec:formal}

Lean 4 [17] with Mathlib [18] sources were written for three targets:

* a model of `modpow` (correctness modulo m);
* a model of the extended Euclidean algorithm (Bézout identity, and the result is a greatest common divisor in the
  divisibility sense, for any quotient choice);
* the numerical facts behind defect M-1 (ψ₁₂ is composite, passes the 12 bases 2…37, fails base 41, ψ₁₂ < ψ₁₃), from
  which the v6.0.0 claim is refuted formally.

**These files have not been machine-checked:** Lean could not be installed. We therefore make no claim of formal
verification. Two clarifications apply even after a successful check:

* the theorems concern hand-written *models* of the algorithms, not the JavaScript implementation, which is linked to
  the models only by review and testing;
* theorems proved with `native_decide` additionally trust the Lean compiler.

# Discussion {#sec:discussion}

**Tests written from examples confirm examples.** The false guarantee in v6.0.0 was a statement about every integer
below ψ₁₃. This is a *finite* set, but with about 3.3·10²⁴ elements it is far too large to test exhaustively, so the
statement cannot be checked by testing alone. (v0.1 of this draft wrongly called it an infinite set.) Only checks
derived from the *literature on that statement* (the ψₘ values) or from an independent oracle on the right inputs
could expose the defect.

Three further lessons generalise beyond this project, with the caveat of a single case study.

* **"Special" inputs can be special in the wrong way.** Mersenne primes made the Lucas ladder empty and hid
  ladder defects. Choosing inputs that exercise the *structure* of an algorithm, here n + 1 with a large odd part,
  matters more than choosing large inputs.
* **Oracles are code too.** A negative control run is cheap. It caught an oracle defect that would otherwise have
  been reported as a bug in MATHCRYPT.
* **Equivalent-mutant decisions move scores** by up to ±0.10 here. Single-point mutation scores overstate precision.
* **Mutants written by the test designer flatter the tests.** Five of the seven strategies scored 0.09–0.21 lower on
  blinded mutants generated after the suite was frozen.

For AI-assisted code, the main risk we observed is not arithmetic slips, which random and property-based tests
catch, but confident documentation of guarantees that the implementation does not meet.

# Threats to validity {#sec:threats}

**Construct validity.**

* Mutants are an imperfect proxy for real faults [8].
* Operator catalogues determine which faults are represented. The blinded catalogue was fixed before sampling but was
  designed with general knowledge of the code.
* The four real defects are few, so for them we report counts, not rates.

**Internal validity.**

* *Investigator bias.* One investigator, assisted by one AI system, wrote the code fixes, the tests, the hand
  mutants and the analysis. Phase 2 mitigates this only procedurally (pre-registration, hash commitment,
  hash-derived seed, opaque IDs). This is not human double-blinding.
* *Post hoc test design.* The boundary strategy and the Phase 2 Lucas strategy were written after defects or
  survivors were known. Their scores on those defects are partly circular. The blinded sample excludes all Phase 1
  mutants for this reason.
* *Oracle defects.* One occurred and was caught by the control run.
* *Oracle independence.* The JavaScript cross-check of the extended Euclid uses the same algorithm, so it tests the
  arithmetic library, not the algorithm design. The Python oracles use different algorithms.
* *Equivalence judgements.* These were made by the same investigator. The sensitivity analysis bounds their effect.
* *Timing.* Shared virtual CPUs are noisy, and timeouts count as detection. In the blinded experiment, 12 of the 71
  detected mutants were detected only through timeouts. Scores without them are reported.
* *Oracle coverage of output fields.* Strategies compare values, not every returned field or displayed text. Phase 2
  found two surviving mutants (H40, B093) that change the returned `probable` flag, and several that change only
  displayed explanations.

**External validity.**

* One project, one language runtime (V8) and one platform (Linux).
* The browser suite ran only in Chromium-based Chrome, not in Firefox or Safari.
* AI-generated defects in other code bases may differ.

**Conclusion validity.**

* Many comparisons were made. McNemar p-values are not adjusted across all tables and should be read as descriptive.
* Confidence intervals assume independent mutants, which is approximate for mutants in the same function.

# Limitations {#sec:limits}

* **No machine-checked formal proofs.** The Lean sources are unverified.
* **No primality certificates inside the application above ψ₁₃.** The answer is labelled probable.
* **SageMath, PARI/GP and SymPy were not run.**
* **One machine.**
* **Random rather than worst-case timing inputs.**
* **Eight of the ten standard primes are not certified here.**

# Reproducibility {#sec:repro}

All scripts, seeds, raw data and checksums are in the repository (`REPRODUCIBILITY.md` and
`docs/research/phase2/PHASE2_REPRODUCIBILITY.md`). Deterministic outputs are byte-identical on re-run; this was
confirmed independently in Phase 2 for the differential summaries and the built-in test outcomes.

# Future work {#sec:future}

* Check the Lean files with `lake build` and extend them to Jacobi, CRT and the strong Lucas recurrence.
* Run the external comparison with PARI/GP as a proving oracle.
* Add a check of the `probable` flag and of displayed step texts. This was deliberately *not* done in Phase 2,
  because the suite was frozen for the blinded experiment.
* Repeat the blinded experiment with mutants generated by an established tool and by a second person.
* Study other AI-assisted mathematical code bases.

# Conclusion {#sec:conclusion}

A passing suite of 248 tests did not protect MATHCRYPT from a false primality guarantee. In this case study the most
effective additions were:

* checks derived from the literature on each stated guarantee;
* independent oracles for internal components;
* inputs chosen to exercise the structure of an algorithm;
* a negative control.

The ranking of verification strategies is stable under every defensible equivalent-mutant decision. On blinded
mutants, its extremes persist (boundary testing first, textbook invariants last), but its middle does not, and most
scores are lower. Operation counts
confirmed known constants, while timing on V8 grew more slowly than schoolbook bit complexity in the tested range.
MATHCRYPT's generator passes SAC but fails BIC for a structural reason. All results come from one project and are
offered as a reproducible case study.

# AI assistance {.unnumbered}

The MATHCRYPT code base was written with the help of AI coding assistants. The v7.0 audit, fixes, experiments, the
Phase 2 re-verification and this draft were prepared with an AI assistant (Claude, Anthropic) under the author's
direction. This includes test design, mutant generation, the Lean sources and the text. Every number in this draft
is produced by scripts in the repository, and the author is responsible for checking and defending it.

# References {.unnumbered}

[1] M. Uzkykh, *MATHCRYPT 6.0: An Interactive Computational Research Platform for Diophantine Equations, Number
Theory, and Modern Cryptography*, version 6.0.0, Zenodo, 2026. doi:10.5281/zenodo.24540765.

[2] G. L. Miller, Riemann's hypothesis and tests for primality, *J. Comput. System Sci.* 13(3) (1976) 300–317.
doi:10.1016/S0022-0000(76)80043-8.

[3] M. O. Rabin, Probabilistic algorithm for testing primality, *J. Number Theory* 12(1) (1980) 128–138.
doi:10.1016/0022-314X(80)90084-0.

[4] G. Jaeschke, On strong pseudoprimes to several bases, *Math. Comp.* 61(204) (1993) 915–926.
doi:10.1090/S0025-5718-1993-1192971-8.

[5] J. Sorenson, J. Webster, Strong pseudoprimes to twelve prime bases, *Math. Comp.* 86(304) (2017) 985–1003.
doi:10.1090/mcom/3134.

[6] R. Baillie, S. S. Wagstaff Jr., Lucas pseudoprimes, *Math. Comp.* 35(152) (1980) 1391–1417.
doi:10.1090/S0025-5718-1980-0583518-6.

[7] Y. Jia, M. Harman, An analysis and survey of the development of mutation testing, *IEEE Trans. Softw. Eng.* 37(5)
(2011) 649–678. doi:10.1109/TSE.2010.62.

[8] R. Just, D. Jalali, L. Inozemtseva, M. D. Ernst, R. Holmes, G. Fraser, Are mutants a valid substitute for real
faults in software testing?, *Proc. FSE 2014*, 654–665. doi:10.1145/2635868.2635929.

[9] T. Y. Chen, F.-C. Kuo, H. Liu, P.-L. Poon, D. Towey, T. H. Tse, Z. Q. Zhou, Metamorphic testing: a review of
challenges and opportunities, *ACM Comput. Surv.* 51(1) (2018) Art. 4. doi:10.1145/3143561.

[10] K. Claessen, J. Hughes, QuickCheck: a lightweight tool for random testing of Haskell programs, *Proc. ICFP 2000*,
268–279. doi:10.1145/351240.351266.

[11] W. M. McKeeman, Differential testing for software, *Digital Technical Journal* 10(1) (1998) 100–107.

[12] D. E. Knuth, *The Art of Computer Programming, Vol. 2: Seminumerical Algorithms*, 3rd ed., Addison-Wesley, 1997.

[13] R. Crandall, C. Pomerance, *Prime Numbers: A Computational Perspective*, 2nd ed., Springer, 2005.
doi:10.1007/0-387-28979-8.

[14] A. F. Webster, S. E. Tavares, On the design of S-boxes, *Advances in Cryptology — CRYPTO '85*, LNCS 218,
Springer, 1986, 523–534. doi:10.1007/3-540-39799-X_41.

[15] U. M. Maurer, Fast generation of prime numbers and secure public-key cryptographic parameters, *J. Cryptology*
8(3) (1995) 123–155. doi:10.1007/BF00202269.

[16] L. Madeyski, W. Orzeszyna, R. Torkar, M. Józala, Overcoming the equivalent mutant problem: a systematic
literature review and a comparative experiment of second order mutation, *IEEE Trans. Softw. Eng.* 40(1) (2014)
23–42. doi:10.1109/TSE.2013.44.

[17] L. de Moura, S. Ullrich, The Lean 4 theorem prover and programming language, *Automated Deduction — CADE 28*,
LNCS 12699, Springer, 2021, 625–635. doi:10.1007/978-3-030-79876-5_37.

[18] The mathlib Community, The Lean mathematical library, *Proc. CPP 2020*, ACM, 367–381.
doi:10.1145/3372885.3373824.

[19] L. Chen, D. Moody, K. Randall, A. Regenscheid, A. Robinson, *Recommendations for Discrete Logarithm-based
Cryptography: Elliptic Curve Domain Parameters*, NIST SP 800-186, 2023. doi:10.6028/NIST.SP.800-186.

[20] A. Langley, M. Hamburg, S. Turner, *Elliptic Curves for Security*, RFC 7748, 2016. doi:10.17487/RFC7748.

[21] Standards for Efficient Cryptography Group, *SEC 2: Recommended Elliptic Curve Domain Parameters*, version 2.0,
2010.

[22] OEIS Foundation, The On-Line Encyclopedia of Integer Sequences, sequences A014233 (ψₘ) and A217255 (strong Lucas
pseudoprimes), https://oeis.org.

<!-- Reference check (Phase 2, 28 Nov 2026): [2], [3], [5], [6], [10], [13], [15]–[20] were checked against publisher,
DOI or author pages; [4], [7]–[9], [14] were checked in Phase 1. [11] was confirmed only as "Digital Technical
Journal, 1998" (volume/pages not independently confirmed); [12], [21], [22] are standard references without DOI.
Details: docs/research/phase2/REFERENCE_VERIFICATION.md. -->

# Data and code availability {.unnumbered}

**Not yet public.** The code (MIT) and data (CC BY 4.0) are in the author's local branch `research/v7.0-phase2`,
which has not been pushed, and in an archived source snapshot available from the author on request. They will be
published with MATHCRYPT 7.0.0 (GitHub release and a new version of Zenodo record 10.5281/zenodo.24540765) only
after the author's approval. No 7.0.0 DOI exists yet, and none is cited here.
