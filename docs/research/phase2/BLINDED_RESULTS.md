# Blinded mutation experiment — results (Phase 2, task 3)

Protocol: `BLINDED_MUTATION_PROTOCOL.md` (committed before any evaluation mutant existed).
Data: `results/phase2/blinded/` — `FREEZE_MANIFEST.json` (commit 516d2e7), `SEALED_MUTANTS.json` (commit c4397d9,
sealed hash `bab1acfb…67f2`), `blinded_raw_results.csv`, `blinded_catalog_revealed.csv`, `survivor_probes.csv`,
`extra_probe_B008_B049.jsonl`, `equivalence_phase2.json`, `blinded_scores.csv`, `blinded_summary.json`.
Scripts: `verification/phase2/blinded_study.py`, `probe_blinded_survivors.py`, `extra_probe.py`, `analyze_blinded.py`.

## 1. Execution
* **Sample.** Pool of 319 candidate mutants (7 operator classes over all lines of the number-theory functions in
  `core.js`, `adv.js`, `m6.js`). Phase 1 automatic mutants were excluded. 100 were sampled with the
  manifest-derived seed: AOR 43, ROR 32, LCR 11, SOR 6, UOI 4, SDL 3, RVR 1. By file: `core.js` 50, `adv.js` 29,
  `m6.js` 21.
* **Validity.** All 100 compiled; none was a syntax or load error.
* **Control.** The unmodified code raised **no false alarm in any of the 8 strategies**.
* **Run.** The evaluation was interrupted once by a container restart and re-run from the start under the same
  sealed file. Only the complete second run is recorded. Wall time was ≈ 77 min on 2 vCPU.
* **Survivors.** 29 mutants were detected by no strategy. They were classified **after reveal** with the
  pre-registered rules, using the mutant text, the source and behavioural probes (complete outputs, including step
  texts and error messages, compared with the reference).

## 2. Classification of the 29 survivors

| Category | n | Mutants |
|---|---|---|
| equivalent — proved | 16 | B015, B016, B018, B037, B038, B039, B040, B042, B051, B053, B062, B069, B072, B081, B083, B088 |
| equivalent — bounded evidence | 0 | — |
| not equivalent, but only outside the evaluator interface or documented precondition | 10 | B002, B009, B013, B024, B031, B046, B064, B071, B096, B097 |
| not equivalent (value-level) | 1 | **B093** |
| undecided | 2 | B008, B049 |

The written argument for every mutant is in `equivalence_phase2.json`. Points of note:

* **B093 — a real, reachable defect missed by every strategy.** `factorBig` sets `probable` for prime cofactors
  m ≤ ψ₁₃ instead of m ≥ ψ₁₃. For example, `factorBig(17).probable` becomes true. No strategy checks the
  `probable` flag. The same oracle gap explains why Phase 1 mutant H40 survived: Phase 2 confirmed H40
  non-equivalent with the prime 3 317 044 064 679 887 385 962 123 just above ψ₁₃. **Recommended test addition (not
  made, because the suite is frozen):** check `probable` against `n ≥ ψ₁₃` for prime cofactors.
* **User-visible differences outside the evaluator interface.** Several restricted mutants still change what the user
  sees:
  * B009 and B064 change the displayed period length of √D;
  * B002, B024 and B096 change CRT step texts;
  * B046 changes a Pell step-table value;
  * B031 changes the "pairwise coprime" flag.
  These are real defects for an *educational* tool. The evaluator interface, which compares values only, does not
  see them. This is a construct-validity limitation of value-only oracles.
* **B013** accepts even n ≡ 2 (mod 4) in the exported `strongLucas`. This is outside the documented precondition
  (n odd), and `primality()` is unaffected.
* **B097** changes only the internal insertion order of a Map (and running time: 25 s versus 0.7 s on one input).
* **B008 and B049** remain undecided. No distinguishing input was found among all odd n < 4·10⁶ (B008) and 20 000
  semiprimes with factors in (10⁵, 3·10⁶) (B049), but there is no proof either.

## 3. Scores (pre-registered primary outcome)

Score = detected / (100 − mutants treated as equivalent), with Wilson 95 % CIs. Main column (scenario B): only the 16
proved equivalents are removed (denominator 84). Range: from scenario A (nothing removed, denominator 100) to
scenario D (proved + restricted + undecided removed, denominator 72). Scenario C (proved + restricted,
denominator 74) lies between them (`blinded_scores.csv`).

| Strategy | Detected (of 100) | Score, scenario B [95 % CI] | Range A–D | Phase 1 score (S0, hand + operator mutants) |
|---|---|---|---|---|
| boundary | 54 | 0.643 [0.536, 0.737] | 0.540–0.750 | 0.806 |
| differential | 47 | 0.559 [0.453, 0.661] | 0.470–0.653 | 0.677 |
| metamorphic | 44 | 0.524 [0.418, 0.627] | 0.440–0.611 | 0.462 |
| exhaustive | 41 | 0.488 [0.384, 0.593] | 0.410–0.569 | 0.699 |
| property | 40 | 0.476 [0.373, 0.582] | 0.400–0.556 | 0.570 |
| unit | 38 | 0.452 [0.350, 0.559] | 0.380–0.528 | 0.570 |
| invariant | 27 | 0.321 [0.231, 0.427] | 0.270–0.375 | 0.333 |
| lucas_p2 (Phase 2) | 36 | 0.429 [0.328, 0.535] | 0.360–0.500 | — |
| any Phase 1 strategy | 57 | 0.679 [0.573, 0.769] | 0.570–0.792 | 0.839 |
| any strategy incl. lucas_p2 | 71 | 0.845 [0.753, 0.907] | 0.710–0.986 | — |

## 4. Comparisons and hypotheses

* **H1.4, ranking across equivalence scenarios: supported.** The order of the seven Phase 1 strategies is identical
  in all four blinded scenarios.
* **H1.4, ranking against Phase 1: partially supported.**
  * Preserved: boundary testing is best and textbook invariants are worst.
  * Changed: the middle order. Blinded: boundary > differential > metamorphic > exhaustive > property > unit >
    invariant. Phase 1: boundary > exhaustive > differential > unit = property > metamorphic > invariant.
  * Spearman's ρ between the two rankings ≈ 0.70 (n = 7, ties averaged; descriptive only).
* **Absolute scores are mostly lower on blinded mutants**: five strategies lose 0.09–0.21, invariants are about
  equal (−0.01) and metamorphic testing gains 0.06. A drop was expected. Phase 1 mutants were partly hand-written for known
  defect classes, and the Phase 1 boundary set was written after the real defects were known. For example, boundary
  scores 0.643 here versus 0.806 in Phase 1, and the union of Phase 1 strategies scores 0.679 versus 0.839.
* **Boundary versus others** (exact McNemar, all 100 mutants): boundary detects more than unit (18 vs 2 discordant,
  p = 0.0004), invariant (27 vs 0, p < 10⁻⁴), property (15 vs 1, p = 0.0005), exhaustive (15 vs 2, p = 0.002) and
  metamorphic (12 vs 2, p = 0.013). Against differential the difference is not significant (9 vs 2, p = 0.065).
  These p-values are not adjusted for multiplicity.
* **Unit versus property:** 5 vs 7 discordant, p = 0.77. The Phase 1 tie is reproduced.
* **Adding the Phase 2 Lucas strategy:**
  * 14 mutants are detected *only* by `lucas_p2`. All of them are in the strong Lucas / Jacobi code (`core.js`
    lines 58–66).
  * The union rises from 57 to 71 of 100 (McNemar 14 vs 0, p = 0.0001).
  * This is independent confirmation, on mutants generated after the suite was frozen, of the coverage gap found in
    Phase 1. The Mersenne-only inputs left the Lucas ladder untested.
  * Caveat: `lucas_p2` was designed after the Phase 1 survivors were known. Its gain is not circular here, because the
    evaluation mutants did not exist when it was frozen.
* **By operator class:**
  * ROR mutants survived most often (16 of 32), and almost all of these are proved equivalent. Relational
    replacements such as `===` → `<=` on non-negative quantities are often semantically neutral.
  * AOR mutants were mostly detected (36 of 43); 6 of the 7 AOR survivors change only displayed text or fields.

## 5. Limits of this experiment
* The blinding is procedural: commitment, a hash-derived seed and opaque IDs. One investigator, assisted by one AI
  system, designed the catalogue, the tests and the classification.
* Equivalence was judged by the same investigator after reveal. This is mitigated by written arguments, behavioural
  probes and four scenarios, but not by an independent judge.
* **Timeouts count as detection** (90 s per strategy; 180 s for the unit suite), as in Phase 1.
  * 12 mutants are detected *only* through timeouts: B006, B019, B022, B032, B033, B052, B059, B075, B086, B089,
    B090 and B092. The control run never timed out, so a timeout is an observable behavioural difference (a hang or
    a large slowdown). It is not a value check, however.
  * If timeouts were **not** counted, scenario-B scores would fall: boundary 0.536, differential 0.417, exhaustive
    0.417, metamorphic 0.381, unit 0.369, property 0.333, invariant 0.286; union of Phase 1 strategies 0.560; all
    strategies 0.702.
  * Boundary would still rank first and invariant last. In the middle, exhaustive would tie with differential and
    unit would move above property (`blinded_summary.json`, key `timeouts`).
  * On a much slower machine, timeout-based detections could change. `blinded_raw_results.csv` records, for every
    cell, the failing-check count or the word `timeout`.
