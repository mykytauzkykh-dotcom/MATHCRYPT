# Blinded mutation-testing experiment — pre-registered protocol (Phase 2, task 3)

Written and committed **before** any evaluation mutant was generated.

## Problem addressed
In Phase 1 the same AI assistant wrote the tests, the hand mutants and the boundary strategy, partly after the real
defects were known. Scores were therefore at risk of being tuned to the mutants (design bias).

## Design
1. **Freeze.** The complete test suite is serialised: the 7 Phase 1 strategies (unchanged), the Phase 2 strong-Lucas
   strategy (`lucas_p2`, fixture `tests/refs/phase2_lucas_fixture.json`), the list of unit tests, the oracle files and
   the mutant generator source. Their SHA-256 hashes and a fingerprint of every strategy input and check go into
   `results/phase2/blinded/FREEZE_MANIFEST.json`, which is committed to git. **No test may change after this commit.**
2. **Seal.** `seal` refuses to run unless the manifest is committed and the suite still matches it.
   * Seed = SHA-256(manifest hash ‖ "MATHCRYPT-phase2-blinded-evaluation"); it cannot be known while tests are written.
   * The pool comes from a separate operator catalogue (AOR, ROR, LCR, SOR, RVR, UOI, SDL — several classes absent from
     Phase 1) applied to all lines of the number-theory functions in `core.js`, `adv.js` and `m6.js`. The lines are not
     hand-picked.
   * The 60 Phase 1 automatic mutants are excluded.
   * 100 mutants are sampled. Only their hash and opaque IDs (B001…) are printed, and the sealed file is committed
     before evaluation.
3. **Evaluate.** Every frozen strategy is run on the control (unmutated code) and on every sealed mutant. The output
   carries only opaque IDs.
4. **Reveal and classify.** Descriptions are joined only after evaluation. Mutants that no strategy detects are
   classified with these pre-registered rules:
   * *equivalent (proved)* — a written argument shows identical observable behaviour on the documented precondition
     domain;
   * *equivalent (bounded evidence)* — an argument plus exhaustive agreement on a bounded domain, without a full proof;
   * *not equivalent* — a concrete distinguishing input exists, inside or outside the evaluator interface;
   * *undecided* — none of the above.
   Classification uses only the mutant text and the source, never per-strategy outcomes, which are identical (all
   negative) for survivors anyway.

## Outcomes (fixed in advance)
* **Primary:** mutation score per strategy = detected / (valid − equivalent), with Wilson 95% CI.
* **Secondary:**
  * "Phase 1 suite" (7 strategies) vs "Phase 2 suite" (+ `lucas_p2`);
  * false positives on the control;
  * scores under the sensitivity scenarios (all undecided equivalent / all non-equivalent; bounded-evidence counted
    either way).

## Known limitations of the blinding
* There is one investigator, and the generator was written by the same AI assistant. The blinding is procedural:
  commitment, a hash-derived seed and opaque IDs. It is not human double-blinding.
* The operator catalogue was chosen without seeing the sample, but with general knowledge of the code.
* `lucas_p2` was designed after Phase 1 survivors were known. The Phase 1 mutants are excluded from the evaluation set
  for that reason.
