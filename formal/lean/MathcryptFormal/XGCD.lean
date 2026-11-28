/-
  MATHCRYPT Phase 2 — formal model of the extended Euclidean algorithm `xgcd` (core.js).
  STATUS: NOT machine-checked (Lean unavailable in the Phase 2 and Phase 3 environments). See formal/README.md.
  SCOPE: partial correctness of a MODEL with an explicit fuel bound, for ANY quotient choice q (in particular the
  truncating BigInt division used by JavaScript). Termination and the sign normalisation of the JS code are not
  covered. This is not a verification of the JavaScript code.
-/
import Mathlib

namespace Mathcrypt

/-- One iteration replaces (o, r) by (r, o - q r) with the same update on both cofactor sequences. -/
def xgcdLoop (a b : ℤ) : ℕ → ℤ → ℤ → ℤ → ℤ → ℤ → ℤ → Option (ℤ × ℤ × ℤ)
  | 0, _, _, _, _, _, _ => none
  | fuel + 1, o, r, os, s, ot, t =>
    if r = 0 then some (o, os, ot)
    else xgcdLoop a b fuel r (o - o.tdiv r * r) s (os - o.tdiv r * s) t (ot - o.tdiv r * t)

/-- Bézout invariant: whenever the loop returns `(g, x, y)`, `a * x + b * y = g`. -/
theorem xgcdLoop_bezout (a b : ℤ) : ∀ (fuel : ℕ) (o r os s ot t g x y : ℤ),
    a * os + b * ot = o → a * s + b * t = r →
    xgcdLoop a b fuel o r os s ot t = some (g, x, y) → a * x + b * y = g := by
  intro fuel
  induction fuel with
  | zero => intro o r os s ot t g x y _ _ h; simp [xgcdLoop] at h
  | succ n ih =>
    intro o r os s ot t g x y h1 h2 h
    simp only [xgcdLoop] at h
    split_ifs at h with hr
    · simp only [Option.some.injEq, Prod.mk.injEq] at h
      obtain ⟨rfl, rfl, rfl⟩ := h
      exact h1
    · refine ih r (o - o.tdiv r * r) s (os - o.tdiv r * s) t (ot - o.tdiv r * t) g x y h2 ?_ h
      subst h1; subst h2; ring

/-- Every divisor of the result divides both inputs. -/
theorem xgcdLoop_dvd_inputs (a b : ℤ) : ∀ (fuel : ℕ) (o r os s ot t g x y : ℤ),
    (∀ d : ℤ, d ∣ o → d ∣ r → d ∣ a ∧ d ∣ b) →
    xgcdLoop a b fuel o r os s ot t = some (g, x, y) → g ∣ a ∧ g ∣ b := by
  intro fuel
  induction fuel with
  | zero => intro o r os s ot t g x y _ h; simp [xgcdLoop] at h
  | succ n ih =>
    intro o r os s ot t g x y H h
    simp only [xgcdLoop] at h
    split_ifs at h with hr
    · simp only [Option.some.injEq, Prod.mk.injEq] at h
      obtain ⟨rfl, rfl, rfl⟩ := h
      exact H _ dvd_rfl (hr ▸ dvd_zero _)
    · refine ih r (o - o.tdiv r * r) s (os - o.tdiv r * s) t (ot - o.tdiv r * t) g x y ?_ h
      intro d hdr hdo
      refine H d ?_ hdr
      have := dvd_add hdo (Dvd.dvd.mul_left hdr (o.tdiv r))
      simpa using this

/-- Every common divisor of the inputs divides the result. -/
theorem xgcdLoop_common_dvd (a b : ℤ) : ∀ (fuel : ℕ) (o r os s ot t g x y : ℤ),
    (∀ d : ℤ, d ∣ a → d ∣ b → d ∣ o ∧ d ∣ r) →
    xgcdLoop a b fuel o r os s ot t = some (g, x, y) → ∀ d : ℤ, d ∣ a → d ∣ b → d ∣ g := by
  intro fuel
  induction fuel with
  | zero => intro o r os s ot t g x y _ h; simp [xgcdLoop] at h
  | succ n ih =>
    intro o r os s ot t g x y H h
    simp only [xgcdLoop] at h
    split_ifs at h with hr
    · simp only [Option.some.injEq, Prod.mk.injEq] at h
      obtain ⟨rfl, rfl, rfl⟩ := h
      exact fun d ha hb => (H d ha hb).1
    · refine ih r (o - o.tdiv r * r) s (os - o.tdiv r * s) t (ot - o.tdiv r * t) g x y ?_ h
      intro d ha hb
      obtain ⟨ho, hr'⟩ := H d ha hb
      exact ⟨hr', dvd_sub ho (Dvd.dvd.mul_left hr' _)⟩

/-- The model started as in core.js: (o, r, os, s, ot, t) = (a, b, 1, 0, 0, 1). -/
def xgcd (a b : ℤ) (fuel : ℕ) : Option (ℤ × ℤ × ℤ) := xgcdLoop a b fuel a b 1 0 0 1

theorem xgcd_spec (a b : ℤ) (fuel : ℕ) (g x y : ℤ) (h : xgcd a b fuel = some (g, x, y)) :
    a * x + b * y = g ∧ g ∣ a ∧ g ∣ b ∧ ∀ d : ℤ, d ∣ a → d ∣ b → d ∣ g :=
  ⟨xgcdLoop_bezout a b fuel a b 1 0 0 1 g x y (by ring) (by ring) h,
   xgcdLoop_dvd_inputs a b fuel a b 1 0 0 1 g x y (fun _ ha hb => ⟨ha, hb⟩) h,
   xgcdLoop_common_dvd a b fuel a b 1 0 0 1 g x y (fun _ ha hb => ⟨ha, hb⟩) h⟩

end Mathcrypt
