# Mathematical Verification and Computational Analysis of AI-Assisted Cryptographic Software: A MATHCRYPT Case Study

**Draft v0.1 — 28 November 2026 — not peer reviewed — not submitted**

Mykyta Uzkykh
Kharkiv Private Lyceum "Kharkiv Collegium", Kharkiv, Ukraine · ORCID 0009-0001-7704-8083

> Authorship note for the author: only you are listed. An external expert gave written feedback (not named without permission); the expert is not a
> co-author and his e-mail is not quoted. If you want to thank him by name in the Acknowledgements, ask him first.
> The AI-assistance statement (§ "AI assistance") is required by honesty and by most venues.

## Abstract

MATHCRYPT is a browser-based educational and research platform for Diophantine equations, number theory and
cryptography, developed by a secondary-school student with the help of AI coding assistants. Version 6.0.0 shipped
with 248 passing automated tests. A systematic audit found that its Miller–Rabin test used the first 12 prime bases
while claiming the deterministic bound that is valid only for the first 13, so the strong pseudoprime
ψ₁₂ = 318 665 857 834 031 151 167 461 was reported prime; four further defects concerned input validation, very large
integers and a duplicated RSA routine. None was detected by the shipped test suite. We (i) correct the defects and
verify the number-theoretic core against independent oracles on 2.1 million cases; (ii) compare seven verification
strategies — the project's unit tests, literature-derived boundary tests, invariant checks, property-based,
metamorphic, differential and bounded exhaustive testing — on the four real defects and on 101 seeded mutants (93 non-equivalent);
(iii) separate theoretical complexity, operation counts, a bit-cost model and measured time for Euclid's algorithm,
modular exponentiation and Miller–Rabin on 8- to 2048-bit inputs; and (iv) distinguish the average avalanche effect,
the Strict Avalanche Criterion and the Bit Independence Criterion on MATHCRYPT's own pseudo-random generator.
The project's own unit tests killed 57 % of the mutants but none of the four real defects; tests at
inputs named by the mathematical literature (e.g. ψₘ) killed 81 % of the mutants (79 % of randomly sampled operator
mutants) and all real defects — the latter partly by construction, which we discuss as a bias. Operation counts grow linearly with bit length with constants matching theory
(0.588 Euclidean steps per bit vs. the known 0.584), while measured V8 times grow with exponents 1.33 and 2.13 — below
the schoolbook 2 and 3 — illustrating why asymptotic claims cannot be read from timing curves. The generator passes
SAC (no cell rejected after Holm correction at N = 10⁵) but fails BIC through exact correlations between output bits
j and j + 14, caused by its final `t ^ (t >>> 14)` step. All code, raw data and scripts are public. The results are a
single-project case study; we make no claim beyond it.

**Keywords:** AI-assisted software, mathematical software verification, mutation testing, metamorphic testing,
differential testing, Miller–Rabin, strong pseudoprimes, computational complexity, strict avalanche criterion,
bit independence criterion, reproducibility.

## 1. Introduction

AI coding assistants make it possible for a single student to build a large interactive mathematics application.
They also make it easy to produce code whose *comments and documentation* state guarantees that the *code* does not
meet. In mathematical and cryptographic software such mismatches are dangerous because they are invisible on
ordinary inputs: a primality test that is wrong only on rare structured composites passes every textbook example.

MATHCRYPT 6.0.0 [1] illustrates the problem. It was deposited on Zenodo with 248 passing tests. After expert feedback
suggesting a closer look at the Miller–Rabin bound, an audit confirmed a false guarantee (§9). This paper turns that
episode into two research questions:

* **RQ1.** How effective are different verification strategies at detecting mathematical and implementation errors
  in AI-assisted number-theoretic and cryptographic software?
* **RQ2.** How do theoretical complexity, arithmetic operation counts, bit complexity and empirical time relate in
  selected number-theoretic algorithms?

We also extend the platform's avalanche analysis from a single average to SAC and BIC (§11).

**Contributions.** (1) A documented set of real defects in AI-assisted number-theoretic code, with fixes and
independent verification. (2) A controlled comparison of seven verification strategies with real defects as ground
truth and all raw data. (3) A clean four-way separation of complexity measures with data. (4) A SAC/BIC analysis
showing a concrete case where SAC passes and BIC fails. We do **not** claim new mathematical results; the novelty, if
any, is in the case-study evidence, and it is limited to one code base.

## 2. Related work

*Primality testing.* Miller's test [2] and Rabin's probabilistic version [3] underlie most practical primality tests.
For a fixed base set the test is deterministic below the smallest strong pseudoprime to all bases in the set;
these values ψₘ were extended by Jaeschke [4] and, for m = 12 and 13, by Sorenson and Webster [5]. The
Baillie–PSW test combines a strong base-2 test with a strong Lucas test [6]; no counterexample is known.
*Verification techniques.* Mutation analysis [7] measures test-suite strength by seeded faults; Just et al. [8]
showed that mutants are a useful but imperfect substitute for real faults. Metamorphic testing [9] addresses the
oracle problem; property-based testing originates with QuickCheck [10]; differential testing [11] compares
independent implementations. *Complexity.* Average-case analysis of Euclid's algorithm (Heilbronn, Dixon) and
classical bit-complexity bounds are surveyed by Knuth [12] and Crandall & Pomerance [13]. *Avalanche criteria.* SAC
and BIC were introduced by Webster and Tavares [14].
To our knowledge (search of 28 Nov 2026, not systematic), no prior work compares these verification strategies on
*AI-assisted number-theoretic* code using its own real defects as ground truth; we position this paper as a small
case study, not as a general result.

## 3. Mathematical foundations

Linear Diophantine equations ax + by = c are solvable iff g = gcd(a, b) divides c; all solutions are
(x₀ + (b/g)t, y₀ − (a/g)t). The extended Euclidean algorithm yields Bézout coefficients; the RSA private exponent is
the solution d of ed − φ(n)k = 1. CRT merges congruences x ≡ rᵢ (mod mᵢ) when rᵢ ≡ rⱼ (mod gcd(mᵢ, mⱼ)).
Pell's equation x² − Dy² = 1 is solved by the continued fraction of √D. For odd n − 1 = 2ˢd, a base a is a
Miller–Rabin witness unless aᵈ ≡ 1 or a^(2ʲd) ≡ −1 (mod n) for some j < s. Full statements, pre- and postconditions
and invariants for every algorithm in MATHCRYPT are in `docs/research/MATHEMATICAL_VERIFICATION.md`.

## 4. Research questions and hypotheses

H1.1 Example-based unit tests detect fewer mathematical-guarantee defects than oracle-based strategies.
H1.2 Oracle-free strategies (property, metamorphic) catch most arithmetic-logic defects but miss defects on rare
structured inputs. H1.3 Literature-derived boundary tests detect the real defects at a fraction of the cost.
H2.1 Operation counts are linear in bit length. H2.2 Over 128–2048 bits measured time grows with an exponent below
the schoolbook bit-complexity exponent. H2.3 Primality testing becomes measurably slower above ψ₁₃.

## 5. Methodology

*Code under test.* The shipped JavaScript modules are loaded into Node.js 22 (V8 12.4, the engine family of Chrome)
with a minimal DOM stub; no re-implementation is measured. *Oracles.* Python 3.13 code sharing no code with
MATHCRYPT: built-in arbitrary-precision arithmetic, sieves, brute force, Korselt's criterion, a deterministic 64-bit
Miller–Rabin with a *different* base set, and a Lucas oracle using the linear recurrence instead of the binary
ladder. *Variants (RQ1).* Four real v6.0.0 defects re-introduced one at a time into the corrected code; 41
hand-written mutants in eight error classes; 60 operator mutants sampled with a fixed seed from the
number-theory functions; the unmodified code as a negative control. *Strategies.* As listed in the abstract; each
receives identical seeded inputs. *Metrics.* Detection rate with Wilson intervals, mutation score, false positives on
the control, cost, exact McNemar tests. *Complexity (RQ2).* Batched timing with warm-up, 11–31 trials, medians with
bootstrap CIs; operation counts from instrumented copies verified to return identical results; a schoolbook
bit-cost model. *SAC/BIC.* Exact or sampled (N = 10³, 10⁴, 10⁵) estimation; binomial tests; φ coefficients; Holm and
Benjamini–Hochberg corrections. Seed 20261128 throughout. Details: `docs/research/*METHODOLOGY.md`.

## 6. Software architecture

A single static HTML file built from 26 JavaScript modules by a standard-library Python script; BigInt arithmetic;
offline-capable PWA; bilingual UI. The v7.0 research layer adds `verification/`, `benchmarks/`, `experiments/` and
`scripts/` (development only) and an in-app *Research Lab 2.0* that labels every result as live, recorded (with the
SHA-256 of its source file) or theoretical.

## 7. Mathematical verification (defects found)

| ID | Defect | Consequence |
|---|---|---|
| M-1 | 12 MR bases, bound of 13 bases claimed | ψ₁₂ (= 399 165 290 221 · 798 330 580 441) reported prime |
| M-2 | factorisation trusted M-1 | wrong "complete" factorisation of ψ₁₂ |
| M-3 | modpow with e < 0 returned 1 | silent wrong value |
| M-4 | isqrt seeded with Number(n) | crash for n > 2¹⁰²⁴ |
| M-5 | second RSA routine skipped primality check | silent wrong decryption for composite p |

The fix uses 13 bases (deterministic below ψ₁₃ = 3 317 044 064 679 887 385 961 981 [5]) and, above ψ₁₃, adds a strong
Lucas test and labels the answer *probable*. Simply adding base 41 would not suffice: ψ₁₃ passes all 13 bases.
After the fixes the code agrees with the oracles on all 2 126 334 cases (20 properties); the v6.0.0 code fails 96
cases attributable to M-1…M-5.

## 8. Computational complexity analysis

Table 1 (from `results/benchmarks/scaling_fits.csv`): fitted log–log slopes over 128–2048 bits.

![Measured time relative to 128 bits versus schoolbook bit-complexity scaling (dashed), Node/V8, medians.](../figures/complexity_theory_vs_empirical.png){width=75%}

| Algorithm | ops/bit at 2048 bits | slope of ops | slope of time [95 % CI] | schoolbook bit exponent |
|---|---|---|---|---|
| Euclid | 0.588 | 1.002 | 1.33 [1.30, 1.36] | 2 |
| Extended Euclid | 0.587 | 1.002 | 1.26 [1.17, 1.35] | 2 |
| modpow | 1.503 | 1.002 | 2.13 [1.69, 2.56] | 3 |
| Miller–Rabin (primes) | 19.48 | 1.001 | 2.11 [1.64, 2.58] | 3 |

H2.1 is supported, with constants matching theory (Euclid's mean 12 ln 2 · ln 2 / π² ≈ 0.584 steps per bit [12];
1.5 multiplications per exponent bit; 13 × 1.5 for Miller–Rabin). H2.2 is supported in this range: V8 operates on
2–32 limbs here, and per-call overheads dominate; this does not contradict the asymptotic bounds. H2.3: time for
prime inputs grows ×9.0 from 64 to 128 bits while MR multiplications grow ×2.03 — consistent with the added Lucas test
above ψ₁₃ ≈ 2⁸¹·⁵; timing the Lucas step separately on the same primes shows it accounts for 19–26 % of the
total above ψ₁₃, so most of the jump is due to Miller–Rabin on two-limb operands — H2.3 holds, but weakly. Pollard ρ completed all semiprimes up to 72 bits
and gave up (correctly flagged) on 2 of 5 at 80 bits within a 10 s limit.

## 9. Cryptographic statistical analysis

Table 2 (from `results/sac_bic/`): N = 100 000 unless noted.

![SAC estimates p(i, j); grey = 0.5 (ideal). Left to right: MATHCRYPT mulberry32, negative control, SHA-256 (64 input bits), AES S-box (exact).](../figures/sac_heatmaps.png){width=100%}

| Function | average avalanche | max \|p − ½\| | SAC cells rejected (Holm) | BIC pairs rejected (Holm) |
|---|---|---|---|---|
| mulberry32 output (MATHCRYPT) | 0.5000 | 0.0051 | 0 / 1 024 | 31 / 15 872 |
| SHA-256, 64-bit inputs | 0.5000 | 0.0059 | 0 / 16 384 | 0 / 2 088 960 |
| x·2654435761 mod 2³² (control) | 0.2705 | 0.5000 | 994 / 1 024 | 2 142 / 15 872 |
| AES S-box (exhaustive, exact) | 0.5049 | 0.0625 | — | — (max \|φ\| = 0.134) |

The generator's average avalanche and SAC are indistinguishable from ideal, yet BIC finds pairs with |φ| = 1:
output bits j and j + 14 change together when a high input bit is flipped, because the last step XORs t with
t >>> 14. This is a property of a non-cryptographic generator used only for reproducible experiments, not a security
vulnerability in MATHCRYPT; it shows concretely why an average avalanche value cannot substitute for SAC and BIC.
RSA and classical ciphers are excluded: the criteria are not meaningful for them.

## 10. AI-assisted code verification (RQ1)

Table 3 (from `results/verification/verification_results.csv`; 93 non-equivalent mutants, 4 real defects, control).

![Share of non-equivalent variants detected, by strategy and error class.](../figures/verification_heatmap.png){width=80%}

| Strategy | Real (of 4) | Mutation score [95 % CI] | Auto mutants (of 57) | Checks |
|---|---|---|---|---|
| unit (project's 192 tests) | 0 | 0.570 [0.468, 0.666] | 31 | 192 |
| boundary (literature-derived) | 4* | 0.806 [0.715, 0.874] | 45 | 111 |
| invariant (textbook inputs) | 0 | 0.333 [0.246, 0.434] | 19 | 16 |
| property-based | 1 | 0.570 [0.468, 0.666] | 31 | 2 048 |
| metamorphic | 1 | 0.462 [0.365, 0.563] | 27 | 856 |
| differential | 1 | 0.677 [0.577, 0.764] | 36 | 1 865 |
| bounded exhaustive | 1 | 0.699 [0.599, 0.783] | 36 | 39 423 |
| any strategy | 4 | 0.839 [0.751, 0.900] | — | — |

\* The boundary set was written after the real defects were known; its result on real defects is partly circular.

No strategy raised a false alarm on the unmodified code — after the control run exposed one defect in our own
boundary oracle, which we fixed and report. The unit suite tied with property-based testing overall (exact
McNemar p = 1) but missed every real defect and 5 of 6 primality mutants. Boundary testing beat every other strategy
(exact McNemar p ≤ 0.021 in all six comparisons). Five strong-Lucas mutants survived all strategies because the only
large primes used were Mersenne primes, for which the Lucas ladder is empty; a component-level oracle test detects
all five. Eight of 101 mutants (7.9 %) are equivalent; three more could not be proven equivalent.

## 11. Comparison with existing platforms

MATHCRYPT differs from SageMath, PARI/GP, CrypTool and SymPy in purpose (education, single offline file, bilingual
step-by-step explanations) and is weaker in scope and rigour (no primality certificates, factorisation limited to
about 80-bit semiprimes, a young single-author code base). Performance could be measured only against CPython
integers on identical inputs (§ `PLATFORM_COMPARISON.md`); no numbers are reported for systems we did not run.

## 12. Discussion

The central lesson is that tests written from examples confirm examples. The false guarantee in v6.0.0 was a
statement about an infinite set of inputs; only checks derived from the *literature on that statement* (ψₘ values)
or from an independent oracle on the right inputs could expose it. Two further lessons generalise beyond this
project, with the caveat of a single case study. First, "special" inputs can be special in the wrong way: Mersenne
primes made the Lucas ladder trivial and hid five defects. Second, oracles are code too: a negative control run is
cheap and caught an oracle defect that would otherwise have been reported as a bug in MATHCRYPT. For AI-assisted
code the main risk we observed is not arithmetic slips — random and property-based tests catch most of those — but
confident documentation of guarantees that the implementation does not meet.

## 13. Threats to validity

*Construct:* mutants are an imperfect proxy for real faults [8]; hand mutants were written by the AI assistant that
also found the real defects, which can favour strategies designed by the same party. *Internal:* oracle defects
cause false alarms (one occurred and was caught by the control run); timing on shared virtual CPUs is noisy.
*External:* one project, one runtime. *Conclusion:* only four real defects; we report counts, not rates, for them.

## 14. Limitations

No formal proofs (no proof assistant was available); no certificates above ψ₁₃; SageMath/PARI/GP not run; the
single machine; random (not worst-case) timing inputs.

## 15. Reproducibility

All scripts, seeds, raw data and checksums are in the repository (`REPRODUCIBILITY.md`); deterministic outputs are
byte-identical on re-run.

## 16. Future work

Run the differential suite with PARI/GP as oracle; formalise the Diophantine and CRT routines in a proof assistant;
a blind manual-review arm with a second person; repeat the study on other AI-assisted mathematical code bases.

## 17. Conclusion

A passing suite of 248 tests did not protect MATHCRYPT from a false primality guarantee. Checks derived from the
literature on each stated guarantee, independent oracles for internal components and a negative control were
the most effective additions in this case study. Operation counts confirmed known constants, while timing on V8
grew more slowly than schoolbook bit complexity in the tested range — a reminder to keep the four complexity
quantities apart. MATHCRYPT's generator passes SAC but fails BIC for a structural reason, showing why average
avalanche is not enough. All results are from one project and are offered as a reproducible case study.

## AI assistance

The MATHCRYPT code base was written with the help of AI coding assistants. The v7.0 audit, fixes, experiments and
this draft were prepared with an AI assistant (Claude, Anthropic) under the author's direction; every number in this
draft is produced by scripts in the repository, and the author is responsible for checking and defending it.

## References

[1] M. Uzkykh, *MATHCRYPT 6.0: An Interactive Computational Research Platform for Diophantine Equations, Number
Theory, and Modern Cryptography*, version 6.0.0, Zenodo, 2026. doi:10.5281/zenodo.24540765.
[2] G. L. Miller, Riemann's hypothesis and tests for primality, *J. Comput. System Sci.* 13 (1976) 300–317.
[3] M. O. Rabin, Probabilistic algorithm for testing primality, *J. Number Theory* 12 (1980) 128–138.
[4] G. Jaeschke, On strong pseudoprimes to several bases, *Math. Comp.* 61 (1993) 915–926.
doi:10.1090/S0025-5718-1993-1192971-8.
[5] J. Sorenson, J. Webster, Strong pseudoprimes to twelve prime bases, *Math. Comp.* 86 (2017) 985–1003.
doi:10.1090/mcom/3134.
[6] R. Baillie, S. S. Wagstaff Jr., Lucas pseudoprimes, *Math. Comp.* 35 (1980) 1391–1417.
[7] Y. Jia, M. Harman, An analysis and survey of the development of mutation testing, *IEEE Trans. Softw. Eng.* 37(5)
(2011) 649–678. doi:10.1109/TSE.2010.62.
[8] R. Just, D. Jalali, L. Inozemtseva, M. D. Ernst, R. Holmes, G. Fraser, Are mutants a valid substitute for real
faults in software testing?, *Proc. FSE 2014*, 654–665. doi:10.1145/2635868.2635929.
[9] T. Y. Chen, F.-C. Kuo, H. Liu, P.-L. Poon, D. Towey, T. H. Tse, Z. Q. Zhou, Metamorphic testing: a review of
challenges and opportunities, *ACM Comput. Surv.* 51(1) (2018) Art. 4. doi:10.1145/3143561.
[10] K. Claessen, J. Hughes, QuickCheck: a lightweight tool for random testing of Haskell programs, *Proc. ICFP 2000*,
268–279.
[11] W. M. McKeeman, Differential testing for software, *Digital Technical Journal* 10(1) (1998) 100–107.
[12] D. E. Knuth, *The Art of Computer Programming, Vol. 2: Seminumerical Algorithms*, 3rd ed., Addison-Wesley, 1997.
[13] R. Crandall, C. Pomerance, *Prime Numbers: A Computational Perspective*, 2nd ed., Springer, 2005.
[14] A. F. Webster, S. E. Tavares, On the design of S-boxes, *Advances in Cryptology — CRYPTO '85*, LNCS 218,
Springer, 1986, 523–534. doi:10.1007/3-540-39799-X_41.

> Reference check status: [4]–[9], [14] were checked against publisher or author pages on 28 Nov 2026 (DOIs above).
> [2], [3], [10]–[13] are standard references given from memory; **verify page numbers before submission**.

## Data and code availability

Code (MIT) and data (CC BY 4.0): https://github.com/mykytauzkykh-dotcom/MATHCRYPT, branch `research/v7.0`
(to be released as v7.0.0; the Zenodo version DOI will be assigned on publication — none is cited here).
