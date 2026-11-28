/-
  MATHCRYPT Phase 2 — formal model of `modpow` (core.js).
  STATUS: written for Lean 4 + Mathlib; NOT machine-checked (Lean unavailable in the Phase 2 and Phase 3 environments).
  SCOPE: this proves properties of a MATHEMATICAL MODEL of the algorithm (right-to-left binary exponentiation with
  reduction modulo m). It does NOT verify the JavaScript implementation; the link between model and code is
  established only by code review and by differential testing (verification/differential.py).
-/
import Mathlib

namespace Mathcrypt

/-- Model of the loop `while(e>0n){if(e&1n)r=r*b%m;b=b*b%m;e>>=1n}` followed by returning `r` (reduced). -/
def modpowAux (m : ℕ) (r b e : ℕ) : ℕ :=
  if e = 0 then r % m
  else modpowAux m (if e % 2 = 1 then r * b % m else r) (b * b % m) (e / 2)
termination_by e
decreasing_by omega

/-- Loop invariant, stated in `ZMod m`: the model computes `r * b ^ e`. -/
theorem modpowAux_zmod (m : ℕ) :
    ∀ e r b : ℕ, ((modpowAux m r b e : ℕ) : ZMod m) = (r : ZMod m) * (b : ZMod m) ^ e := by
  intro e
  induction e using Nat.strong_induction_on with
  | _ e ih =>
    intro r b
    rw [modpowAux]
    split_ifs with h0 h1
    · subst h0; simp [ZMod.natCast_mod]
    · rw [ih (e / 2) (by omega)]
      push_cast [ZMod.natCast_mod]
      have he : e = 2 * (e / 2) + 1 := by omega
      conv_rhs => rw [he]
      ring
    · rw [ih (e / 2) (by omega)]
      push_cast [ZMod.natCast_mod]
      have he : e = 2 * (e / 2) := by omega
      conv_rhs => rw [he]
      ring

/-- Model of `modpow(b, e, m)` for `m ≥ 1`, `e ≥ 0` (after input validation). -/
def modpow (b e m : ℕ) : ℕ := if m = 1 then 0 else modpowAux m 1 (b % m) e

/-- Correctness of the model: `modpow b e m ≡ b ^ e (mod m)`. -/
theorem modpow_correct (b e m : ℕ) : ((modpow b e m : ℕ) : ZMod m) = (b : ZMod m) ^ e := by
  unfold modpow
  split_ifs with hm
  · -- m = 1: every element of ZMod 1 is 0 (avoids relying on a `Subsingleton (ZMod 1)` instance)
    subst hm
    have h10 : (1 : ZMod 1) = 0 := by simpa using ZMod.natCast_self 1
    have hz : ∀ x : ZMod 1, x = 0 := fun x => by rw [← mul_one x, h10, mul_zero]
    rw [hz ((0 : ℕ) : ZMod 1), hz ((b : ZMod 1) ^ e)]
  · rw [modpowAux_zmod]; simp [ZMod.natCast_mod]

end Mathcrypt
