# Review of equivalent-mutant decisions and sensitivity analysis (Phase 2, task 6)

Data: `results/phase2/equivalence/behavioural_comparison.csv`, `sensitivity_phase1.csv`,
`sensitivity_rankings_phase1.json`; script `verification/phase2/equivalence_review.py`, `sensitivity.py`.

## 1. Method
Every Phase 1 mutant that no strategy detected (8 classified as equivalent, 15 as not equivalent) was re-examined in
two independent ways:

1. **Written argument.** A decision counts as *proved* only if it covers the whole precondition domain.
2. **Behavioural comparison.** The mutant and the unmutated v7 code were run on the same targeted domains, and the
   complete outputs were compared: values, `null`, and the class of any thrown error. The domains were:
   * `modinv` for a ∈ [−60, 60], m ∈ [0, 40];
   * `isqrt` for n ∈ [0, 10⁵], plus 3 000 random values of up to 6 000 bits and 1 500 values r², r² ± 1;
   * every two-congruence CRT system with moduli ≤ 12, plus 20 000 random systems;
   * `factorBig` for n ≤ 30 000, prime squares p² with 17 ≤ p < 10⁵ (every 5th prime) and ψ₁₃·k;
   * `jacobi` on a 61 × 164 grid that includes invalid n;
   * `pell` for D ≤ 400;
   * `strongLucas` for n < 3 000;
   * 3 000 random `primality` and 3 000 random `dio` inputs.

   A difference on any input proves non-equivalence. Agreement is bounded evidence only.

## 2. The eight Phase 1 equivalents

| ID | Phase 1 decision | Phase 2 argument | Status |
|---|---|---|---|
| H08 | equivalent | For m = 1, `xgcd(mod(a,1), 1) = xgcd(0, 1)` returns g = 1, x = 0, so `mod(0,1) = 0`, identical to the removed shortcut. For m ≠ 1 the shortcut is not taken in either version. | proved |
| H14 | equivalent, *"assumes convergence within 200 iterations"* | **Strengthened: no convergence assumption is needed.** Let r = ⌊√n⌋. (i) Integer AM–GM: for every integer x ≥ 1, ⌊(x + ⌊n/x⌋)/2⌋ ≥ r, because x + ⌊n/x⌋ = ⌊x + n/x⌋ ≥ ⌊2√n⌋ ≥ 2r. So every Newton iterate y satisfies y ≥ r. (ii) At every exit of the loop x ≥ r: on `y === x` because x = y; on `y === x+1 && y*y > n` because y > r, so x = y − 1 ≥ r; on reaching the cap because x is the last iterate. (iii) The decrement loop then stops at the largest x ≤ the exit value with x² ≤ n, which is r. (iv) Hence `(x+1)² > n` and the increment loop never executes, so `<` and `<=` are indistinguishable. | **proved** (upgraded) |
| H15 | equivalent | n = 0 still takes the shortcut. For n = 1, seed = 1 and y = ⌊(1 + 1)/2⌋ = 1 = x, so the loop breaks; neither correction loop runs and 1 is returned. Negative n throws before the shortcut in both versions. | proved |
| H29 | equivalent | If m₂ = 1 then `modinv(·, 1) = 0` and `mod(·, 1) = 0`, so u = 0 with or without the branch. | proved |
| H30 | equivalent | By induction 0 ≤ x < M and 0 ≤ u ≤ m₂ − 1, so x + M·u ≤ M·m₂ − 1 = nM − 1. The value is already reduced. | proved |
| A013 | equivalent | d takes only odd values 17, 19, …, so d = 100 000 is never reached and `<` ≡ `<=`. | proved |
| A027 | equivalent | For n ≥ 2 the seed is ≥ 1: ⌊√n⌋ ≥ 1 on the float path, 2^k ≥ 1 on the bit-length path. The guarded assignment never executes whichever literal is mutated. | proved |
| A056 | equivalent | If m₂ = 1 then nM = M and x + M·1 ≡ x (mod nM). | proved |

## 3. Undetected but not equivalent (Phase 1) — re-examined

| ID | Phase 2 finding | Category |
|---|---|---|
| H20, A010, A028, A050 | Detected in Phase 2 by the strong-Lucas suite on Pocklington-certified non-Mersenne primes, end-to-end through `primality()`. | not equivalent (confirmed) |
| A022 | `strongLucas(3)` differs. `primality(3)` is decided before Lucas is called, so the mutant is unreachable through `primality()` but reachable through the exported function. | not equivalent; interface-dependent |
| A060 | Differs on small composites through the exported `strongLucas`. Unreachable through `primality()` (trial division by 2…41 runs first). | not equivalent; interface-dependent |
| A001, A024 | Differ only outside the documented precondition: `modinv(a, 0)`, and `jacobi` with even n. | not equivalent; precondition-dependent |
| A003, A021 | Differ only in fields or messages outside the evaluator interface (`coprime` flag, error text). | not equivalent; interface-dependent |
| A044 | Differs only when the Pell iteration cap is reached; not reached for D ≤ 400. | not equivalent; budget-dependent |
| H39, A054 | Depend on Pollard ρ finding p for n = p². No distinguishing input found (see §4); no proof either. | undecided |
| A046 | One extra squaring would accept a composite with a^(n−1) ≡ −1 for a witness base. No such input in the domains. | undecided |
| H40 | Factors in [ψ₁₃, 1000·ψ₁₃) mislabelled as certain. The planned input ψ₁₃·3 does **not** distinguish (ψ₁₃ is composite with small factors); the prime p = 3 317 044 064 679 887 385 962 123 just above ψ₁₃ does: `factorBig(p).probable` is true in v7 and false in the mutant (`h40_distinguishing_input.json`). No strategy checks the `probable` flag. | not equivalent (confirmed) |

## 4. Behavioural comparison results
Run on 28 Nov 2026 (`equivalence_review_log.txt`, 6 min 52 s; outputs compared through the evaluator interface of
`verification/js_eval.js`, error class only):

| Mutant(s) | Inputs that differ (first example) |
|---|---|
| H08, H14, H15, H29, H30, A013, A027, A056 (the 8 equivalents) | **none** — consistent with the proofs in §2 |
| H20, A010, A028, A050 | 71 / 194 / 452 / 446 (`strongLucas(5)`, `(13)`, `(5)`, `(11)`; also via `primality`) |
| A022, A060 | 1 (`strongLucas(3)`) / 2 (`strongLucas(5)`) — exported function only |
| A001 | 121 (`modinv(−60, 0)`: RangeError vs "0") — outside the precondition m ≥ 1 |
| A024 | 4 941 (`jacobi(−30, −3)`: Error vs 0) — outside the precondition (n odd, positive) |
| A003, A021 | none through the evaluator interface (they differ only in the `coprime` flag / error text, which it does not expose) |
| A044 | none (Pell cap not reached for D ≤ 400) |
| H39, A054, A046 | none — remain **undecided** |
| H40 | none in this domain; distinguished by a separate input (see §3) |

No Phase 1 "equivalent" decision was contradicted. The Phase 2 audit report (§6) summarises this.

## 5. Sensitivity analysis
Equivalent mutants are undetected by every strategy by definition, so a decision changes only the denominator.
Scenarios:

| Scenario | Equivalents (of 101) | Denominator |
|---|---|---|
| S4 none (lower bound) | 0 | 101 |
| S0 = S1 (Phase 1 decisions, re-proved) | 8 | 93 |
| S2 interface/precondition-restricted | 15 | 86 |
| S3 maximal (also undecided) | 18 | 83 |

| Strategy | S4 | S0/S1 | S2 | S3 |
|---|---|---|---|---|
| boundary | 0.743 [0.650, 0.818] | 0.806 [0.715, 0.874] | 0.872 [0.785, 0.927] | 0.904 [0.821, 0.950] |
| differential | 0.624 [0.526, 0.712] | 0.677 [0.577, 0.764] | 0.733 [0.631, 0.815] | 0.759 [0.657, 0.838] |
| unit | 0.525 [0.428, 0.619] | 0.570 [0.468, 0.666] | 0.616 [0.511, 0.712] | 0.639 [0.531, 0.734] |
| any strategy | 0.772 [0.681, 0.843] | 0.839 [0.751, 0.900] | 0.907 [0.827, 0.952] | 0.940 [0.867, 0.974] |

**Conclusions.**
* The ranking of all seven strategies is identical in every scenario (`sensitivity_rankings_phase1.json`).
* Absolute scores move by up to ±0.10 between the extreme scenarios. Phase 1 should therefore have reported a range,
  not a point.
* The Phase 1 point estimates (S0) are neither the most favourable nor the least favourable choice.
