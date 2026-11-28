# Baseline test results (MATHCRYPT 6.0.0, before any change)

Recorded 28 November 2026 on commit `251c74b4767d7e779a5c3d8501acf1f47ff4c038` (`main`), before the branch
`research/v7.0` was created. Raw outputs are stored in `results/baseline/` and `results/verification/`.

## Environment

| | |
|---|---|
| OS | Linux (x86-64 container), 2 logical CPUs, 7 GB RAM |
| Browser | Google Chrome for Testing 153.0.8010.12 (headless, via Playwright) |
| Node.js | v22.23.5 |
| Python | 3.13.18; pytest 9.1.1; NumPy 2.5.3; SciPy 1.18.1 |

## 1. Project's own suites

| Suite | Command | Result |
|---|---|---|
| JavaScript syntax | `node tests/check_syntax.js` | all 24 modules parse |
| Built-in suite (`M5.runTests()`) | `node tests/run_builtin_suite.js site/index.html` | **248 / 248 passed**, 7 525 ms, 0 page errors — `results/baseline/builtin_results_v6.0.0_chromium.json` |
| pytest | `python3 -m pytest tests/python -q` | **28 / 28 passed** (reproducible build, metadata consistency, Python reference values) |

The claimed "248 automated tests" exist, run and pass. **192** of the 248 also run and pass headless in Node with a
DOM stub (`verification/builtin_unit.js`); these 192 form the "unit" strategy of the verification study. The others
are asynchronous (IndexedDB, Web Crypto, Workers) or need a real DOM.

## 2. Independent differential verification of the v6.0.0 code

`python3 verification/differential.py --src <v6.0.0 modules> --label baseline_v6.0.0`
(seed 20261128; 20 properties; 2 126 334 cases; oracle = independent Python code).

| Property | Cases | Failing | Meaning |
|---|---|---|---|
| gcd, xgcd (Bézout + coefficient bound), modinv, modpow (valid input) | 60 112 | 0 | correct |
| modpow rejects e < 0, m ≤ 0 | 5 | 4 | **defect M-3** |
| isPrime == sieve, −5 ≤ n ≤ 2·10⁶ | 2 000 006 | 0 | correct |
| isPrime rejects 73 strong base-2 pseudoprimes and 55 Carmichael numbers ≤ 2·10⁶ | 128 | 0 | correct |
| isPrime rejects ψ₁ … ψ₁₃ | 10 | 2 | **defect M-1** (ψ₁₂, ψ₁₃ called prime) |
| isPrime == independent 64-bit test, random odd n | 20 000 | 0 | correct |
| Mersenne primes to 2¹²⁷⁹−1 and known composites | 39 | 0 | correct |
| `primality()` certainty labels | 8 | 8 | *feature absent in v6* (not a defect) |
| isqrt == math.isqrt incl. n > 2¹⁰²⁴ | 358 | 86 | **defect M-4** |
| strongLucas vs. oracle | 14 998 | 14 998 | *feature absent in v6* (not a defect) |
| factorBig: product = n, no composite reported as certain prime | 5 005 | 1 | **defect M-2** |
| φ, Jacobi, linear Diophantine, CRT, Pell | 23 416 | 0 | correct |
| dashboard RSA round trip; composite p, q rejected | 2 249 | 3 | **defect M-5** |

Total failing cases: 15 102, of which 15 006 come from the two absent v7 features and **96 from real defects**
(M-1…M-5). After the fixes (`--label v7.0.0-dev`): 0 failing cases out of 2 126 334.

## 3. Observation that motivates RQ1

None of the 248 built-in tests failed on code containing M-1 … M-5. The built-in suite checks textbook examples
(e.g. `isPrime(561)`, `isPrime(2⁶¹−1)`) but not the *guarantees* stated next to the code (the ψ bound, behaviour on
invalid input, very large inputs). This is quantified in `AI_VERIFICATION_STUDY.md`.
