# Phase 3 — scientific methodology audit

Scope: the Phase 1 verification study, the Phase 2 blinded experiment, and the wording of the manuscript and reports.
New numbers come from `verification/phase3/methodology_stats.py` (output `results/phase3/methodology_stats.json`).
That script only re-analyses frozen data; no Phase 1 or Phase 2 result file was changed.

## 1. Mutation selection bias
| Source | Bias | Consequence |
|---|---|---|
| Phase 1 hand mutants (41) | Written by the same AI assistant that fixed the defects and wrote the tests, partly after the real defects were known | Scores on them are optimistic: the blinded sample gave lower scores for 5 of 7 strategies |
| Phase 1 operator mutants (60) | The source regions (`AUTO_REGIONS`) were chosen by hand | Region choice could favour some strategies |
| Phase 2 blinded mutants (100) | The catalogue was applied to *all* lines of the number-theory functions in three files, but the three files and the operator classes were chosen by the investigator | Pool limited to those files; 50 of 100 mutants are in `core.js` |
| Phase 2 blinded mutants | **Concentration.** The 100 mutants lie on only **30 source lines**, with up to 10 on one line, because MATHCRYPT's source uses long lines containing many statements | Mutants are not independent observations. Effective sample size is far below 100 (see §6) |

## 2. Equivalent-mutant classification
* **Who classified.** All decisions (Phase 1: 8 equivalents; Phase 2 blinded: 16 proved equivalents, 10 restricted
  and 2 undecided) were made by the same investigator. There was no second rater and no measure of inter-rater
  agreement.
* **Mitigations.**
  * A written argument for every decision.
  * Behavioural probes that compare complete outputs. These *refuted* no equivalence decision, and they confirmed H40
    as non-equivalent.
  * Every score is given under four or five scenarios.
* **The "restricted" category is a judgement.** It covers mutants that differ only outside the evaluator interface or
  the documented precondition. Several of them change what a learner sees, such as step texts or the displayed
  period length. Calling them "restricted" can make the strategies look better than they are for an *educational*
  tool. They are therefore reported separately and never merged with the equivalents.
* **Verdict.** Adequate for a case study. A second independent rater is needed before stronger claims.

## 3. Procedural blinding and the terms "pre-registered" and "blinded"
**What was done.**
1. The protocol was written.
2. The suite was frozen and its manifest committed (local commit 516d2e7).
3. The seed was derived from the manifest hash.
4. 100 mutants were sampled and sealed (local commit c4397d9).
5. Evaluation ran with opaque IDs.
6. Results were revealed and classified.

**What can and cannot be checked by a third party.**
* **Checkable:** the sample is a deterministic function of the frozen manifest. Re-running `seal` on the frozen
  files reproduces the same 100 mutants, and the content hashes (`manifest_hash`, `sealed_hash`) can be recomputed.
* **Not checkable:** the *order in time*. Git commit dates are set by the committer and can be changed. The commits
  were never pushed, timestamped by a third party (e.g. OpenTimestamps) or deposited. The public history (task 7)
  also has *new* commit hashes, though `public_commit_map.tsv` maps old to new.
* **Not excluded: "seed grinding".** An investigator could have frozen many slightly different suites and kept the
  one whose derived sample looked favourable. The protocol makes this costly and visible only if all attempts are
  kept. Nothing records how many freezes were attempted, beyond the claim that there was one.
* **Not human blinding.** One investigator, an AI assistant working under the author's direction, designed the
  catalogue, the tests and the classification.

**Wording decision.**
* "Pre-registered" is **not justified**. Pre-registration normally means a public, time-stamped registration (for
  example on OSF) before data collection.
* Replace it with **"hash-committed protocol (committed locally before evaluation; not publicly registered)"**.
* Replace "blinded" with **"procedurally blinded"**, together with the explanation above.
* Applied in manuscript v0.3. The Phase 2 documents are kept unchanged as a historical record, with a note in the
  Phase 3 report.

## 4. Oracle independence
* **Code independence.** The Python oracles share no code with MATHCRYPT and often use a different algorithm: sieve,
  brute force, matrix-power Lucas, Pocklington verification. "Independent oracle" is accurate in the sense of
  *implementation-independent*.
* **Author independence.** None. The oracles, the fixes and the tests come from the same AI assistant, so common-mode
  misconceptions are possible.
  * Evidence that this risk is real: in Phase 1 the control run exposed one oracle defect, and in Phase 3 two harness
    defects were found before any external run (`znstar(n)[1]` used as λ(n), and an eager expression table).
* **External systems.** SymPy, PARI/GP and SageMath, which would provide genuinely author-independent oracles, have
  still **not** been run (no network). This is the most important open validity gap.
* **Wording.**
  * "Independent second phase" or "independent re-verification" should read **"re-executed verification (same AI
    assistant, new session)"**.
  * Only the *external audit* the author commissioned is independent in the human sense.
  * Applied in v0.3.

## 5. Timeout sensitivity
| Experiment | Detected variants | Detected *only* by timeout |
|---|---|---|
| Phase 1 (105 variants) | 82 | 7 (A004, A006, A012, A016, A020, A039, A042) |
| Phase 2 blinded (100) | 71 | 12 |

* Both protocols count timeouts (90 s per strategy) as detection. A timeout is an observable difference — the control
  run never timed out — but it is not a check of mathematical correctness.
* Phase 2 reports scores with and without timeouts. **Phase 1 should be reported the same way.** v0.3 states the
  count.
* The Phase 3 field-check demonstration does **not** count timeouts.

## 6. Statistical significance
* **Boundary versus each other strategy** (blinded; exact McNemar; Holm adjustment over these 6 comparisons):

  | Comparison | Discordant pairs | p (unadjusted) | p (Holm) |
  |---|---|---|---|
  | boundary vs unit | 18 vs 2 | 0.0004 | 0.002 |
  | boundary vs invariant | 27 vs 0 | 1.5·10⁻⁸ | 9·10⁻⁸ |
  | boundary vs property | 15 vs 1 | 0.0005 | 0.002 |
  | boundary vs exhaustive | 15 vs 2 | 0.002 | 0.007 |
  | boundary vs metamorphic | 12 vs 2 | 0.013 | 0.026 |
  | boundary vs differential | 9 vs 2 | 0.065 | 0.065 |

  These conclusions survive the Holm adjustment. McNemar still treats mutants as independent, which they are not
  (§1).
* **Cluster bootstrap.** Whole source lines were resampled: 28 lines carrying the 84 non-equivalent mutants,
  5 000 resamples.
  * The 95 % intervals are wide: boundary 0.50–0.76, differential 0.36–0.73, metamorphic 0.34–0.68, unit 0.30–0.60,
    invariant 0.16–0.49.
  * Boundary ranks first in **98.4 %** of resamples, and invariant last in **99.6 %**.
  * **The order of the five middle strategies is not statistically resolved.** The Phase 2 statement that "the middle
    of the ranking changes" must be weakened to "the middle ranks are not distinguishable in this sample". Applied
    in v0.3.
* **Wilson intervals** in the Phase 2 tables assume independence and are therefore too narrow. v0.3 reports the
  cluster-bootstrap intervals alongside them.
* **Real defects:** n = 4. No rate is reported, only counts.

## 7. Reproducibility
* **Reproduced:** deterministic outputs were byte-identical across Phase 1, 2 and 3 re-runs (differential summaries,
  built-in test outcomes). These were the **same environment and the same assistant**, so this shows determinism,
  not independent reproduction.
* **Pending:** independent reproduction on the author's machine (external systems, Lean) — scripts and checksums
  provided — and by a third party, which requires publication.
* **Risk:** the Lean build depends on Mathlib master at the time of building. The script records the exact commit
  afterwards.

## 8. Single-project case study
* One code base, one language and engine (JavaScript, V8), one development history with AI assistants of unknown
  versions, and four real defects.
* No claim about AI-assisted software *in general* is supported. Every statement in v0.3 is scoped to "in this case
  study". The contributions are framed as an empirical case study plus reusable protocols and artefacts.

## 9. Novelty claims reviewed
| v0.2 claim | Status | v0.3 |
|---|---|---|
| "To our knowledge this [blinded mutation experiment] is uncommon in single-project case studies" | No systematic search was done, so this is unsupported | Removed; the design is described without a novelty claim |
| "no prior work compares these strategies on AI-assisted number-theoretic code" | Based on a targeted, non-systematic search | Kept only with the explicit qualifier, and listed as *unconfirmed novelty* |
| "coverage-gap analysis" as a contribution | A finding of this case study | Kept as an empirical finding, not as a method |
| "four-way separation of complexity measures" | Standard practice | Reworded as a reporting choice, not a contribution |

## 10. Summary of required manuscript changes (all applied in v0.3)
1. "pre-registered" → "hash-committed (local)"; "blinded" → "procedurally blinded".
2. "independent" restricted to implementation-independence and to the external audit.
3. Cluster-bootstrap intervals added; middle ranks reported as unresolved; Holm-adjusted p-values reported.
4. Timeout-only detections for Phase 1 stated.
5. Unsupported novelty claims removed; known results, empirical findings and unconfirmed novelty separated.
6. External comparison and Lean reported as not run / not checked.
