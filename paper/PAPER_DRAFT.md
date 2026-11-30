---
title: "Empirical Verification of AI-Assisted Mathematical Software: A Case Study of the MATHCRYPT Number-Theory and Cryptography Platform"
author: "Mykyta Uzkykh"
subtitle: "Kharkiv Private Lyceum \"Kharkiv Collegium\", Kharkiv, Ukraine · ORCID 0009-0001-7704-8083"
date: "Draft v0.4 (Phase 4, release candidate 7.0.0-rc.1) — 29 November 2026 — not peer reviewed — not submitted"
---

<!-- Note for the author (remove before submission): only you are listed as author. An external expert gave written
feedback; the expert is not a co-author and is not named anywhere without permission. Earlier texts: v0.1 in
paper/history_PAPER_DRAFT_v0.1.md, v0.2 and v0.3 in paper/history_PAPER_DRAFT_v0.{2,3}.md. Changes: docs/research/phase2/PHASE2_AUDIT_REPORT.md §9
docs/research/phase3/PHASE3_FINAL_AUDIT_REPORT.md and docs/research/phase4/PHASE4_FINAL_AUDIT_REPORT.md. -->

# Abstract {.unnumbered}

MATHCRYPT is a browser-based educational platform for Diophantine equations, number theory and cryptography,
written by a secondary-school student with the help of AI coding assistants. Version 6.0.0 shipped with 248 passing
tests. Its Miller–Rabin test used the first 12 prime bases but claimed the deterministic bound that is known only
for the first 13, so the strong pseudoprime ψ₁₂ = 318 665 857 834 031 151 167 461 was reported prime. None of the
shipped tests detected this, nor four further defects.

This case study asks how well different verification strategies detect such errors in AI-assisted mathematical
software. The approach was:

* **Fix and cross-check.** We corrected the defects and checked the number-theoretic core against
  implementation-independent oracles on 2 126 334 cases. The run was repeated three times with identical results.
* **Compare seven strategies.** We compared them on the four real defects, on 101 seeded mutants and, in a
  procedurally blinded experiment, on 100 mutants sampled after the test suite had been frozen and its hash
  committed (locally; not publicly pre-registered).

**Main findings.**

* **The extremes are robust.** Boundary tests derived from the literature on each stated guarantee ranked first in
  every analysis: 0.64 on the blinded mutants, first in 98 % of cluster-bootstrap resamples. Tests built from
  textbook examples ranked last.
* **The middle is not resolved.** The order of the other strategies is not statistically resolved, because mutants
  cluster on few source lines.
* **Mutant origin matters.** Mutants written by the test designer gave higher scores than blinded ones for five of
  the seven strategies.
* **Inputs must exercise the algorithm's structure.** Mersenne primes leave the strong Lucas ladder empty, which
  hid every Lucas defect until certified non-Mersenne primes were added.
* **Value-only oracles miss fields and displayed text.** Two surviving mutants inverted a returned "probable" flag,
  and several changed displayed step texts. New post hoc checks detect them.

**Not completed.** The planned comparisons with SymPy, PARI/GP and SageMath and the machine-checking of the Lean 4
proofs could not be run in our environment, which had no access to the required downloads. Browser testing covered
only Chromium-based engines. These items are reported as not done.

**Scope.** All results come from one project and are not claimed to generalise.

**Keywords:** AI-assisted software, mathematical software, software verification, mutation testing, equivalent
mutants, differential testing, test oracles, Miller–Rabin, strong Lucas test, strong pseudoprimes, reproducibility.

# Introduction {#sec:intro}

AI coding assistants let a single student build a large interactive mathematics application. They also make it easy
to produce code whose documentation states guarantees that the code does not meet. In mathematical software such
mismatches are dangerous because ordinary inputs do not reveal them: a primality test that is wrong only on rare
structured composites passes every textbook example.

MATHCRYPT 6.0.0 [1] illustrates the problem. After expert feedback suggested a closer look at the Miller–Rabin bound,
an audit confirmed a false guarantee (Section [7](#sec:defects)).

**Central question.** *What does it take to verify AI-assisted mathematical software empirically, and which
verification strategies actually detect its errors?* We study it as RQ1 on one code base. RQ2 (complexity) and an
avalanche analysis (SAC/BIC) are secondary.

The work was done in three phases, all by the author with one AI assistant:

| Phase | Work done |
|---|---|
| 1 | Fixes, the strategy study and the experiments |
| 2 | **Re-executed verification** in a new session: full re-runs, closing of the Lucas coverage gap, the procedurally blinded experiment, review of equivalent mutants |
| 3 | Closing of the output-field gap, multi-browser and offline testing, a methodology audit, and preparation of external and formal checks |
| 4 | Release verification: a fix for `primRoots(1)`, release-candidate regression, UI smoke tests, review and extension of the external-comparison adapters, and confirmation of the Zenodo record |

An audit commissioned by the author, and carried out without the assistant, independently re-executed part of the
Phase 1 verification. It is the only verification that is independent in the human sense.

## Contributions and their status {.unnumbered}

No new mathematical theorem is claimed. The contributions are an empirical case study plus reusable artefacts.

| Kind | Content | Where |
|---|---|---|
| Known mathematical results (used, not claimed) | ψ₁₂, ψ₁₃ [4, 5]; strong Lucas / BPSW [6]; Pocklington and Maurer [13, 15]; Euclid's average step count [12]; SAC/BIC [14] | §3, §8, §9 |
| Empirical findings of this case study | five real defects and their detection; strategy scores with sensitivity ranges and cluster-bootstrap intervals; the Mersenne coverage gap; the output-field gap; SAC passes but BIC fails for MATHCRYPT's generator | §7–§12 |
| Reusable artefacts | hash-committed blinded mutation protocol and scripts; implementation-independent oracles; certified test primes; output-field checks; external-comparison harness; Lean models (not yet checked) | repository |
| Unconfirmed novelty | We found no prior comparison of these strategies on AI-assisted number-theoretic code that uses its own real defects as ground truth. This rests on a targeted, **not systematic**, search (28 Nov 2026) and is not claimed as established | §2 |

# Related work {#sec:related}

* **Primality testing.**
  * Miller's test [2] and Rabin's probabilistic version [3] underlie most practical primality tests. For a fixed set
    of bases the test is deterministic below the smallest strong pseudoprime to all of them.
  * These values ψₘ were extended by Jaeschke [4] and, for m = 12 and 13, by Sorenson and Webster [5]; see also
    OEIS A014233 [22].
  * The Baillie–PSW test combines a strong base-2 test with a strong Lucas test [6].
  * Pocklington certificates [13] and Maurer's construction [15] give primality proofs that anyone can check.
* **Verification techniques.**
  * Mutation analysis [7] measures how strong a test suite is by seeding faults. Just et al. [8] showed that mutants
    are a useful but imperfect substitute for real faults.
  * Equivalent mutants are undecidable in general and are usually classified by hand [16].
  * Metamorphic testing [9] addresses the oracle problem. Property-based testing originates with QuickCheck [10].
    Differential testing [11] compares implementations.
  * Lean 4 [17] with Mathlib [18] supports machine-checked proofs.
* **Complexity and avalanche criteria.** Knuth [12] and Crandall and Pomerance [13] cover the complexity
  background. Webster and Tavares [14] introduced SAC and BIC.

# Mathematical foundations (known results) {#sec:foundations}

* **Linear Diophantine equations.** ax + by = c is solvable iff g = gcd(a, b) divides c. All solutions are
  (x₀ + (b/g)t, y₀ − (a/g)t). The RSA private exponent d solves ed − φ(n)k = 1.
* **CRT.** Congruences x ≡ rᵢ (mod mᵢ) can be merged iff rᵢ ≡ rⱼ (mod gcd(mᵢ, mⱼ)) for all pairs.
* **Pell's equation.** The fundamental solution of x² − Dy² = 1 is a convergent of the continued fraction of √D,
  taken at the end of the first period (or of the second, if the period is odd).
* **Strong probable-prime test.** For odd n with n − 1 = 2ˢd, d odd, n passes to base a iff aᵈ ≡ 1 or
  a^(2ʲd) ≡ −1 (mod n) for some 0 ≤ j < s.
* **Strong Lucas test.** Selfridge parameters: D is the first of 5, −7, 9, … with Jacobi(D, n) = −1, P = 1,
  Q = (1 − D)/4. With n + 1 = 2ˢd, d odd, n passes iff U_d ≡ 0 or V_{d·2ʳ} ≡ 0 (mod n) for some 0 ≤ r < s [6].
  For a Mersenne number n = 2ᵖ − 1, n + 1 is a power of two, so d = 1 and the binary ladder that computes U_d, V_d
  performs no steps.
* **Pocklington's criterion** [13, 15]. Suppose n − 1 = F·R with F > √n and F fully factored. If for every prime
  q | F some a satisfies a^(n−1) ≡ 1 (mod n) and gcd(a^((n−1)/q) − 1, n) = 1, then n is prime.

# Research questions and hypotheses {#sec:rq}

| Hypothesis | Statement |
|---|---|
| H1.1 | Example-based unit tests detect fewer guarantee-level defects than oracle-based strategies. |
| H1.2 | Oracle-free strategies (property-based, metamorphic) catch most arithmetic-logic defects but miss defects on rare structured inputs. |
| H1.3 | Literature-derived boundary tests detect the real defects at a fraction of the cost. |
| H1.4 | The ranking of strategies is robust to equivalent-mutant decisions and persists on blinded mutants. (Added in Phase 2, after the Phase 1 results were known.) |
| H2.1 | Operation counts are linear in bit length. |
| H2.2 | Over 128–2048 bits, measured time grows with an exponent below the schoolbook bit-complexity exponent. |
| H2.3 | Primality testing becomes measurably slower above ψ₁₃. |

# Methodology {#sec:method}

**Code under test.** The shipped JavaScript modules were loaded into Node.js 22 (V8 12.4) with a minimal DOM stub.
The built-in suite also ran in real browsers (Section [13](#sec:browsers)).

**Oracles.** All oracles are *implementation-independent*: they are Python 3.13 code that shares no code with
MATHCRYPT and usually uses a different algorithm. They include:

* sieves, brute force and Korselt's criterion;
* a 64-bit Miller–Rabin with a different set of bases;
* two strong Lucas oracles: a linear recurrence and 2×2 matrix powers;
* Pocklington-certified primes;
* in Phase 3, brute-force oracles for returned fields.

They were written by the same AI assistant as the fixes, so they are **not** author-independent (Section
[17](#sec:threats)).

**Variants for RQ1.**

* the four real v6.0.0 defects;
* 41 hand-written mutants;
* 60 operator mutants from hand-picked regions;
* 100 procedurally blinded mutants (Section [11](#sec:blinded));
* the unmodified code as a negative control.

**Statistics.**

* Mutation scores with Wilson intervals.
* Exact McNemar tests, with the Holm adjustment where stated.
* A sensitivity analysis over equivalent-mutant decisions.
* For the blinded sample, a cluster bootstrap that resamples whole source lines (5 000 resamples), because mutants on
  one line are not independent.
* A timeout (90 s) counts as a detection in Phases 1–2. Scores without timeouts are also given.

**Complexity and SAC/BIC.**

* Timing with warm-up, medians and bootstrap intervals.
* Operation counts from instrumented copies.
* Exact or sampled SAC/BIC estimates, with Holm and Benjamini–Hochberg corrections.

The seed is 20261128 throughout.

# Software architecture {#sec:arch}

MATHCRYPT is a single static HTML file built from 26 JavaScript modules. It uses BigInt arithmetic, works offline and
has a bilingual interface. Version 7.0 adds development-only research folders (`verification/`, `benchmarks/`,
`experiments/`, `external/`, `formal/`). It also adds an in-app *Research Lab 2.0*, which labels every result as
live, recorded (with the SHA-256 of its source file) or theoretical.

# Real defects in 6.0.0 {#sec:defects}

Table: Documented defects of v6.0.0 and the variants used to evaluate them.

| ID | Defect | Consequence | Evaluated as |
|---|---|---|---|
| M-1 | 12 MR bases, but the 13-base bound claimed | ψ₁₂ (= 399 165 290 221 · 798 330 580 441) reported prime | R1 |
| M-2 | factorisation relied on M-1 | wrong "complete" factorisation of ψ₁₂ | covered by R1 |
| M-3 | `modpow` with e < 0 returned 1 | silent wrong value | R2 |
| M-4 | `isqrt` seeded with `Number(n)` | crash for n > 2¹⁰²⁴ | R3 |
| M-5 | a second RSA routine skipped the primality check | silent wrong decryption for composite p | R4 |

**Five documented defects, four evaluated variants.** M-2 is a consequence of M-1, not an independent fault, so
variant R1 reproduces both.

**The fix.**

* It uses the 13 bases 2…41. These are deterministic below ψ₁₃ = 3 317 044 064 679 887 385 961 981 [5].
* Above ψ₁₃ it adds a strong Lucas test and labels the answer *probable*. A deterministic 13-base test is not
  available there, because ψ₁₃ itself passes all 13 bases.

**Differential verification.**

* The corrected code agrees with the oracles on all 2 126 334 cases (20 properties).
* The outputs were byte-identical in Phases 1, 2 and 3. All three runs used the same environment, so this shows
  determinism, not independent reproduction.
* The externally commissioned audit re-executed 2 080 666 of these cases before its time limit.
* On v6.0.0 the same checks fail on 15 102 cases:
  * 96 in functions that exist in v6.0.0, all attributable to M-1 to M-5;
  * 8 and 14 998 in `primality` and `strongLucas`, which v6.0.0 does not have.

# Computational complexity analysis {#sec:complexity}

![Measured time relative to 128 bits versus schoolbook bit-complexity scaling (dashed); Node/V8, medians.](figures/complexity_theory_vs_empirical.png){#fig:complexity width=68%}

Table: Fitted log–log slopes over 128–2048 bits (`results/benchmarks/scaling_fits.csv`).

| Algorithm | ops/bit at 2048 bits | slope of ops | slope of time [95 % CI] | schoolbook bit exponent |
|---|---|---|---|---|
| Euclid | 0.588 | 1.002 | 1.33 [1.30, 1.36] | 2 |
| Extended Euclid | 0.587 | 1.002 | 1.26 [1.17, 1.35] | 2 |
| modpow | 1.503 | 1.002 | 2.13 [1.69, 2.56] | 3 |
| Miller–Rabin (primes) | 19.48 | 1.001 | 2.11 [1.64, 2.58] | 3 |

* **H2.1 is supported.** The constants match known values [12]:
  * Euclid's average of 12(ln 2)²/π² ≈ 0.584 division steps per bit;
  * 1.5 multiplications per exponent bit for modpow;
  * 13 × 1.5 for Miller–Rabin.
* **H2.2 is supported in this range only.** Per-call overheads on 2–32 limbs dominate. A timing curve over one size
  range can neither confirm nor refute an asymptotic statement.
* **H2.3 holds weakly.**
  * For primes, time grows ×9.0 from 64 to 128 bits while Miller–Rabin multiplications grow ×2.03.
  * The Lucas step, which runs above ψ₁₃ ≈ 2^81.5, accounts for only 19–26 % of the time above ψ₁₃.

# Cryptographic statistical analysis {#sec:sacbic}

![SAC estimates p(i, j); grey = 0.5 (ideal). Left to right: MATHCRYPT mulberry32, negative control, SHA-256 (64 input bits), AES S-box (exact).](figures/sac_heatmaps.png){#fig:sac width=100%}

Table: Average avalanche, SAC and BIC; N = 100 000 unless noted (`results/sac_bic/`).

| Function | average avalanche | max \|p − ½\| | SAC cells rejected (Holm) | BIC pairs rejected (Holm) |
|---|---|---|---|---|
| mulberry32 output (MATHCRYPT) | 0.5000 | 0.0051 | 0 / 1 024 | 31 / 15 872 |
| SHA-256, 64-bit inputs | 0.5000 | 0.0059 | 0 / 16 384 | 0 / 2 088 960 |
| x·2654435761 mod 2³² (control) | 0.2705 | 0.5000 | 994 / 1 024 | 2 142 / 15 872 |
| AES S-box (exhaustive, exact) | 0.5049 | 0.0625 | — | — (max \|φ\| = 0.134) |

**Result.** The generator's average avalanche and SAC are indistinguishable from ideal, yet BIC finds pairs of
output bits with |φ| = 1.

**Cause.** Output bits j and j + 14 change together, because the generator's last step computes `t ^ (t >>> 14)`.

**Interpretation.** This is a property of a non-cryptographic generator that MATHCRYPT uses only for reproducible
experiments. It is not a security vulnerability.

# Verification strategies on real defects and seeded mutants (Phase 1) {#sec:rq1}

![Share of non-equivalent variants detected, by strategy and error class (Phase 1).](figures/verification_heatmap.png){#fig:verif width=72%}

Table: Phase 1 detection results. The score uses the Phase 1 equivalence decisions (93 non-equivalent mutants); the range covers the scenarios of Section [10.1](#sec:sensitivity).

| Strategy | Real (of 4) | Score [95 % Wilson CI] | Range | Checks |
|---|---|---|---|---|
| unit (project's 192 tests) | 0 | 0.570 [0.468, 0.666] | 0.525–0.639 | 192 |
| boundary (literature-derived) | 4\* | 0.806 [0.715, 0.874] | 0.743–0.904 | 111 |
| invariant (textbook inputs) | 0 | 0.333 [0.246, 0.434] | 0.307–0.373 | 16 |
| property-based | 1 | 0.570 [0.468, 0.666] | 0.525–0.639 | 2 048 |
| metamorphic | 1 | 0.462 [0.365, 0.563] | 0.426–0.518 | 856 |
| differential | 1 | 0.677 [0.577, 0.764] | 0.624–0.759 | 1 865 |
| bounded exhaustive | 1 | 0.699 [0.599, 0.783] | 0.644–0.783 | 39 423 |
| any strategy | 4 | 0.839 [0.751, 0.900] | 0.772–0.940 | — |

\* The boundary set was written after the real defects were known, so its 4 of 4 is partly circular.

**Results.**

* **No false alarms.** No strategy raised a false alarm on the unmodified code. This holds after one defect in our own
  boundary oracle, exposed by the control run, was fixed.
* **Timeouts.** 7 of the 82 detected variants were detected only through timeouts.
* **Unit versus property-based.** The unit suite tied with property-based testing (McNemar p = 1), but it missed
  every real defect.
* **Boundary versus the rest.** Boundary testing detected more than every other strategy (unadjusted exact McNemar
  p ≤ 0.021 in all six comparisons).
* **Lucas survivors.** Six mutants in the strong Lucas code survived every strategy.

## Sensitivity to equivalent-mutant decisions {#sec:sensitivity}

* **The 8 Phase 1 equivalents.** All 8 were re-proved in Phase 2. For one (H14), an integer AM–GM argument replaced
  an earlier assumption that Newton's iteration converges within 200 steps.
* **H40.** Classified as non-equivalent in Phase 1, but without a distinguishing input; now confirmed with a prime
  just above ψ₁₃.
* **How equivalence affects scores.** Equivalence decisions change only the denominator, so every score was
  recomputed under five scenarios with 83 to 101 non-equivalent mutants.
* **Result.** The ranking is identical in all of them. Absolute scores move by up to ±0.10.

# Closing the Lucas gap, and a procedurally blinded experiment (Phase 2) {#sec:blinded}

## Strong Lucas coverage {.unnumbered}

**The gap.** All large primes used in Phase 1 were Mersenne primes, so the Lucas ladder never executed.

**New inputs in Phase 2.**

* **52 non-Mersenne primes** of 84–2048 bits, all above ψ₁₃.
  * Each was generated with a Pocklington certificate [15] and re-checked by a separate verifier.
  * The 2-adic valuation of n + 1 ranges from 1 to 224, so both the ladder and the squaring loop execute.
* **10 primes from published specifications** [19, 20, 21]. Two of them were re-proved here; the other eight are
  probable primes by our oracle.
* **125 structured composites**, including all 25 strong Lucas pseudoprimes below 2·10⁵. These agree with OEIS
  A217255 [22].

**Results.**

* The shipped code agreed with the oracles on all 187 inputs.
* All six Lucas survivors are now detected:
  * four of them end-to-end through `primality()`;
  * two only through the exported `strongLucas`.

## Hash-committed, procedurally blinded mutation experiment {.unnumbered}

**Protocol** (`BLINDED_MUTATION_PROTOCOL.md`):

1. The protocol was written, and the full suite was serialised and hashed: the seven Phase 1 strategies plus a
   strong Lucas strategy, `lucas_p2`. The manifest was **committed to the local git repository**.
2. A separate operator catalogue (AOR, ROR, LCR, SOR, RVR, UOI, SDL) was applied to all lines of the number-theory
   functions in three files. The pool had 319 candidates, with the Phase 1 mutants excluded.
3. 100 mutants were sampled with a seed equal to the SHA-256 of the manifest. They were sealed and committed before
   evaluation.
4. Results carried opaque IDs until the reveal.

**What the protocol does and does not establish.**

* **Checkable by a third party:** the sample is a deterministic function of the frozen suite.
* **Not checkable:** the *order in time*. The commits were local and their dates are under the investigator's
  control. Selecting among several freezes ("seed grinding") is not excluded.
* **Not pre-registration** in the usual public sense, and **not human blinding**. A single investigator, an AI
  assistant directed by the author, designed the catalogue, the tests and the classification.

**Execution.**

* All 100 mutants compiled, and the control raised no false alarm in any strategy.
* After the reveal, the 29 mutants that no strategy detected were classified by the protocol's rules, supported by
  behavioural probes that compare complete outputs:

  | Category | Count |
  |---|---|
  | proved equivalent | 16 |
  | differ only outside the evaluator interface or the documented precondition ("restricted") | 10 |
  | not equivalent | 1 |
  | undecided | 2 |

Table: Blinded scores (proved equivalents removed, 84 mutants). The range runs from no removals (100) to removing proved, restricted and undecided mutants (72). The cluster-bootstrap CI resamples the 28 source lines on which these 84 mutants lie.

| Strategy | Detected (of 100) | Score | Wilson 95 % CI | Cluster-bootstrap 95 % CI | Range | Phase 1 |
|---|---|---|---|---|---|---|
| boundary | 54 | 0.643 | [0.536, 0.737] | [0.500, 0.762] | 0.540–0.750 | 0.806 |
| differential | 47 | 0.559 | [0.453, 0.661] | [0.360, 0.726] | 0.470–0.653 | 0.677 |
| metamorphic | 44 | 0.524 | [0.418, 0.627] | [0.337, 0.678] | 0.440–0.611 | 0.462 |
| bounded exhaustive | 41 | 0.488 | [0.384, 0.593] | [0.300, 0.663] | 0.410–0.569 | 0.699 |
| property-based | 40 | 0.476 | [0.373, 0.582] | [0.295, 0.644] | 0.400–0.556 | 0.570 |
| unit | 38 | 0.452 | [0.350, 0.559] | [0.299, 0.600] | 0.380–0.528 | 0.570 |
| invariant | 27 | 0.321 | [0.231, 0.427] | [0.163, 0.494] | 0.270–0.375 | 0.333 |
| `lucas_p2` | 36 | 0.429 | [0.328, 0.535] | — | 0.360–0.500 | — |
| any strategy | 71 | 0.845 | [0.753, 0.907] | [0.768, 0.915] | 0.710–0.986 | — |

**Findings.**

* **Only the extremes of the ranking are robust.**
  * Boundary testing ranks first in 98.4 % of the cluster-bootstrap resamples, and invariant testing ranks last in
    99.6 %.
  * The order of the five middle strategies is **not resolved**: their intervals overlap widely.
  * The 100 mutants lie on only 30 source lines, with up to 10 on one line, because MATHCRYPT's source lines are long.
  * H1.4 is supported for the extremes only.
* **Boundary versus the others** (exact McNemar, Holm-adjusted over six comparisons). Boundary testing detected
  significantly more mutants than:

  | Strategy | p (Holm) |
  |---|---|
  | unit | 0.002 |
  | invariant | < 10⁻⁷ |
  | property-based | 0.002 |
  | bounded exhaustive | 0.007 |
  | metamorphic | 0.026 |

  Against differential testing the difference was not significant (p = 0.065). These tests still treat clustered
  mutants as independent.
* **Mutant origin matters.**
  * Five of the seven strategies scored 0.09–0.21 lower on blinded mutants than on the Phase 1 mutants, which were
    partly written by the test designer.
  * Invariant testing was about equal (−0.01), and metamorphic testing scored 0.06 higher.
* **The Lucas gap is confirmed on mutants generated after the freeze.**
  * 14 mutants, all in the strong Lucas and Jacobi code, were detected only by `lucas_p2`.
  * The union of strategies rises from 57 to 71 of 100 (McNemar p = 0.0001).
  * `lucas_p2` was designed after the Phase 1 survivors were known, but before these mutants existed.
* **Timeouts.** 12 of the 71 detections came only through timeouts. Without them the union is 0.70, and boundary
  testing is still first.

# Output fields: a post hoc gap analysis (Phase 3) {#sec:fields}

**The gap.** Two survivors, Phase 1's H40 and the blinded B093, change the `probable` flag of `factorBig`, which no
strategy checked. Several restricted survivors change text that a learner sees.

**New checks** (`verification/phase3/field_checks.py`). Phase 3 added checks of returned fields against brute-force
oracles. These checks were written *after* the survivors were known, so they are a post hoc demonstration. They do
not change, and are not merged into, any Phase 1 or Phase 2 score. They cover:

* the `probable` flag;
* the CRT `coprime` and `cp` fields, step texts, and every "inverse" claim in those texts;
* the Pell period length, partial quotients and step values;
* μ, τ, σ, Legendre, primitive roots, continued fractions, convergents, Fibonacci/Lucas, Carmichael λ, and the sieve.

**Coverage.** 33 866 cases on the unmodified code, with no failure.

Table: The output-field checks applied to the 52 variants that survived Phase 1 or Phase 2 (the 23 Phase 1 survivors and the 29 blinded survivors). Timeouts are **not** counted as detections here.

| Outcome | Variants |
|---|---|
| detected | 11: H40, B093 (`probable`); A003, B031 (`coprime`/`cp`); A021, B002, B096 (step texts); B024 (an inverse claim in a step text); B009, B064 (period length); B046 (Pell step values) |
| timeout (120 s, quick domain) | 4: the Lucas survivors H20, A010, A028, A050 (already detected by `lucas_p2`) |
| not detected | 37: all 24 proved equivalents; A022 and A060 (exported `strongLucas` only); A001 and A024 (outside the precondition); B013 (even input to `strongLucas`); B071 (error message); B097 (internal Map order); A044; and the undecided H39, A054, A046, B008 and B049 |

**Interpretation.**

* **Consistency.** None of the 24 proved-equivalent mutants is flagged, which is consistent with their
  classification.
* **A new minor finding, fixed in Phase 4.** `primRoots(1)` returned an empty list of roots together with
  `count = 1`. For n = 1 the unit group (ℤ/1ℤ)^× = {[0]} is trivial and generated by [0], so there is exactly one
  primitive root. The application now reports the root 0. The test, previously an expected failure, now passes.

# Browser compatibility and offline operation (Phases 3–4) {#sec:browsers}

The built-in suite of 257 tests was run in each available browser engine, in two network conditions:

* **"Online":** network access allowed. The test environment itself has no internet, so the two CDN resources
  (three.js and web fonts) could not load in either mode. **Operation with a working internet connection is
  therefore not verified.**
* **"Offline":** every non-file request aborted and the browser context set offline. Two requests were blocked in
  each run.

Both the site build and the single-file offline build were tested.

| Engine | Version | Online | Offline |
|---|---|---|---|
| Chrome for Testing | 153.0.8010.12 | 257/257 | 257/257 |
| Playwright Chromium | 158.0.8127.36 | 257/257 | 257/257 |
| Firefox | — | not available | not available |
| WebKit (Playwright build) | — | not available | not available |

**Not tested.**

* **Firefox** and Playwright's **WebKit** build could not be installed (no network).
* **Apple Safari** was not tested. Playwright's WebKit would in any case not be Safari.
* Both tested engines are Chromium-based, so cross-engine compatibility remains **open**.

**Phase 4 (release candidate 7.0.0-rc.1).** In the same two engines, a UI smoke test opened all 44 tabs in four
configurations: online and offline, at desktop width and at 390 px phone width. Results:

* 0 page or console errors;
* no horizontal overflow at phone width;
* byte-exact CSV export;
* the built-in suite again passed 257/257 in all configurations.

The decorative three.js background and the web font were never loaded, because the environment had no internet.

# External mathematical systems (not run) {#sec:external}

**Status.** No comparison with SymPy, PARI/GP or SageMath was carried out: they could not be installed without
network access. **No result from these systems is reported.**

**Ready to run.** A comparison harness and Windows/WSL scripts are provided. They use the same 1 996 inputs and
MATHCRYPT outputs on both sides, identified by SHA-256 checksums.

**Harness defects found before any external run.**

1. The PARI adapter computed φ(n) where Carmichael's λ(n) was intended.
2. A backend for the `gp` executable, documented in Phase 2, was missing.
3. That backend crashed on one-argument functions. This was found with a *mock* executable, which tests the harness
   only.

4. *(Phase 4.)* The SymPy adapter computed the extended gcd with `sympy.gcdex`, a polynomial routine that over ℚ
   returns gcd 1 for nonzero integers. It now uses `sympy.igcdex`.

These defects illustrate the oracle-independence risk discussed in Section [17](#sec:threats).

Phase 4 added factorisation, primitive roots and Pell's equation to the harness, for 2 340 inputs in total. For
primitive roots, the complete root set is recomputed with each tool's own multiplicative-order function, and n = 1 is
reported separately because conventions may differ. Every case is now recorded with both outputs. A self-test with
Python references (2 340 cases, no disagreement) checks only the harness, not MATHCRYPT against an independent
system.

# Formal verification (prepared, not machine-checked) {#sec:formal}

**What was written.** Lean 4 [17] and Mathlib [18] sources state and prove:

* correctness of a model of `modpow`;
* Bézout and gcd properties of a fuel-bounded model of the extended Euclidean algorithm (partial correctness);
* the numerical facts behind defect M-1. From these, the 6.0.0 claim ("every n < ψ₁₃ passing the 12 bases 2…37 is
  prime") is refuted.

Phase 3 corrected the model's strong-test definition to match the textbook one, and removed a fragile proof step.

**Status: not machine-checked.** Lean could not be installed; a Phase 4 attempt stopped at the toolchain download
with HTTP 403. **We therefore claim no formal verification.** No `sorry`,
`admit` or user-declared axiom appears in the sources, and the check scripts refuse to build if one does.

**Trusted base once checked.**

* The standard axioms of Lean and Mathlib.
* The three theorems proved with `native_decide` additionally trust the Lean compiler.
* Those three statements were cross-checked by a Python transcription of the exact definitions. This is not a proof.

**Scope.** The theorems concern *models* of the algorithms. They do not verify the JavaScript implementation, which
is linked to the models only by code review and by differential testing.

# Discussion {#sec:discussion}

**Example-based tests confirm examples.** The false guarantee in 6.0.0 concerned every integer below ψ₁₃. That set
is finite, but with about 3.3·10²⁴ elements it is far too large to test exhaustively. Only checks derived from the
literature on the guarantee, or an oracle run on the right inputs, could expose the defect.

Four further observations are offered as findings of this case study, not as general laws:

* **Inputs must exercise the algorithm's structure.** Mersenne primes made the Lucas ladder empty.
* **Value-only oracles have blind spots.** Returned flags and displayed explanations need their own checks. This is
  especially true in an educational tool, where explanations are part of the output.
* **Mutants written by the test designer flatter the tests**, and mutants clustered on a few source lines make
  rankings look more certain than they are.
* **Oracles and harnesses are code too.** A negative control, and a mock of an external tool, each exposed defects
  in our own verification code.

**The main risk we observed in AI-assisted code** was not arithmetic slips, which random and property-based tests
catch. It was confident documentation of guarantees that the implementation does not meet.

# Threats to validity {#sec:threats}

**Construct validity.**

* Mutants are an imperfect proxy for real faults [8].
* The operator catalogues and the hand-picked Phase 1 regions determine which faults are represented.
* There are only four real defects.
* "Restricted" mutants are a judgement category, and several of them change what users see.

**Internal validity.**

* **Investigator bias.** One investigator, an AI assistant directed by the author, wrote the fixes, the tests, the
  oracles, the mutants and the analysis.
  * Blinding was procedural only.
  * The timing of the commitments cannot be verified by a third party, and seed grinding is not excluded.
* **Post hoc test design.** The boundary, `lucas_p2` and Phase 3 field checks were written after defects or
  survivors were known.
* **Oracle independence.** The oracles are implementation-independent but not author-independent. One oracle defect
  and two harness defects were found. The author-independent comparison with external systems is still missing.
* **Equivalence judgements.** All were made by one rater. The sensitivity analysis bounds their effect on scores,
  but not on classification.
* **Timeouts.** Timeouts counted as detection in Phases 1–2: 7 of 82 and 12 of 71 detections came only from
  timeouts. Scores without them are reported for Phase 2.

**External validity.**

* One code base, one language and engine family (V8 / Chromium), and one platform.
* The AI assistants that wrote MATHCRYPT are of unknown versions.
* No generalisation is claimed.

**Conclusion validity.**

* Mutants are clustered (100 on 30 lines). Wilson intervals and McNemar tests assume independence and are
  optimistic; cluster-bootstrap intervals are given for this reason.
* Many comparisons were made. Only the six pre-specified boundary comparisons are Holm-adjusted.

# Limitations {#sec:limits}

* No machine-checked proofs.
* No runs of external systems.
* No Firefox, WebKit or Safari testing.
* No verification of operation with internet access.
* Five survivors remain undecided (equivalence neither proved nor refuted): H39, A054 and A046 from Phase 1, and
  B008 and B049 from the blinded experiment.
* One machine.
* No primality certificates inside the application above ψ₁₃: the answer is labelled probable.
* Eight of the ten standard primes are not certified here.

# Reproducibility {#sec:repro}

* **What the repository contains:** all scripts, seeds, raw data and checksums (`REPRODUCIBILITY.md`,
  `docs/research/phase2/PHASE2_REPRODUCIBILITY.md` and `docs/research/phase3/PHASE3_REPRODUCIBILITY.md`).
* **What is shown:** deterministic outputs were byte-identical across three re-runs in the same environment.
* **Not yet done:** independent reproduction on another machine. The external and Lean checks are packaged for it.

Table: Release-candidate regression (Phase 4, 7.0.0-rc.1, after the `primRoots(1)` fix), compared with the historical Phase 3 results.

| Check | Phase 3 (historical) | Phase 4 (rc.1) |
|---|---|---|
| pytest | 31 passed, 1 expected failure | 32 passed, 0 expected failures |
| output-field checks | 33 866 cases, 0 failures | 33 867 cases (n = 1 added), 0 failures |
| differential verification | 2 126 334 cases, 0 failures | 2 126 334 cases, 0 failures; summary byte-identical |
| built-in suite (Chrome 153, Chromium 158; online and offline; both builds) | 257/257 | 257/257 |
| UI smoke (44 tabs × 4 configurations × 2 engines) | — | 0 errors, export correct |

The frozen Phase 1 and Phase 2 data were not regenerated. Because `m6.js` changed, the blinded experiment is
reproducible from its historical commits, not from the release candidate.

# Future work {#sec:future}

* Run the external comparison, with PARI/GP as a proving oracle.
* Machine-check the Lean files and extend them to Jacobi symbols, CRT and the Lucas recurrence.
* Test in Firefox, WebKit and Safari.
* Have a second person classify equivalent mutants and generate mutants with an established tool.
* Register a protocol publicly before a new blinded experiment.
* Study other AI-assisted mathematical code bases.

# Conclusion {#sec:conclusion}

A passing suite of 248 tests did not protect MATHCRYPT from a false primality guarantee. In this case study the most
effective additions were:

* checks derived from the literature on each stated guarantee;
* implementation-independent oracles for internal components;
* inputs that exercise the structure of an algorithm;
* checks of every returned field, not only of values;
* a negative control.

Boundary tests from the literature ranked first and textbook-example tests last, robustly. The middle of the ranking
was not resolved. Mutants written by the test designer overstated scores. External and formal verification remain
to be done before the results can be called independently confirmed.

# AI assistance {.unnumbered}

The MATHCRYPT code base was written with the help of AI coding assistants. The 7.0 audit, fixes, experiments, the
Phase 2, Phase 3 and Phase 4 verification and this draft were prepared with an AI assistant (Claude, Anthropic) under
the author's direction. The audits described here are AI-assisted and are not independent human peer review. This includes the test design, mutant generation, oracles, Lean sources, analysis and text. Every
number in this draft is produced by scripts in the repository, and the author is responsible for checking and
defending it.

# References {.unnumbered}

[1] M. Uzkykh, *MATHCRYPT 6.0: An Interactive Computational Research Platform for Diophantine Equations, Number
Theory, and Modern Cryptography*, version 6.0.0, Zenodo, 2026. doi:10.5281/zenodo.24540765.

[2] G. L. Miller, Riemann's hypothesis and tests for primality, *J. Comput. System Sci.* 13(3) (1976) 300–317.
doi:10.1016/S0022-0000(76)80043-8.

[3] M. O. Rabin, Probabilistic algorithm for testing primality, *J. Number Theory* 12(1) (1980) 128–138.
doi:10.1016/0022-314X(80)90084-0.

[4] G. Jaeschke, On strong pseudoprimes to several bases, *Math. Comp.* 61(204) (1993) 915–926. MR 94d:11004.

[5] J. Sorenson, J. Webster, Strong pseudoprimes to twelve prime bases, *Math. Comp.* 86(304) (2017) 985–1003.
doi:10.1090/mcom/3134.

[6] R. Baillie, S. S. Wagstaff Jr., Lucas pseudoprimes, *Math. Comp.* 35(152) (1980) 1391–1417.
doi:10.1090/S0025-5718-1980-0583518-6.

[7] Y. Jia, M. Harman, An analysis and survey of the development of mutation testing, *IEEE Trans. Softw. Eng.* 37(5)
(2011) 649–678. doi:10.1109/TSE.2010.62.

[8] R. Just, D. Jalali, L. Inozemtseva, M. D. Ernst, R. Holmes, G. Fraser, Are mutants a valid substitute for real
faults in software testing?, *Proc. 22nd ACM SIGSOFT Int. Symp. Foundations of Software Engineering (FSE 2014)*,
654–665. doi:10.1145/2635868.2635929.

[9] T. Y. Chen, F.-C. Kuo, H. Liu, P.-L. Poon, D. Towey, T. H. Tse, Z. Q. Zhou, Metamorphic testing: a review of
challenges and opportunities, *ACM Comput. Surv.* 51(1) (2018) Art. 4, 4:1–4:27. doi:10.1145/3143561.

[10] K. Claessen, J. Hughes, QuickCheck: a lightweight tool for random testing of Haskell programs, *Proc. ICFP 2000*,
268–279. doi:10.1145/351240.351266.

[11] W. M. McKeeman, Differential testing for software, *Digital Technical Journal* 10(1) (1998) 100–107.

[12] D. E. Knuth, *The Art of Computer Programming, Vol. 2: Seminumerical Algorithms*, 3rd ed., Addison-Wesley, 1997.
ISBN 0-201-89684-2.

[13] R. Crandall, C. Pomerance, *Prime Numbers: A Computational Perspective*, 2nd ed., Springer, 2005.
doi:10.1007/0-387-28979-8.

[14] A. F. Webster, S. E. Tavares, On the design of S-boxes, in: H. C. Williams (ed.), *Advances in Cryptology —
CRYPTO '85*, LNCS 218, Springer, 1986, 523–534. doi:10.1007/3-540-39799-X_41.

[15] U. M. Maurer, Fast generation of prime numbers and secure public-key cryptographic parameters, *J. Cryptology*
8(3) (1995) 123–155. doi:10.1007/BF00202269.

[16] L. Madeyski, W. Orzeszyna, R. Torkar, M. Józala, Overcoming the equivalent mutant problem: a systematic
literature review and a comparative experiment of second order mutation, *IEEE Trans. Softw. Eng.* 40(1) (2014)
23–42. doi:10.1109/TSE.2013.44.

[17] L. de Moura, S. Ullrich, The Lean 4 theorem prover and programming language, *Automated Deduction — CADE 28*,
LNCS 12699, Springer, 2021, 625–635. doi:10.1007/978-3-030-79876-5_37.

[18] The mathlib Community, The Lean mathematical library, *Proc. 9th ACM SIGPLAN Int. Conf. Certified Programs and
Proofs (CPP 2020)*, 367–381. doi:10.1145/3372885.3373824.

[19] L. Chen, D. Moody, A. Regenscheid, A. Robinson, K. Randall, *Recommendations for Discrete Logarithm-based
Cryptography: Elliptic Curve Domain Parameters*, NIST SP 800-186, February 2023. doi:10.6028/NIST.SP.800-186.

[20] A. Langley, M. Hamburg, S. Turner, *Elliptic Curves for Security*, RFC 7748, 2016. doi:10.17487/RFC7748.

[21] Certicom Research, *SEC 2: Recommended Elliptic Curve Domain Parameters*, Standards for Efficient Cryptography,
version 2.0, 27 January 2010.

[22] OEIS Foundation, The On-Line Encyclopedia of Integer Sequences, A014233 and A217255, https://oeis.org
(accessed 28 November 2026).

<!-- Reference verification: docs/research/phase3/REFERENCE_VERIFICATION_PHASE3.md. All details verified. [1] was
confirmed in Phase 4 against the Zenodo record page and the DataCite record of 10.5281/zenodo.24540765. The DOI of [4] could
not be confirmed and was replaced by its MR number. -->

# Data and code availability {.unnumbered}

**Not yet public.** Release candidate 7.0.0-rc.1: the code (MIT) and data (CC BY 4.0) are in the author's local
repository. A publication-safe history has been prepared and checked but not pushed. The intended public repository
is https://github.com/mykytauzkykh-dotcom/MATHCRYPT. They will be published with MATHCRYPT 7.0.0, through a GitHub release and
a new version of the Zenodo record 10.5281/zenodo.24540765, only after the author's approval. No 7.0.0 DOI exists
yet, and none is cited here.
