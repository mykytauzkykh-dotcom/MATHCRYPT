/-
  Phase 3: prints the axioms every theorem depends on. `lake build` shows the output; keep the log
  (formal/lean/build_log.txt) as evidence. Expected:
  * ModPow / XGCD theorems: at most [propext, Classical.choice, Quot.sound] (standard Mathlib axioms);
  * native_decide theorems in Psi.lean: additionally `Lean.ofReduceBool` (trusts the compiler);
  * no `sorryAx` anywhere.
-/
import MathcryptFormal.ModPow
import MathcryptFormal.XGCD
import MathcryptFormal.Psi

#print axioms Mathcrypt.modpowAux_zmod
#print axioms Mathcrypt.modpow_correct
#print axioms Mathcrypt.xgcdLoop_bezout
#print axioms Mathcrypt.xgcdLoop_dvd_inputs
#print axioms Mathcrypt.xgcdLoop_common_dvd
#print axioms Mathcrypt.xgcd_spec
#print axioms Mathcrypt.psi12_factor
#print axioms Mathcrypt.psi13_factor
#print axioms Mathcrypt.psi12_not_prime
#print axioms Mathcrypt.psi12_lt_psi13
#print axioms Mathcrypt.psi12_passes_12_bases
#print axioms Mathcrypt.psi12_fails_base_41
#print axioms Mathcrypt.psi13_passes_13_bases
#print axioms Mathcrypt.v6_claim_false
