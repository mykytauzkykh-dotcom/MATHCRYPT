# Formal verification (Lean 4 + Mathlib)

## Status (Phase 3, 28 Nov 2026): **NOT machine-checked**
Lean, elan and Mathlib could not be installed in the assistant's environment (no network). **No statement in this
folder may be described as formally verified until `check_lean.sh` / `check_lean.ps1` has succeeded and its
evidence (`build_evidence/`) has been archived.**

## What the files prove (once checked)

| File | Theorems | What they are about |
|---|---|---|
| `ModPow.lean` | `modpowAux_zmod`, `modpow_correct` | A **model** of right-to-left binary exponentiation computes bᵉ in ZMod m, for every m (m = 1 and m = 0 included) |
| `XGCD.lean` | `xgcdLoop_bezout`, `xgcdLoop_dvd_inputs`, `xgcdLoop_common_dvd`, `xgcd_spec` | A **model** of the extended Euclidean loop with fuel, for any quotient choice (`Int.tdiv`, as in JS BigInt). *If* it returns (g, x, y), then a·x + b·y = g, g divides a and b, and every common divisor divides g (partial correctness; sign normalisation and termination are not covered) |
| `Psi.lean` | `psi12_factor`, `psi13_factor`, `psi12_not_prime`, `psi12_lt_psi13`, `psi12_passes_12_bases`, `psi12_fails_base_41`, `psi13_passes_13_bases`, `v6_claim_false` | **Facts about numbers.** ψ₁₂ is composite and passes the strong test to the 12 bases 2…37, so the 6.0.0 claim "every n < ψ₁₃ passing these 12 bases is prime" is false |
| `Axioms.lean` | `#print axioms` for every theorem | Evidence of the trusted base (see below) |

## Models versus the JavaScript implementation
The theorems are about Lean definitions written to *mirror* `core.js`. They do **not** verify the JavaScript code. The
link between model and code rests only on:
* code review (each model's docstring quotes the JS loop it models);
* differential testing of the real code (`verification/differential.py`, 2 126 334 cases).

JavaScript semantics, BigInt behaviour, the input validation in `modpow`, and the sign normalisation in `xgcd` are
outside the formal scope.

## Trusted base (expected `#print axioms` output — to be confirmed by the build log)
* **ModPow and XGCD theorems:** at most `propext`, `Classical.choice`, `Quot.sound`, the standard axioms of Lean/Mathlib.
* **The three `native_decide` theorems in `Psi.lean`:** `psi12_passes_12_bases`, `psi12_fails_base_41` and
  `psi13_passes_13_bases`. They additionally use `Lean.ofReduceBool`, so they **trust the Lean compiler and runtime**,
  not only the kernel. `v6_claim_false` inherits this through `psi12_passes_12_bases`.
* **The `norm_num` facts** (factorisations, compositeness, ψ₁₂ < ψ₁₃) are kernel-checked.
* **No `sorry`, `admit` or user `axiom`.** The check scripts refuse to build if any of them appears.
* Independently of Lean, the three `native_decide` statements were re-evaluated with a Python transcription of the
  exact Lean definitions. They are true. This is a cross-check, not a proof.

## Changes in Phase 3 (before any build)
* **`Psi.lean`: `sprp` corrected.** Phase 2 tested squarings j = 1…s, which also accepts a^(n−1) ≡ −1. This did not
  match the textbook strong test. It now tests j = 1…s−1. On ψ₁₂ and ψ₁₃ both versions give the same results, but
  the definition is now correct.
* **`ModPow.lean`:** the m = 1 case no longer depends on finding a `Subsingleton (ZMod 1)` instance.
* **`Axioms.lean`** added.
* **Check scripts** added. They adopt the Lean toolchain of Mathlib master at run time, and the Mathlib commit that was
  actually used is then pinned in `lake-manifest.json`, which is copied to `build_evidence/`.

## How to check (your computer)
* **Linux / macOS / WSL 2:** `cd formal/lean && bash check_lean.sh`
* **Windows PowerShell:** `cd formal\lean; Set-ExecutionPolicy -Scope Process Bypass; .\check_lean.ps1`

The first build downloads about 5 GB (the Mathlib cache) and takes 10–40 minutes. Send back
`formal/lean/build_evidence/` (zipped). It contains:
* the build log, including the `#print axioms` output;
* the Lean, Lake and Mathlib versions;
* the manifest;
* SHA-256 hashes of the checked sources.

If a proof fails, the log shows which one. It will then be repaired, never bypassed.
