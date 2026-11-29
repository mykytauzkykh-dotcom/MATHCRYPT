# Lean 4 formal verification (B2) — Phase 4 final status

**Status: UNRESOLVED.** No theorem has been machine-checked. Nothing may be described as formally verified.

## Attempt in this environment
`bash formal/lean/check_lean.sh` was run on a copy of the sources (`results/phase4/lean/lean_build.log`). It stopped
while downloading the Lean toolchain manager:

```
curl: (22) The requested URL returned error: 403
exit status: 22
```

`lake build` was therefore never reached. Evidence of the attempt is in `results/phase4/lean/build_evidence/`:
environment, source SHA-256 and the log. These sources are byte-identical to Phase 3 and were not changed in Phase 4.

## Static checks that were possible
* **No `sorry`, `admit` or `axiom` declarations** in any `.lean` file. The grep guard in `check_lean.sh` and
  `check_lean.ps1` enforces this before any build.
* **No statement was weakened.** Phase 3 changed only the strong-test model (to the textbook definition) and one
  proof step. The statements below are the ones that must be checked.

| File | Theorem | Statement (verbatim, abridged types) | Proof method |
|---|---|---|---|
| ModPow | `modpowAux_zmod` | ∀ e r b, ↑(modpowAux m r b e) = ↑r · ↑b ^ e in `ZMod m` | strong induction, `ring` |
| ModPow | `modpow_correct` | ↑(modpow b e m) = ↑b ^ e in `ZMod m`, for every m (including 0 and 1) | case split, uses `ZMod.natCast_self` |
| XGCD | `xgcdLoop_bezout` | invariants a·os + b·ot = o and a·s + b·t = r ⇒ (result `some (g,x,y)` ⇒ a·x + b·y = g) | induction on fuel |
| XGCD | `xgcdLoop_dvd_inputs` | (every common divisor of o, r divides a and b) ⇒ result ⇒ g ∣ a ∧ g ∣ b | induction on fuel |
| XGCD | `xgcdLoop_common_dvd` | (every common divisor of a, b divides o and r) ⇒ result ⇒ ∀ d, d ∣ a → d ∣ b → d ∣ g | induction on fuel |
| XGCD | `xgcd_spec` | `xgcd a b fuel = some (g,x,y)` ⇒ a·x + b·y = g ∧ g ∣ a ∧ g ∣ b ∧ (∀ d, d ∣ a → d ∣ b → d ∣ g) | from the three above |
| Psi | `psi12_factor`, `psi13_factor` | ψ₁₂ = 399165290221 · 798330580441; ψ₁₃ = 1287836182261 · 2575672364521 | `norm_num` |
| Psi | `psi12_not_prime`, `psi12_lt_psi13` | ¬ Nat.Prime ψ₁₂; ψ₁₂ < ψ₁₃ | `norm_num`, `Nat.not_prime_mul` |
| Psi | `psi12_passes_12_bases`, `psi12_fails_base_41`, `psi13_passes_13_bases` | strong-test facts for bases 2…37 (and 41) | `native_decide` |
| Psi | `v6_claim_false` | ¬ ∀ n < ψ₁₃, 2 ≤ n → (passes bases 2…37) → Nat.Prime n | from the above |

**Known scope limits** (stated in the sources since Phase 2; not introduced to obtain compilation):
* The XGCD theorems are *partial correctness*: they hold whenever the fuel-bounded model returns a result.
  Termination for a given fuel and the sign normalisation of the JavaScript code are not covered.
* All theorems concern Lean *models*, not the JavaScript implementation.

## Exact instructions for the author
1. **Install and build.**
   * Linux, macOS or WSL 2:
     ```sh
     cd MATHCRYPT/formal/lean
     bash check_lean.sh
     ```
   * Windows PowerShell:
     ```powershell
     cd MATHCRYPT\formal\lean
     Set-ExecutionPolicy -Scope Process Bypass
     .\check_lean.ps1
     ```

   The script installs elan, adopts Mathlib's own `lean-toolchain`, runs `lake update`, `lake exe cache get` (about
   5 GB) and `lake build`, and writes `build_evidence/`.
2. **Return** `formal/lean/build_evidence/` zipped. It must contain:
   * `build_log.txt`, including the `#print axioms` output of `Axioms.lean`;
   * `environment.txt`, with the exit status;
   * `lake-manifest.json`, which pins the Mathlib commit actually used;
   * `source_sha256.txt`, which must equal `results/phase4/lean/build_evidence/source_sha256.txt`.
3. **If a proof fails:** the build log names the theorem. It will be repaired mathematically, never replaced by
   `sorry` or an axiom, and the statement will not be weakened.
4. **Only after** exit status 0, and an axiom report matching `AXIOM_REPORT.md`, may the manuscript say
   "machine-checked (models)".
