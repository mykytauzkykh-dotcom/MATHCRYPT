# Research questions (Recommendation 1)

The external expert's first recommendation was to narrow the research area and to separate three kinds of work that the
6.0 documentation mixed together: (a) *implementing* known algorithms, (b) *experimentally confirming* known results,
(c) obtaining *new* results. MATHCRYPT 7.0 therefore states two research questions. They are **working hypotheses for
a research direction**; nothing below claims that new scientific knowledge has already been obtained.

| Kind of work | Examples in MATHCRYPT | Scientific status |
|---|---|---|
| (a) implementation of known algorithms | Euclid, CRT, Pell via continued fractions, Miller–Rabin, LLL, textbook RSA | engineering + teaching; not new science |
| (b) experimental confirmation of known results | share of solvable ax + by = c ≈ 6ζ(3)/π² (Experiment B); π(x) vs Li(x); Lamé's bound; SAC of SHA-256 | replication; useful for teaching and for validating the software |
| (c) potentially new results | RQ1 measurements on *this* code base; RQ2 measurements on *this* runtime | small, case-study scale; novelty must be argued against the literature below |

---

## RQ1 — Verification strategies for AI-assisted number-theoretic software

> *How effective are different verification strategies at detecting mathematical and implementation errors in
> AI-assisted number-theoretic and cryptographic software?*

**Problem.** MATHCRYPT was written with AI assistance. It shipped with 248 passing tests, yet the audit found a false
mathematical guarantee (M-1) and four more defects that no test detected. Which kinds of checks would have found them,
and at what cost?

**What is already known (literature).**
* Mutation analysis is the standard way to compare test suites: artificial faults are seeded and the share that a
  suite "kills" is the mutation score (Jia & Harman, IEEE TSE 37(5):649–678, 2011).
* Mutants are a useful but imperfect stand-in for real faults; a sizeable fraction of real faults is not coupled to
  common mutation operators (Just et al., FSE 2014, pp. 654–665, doi:10.1145/2635868.2635929).
* Metamorphic testing addresses the *oracle problem* by checking relations between outputs instead of the outputs
  themselves (Chen et al., ACM Computing Surveys 51(1), Art. 4, 2018, doi:10.1145/3143561).
* Property-based testing (Claessen & Hughes, QuickCheck, ICFP 2000) and differential testing against independent
  implementations (McKeeman, Digital Technical Journal 10(1), 1998) are established; in cryptography, test-vector
  collections that target known pitfalls (e.g. Project Wycheproof) and differential fuzzing of libraries are common.
* For primality testing specifically, the relevant "pitfall" inputs are well documented: Carmichael numbers, strong
  pseudoprimes to the first m prime bases ψₘ (Jaeschke, Math. Comp. 61 (1993) 915–926; Sorenson & Webster, Math.
  Comp. 86 (2017) 985–1003), and Lucas pseudoprimes (Baillie & Wagstaff, Math. Comp. 35 (1980) 1391–1417).

**What we could not find** (search on 28 Nov 2026, not exhaustive): a controlled comparison of these strategies on
*number-theoretic* code produced with AI assistance, with real defects from the same code base used as a check on
the mutants. This gap is the potential contribution — modest in scale (one code base, one author).

**Hypotheses.**
* H1.1 Example-based unit tests detect a smaller share of *mathematical-guarantee* defects (class C6 and boundary
  classes C2/C7) than oracle-based strategies (differential, bounded exhaustive).
* H1.2 Oracle-free strategies (property, metamorphic) detect most arithmetic-logic defects (C1, C3, C5) but miss
  defects that only appear on rare, structured inputs (ψₘ, n > 2¹⁰²⁴).
* H1.3 Curated boundary tests derived from the mathematical literature detect the real defects at a fraction of the
  cost of random or exhaustive strategies.

**Variables.** Independent: verification strategy (7 levels); error class (C1–C8, REAL, AUTO). Dependent: detected
(yes/no) per variant × strategy; detection rate; mutation score; false-positive rate on the unmutated control;
false-negative rate; checks executed; wall-clock time. Controls: identical seeded inputs for every variant; same
runtime (Node 22); unmutated code as negative control; real defects re-introduced one at a time.

**Evaluation criteria.** Detection rate per class with Wilson 95 % intervals; paired comparison of strategies on the
same variants (exact McNemar test); cost per detected defect. Hypotheses are judged by these numbers, including if
they come out against us.

**Limitations.** One code base; mutants written by the same AI assistant that helped write the code (and that knows
where the real defects were — a source of bias, mitigated by the sampled operator mutants); equivalent mutants are
classified manually; no formal-verification arm (no proof assistant available in this environment).

**Potential original contribution.** A reproducible, small-scale case study with all raw data, showing *which kinds*
of checks catch *which kinds* of mathematical errors in AI-assisted code, with real defects as ground truth.

---

## RQ2 — Theoretical complexity, operation counts, bit complexity and measured time

> *How do theoretical computational complexity, arithmetic operation counts, bit complexity and empirical execution
> time relate to each other in selected number-theoretic algorithms?*

**Problem.** Statements such as "Euclid is O(log n)" are about *operation counts* on word-size numbers; on big integers
each operation costs time that grows with the operand size. Version 6.0 sometimes mixed these levels.

**What is already known.** Lamé's theorem bounds Euclid's division steps by about log_φ(min(a, b)) (Knuth, TAOCP
vol. 2, §4.5.3). With schoolbook arithmetic Euclid costs O(n²) bit operations and modular exponentiation O(n³) for
n-bit inputs; faster multiplication lowers the exponent (Crandall & Pomerance, *Prime Numbers: A Computational
Perspective*, 2nd ed., Springer 2005). Miller–Rabin with k bases costs O(k) modular exponentiations.
The *constant factors and crossover points* of a particular runtime (here V8 BigInt, i.e. Chrome and Node) are an
engineering property, not a theorem.

**Hypotheses.**
* H2.1 Operation counts (division steps; modular multiplications) grow linearly in the bit length n.
* H2.2 Over 128–2048 bits the measured time grows with an exponent below the schoolbook bit-complexity exponent
  (2 for Euclid, 3 for modpow), because V8 operates on 64-bit limbs with large fixed per-call costs.
* H2.3 Above ψ₁₃ (≈ 2⁸¹·⁵) primality testing becomes measurably slower because of the added strong Lucas test.

**Variables.** Independent: algorithm; bit length (8 … 2048). Dependent: operation count; modelled bit cost;
median time per call. Controls: seeded inputs; warm-up; repeated trials; same machine; timing excludes rendering.

**Criteria.** Log–log slopes with 95 % CIs, *descriptively*; no asymptotic claim is drawn from a fitted slope.

**Limitations.** One machine and one runtime; the bit-cost model is a model; results do not transfer to GMP
(SageMath, PARI/GP) without separate measurement.

**Potential contribution.** Mainly educational and methodological: a clean separation of four quantities that are
often conflated, with raw data. We do not expect new mathematical knowledge from RQ2.
