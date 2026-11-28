# MATHCRYPT 7.0 — Phase 3 final audit report

**Date:** 28 November 2026
**Branch:** `research/v7.0-phase3` (local). This branch is built on `research/v7.0-phase2` (baa1283). Nothing has
been pushed, merged, tagged, released, uploaded, submitted or sent.
**Prepared by:** an AI assistant (Claude, Anthropic) under the author's direction. Every number below comes from a
script run in this session; anything not run is marked so.

## 0. Status of the ten tasks

| # | Task | Status | Summary |
|---|---|---|---|
| 1 | Close the verification gap | **Completed** | Field checks (33 866 cases); pytest 31 passed + 1 expected failure; differential 2 126 334 cases / 0 failures; H40 and B093 detected post hoc; Phase 1/2 data untouched. New minor finding: `primRoots(1)` |
| 2 | External verification (SymPy, PARI/GP, SageMath) | **Blocked here → prepared** | No network. Harness defects fixed; Windows/WSL scripts with return instructions. **No external result exists** |
| 3 | Lean 4 | **Blocked here → prepared** | Lean not installable. Sources reviewed and corrected; check scripts with sorry/admit/axiom guard and an axiom report. **Not machine-checked** |
| 4 | Browser compatibility | **Partially completed** | Chrome 153 and Chromium 158: 257/257, online and with all network blocked, both builds. Firefox and WebKit not available; Safari not tested; real online (CDN) operation unverified |
| 5 | Methodology audit | **Completed** | `METHODOLOGY_AUDIT.md`. "Pre-registered" replaced; middle ranks unresolved under the cluster bootstrap |
| 6 | Bibliographic verification | **Completed, one detail flagged** | 21 of 22 fully verified; [1] checked only against `CITATION.cff` |
| 7 | Privacy and git history | **Completed (not pushed)** | Publication-safe history built and verified (0 matches in all objects); private bundle unchanged |
| 8 | Affiliation and metadata | **Completed** | 'Kharkiv Private Lyceum "Kharkiv Collegium", Kharkiv, Ukraine' in metadata drafts and v0.3; 6.0.0 record and `CITATION.cff` untouched; no 7.0.0 DOI |
| 9 | Manuscript v0.3 | **Completed** | Markdown, LaTeX, PDF (16 pages) and DOCX; only executed experiments reported |
| 10 | Deliverables | **Completed** | See §10 |

**Overall: not publication-ready.** Blockers B1–B5 are listed in `PUBLICATION_READINESS_CHECKLIST.md`.

## 1. Task 1 — output fields
* **Gap.** Phase 1/2 oracles compared values only. H40 and B093 change the returned `probable` flag of `factorBig`;
  several restricted survivors change displayed texts.
* **New checks** (`verification/phase3/field_checks.py` and `field_eval.js`, run by pytest
  `test_output_fields_phase3.py`). Each checks returned fields against brute-force oracles:

  | Function | What is checked |
  |---|---|
  | `factorBig` | `list`, `complete`, and `probable` ⇔ some prime factor ≥ ψ₁₃ |
  | CRT | `x`, `M`, `ok`, `coprime`, `cp`; step texts contain no NaN/undefined, and every displayed "inverse of A (mod B) = C" satisfies A·C ≡ 1 |
  | Pell | `x`, `y`, `periodLen`, every partial quotient, every displayed h² − Dk² |
  | others | μ, τ, σ, Legendre, primitive roots, `cfRational`, `convergents` (exact rational evaluation), Fibonacci/Lucas, Carmichael λ (lcm of multiplicative orders), sieve |

* **Large primes.** Primes above 10¹² come from Pocklington certificates (re-verified) or Maurer's construction.
  No probable-prime test is used.
* **Coverage.** 33 866 cases on the unmodified code; all pass.
* **Post hoc demonstration** (`gap_demo.py`; `results/phase3/field_gap_demo.csv` plus a meta file with SHA-256 of
  the checker). Of the 52 Phase 1/2 survivors:
  * **11 detected:** H40 and B093 (`probable`; 44 and 3 091 failing checks); A003 and B031 (`coprime`/`cp`);
    A021, B002 and B096 (step texts); B024 (an inverse claim); B009 and B064 (`periodLen`); B046 (Pell step values).
  * **4 timeouts** (not counted): H20, A010, A028, A050.
  * **37 not detected**, including all 24 proved equivalents. Flagging none of these supports their classification.
  * **Control:** clean.
* **Frozen experiments.** Phase 1/2 scores are **not** updated, and the field checks are **not** added to the frozen
  suites.
* **Other output-field gaps.** An inventory of exported functions found three groups:
  * `carm` and `convergents` had no oracle comparison; checks were added.
  * `cfQuad`, `pellNext`, `countSol`, `lll`, `sieveS`, `stats` and `rng` are covered only by built-in example tests,
    or not at all. This is listed as remaining work; it is not a defect claim.
  * **New minor defect:** `primRoots(1)` returns `roots: []` but `count: 1`. It is a strict expected-failure test,
    **not fixed**, because fixing it changes application code (checklist S1).
* **Regression suite.**
  * pytest: 31 passed, 1 expected failure.
  * Full differential: 2 126 334 cases, 0 failures; the summary is byte-identical to Phase 2.
  * Browser suites: see §4.
  * Application code (`source/`, `site/`, `offline/`) is unchanged since Phase 2.

## 2. Task 2 — external verification
* **Not run.** `pip` cannot reach PyPI, and there is no `gp`, `sage` or conda.
* **Harness fixes, before any external run.**
  1. **PARI Carmichael λ:** the adapter used `znstar(n)[1]`, which is φ(n). It now uses `znstar(n).cyc[1]`.
  2. **`gp` executable backend:** documented in Phase 2 but never implemented. Now added, for the Windows installer
     and `apt`.
  3. **Eager expression table:** that backend crashed on one-argument functions. Found with a **mock** gp, whose
     results are filed as `results/phase3/external/MOCK_gp_plumbing_*`; that is a plumbing test, not a PARI result.
  4. **Proof size limit:** proving tests (PARI `isprime`, Sage `is_prime`) are now limited to 512 bits, with BPSW
     above that, and the limit is recorded.
  5. **Provenance:** the input and output SHA-256 and the UTC date are recorded with each run.
* **Scripts.**
  * `external/run_external_wsl.sh [--sage]` passed a syntax check.
  * `external/run_external_windows.ps1` could not be executed here (no PowerShell).
  * Both verify the inputs checksum (`a9ba0a6a…19cb`) and end with a zip to send back. Instructions are in
    `external/README_EXTERNAL.md`.
* **Normalisation and order.** Correctness is compared before performance: the Bézout identity instead of the
  coefficients, `null` versus an exception for a non-invertible inverse, and BPSW versus proved primality.

## 3. Task 3 — Lean 4
**Review findings (Phase 2 sources).**

1. **`sprp` did not match the textbook strong test.** It tested squarings j = 1…s, which also accepts
   a^(n−1) ≡ −1. It now tests j = 1…s−1. On ψ₁₂ and ψ₁₃ both versions agree (Python transcription).
2. **Fragile step in `modpow_correct`.** The m = 1 case relied on finding a `Subsingleton (ZMod 1)` instance. It was
   replaced by an elementary argument from `ZMod.natCast_self`.
3. **Unreproducible build setup.** The project pinned `mathlib` at `master` with Lean `stable`. The check script now
   adopts Mathlib's own toolchain and records the commit in `lake-manifest.json`.

**Evidence.** `Axioms.lean` prints the axioms of every theorem. The three statements proved with `native_decide` are
true under the exact definitions (Python cross-check; not a proof).

**Trusted base.**
* Standard Lean/Mathlib axioms.
* `Lean.ofReduceBool` for `psi12_passes_12_bases`, `psi12_fails_base_41`, `psi13_passes_13_bases` and, through the
  first, `v6_claim_false`.
* No `sorry`, `admit` or user axioms; the scripts refuse to build if any appears.

**Models versus code.** The theorems concern models only. The link to the JavaScript is review plus differential
testing (`formal/README.md`).

## 4. Task 4 — browsers (`results/phase3/browser/`)

| Engine | Online | Offline (all non-file requests aborted, context offline) |
|---|---|---|
| Chrome for Testing 153.0.8010.12 | 257/257 (site and offline builds) | 257/257 (2 requests blocked) |
| Playwright Chromium 158.0.8127.36 | 257/257 | 257/257 |
| Firefox | not available | not available |
| WebKit (Playwright build ≠ Safari) | not available | not available |

* The "online" mode had no internet, so CDN resources were not loaded in any run.
* Cross-engine compatibility and real online operation remain **unverified** (checklist B3).

## 5. Task 5 — methodology audit (`METHODOLOGY_AUDIT.md`)
* **Mutant concentration.** The 100 blinded mutants lie on 30 source lines, with up to 10 on one line.
* **Cluster bootstrap** (resampling those lines):
  * boundary ranks first in 98.4 % of resamples, invariant last in 99.6 %;
  * the five middle strategies are **not resolved**. The Phase 2 statement "the middle of the ranking changes" is
    withdrawn in v0.3.
* **Holm-adjusted McNemar.** Boundary beats unit, invariant, property, exhaustive and metamorphic (p ≤ 0.026), but not
  differential (p = 0.065).
* **Timeout-only detections:** Phase 1, 7 of 82; Phase 2, 12 of 71.
* **Terminology.**
  * "pre-registered" → "hash-committed (local), not publicly registered"
  * "blinded" → "procedurally blinded"
  * "independent oracle" → "implementation-independent (not author-independent)"
  * "independent re-verification" → "re-executed verification (same assistant, new session)"
  * Only the author-commissioned external audit is called independent.
* **Novelty claims.** One unsupported claim ("uncommon in single-project case studies") was removed. The remaining
  novelty statement is labelled *unconfirmed* (non-systematic search).
* **Phase 2 documents** keep their original wording as a historical record. This report and v0.3 supersede them.

## 6. Task 6 — references (`REFERENCE_VERIFICATION_PHASE3.md`)
* **Resolved:**
  * McKeeman: William M. McKeeman, *Digital Technical Journal* 10(1) (1998) 100–107; dblp; no DOI.
  * SEC 2: Certicom Research, version 2.0, 27 January 2010; secg.org.
* **Corrected:**
  * [4] Jaeschke: the unconfirmed DOI was removed and the MR number given.
  * [12] Knuth: ISBN added.
  * [14] Webster–Tavares: year set to 1986 (publication year).
  * [19] NIST SP 800-186: author order corrected.
* **Confirmed:** OEIS A014233 (ψ₁₂, ψ₁₃) and A217255 (the first 12 terms match our oracle).
* **Flagged ⚠:** [1] could not be re-fetched (doi.org failed from this environment).

## 7. Task 7 — privacy and git history
* **Where the name was.** It occurs only in the five local research commits 7f3156e…baa1283, and in
  `private/name_patterns.txt` (export-ignored). The public `main` is clean.
* **Scripts.**
  * `scripts/make_public_history.sh` works in a **separate clone**:
    1. rewrites only the post-`main` commits with `git filter-branch`, using `scripts/redact_tree.py`, which
       deletes `private/` and the letter and replaces every name pattern with "[external expert]" or
       "[зовнішній експерт]";
    2. keeps `main` and `v6.0.0` byte-identical, and preserves commit order, dates and messages;
    3. deletes every other ref, expires reflogs, prunes, and writes an old→new commit map.
  * `scripts/verify_public_history.sh` scans **every object in the database**, every commit message and identity,
    and every path ever committed, then runs `git fsck`. A control run on the private repository correctly FAILs.
* **Result.** The final public history (`MATHCRYPT_public-v7.0.0.bundle`) passes: 0 pattern matches over all
  objects, no private paths, fsck clean, 0 unreachable objects.
  * The patterns file lives outside the public tree. The scripts themselves contain no name.
* **Preserved unchanged:** the original private bundle (Phase 1 input) and the Phase 2 bundle. The Phase 3 private
  bundle still contains the name and must not be published.
* **Consequence for the blinded study.** In public history the freeze and seal commits have new hashes, so their
  timing evidence is no stronger than before (local commits). This is documented.

## 8. Task 8 — affiliation and metadata
* **Affiliation.** The new metadata drafts (`CITATION.cff.draft`, `zenodo.json.draft`, `codemeta.json.draft`) and v0.3
  use **Kharkiv Private Lyceum "Kharkiv Collegium", Kharkiv, Ukraine**.
* **Unchanged:** `CITATION.cff` (6.0.0, DOI 10.5281/zenodo.24540765), byte-identical to `main`.
* **Kept:** ORCID 0009-0001-7704-8083 and the AI-assistance disclosure, which is extended to Phase 3.
* **DOI:** no 7.0.0 DOI exists; the placeholder `TO-BE-ASSIGNED` remains.
* **Checks:** `check_release_metadata.py` passes all 16 checks.

## 9. Task 9 — manuscript v0.3
**New title:** *Empirical Verification of AI-Assisted Mathematical Software: A Case Study of the MATHCRYPT
Number-Theory and Cryptography Platform*.

**Changes from v0.2** (v0.2 is kept as `paper/history_PAPER_DRAFT_v0.2.*`):
1. The central contribution is empirical verification of AI-assisted mathematical software. RQ2 and SAC/BIC are
   secondary.
2. A contributions table separates known results, empirical findings, reusable artefacts and **unconfirmed novelty**.
3. Terminology follows §5.
4. Cluster-bootstrap intervals, Holm-adjusted p-values and timeout counts are added.
5. New sections cover the output-field analysis (§12), browsers (§13), external systems (not run, §14) and formal
   verification (not checked, §15).
6. Threats to validity are rewritten: commitment timing, seed grinding, a single rater, author-dependence of oracles
   and clustering.
7. All mathematical statements were reviewed:
   * the Pell convergent index and the CRT "for all pairs" condition were made precise;
   * Pocklington's criterion is now stated with a base per prime factor;
   * the explanation of why 13 bases are not deterministic above ψ₁₃ was rewritten.
8. References are corrected as in §6. The affiliation follows §8.

**Formats:**
* `PAPER_DRAFT_v0.3.md` (source);
* `.tex` (pandoc output used for the PDF);
* `.pdf` (16 pages, checked visually);
* `.docx` (pandoc, checked by rendering through LibreOffice).

The LaTeX file expects `figures/` beside it, as in `paper/latex/`.

## 10. Task 10 — deliverables
| File | Content |
|---|---|
| PHASE3_FINAL_AUDIT_REPORT.md | this report |
| PHASE3_REPRODUCIBILITY.md | commands, expected results, how to return results |
| PUBLICATION_READINESS_CHECKLIST.md | verdict, blockers, remaining work |
| PAPER_DRAFT_v0.3.{pdf,docx,tex,md} | manuscript |
| MATHCRYPT_7.0.0_phase3_source.zip | `git archive` of the Phase 3 commit (no `private/`, no history) |
| MATHCRYPT_research-v7.0-phase3.bundle | **private** full history (main, research/v7.0, -phase2, -phase3, v6.0.0) — do not publish |
| MATHCRYPT_public-v7.0.0.bundle and its commit map | **publication-safe** history (main, public/v7.0.0, v6.0.0) — verified, not pushed |
| MATHCRYPT_phase3_raw_data.zip | `results/phase3/`, external status and mock files, metadata check, checksums |
| SHA256SUMS_deliverables.txt | checksums of all of the above |

## 11. Discrepancies and corrections found in Phase 3

| Item | Before | Now |
|---|---|---|
| "middle of the ranking changes" (Phase 2) | stated as a finding | not statistically resolved (cluster bootstrap) |
| "pre-registered" (Phase 2) | used | hash-committed locally; not pre-registration |
| PARI λ adapter (Phase 2) | φ(n) | λ(n) |
| `gp` backend (Phase 2 README) | documented | now actually implemented |
| Lean `sprp` (Phase 2) | j = 1…s | j = 1…s−1 (textbook) |
| Jaeschke DOI (v0.2) | printed | unconfirmed, removed |
| SP 800-186 author order (v0.2) | Chen, Moody, Randall, Regenscheid, Robinson | Chen, Moody, Regenscheid, Robinson, Randall (as on NIST CSRC) |
| Phase 1 timeout-only detections | not reported | 7 of 82 |
| `primRoots(1)` | not checked | inconsistent (`count` 1, no roots) — open |
