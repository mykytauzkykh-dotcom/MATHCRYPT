# MATHCRYPT 7.0 — Phase 2 independent verification: audit report

**Date:** 28 November 2026
**Branch:** `research/v7.0-phase2`. This is a local branch built on `research/v7.0` (7f3156e). It has **not been
pushed, merged, tagged, released or uploaded.**
**Prepared by:** an AI assistant (Claude, Anthropic), working under the author's direction.

Every number in this report was produced by a script in the repository during this session. Nothing was copied from
Phase 1 without being re-run. Anything that could not be run is marked **not run**.

## 0. Summary

| # | Task | Status | Key result |
|---|---|---|---|
| 1 | Remaining differential and browser tests | **done** | 2 126 334 cases, 0 failures (full run; the external audit stopped at 2 080 666). Chrome suites 257/257 (v7) and 248/248 (v6.0.0). All byte-identical to Phase 1. |
| 2 | Strong Lucas expansion and surviving mutants | **done** | 52 certified non-Mersenne primes, 10 standard primes, 125 structured composites; 0 disagreements. **Six** Lucas survivors, not five; all six are now detected. |
| 3 | Blinded mutation experiment | **done** | Suite frozen and committed before sealing; 100 mutants; 0 false positives. Boundary testing first and invariants last; the middle of the ranking changes. New oracle gap found (B093). |
| 4 | SymPy / PARI/GP / SageMath | **not run** (no network) | Harness and self-test only (1 996 cases, 0 disagreements); Windows/WSL instructions provided. No external results are claimed. |
| 5 | Lean 4 formal verification | **sources written, not machine-checked** | Models of modpow and extended Euclid, plus the ψ₁₂ facts. Lean could not be installed. |
| 6 | Equivalent-mutant review and sensitivity | **done** | All 8 Phase 1 equivalents proved (H14 upgraded). H40 confirmed non-equivalent. Scores reported as ranges; the ranking is stable. |
| 7 | Manuscript revision | **done** (v0.2) | All required corrections made (§9). |
| 8 | Release metadata | **done** (drafts; checker passes 16/16 rules) | 6.0.0 citation preserved; no 7.0.0 DOI invented. |
| 9 | Report, data, instructions, archive | **done** | This file; `PHASE2_REPRODUCIBILITY.md`; source zip; git bundle. |

## 1. Integrity of the inputs (Phase 1 materials)

| File | SHA-256 | Check |
|---|---|---|
| `MATHCRYPT_7.0.0_source.zip` | `fcb6bcf0…de01` | 224 entries; zip test OK; tree identical to `research/v7.0` (7f3156e) |
| `MATHCRYPT_research-v7.0.bundle` | `a41ce9c5…fae5` | `git bundle verify` OK; complete history; heads `main` 251c74b, `research/v7.0` 7f3156e; tag `v6.0.0` 6871c67 |
| `PAPER_DRAFT.pdf` (Phase 1) | `757925cc…dd2` | kept as `paper/history_PAPER_DRAFT_v0.1.pdf` |

* `git fsck` is clean.
* `results/SHA256SUMS` was 41/41 OK before any change.
* The project was restored from the bundle, as instructed, not from the public 6.0.0 repository.
* **Phase 1 results, raw data and history are preserved unchanged.** Phase 2 writes only to new paths
  (`results/phase2/`, `verification/phase2/`, `docs/research/phase2/`, `external/`, `formal/`). Earlier commits are
  untouched; the only commit amended is a Phase 2 one.

## 2. Task 1 — differential and browser tests

**Differential tests.**

* **v7 run:** 20 properties, **2 126 334 cases, 0 failures**, 67.5 s. The summary CSV is byte-identical to Phase 1.
  This completes the run that the external audit stopped at 2 080 666 cases.
* **v6.0.0 run:** 15 102 failing cases, also byte-identical to Phase 1. They break down as follows:

| Source of the failures | Failing cases |
|---|---|
| `strongLucas` absent in v6.0.0 | 14 998 |
| `primality` absent in v6.0.0 | 8 |
| functions that exist in v6.0.0 (4 + 2 + 86 + 1 + 3) | 96 |
| **total** | **15 102** |

  **Discrepancy explained:** the paper's "96" counts only properties whose functions exist in v6.0.0. The 15 102 total
  also includes properties of functions that v6.0.0 does not have.

**Browser tests (Chrome for Testing 153).**

* v7 `site/index.html`: 257/257.
* v7 `offline/mathcrypt.html`: 257/257.
* v6.0.0 build: 248/248.
* The lists of test outcomes are identical to Phase 1.
* **Not run:** Firefox and Safari. They are not available in this environment.

Data: `results/phase2/differential/`, `results/phase2/browser/`.

## 3. Task 2 — strong Lucas coverage

**Root cause.** All large primes used in Phase 1 were Mersenne primes. For these, n + 1 = 2ᵖ, so d = 1 and the Lucas
ladder executes **no** steps. Ladder defects were therefore invisible.

**Inputs** (`results/phase2/lucas/`):

* **52 primes from 84 to 2048 bits, all above ψ₁₃.**
  * Each comes with a recursive Pocklington certificate (Maurer construction). The certificates were checked by a
    separate verifier.
  * v₂(n + 1) ranges from 1 to 224.
* **10 standard primes** (NIST P-curves, Curve25519, secp256k1, …).
  * Two are re-proved here (P-224 and the P-256 group order).
  * The other eight rest on the specifications plus an independent strong Lucas / BPSW oracle.
* **125 structured composites:**
  * ψ₁₂ and ψ₁₃;
  * all 25 strong Lucas pseudoprimes below 2·10⁵, found by a 2×2 matrix-power oracle. They match OEIS A217255;
    the web page itself was not fetched;
  * semiprimes, twin-prime products, Chernick Carmichael numbers, prime powers and Proth composites.

**Results.**

* v7 agrees with the oracles on all 187 inputs and on the 1 001-value small-n contract.
* New pytest fixture: the suite now has 30 tests, all passing.

**Survivors.** Phase 1 reported "five" Lucas survivors; there are **six** in the Lucas code.

| Mutant | How it is now detected |
|---|---|
| H20 | end-to-end via `primality()` (77 detecting inputs) |
| A010 | end-to-end via `primality()` (188) |
| A028 | end-to-end via `primality()` (447) |
| A050 | end-to-end via `primality()` (442) |
| A022 | only via the exported `strongLucas` (1 input; `n = 3`) |
| A060 | only via the exported `strongLucas` (2 inputs) |

The "five" were the mutants that the full differential suite detected post hoc. A022 is the sixth. Corrected in the
paper, `EXPERT_FEEDBACK_RESPONSE.md` and the Ukrainian explainer.

## 4. Task 3 — blinded mutation experiment

**Protocol and commitments.**

* The protocol is in `BLINDED_MUTATION_PROTOCOL.md` and was committed before any mutant existed.
* Freeze: commit 516d2e7. Manifest hash `2b725a17…`; suite fingerprint `49bfa561…`.
* Seal: commit c4397d9. Pool of 319 candidates, 100 sampled; sealed hash `bab1acfb…67f2`.
* The evaluation was interrupted once by a container restart. It was re-run in full from the same sealed file.

**Results** (full tables in `BLINDED_RESULTS.md`):

* **Validity and control.** 100 of 100 mutants were valid. The control produced **0 false positives** in all
  8 strategies.
* **Survivors.** 29 mutants survived every strategy:

  | Category | Count |
  |---|---|
  | proved equivalent | 16 |
  | not equivalent, but only outside the interface or precondition | 10 |
  | not equivalent | 1 (B093) |
  | undecided | 2 (B008, B049) |

* **Scores** (proved equivalents removed, n = 84):

  | Strategy | Score |
  |---|---|
  | boundary | 0.643 |
  | differential | 0.559 |
  | metamorphic | 0.524 |
  | exhaustive | 0.488 |
  | property | 0.476 |
  | unit | 0.452 |
  | invariant | 0.321 |
  | union of Phase 1 strategies | 0.679 |
  | union with `lucas_p2` | 0.845 |

* **Ranking.** The order is identical in all four equivalence scenarios. Compared with Phase 1, boundary testing is
  still first and invariants still last, but the middle changes (Spearman ρ ≈ 0.70). H1.4 is only partially
  supported.
* **The Lucas gap is confirmed independently.** 14 blinded mutants, all in the Lucas and Jacobi code, are detected
  only by `lucas_p2` (McNemar p = 0.0001).
* **New finding — B093.** The mutant inverts the `probable` flag of `factorBig`, and no strategy checks that flag.
  The same gap explains Phase 1's H40. **No test was added**, because the suite is frozen. This is a recommendation
  for 7.0.0.
* **Timeouts.** 12 mutants were detected only through timeouts. Scores without them are reported.

## 5. Task 4 — external systems

* `pip install` failed: there is no network. `sympy`, `cypari2` and `sage` are absent, and `gp` is not installed.
  Status files with `available: false` are in `external/results/`.
* `external/compare_external.py export` writes 1 996 inputs and the MATHCRYPT outputs.
* `run --tool selftest` checks the comparison plumbing against Python built-ins: **0 disagreements**.
* While building the harness, two plumbing bugs were found and fixed: the normalisation of xgcd output, and the
  representation of a non-invertible `modinv` result. **Neither was a MATHCRYPT bug.**
* `external/README_EXTERNAL.md` gives step-by-step instructions for WSL, native Windows, SageMath (via miniforge) and
  PARI/GP.
* **No external result is claimed anywhere.**

## 6. Task 5 — formal verification (Lean 4)

* `formal/lean/` contains:
  * `ModPow.lean`: a model of modpow, with correctness proved in `ZMod`;
  * `XGCD.lean`: a fuel-based extended Euclid model with the Bézout identity and greatest-common-divisor properties;
  * `Psi.lean`: ψ₁₂ factorisation, compositeness and strong-pseudoprime facts, and the formal refutation of the
    6.0.0 claim.
* **Not machine-checked.** Lean, elan and Mathlib could not be installed. The files may contain errors.
* Even after a successful `lake build`:
  * the theorems would concern models, not the JavaScript code;
  * `native_decide` adds trust in the Lean compiler.
* See `formal/README.md`.

## 7. Task 6 — equivalent mutants

**Phase 1 equivalents.** All 8 are proved (`EQUIVALENCE_REVIEW.md`). For H14, the earlier "converges within 200
iterations" assumption is replaced by an integer AM–GM argument.

**Behavioural comparison** (`equivalence_review_log.txt`; 6 min 52 s):

* No input distinguishes any of the 8 equivalents.
* All Lucas survivors are distinguished.
* A001 and A024 are distinguished only outside their preconditions.

**H40.** It is confirmed non-equivalent with the prime 3 317 044 064 679 887 385 962 123, which sits just above ψ₁₃.
The planned input ψ₁₃·3 did not distinguish it, because ψ₁₃ has small factors. This is recorded as a design error in
the review domain.

**Sensitivity.**

| Scenario | Equivalents removed | Denominator |
|---|---|---|
| S4 | none | 101 |
| S0 / S1 | Phase 1 decisions (8) | 93 |
| S2 | also interface- and precondition-restricted mutants | 86 |
| S3 | also undecided mutants | 83 |

* Scores move by up to about 0.10. For example, boundary ranges from 0.743 to 0.904.
* **The ranking is identical in every scenario.**

## 8. Task 8 — release metadata

**Preserved.** `CITATION.cff` (6.0.0, DOI 10.5281/zenodo.24540765) is byte-identical to `main`. `build.py` and
`m9j.js` also still cite 6.0.0.

**Drafts.** `release/v7.0.0/CITATION.cff.draft`, `zenodo.json.draft` and `codemeta.json.draft`:

* all say 7.0.0;
* all use the DOI placeholder `TO-BE-ASSIGNED`;
* all use the same title, author, ORCID, affiliation and licences.

**Version label.** `package.json` was 6.0.0 while the app reported `7.0.0-dev`. Both now say `7.0.0-dev`.

**Checker.** `scripts/check_release_metadata.py` checks rules R1–R5: 6.0.0 preserved, labels agree, drafts agree, no
foreign Zenodo DOI, and no `private/` folder or expert's name in the archive. **All 16 checks pass**
(`metadata_check.json`).

**Affiliation variants (for the author to decide).**

* The published record and `CITATION.cff` use *Kharkiv Private Lyceum "Kharkiv Collegium"*.
* The paper uses *Kharkiv Collegium Private Lyceum*.
* The release drafts keep the published form, so that they agree with the 6.0.0 record.

## 9. Task 7 — changes to the manuscript (v0.1 → v0.2)

The old text is in `paper/history_PAPER_DRAFT_v0.1.md` and `.pdf`.

1. **False statement corrected.** v0.1 called the set below ψ₁₃ "infinite". It is finite (≈ 3.3·10²⁴ integers) but
   too large to test exhaustively. Corrected in §14 and noted; the same error is corrected in
   `PLAIN_LANGUAGE_EXPLANATION_UK.md`.
2. **Data availability.** v0.1 said the data were public. It now says "**Not yet public**": the code and data are on an
   unpushed branch and will be released with 7.0.0 only after approval, and no 7.0.0 DOI exists.
   `DATA_AVAILABILITY.md` was updated in the same way.
3. **Five documented defects versus four evaluated variants.** The defects table has a new "Evaluated as" column.
   M-2 is a consequence of M-1, so the R1 variant reproduces it.
4. **The 96 / 8 / 14 998 / 15 102 counts** are explained (§7 of the paper).
5. **Six Lucas survivors**, not five (§10).
6. **Layout.**
   * Figures are placed with [H].
   * Tables use booktabs at a small size.
   * Sections are numbered, and every reference points to an existing section number.
   * There is no duplicate title.
   * The figure files are copied into the LaTeX build directory.
7. **References.**
   * Every one of the 22 references has a recorded verification status; see `REFERENCE_VERIFICATION.md`.
   * DOIs were added for [2], [3], [6], [10] and [13].
   * New references are [15]–[22].
   * [11] is only partially verified, and [21] and [22] are not verified as web sources; this is stated.
8. **Contributions and threats to validity strengthened.**
   * Explicit statement that no new theorem is claimed.
   * New threats: investigator bias and the limits of procedural blinding, post hoc test design, oracle independence,
     equivalence judgements, timeouts, coverage of output fields, browsers, and multiplicity.
9. **New sections.** The blinded experiment, Lucas coverage, sensitivity, formal verification (marked "not
   machine-checked") and the external comparison (marked "not run").
10. **Title page.** The expert is no longer named in the note. The AI-assistance disclosure is **preserved** and
    extended to Phase 2.

## 10. Anonymity of the external expert

The expert's name was removed from every public file and replaced by "an external expert". The letter draft was moved
to `private/LETTER_TO_EXPERT_DRAFT.md`. `private/` is excluded from `git archive` (export-ignore) and is checked by
rule R5.

**Important.** The name is still present in the **git history**: Phase 1 commits and the old letter path. The git
bundle contains the full history. **Do not push this branch or the bundle publicly** without first rewriting history
(for example with `git filter-repo`) or getting the expert's permission. The source zip contains no history and no
`private/`.

## 11. Discrepancies with Phase 1 (complete list)

| Item | Phase 1 | Phase 2 | Resolution |
|---|---|---|---|
| Failing cases on v6.0.0 | "96" (paper) | 15 102 total | 96 is the subset for existing functions; both are now stated |
| Lucas survivors | "five" | six (A022 added) | corrected |
| Set below ψ₁₃ | "infinite" | finite (≈ 3.3·10²⁴) | corrected |
| Data availability | "public" | not yet public | corrected |
| H14 equivalence | assumed convergence | proved without that assumption | strengthened |
| H40 | "not equivalent", no distinguishing input | input found | confirmed |
| Strategy ranking | single point | stable across equivalence scenarios; middle changes on blinded mutants | reported as ranges and partial support |
| `package.json` version | 6.0.0 | 7.0.0-dev | aligned |
| Affiliation wording | two variants | unchanged | author decision |
| Differential cases re-executed by the external audit | 2 080 666 (timeout) | 2 126 334 (complete) | completed |

## 12. Not done, and why

* SymPy, PARI/GP and SageMath were not run, and Lean was not checked: no network.
* Browsers other than Chrome were not tested.
* No test was added for the `probable` flag: the suite was frozen for the blinded experiment. This is recommended
  before release.
* Nothing was pushed, merged, tagged, released, deposited on Zenodo or submitted.
