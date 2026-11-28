# Mathematical verification of MATHCRYPT 7.0 (Recommendation 3)

For each algorithm: (1) statement, (2) preconditions, (3) postconditions, (4) invariants, (5) correctness argument,
(6) complexity (n = bit length), (7) edge cases, (8) implementation limits, (9) independent reference used.
Evidence: `results/verification/differential_summary_v7.0.0-dev.csv` (20 properties, 2 126 334 cases, 0 failures),
the 7 in-app regression tests, and the bounded-exhaustive strategy in the verification study. "Verified" below means
*checked on these inputs*; only the cited theorems are proofs.

Source: `source/modules/core.js` unless stated. All arithmetic is exact (`BigInt`).

---

### 1. Euclidean algorithm — `gcd(a, b)`
1. gcd(a, b) = largest d ≥ 0 dividing a and b; gcd(0, 0) = 0.
2. a, b ∈ ℤ (any sign). 3. result ≥ 0, divides a and b, and every common divisor divides it.
4. gcd(a, b) = gcd(b, a mod b) at each step; |b| strictly decreases.
5. The invariant holds because any common divisor of a, b divides a − qb; termination because |b| decreases.
6. Division steps ≤ log_φ(min) + O(1) (Lamé); measured 1.00·n slope (`COMPLEXITY_ANALYSIS.md`); O(n²) bit operations
   (schoolbook). 7. zero, negative, equal, Fibonacci neighbours (worst case). 8. none beyond memory.
9. Python `math.gcd` — 20 051 random + edge cases, 41×41 exhaustive grid.

### 2. Extended Euclid — `xgcd(a, b)` → {g, x, y}
1. Find x, y with ax + by = g = gcd(a, b). 2. a, b ∈ ℤ.
3. g ≥ 0; ax + by = g; for g ≠ 0: |x| ≤ max(1, |b|/g), |y| ≤ max(1, |a|/g).
4. r_i = a·s_i + b·t_i for each remainder r_i (the defining invariant of the extended algorithm).
5. At termination r = g (up to sign, normalised by negating g, x, y together).
6. as Euclid. 7. g < 0 normalisation, a = 0 or b = 0, |a| = |b|. 8. —
9. Python `math.gcd` + check of the identity: 20 051 cases; exhaustive |a|, |b| ≤ 20.

### 3. Linear Diophantine equation — `dio(a, b, c)`
1. Solve ax + by = c in ℤ². 2. a, b, c ∈ ℤ.
3. Solvable ⇔ g | c (g = gcd(a, b)); then all solutions are x = x₀ + (b/g)t, y = y₀ − (a/g)t, t ∈ ℤ.
   Degenerate: a = b = 0 ⇒ every (x, y) if c = 0, none otherwise.
4. x₀ = x·c/g, y₀ = y·c/g from Bézout. 5. Bézout gives a particular solution; the difference of two solutions solves
   the homogeneous equation, whose solutions are exactly multiples of (b/g, −a/g) because gcd(a/g, b/g) = 1.
6. as xgcd. 7. a = 0 or b = 0, negative c, c = 0. 8. `countSol` uses floor/ceil division helpers — covered by
   built-in tests. 9. existence by `math.gcd`; general solution by substitution at several t; minimal step checked
   (a non-minimal step would miss solutions) — 10 009 cases; exhaustive |a|, |b| ≤ 6, |c| ≤ 8.

### 4. Modular inverse — `modinv(a, m)`
1. x with ax ≡ 1 (mod m). 2. m ≥ 1. 3. returns x ∈ [0, m) if gcd(a, m) = 1, else `null`; m = 1 → 0.
5. From Bézout a·x + m·y = 1 ⇒ ax ≡ 1. 9. Python `pow(a, −1, m)` — 10 006 cases; exhaustive m ≤ 30.

### 5. Modular exponentiation — `modpow(b, e, m)`
1. bᵉ mod m. 2. **e ≥ 0, m ≥ 1** (v7: otherwise `RangeError`, defect M-3). 3. result ∈ [0, m).
4. Right-to-left square-and-multiply: r·b^(remaining e) ≡ bᵉ (mod m).
6. ≤ 2·bitlen(e) modular multiplications (measured slope 1.00); O(n³) bit operations schoolbook.
7. e = 0 (→ 1 mod m), m = 1 (→ 0), negative b. 9. Python `pow` — 10 004 cases; exhaustive b ≤ 11, e ≤ 11, m ≤ 15.

### 6. Integer square root — `isqrt(n)`
1. ⌊√n⌋. 2. n ≥ 0. 3. r² ≤ n < (r + 1)². 4. Newton from above: x_{k+1} = ⌊(x_k + n/x_k)/2⌋ ≥ ⌊√n⌋.
5. Final ±1 correction loops guarantee the postcondition. 8. v7 seeds from the bit length when n ≥ 2¹⁰⁰⁰ (defect M-4).
9. `math.isqrt` — 358 cases up to 5000 bits; exhaustive n < 3000.

### 7. Primality — `primality(n)` / `isPrime(n)` (Miller–Rabin + strong Lucas)
1. Decide whether n is prime and say how certain the answer is.
2. n ∈ ℤ. 3. `{prime, certainty ∈ {deterministic, probable}, method}`; `isPrime(n) = primality(n).prime`.
4. n − 1 = 2ˢd, d odd; for each base a: aᵈ ≡ 1 or a^(2ʲd) ≡ −1 for some 0 ≤ j < s (otherwise a is a witness).
5. **Theorem used.** ψ₁₃ = 3 317 044 064 679 887 385 961 981 is the least composite that is a strong pseudoprime to all
   bases 2, 3, …, 41 (Sorenson & Webster 2017, Thm 1.1). Hence for n < ψ₁₃ passing all 13 bases ⇒ prime.
   The bound is a property of this *base set*, not of the number of bases: the first 12 bases are correct only below
   ψ₁₂ = 318 665 857 834 031 151 167 461 (v6 defect M-1). For n ≥ ψ₁₃ the 13 rounds plus a strong Lucas test give a
   BPSW-style **probable** prime (no counterexample to BPSW is known, but none is proven impossible). A composite
   verdict is always certain.
6. 13 modular exponentiations ⇒ O(n) multiplications; Lucas adds O(n) multiplications (measured jump between 64
   and 128 bits in `COMPLEXITY_ANALYSIS.md`). 7. n < 2, n ∈ base set, even n, Carmichael numbers, ψ₁…ψ₁₃,
   strong Lucas pseudoprimes (5459, 5777, …), Mersenne numbers.
8. Above ψ₁₃ no certificate (ECPP/APR-CL) is produced; the UI says "probable (not a proof)".
9. Sieve to 2·10⁶ (exhaustive); 73 strong base-2 pseudoprimes + 55 Carmichael numbers; ψ₁…ψ₁₃; 20 000 random
   64-bit n against Sinclair's deterministic 7-base set (different bases); Mersenne primes to 2¹²⁷⁹ − 1.
   Strong Lucas: agreement with a linear-recurrence oracle for all odd n < 30 000.

### 8. Chinese remainder theorem — `crtSolve(eqs)` (adv.js)
1. x with x ≡ rᵢ (mod mᵢ). 2. mᵢ ≥ 1, any rᵢ.
3. Consistent ⇔ rᵢ ≡ rⱼ (mod gcd(mᵢ, mⱼ)) for all pairs; then unique x ∈ [0, lcm). Otherwise `ok:false`.
4. After k merges: x satisfies the first k congruences and M = lcm(m₁…m_k).
5. Merging x ≡ X (mod M) with x ≡ r (mod m): solvable iff g = gcd(M, m) | (r − X); then u = ((r − X)/g)·(M/g)⁻¹ mod m/g.
9. brute force over [0, lcm) — 5 000 random systems with 1–4 congruences; exhaustive pairs with moduli ≤ 9.

### 9. Pell equation — `pellSolve(D)` (adv.js)
1. Fundamental solution of x² − Dy² = 1. 2. D ≥ 1 (UI limits D ≤ 10¹²).
3. D square → `{square:true}`; else the least positive (x, y). 4. continued-fraction recurrences
   m' = da − m, d' = (D − m'²)/d, a' = ⌊(a₀ + m')/d'⌋; convergents h/k.
5. Every solution is a convergent of √D; the first convergent with h² − Dk² = 1 is the fundamental solution
   (Lagrange; see H. W. Lenstra, *Solving the Pell equation*, Notices AMS 49(2), 2002).
7. D = 1, perfect squares, long periods (D = 61, 109, 181, 991). 8. iteration/time budget; returns `error:'iter'`.
9. brute-force search for the least y (y < 10⁵) — 407 values of D.

### 10. Factorisation — `factorBig(n)` (m6.js)
Trial division to 10⁵, then Pollard ρ (f(x) = x² + c, c = 1…7, 250 000 iterations each) with `isPrime` on cofactors.
3. product of the returned powers = n always; `complete:false` if ρ gives up; `probable:true` if a factor ≥ ψ₁₃ was
   accepted only probabilistically (v7 threshold, defect M-2). 6. ρ needs ~√p iterations for the smallest prime p;
   the benchmark records 2 of 4 balanced 80-bit semiprimes as `incomplete` (`results/benchmarks/factorization_timeouts.csv`).
9. trial-division oracle — 5 005 cases incl. ψ₁₂ = 399 165 290 221 · 798 330 580 441.

### 11. Arithmetic functions — φ, Jacobi, Carmichael λ (m6.js)
φ(n) = Π p^(e−1)(p − 1); Jacobi via quadratic reciprocity with the (2/n) rule; λ via lcm over prime powers
(λ(2ᵉ) = 2^(e−2) for e ≥ 3). References: φ by counting (3 000 cases); Jacobi as a product of Legendre symbols via
Euler's criterion (5 000 cases); λ by brute-force definition (n ≤ 130, exhaustive).

### 12. Textbook RSA (crypto.js, adv.js, m9g.js)
n = pq, d = e⁻¹ mod φ(n); m ↦ mᵉ mod n ↦ (mᵉ)ᵈ ≡ m (mod n) for 0 ≤ m < n (Euler + CRT for m not coprime to n).
Preconditions p ≠ q prime, gcd(e, φ) = 1 — now enforced in all three implementations (defect M-5).
**Not secure**: no padding, small keys, deterministic. 9. round trip and `pow` comparison — 2 249 key/message pairs.

---

## Regression tests

In-app (`source/modules/report.js`, prefix "v7 регресія"): ψ₁₂ and ψ₁₃ composite; certainty labels for 2¹²⁷ − 1 and
2⁶¹ − 1; strong Lucas pseudoprimes 5459, 5777; `factorBig(ψ₁₂)`; `modpow` input validation; `isqrt(2²⁰⁰⁰ + 5)`.
Python: `tests/python/test_differential.py` runs `verification/differential.py --quick` in CI.

## What was not done

* No formal proof in a proof assistant (Lean, Coq, Isabelle, Dafny). None was available offline in this
  environment; this is listed as future work. Bounded exhaustive checking is **not** a proof for all inputs.
* SageMath / PARI/GP / SymPy could not be installed (no network for package installs), so they were not used as
  oracles. Python's standard library and hand-written brute-force oracles were used instead. Re-running the
  differential suite with PARI/GP as oracle is the first item in `DEVELOPMENT_PLAN.md`.
