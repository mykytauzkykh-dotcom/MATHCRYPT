# Computational complexity analysis (Recommendation 5, RQ2)

Data: `results/benchmarks/benchmark_raw_data.csv` (every trial), `operation_counts.csv` (every input),
`benchmark_summary.csv`, `scaling_fits.csv`, `factorization_timeouts.csv`, `environment.json`.
Figures: `figures/complexity_time.png`, `complexity_operations.png`, `complexity_bitcost.png`,
`complexity_theory_vs_empirical.png`. Method: `BENCHMARK_METHODOLOGY.md`.
Machine: Intel Xeon @ 2.10 GHz, 2 logical CPUs, Linux; Node v22.23.5 (V8 12.4) — the same JavaScript engine family
as Chrome. Run date 28 Nov 2026.

## 1. The four quantities are different things

| Algorithm | Theory (operations) | Theory (bits, schoolbook) | Measured operations per bit (2048 bits) | Fitted exponent of **operations** (128–2048 bits) | Fitted exponent of **time** (128–2048 bits), 95 % CI |
|---|---|---|---|---|---|
| Euclid gcd | O(n) divisions (Lamé) | O(n²) | 0.588 | 1.002 [0.990, 1.015] | **1.33** [1.30, 1.36] |
| Extended Euclid | O(n) | O(n²) | 0.587 | 1.002 [0.994, 1.010] | **1.26** [1.17, 1.35] |
| Modular exponentiation | ≤ 2n multiplications | O(n³) | 1.503 | 1.002 [1.001, 1.004] | **2.13** [1.69, 2.56] |
| Miller–Rabin, prime input (13 bases) | 13 × ≈1.5n | O(n³) | 19.48 | 1.001 [0.997, 1.006] | **2.11** [1.64, 2.58] |
| Miller–Rabin, random odd input | most rejected early | — | (not comparable) | 0.67 [−0.04, 1.38] | 1.88 [1.25, 2.51] |

(The bit-cost model reproduces exponents 2.00 and 3.00 by construction — it is a model, see §4.)

## 2. Results against the hypotheses

**H2.1 (operation counts are linear in n) — supported.** All slopes are 1.00 within ±0.02 for the deterministic
algorithms. The constants match theory:
* Euclid: 0.588 division steps per bit at 2048 bits. The known average for random inputs is
  (12 ln 2 / π²)·ln N = 0.584·n steps (Heilbronn 1969, Dixon 1970; Knuth TAOCP vol. 2 §4.5.3). This is an
  experimental *confirmation of a known result*, not a new one.
* Modular exponentiation: 1.50 multiplications per exponent bit (n squarings + ≈ n/2 multiplications for a random
  exponent).
* Miller–Rabin on primes: 19.5 ≈ 13 × 1.5 multiplications per bit, as expected when all 13 rounds run.

**H2.2 (time exponent below the schoolbook bit-complexity exponent) — supported in this range.** Euclid's time grows
like n^1.33, not n²; modpow like n^2.13, not n³. Between 128 and 2048 bits the operands have only 2–32 machine words
of 64 bits, so fixed per-call costs (BigInt allocation, interpreter/JIT overhead) are large compared with the
word-by-word work. **This does not contradict the O(n²)/O(n³) bounds**: those are asymptotic, and an empirical slope
over one decade of sizes cannot confirm or refute an asymptotic bound. That is exactly why the four quantities must be
reported separately.

**H2.3 (extra cost above ψ₁₃) — supported, but the effect is smaller than the raw jump suggests.** For prime inputs
the median time grows ×9.0 from 64 to 128 bits while the Miller–Rabin multiplication count only doubles (×2.03).
A separate measurement (`benchmarks/lucas_share.js` → `results/benchmarks/lucas_share.csv`, same primes timed with the
full `primality` and with `strongLucas` alone) shows the strong Lucas step takes **19–26 %** of the total time above
ψ₁₃ (96 bits: 21.6 %, 128: 22.9 %, 256: 21.3 %, 512: 26.2 %, 1024: 18.9 %), i.e. it adds roughly 25–35 % on top of
the 13 Miller–Rabin rounds. Most of the 64→128-bit jump therefore comes from Miller–Rabin itself on two-limb
operands, not from the Lucas test.

## 3. Factorisation (trial division to 10⁵ + Pollard ρ)

Balanced semiprimes, 2–5 per size, time limit 10 s each (`factorization_timeouts.csv`):

| bits of n | 15–24 | 31–32 | 39–48 | 55–64 | 71–72 | 79–80 |
|---|---|---|---|---|---|---|
| inputs | 10 | 5 | 10 | 10 | 5 | 5 |
| median time | 0.37 ms | 2.6 ms | 8.5 ms | 16.3 ms | 0.36 s | 3.8 s |
| outcome | all complete | all complete | all complete | all complete | all complete | **2 of 5 incomplete** (both 80-bit) |

"Incomplete" means Pollard ρ exhausted its iteration budget (7 × 250 000) and the program correctly reported
`complete:false` instead of a wrong factorisation. Expected: ρ needs on the order of √p ≈ 2^(bits/4) iterations.
Larger sizes were deliberately not attempted (Recommendation 5: no infeasible factorisation runs).

## 4. What the bit-cost model is and is not

The "bit complexity" curve charges len(B)·(len(A) − len(B) + 1) per division and 2k² per modular multiplication of
k-bit numbers. It reproduces the textbook exponents by construction. It is useful to *show* the difference between
counting operations and counting bit work; it is not a measurement of V8, which uses 64-bit limbs and (for large
operands) faster multiplication algorithms.

## 5. MATHCRYPT vs CPython integers on identical inputs

`benchmarks/compare_cpython.py` → `results/benchmarks/benchmark_comparison.csv` (50 identical inputs per size,
21 trials, results cross-checked: `results_agree = True` in every row). Median ns per call:

| Operation | bits | MATHCRYPT (V8 BigInt) | CPython 3.13 int | ratio MATHCRYPT / CPython |
|---|---|---|---|---|
| gcd | 64 | 1 310 | 298 | 4.4 |
| gcd | 256 | 16 169 | 1 258 | 12.9 |
| gcd | 1024 | 64 973 | 6 499 | 10.0 |
| gcd | 2048 | 223 943 | 14 774 | 15.2 |
| modpow | 64 | 6 033 | 9 843 | 0.61 |
| modpow | 256 | 93 246 | 104 485 | 0.89 |
| modpow | 1024 | 1 783 754 | 3 765 023 | 0.47 |
| modpow | 2048 | 11 607 978 | 23 980 656 | 0.48 |

MATHCRYPT's gcd (a JavaScript loop allocating a new BigInt per division) is 4–15× slower than CPython's `math.gcd`
(implemented in C); MATHCRYPT's modular exponentiation is about 2× faster than CPython's `pow` at 1024–2048 bits.
This is one runtime against another on one machine; it says nothing about GMP-based systems.

## 6. Limitations

One machine, one runtime, 2 shared CPUs (noise visible in IQRs at 1024–2048 bits); random inputs only (worst cases
such as Fibonacci pairs are tested for correctness, not timed); no comparison with GMP-based systems — see
`PLATFORM_COMPARISON.md`.
