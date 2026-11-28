# Development plan and phase log — MATHCRYPT 7.0

Branch: `research/v7.0` (local; created from `251c74b`). No merge into `main`, no GitHub Release, no Zenodo upload
without the author's explicit permission.

| Phase | Content | Status | Evidence |
|---|---|---|---|
| 1 Repository audit | structure, baseline tests, claims, licences, Zenodo ↔ GitHub | **Completed** | `AUDIT_REPORT.md`, `BASELINE_TEST_RESULTS.md`, `MATHEMATICAL_ISSUES.md`, `RESEARCH_GAPS.md` |
| 2 Mathematical corrections | M-1 … M-5 | **Completed** | commit "fix(math): …"; 7 in-app regression tests |
| 3 Independent verification | Python oracles, 20 properties, 2 126 334 cases | **Completed** | `MATHEMATICAL_VERIFICATION.md`, `results/verification/differential_*` |
| 4 Experimental methodology | RQ1, RQ2, protocols | **Completed** | `RESEARCH_QUESTIONS.md`, `RESEARCH_METHODOLOGY.md`, `*_METHODOLOGY.md` |
| 5 Complexity experiments | 8–2048 bits, factorisation with time limit | **Completed** (incl. Lucas share, `lucas_share.csv`) | `COMPLEXITY_ANALYSIS.md`, `results/benchmarks/` |
| 6 SAC and BIC | 3 functions × 3 sample sizes + exhaustive S-box | **Completed** | `SAC_EXPERIMENTS.md`, `BIC_EXPERIMENTS.md`, `results/sac_bic/` |
| 7 AI-assisted code verification study | 4 real + 41 hand + 60 auto variants × 7 strategies | **Completed** | `AI_VERIFICATION_STUDY.md`, `results/verification/verification_*` |
| 8 Platform comparison | functional (docs); performance vs CPython | **Partially completed** | `PLATFORM_COMPARISON.md` |
| 9 Research Lab integration | new tab "Research Lab 2.0" in the Research group | **Completed** (PDF export via existing report tools only) | `source/modules/m10.js`, `m10data.js` |
| 10 Reproducibility & docs | REPRODUCIBILITY, DATA_AVAILABILITY, CI, pinned versions | **Completed** | root files, `.github/workflows/ci.yml` |
| 11 Paper draft | Markdown + LaTeX | **Completed (draft)** | `paper/` |
| 12 Final QA | re-run all suites, check numbers against CSVs | **Completed** | `TEST_REPORT.md` |
| 13 Release preparation | archive, checksums, release notes, CITATION draft | **Prepared, not published** | `release/v7.0.0/` |
| 14 Expert feedback response | 7 recommendations + letter draft | **Completed (draft)** | `EXPERT_FEEDBACK_RESPONSE.md`, `private/LETTER_TO_EXPERT_DRAFT.md` (private, not released) |

## Next steps (priority order)

1. **Author review** of every document in `docs/research/` and the paper; correct anything you cannot defend.
2. Run `verification/differential.py` with **PARI/GP as an additional oracle** on a machine where it is installed;
   extend `benchmark_comparison.csv` with PARI/GP and SageMath (commands in `comparison_methodology.md`).
3. Time worst-case inputs (Fibonacci pairs for Euclid) and repeat the timing on a second machine.
4. Blind manual-review arm of RQ1 with a second person (protocol in `VERIFICATION_METHODOLOGY.md` §6).
5. Consolidate duplicated arithmetic (m9g.js `modpowB`/`xg`) onto the core functions.
6. Formal verification of a small kernel (e.g. extended Euclid + linear Diophantine solution) in Lean or Dafny.
7. After approval: push branch, open PR, merge, tag `v7.0.0`, GitHub Release, new Zenodo **version** of the existing
   record (the concept DOI 10.5281/zenodo.24540764 stays; the new version DOI is assigned by Zenodo), then fill
   the DOI into `CITATION.cff`, `source/build.py` and `source/modules/m9j.js`.
