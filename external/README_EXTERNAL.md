# External verification (SymPy, PARI/GP, SageMath) — how to run it and send the results back

> **Phase 3 status (28 Nov 2026):** not run by the assistant. The cloud environment has no network, so SymPy, PARI/GP
> and SageMath could not be installed (`pip` cannot reach PyPI; no `gp`, `sage` or conda). **No external result is
> reported anywhere in the paper.** The comparison is ready for you to run.

## Quick start

| Your machine | Command (from the repository root) | Systems compared |
|---|---|---|
| WSL 2 / Ubuntu | `bash external/run_external_wsl.sh` | SymPy, PARI/GP (`gp` and, if it installs, `cypari2`) |
| WSL 2 / Ubuntu, with SageMath | `bash external/run_external_wsl.sh --sage` (downloads 2–4 GB) | + SageMath (conda-forge) |
| Windows PowerShell | `Set-ExecutionPolicy -Scope Process Bypass; .\external\run_external_windows.ps1` | SymPy, PARI/GP (Windows installer) |

* **Inputs and outputs.** Both scripts check the SHA-256 of `external/inputs.json` (`c6b77352…71bb`) and compare the
  external system with `external/mathcrypt_outputs.json`, which holds MATHCRYPT's outputs on exactly those inputs.
  Node.js is not needed.
* **Result.** Each script ends with a zip file: `~/MATHCRYPT_external_results_<date>.zip` from WSL, or the same name
  in your Documents folder on Windows. **Send that zip back** (attach it in the chat). It contains, per tool:
  * `<tool>_agreement.csv` — the number of cases, agreements and disagreements per function;
  * `<tool>_status.json` — versions, platform, input and output hashes, and up to 500 disagreeing cases with
    arguments;
  * `environment_*.txt`.
* **Testing status of the scripts themselves.**
  * The WSL script passed `bash -n` here.
  * The PowerShell script could not be executed here (no PowerShell).
  * The `gp` code path was tested against a *mock* gp executable (`external/tests/mock_gp.py`; result in
    `results/phase3/external/MOCK_gp_plumbing_*`). That checks the harness, **not** PARI.

## What is compared, and how outputs are normalised
* gcd: the value.
* Extended gcd: the gcd value plus the Bézout identity a·x + b·y = g. The coefficients are not compared, because
  systems normalise them differently.
* Modular inverse: a non-invertible input counts as agreement when MATHCRYPT returns `null` and the other system
  raises an error.
* Modular power, Jacobi/Kronecker symbol, φ, Carmichael λ, integer square root: the value.
* CRT: the pair (x mod M, M), or "inconsistent" on both sides.
* Primality: a boolean.
  * PARI `isprime` and Sage `is_prime` **prove** primality, so they are used up to 512 bits.
  * Above 512 bits, `ispseudoprime` / `is_pseudoprime` (BPSW) is used, and `prove_bits` is recorded.
  * SymPy `isprime` is BPSW-based for large n (no proof).
  * MATHCRYPT is deterministic below ψ₁₃ and "probable" above it.
* **Phase 4 additions** (existing inputs unchanged):
  * factorisation: the sorted (p, e) list; an incomplete MATHCRYPT result counts as a disagreement.
  * primitive roots: existence, φ(n), and the complete root set recomputed with the tool's own multiplicative-order
    function. n = 1 is a separate row because of conventions.
  * Pell: the fundamental solution. The Sage row uses PARI and is not independent of it.
* **Raw outputs:** every case is written to `<tool>_raw.jsonl`.
* Correctness is compared before performance. The `ext_seconds` column times only the external system, so it is not
  a speed comparison with MATHCRYPT.

## Phase 3 fixes to the harness (found before anything was run)
* **Carmichael λ in PARI:** the Phase 2 adapter used `znstar(n)[1]`, which is φ(n). It now uses the largest cyclic
  factor `znstar(n).cyc[1]`.
* **gp executable:** the backend, which Phase 2 documented but had not implemented, is added.
* **SymPy xgcd (found in Phase 4):** `sympy.gcdex` is the polynomial extended gcd, which gives gcd 1 for
  nonzero integers over ℚ. It was replaced by `sympy.igcdex`.
* **Eager expression table:** the mock found that the gp backend built its expression table eagerly, which crashed
  on one-argument functions. Fixed.

## Phase 2 notes (kept)
A. Windows 10/11 with WSL 2 (recommended)

```powershell
# PowerShell (Administrator), once:
wsl --install -d Ubuntu-24.04
# reboot if asked, open "Ubuntu 24.04" from the Start menu, create a user
```

Inside Ubuntu:

```bash
sudo apt update && sudo apt install -y python3-venv python3-pip nodejs npm git pari-gp
cd ~ && git clone /mnt/c/Users/<YOU>/GitHub/MATHCRYPT mathcrypt && cd mathcrypt
git checkout research/v7.0-phase2          # local branch restored from the Phase 2 bundle
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements-research.txt sympy==1.14.0 cypari2
node --version                              # >= 18

python3 external/compare_external.py export          # inputs + MATHCRYPT outputs (needs Node)
python3 external/compare_external.py run --tool sympy
python3 external/compare_external.py run --tool pari
```

The SymPy cross-check in the test suite then runs automatically: `python3 -m pytest tests/python`.

### SageMath (optional, large: ≈ 3–5 GB)

```bash
curl -L -O https://github.com/conda-forge/miniforge/releases/latest/download/Miniforge3-Linux-x86_64.sh
bash Miniforge3-Linux-x86_64.sh -b && ~/miniforge3/bin/conda init && exec bash
mamba create -y -n sage sage python=3.11 && mamba activate sage
sage -python external/compare_external.py run --tool sage
```

## B. Native Windows (without WSL)

* **SymPy:** `py -m pip install sympy`, then `py external\compare_external.py run --tool sympy`.
* **PARI/GP:** install the Windows binary from the official PARI/GP site. cypari2 has no official Windows wheels;
  use WSL for `--tool pari`.
* **SageMath:** not supported natively on Windows; use WSL.

## C. Lean 4 (formal proofs in `formal/lean/`)

```bash
curl https://raw.githubusercontent.com/leanprover/elan/master/elan-init.sh -sSf | sh -s -- -y
source ~/.elan/env
cd formal/lean
lake exe cache get        # downloads pre-built Mathlib (several GB)
lake build                # checks every proof; must finish without errors or `sorry`
```

On Windows without WSL, install elan with the official Windows installer, then use the same `lake` commands in
PowerShell.

## D. What to send back
`external/results/*.csv`, `external/results/*_status.json` and the complete `lake build` output. These files are the
evidence. Until they exist, the paper must say "not performed".

## E. How to read the results
* `disagree = 0` for a function means MATHCRYPT agrees with the external system on every input of that function.
* Above ψ₁₃, MATHCRYPT's verdict is probable (13 Miller–Rabin bases plus strong Lucas). The reference verdicts differ
  in kind:
  * PARI's `isprime` and Sage's default `is_prime` return proven verdicts (APRCL/ECPP-based);
  * SymPy's `isprime` is deterministic below 2⁶⁴ and BPSW above.
  Agreement is evidence, not a proof of MATHCRYPT's correctness.
* Timings in `ext_seconds` are the external system's time only. They are not a fair performance comparison with
  MATHCRYPT, which runs in a browser, and must not be presented as one.
