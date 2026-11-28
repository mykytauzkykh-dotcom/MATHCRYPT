# Running the external comparisons (SymPy, PARI/GP, SageMath) and the Lean proofs locally

**Why this is needed.** The Phase 2 environment had no network access. SymPy, PARI/GP (cypari2), SageMath and
Lean 4 could not be installed there. The status files in `external/results/*_status.json` record this as
`"available": false`, and **no numbers exist for these tools yet**. The scripts below produce them on your machine.

What *was* run in Phase 2: `external/compare_external.py run --tool selftest`. It checks the comparison plumbing
against Python built-ins and is **not** an external-system comparison.

---

## A. Windows 10/11 with WSL 2 (recommended)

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
