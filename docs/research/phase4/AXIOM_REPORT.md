# Axiom report — Lean models (Phase 4)

**Observed axioms: NONE YET.** `lake build` has not run, so `#print axioms` has produced no output. The table gives
the **expected** trusted base. It must be compared with the real `#print axioms` output in the author's
`build_log.txt`, and any difference investigated.

| Theorem(s) | Expected axioms | Trust implications |
|---|---|---|
| `modpowAux_zmod`, `modpow_correct`, `xgcdLoop_bezout`, `xgcdLoop_dvd_inputs`, `xgcdLoop_common_dvd`, `xgcd_spec`, `psi12_factor`, `psi13_factor`, `psi12_not_prime`, `psi12_lt_psi13` | a subset of `propext`, `Classical.choice`, `Quot.sound` | standard foundations of Lean 4 and Mathlib; kernel-checked |
| `psi12_passes_12_bases`, `psi12_fails_base_41`, `psi13_passes_13_bases` | the standard axioms plus `Lean.ofReduceBool` | `native_decide`: also trusts the Lean compiler and runtime that evaluate `sprp` |
| `v6_claim_false` | the standard axioms plus `Lean.ofReduceBool` (inherited from `psi12_passes_12_bases`) | as above |

* **Must not appear:** `sorryAx` (it would indicate `sorry`) and any user-declared axiom. A static scan found none
  (`grep` for `sorry`, `admit` and `axiom`: 0 hits).
* **Independent cross-check, not a proof:** a Python transcription of the exact `split2`, `modpowAux` and `sprp`
  definitions evaluates the three `native_decide` statements to the expected truth values (Phase 3).
* **Possible alternative:** if `Lean.ofReduceBool` is unacceptable to a reviewer, the three facts could be proved
  with kernel `decide` and an efficient model, at a cost in build time. This was not attempted.
