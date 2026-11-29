# External mathematical verification (B1) — Phase 4 final status

**Status: UNRESOLVED.** No comparison with SymPy, PARI/GP or SageMath has been executed. Nothing in the manuscript
or the release notes may claim external verification until the author's local run has been returned and examined.

## Why it could not be executed here (29 Nov 2026)
* `pip` cannot reach PyPI or files.pythonhosted.org. conda-forge and the PARI site are unreachable (curl status 000).
* apt has no `pari-gp` package.
* The recorded attempts are in `results/phase4/external/attempt_{sympy,pari,sage,gp}_status.json`, each with
  `available: false` and the exact reason.

## What Phase 4 did (targeted)
1. **Adapter review.** One more reference-adapter defect was found. **SymPy `xgcd` used `sympy.gcdex`**, the
   polynomial extended gcd. Over ℚ every nonzero integer is a unit, so it would have returned gcd 1 and reported
   false MATHCRYPT failures. It now uses `sympy.igcdex`. The Phase 3 adapter defects (PARI λ, the missing `gp`
   backend) remain fixed.
2. **Operations added.** Requested in Phase 4; the 1 996 earlier inputs are byte-identical:

   | Operation | Inputs | Notes |
   |---|---|---|
   | factorisation | 120 integers ≤ 62 bits, including semiprimes of 20–31-bit primes, prime powers and smooth numbers | |
   | primitive roots | 93 moduli < 600 | Each external tool's own totient, multiplicative-order and primitive-root-existence functions recompute the complete set of roots, which is compared with MATHCRYPT's set, φ and count. Multiplicative orders are thereby checked for every unit tested |
   | primitive roots, n = 1 | separate row | The convention changed by the S1 fix, so tool conventions may legitimately differ; such a difference is reported as a convention difference, not hidden |
   | Pell, x² − Dy² = 1 | 130 values of D | SymPy `diop_DN`; PARI `quadunit(4D)`, squared if its norm is −1; Sage via PARI (**not independent of PARI**) |

3. **Raw outputs.** Every case is now saved: inputs, MATHCRYPT output, external output and verdict
   (`<tool>_raw.jsonl`), together with versions, platform, input and output SHA-256 and the UTC date.
4. **Plumbing checks (not external evidence).**
   * *Self-test* with Python reference implementations: 2 340 cases, 0 disagreements. These references were written
     by the same assistant.
   * *Mock gp*: 2 340 cases, 0 disagreements. This checks only script generation and parsing.
5. **Scripts.** The expected input checksum was updated to `c6b77352…71bb`. The WSL script passes `bash -n`. The
   PowerShell script could not be executed here.
6. **Correctness before performance.** The `ext_seconds` column times only the external tool.

## MATHCRYPT defects found by external comparison
None. Nothing was executed. **This is not evidence of absence.**

## How the author resolves B1
* **WSL 2 / Ubuntu:**
  ```sh
  cd MATHCRYPT
  bash external/run_external_wsl.sh --sage
  ```
* **Windows PowerShell** (SymPy and PARI/GP only; install Python 3.11+ and the PARI/GP Windows installer first):
  ```powershell
  cd MATHCRYPT
  Set-ExecutionPolicy -Scope Process Bypass
  .\external\run_external_windows.ps1
  ```
* **What to return:** send back the zip file printed at the end. Each disagreement will then be classified as
  1. a MATHCRYPT defect;
  2. a reference-adapter defect;
  3. a convention difference, such as the n = 1 primitive root or the sign of Bézout coefficients;

  and documented before any claim is made.
