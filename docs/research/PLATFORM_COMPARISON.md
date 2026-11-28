# Scientific Platform Comparison (Recommendation 2)

MATHCRYPT is compared with SageMath, PARI/GP, CrypTool and SymPy. **Functionality** and **performance** are compared
separately. Nothing here says MATHCRYPT is "better": the systems have different purposes, and only one performance
comparison could actually be run in this environment (see §3). Method: `comparison_methodology.md`.

## 1. What each system is

| | MATHCRYPT 7.0 | SageMath | PARI/GP | CrypTool (CT2 / JCT / CTO) | SymPy |
|---|---|---|---|---|---|
| Purpose | educational/research web app for Diophantine equations, number theory, crypto | general computer-algebra system | number-theory computer algebra system | cryptography & cryptanalysis e-learning | Python symbolic mathematics library |
| Version checked | 7.0.0-dev (this branch) | 10.8 is the latest final release found (Dec 2025); 10.9 release candidates seen May 2026 | 2.17.3 stable (24 Nov 2025); 2.18.1-alpha (Jul 2026) | CT2, JCrypTool, CrypTool-Online | not installed; source/docs only |
| Licence | MIT (code), CC BY 4.0 (docs) | GPL | GPL v2 or later | CT2: Apache-2.0 | BSD |
| Runs in | any modern browser, offline (single HTML file) | local install / server, Jupyter | terminal, library, Jupyter (xeus-gp) | CT2: Windows; JCT: Win/Linux/macOS; CTO: browser | Python |
| Arithmetic | JavaScript BigInt (V8) | GMP/FLINT/PARI and others | own kernel, optional GMP | various | Python int, optional gmpy2 |

## 2. Functional comparison

Legend: ✔ provided; ◐ partial/limited; ✖ not provided; ? not verified in this study. Entries for other systems come
from their documentation (sources at the end); we did **not** run SageMath, PARI/GP, CrypTool or SymPy.

| Capability | MATHCRYPT | SageMath | PARI/GP | CrypTool | SymPy |
|---|---|---|---|---|---|
| Linear Diophantine ax + by = c, general solution | ✔ with steps | ✔ | ◐ via `gcdext` | ? | ✔ `diophantine` |
| Systems over ℤ (Smith/Hermite normal form) | ✔ | ✔ | ✔ `matsnf`, `mathnf` | ✖ | ◐ |
| Pell equation | ✔ (continued fractions, D ≤ 10¹²) | ✔ | ✔ (fundamental units of quadratic fields) | ? | ✔ (quadratic solver) |
| Euclid / extended Euclid | ✔ step-by-step | ✔ | ✔ `gcdext` | ◐ (educational plug-ins) | ✔ |
| Modular arithmetic, CRT | ✔ incl. non-coprime moduli, steps | ✔ | ✔ `chinese` | ◐ | ✔ |
| Primality | MR (13 bases), deterministic < ψ₁₃, BPSW-style *probable* above; **no proof** above ψ₁₃ | proven and probable tests | `isprime` **proves** (BPSW + APR-CL/ECPP); `ispseudoprime` = BPSW | ◐ demonstrations | strong BPSW for large n (no certificate) |
| Factorisation | trial division + Pollard ρ (≈ 80 bits practical) | ✔ many methods | ✔ SQUFOF, ρ, ECM, MPQS | ◐ demos | ✔ several methods |
| Cryptographic algorithms | textbook RSA, DH, ECC, toy LWE/ML-KEM parts, classical ciphers — **educational, not secure** | ✔ research-grade building blocks | ◐ arithmetic only | ✔ very broad (classical to modern, cryptanalysis) | ◐ few |
| Interactive visualisation | ✔ built in | ✔ via notebooks/plots | ◐ plotting | ✔ (CT2 visual programming) | via Matplotlib |
| Step-by-step educational explanations | ✔ (UA/EN) | ◐ | ✖ | ✔ (EN/DE; CT2 also RU) | ✖ |
| Experiment framework with seeds/checksums | ✔ (6 experiments + v7 research scripts) | via notebooks | via scripts | ◐ | via scripts |
| Statistical criteria (SAC/BIC) | ✔ (v7 scripts, `experiments/sac_bic.py`) | ◐ via libraries | ✖ | ✔ some S-box/avalanche tools (?) | ✖ |
| Source code open | ✔ | ✔ | ✔ | ✔ | ✔ |
| Independent verification of results | v7: differential vs Python oracles (2.1 M cases), mutation study | large test suites, long history | large test suite, long history | ? | test suite |
| Maturity / scale | one author, 2026 | decades, large community | decades, expert team | since 1998, > 60 contributors | large community |

**Where MATHCRYPT is weaker (stated plainly).** No primality *certificates*; factorisation limited to ≈ 80-bit
semiprimes; arbitrary-precision speed is V8's, not GMP's; a far smaller and younger code base with one author; the
cryptography is deliberately insecure.

**Where MATHCRYPT is different.** Runs offline from one HTML file in any browser with no installation; bilingual
Ukrainian/English step-by-step explanations; Diophantine equations, number theory and cryptography connected in one
environment with exportable, seeded experiments. These are differences in *purpose*, not evidence of superiority.

## 3. Performance comparison

### 3.1 What was measured
SageMath, PARI/GP and SymPy could not be installed (package downloads are blocked in this environment), so **no
performance numbers for them are reported** — writing any would be invention. The one comparison that could be run
fairly is MATHCRYPT (V8 BigInt) vs **CPython's built-in integers** (`math.gcd`, `pow`) on **identical inputs**:
see `results/benchmarks/benchmark_comparison.csv` and §3.2. CPython uses its own C long-integer code, not GMP, so this
is *not* a proxy for SageMath or PARI/GP.

### 3.2 Results (MATHCRYPT vs CPython only)
Median ns per call on 50 identical inputs per size; results agreed on every input (`benchmark_comparison.csv`):

| | 64 bits | 256 bits | 1024 bits | 2048 bits |
|---|---|---|---|---|
| gcd — MATHCRYPT / CPython | 1 310 / 298 | 16 169 / 1 258 | 64 973 / 6 499 | 223 943 / 14 774 |
| modpow — MATHCRYPT / CPython | 6 033 / 9 843 | 93 246 / 104 485 | 1 783 754 / 3 765 023 | 11 607 978 / 23 980 656 |

CPython's C `math.gcd` is 4–15× faster than MATHCRYPT's JavaScript Euclid loop; MATHCRYPT's `modpow` is ≈ 2× faster
than CPython's `pow` at 1024–2048 bits. Both statements are about these two runtimes on one machine only.

### 3.3 How to complete the comparison (for the author)
`comparison_methodology.md` gives the exact PARI/GP and SageMath commands for the same input files
(`results/benchmarks/comparison_inputs.json`) so the table can be extended on a machine with those systems installed.

## Sources (accessed 28 Nov 2026)
* PARI/GP: download page and announcements (2.17.3 stable, 24 Nov 2025; 2.18.1-alpha, 24 Jul 2026); FAQ (GPL v2+);
  manual, *Arithmetic functions* (`isprime`, `ispseudoprime`, `gcdext`, `chinese`, `factorint`).
* SageMath: sage-release mailing list (10.8 release; 10.9 rc, May 2026); GitLab tag list.
* CrypTool: cryptool.org (CT2, JCT, CTO pages); CT2 GitHub repository (Apache-2.0).
* SymPy: `sympy.ntheory.primetest` source (strong BPSW), `sympy.solvers.diophantine` documentation.
