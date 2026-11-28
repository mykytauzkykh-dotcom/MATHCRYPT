# Formal verification (Phase 2, task 5) — status: written, NOT machine-checked

Lean 4 and Mathlib could not be installed in the Phase 2 environment (no network access). The files in `lean/` were
written but **have not been checked by Lean**. They must not be cited as verified until `lake build` succeeds on
the author's machine (instructions: `external/README_EXTERNAL.md`, section C). Errors are possible: tactic names
and lemma names change between Mathlib versions.

## What is formalised

| File | Statement | Proof method | Covers |
|---|---|---|---|
| `ModPow.lean` | the binary-exponentiation model satisfies `modpow b e m ≡ b^e (mod m)` | induction, `ZMod` | mathematical model of `core.js` `modpow` |
| `XGCD.lean` | the extended-Euclid model returns `g` with `a·x + b·y = g`, `g ∣ a`, `g ∣ b`, and every common divisor divides `g`, for any quotient choice (incl. truncating division) | induction on fuel (partial correctness) | model of `core.js` `xgcd`; termination and sign normalisation not covered |
| `Psi.lean` | ψ₁₂ = 399 165 290 221 · 798 330 580 441, ψ₁₂ is not prime, ψ₁₂ < ψ₁₃, ψ₁₂ passes the 12 bases 2…37 and fails base 41, ψ₁₃ passes all 13 bases; the v6.0.0 deterministic claim is false | `norm_num` (kernel); `native_decide` (trusts the compiler) | facts about numbers behind real defect R1 |

## Mathematical proof vs. implementation verification (explicit distinction)
* **These are proofs about models.** A model is a Lean function written by hand to mirror the JavaScript loop. Nothing
  here proves that `source/modules/core.js` computes the same thing. JavaScript `BigInt` semantics, the DOM harness and
  the build step are outside the formal scope.
* **The link between model and code is empirical.** It rests on code review plus differential testing:
  `verification/differential.py` covers 2 126 334 cases and the Phase 2 Lucas suite covers 187 large inputs.
* **Implementation-level verification** would require a verified extraction or a semantics of JavaScript (e.g.
  KJS / JSCert-style); this is listed as future work.
* `native_decide` theorems are only as trustworthy as the Lean compiler. Kernel-only alternatives (`decide` with
  structural recursion) are possible but were not attempted.

## Already independently established without Lean
The numeric facts in `Psi.lean` were also checked in Python (`verification/differential.py`, Phase 2 run). The
Phase 2 report lists that output.
