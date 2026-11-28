/-
  MATHCRYPT Phase 2 — formal statement of the v6.0.0 primality defect (real defect R1).
  STATUS: NOT machine-checked (Lean unavailable in the Phase 2 and Phase 3 environments); see formal/README.md.
  TRUST: `norm_num` proofs are kernel-checked; theorems proved by `native_decide` additionally trust the Lean
  compiler (axiom `Lean.ofReduceBool`). They establish FACTS ABOUT NUMBERS that the defect analysis relies on, not
  properties of the JavaScript code.
-/
import Mathlib
import MathcryptFormal.ModPow

namespace Mathcrypt

def psi12 : ℕ := 318665857834031151167461
def psi13 : ℕ := 3317044064679887385961981

theorem psi12_factor : psi12 = 399165290221 * 798330580441 := by norm_num [psi12]
theorem psi13_factor : psi13 = 1287836182261 * 2575672364521 := by norm_num [psi13]

theorem psi12_not_prime : ¬ Nat.Prime psi12 := by
  rw [psi12_factor]; exact Nat.not_prime_mul (by norm_num) (by norm_num)

theorem psi12_lt_psi13 : psi12 < psi13 := by norm_num [psi12, psi13]

/-- `(d, s)` with `k = d * 2^s`, `d` odd (for `k ≠ 0`); fuel-bounded. -/
def split2 : ℕ → ℕ → ℕ × ℕ
  | 0, d => (d, 0)
  | f + 1, d => if d ≠ 0 ∧ d % 2 = 0 then ((split2 f (d / 2)).1, (split2 f (d / 2)).2 + 1) else (d, 0)

/-- Strong probable-prime test to base `a` (the textbook definition, independent of MATHCRYPT's code). -/
def sprp (n a : ℕ) : Bool :=
  let ds := split2 256 (n - 1)
  let x := modpowAux n 1 (a % n) ds.1
  -- squarings x^(2^j) for j = 1 .. s-1 (j = 0 is the test `x == n - 1`); Phase 3 fix: Phase 2 used j = 1 .. s,
  -- which also accepted a^(n-1) ≡ -1 and therefore did not match the textbook definition
  x == 1 || x == n - 1 || (List.range (ds.2 - 1)).any (fun i => modpowAux n 1 x (2 ^ (i + 1)) == n - 1)

def bases12 : List ℕ := [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37]
def bases13 : List ℕ := bases12 ++ [41]

theorem psi12_passes_12_bases : bases12.all (sprp psi12) = true := by native_decide
theorem psi12_fails_base_41 : sprp psi12 41 = false := by native_decide
theorem psi13_passes_13_bases : bases13.all (sprp psi13) = true := by native_decide

/-- The deterministic claim made by MATHCRYPT 6.0.0 — "every n < ψ13 that passes the 12 bases 2..37 is prime" — is
false. (The set {n : n < ψ13} is finite; the claim is refuted by the single witness ψ12.) -/
theorem v6_claim_false :
    ¬ (∀ n : ℕ, n < psi13 → 2 ≤ n → bases12.all (sprp n) = true → Nat.Prime n) := by
  intro h
  exact psi12_not_prime (h psi12 psi12_lt_psi13 (by norm_num [psi12]) psi12_passes_12_bases)

end Mathcrypt
