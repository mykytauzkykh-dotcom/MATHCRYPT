# AI-assisted code verification study (Recommendation 7, RQ1)

> *How effective are different verification strategies at detecting mathematical and implementation errors in
> AI-assisted number-theoretic and cryptographic software?*

Protocol: `VERIFICATION_METHODOLOGY.md`. Catalogue: `MUTATION_CATALOG.md`. Data:
`results/verification/verification_raw_data.csv` (742 rows: control + 4 real + 101 mutants = 106 variants × 7 strategies),
`verification_results.csv`, `verification_by_class.csv`, `verification_mcnemar.csv`, `equivalence_decisions.json`,
`posthoc_full_differential_on_survivors.csv`, `mutation_study_meta.json`. Figure: `figures/verification_heatmap.png`.
Run: 28 Nov 2026, Node v22.23.5, Python 3.13.18, seed 20261128, 58 min on 2 vCPU.

## 1. What was tested

* **Control:** the unmodified v7.0 code — **0 false positives** for every strategy (after one oracle defect in the
  boundary strategy was found by this control and fixed; see §6).
* **4 real defects** from v6.0.0, each re-introduced alone (R1 primality bound, R2 `modpow` validation, R3 `isqrt`
  overflow, R4 dashboard RSA).
* **41 hand-written mutants** in 8 classes and **60 operator mutants** sampled from 183 candidates; none failed to
  parse. **8 were judged equivalent** after manual analysis (5 hand, 3 automatic; arguments in
  `MUTATION_CATALOG.md`), leaving **93 non-equivalent mutants**.

## 2. Main results

| Strategy | Real defects (of 4) | Mutation score (of 93) [Wilson 95 % CI] | Hand (36) | Auto (57) | Checks | Median wall-clock per run* |
|---|---|---|---|---|---|---|
| unit (project's 192 tests) | **0** | 0.570 [0.468, 0.666] | 22 | 31 | 192 | 7.2 s |
| boundary (literature-derived) | 4† | **0.806** [0.715, 0.874] | 30 | 45 | 111 | 0.54 s |
| invariant (textbook inputs) | 0 | 0.333 [0.246, 0.434] | 12 | 19 | 16 | 0.04 s |
| property (random, no oracle) | 1 | 0.570 [0.468, 0.666] | 22 | 31 | 2 048 | 0.08 s |
| metamorphic (no oracle) | 1 | 0.462 [0.365, 0.563] | 16 | 27 | 856 | 0.28 s |
| differential (Python oracles) | 1 | 0.677 [0.577, 0.764] | 27 | 36 | 1 865 | 0.08 s |
| bounded exhaustive | 1 | 0.699 [0.599, 0.783] | 29 | 36 | 39 423 | 0.20 s |
| *any oracle-free strategy* | 1 | 0.634 [0.533, 0.725] | | | | |
| *any strategy* | 4 | 0.839 [0.751, 0.900] | | | | |

\* includes Node start-up (≈ 0.04 s); two variants ran in parallel, so only relative costs are meaningful.
† **Bias:** the boundary set was written *after* the real defects were known and contains inputs aimed at them
(ψ₁₂, ψ₁₃, negative exponents, 2¹²⁰⁰, composite RSA primes). Its 4/4 is therefore not evidence; its score on the
**randomly sampled operator mutants (45/57 = 0.79)** is the less biased measure.

**Which strategy caught which real defect.** R1 (false primality bound): boundary only. R2 (`modpow` with e < 0):
boundary only. R3 (`isqrt` > 2¹⁰²⁴): boundary, property, metamorphic, differential (random inputs up to 1 100 bits
reach the overflow). R4 (composite RSA primes): boundary and exhaustive (which enumerates composite p, q).
**The project's own unit suite detected none of the four**, although it killed 57 % of the mutants.

## 3. By error class (detected / non-equivalent)

| Class | n | unit | boundary | invariant | property | metamorphic | differential | exhaustive |
|---|---|---|---|---|---|---|---|---|
| C1 wrong condition | 6 | 5 | 6 | 3 | 3 | 4 | 6 | 6 |
| C2 boundary / off-by-one | 4 | 3 | 3 | 3 | 3 | 3 | 3 | 3 |
| C3 modular operation | 3 | 3 | 3 | 1 | 2 | 2 | 3 | 3 |
| C4 sign handling | 5 | 2 | 4 | 1 | 5 | 3 | 5 | 4 |
| C5 Bézout identity | 4 | 3 | 4 | 2 | 4 | 2 | 3 | 4 |
| **C6 primality** | 6 | **1** | 4 | 1 | 1 | 1 | 1 | 1 |
| C7 degenerate cases | 4 | 2 | 4 | 0 | 3 | 1 | 3 | 4 |
| C8 spec mismatch | 4 | 3 | 2 | 1 | 1 | 0 | 3 | 4 |
| AUTO (operators) | 57 | 31 | 45 | 19 | 31 | 27 | 36 | 36 |
| REAL | 4 | 0 | 4† | 0 | 1 | 1 | 1 | 1 |

## 4. Paired comparisons (exact McNemar, 93 mutants)

Boundary detected significantly more than every other strategy (e.g. vs unit 23 vs 1 discordant, p = 3·10⁻⁶; vs
differential 14 vs 2, p = 0.004; vs exhaustive 13 vs 3, p = 0.02). Differential and exhaustive do not differ
(2 vs 4, p = 0.69). Unit and property tie exactly (11 vs 11, p = 1) but catch *different* mutants. All 21 pairs are in
`verification_mcnemar.csv`. With 21 comparisons, p-values near 0.02–0.05 should be read with caution (no
multiplicity correction applied to this table).

## 5. Hypotheses

* **H1.1 (unit tests miss guarantee defects) — supported.** Unit: 0/4 real defects and 1/6 C6 (primality) mutants,
  while it killed 57 % of all non-equivalent mutants — a large, passing suite is not evidence that guarantees hold.
* **H1.2 (oracle-free strategies catch arithmetic logic but miss rare structured inputs) — supported.** Property
  testing reached 5/5 on sign errors (C4) and 4/4 on Bézout errors (C5) but 1/6 on primality (C6) and 0/1 on the
  false bound R1; no random generator produces ψ₁₂.
* **H1.3 (literature-derived boundary tests catch real defects cheaply) — supported, with the bias stated in †.** On
  unbiased auto mutants boundary still had the highest score (45/57) with only 111 checks.

## 6. Additional observations (negative results kept)

1. **Oracle defects are real.** The first control run flagged the *unmodified* code: the boundary oracle had no
   branch for 10⁷ ≤ n < 2⁶⁴ and failed on ψ₄. Without a control run this would have been reported as a defect in
   MATHCRYPT.
2. **Input bias hid the Lucas ladder.** The only primes above ψ₁₃ in any strategy were Mersenne primes; for them
   n + 1 is a power of two, the ladder loop never runs, and 5 Lucas mutants (H20, A010, A028, A050, A060) survived
   all seven strategies. The full differential suite (`verification/differential.py`), which tests `strongLucas`
   directly against a linear-recurrence oracle, detects all 5 (`posthoc_full_differential_on_survivors.csv`).
   Lesson: test internal components with their own oracle, and choose "special" inputs that are not special in the
   wrong way.
3. **Survivors outside the mathematical interface.** A003, A021 change UI text or a UI-only field; A001, A024 change
   behaviour only on invalid input (m = 0; even Jacobi modulus) that no strategy supplied; H40 changes a certainty
   *label*, which only the boundary strategy checked and only for `primality`, not `factorBig`.
4. **Equivalent mutants** were 8 of 101 (7.9 %); 3 more could not be proven equivalent (H39, A054, A046).

## 7. Limitations

One code base; 4 real defects (reported as counts); hand mutants and the boundary set written by the same AI
assistant that knew the real defects; mutants are not representative of all AI-generated errors (Just et al. 2014);
no formal-verification arm (no proof assistant available); manual analysis was not measured blind — a protocol for a
blind arm is in `VERIFICATION_METHODOLOGY.md` §6. Timing is confounded by parallel execution.

## 8. Practical recommendation derived from this study

For AI-assisted mathematical code: (1) for every stated guarantee, add tests at the inputs the *literature* names as
critical for that guarantee; (2) test internal components against an independent oracle; (3) run a negative control
so oracle bugs are not mistaken for code bugs; (4) do not rely on a large count of example-based tests.
